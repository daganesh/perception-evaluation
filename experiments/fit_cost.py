#!/usr/bin/env python3
"""Fit-cost diagnostic: does the solver's own cost prefer the right or the wrong yaw?

    python experiments/fit_cost.py RUN_DIR [--objects row_5 row_2 side_3 row_6]
           [--variants NAME ...] [--jobs 6] [--json OUT.json] [--out OUT.md]

EVALUATION TOOLING ONLY: it reads ground truth (true pose and size, detection
labels). Nothing here is imported by the solver.

From a recorded run (its trace and its inputs) every static track's stored boxes are
rebuilt step by step (association, births, merges, occlusion flags). The cost is the
solver's own residual function: it is captured from ``StaticTrack.fit`` itself, not
re-implemented, with the run's settings. The rebuild is checked by evaluating that
cost at each traced solution and comparing with the traced cost.

"Right" and "wrong" refer to the direction of the longer side of the footprint:
within 45 degrees of the true one, or within 45 degrees of its perpendicular. In
every optimised mode the length is constrained to be at least the width, so a
quarter turn cannot be undone by swapping the two. Three ways to evaluate the cost:

* ``fixed``: true position, size and height; the footprint as is, or turned a
  quarter. Nothing is optimised.
* ``yaw_fixed``: yaw held at the true (or true + 90 deg) value; position, length,
  width and height re-optimised with the solver's priors.
* ``half``: everything optimised, yaw confined to the 90 degree sector around the
  true (or perpendicular) direction. This is the lowest cost each orientation can
  reach, and the one that says what selection between minima could achieve.

Costs are the solver's: 0.5 * sum of squared residuals (soft-l1 box edges over the
whole history of the track, plus priors).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import least_squares

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / 'solver'), str(REPO / 'tools'), str(REPO / 'benchmark')]
from build_variants import read_jsonl  # noqa: E402
from wm_frames import wrap_angle  # noqa: E402
from worldmodel import seams  # noqa: E402
from worldmodel import static as static_mod  # noqa: E402
from worldmodel.geometry import Camera, ring_of  # noqa: E402
from worldmodel.observation import occluder_box  # noqa: E402
from worldmodel.runner import Poses  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402
from worldmodel import world as world_mod  # noqa: E402,F401  (registers every seam)

OBJECTS = ('row_5', 'row_2', 'side_3', 'row_6')
MODES = ('fixed', 'yaw_fixed', 'half')
WRONG_RAD = math.radians(45)
RECENT = 20                 # supplementary: data cost of the newest boxes only
MAX_NFEV = 200
CATEGORIES = ('wrong_cheaper', 'right_cheaper_within_margin', 'right_cheaper_beyond_margin')


# ---- the solver's own cost ------------------------------------------------------------

class _Model:
    """The attributes of a WorldModel that StaticTrack needs."""

    def __init__(self, cam, settings):
        self.cam = cam
        self.cfg = dict(settings['params'])
        self.priors = settings['priors']
        self.seams = seams.build(settings['algorithms'], self.cfg)
        self.trace = None


class _CaptureStart:
    def starts(self, track, obs, res, lo, hi):
        return [('current', track.p)]


class _NoSelection:
    def select(self, track, fits):
        return None


def residual_of(track):
    """The residual function ``StaticTrack.fit`` builds for the track's current boxes,
    without optimising or changing the track."""
    caught = {}

    def capture(res, p0, **kwargs):
        caught['res'] = res
        raise RuntimeError('capture only')

    model = track.model
    saved = model.seams, static_mod.least_squares
    model.seams = {**model.seams, 'start_generation': _CaptureStart(), 'yaw_selection': _NoSelection()}
    static_mod.least_squares = capture
    try:
        track.fit()
    finally:
        model.seams, static_mod.least_squares = saved
    return caught['res']


def cost(res, p) -> float:
    r = res(np.asarray(p, float))
    return 0.5 * float(r @ r)


def recent_data_cost(res, p, n_obs: int, window: int = RECENT) -> float:
    """Cost of the box residuals of the newest ``window`` boxes at ``p`` (no priors)."""
    r = res(np.asarray(p, float))
    r = r[4 * max(0, n_obs - window):4 * n_obs]
    return 0.5 * float(r @ r)


# ---- the two orientation hypotheses ------------------------------------------------------

def long_axis(p) -> float:
    """Direction of the longer side of a box-shaped parameter vector (x y yaw l w h)."""
    return p[2] if p[3] >= p[4] else p[2] + math.pi / 2


def yaw_error(p, true_yaw: float) -> float:
    return abs(wrap_angle(long_axis(p) - true_yaw, math.pi))


def _full(x, y, yaw, w, d, h):
    return np.array([x, y, yaw, w + d, w, h])


def _start(p, psi: float, half_width: float):
    """(x, y, yaw, w, d, h) near ``p``, its long axis forced into the sector around ``psi``."""
    x, y, _, l, w, h = p
    offset = wrap_angle(long_axis(p) - psi, math.pi)
    offset = max(-half_width + 1e-6, min(half_width - 1e-6, offset))
    short, long_ = sorted((l, w))
    return np.array([x, y, psi + offset, short, long_ - short, h])


def fit_hypothesis(res, psi: float, starts: list, half_width: float) -> dict:
    """Lowest cost over ``starts`` with the long axis at ``psi`` (``half_width`` 0: yaw
    held there) or within ``half_width`` of it. Returns cost, parameters and whether the
    yaw sits on the sector's edge."""
    lo_q = np.array([-np.inf, -np.inf, psi - half_width, 0.2, 0.0, 0.1])
    hi_q = np.array([np.inf, np.inf, psi + half_width, 2.5, 2.3, 2.5])
    free = [0, 1, 2, 3, 4, 5] if half_width > 0 else [0, 1, 3, 4, 5]
    best = None
    for p in starts:
        q = _start(p, psi, half_width) if half_width > 0 else _start(p, psi, 1e-5)
        if half_width == 0:
            q[2] = psi
        q = np.where(np.isfinite(lo_q), np.maximum(q, lo_q + 1e-9), q)
        q = np.where(np.isfinite(hi_q), np.minimum(q, hi_q - 1e-9), q)
        if half_width == 0:
            q[2] = psi

        def f(v, q=q):
            z = q.copy()
            z[free] = v
            return res(_full(*z))

        sol = least_squares(f, q[free], bounds=(lo_q[free], hi_q[free]), x_scale='jac', max_nfev=MAX_NFEV)
        if best is None or sol.cost < best[0]:
            z = q.copy()
            z[free] = sol.x
            best = (float(sol.cost), _full(*z), bool(sol.status > 0))
    c, p, converged = best
    edge = half_width > 0 and abs(abs(wrap_angle(p[2] - psi, math.pi)) - half_width) < math.radians(0.5)
    return {'cost': c, 'p': p, 'at_edge': bool(edge), 'converged': converged}


