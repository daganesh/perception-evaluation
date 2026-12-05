#!/usr/bin/env python3
"""EVALUATION ONLY (reads ground truth to name the object): why does a track of round 1
keep a footprint that the box fit gives up?

    diagnose_size.py RUN_DIR --cache ROUND1_CACHE [--object back_3]

No new run of the method. At every recorded fit step of the object's main track the round-1 objective is
rebuilt from the cached records and masks, checked against the recorded objective values,
and split into its terms at two points: the method's recorded estimate and ``it000``'s
recorded box-fit estimate of that step (which was one of the search's starts). Also, the solver's
box cost alone is optimised from both points (as experiments/fit_cost.py does). Writes
experiments/results/mask_fit_round2_diag_size.{json,md}.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import pickle

import numpy as np
from scipy.optimize import least_squares

from analyse import Truth, judge, object_images, table, unpack
from common import PARAMS, RESULTS, fc
import method
import overlap

HALF_PI = math.pi / 2
RUNS = (('box_opt', 'identity'), ('comb_proj', 'identity'), ('comb_proj', 'noise_s0'), ('comb_proj', 'later_start_a'))


def time_terms(p, prev, mode, sizes, with_size):
    """(position and yaw part, size part) of method.time_cost, same naming chosen."""
    pos = ((p[0] - prev[0]) ** 2 + (p[1] - prev[1]) ** 2) / mode['pos_sigma_m'] ** 2
    sy = math.radians(mode['yaw_sigma_deg'])
    options = []
    for yaw, l, w in ((p[2], p[3], p[4]), (p[2] + HALF_PI, p[4], p[3])):
        a = (method.wrap(yaw - prev[2], math.pi) / sy) ** 2
        b = 0.0
        if with_size:
            b = (((l - prev[3]) / sizes['size_sigma_m']) ** 2 + ((w - prev[4]) / sizes['size_sigma_m']) ** 2
                 + ((p[5] - prev[5]) / sizes['height_sigma_m']) ** 2)
        options.append((a + b, a, b))
    _, a, b = min(options)
    return 0.5 * (pos + a), 0.5 * b


def views_of(cam, result, tid, upto_t):
    """The track's stored views at a step, rebuilt from the kept masks (comb_proj only)."""
    out = {}
    for (own, key), w in result['views'].items():
        if own != tid or w['t'] > upto_t:
            continue
        shape = w['shape']
        Rcw, tcw = cam.cam_from_world(w['pose'])
        out[key] = {'t': w['t'], 'pose': w['pose'], 'Rcw': Rcw[0], 'tcw': tcw[0], 'c': w['c'],
                    'mv': overlap.MaskView(unpack(w['mask'], shape), ~unpack(w['occluded'], shape), w['window'],
                                           cam.W, cam.H)}
    return [out[k] for k in sorted(out)]


def diagnose(run, cache, config_id, name, gid):
    v = Truth(run, name)
    result = pickle.load(open(cache / f'{config_id}__{name}.pkl', 'rb'))
    config = result['config']
    counts = {}
    for r in judge(v, object_images(v, 'all'), result['estimates']):
        if r['gid'] == gid:
            counts[r['tid']] = counts.get(r['tid'], 0) + 1
    tid = max(counts, key=counts.get)
    records = {r['t']: r for r in result['records'] if r['tid'] == tid}
    young_boxes = PARAMS['exploration']['young_boxes']
    steps, errors = [], []
    for row, tracks, fitted in v.replay(v.trace_rows):
        r = records.get(row['t'])
        if r is None or not r['fit']:
            continue
        track = tracks[tid]['track']
        n = len(track.obs)
        young = n <= young_boxes
        mode = PARAMS['exploration']['modes'][r['mode']]
        fitter = method.Fitter(v.cam, track.cls, v.settings, config, PARAMS)
        chosen = []
        if config['mask']:
            ordered = views_of(v.cam, result, tid, row['t'])
            chosen = method.select_views(ordered, ordered[-1], PARAMS['views'], PARAMS['confidence']['min_view'])
        residual = fc.residual_of(track)
        f, lo, hi = fitter.objective(residual, chosen, r['gate'], n, r['p_prev'], mode, young)
        errors.append(max(abs(f(r['p']) - r['value']), abs(f(np.clip(r['p_prev'], lo, hi)) - r['value_prev'])))
        terms = {}
        for key, p in (('method', r['p']), ('it000', np.clip(r['p_now'], lo, hi))):
            box = fc.cost(residual, p)
            tpos, tsize = time_terms(p, r['p_prev'], mode, PARAMS['priors_in_time'], not young)
            terms[key] = {'box': box, 'time_pos_yaw': tpos, 'size': tsize, 'total': f(p),
                          'mask': f(p) - box - tpos - tsize,
                          'long': float(max(p[3], p[4])), 'short': float(min(p[3], p[4])),
                          'pos_err': v.errors(gid, p)[0]}
        steps.append({'t_s': row['t'] / 1e9, 'n_obs': n, 'young': young, **terms})
    return {'config': config_id, 'variant': name, 'track': tid, 'rebuild_max_abs_error': float(max(errors)),
            'steps': steps}


