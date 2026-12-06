#!/usr/bin/env python3
"""Profile of the solver's fit cost over the detector's bottom-edge shortfall.

    python experiments/shortfall_profile/measure.py RUN_DIR --out OUT_DIR
           [--variants NAME ...] [--jobs 4]

EVALUATION TOOLING ONLY. Nothing here is imported by the solver. The profile itself
(``profile_track``) uses no ground truth; ground truth is read for the detection
labels (which object a track shows) and to measure the true shortfall of each box.

Definitions, grid and decision rule: docs/shortfall-identifiability.md section 1 and
``params.json`` beside this file (fixed before any measurement). In short: every
static track of a recorded run is rebuilt from the trace (``fit_cost.replay``); for
each value ``s`` of the grid the solver's own cost, with the predicted bottom edge
moved up by ``s`` of the box height, is minimised over the track's whole parameter
vector; the minimised costs are written per track, per time and per configuration.
``analyse.py`` sums them and applies the decision rule.

Writes ``OUT_DIR/<variant>.json``, one file per variant.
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

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'solver'), str(REPO / 'tools'), str(REPO / 'benchmark')]
import fit_cost  # noqa: E402
from build_variants import read_jsonl  # noqa: E402
from worldmodel import static as static_mod  # noqa: E402
from worldmodel.geometry import Camera, ring_of  # noqa: E402
from worldmodel.runner import Poses  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402

PARAMS = HERE / 'params.json'
TRUE_DRUM_SIDES = 64


def load_params(path: Path = PARAMS) -> dict:
    return json.loads(path.read_text())


# ---- the cost at a given shortfall ---------------------------------------------------------

class FixedShortfall:
    """The run's observation model with the bottom entry of ``shrink()`` replaced."""

    def __init__(self, base, bottom: float):
        self._base, self._bottom = base, float(bottom)

    def shrink(self):
        return [*self._base.shrink()[:3], self._bottom]

    def __getattr__(self, name):
        return getattr(self._base, name)


def is_clean(obs, cam, border_px: float) -> bool:
    """No edge flagged as possibly hidden and no edge within ``border_px`` of the image border."""
    box, flags = obs[1], obs[2]
    return not (bool(np.any(flags)) or box[0] <= border_px or box[1] <= border_px
                or box[2] >= cam.W - 1 - border_px or box[3] >= cam.H - 1 - border_px)


def residual_at(track, bottom: float, obs=None, height_prior: bool = True):
    """``(res, lo, hi)``: the residual function ``StaticTrack.fit`` builds, with the bottom
    shortfall ``bottom``, over ``obs`` (default: the track's stored boxes), and the fit's
    bounds. The track is not changed."""
    caught = {}

    def capture(res, p0, bounds=None, **kwargs):
        caught['res'], caught['bounds'] = res, bounds
        raise RuntimeError('capture only')

    model = track.model
    saved = model.seams, static_mod.least_squares, track.obs
    model.seams = {**model.seams, 'observation_model': FixedShortfall(model.seams['observation_model'], bottom),
                   'start_generation': fit_cost._CaptureStart(), 'yaw_selection': fit_cost._NoSelection()}
    static_mod.least_squares = capture
    if obs is not None:
        track.obs = list(obs)
    try:
        track.fit()
    finally:
        model.seams, static_mod.least_squares, track.obs = saved
    res = caught['res']
    lo, hi = (np.array(b, float) for b in caught['bounds'])
    if not height_prior:
        # the prior terms are the last ones: (diameter, height) or (length, width, height, yaw)
        drop = -1 if track.cls == 'drum' else -2
        full = res

        def res(p):  # noqa: F811
            return np.delete(full(p), drop)
    return res, lo, hi


def minimise(res, lo, hi, starts: list, max_nfev: int):
    """Lowest cost over the starts: ``(cost, p, converged)`` or None if no start could run."""
    best = None
    for p0 in starts:
        p0 = np.clip(np.asarray(p0, float), np.where(np.isfinite(lo), lo + 1e-6, lo), np.where(np.isfinite(hi), hi - 1e-6, hi))
        try:
            sol = least_squares(res, p0, bounds=(lo, hi), x_scale='jac', max_nfev=max_nfev)
        except Exception:
            continue
        if best is None or sol.cost < best[0]:
            best = (float(sol.cost), sol.x.copy(), bool(sol.status > 0))
    return best


def quarter_turned(p):
    x, y, yaw, l, w, h = p
    return np.array([x, y, yaw + math.pi / 2, l, w, h])


def sweep_order(grid: list, centre: float = 0.055) -> list:
    """Grid indices outwards from the value nearest ``centre``: upwards, then downwards."""
    c = int(np.argmin(np.abs(np.asarray(grid) - centre)))
    return list(range(c, len(grid))) + list(range(c - 1, -1, -1))