def evaluate(res, truth, solver_p, previous: dict) -> dict:
    """Costs of both hypotheses in every mode. ``truth``: (x y yaw long short h)."""
    out = {}
    for side, turn in (('right', 0.0), ('wrong', math.pi / 2)):
        psi = truth[2] + turn
        turned = np.array([truth[0], truth[1], psi, truth[3], truth[4], truth[5]])
        out[f'fixed_{side}'] = {'cost': cost(res, turned), 'p': turned}
        for mode, half in (('yaw_fixed', 0.0), ('half', math.pi / 4)):
            key = f'{mode}_{side}'
            starts = [turned, np.array(solver_p)]
            if key in previous:
                starts.append(previous[key])
            if mode == 'half':
                starts.append(out[f'yaw_fixed_{side}']['p'])
            out[key] = fit_hypothesis(res, psi, starts, half)
            previous[key] = out[key]['p']
    return out


def categorise(right: float, wrong: float, margin: float) -> str:
    """Which orientation the cost favours, in the terms of the baseline's selection."""
    if wrong <= right:
        return 'wrong_cheaper'
    return 'right_cheaper_within_margin' if wrong - right <= margin else 'right_cheaper_beyond_margin'


# ---- rebuilding the tracks from a trace -----------------------------------------------

def replay(rows: list, cam, poses, settings: dict, labels: dict):
    """Rebuild every static track from the trace. Yields ``(step row, tracks, fitted)``
    after each step: ``tracks`` id -> {track, labels, p}, ``fitted`` id -> the step's last
    fit record. ``labels``: image time -> the ground-truth id (or None) of each detection."""
    model = _Model(cam, settings)
    obs_model = model.seams['observation_model']
    tracks: dict = {}
    for row in rows:
        if row['type'] != 'step':
            continue
        t = row['t']
        pose = poses.at(t)
        dets = [{'class': c, 'bbox': b, 'confidence': conf} for c, b, conf in row['dets']]
        boxes = [np.array(d['bbox'], float) for d in dets]
        occ = [occluder_box(d) for d in dets]
        statics = {tid: k for tid, k in tracks.items() if k['alive']}
        preds = {tid: k['track'].predict(pose) for tid, k in statics.items()}
        # the association's own pairs: the step's ``matched`` is rewritten by a merge
        matched = {tid: i for entry in row['static_assoc'] for tid, i in entry['pairs']}
        confirmed = {tid: k['confirmed'] for tid, k in statics.items()}
        for tid, k in statics.items():
            if tid not in matched:
                continue
            i = matched[tid]
            others = [occ[j] for j in range(len(dets)) if j != i]
            others += [preds[o] for o in statics if o != tid and o not in matched
                       and confirmed[o] and not np.isnan(preds[o][0])]
            k['track'].add(pose, boxes[i], obs_model.flags(boxes[i], others), t, dets[i]['confidence'])
            k['labels'][t] = [labels[t][i]]
        for tid, i in row['births']:
            cls = dets[i]['class']
            if cls == 'person':
                continue
            track = static_mod.StaticTrack(tid, cls, model, pose, boxes[i], t)
            others = [occ[j] for j in range(len(dets)) if j != i]
            track.add(pose, boxes[i], obs_model.flags(boxes[i], others), t, dets[i]['confidence'])
            tracks[tid] = {'track': track, 'labels': {t: [labels[t][i]]}, 'alive': True, 'confirmed': False}
        for keep, gone in row['merges']:
            if keep not in tracks or gone not in tracks:
                continue                      # a person merge
            a, b = tracks[keep], tracks[gone]
            a['track'].obs = sorted(a['track'].obs + b['track'].obs, key=lambda o: o[3])
            a['track'].hits += b['track'].hits
            for when, ids in b['labels'].items():
                a['labels'].setdefault(when, []).extend(ids)
            b['alive'] = False
        state = {s['id']: s for s in row['tracks']}
        for tid, k in tracks.items():
            if not k['alive']:
                continue
            s = state.get(tid)
            if s is None:
                k['alive'] = False
                continue
            k['confirmed'] = s['confirmed']
            k['track'].p = np.array(s['p'], float)
            assert k['track'].hits == s['hits'], f'rebuild of {tid} at {t}: {k["track"].hits} boxes, trace {s["hits"]}'
        fitted = {f['id']: f for f in row['fits']}
        yield row, tracks, fitted