PROFILE_RUN = ('box_opt', 'identity')
PROFILE_EVERY = 12


def two_minima(run, cache, gid):
    """The solver's own box cost alone (no time terms, no mask), optimised to convergence from
    the method's point and from it000's point, at every 12th box of the object's track."""
    config_id, name = PROFILE_RUN
    v = Truth(run, name)
    result = pickle.load(open(cache / f'{config_id}__{name}.pkl', 'rb'))
    counts = {}
    for r in judge(v, object_images(v, 'all'), result['estimates']):
        if r['gid'] == gid:
            counts[r['tid']] = counts.get(r['tid'], 0) + 1
    tid = max(counts, key=counts.get)
    records = {r['t']: r for r in result['records'] if r['tid'] == tid and r['fit']}
    lo = np.array([-np.inf, -np.inf, -np.inf, 0.2, 0.2, 0.1])
    hi = np.array([np.inf, np.inf, np.inf, 2.5, 2.5, 2.5])
    out, last = [], max(records)
    for row, tracks, fitted in v.replay(v.trace_rows):
        r = records.get(row['t'])
        if r is None:
            continue
        track = tracks[tid]['track']
        n = len(track.obs)
        if n % PROFILE_EVERY != 3 and row['t'] != last:
            continue
        residual = fc.residual_of(track)
        entry = {'t_s': row['t'] / 1e9, 'n_obs': n}
        for key, p0 in (('from_method', r['p']), ('from_it000', r['p_now'])):
            sol = least_squares(residual, np.clip(p0, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), x_scale='jac',
                                max_nfev=400)
            entry[key] = {'cost': float(sol.cost), 'long': float(max(sol.x[3:5])), 'short': float(min(sol.x[3:5])),
                          'pos_err': v.errors(gid, sol.x)[0]}
        out.append(entry)
    return out