def profile_track(track, grid: list, obs=None, height_prior: bool = True, previous: dict | None = None,
                  max_nfev: int = 200, sweeps: int = 2, quarter: bool = True) -> dict:
    """Minimised cost of ``track`` at every grid value. No ground truth.

    ``previous``: grid index -> minimiser found at an earlier time (offered as a start).
    Returns ``{'cost': [...], 'p': [...], 'converged': [...]}`` in grid order."""
    previous = previous or {}
    n = len(grid)
    found: list = [None] * n
    functions = [residual_at(track, s, obs, height_prior) for s in grid]
    base = [np.array(track.p, float)]
    if quarter and track.cls != 'drum':
        base.append(quarter_turned(track.p))

    def run(i, extra):
        res, lo, hi = functions[i]
        got = minimise(res, lo, hi, extra, max_nfev)
        if got is not None and (found[i] is None or got[0] < found[i][0]):
            found[i] = got

    order = sweep_order(grid)
    c = order[0]
    for i in order:                                   # outwards from the solver's value
        starts = list(base)
        towards = i - 1 if i > c else i + 1
        if i != c and found[towards] is not None:
            starts.append(found[towards][1])
        if i in previous:
            starts.append(previous[i])
        run(i, starts)
    for _ in range(sweeps - 1):                       # and back inwards from both ends
        for i in range(1, n):
            if found[i - 1] is not None:
                run(i, [found[i - 1][1]])
        for i in range(n - 2, -1, -1):
            if found[i + 1] is not None:
                run(i, [found[i + 1][1]])
    return {'cost': [None if f is None else f[0] for f in found],
            'p': [None if f is None else [float(v) for v in f[1]] for f in found],
            'converged': [None if f is None else f[2] for f in found]}


# ---- what a track has seen ------------------------------------------------------------------

def range_seen(track) -> tuple:
    """(nearest, farthest) distance from the camera centre to the track's current position
    estimate over its stored boxes. No ground truth."""
    d = [math.hypot(*(np.array(track.cam.cam_xy(o[0])) - track.p[:2])) for o in track.obs]
    return (min(d), max(d)) if d else (None, None)


def true_ring(obj: dict):
    a, b, h = obj['size_m']
    if obj['class'] == 'drum':
        ang = np.arange(TRUE_DRUM_SIDES) * 2 * math.pi / TRUE_DRUM_SIDES
        return np.array([obj['x'], obj['y']]) + 0.25 * (a + b) * np.stack([np.cos(ang), np.sin(ang)], 1), h
    return ring_of(obj['class'], np.array([obj['x'], obj['y'], obj['yaw'], max(a, b), min(a, b), h]))


def true_shortfall(cam, obs, obj: dict, inside_px: float):
    """(true bottom - box bottom) / true height of one stored box against the true prism,
    or None if the true projection is not ``inside_px`` inside the image on every side."""
    ring, h = true_ring(obj)
    Rcw, tcw = cam.cam_from_world(np.array(obs[0]))
    # unclipped test: the prism clipped to the image must not touch the margin
    full = cam.project_prism(Rcw, tcw, ring, h)[0]
    if np.any(np.isnan(full)):
        return None
    if (full[0] < inside_px or full[1] < inside_px or full[2] > cam.W - 1 - inside_px
            or full[3] > cam.H - 1 - inside_px or full[3] - full[1] < 1):
        return None
    return float((full[3] - obs[1][3]) / (full[3] - full[1]))


def majority_label(labels: dict):
    """(gt id or None, boxes of it, labelled boxes in all): the object most boxes are of,
    if more than half of them are."""
    counts: dict = {}
    for ids in labels.values():
        for g in ids:
            counts[g] = counts.get(g, 0) + 1
    total = sum(counts.values())
    if not counts:
        return None, 0, 0
    gid, n = max(counts.items(), key=lambda x: (x[1], str(x[0])))
    return (gid if gid is not None and 2 * n > total else None), n, total


def truth_boxes(k: dict, objects: dict, cam, border_px: float, inside_px: float) -> list:
    """True shortfall of every clean stored box that carries the track's majority label."""
    gid, _, _ = majority_label(k['labels'])
    if gid is None or gid not in objects:
        return []
    out = []
    for o in k['track'].obs:
        if k['labels'].get(o[3]) != [gid] or not is_clean(o, cam, border_px):
            continue
        v = true_shortfall(cam, o, objects[gid], inside_px)
        if v is not None:
            out.append(v)
    return out


# ---- one variant ----------------------------------------------------------------------------

def checkpoint_steps(n_steps: int, fractions: list) -> dict:
    """step index -> fraction, for image index ceil(f * N) - 1."""
    return {max(0, math.ceil(f * n_steps - 1e-9) - 1): f for f in fractions}


