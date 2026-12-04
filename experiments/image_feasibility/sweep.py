#!/usr/bin/env python3
"""(c) Yaw sweep over 0..180 degrees with position, size and height re-optimised.

    sweep.py RUN_DIR --variants identity [--jobs 2]

At every ``every_images``-th image of a problem object: the solver's own cost on a yaw grid
(long side along the yaw, so a half circle covers everything), the local minima with a
prominence of at least ``prominence``, each refined with yaw free within the grid step,
where the true yaw ranks among them, and (with the image views) which of the K cheapest
minima the silhouette score S2 and the photometric score S6 pick.
Needs cache/<variant>.pkl and .views.pkl. Writes experiments/results/image_feasibility_sweep.{json,md}.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path
import pickle
import time

import numpy as np

import views as V
from common import CACHE, PARAMS, RESULTS, Variant, fc, wrap_angle, yaw_error
from evaluate import rounded
from worldmodel.geometry import ring_of

SW = PARAMS['sweep']


def circular_minima(values: np.ndarray, prominence: float) -> list:
    """Indices of the local minima of a periodic profile whose prominence (the lower of the
    two rises needed to reach a lower point) is at least ``prominence``; cheapest first."""
    n = len(values)
    out = []
    for i in range(n):
        v = values[i]
        # plateau-safe: strictly below the left neighbour, not above the right one
        if not (v < values[i - 1] and v <= values[(i + 1) % n]):
            continue
        rises = []
        for step in (1, -1):
            top, found = v, False
            for k in range(1, n):
                w = values[(i + step * k) % n]
                if w < v:
                    found = True
                    break
                top = max(top, w)
            rises.append(top - v if found else values.max() - v)
        if min(rises) >= prominence:
            out.append(i)
    best = int(np.argmin(values))
    if best not in out and not any(abs(values[i] - values[best]) < 1e-9 for i in out):
        out.append(best)
    return sorted(out, key=lambda i: values[i])


def sweep_fit(res, solver_p, previous: list):
    step = math.radians(SW['step_deg'])
    grid = np.arange(0, 180, SW['step_deg']) * math.pi / 180
    x, y, _, l, w, h = solver_p
    n = len(grid)
    cost, params = np.full(n, np.inf), [None] * n

    def attempt(i, start):
        psi = grid[i]
        turned = np.array([start[0], start[1], psi, max(start[3], start[4]), min(start[3], start[4]), start[5]])
        s = fc.fit_hypothesis(res, psi, [turned], 0.0)
        if s['cost'] < cost[i]:
            cost[i], params[i] = s['cost'], s['p']

    first = int(round(fc.long_axis(solver_p) / step)) % n
    attempt(first, solver_p)
    for k in range(1, n):                          # walk round the circle, warm-started
        i = (first + k) % n
        attempt(i, params[(i - 1) % n])
    for k in range(1, n):                          # and back
        i = (first - k) % n
        attempt(i, params[(i + 1) % n])
    if previous[0] is not None:
        for i in range(n):
            attempt(i, previous[i])
    previous[:] = params
    minima = circular_minima(cost, SW['prominence'])
    refined = []
    for i in minima:
        s = fc.fit_hypothesis(res, grid[i], [params[i]], step)
        refined.append({'yaw_deg': math.degrees(fc.long_axis(s['p'])) % 180, 'cost': s['cost'], 'p': s['p']})
    refined.sort(key=lambda m: m['cost'])
    return cost, refined


def sweep_object(run: str, name: str, gid: str):
    variant = Variant(Path(run), name)
    with open(CACHE / f'{name}.pkl', 'rb') as fh:
        rec = pickle.load(fh)['objects'][gid]
    with open(CACHE / f'{name}.views.pkl', 'rb') as fh:
        built = pickle.load(fh)[gid]
    if not rec['images']:
        return gid, []
    order = {t: i for i, t in enumerate(sorted(variant.images))}
    wanted = {im['t']: im for im in rec['images'] if order[im['t']] % SW['every_images'] == 0}
    truth = variant.truth[gid]
    store = V.ImageStore(variant)
    previous = [None] * (180 // SW['step_deg'])
    out, index, latest = [], -1, None
    started = time.perf_counter()
    for row, tracks, fitted in fc.replay(variant.rows(), variant.cam, variant.poses, variant.settings, variant.labels):
        k = tracks.get(rec['track'])
        if k is None or not k['alive']:
            continue
        if rec['track'] in fitted:
            index += 1
            latest = fc.residual_of(k['track'])          # valid until the track's next box
        if row['t'] not in wanted:
            continue
        image = wanted[row['t']]
        f = rec['fits'][image['fit']]
        assert image['fit'] == index
        cost, minima = sweep_fit(latest, f['solver_p'], previous)
        for m in minima:
            m['error_deg'] = math.degrees(yaw_error(m['p'], truth['yaw']))
        # image scores of the cheapest minima
        for m in minima[:max(SW['k'])]:
            ring, h = ring_of(rec['cls'], m['p'])
            s2 = [V.silhouette_scores(variant.cam, built[key], ring, h)[1] for key in f['keys']]
            m['S2'] = float(np.nanmean(s2)) if np.isfinite(s2).any() else float('nan')
            surface = V.surface_points(ring, h)
            m['S6'] = V.photometric_score([V.photometric_samples(variant.cam, store, built[key], surface)
                                           for key in f['keys']])
        solver_error = math.degrees(yaw_error(image['solver_p'], truth['yaw']))
        out.append({'t_s': row['t'] / 1e9, 'boxes': len(f['keys']), 'solver_error_deg': solver_error,
                    'profile': np.round(cost - cost.min(), 3).tolist(),
                    'minima': [{k2: v for k2, v in m.items() if k2 != 'p'} | {'l': float(m['p'][3]), 'w': float(m['p'][4])}
                               for m in minima]})
    print(gid, len(out), 'instants', round(time.perf_counter() - started), 's', flush=True)
    return gid, out


def true_rank(instant: dict, within: float):
    for rank, m in enumerate(instant['minima'], 1):
        if m['error_deg'] <= within:
            return rank
    return None


def pick_among(instant: dict, k: int, score: str):
    """Error of the minimum a score picks among the k cheapest."""
    top = [m for m in instant['minima'][:k] if math.isfinite(m.get(score, float('nan')))]
    if not top:
        return instant['minima'][0]['error_deg']
    return max(top, key=lambda m: m[score])['error_deg']


def summarise(results: dict) -> dict:
    out = {}
    groups = {**results, 'all': [i for v in results.values() for i in v],
              'without_row_5': [i for g, v in results.items() if g != 'row_5' for i in v]}
    for gid, instants in groups.items():
        if not instants:
            continue
        n = len(instants)
        counts = np.array([len(i['minima']) for i in instants])
        entry = {'instants': n, 'minima_count': {str(c): int((counts == c).sum()) for c in sorted(set(counts))},
                 'minima_mean': float(counts.mean())}
        for within in (SW['true_within_deg'], 45.0):
            ranks = [true_rank(i, within) for i in instants]
            entry[f'true_in_best_k_within_{within:g}'] = {
                str(k): sum(r is not None and r <= k for r in ranks) / n for k in SW['k']}
            entry[f'true_no_minimum_within_{within:g}'] = sum(r is None for r in ranks) / n
        entry['solver_wrong'] = sum(i['solver_error_deg'] > 45 for i in instants) / n
        entry['picked_wrong'] = {'cost': sum(i['minima'][0]['error_deg'] > 45 for i in instants) / n}
        for score in ('S2', 'S6'):
            for k in SW['k'][1:]:
                entry['picked_wrong'][f'{score}_best_of_{k}'] = sum(pick_among(i, k, score) > 45 for i in instants) / n
        gaps = [i['minima'][1]['cost'] - i['minima'][0]['cost'] for i in instants if len(i['minima']) > 1]
        entry['second_minus_first_cost_median'] = float(np.median(gaps)) if gaps else None
        third = [i['minima'][2]['cost'] - i['minima'][0]['cost'] for i in instants if len(i['minima']) > 2]
        entry['third_minus_first_cost_median'] = float(np.median(third)) if third else None
        out[gid] = entry
    return out


def markdown(name: str, s: dict) -> str:
    L = [f'### Variant `{name}`\n',
         f'Grid {SW["step_deg"]} deg, every {SW["every_images"]}th image, prominence >= {SW["prominence"]} cost units. '
         f'"true" = a minimum within {SW["true_within_deg"]} (or 45) deg of the true long axis.\n',
         '| object | instants | minima per instant (count: instants) | true in best 1 / 2 / 3 / 4 (22.5 deg) | no minimum '
         'within 22.5 | true in best 1 / 2 / 3 / 4 (45 deg) | 2nd - 1st cost, median |', '|---|---|---|---|---|---|---|']
    for g, e in s.items():
        a = e[f'true_in_best_k_within_{SW["true_within_deg"]:g}']
        b = e['true_in_best_k_within_45']
        gap = e['second_minus_first_cost_median']
        L.append(f'| {g} | {e["instants"]} | {", ".join(f"{k}: {v}" for k, v in e["minima_count"].items())} | '
                 + ' / '.join(f'{v:.0%}' for v in a.values())
                 + f' | {e["true_no_minimum_within_" + format(SW["true_within_deg"], "g")]:.0%} | '
                 + ' / '.join(f'{v:.0%}' for v in b.values()) + f' | {"-" if gap is None else f"{gap:.2f}"} |')
    keys = list(next(iter(s.values()))['picked_wrong'])
    L += ['', 'Share of instants with a wrong yaw (> 45 deg) by selector among the K cheapest minima:\n',
          '| object | it000 | ' + ' | '.join(keys) + ' |', '|---|---|' + '---|' * len(keys)]
    for g, e in s.items():
        L.append(f'| {g} | {e["solver_wrong"]:.0%} | ' + ' | '.join(f'{e["picked_wrong"][k]:.0%}' for k in keys) + ' |')
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variants', nargs='+', default=['identity'])
    ap.add_argument('--jobs', type=int, default=2)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    record = {'run': run.name, 'params': SW, 'variants': {}}
    L = [f'# Yaw sweep on `{run.name}`\n', 'Generated by `experiments/image_feasibility/sweep.py`.\n']
    for name in args.variants:
        n = len(SW['objects'])
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            results = dict(pool.map(sweep_object, [str(run)] * n, [name] * n, SW['objects']))
        s = summarise(results)
        record['variants'][name] = {'summary': s, 'instants': results}
        L.append(markdown(name, s))
    (RESULTS / 'image_feasibility_sweep.json').write_text(json.dumps(rounded(record), separators=(',', ':')) + '\n')
    (RESULTS / 'image_feasibility_sweep.md').write_text('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