def summary(d):
    """Over mature steps where the two footprints differ by more than 5 cm in either side."""
    sel = [s for s in d['steps'] if not s['young']
           and max(abs(s['method'][k] - s['it000'][k]) for k in ('long', 'short')) > 0.05]
    delta = {k: np.array([s['it000'][k] - s['method'][k] for s in sel])
             for k in ('box', 'time_pos_yaw', 'size', 'mask', 'total')}
    if not sel:
        return {'n': 0}
    favours = delta['box'] < 0
    without = delta['total'] - delta['size'] < 0
    return {'n': len(sel), 'box_favours_it000': int(favours.sum()),
            'of_these_it000_wins_without_size_penalty': int((favours & without).sum()),
            'it000_wins_without_size_penalty': int(without.sum()),
            **{f'median_delta_{k}': float(np.median(v)) for k, v in delta.items()}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--cache', type=Path, required=True, help='cache folder of a round-1 method.py run (read only)')
    ap.add_argument('--object', default='back_3')
    args = ap.parse_args(argv)
    out = []
    for config_id, name in RUNS:
        d = diagnose(args.run.resolve(), args.cache.resolve(), config_id, name, args.object)
        d['summary'] = summary(d)
        out.append(d)
        print(config_id, name, d['rebuild_max_abs_error'], d['summary'], flush=True)
    minima = two_minima(args.run.resolve(), args.cache.resolve(), args.object)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / 'mask_fit_round2_diag_size.json').write_text(json.dumps({'box_cost_minima': minima, 'runs':
        [{**d, 'steps': [{k: ({a: round(float(b), 4) for a, b in x.items()} if isinstance(x, dict) else x)
                          for k, x in s.items()} for s in d['steps']]} for d in out]}, separators=(',', ':')) + '\n')
    L = [f'# Round 1 size diagnosis: `{args.object}`\n',
         'Generated by `experiments/mask_fit/diagnose_size.py` from the cached round-1 records and masks (no new run of the method). '
         'Mature steps (more than 6 boxes) where the method\'s footprint differs from `it000`\'s by over 5 cm in a '
         'side. Deltas are objective at `it000`\'s estimate minus at the method\'s (positive: the term favours the '
         'method\'s). "wins without" counts steps where `it000`\'s point would have the lower objective if the '
         'slow-size term alone were removed.\n']
    L.append(table(['run', 'objective rebuild: max abs error', 'steps', 'box cost favours it000',
                    'of these, wins without size term', 'all steps winning without size term',
                    'median delta box', 'size term', 'time pos/yaw', 'mask', 'total'],
                   [[f'{d["config"]} {d["variant"]}', f'{d["rebuild_max_abs_error"]:.2g}', s['n'],
                     s.get('box_favours_it000', '-'), s.get('of_these_it000_wins_without_size_penalty', '-'),
                     s.get('it000_wins_without_size_penalty', '-'),
                     *[f'{s[f"median_delta_{k}"]:+.2f}' if s['n'] else '-'
                       for k in ('box', 'size', 'time_pos_yaw', 'mask', 'total')]]
                    for d in out for s in [d['summary']]]))
    for d in out:
        L.append(f'## `{d["config"]}`, `{d["variant"]}`: footprint over the track (every 6th fit step)\n')
        L.append(table(['t s', 'boxes', 'method long x short m', 'it000 long x short m', 'delta box', 'delta size term',
                        'delta total', 'position error m: method / it000'],
                       [[f'{s["t_s"]:.1f}', s['n_obs'], f'{s["method"]["long"]:.2f} x {s["method"]["short"]:.2f}',
                         f'{s["it000"]["long"]:.2f} x {s["it000"]["short"]:.2f}',
                         f'{s["it000"]["box"] - s["method"]["box"]:+.2f}',
                         f'{s["it000"]["size"] - s["method"]["size"]:+.2f}',
                         f'{s["it000"]["total"] - s["method"]["total"]:+.2f}',
                         f'{s["method"]["pos_err"]:.3f} / {s["it000"]["pos_err"]:.3f}']
                        for i, s in enumerate(d['steps']) if i % 6 == 0 or i == len(d['steps']) - 1]))
    L.append('## The solver\'s box cost alone: two footprint minima (`box_opt`, `identity` track)\n')
    L.append('Least squares of the box residual (priors included, no time terms, no mask) to convergence from the '
             'method\'s recorded estimate and from `it000`\'s.\n')
    L.append(table(['t s', 'boxes', 'from method: cost; long x short; position error', 'from it000: cost; long x short; '
                    'position error', 'cost it000 minus method'],
                   [[f'{m["t_s"]:.1f}', m['n_obs'], *[f'{m[k]["cost"]:.2f}; {m[k]["long"]:.2f} x {m[k]["short"]:.2f}; '
                                                     f'{m[k]["pos_err"]:.3f}' for k in ('from_method', 'from_it000')],
                     f'{m["from_it000"]["cost"] - m["from_method"]["cost"]:+.2f}'] for m in minima]))
    (RESULTS / 'mask_fit_round2_diag_size.md').write_text('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