def measure_variant(run: Path, variant: str, params: dict, progress: bool = False) -> dict:
    settings = json.loads((run / 'resolved_settings.json').read_text())
    session = run / 'sessions' / variant
    cam = Camera(json.loads((session / 'input' / 'calibration.json').read_text()))
    poses = Poses(session / 'input' / 'robot_poses.jsonl')
    labels = fit_cost.detection_labels(session, set(settings['priors']) | {'person'})
    objects = {o['gt_id']: o for o in read_jsonl(session / 'ground_truth' / 'ground_truth.jsonl')[0]['objects']
               if not o['moving']}
    rows = read_trace(run / 'variants' / variant / 'trace.jsonl.gz')
    n_steps = sum(r['type'] == 'step' for r in rows)
    grid = params['grid']
    marks = checkpoint_steps(n_steps, params['time_fractions'])
    configs = params['configurations']
    border = params['clean_box']['border_px']
    opt = params['optimiser']
    previous: dict = {}
    checkpoints, rebuild = [], []
    for index, (row, tracks, fitted) in enumerate(fit_cost.replay(rows, cam, poses, settings, labels)):
        for tid, fit in fitted.items():             # the rebuild check, at the run's own shortfall
            k = tracks.get(tid)
            if k is None or not k['alive'] or fit['chosen'] is None:
                continue
            traced = fit['starts'][fit['chosen']]['cost']
            rebuild.append(abs(fit_cost.cost(fit_cost.residual_of(k['track']), k['track'].p) - traced))
        if index not in marks:
            continue
        fraction = marks[index]
        last = fraction == max(params['time_fractions'])
        entry = {'fraction': fraction, 'image': index, 't_s': row['t'] / 1e9, 'tracks': []}
        for tid, k in tracks.items():
            track = k['track']
            if not k['alive'] or (params['tracks']['confirmed_only'] and not k['confirmed']) \
                    or len(track.obs) < params['tracks']['min_boxes']:
                continue
            clean = [o for o in track.obs if is_clean(o, cam, border)]
            near, far = range_seen(track)
            gid, of_it, labelled = majority_label(k['labels'])
            rec = {'id': tid, 'cls': track.cls, 'boxes': len(track.obs), 'clean_boxes': len(clean),
                   'solver_p': [float(v) for v in track.p], 'range_near_m': near, 'range_far_m': far,
                   'object': gid, 'boxes_of_object': of_it, 'labelled_boxes': labelled, 'profiles': {}}
            for name, c in configs.items():
                times = params['time_fractions'] if c['time_fractions'] == 'all' else c['time_fractions']
                if fraction not in times:
                    continue
                obs = None
                if c['boxes'] == 'clean':
                    if len(clean) < params['tracks']['min_boxes']:
                        continue
                    obs = clean
                prof = profile_track(track, grid, obs, c['height_prior'], previous.get((tid, name)),
                                     opt['max_nfev'], opt['sweeps'], opt['quarter_turn_start'])
                previous[(tid, name)] = {i: np.array(p) for i, p in enumerate(prof['p']) if p is not None}
                if not last:
                    del prof['p']
                rec['profiles'][name] = prof
            if last:
                rec['true_shortfalls'] = truth_boxes(k, objects, cam, border,
                                                     params['truth']['true_projection_inside_image_px'])
            entry['tracks'].append(rec)
        checkpoints.append(entry)
        if progress:
            print(f'{variant}: {fraction:.0%} ({len(entry["tracks"])} tracks)', file=sys.stderr, flush=True)
    return {'variant': variant, 'images': n_steps, 'grid': grid,
            'run_shortfall': settings['params']['shrink'][3], 'checkpoints': checkpoints,
            'rebuild_cost_error': {'fits_compared': len(rebuild),
                                   'median': float(np.median(rebuild)) if rebuild else None,
                                   'max': float(np.max(rebuild)) if rebuild else None}}


def _rounded(v, nd=5):
    if isinstance(v, float):
        return round(v, nd)
    if isinstance(v, dict):
        return {k: _rounded(x, nd) for k, x in v.items()}
    if isinstance(v, list):
        return [_rounded(x, nd) for x in v]
    return v


def _job(args):
    run, variant, params, out = args
    result = measure_variant(run, variant, params, progress=True)
    (out / f'{variant}.json').write_text(json.dumps(_rounded(result), separators=(',', ':')) + '\n')
    return variant


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path, help='a run folder of experiments/run_iteration.py (read only)')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--variants', nargs='+')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--params', type=Path, default=PARAMS)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    params = load_params(args.params)
    summary = json.loads((run / 'summary.json').read_text())
    held = set(summary['inputs']['held_out_not_run'])
    variants = args.variants or list(summary['variants'])
    if held & set(variants):
        ap.error('held-out variants are never analysed')
    args.out.mkdir(parents=True, exist_ok=True)
    meta = {'run': run.name, 'run_commit': summary['git']['commit'], 'settings_sha256': summary['settings_sha256'],
            'params': params, 'variants': variants}
    (args.out / '_meta.json').write_text(json.dumps(meta, indent=1) + '\n')
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for v in pool.map(_job, [(run, v, params, args.out) for v in variants]):
            print('done', v, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
