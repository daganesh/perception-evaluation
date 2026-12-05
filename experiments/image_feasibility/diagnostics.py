#!/usr/bin/env python3
"""POST-HOC diagnostics (not pre-declared) that explain the selector results.

    diagnostics.py RUN_DIR --variants identity [...] [--jobs 2]

* D1 perfect segmentation: the silhouette IoU of the two candidates against the proxy
  mask (true visible silhouette) instead of the segmented one.
* D2 true geometry: the true prism against the same prism with its long axis turned a
  quarter (position and size held true): does the correct yaw score best at all?
* D3 switch margin: it000's choice kept unless the image score favours the other
  candidate by more than delta.
* D4 how far apart the two candidates' silhouettes are, in pixels.

Reads ground truth. Writes experiments/results/image_feasibility_diagnostics.{json,md}.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path
import pickle

import numpy as np

import shapes
import views as V
from common import CACHE, RESULTS, Variant, true_params, yaw_error
from evaluate import object_images, right_side, rounded, sets
from worldmodel.geometry import ring_of

DELTAS = (0.0, 0.002, 0.005, 0.01, 0.02, 0.03, 0.05)


def one_object(run: str, name: str, gid: str):
    variant = Variant(Path(run), name)
    with open(CACHE / f'{name}.pkl', 'rb') as fh:
        rec = pickle.load(fh)['objects'][gid]
    with open(CACHE / f'{name}.views.pkl', 'rb') as fh:
        built = pickle.load(fh)[gid]
    if not rec['images']:
        return gid, None
    cam = variant.cam
    o = variant.truth[gid]
    truth = true_params(o)
    turned = truth.copy()
    turned[2] += math.pi / 2
    store = V.ImageStore(variant)

    def iou(view, p, mask, dc):
        ring, h = ring_of(rec['cls'], p)
        pred = shapes.fill(shapes.silhouette(cam, view['Rcw'], view['tcw'], ring, h), view['window'])
        valid = ~dc
        if (mask & valid).sum() < 30:
            return float('nan')
        return V._iou(pred, mask, valid)

    # D2: per box, true against turned
    d2 = {}
    for key, view in built.items():
        none = np.zeros_like(view['mask'])
        d2[key] = {}
        for label, p in (('right', truth), ('wrong', turned)):
            ring, h = ring_of(rec['cls'], p)
            d2[key][label] = {'S2': iou(view, p, view['mask'], view['dc_causal']),
                              'S3': iou(view, p, view['mask'], view['dc_true']),
                              'D1': iou(view, p, view['proxy'], none),
                              'S5': V.edge_scores(cam, store, view, ring, h)[1],
                              'photo': V.photometric_samples(cam, store, view, V.surface_points(ring, h))}

    def mean(values):
        a = np.array(values, float)
        return float(np.nanmean(a)) if np.isfinite(a).any() else float('nan')

    fits, separation = [], []
    for f in rec['fits']:
        entry = {}
        for side in ('keep', 'turn'):
            entry[side] = mean([iou(built[k], f[side]['p'], built[k]['proxy'], np.zeros_like(built[k]['mask']))
                                for k in f['keys']])
        fits.append(entry)
        # D4: pixels where the two candidates' silhouettes differ, on the newest box, per outline length
        view = built[f['keys'][-1]]
        masks, hull = [], None
        for side in ('keep', 'turn'):
            ring, h = ring_of(rec['cls'], f[side]['p'])
            hull = shapes.silhouette(cam, view['Rcw'], view['tcw'], ring, h)
            masks.append(shapes.fill(hull, view['window']))
        perimeter = float(np.linalg.norm(hull - np.roll(hull, -1, 0), axis=1).sum()) if len(hull) else float('nan')
        separation.append(float((masks[0] ^ masks[1]).sum() / perimeter))
    true_scores = []
    for f in rec['fits']:
        row = {}
        for label in ('right', 'wrong'):
            row[label] = {s: mean([d2[k][label][s] for k in f['keys']]) for s in ('S2', 'S3', 'D1', 'S5')}
            row[label]['S6'] = V.photometric_score([d2[k][label]['photo'] for k in f['keys']])
        true_scores.append(row)
    return gid, {'proxy_fits': fits, 'separation_px': separation, 'true': true_scores}


def margin_curve(rows: list, score: str, delta: float) -> dict:
    """it000's yaw kept unless the score favours the other candidate by more than delta."""
    out = {}
    for label, selected in (('all', rows), ('without_row_5', [r for r in rows if r['gid'] != 'row_5'])):
        s = sets(selected)
        got = {}
        for key, rs in s.items():
            switch = 0
            for r in rs:
                d = r[score + '_delta']            # right minus wrong candidate
                favoured_other = (d > delta) if r['wrong'] else (-d > delta)
                switch += bool(math.isfinite(d) and favoured_other)
            got[key] = (switch, len(rs))
        usable = [r for r in selected if r['usable']]
        wrong = 0
        for r in usable:
            d = r[score + '_delta']
            flip = math.isfinite(d) and ((d > delta) if r['wrong'] else (-d > delta))
            wrong += r['wrong'] != flip
        out[label] = {'fixed_in_bad': got['bad'], 'broken_in_good': got['good'], 'wrong_images': wrong,
                      'it000': sum(r['wrong'] for r in usable)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variants', nargs='+', default=['identity'])
    ap.add_argument('--jobs', type=int, default=2)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    record = {'post_hoc': True, 'variants': {}}
    L = ['# Post-hoc diagnostics of the image selectors\n', 'Not pre-declared. See `experiments/image_feasibility/diagnostics.py`.\n']
    for name in args.variants:
        variant = Variant(run, name)
        rows = object_images(variant, name)
        with open(CACHE / f'{name}.pkl', 'rb') as fh:
            cache = pickle.load(fh)
        objects = [g for g in variant.all_box_objects() if cache['objects'][g]['images']]
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            results = dict(pool.map(one_object, [str(run)] * len(objects), [name] * len(objects), objects))
        entry = {'D1': {}, 'D2': {}, 'D4': {}, 'D3': {}}
        L.append(f'## Variant `{name}`\n')
        L.append('D1: perfect segmentation (proxy mask), same candidates and image sets.\n')
        L.append('| object | bad: picks right | good: picks wrong |\n|---|---|---|')
        totals = {'all': [0, 0, 0, 0], 'without_row_5': [0, 0, 0, 0]}
        for gid in variant.box_objects():
            if gid not in results:
                continue
            mine = [r for r in rows if r['gid'] == gid]
            s = sets(mine)
            counts = []
            for key, want in (('bad', 'right'), ('good', 'wrong')):
                n = 0
                for r in s[key]:
                    fit = cache['objects'][gid]['fits'][r['fit']]
                    right = right_side(fit, variant.truth[gid]['yaw'])
                    other = 'turn' if right == 'keep' else 'keep'
                    sc = results[gid]['proxy_fits'][r['fit']]
                    d = sc[right] - sc[other]
                    n += (d > 0) if want == 'right' else (d < 0)
                counts += [int(n), len(s[key])]
            entry['D1'][gid] = counts
            for label in totals:
                if label == 'all' or gid != 'row_5':
                    totals[label] = [a + b for a, b in zip(totals[label], counts)]
            L.append(f'| {gid} | {counts[0]}/{counts[1]} | {counts[2]}/{counts[3]} |')
        for label, c in totals.items():
            entry['D1'][label] = c
            L.append(f'| **{label}** | {c[0]}/{c[1]} ({c[0] / max(1, c[1]):.0%}) | {c[2]}/{c[3]} ({c[2] / max(1, c[3]):.0%}) |')
        L.append('\nD2: true prism against the quarter-turned true prism; share of fits (history up to then) '
                 'where the correct yaw scores higher. D1 here = proxy mask.\n')
        L.append('| object | true size (long, short) | S2 | S3 | S5 | S6 | proxy mask | D4: median px between the two '
                 'candidates\' silhouettes |\n|---|---|---|---|---|---|---|---|')
        for gid in objects:
            t = results[gid]['true']
            cells, stored = [], {}
            for s in ('S2', 'S3', 'S5', 'S6', 'D1'):
                d = np.array([r['right'][s] - r['wrong'][s] for r in t], float)
                d = d[np.isfinite(d)]
                stored[s] = [int((d > 0).sum()), len(d), float(np.median(d)) if len(d) else float('nan')]
                cells.append(f'{(d > 0).mean():.0%} (median {np.median(d):+.3g})' if len(d) else '-')
            sep = float(np.nanmedian(results[gid]['separation_px']))
            entry['D2'][gid] = stored
            entry['D4'][gid] = sep
            p = true_params(variant.truth[gid])
            L.append(f'| {gid} | {p[3]:.2f}, {p[4]:.2f} | ' + ' | '.join(cells) + f' | {sep:.2f} |')
        L.append('\nD3: it000 kept unless the score favours the other candidate by more than delta '
                 '(mean over the history). Wrong object-images (it000 in the header).\n')
        for score in ('S2', 'S3', 'S6'):
            scale = 100.0 if score == 'S6' else 1.0
            L.append(f'| {score}: delta | all: bad fixed | all: good broken | all: wrong images | w/o row_5: bad fixed | '
                     'w/o row_5: good broken | w/o row_5: wrong images |\n|---|---|---|---|---|---|---|')
            entry['D3'][score] = {}
            for delta in DELTAS:
                c = margin_curve(rows, score, delta * scale)
                entry['D3'][score][str(delta * scale)] = c
                cells = []
                for label in ('all', 'without_row_5'):
                    x = c[label]
                    cells += [f'{x["fixed_in_bad"][0]}/{x["fixed_in_bad"][1]}',
                              f'{x["broken_in_good"][0]}/{x["broken_in_good"][1]}', f'{x["wrong_images"]} ({x["it000"]})']
                L.append(f'| {delta * scale:g} | ' + ' | '.join(cells) + ' |')
            L.append('')
        record['variants'][name] = entry
    (RESULTS / 'image_feasibility_diagnostics.json').write_text(json.dumps(rounded(record), separators=(',', ':')) + '\n')
    (RESULTS / 'image_feasibility_diagnostics.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
