#!/usr/bin/env python3
"""Additional metric (tooling only): the distance from the robot to the nearest point of a
static object's footprint, next to the error of the footprint centre.

    surface_distance.py RUN_DIR [--variants NAME ...] [--out NAME]

Estimated footprints come from the run's trace (state after each image), matched to ground
truth as the all-frames metrics do (centres within 1 m). Signed errors are estimate minus
truth: positive means the world model puts the object farther away than it is.
Reads ground truth. Writes experiments/results/<out>.{json,md}.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

import shapes
from common import RESULTS, Variant, read_jsonl, true_params
from evaluate import rounded
from evaluate_submission import match
from worldmodel.geometry import ring_of

GATE_M = 1.0
METRICS = ('centre', 'centre_range_signed', 'centre_range_abs', 'nearest_signed', 'nearest_abs', 'nearest_point')
OVER_M = 0.10


def true_ring(obj):
    p = true_params(obj)
    if obj['class'] == 'drum':
        a = np.arange(64) * 2 * math.pi / 64
        return np.array([obj['x'], obj['y']]) + 0.5 * p[2] * np.stack([np.cos(a), np.sin(a)], 1)
    return ring_of(obj['class'], p)[0]


def estimated_ring(cls, p):
    if cls == 'drum':
        a = np.arange(64) * 2 * math.pi / 64
        return np.array(p[:2]) + 0.5 * p[2] * np.stack([np.cos(a), np.sin(a)], 1)
    return ring_of(cls, np.array(p, float))[0]


def errors(robot, obj, state) -> dict:
    robot = np.asarray(robot, float)
    est, true = estimated_ring(state['cls'], state['p']), true_ring(obj)
    ec, tc = np.array(state['p'][:2]), np.array([obj['x'], obj['y']])
    a, b = shapes.nearest_point(est, robot), shapes.nearest_point(true, robot)
    da, db = np.linalg.norm(a - robot), np.linalg.norm(b - robot)
    rng = float(np.linalg.norm(ec - robot) - np.linalg.norm(tc - robot))
    return {'centre': float(np.linalg.norm(ec - tc)), 'centre_range_signed': rng, 'centre_range_abs': abs(rng),
            'nearest_signed': float(da - db), 'nearest_abs': float(abs(da - db)),
            'nearest_point': float(np.linalg.norm(a - b)), 'true_nearest_m': float(db)}


def variant_rows(run: Path, name: str) -> list:
    variant = Variant(run, name)
    statics = {g: o for g, o in variant.truth.items() if not o['moving']}
    base = run / 'variants' / name
    snaps = {s['timestamp_ns']: s for s in read_jsonl(base / 'submission_all_frames.jsonl')}
    official = {s['timestamp_ns']: s for s in read_jsonl(base / 'submission.jsonl')}
    in_view = {r['timestamp_ns']: {o['gt_id'] for o in r['objects'] if o['in_view']} for r in variant.truth_rows}
    labels = {t: {g for g in ids if g} for t, ids in variant.labels.items()}
    seen, rows = set(), []
    for row in variant.rows():
        if row['type'] != 'step':
            continue
        t = row['t']
        pose = variant.poses.at(t)
        seen |= labels[t]
        states = {s['id']: s for s in row['tracks']}
        c, s = math.cos(pose[2]), math.sin(pose[2])
        preds = []
        for o in snaps[t]['objects']:
            if o['class'] == 'person':
                continue
            wx, wy = pose[0] + c * o['x'] - s * o['y'], pose[1] + s * o['x'] + c * o['y']
            st = states[o['object_id']]
            assert math.hypot(wx - st['p'][0], wy - st['p'][1]) < 5e-3, 'snapshot and trace disagree'
            preds.append({**o, 'x': wx, 'y': wy})
        if t in official:
            assert official[t] == snaps[t], 'official and all-frames snapshots differ'
        due = [o for g, o in statics.items() if g in seen]
        for i, j, _ in match(preds, due, [GATE_M] * len(due)):
            g = due[j]
            st = states[preds[i]['object_id']]
            e = errors(pose[:2], g, st)
            cam = errors(variant.cam.cam_xy(pose), g, st)
            rows.append({'variant': name, 'gid': g['gt_id'], 't': t, 'boxed': g['gt_id'] in labels[t],
                         'official': t in official, 'official_in_view': t in official and g['gt_id'] in in_view.get(t, ()),
                         **e, 'camera_nearest_abs': cam['nearest_abs'], 'camera_nearest_signed': cam['nearest_signed']})
    return rows


SCOPES = {'official instants, in view': lambda r: r['official_in_view'],
          'official instants, out of view': lambda r: r['official'] and not r['official_in_view'],
          'all images, all': lambda r: True,
          'all images, boxed in the image': lambda r: r['boxed'],
          'all images, not boxed': lambda r: not r['boxed']}


def summarise(rows: list) -> dict:
    if not rows:
        return {'n': 0}
    out = {'n': len(rows)}
    for m in METRICS + ('camera_nearest_abs', 'camera_nearest_signed'):
        a = np.array([r[m] for r in rows])
        out[m] = {'mean': float(a.mean()), 'median': float(np.median(a)), 'p95': float(np.percentile(a, 95))}
    for m in ('centre_range_signed', 'nearest_signed'):
        a = np.array([r[m] for r in rows])
        out[m]['share_over_plus_10cm'] = float((a > OVER_M).mean())
        out[m]['share_under_minus_10cm'] = float((a < -OVER_M).mean())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variants', nargs='+')
    ap.add_argument('--out', default='image_feasibility_surface_distance')
    args = ap.parse_args(argv)
    run = args.run.resolve()
    summary = json.loads((run / 'summary.json').read_text())
    variants = args.variants or list(summary['variants'])
    rows = [r for v in variants for r in variant_rows(run, v)]
    record = {'run': run.name, 'variants': variants, 'gate_m': GATE_M, 'scopes': {}}
    L = ['# Nearest-footprint distance next to the centre error\n',
         f'Run `{run.name}`, static objects, variants: {", ".join(variants)}. Generated by '
         '`experiments/image_feasibility/surface_distance.py`. Metres. Signed: estimate minus truth (positive: '
         'believed farther than it is). Reference point: the robot frame origin.\n']
    for scope, keep in SCOPES.items():
        sel = [r for r in rows if keep(r)]
        entry = {'overall': summarise(sel),
                 'per_object': {g: summarise([r for r in sel if r['gid'] == g]) for g in sorted({r['gid'] for r in sel})},
                 'per_variant': {v: summarise([r for r in sel if r['variant'] == v]) for v in variants}}
        record['scopes'][scope] = entry
        L.append(f'## {scope}\n')
        L.append('| object | n | centre mean / p95 | centre range: signed mean, abs mean | nearest: signed mean, abs mean / '
                 'p95 | nearest point position mean | nearest overestimated > 10 cm | centre range overestimated > 10 cm |')
        L.append('|---|---|---|---|---|---|---|---|')
        for g, s in [*entry['per_object'].items(), ('**all**', entry['overall'])]:
            if not s['n']:
                continue
            L.append(f'| {g} | {s["n"]} | {s["centre"]["mean"]:.3f} / {s["centre"]["p95"]:.3f} | '
                     f'{s["centre_range_signed"]["mean"]:+.3f}, {s["centre_range_abs"]["mean"]:.3f} | '
                     f'{s["nearest_signed"]["mean"]:+.3f}, {s["nearest_abs"]["mean"]:.3f} / {s["nearest_abs"]["p95"]:.3f} | '
                     f'{s["nearest_point"]["mean"]:.3f} | {s["nearest_signed"]["share_over_plus_10cm"]:.1%} | '
                     f'{s["centre_range_signed"]["share_over_plus_10cm"]:.1%} |')
        L.append('')
    L.append('## All images, per variant\n\n| variant | centre mean | nearest abs mean | nearest signed mean |\n|---|---|---|---|')
    for v, s in record['scopes']['all images, all']['per_variant'].items():
        L.append(f'| {v} | {s["centre"]["mean"]:.3f} | {s["nearest_abs"]["mean"]:.3f} | {s["nearest_signed"]["mean"]:+.3f} |')
    o = record['scopes']['all images, all']['overall']
    L.append(f'\nFrom the camera\'s floor point instead of the robot origin (all images): nearest abs mean '
             f'{o["camera_nearest_abs"]["mean"]:.3f}, signed {o["camera_nearest_signed"]["mean"]:+.3f}.')
    (RESULTS / f'{args.out}.json').write_text(json.dumps(rounded(record), separators=(',', ':')) + '\n')
    (RESULTS / f'{args.out}.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
