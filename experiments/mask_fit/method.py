#!/usr/bin/env python3
"""The mask-overlap pose fit, replayed causally and closed loop over a recorded run.

    method.py RUN_DIR [--configs NAME ...] [--jobs 2]

Definitions: docs/mask-overlap-fit.md section 1 (round 1, params.json) and
docs/mask-overlap-round2.md section 1 (round 2, --params params_round2.json). Reads the run's
inputs and trace only (never ground truth). Writes cache/[round2/]<config>__<variant>.pkl.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
from pathlib import Path
import pickle
import time
import zlib

import cv2
import numpy as np
from scipy.optimize import least_squares, minimize

from common import CACHE, HERE, PARAMS, RunInputs, fc
import overlap
import seg
import shapes
from worldmodel.geometry import ring_of

HALF_PI = math.pi / 2


def wrap(a: float, period: float) -> float:
    return (a + period / 2) % period - period / 2


def ramp(x: float, zero: float, one: float) -> float:
    return float(min(1.0, max(0.0, (x - zero) / (one - zero))))


def time_cost(p, prev, mode: dict, sizes: dict, with_size: bool) -> float:
    """Temporal prior on position and yaw and the slow-size penalty, the cheaper of the two
    ways of naming the footprint of ``p``."""
    pos = ((p[0] - prev[0]) ** 2 + (p[1] - prev[1]) ** 2) / mode['pos_sigma_m'] ** 2
    sy = math.radians(mode['yaw_sigma_deg'])
    best = math.inf
    for yaw, l, w in ((p[2], p[3], p[4]), (p[2] + HALF_PI, p[4], p[3])):
        c = (wrap(yaw - prev[2], math.pi) / sy) ** 2
        if with_size:
            c += (((l - prev[3]) / sizes['size_sigma_m']) ** 2 + ((w - prev[4]) / sizes['size_sigma_m']) ** 2
                  + ((p[5] - prev[5]) / sizes['height_sigma_m']) ** 2)
        best = min(best, c)
    return 0.5 * (pos + best)


def aligned_yaw(prev, l: float, w: float) -> float:
    """``prev``'s yaw, turned a quarter first if its side lengths then match (l, w) better."""
    same = abs(l - prev[3]) + abs(w - prev[4])
    turned = abs(l - prev[4]) + abs(w - prev[3])
    return float(prev[2]) if same <= turned else float(prev[2]) + HALF_PI


def pose_time_cost(p, prev, mode: dict) -> float:
    """Round 2: the temporal prior on position and yaw alone, no slow-size penalty."""
    pos = ((p[0] - prev[0]) ** 2 + (p[1] - prev[1]) ** 2) / mode['pos_sigma_m'] ** 2
    dy = wrap(p[2] - aligned_yaw(prev, p[3], p[4]), math.pi) / math.radians(mode['yaw_sigma_deg'])
    return 0.5 * (pos + dy ** 2)


def quarter_gap(residual, p, max_nfev: int) -> float:
    """Box cost reached from ``p`` turned a quarter, the longer side held within 45 degrees of
    the turned direction, minus the box cost at ``p``. The solver's own residual only."""
    psi = fc.long_axis(p) + HALF_PI
    turned = np.array([p[0], p[1], p[2] + HALF_PI, p[3], p[4], p[5]], float)
    lo = np.array([-np.inf, -np.inf, psi - math.pi / 4, 0.2, 0.0, 0.1])
    hi = np.array([np.inf, np.inf, psi + math.pi / 4, 2.5, 2.3, 2.5])
    q = fc._start(turned, psi, math.pi / 4)           # (x, y, yaw, short, long - short, h)
    q = np.where(np.isfinite(lo), np.maximum(q, lo + 1e-9), q)
    q = np.where(np.isfinite(hi), np.minimum(q, hi - 1e-9), q)
    sol = least_squares(lambda v: residual(fc._full(*v)), q, bounds=(lo, hi), x_scale='jac', max_nfev=max_nfev)
    return float(sol.cost) - fc.cost(residual, p)


