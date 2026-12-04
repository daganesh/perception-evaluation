#!/usr/bin/env python3
"""Step 2: segment every box and score the two candidates of every fit over the history.

    scores.py RUN_DIR --variants identity [...] [--jobs 2]

Reads cache/<variant>.pkl (hypotheses.py). Writes cache/<variant>.scores.pkl (per fit and
candidate) and cache/<variant>.views.pkl (masks and don't-care masks).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import pickle
from pathlib import Path
import time

import numpy as np

import views as V
from common import CACHE, Variant
from worldmodel.geometry import ring_of

SCORES = ('S1', 'S2', 'S3', 'S4', 'S5', 'S6')


def history_scores(variant, store, built: dict, keys: list, p, timing: dict, with_photo: bool) -> dict:
    """Scores of candidate ``p`` over the boxes ``keys``."""
    cls = timing['cls']
    ring, h = ring_of(cls, p)
    per = {s: [] for s in SCORES[:5]}
    photo = []
    surface = V.surface_points(ring, h) if with_photo else None
    start = time.perf_counter()
    for key in keys:
        view = built[key]
        s1, s2, s3 = V.silhouette_scores(variant.cam, view, ring, h)
        per['S1'].append(s1)
        per['S2'].append(s2)
        per['S3'].append(s3)
    timing['silhouette_s'] += time.perf_counter() - start
    timing['silhouette_n'] += len(keys)
    start = time.perf_counter()
    for key in keys:
        s4, s5 = V.edge_scores(variant.cam, store, built[key], ring, h)
        per['S4'].append(s4)
        per['S5'].append(s5)
    timing['edge_s'] += time.perf_counter() - start
    out = {}
    for name, values in per.items():
        a = np.array(values, float)
        out[name] = float(np.nanmean(a)) if np.isfinite(a).any() else float('nan')
        out[name + '_n'] = int(np.isfinite(a).sum())
    if with_photo:
        start = time.perf_counter()
        photo = [V.photometric_samples(variant.cam, store, built[k], surface) for k in keys]
        out['S6'] = V.photometric_score(photo)
        timing['photo_s'] += time.perf_counter() - start
    else:
        out['S6'] = float('nan')
    return out


def score_object(run: str, variant_name: str, gid: str) -> dict:
    variant = Variant(Path(run), variant_name)
    with open(CACHE / f'{variant_name}.pkl', 'rb') as fh:
        cache = pickle.load(fh)
    rec = cache['objects'][gid]
    if not rec['images']:
        return {'gid': gid, 'fits': [], 'views': {}, 'timing': {}}
    store = V.ImageStore(variant)
    timing = {'cls': rec['cls'], 'segment_s': 0.0, 'dontcare_s': 0.0, 'silhouette_s': 0.0, 'silhouette_n': 0,
              'edge_s': 0.0, 'photo_s': 0.0}
    built = {key: V.build_view(variant, store, cache['states'], gid, rec['track'], obs, timing)
             for key, obs in rec['obs'].items()}
    fits = []
    for f in rec['fits']:
        fits.append({side: history_scores(variant, store, built, f['keys'], f[side]['p'], timing, True)
                     for side in ('keep', 'turn')})
    slim = {k: {n: v[n] for n in ('t', 'box', 'pose', 'window', 'mask', 'dc_causal', 'dc_true', 'proxy',
                                  'proxy_iou', 'boxrect_iou', 'true_hidden_share', 'causal_occluders',
                                  'Rcw', 'tcw')} for k, v in built.items()}
    return {'gid': gid, 'fits': fits, 'views': slim, 'timing': timing}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variants', nargs='+', default=['identity'])
    ap.add_argument('--jobs', type=int, default=2)
    args = ap.parse_args(argv)
    run = str(args.run.resolve())
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for name in args.variants:
            with open(CACHE / f'{name}.pkl', 'rb') as fh:
                objects = list(pickle.load(fh)['objects'])
            started = time.time()
            n = len(objects)
            results = list(pool.map(score_object, [run] * n, [name] * n, objects))
            with open(CACHE / f'{name}.scores.pkl', 'wb') as fh:
                pickle.dump({r['gid']: {'fits': r['fits'], 'timing': r['timing']} for r in results}, fh)
            with open(CACHE / f'{name}.views.pkl', 'wb') as fh:
                pickle.dump({r['gid']: r['views'] for r in results}, fh)
            print(name, 'seconds', round(time.time() - started), flush=True)


if __name__ == '__main__':
    main()