def detection_labels(session: Path, classes: set) -> dict:
    """image time -> labels of the detections the solver keeps, in its order."""
    dets = read_jsonl(session / 'input' / 'detections.jsonl')
    assoc = read_jsonl(session / 'ground_truth' / 'detection_associations.jsonl')
    return {d['timestamp_ns']: [x['gt_id'] for det, x in zip(d['detections'], a['associations'])
                                if det['class'] in classes]
            for d, a in zip(dets, assoc)}


def true_params(obj: dict) -> tuple:
    a, b, h = obj['size_m']
    return (obj['x'], obj['y'], obj['yaw'], max(a, b), min(a, b), h)


def assign_tracks(tracks: dict, wanted: tuple) -> dict:
    """gt id -> track ids whose boxes are mostly of it, the one with most boxes first."""
    out: dict = {g: [] for g in wanted}
    for tid, k in tracks.items():
        counts: dict = {}
        for ids in k['labels'].values():
            for g in ids:
                counts[g] = counts.get(g, 0) + 1
        total = sum(counts.values())
        gid, n = max(counts.items(), key=lambda x: x[1])
        if gid in out and 2 * n > total:
            out[gid].append({'track': tid, 'boxes': total, 'of_this_object': n})
    for g in out:
        out[g].sort(key=lambda r: -r['of_this_object'])
    return out


