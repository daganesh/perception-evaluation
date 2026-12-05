#!/usr/bin/env python3
"""Candidates refitted with a changed cost.

    refit.py RUN_DIR --variants identity [--modes C1 C1t] [--modes F1 F2] [--jobs 2]

* C1 (pre-declared, image-free): an edge that a predicted occluder moves by more than
  ``moved_edge_px`` is compared two-sided with the predicted *visible* box.
* C1t: the same with the true occluders (upper bound).
* F1 (exploratory): the box fit plus a silhouette-contour term; F2: contour and priors only.

Writes experiments/results/image_feasibility_refit_<modes>.{json,md}.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path
import pickle
import time

import cv2
import numpy as np

import shapes
import views as V
from common import CACHE, PARAMS, RESULTS, Variant, fc, true_params, yaw_error
from evaluate import object_images, rounded, sets, summarise, markdown, WRONG_RAD
from hypotheses import candidate_starts, obs_key
from worldmodel.geometry import ring_of

OC = PARAMS['occlusion_aware_cost']
CF = PARAMS['contour_fit']
REFIT_NFEV = 60


def softl1(r, fs):
    return fs * np.sign(r) * np.sqrt(2 * (np.sqrt(1 + (r / fs) ** 2) - 1))


def visible_prediction(cam, Rcw, tcw, cls, p, occluders, shrink):
    ring, h = ring_of(cls, p)
    hull = shapes.silhouette(cam, Rcw, tcw, ring, h)
    if len(hull) < 3:
        return None
    hull = shapes.clip_to_rect(hull, cam.W, cam.H)
    if len(hull) < 3:
        return None
    box = shapes.visible_box(hull, occluders)
    if box is None:
        return None
    w, hh = box[2] - box[0], box[3] - box[1]
    return box + np.array([shrink[0] * w, shrink[1] * hh, -shrink[2] * w, -shrink[3] * hh])


class OcclusionAware:
    """The solver's residual with predicted (or true) occluders taken into the predicted box."""

    def __init__(self, variant, rec, views, gid, truth_occluders: bool):
        self.variant, self.rec, self.views, self.gid, self.true = variant, rec, views, gid, truth_occluders
        self.cache = {}

    def affected(self, key):
        """(occluder hulls, moved edges) of one box, decided once at the solver's estimate."""
        if key not in self.cache:
            cam, view = self.variant.cam, self.views[key]
            shrink = self.variant.settings['params']['shrink']
            if self.true:
                cam_xy = np.array(cam.cam_xy(view['pose']))
                rings = V.true_occluders(self.variant, self.gid, key[0], cam_xy)
            else:
                rings = view['causal_occluders']
            hulls = [shapes.silhouette(cam, view['Rcw'], view['tcw'], r, h) for r, h in rings]
            hulls = [h for h in hulls if len(h) >= 3]
            p = self.rec['obs'][key]['p_then']
            moved = np.zeros(4, bool)
            if hulls:
                a = visible_prediction(cam, view['Rcw'], view['tcw'], self.rec['cls'], p, [], shrink)
                b = visible_prediction(cam, view['Rcw'], view['tcw'], self.rec['cls'], p, hulls, shrink)
                if a is not None and b is not None:
                    moved = np.abs(a - b) > OC['moved_edge_px']
            self.cache[key] = (hulls, moved)
        return self.cache[key]

    def wrap(self, res, track):
        cam = self.variant.cam
        cfg = self.variant.settings['params']
        obs = track.obs
        assert len(obs) <= cfg['max_obs']
        boxes = np.array([o[1] for o in obs])
        sig = track.model.seams['observation_model'].sigmas(boxes, np.array([o[2] for o in obs]),
                                                            np.array([o[4] for o in obs], float))
        todo = []
        for i, o in enumerate(obs):
            hulls, moved = self.affected(obs_key(o))
            if moved.any():
                todo.append((i, hulls, moved, self.views[obs_key(o)]))

        def modified(p):
            r = res(p).copy()
            for i, hulls, moved, view in todo:
                vis = visible_prediction(cam, view['Rcw'], view['tcw'], self.rec['cls'], p, hulls, cfg['shrink'])
                raw = np.full(4, 5.0) if vis is None else (vis - boxes[i]) / sig[i]
                r[4 * i:4 * i + 4][moved] = softl1(raw, cfg['f_scale'])[moved]
            return r
        return modified, len(todo)