def recent_fit_cost(residual, p, window: int) -> float:
    """Box cost per box (no priors) of the newest ``window`` boxes of a box-shaped track."""
    r = residual(np.asarray(p, float))
    boxes = (len(r) - 4) // 4                         # four prior terms follow the box edges
    k = min(window, boxes)
    tail = r[4 * (boxes - k):4 * boxes]
    return 0.5 * float(tail @ tail) / k


def unsure_test(residual, p, n_obs: int, cfg: dict) -> dict:
    """Round 2, C: is the solver's box fit ``p`` unsure? Solver-side information only."""
    why = []
    if n_obs <= cfg['young_boxes']:
        why.append('young')
    gap = None
    if abs(p[3] - p[4]) / max(p[3], p[4]) >= cfg['square_rel']:
        gap = quarter_gap(residual, p, cfg['quarter_max_nfev'])
        if gap < cfg['yaw_gap_below']:
            why.append('yaw_gap')
    per_box = recent_fit_cost(residual, p, cfg['recent_boxes'])
    if per_box > cfg['fit_cost_per_box_above']:
        why.append('poor_fit')
    return {'why': why, 'gap': gap, 'per_box': per_box}


def prior_cost(p, prior: dict, yaw_sigma: float) -> float:
    """The solver's size and axis priors (pure-overlap configurations)."""
    r = ((p[3] - prior['l'][0]) / prior['l'][1], (p[4] - prior['w'][0]) / prior['w'][1],
         (p[5] - prior['h'][0]) / prior['h'][1], math.sin(2 * p[2]) / yaw_sigma)
    return 0.5 * sum(v * v for v in r)


def select_views(views: list, current, cfg: dict, min_conf: float) -> list:
    """The current view, then greedily the confident views farthest from those chosen."""
    usable = [v for v in views if v['c'] >= min_conf]
    chosen = [current] if current['c'] >= min_conf else []
    rest = [v for v in usable if v is not current]
    if not chosen and rest:
        chosen = [max(rest, key=lambda v: (v['c'], v['t']))]
        rest = [v for v in rest if v is not chosen[0]]
    if not rest:
        return chosen
    poses = np.array([v['pose'] for v in rest])
    conf = np.array([v['c'] for v in rest])

    def distance(v):
        d = poses - np.asarray(v['pose'])
        d[:, 2] = (d[:, 2] + math.pi) % (2 * math.pi) - math.pi
        return np.sqrt(d[:, 0] ** 2 + d[:, 1] ** 2 + (cfg['yaw_m_per_rad'] * d[:, 2]) ** 2)

    nearest = np.min([distance(v) for v in chosen], 0)
    free = np.ones(len(rest), bool)
    while len(chosen) < cfg['max'] and free.any():
        score = np.where(free, conf * (cfg['distance_floor_m'] + nearest), -np.inf)
        i = int(np.argmax(score))
        chosen.append(rest[i])
        free[i] = False
        nearest = np.minimum(nearest, distance(rest[i]))
    return chosen


def exploration_mode(history: list, current: dict, young: bool, explore: bool, cfg: dict) -> str:
    if young:
        return 'wide'
    if not explore:
        return 'normal'
    recent = history[-cfg['history']:]
    if len(recent) < cfg['history_min']:
        return 'normal'
    mean = float(np.mean([v['s'] for v in recent]))
    if current['s'] < cfg['weak_ratio'] * mean:
        return 'narrow'
    ious = [v['iou_prev'] for v in recent if v['iou_prev'] is not None]
    if (current['s'] > cfg['strong_ratio'] * mean and current['s'] - mean > cfg['strong_margin']
            and current['iou_prev'] is not None and ious
            and current['iou_prev'] < float(np.median(ious)) - cfg['disagree_iou_drop']):
        return 'wide'
    return 'normal'