def analyse_variant(run: Path, variant: str, wanted: tuple) -> dict:
    settings = json.loads((run / 'resolved_settings.json').read_text())
    session = run / 'sessions' / variant
    cam = Camera(json.loads((session / 'input' / 'calibration.json').read_text()))
    poses = Poses(session / 'input' / 'robot_poses.jsonl')
    labels = detection_labels(session, set(settings['priors']) | {'person'})
    truth = {o['gt_id']: o for o in read_jsonl(session / 'ground_truth' / 'ground_truth.jsonl')[0]['objects']}
    rows = read_trace(run / 'variants' / variant / 'trace.jsonl.gz')
    # first pass: which track is which object
    last = None
    for item in replay(rows, cam, poses, settings, labels):
        last = item
    assigned = assign_tracks(last[1], wanted)
    main = {v[0]['track']: g for g, v in assigned.items() if v}
    margin = settings['params']['switch_margin']
    multistart = settings['params']['multistart_hits']
    series: dict = {g: [] for g in wanted}
    previous: dict = {g: {} for g in wanted}
    images: dict = {g: [] for g in wanted}
    latest: dict = {}
    rebuild_error = []
    for row, tracks, fitted in replay(rows, cam, poses, settings, labels):
        for tid, gid in main.items():
            k = tracks.get(tid)
            if k is None or not k['alive']:
                continue
            target = true_params(truth[gid])
            fit = fitted.get(tid)
            if fit is not None:
                track = k['track']
                res = residual_of(track)
                n_obs = fit['n_obs']
                solver_p = track.p
                chosen = fit['chosen']
                traced = fit['starts'][chosen]['cost'] if chosen is not None else None
                here = cost(res, solver_p)
                if traced is not None:
                    rebuild_error.append(abs(here - traced))
                ev = evaluate(res, target, solver_p, previous[gid])
                # the minima the solver's own starts reached, by orientation
                own = {'right': None, 'wrong': None}
                for s in fit['starts']:
                    if s['ok']:
                        side = 'wrong' if yaw_error(s['x'], target[2]) > WRONG_RAD else 'right'
                        own[side] = s['cost'] if own[side] is None else min(own[side], s['cost'])
                rec = {'t_s': row['t'] / 1e9, 'boxes': track.hits, 'margin': margin if track.hits > multistart else 0.0,
                       'solver_cost': here, 'solver_yaw_error_deg': math.degrees(yaw_error(solver_p, target[2])),
                       'solver_starts_right_cost': own['right'], 'solver_starts_wrong_cost': own['wrong']}
                for mode in MODES:
                    for side in ('right', 'wrong'):
                        rec[f'{mode}_{side}'] = ev[f'{mode}_{side}']['cost']
                for side in ('right', 'wrong'):
                    rec[f'half_{side}_at_edge'] = ev[f'half_{side}']['at_edge']
                    rec[f'recent_{side}'] = recent_data_cost(res, ev[f'half_{side}']['p'], n_obs)
                    rec[f'half_{side}_converged'] = ev[f'half_{side}']['converged']
                series[gid].append(rec)
                latest[gid] = len(series[gid]) - 1
            if gid in latest:
                wrong = yaw_error(k['track'].p, target[2]) > WRONG_RAD
                images[gid].append({'t_s': row['t'] / 1e9, 'wrong': bool(wrong), 'fit': latest[gid],
                                    'fresh': fit is not None})
    return {'variant': variant, 'tracks': assigned, 'series': series, 'images': images,
            'rebuild_cost_error': {'fits_compared': len(rebuild_error),
                                   'median': float(np.median(rebuild_error)) if rebuild_error else None,
                                   'max': float(np.max(rebuild_error)) if rebuild_error else None}}


