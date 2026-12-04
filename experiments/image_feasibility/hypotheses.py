#!/usr/bin/env python3
"""Step 1: rebuild the it000 tracks from the trace and fit the two orientation candidates.

    hypotheses.py RUN_DIR --variants identity [...] [--jobs 2]

For every static box-shaped object: at each fit of its main track, the best fit of the
solver's own cost with the long axis within 45 degrees of the solver's current one
(``keep``) and of its perpendicular (``turn``). Writes cache/<variant>.pkl.
Ground truth is used only to say which track is which object.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import math
import pickle
from pathlib import Path
import time

import numpy as np

from common import CACHE, Variant, fc, wrap_angle


def obs_key(o):
    return (int(o[3]), tuple(int(v) for v in o[1]))


def candidate_starts(solver_p, psi: float, previous: list) -> list:
    """Starting points for the sector around ``psi``: the solver's footprint laid along it,
    the solver's estimate, and the previous minima whose axis falls in the sector."""
    x, y, _, l, w, h = solver_p
    starts = [np.array([x, y, psi, max(l, w), min(l, w), h]), np.array(solver_p)]
    starts += [q for q in previous if abs(wrap_angle(fc.long_axis(q) - psi, math.pi)) <= math.pi / 4]
    return starts


def fit_sectors(res, solver_p, previous: list) -> dict:
    base = fc.long_axis(solver_p)
    out = {}
    for name, psi in (('keep', base), ('turn', base + math.pi / 2)):
        out[name] = fc.fit_hypothesis(res, psi, candidate_starts(solver_p, psi, previous), math.pi / 4)
    return out


def analyse_object(run: str, variant: str, gid: str) -> dict:
    v = Variant(Path(run), variant)
    rows = v.rows()
    last = None
    for item in fc.replay(rows, v.cam, v.poses, v.settings, v.labels):
        last = item
    assigned = fc.assign_tracks(last[1], (gid,))[gid]
    if not assigned:
        return {'gid': gid, 'images': []}
    tid = assigned[0]['track']
    obs_table, fits, images, previous = {}, [], [], []
    started = time.perf_counter()
    for row, tracks, fitted in fc.replay(rows, v.cam, v.poses, v.settings, v.labels):
        k = tracks.get(tid)
        if k is None or not k['alive']:
            continue
        track = k['track']
        if tid in fitted:
            res = fc.residual_of(track)
            solver_p = track.p.copy()
            sectors = fit_sectors(res, solver_p, previous)
            previous = [sectors['keep']['p'], sectors['turn']['p']]
            keys = []
            for o in track.obs:
                key = obs_key(o)
                obs_table.setdefault(key, {'t': key[0], 'pose': np.array(o[0]), 'box': np.array(o[1]),
                                           'flags': np.array(o[2]), 'conf': o[4], 'p_then': solver_p})
                keys.append(key)
            fits.append({'t': row['t'], 'keys': keys, 'solver_p': solver_p,
                         **{n: {'p': s['p'], 'cost': s['cost'], 'at_edge': s['at_edge']} for n, s in sectors.items()}})
        if fits:
            images.append({'t': row['t'], 'fit': len(fits) - 1, 'solver_p': track.p.copy(),
                           'boxed': tid in fitted})
    return {'gid': gid, 'cls': v.truth[gid]['class'], 'track': tid, 'obs': obs_table, 'fits': fits,
            'images': images, 'seconds': time.perf_counter() - started}


def states(variant: Variant) -> dict:
    """image time -> every track of the solver's state after that step."""
    out = {}
    for row in variant.rows():
        if row['type'] == 'step':
            out[row['t']] = [{'id': s['id'], 'cls': s['cls'], 'confirmed': s['confirmed'],
                              'p': s.get('p'), 'x': s.get('x')} for s in row['tracks']]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variants', nargs='+', default=['identity'])
    ap.add_argument('--jobs', type=int, default=2)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    CACHE.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for name in args.variants:
            v = Variant(run, name)
            objects = v.all_box_objects()
            n = len(objects)
            results = list(pool.map(analyse_object, [str(run)] * n, [name] * n, objects))
            record = {'variant': name, 'objects': {r['gid']: r for r in results}, 'states': states(v)}
            with open(CACHE / f'{name}.pkl', 'wb') as fh:
                pickle.dump(record, fh)
            print(name, {r['gid']: (len(r.get('fits', [])), round(r.get('seconds', 0))) for r in results}, flush=True)


if __name__ == '__main__':
    main()