class Fitter:
    """The objective of one track at one step, and its multi-start search."""

    def __init__(self, cam, cls, settings, config, params):
        self.cam, self.cls, self.config, self.params = cam, cls, config, params
        self.prior = settings['priors'][cls]
        self.yaw_sigma = settings['params']['yaw_sigma']

    def mask_iou(self, view, p) -> float:
        ring, h = ring_of(self.cls, p)
        return view['mv'].iou(shapes.silhouette(self.cam, view['Rcw'], view['tcw'], ring, h))

    def objective(self, residual, views: list, gate: float, n_obs: int, prev, mode: dict, young: bool):
        o = self.params['optimiser']
        lo = np.array([-np.inf, -np.inf, -np.inf, *o['size_lo']])
        hi = np.array([np.inf, np.inf, np.inf, *o['size_hi']])
        mt = self.params['mask_term']
        weight = gate * mt['kappa'] * min(n_obs, mt['n_eff_max'])
        conf = np.array([v['c'] for v in views])
        use_mask = self.config['mask'] and weight > 0 and len(views) > 0
        size = self.config.get('size', 'fit')          # round 1 has no such key: 'fit'

        def f(p):
            q = np.clip(p, lo, hi)
            total = 1e4 * float(((p - q) ** 2).sum())
            if self.config['box']:
                r = residual(q)
                total += 0.5 * float(r @ r)
            else:
                total += prior_cost(q, self.prior, self.yaw_sigma)
            if size == 'fit':
                total += time_cost(q, prev, mode, self.params['priors_in_time'], not young)
            else:
                total += pose_time_cost(q, prev, mode)
            if use_mask:
                miss = np.array([1.0 - self.mask_iou(v, q) for v in views])
                total += weight * float(conf @ miss) / float(conf.sum())
            return total
        return f, lo, hi

    def search(self, f, lo, hi, anchors: list, mode: dict, rng, size=None) -> tuple:
        """Lowest value over the starts, each by Nelder-Mead; then a smaller second pass.
        ``size``: (l, w, h) held fixed (round 2, B); None: all six parameters are free."""
        o = self.params['optimiser']
        steps = np.array([o['simplex_pos_m'], o['simplex_pos_m'], math.radians(o['simplex_yaw_deg']),
                          o['simplex_size_m'], o['simplex_size_m'], o['simplex_size_m']])
        n = 6 if size is None else 3

        def whole(v):
            return v if size is None else np.concatenate([v, size])

        def run(p0, scale, evals):
            p0 = np.clip(np.asarray(p0, float), lo, hi)[:n]
            simplex = np.vstack([p0, p0 + np.diag(scale * steps[:n])])
            sol = minimize(lambda v: f(whole(v)), p0, method=o['method'],
                           options={'maxfev': evals, 'initial_simplex': simplex, 'xatol': 1e-4, 'fatol': 1e-6})
            return float(sol.fun), whole(sol.x)

        starts = [np.asarray(a, float) for a in anchors]
        best = min(starts, key=f)
        if mode['quarter_start']:
            starts.append(best + np.array([0, 0, HALF_PI, 0, 0, 0]))
        sd = np.array([mode['restart_pos_m'], mode['restart_pos_m'], math.radians(mode['restart_yaw_deg']),
                       mode['restart_size_m'], mode['restart_size_m'], mode['restart_size_m']])
        while len(starts) < o['restarts']:
            start = best + sd * rng.standard_normal(6)
            if size is not None:
                start[3:] = size
            starts.append(start)
        results = [run(s, 1.0, o['max_evals_per_start']) for s in starts]
        value, p = min(results, key=lambda r: r[0])
        again = run(p, o['polish_scale'], o['polish_evals'])
        if again[0] < value:
            value, p = again
        return value, np.clip(p, lo, hi)