def summarise(result: dict, margin: float) -> list:
    """One row per object: its wrong-yaw images split by what the cost favoured."""
    out = []
    for gid, images in result['images'].items():
        series = result['series'][gid]
        wrong = [series[i['fit']] for i in images if i['wrong']]
        row = {'variant': result['variant'], 'object': gid,
               'track': result['tracks'][gid][0]['track'] if result['tracks'][gid] else None,
               'other_tracks': [t['track'] for t in result['tracks'][gid][1:]],
               'images_tracked': len(images), 'wrong_images': len(wrong)}
        for mode in MODES:
            counts = {c: 0 for c in CATEGORIES}
            for s in wrong:
                counts[categorise(s[f'{mode}_right'], s[f'{mode}_wrong'], margin)] += 1
            row[mode] = counts
        row['half_delta_median_when_wrong'] = (float(np.median([s['half_wrong'] - s['half_right'] for s in wrong]))
                                               if wrong else None)
        beyond = [s for s in wrong if s['half_wrong'] - s['half_right'] > margin]
        row['beyond_margin_solver_starts_had_right'] = sum(s['solver_starts_right_cost'] is not None for s in beyond)
        row['beyond_margin'] = len(beyond)
        row['wrong_solver_above_best_by_margin'] = sum(
            s['solver_cost'] - min(s['half_right'], s['half_wrong']) > margin for s in wrong)
        row['wrong_recent_favours_right_by_2'] = sum(s['recent_wrong'] - s['recent_right'] > 2.0 for s in wrong)
        row['wrong_recent_favours_wrong_by_2'] = sum(s['recent_right'] - s['recent_wrong'] > 2.0 for s in wrong)
        right = [series[i['fit']] for i in images if not i['wrong']]
        row['right_images'] = len(right)
        row['right_images_wrong_cheaper_half'] = sum(s['half_wrong'] <= s['half_right'] for s in right)
        out.append(row)
    return out


