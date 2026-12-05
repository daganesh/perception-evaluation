#!/usr/bin/env python3
"""The mask-overlap pose fit, replayed causally and closed loop over a recorded run.

    method.py RUN_DIR [--configs NAME ...] [--jobs 2]

Definitions: docs/mask-overlap-fit.md section 1; parameters: params.json. Reads the run's
inputs and trace only (never ground truth). Writes cache/<config>__<variant>.pkl.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import math
from pathlib import Path
import pickle
import time
import zlib

import cv2
import numpy as np
from scipy.optimize import minimize

from common import CACHE, PARAMS, RunInputs, fc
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

        def f(p):
            q = np.clip(p, lo, hi)
            total = 1e4 * float(((p - q) ** 2).sum())
            if self.config['box']:
                r = residual(q)
                total += 0.5 * float(r @ r)
            else:
                total += prior_cost(q, self.prior, self.yaw_sigma)
            total += time_cost(q, prev, mode, self.params['priors_in_time'], not young)
            if use_mask:
                miss = np.array([1.0 - self.mask_iou(v, q) for v in views])
                total += weight * float(conf @ miss) / float(conf.sum())
            return total
        return f, lo, hi

    def search(self, f, lo, hi, anchors: list, mode: dict, rng) -> tuple:
        """Lowest value over the starts, each by Nelder-Mead; then a smaller second pass."""
        o = self.params['optimiser']
        steps = np.array([o['simplex_pos_m'], o['simplex_pos_m'], math.radians(o['simplex_yaw_deg']),
                          o['simplex_size_m'], o['simplex_size_m'], o['simplex_size_m']])

        def run(p0, scale, evals):
            p0 = np.clip(np.asarray(p0, float), lo, hi)
            simplex = np.vstack([p0, p0 + np.diag(scale * steps)])
            sol = minimize(f, p0, method=o['method'], options={'maxfev': evals, 'initial_simplex': simplex,
                                                                'xatol': 1e-4, 'fatol': 1e-6})
            return float(sol.fun), sol.x

        starts = [np.asarray(a, float) for a in anchors]
        best = min(starts, key=f)
        if mode['quarter_start']:
            starts.append(best + np.array([0, 0, HALF_PI, 0, 0, 0]))
        sd = np.array([mode['restart_pos_m'], mode['restart_pos_m'], math.radians(mode['restart_yaw_deg']),
                       mode['restart_size_m'], mode['restart_size_m'], mode['restart_size_m']])
        while len(starts) < o['restarts']:
            starts.append(best + sd * rng.standard_normal(6))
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
            if self.config['mask']:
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
            p_new = p_now
            if p_prev is not None and len(track.obs) >= self.params['optimiser']['min_boxes']:
                start = time.perf_counter()
                p_new = self.fit(tid, track, views, p_prev, p_now, t, record)
                timing['fit'] += time.perf_counter() - start
            if self.config['mask']:
                latest = views[max(views)]
                record.update(c=latest['c'], s=latest['s'], init=latest['init'], fallback=latest['fallback'],
                              iou_prev=latest['iou_prev'], key=max(views),
                              hidden=latest['hidden'], valid_px=latest['valid_px'])
            record['p'] = np.array(p_new)
            self.records.append(record)
            updates[tid] = {'p': np.array(p_new), 'views': views}
        self.state.update(updates)          # all at once: no order effect within a step
        self.others = self.snapshot_others(row)
        self.estimates[t] = {tid: s['p'] for tid, s in self.state.items()}
        self.times[t] = timing

    def fit(self, tid, track, views, p_prev, p_now, t, record):
        params, config = self.params, self.config
        n = len(track.obs)
        young = n <= params['exploration']['young_boxes']
        fitter = Fitter(self.inputs.cam, track.cls, self.inputs.settings, config, params)
        chosen, gate, cbar = [], 0.0, 0.0
        if config['mask']:
            ordered = [views[k] for k in sorted(views)]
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
        residual = fc.residual_of(track) if config['box'] else None
        f, lo, hi = fitter.objective(residual, chosen, gate, n, p_prev, mode, young)
        anchors = [p_prev] + ([p_now] if config['box'] else [])
        rng = np.random.default_rng([params['seed'], int(t), zlib.crc32(tid.encode())])
        value, p = fitter.search(f, lo, hi, anchors, mode, rng)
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


def run_one(run: str, name: str, config_id: str) -> str:
    config = PARAMS['configs'][config_id]
    inputs = RunInputs(Path(run), name)
    started = time.perf_counter()
    result = Replay(inputs, config, keep_masks=bool(config.get('main'))).run(progress=f'{config_id} {name}').result()
    result.update(variant=name, config_id=config_id, seconds=time.perf_counter() - started)
    CACHE.mkdir(exist_ok=True)
    with open(CACHE / f'{config_id}__{name}.pkl', 'wb') as fh:
        pickle.dump(result, fh)
    return f'{config_id} {name} done in {result["seconds"]:.0f} s'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--configs', nargs='+', default=list(PARAMS['configs']))
    ap.add_argument('--jobs', type=int, default=2)
    args = ap.parse_args(argv)
    if args.jobs > 2:
        ap.error('at most 2 jobs (shared machine)')
    run = str(args.run.resolve())
    # the main configuration first, so that its replication does not wait for the ablations
    jobs = [(c, v) for c in args.configs for v in PARAMS['configs'][c]['variants']]
    jobs.sort(key=lambda j: (not PARAMS['configs'][j[0]].get('main', False)))
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futures = [pool.submit(run_one, run, v, c) for c, v in jobs]
        for fut in futures:
            print(fut.result(), flush=True)


if __name__ == '__main__':
    main()