class Replay:
    """One configuration over one variant. ``stop_after``: last image time to process."""

    def __init__(self, inputs: RunInputs, config: dict, params: dict = PARAMS, keep_masks: bool = False):
        self.inputs, self.config, self.params = inputs, config, params
        self.keep_masks = keep_masks
        self.state: dict = {}          # track id -> {'p', 'views': {key: view}}
        self.others: list = []         # occluders as they stood after the previous step
        self.records: list = []
        self.estimates: dict = {}      # image time -> {track id: parameters}
        self.times: dict = {}          # image time -> seconds (segmentation, fit)
        self.masks: dict = {}          # (track id, view key) -> masks kept for analysis

    # ---- occluders from the method's own world estimate ----------------------------------
    def occluders(self, own: str, p_ref, cls, cam_xy) -> list:
        limit = shapes.nearest_distance(ring_of(cls, p_ref)[0], cam_xy)
        return [(ring, h) for tid, ring, h in self.others
                if tid != own and shapes.nearest_distance(ring, cam_xy) < limit]

    def snapshot_others(self, row: dict) -> list:
        oc = self.params['occluders']
        out = []
        for s in row['tracks']:
            if not s['confirmed']:
                continue
            if s['cls'] == 'person':
                out.append((s['id'], shapes.cylinder_ring(s['x'][0], s['x'][1], oc['person_diameter_m']),
                            oc['person_height_m']))
            else:
                p = self.state[s['id']]['p'] if s['id'] in self.state else np.array(s['p'], float)
                out.append((s['id'], *ring_of(s['cls'], p)))
        return out

    # ---- one view ------------------------------------------------------------------------
    def build_view(self, tid, cls, obs, image, p_prev, p_now, timing) -> dict:
        """Segmentation, valid pixels and confidence of a box when first seen."""
        cam, params = self.inputs.cam, self.params
        cfg, cc = params['segmentation'], params['confidence']
        pose, box, t = np.array(obs[0]), np.array(obs[1]), int(obs[3])
        Rcw, tcw = cam.cam_from_world(pose)
        Rcw, tcw = Rcw[0], tcw[0]
        cam_xy = np.array(cam.cam_xy(pose))
        p_ref = p_prev if p_prev is not None else p_now
        start = time.perf_counter()
        roi, window = seg.roi_mask(box, cam.W, cam.H, cfg)
        occluded = np.zeros_like(roi)
        for ring, h in self.occluders(tid, p_ref, cls, cam_xy):
            occluded |= seg.silhouette_mask(cam, Rcw, tcw, ring, h, window)
        occluded = seg.dilate(occluded, params['occluders']['dilate_px'])
        seed, reason = None, 'box_config'
        if self.config['init'] == 'projected':
            if p_prev is None:
                reason = 'first_box'
            else:
                ring, h = ring_of(cls, p_prev)
                sil = seg.silhouette_mask(cam, Rcw, tcw, ring, h, window)
                seed, reason = seg.projected_seed(sil, occluded, roi, box, window, params['projected_seed'])
        mask, _ = seg.segment(image, box, cfg, seed)
        valid = ~occluded
        mv = overlap.MaskView(mask, valid, window, cam.W, cam.H)
        timing['seg'] += time.perf_counter() - start
        view = {'t': t, 'box': box, 'pose': pose, 'Rcw': Rcw, 'tcw': tcw, 'window': window, 'mv': mv,
                'init': 'projected' if seed is not None else 'box', 'fallback': None if seed is not None else reason}
        # confidence, fixed now
        refs = [p_ref] + ([p_now] if self.config['box'] else [])
        ious = []
        for p in refs:
            ring, h = ring_of(cls, p)
            ious.append(mv.iou(shapes.silhouette(cam, Rcw, tcw, ring, h)))
        ring, h = ring_of(cls, p_ref)
        hull = shapes.silhouette(cam, Rcw, tcw, ring, h)
        full = overlap.area(overlap.clip_to_image(hull, cam.W, cam.H))
        hidden = float((shapes.fill(hull, window) & occluded).sum()) / full if full > 0 else 1.0
        m = cc['border_px']
        cut = box[0] <= m or box[1] <= m or box[2] >= cam.W - 1 - m or box[3] >= cam.H - 1 - m
        q_iou = ramp(max(ious), cc['iou_zero'], cc['iou_one'])
        s = (ramp(mv.mask_valid, cc['px_zero'], cc['px_one']) * max(0.0, 1.0 - min(1.0, hidden))
             * (cc['border_factor'] if cut else 1.0))
        view.update(c=q_iou * s, s=s, iou_ref=max(ious), hidden=hidden, cut=bool(cut),
                    iou_prev=None if p_prev is None else ious[0], valid_px=mv.mask_valid)
        if self.keep_masks:
            # both masks of the same view, for analysis only: nothing below reads them
            other = mask if seed is None else seg.segment(image, box, cfg, None)[0]
            self.masks[(tid, (t, tuple(int(v) for v in box)))] = {
                't': t, 'box': box, 'pose': pose, 'window': window, 'init': view['init'], 'fallback': view['fallback'],
                'c': view['c'], 's': view['s'], 'shape': mask.shape, 'mask': np.packbits(mask),
                'box_mask': np.packbits(other), 'p_prev': None if p_prev is None else np.array(p_prev),
                'p_now': np.array(p_now), 'occluded': np.packbits(occluded)}
        return view

    # ---- one step ------------------------------------------------------------------------
    def step(self, row, tracks, fitted):
        t = row['t']
        timing = {'seg': 0.0, 'fit': 0.0}
        selective = self.config.get('unsure', False)
        if selective:
            timing['unsure'] = 0.0
        for keep, gone in row['merges']:
            if gone in self.state and keep in self.state:
                self.state[keep]['views'].update(self.state[gone]['views'])
                del self.state[gone]
        image = None
        updates = {}
        for tid in sorted(tracks):
            k = tracks[tid]
            track = k['track']
            if not k['alive']:
                self.state.pop(tid, None)
                continue
            if track.cls not in self.params['box_classes'] or tid not in fitted:
                continue
            st = self.state.get(tid)
            p_now = np.array(track.p, float)
            p_prev = None if st is None else st['p']
            views = {} if st is None else st['views']
            new = [o for o in track.obs if (int(o[3]), tuple(int(v) for v in o[1])) not in views]
            doubt, residual, skip = None, None, False
            if selective:
                start = time.perf_counter()
                residual = fc.residual_of(track)
                doubt = unsure_test(residual, p_now, len(track.obs), self.params['unsure'])
                skip = not doubt['why']
                timing['unsure'] += time.perf_counter() - start
            if self.config['mask'] and not skip:
                for o in new:
                    if image is None:
                        image = cv2.imread(str(self.inputs.images[t]))
                    views[(int(o[3]), tuple(int(v) for v in o[1]))] = self.build_view(
                        tid, track.cls, o, image, p_prev, p_now, timing)
            else:
                for o in new:
                    views[(int(o[3]), tuple(int(v) for v in o[1]))] = None
            record = {'t': t, 'tid': tid, 'cls': track.cls, 'n_obs': len(track.obs), 'p_now': p_now,
                      'p_prev': None if p_prev is None else np.array(p_prev), 'boxed': any(int(o[3]) == t for o in new),
                      'fit': False, 'mode': None, 'gate': None, 'cbar': None, 'n_views': 0}
            if selective:
                record.update(skipped=skip, **doubt)
            p_new = p_now
            if not skip and p_prev is not None and len(track.obs) >= self.params['optimiser']['min_boxes']:
                start = time.perf_counter()
                p_new = self.fit(tid, track, views, p_prev, p_now, t, record, residual)
                timing['fit'] += time.perf_counter() - start
            if self.config['mask'] and not skip:
                key = max(k for k, view in views.items() if view is not None)
                latest = views[key]
                record.update(c=latest['c'], s=latest['s'], init=latest['init'], fallback=latest['fallback'],
                              iou_prev=latest['iou_prev'], key=key,
                              hidden=latest['hidden'], valid_px=latest['valid_px'])
            record['p'] = np.array(p_new)
            self.records.append(record)
            updates[tid] = {'p': np.array(p_new), 'views': views}
        self.state.update(updates)          # all at once: no order effect within a step
        self.others = self.snapshot_others(row)
        self.estimates[t] = {tid: s['p'] for tid, s in self.state.items()}
        self.times[t] = timing

    def fit(self, tid, track, views, p_prev, p_now, t, record, residual=None):
        params, config = self.params, self.config
        n = len(track.obs)
        young = n <= params['exploration']['young_boxes']
        fitter = Fitter(self.inputs.cam, track.cls, self.inputs.settings, config, params)
        chosen, gate, cbar = [], 0.0, 0.0
        if config['mask']:
            ordered = [views[k] for k in sorted(views) if views[k] is not None]   # skipped boxes: no view
            current = ordered[-1]
            mode_name = exploration_mode(ordered[:-1], current, young, config['explore'], params['exploration'])
            chosen = select_views(ordered, current, params['views'], params['confidence']['min_view'])
            cbar = float(np.mean([v['c'] for v in chosen])) if chosen else 0.0
            if config['box']:
                gate = ramp(cbar, params['mask_term']['gate_zero'], params['mask_term']['gate_one'])
            else:
                gate = 1.0 if chosen else 0.0
        else:
            mode_name = 'wide' if young else 'normal'
        record.update(mode=mode_name, gate=gate, cbar=cbar, n_views=len(chosen))
        if config['mask'] and gate <= 0:
            return p_now if config['box'] else np.array(p_prev)
        mode = params['exploration']['modes'][mode_name]
        if config['box'] and residual is None:
            residual = fc.residual_of(track)
        f, lo, hi = fitter.objective(residual, chosen, gate, n, p_prev, mode, young)
        size = None
        if config.get('size') == 'solver':     # round 2, B: the footprint of the solver's box fit
            size = np.array(p_now[3:6], float)
            p_prev = np.array([p_prev[0], p_prev[1], aligned_yaw(p_prev, size[0], size[1]), *size])
        anchors = [p_prev] + ([p_now] if config['box'] else [])
        rng = np.random.default_rng([params['seed'], int(t), zlib.crc32(tid.encode())])
        value, p = fitter.search(f, lo, hi, anchors, mode, rng, size)
        record.update(fit=True, value=value, value_prev=f(np.clip(p_prev, lo, hi)))
        return p

    def run(self, stop_after: int | None = None, progress: str = ''):
        rows = self.inputs.rows()
        started = time.perf_counter()
        n = 0
        for row, tracks, fitted in self.inputs.replay(rows):
            if stop_after is not None and row['t'] > stop_after:
                break
            self.step(row, tracks, fitted)
            n += 1
            if progress and n % 20 == 0:
                print(progress, n, 'images', round(time.perf_counter() - started), 's', flush=True)
        return self

    def result(self) -> dict:
        return {'config': self.config, 'records': self.records, 'estimates': self.estimates, 'times': self.times,
                'views': self.masks}