def markdown(run: Path, results: list, margin: float) -> str:
    L = [f'# Fit-cost diagnostic on `{run.name}`\n',
         'Generated by `experiments/fit_cost.py`; definitions of the modes in its docstring. Cost = the '
         f'solver\'s own (captured from `StaticTrack.fit`). Selection margin {margin}.\n',
         '## Rebuild check\n',
         '| variant | fits compared | median abs cost difference | max |', '|---|---|---|---|']
    for r in results:
        e = r['rebuild_cost_error']
        L.append(f'| {r["variant"]} | {e["fits_compared"]} | {e["median"]:.4f} | {e["max"]:.4f} |')
    L += ['', '## Images with wrong yaw (over 45 deg), by what the cost favoured\n',
          'Each cell: wrong cheaper / right cheaper by at most the margin / right cheaper by more than the '
          'margin. A remembered image takes the costs of the track\'s latest fit.\n',
          '| variant | object | track (others) | wrong images / tracked | fixed | yaw_fixed | half | '
          'median half cost wrong - right |', '|---|---|---|---|---|---|---|---|']
    rows = [row for r in results for row in summarise(r, margin)]
    for x in rows:
        cells = [' / '.join(str(x[m][c]) for c in CATEGORIES) for m in MODES]
        d = x['half_delta_median_when_wrong']
        others = f' ({", ".join(x["other_tracks"])})' if x['other_tracks'] else ''
        L.append(f'| {x["variant"]} | {x["object"]} | {x["track"]}{others} | {x["wrong_images"]} / '
                 f'{x["images_tracked"]} | {cells[0]} | {cells[1]} | {cells[2]} | '
                 f'{"-" if d is None else f"{d:+.2f}"} |')
    L += ['', '## Totals over variants\n',
          '| object | wrong images | mode | wrong cheaper | right cheaper, within margin | right cheaper, beyond margin |',
          '|---|---|---|---|---|---|']
    objects = list(results[0]['images'])
    for gid in objects + ['all']:
        sel = [x for x in rows if gid in ('all', x['object'])]
        n = sum(x['wrong_images'] for x in sel)
        for m in MODES:
            c = [sum(x[m][k] for x in sel) for k in CATEGORIES]
            L.append(f'| {gid} | {n} | {m} | ' + ' | '.join(f'{v} ({v / n:.0%})' if n else '0' for v in c) + ' |')
    L += ['', '## Search and supplementary figures (wrong-yaw images, totals over variants)\n',
          '| object | right cheaper beyond margin (half) | of these, one of the solver\'s own starts ended in the right '
          'sector | solver cost above the best sector minimum by more than the margin | newest 20 boxes favour right '
          'by > 2 | newest 20 favour wrong by > 2 | images with right yaw where half says wrong is cheaper |',
          '|---|---|---|---|---|---|---|']
    for gid in objects + ['all']:
        sel = [x for x in rows if gid in ('all', x['object'])]
        s = lambda k: sum(x[k] for x in sel)  # noqa: E731
        L.append(f'| {gid} | {s("beyond_margin")} | {s("beyond_margin_solver_starts_had_right")} | '
                 f'{s("wrong_solver_above_best_by_margin")} | {s("wrong_recent_favours_right_by_2")} | '
                 f'{s("wrong_recent_favours_wrong_by_2")} | {s("right_images_wrong_cheaper_half")} of '
                 f'{s("right_images")} |')
    L += ['', '## Over time, identity variant\n',
          'Cost differences wrong - right (positive: the right orientation is cheaper), at the fit nearest each '
          'whole second.\n',
          '| object | t s | boxes | solver yaw error deg | fixed | yaw_fixed | half | half right cost | solver cost | '
          'newest 20 boxes |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in results:
        if r['variant'] != 'identity':
            continue
        for gid, series in r['series'].items():
            if not series:
                continue
            picked = sorted({min(range(len(series)), key=lambda i: abs(series[i]['t_s'] - sec))
                             for sec in range(int(series[0]['t_s']), int(series[-1]['t_s']) + 1)} | {len(series) - 1})
            for i in picked:
                s = series[i]
                L.append(f'| {gid} | {s["t_s"]:.1f} | {s["boxes"]} | {s["solver_yaw_error_deg"]:.0f} | '
                         f'{s["fixed_wrong"] - s["fixed_right"]:+.1f} | {s["yaw_fixed_wrong"] - s["yaw_fixed_right"]:+.2f} | '
                         f'{s["half_wrong"] - s["half_right"]:+.2f} | {s["half_right"]:.1f} | {s["solver_cost"]:.1f} | '
                         f'{s["recent_wrong"] - s["recent_right"]:+.2f} |')
    return '\n'.join(L) + '\n'


def _rounded(v):
    if isinstance(v, float):
        return round(v, 4)
    if isinstance(v, dict):
        return {k: _rounded(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_rounded(x) for x in v]
    return v


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path, help='a run folder of experiments/run_iteration.py (read only)')
    ap.add_argument('--objects', nargs='+', default=list(OBJECTS))
    ap.add_argument('--variants', nargs='+')
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--json', type=Path)
    ap.add_argument('--out', type=Path)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    summary = json.loads((run / 'summary.json').read_text())
    held = set(summary['inputs']['held_out_not_run'])
    variants = args.variants or list(summary['variants'])
    if held & set(variants):
        ap.error('held-out variants are never analysed')
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(analyse_variant, [run] * len(variants), variants,
                                [tuple(args.objects)] * len(variants)))
    margin = json.loads((run / 'resolved_settings.json').read_text())['params']['switch_margin']
    text = markdown(run, results, margin)
    if args.out:
        args.out.write_text(text)
    else:
        print(text)
    if args.json:
        record = {'run': run.name, 'run_commit': summary['git']['commit'], 'settings_sha256': summary['settings_sha256'],
                  'margin': margin, 'recent_window': RECENT, 'max_nfev': MAX_NFEV,
                  'summary': [row for r in results for row in summarise(r, margin)], 'variants': results}
        args.json.write_text(json.dumps(_rounded(record), separators=(',', ':')) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