class Contour:
    """The solver's residual with a silhouette-contour term on a subset of the views."""

    def __init__(self, variant, rec, views, only: bool):
        self.variant, self.rec, self.views, self.only = variant, rec, views, only
        self.cache = {}

    def prepared(self, key):
        """Observed contour points (image coordinates) and the distance map to them."""
        if key not in self.cache:
            view = self.views[key]
            mask = view['mask'].astype(np.uint8)
            found, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            out = None
            if found:
                pts = np.concatenate([c.reshape(-1, 2) for c in found])
                x0, y0, x1, y1 = view['window']
                dc = V._dilate(view['dc_causal'], 2)
                u, v = pts[:, 0] + x0, pts[:, 1] + y0
                keep = ((u >= 2) & (u <= self.variant.cam.W - 3) & (v >= 2) & (v <= self.variant.cam.H - 3)
                        & ~dc[pts[:, 1], pts[:, 0]])
                pts = pts[keep]
                if len(pts) >= 15:
                    canvas = np.full(mask.shape, 255, np.uint8)
                    canvas[pts[:, 1], pts[:, 0]] = 0
                    dist = np.minimum(cv2.distanceTransform(canvas, cv2.DIST_L2, 5), CF['truncate_px'])
                    n = CF['observed_points']
                    pick = pts[np.linspace(0, len(pts) - 1, n).astype(int)] + (x0, y0)
                    out = (pick.astype(float), dist)
            self.cache[key] = out
        return self.cache[key]

    def term(self, view, prepared, p):
        cam = self.variant.cam
        points, dist = prepared
        n_pred, trunc = CF['predicted_points'], CF['truncate_px']
        ring, h = ring_of(self.rec['cls'], p)
        hull = shapes.silhouette(cam, view['Rcw'], view['tcw'], ring, h)
        if len(hull) >= 3:
            hull = shapes.clip_to_rect(hull, cam.W, cam.H)
        if len(hull) < 3:
            return np.full(len(points) + n_pred, trunc)
        a, d = hull, np.roll(hull, -1, 0) - hull
        f = np.clip(((points[:, None, :] - a) * d).sum(2) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
        to_pred = np.sqrt((((a + f[..., None] * d) - points[:, None, :]) ** 2).sum(2)).min(1)
        length = np.linalg.norm(d, axis=1)
        cum = np.r_[0, np.cumsum(length)]
        s = (np.arange(n_pred) + 0.5) / n_pred * cum[-1]
        k = np.clip(np.searchsorted(cum, s, side='right') - 1, 0, len(a) - 1)
        q = a[k] + ((s - cum[k]) / np.maximum(length[k], 1e-12))[:, None] * d[k]
        x0, y0, x1, y1 = view['window']
        lx, ly = q[:, 0] - x0, q[:, 1] - y0
        inside = (lx >= 0) & (lx <= x1 - x0) & (ly >= 0) & (ly <= y1 - y0)
        cx, cy = np.clip(lx, 0, x1 - x0), np.clip(ly, 0, y1 - y0)
        ix, iy = np.minimum(cx.astype(int), max(0, x1 - x0 - 1)), np.minimum(cy.astype(int), max(0, y1 - y0 - 1))
        fx, fy = cx - ix, cy - iy
        jx, jy = np.minimum(ix + 1, x1 - x0), np.minimum(iy + 1, y1 - y0)
        value = ((1 - fy) * ((1 - fx) * dist[iy, ix] + fx * dist[iy, jx])
                 + fy * ((1 - fx) * dist[jy, ix] + fx * dist[jy, jx]))
        value = np.where(inside, value, trunc)
        ignored = view['dc_causal'][np.rint(cy).astype(int), np.rint(cx).astype(int)] & inside
        on_border = (q[:, 0] < 1) | (q[:, 0] > cam.W - 2) | (q[:, 1] < 1) | (q[:, 1] > cam.H - 2)
        value = np.where(ignored | on_border, 0.0, value)
        return np.r_[to_pred.clip(max=trunc), value]

    def wrap(self, res, track):
        fs = self.variant.settings['params']['f_scale']
        keys = [obs_key(o) for o in track.obs]
        if len(keys) > CF['max_views']:
            keys = [keys[i] for i in np.linspace(0, len(keys) - 1, CF['max_views']).astype(int)]
        todo = [(self.views[k], self.prepared(k)) for k in keys if self.prepared(k) is not None]
        n_box = 4 * len(track.obs)

        def modified(p):
            r = res(p)
            if self.only:
                r = r.copy()
                r[:n_box] = 0
            parts = [r]
            for view, prepared in todo:
                d = self.term(view, prepared, p)
                w = math.sqrt(CF['weight_per_view_in_edges'] / len(d))
                parts.append(w * softl1(d / CF['sigma_px'], fs))
            return np.concatenate(parts)
        return modified, len(todo)


def refit_object(run: str, name: str, gid: str, modes: list):
    variant = Variant(Path(run), name)
    with open(CACHE / f'{name}.pkl', 'rb') as fh:
        rec = pickle.load(fh)['objects'][gid]
    with open(CACHE / f'{name}.views.pkl', 'rb') as fh:
        views = pickle.load(fh)[gid]
    if not rec['images']:
        return gid, {}
    order = {t: i for i, t in enumerate(sorted(variant.images))}
    fc.MAX_NFEV = REFIT_NFEV
    tools = {'C1': lambda: OcclusionAware(variant, rec, views, gid, False),
             'C1t': lambda: OcclusionAware(variant, rec, views, gid, True),
             'F1': lambda: Contour(variant, rec, views, False),
             'F2': lambda: Contour(variant, rec, views, True)}
    out = {}
    for mode in modes:
        every = OC['evaluate_every_images'] if mode.startswith('C') else CF['evaluate_every_images']
        wanted = {im['fit'] for im in rec['images'] if order[im['t']] % every == 0}
        tool = tools[mode]()
        previous, done, started, used = [], {}, time.perf_counter(), 0
        index = -1
        for row, tracks, fitted in fc.replay(variant.rows(), variant.cam, variant.poses, variant.settings,
                                             variant.labels):
            k = tracks.get(rec['track'])
            if k is None or not k['alive'] or rec['track'] not in fitted:
                continue
            index += 1
            if index not in wanted:
                continue
            f = rec['fits'][index]
            res, n = tool.wrap(fc.residual_of(k['track']), k['track'])
            used += n
            sectors = {}
            base = fc.long_axis(f['solver_p'])
            for side, psi in (('keep', base), ('turn', base + math.pi / 2)):
                starts = [np.array(f[side]['p'])] + candidate_starts(f['solver_p'], psi, previous)[-2:]
                s = fc.fit_hypothesis(res, psi, starts, math.pi / 4)
                sectors[side] = {'p': s['p'], 'cost': s['cost']}
            previous = [sectors['keep']['p'], sectors['turn']['p']]
            done[index] = sectors
        out[mode] = {'every': every, 'fits': done, 'views_changed_total': used, 'seconds': time.perf_counter() - started}
        print(gid, mode, len(done), 'fits', round(out[mode]['seconds']), 's, changed views', used, flush=True)
    return gid, out


def evaluate_mode(variant, name, mode, results):
    """The pre-declared tallies restricted to the evaluated images, and position errors."""
    with open(CACHE / f'{name}.pkl', 'rb') as fh:
        cache = pickle.load(fh)
    order = {t: i for i, t in enumerate(sorted(variant.images))}
    rows, positions = [], {}
    base = object_images(variant, name)
    for r in base:
        data = results.get(r['gid'], {}).get(mode)
        if not data or order[r['t']] % data['every'] or not r['usable']:
            continue
        sectors = data['fits'][r['fit']]
        truth = variant.truth[r['gid']]
        fit = cache['objects'][r['gid']]['fits'][r['fit']]
        right = [s for s in ('keep', 'turn') if yaw_error(sectors[s]['p'], truth['yaw']) <= WRONG_RAD]
        picked = 'keep' if sectors['keep']['cost'] <= sectors['turn']['cost'] else 'turn'
        row = dict(r)
        row[mode] = None if len(right) != 1 else ('right' if picked == right[0] else 'wrong')
        rows.append(row)
        old_right = [s for s in ('keep', 'turn') if yaw_error(fit[s]['p'], truth['yaw']) <= WRONG_RAD][0]
        old_picked = 'keep' if fit['keep']['cost'] <= fit['turn']['cost'] else 'turn'
        xy = np.array([truth['x'], truth['y']])
        err = lambda p: float(np.hypot(*(p[:2] - xy)))  # noqa: E731
        image = next(i for i in cache['objects'][r['gid']]['images'] if i['t'] == r['t'])
        positions.setdefault(r['gid'], []).append(
            (err(image['solver_p']), err(fit[old_picked]['p']), err(sectors[picked]['p']),
             err(fit[old_right]['p']), err(sectors[right[0]]['p']) if len(right) == 1 else float('nan')))
    keys = ('it000', 'box_cost_pick', 'refit_pick', 'box_right_candidate', 'refit_right_candidate')
    pos = {g: dict(zip(keys, np.nanmean(np.array(v), 0).tolist())) for g, v in positions.items()}
    every = np.concatenate([np.array(v) for v in positions.values()])
    pos['all'] = dict(zip(keys, np.nanmean(every, 0).tolist()))
    summary = summarise(rows, ('cost', 'S1', 'S2', mode))
    return summary, pos


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variants', nargs='+', default=['identity'])
    ap.add_argument('--modes', nargs='+', default=['C1', 'C1t'])
    ap.add_argument('--jobs', type=int, default=2)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    tag = '_'.join(args.modes)
    record = {'run': run.name, 'modes': args.modes, 'max_nfev': REFIT_NFEV, 'variants': {}}
    L = [f'# Refitted candidates ({", ".join(args.modes)})\n', 'Generated by `experiments/image_feasibility/refit.py`.\n']
    for name in args.variants:
        variant = Variant(run, name)
        objects = variant.box_objects()
        n = len(objects)
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            results = dict(pool.map(refit_object, [str(run)] * n, [name] * n, objects, [args.modes] * n))
        with open(CACHE / f'{name}.refit_{tag}.pkl', 'wb') as fh:
            pickle.dump(results, fh)
        entry = {}
        for mode in args.modes:
            summary, pos = evaluate_mode(variant, name, mode, results)
            seconds = sum(r.get(mode, {}).get('seconds', 0) for r in results.values())
            fits = sum(len(r.get(mode, {}).get('fits', {})) for r in results.values())
            entry[mode] = {'selectors': summary, 'position_m': pos, 'seconds': seconds, 'fits': fits}
            L.append(markdown(summary, f'`{name}`, {mode} (images evaluated for {mode} only)', ('cost', 'S1', 'S2', mode)))
            L.append('Static position error, m, mean over those images:\n\n| object | it000 | cheaper box candidate | '
                     f'cheaper {mode} candidate | right box candidate | right {mode} candidate |\n|---|---|---|---|---|---|\n'
                     + ''.join(f'| {g} | ' + ' | '.join(f'{v:.3f}' for v in r.values()) + ' |\n' for g, r in pos.items()))
            L.append(f'Cost: {seconds / max(1, fits):.1f} s per fit step (both candidates, up to {REFIT_NFEV} evaluations).\n')
        record['variants'][name] = entry
    (RESULTS / f'image_feasibility_refit_{tag}.json').write_text(json.dumps(rounded(record), separators=(',', ':')) + '\n')
    (RESULTS / f'image_feasibility_refit_{tag}.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