def run_one(run: str, name: str, config_id: str, params: dict = PARAMS, cache: Path = CACHE) -> str:
    config = params['configs'][config_id]
    inputs = RunInputs(Path(run), name)
    started = time.perf_counter()
    load = os.getloadavg()[0]
    # round 1 kept the analysis-only masks of its main configuration; round 2 never does
    keep = bool(config.get('main')) and 'round2' not in params
    result = Replay(inputs, config, params, keep_masks=keep).run(progress=f'{config_id} {name}').result()
    result.update(variant=name, config_id=config_id, seconds=time.perf_counter() - started,
                  load=[load, os.getloadavg()[0]])
    cache.mkdir(parents=True, exist_ok=True)
    with open(cache / f'{config_id}__{name}.pkl', 'wb') as fh:
        pickle.dump(result, fh)
    return f'{config_id} {name} done in {result["seconds"]:.0f} s'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--params', type=Path, default=HERE / 'params.json', help='params.json (round 1) or '
                                                                            'params_round2.json')
    ap.add_argument('--configs', nargs='+')
    ap.add_argument('--variants', nargs='+', help='only these variants of the chosen configurations')
    ap.add_argument('--cache', type=Path, help='default: cache/ (round 1), cache/round2/ (round 2)')
    ap.add_argument('--jobs', type=int, default=2)
    args = ap.parse_args(argv)
    if args.jobs > 2:
        ap.error('at most 2 jobs (shared machine)')
    params = json.loads(args.params.read_text())
    cache = args.cache or (CACHE / 'round2' if 'round2' in params else CACHE)
    run = str(args.run.resolve())
    # the main configuration first, so that its replication does not wait for the ablations
    jobs = [(c, v) for c in (args.configs or list(params['configs'])) for v in params['configs'][c]['variants']
            if not args.variants or v in args.variants]
    jobs.sort(key=lambda j: (not params['configs'][j[0]].get('main', False)))
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futures = [pool.submit(run_one, run, v, c, params, cache) for c, v in jobs]
        for fut in futures:
            print(fut.result(), flush=True)


if __name__ == '__main__':
    main()
