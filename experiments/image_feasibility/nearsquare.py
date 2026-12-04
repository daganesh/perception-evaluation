#!/usr/bin/env python3
"""(d) Near-square footprints: what views can resolve, and when to report no yaw.

    nearsquare.py RUN_DIR

1. Noise-free boxes of the true prism from the robot's actual poses, and from invented
   orbits: the solver's cost of the quarter-turned minimum above the right one, and the
   linearised standard deviation of (length - width).
2. Policies that report ``yaw: null``, applied to it000's own estimates (all dev variants).
Reads ground truth. Writes experiments/results/image_feasibility_nearsquare.{json,md}.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import pickle

import numpy as np

from common import CACHE, PARAMS, RESULTS, Variant, fc, true_params, yaw_error
from evaluate import rounded
from surface_distance import variant_rows
from worldmodel import seams
from worldmodel import static as static_mod
from worldmodel.geometry import ring_of

OBJECTS = ('row_6', 'side_3', 'row_2', 'row_5', 'back_2', 'row_3', 'back_3')
NS = PARAMS['near_square']


class _Model:
    def __init__(self, cam, settings):
        self.cam, self.cfg, self.priors = cam, dict(settings['params']), settings['priors']
        self.seams = seams.build(settings['algorithms'], self.cfg)
        self.trace = None


def synthetic_track(model, cls, truth, poses):
    """A track holding noise-free detector-style boxes of the true prism from ``poses``."""
    cam, cfg = model.cam, model.cfg
    ring, h = ring_of(cls, truth)
    track = None
    for k, pose in enumerate(poses):
        Rcw, tcw = cam.cam_from_world(pose)
        box = cam.project_prism(Rcw, tcw, ring, h, cfg['shrink'])[0]
        if np.isnan(box).any() or box[2] - box[0] < 8 or box[3] - box[1] < 8:
            continue
        if track is None:
            track = static_mod.StaticTrack('s', cls, model, pose, box, k)
        track.add(pose, box, [False] * 4, k, 1.0)
    return track


def information(model, cls, truth, poses) -> dict:
    track = synthetic_track(model, cls, truth, poses)
    if track is None:
        return {'views': 0}
    track.p = truth.copy()
    res = fc.residual_of(track)
    found = {}
    for label, psi in (('right', truth[2]), ('wrong', truth[2] + math.pi / 2)):
        turned = np.array([truth[0], truth[1], psi, truth[3], truth[4], truth[5]])
        found[label] = fc.fit_hypothesis(res, psi, [turned, truth], math.pi / 4)
    out = {'views': track.hits, 'cost_right': found['right']['cost'],
           'cost_delta': found['wrong']['cost'] - found['right']['cost']}
    # linearised spread of the sizes around the truth (boxes and priors)
    r0 = res(truth)
    J = np.empty((len(r0), 6))
    for j in range(6):
        step = np.zeros(6)
        step[j] = 1e-5
        J[:, j] = (res(truth + step) - res(truth - step)) / 2e-5
    n = 4 * track.hits
    for label, rows in (('with_priors', slice(None)), ('boxes_only', slice(0, n))):
        info = J[rows].T @ J[rows]
        cov = np.linalg.pinv(info)
        a = np.array([0, 0, 0, 1, -1, 0.0])
        out[f'sigma_l_minus_w_{label}'] = float(math.sqrt(max(0.0, a @ cov @ a)))
    # independent Gaussian noise: the cost difference is about N(d, 2d)
    d = max(out['cost_delta'], 0.0)
    out['p_correct_if_noise_independent'] = float(0.5 * (1 + math.erf(math.sqrt(d / 2) / math.sqrt(2))))
    return out


def orbit(truth, span_deg, views=20, radius=4.0, centre_deg=0.0):
    """Robot poses on an arc round the object, the camera's bearing offset from the object's long axis."""
    out = []
    for a in np.linspace(-span_deg / 2, span_deg / 2, views):
        b = truth[2] + math.radians(centre_deg + a)
        x, y = truth[0] + radius * math.cos(b), truth[1] + radius * math.sin(b)
        out.append((x, y, math.atan2(truth[1] - y, truth[0] - x)))
    return out


def information_study(variant) -> dict:
    model = _Model(variant.cam, variant.settings)
    with open(CACHE / f'{variant.name}.pkl', 'rb') as fh:
        cache = pickle.load(fh)
    out = {}
    for gid in OBJECTS:
        obj = variant.truth[gid]
        truth = true_params(obj)
        keys = sorted(cache['objects'][gid]['obs'])
        poses = [cache['objects'][gid]['obs'][k]['pose'] for k in keys]
        bearings = []
        for p in poses:
            b = math.atan2(p[1] - truth[1], p[0] - truth[0]) - truth[2]
            bearings.append(math.degrees((b + math.pi / 2) % math.pi - math.pi / 2))
        entry = {'size_long_short': [float(truth[3]), float(truth[4])],
                 'ratio': float(truth[3] / truth[4]), 'class': obj['class'],
                 'bearing_from_long_axis_deg': [float(min(bearings)), float(max(bearings))],
                 'actual_views': information(model, obj['class'], truth, poses)}
        if obj['yaw_symmetry_rad'] > 2.0:
            for label, span, centre in (('end_on_0deg_arc', 0, 0), ('diagonal_45deg_arc', 0, 45),
                                        ('arc_30deg_at_0', 30, 0), ('arc_90deg_at_45', 90, 45),
                                        ('arc_180deg', 180, 45), ('arc_360deg', 342, 45)):
                entry[label] = information(model, obj['class'], truth, orbit(truth, span, centre_deg=centre))
        out[gid] = entry
    return out


def policies(run: Path, variants: list) -> dict:
    """it000's yaw reported or withheld, per object-image."""
    rows = []
    for name in variants:
        variant = Variant(run, name)
        states = {row['t']: {s['id']: s for s in row['tracks']} for row in variant.rows() if row['type'] == 'step'}
        snaps = {}
        with open(run / 'variants' / name / 'submission_all_frames.jsonl') as fh:
            for line in fh:
                s = json.loads(line)
                snaps[s['timestamp_ns']] = s
        ties = {}
        cached = CACHE / f'{name}.pkl'
        if cached.exists():
            with open(cached, 'rb') as fh:
                cache = pickle.load(fh)
            for gid, rec in cache['objects'].items():
                for im in rec.get('images', []):
                    f = rec['fits'][im['fit']]
                    ties[gid, im['t']] = abs(f['keep']['cost'] - f['turn']['cost'])
        # the matched estimate of every object-image
        from evaluate_submission import match
        statics = {g: o for g, o in variant.truth.items() if not o['moving']}
        for r in variant_rows(run, name):
            obj = statics[r['gid']]
            if obj['class'] == 'drum':
                continue
            pose = variant.poses.at(r['t'])
            c, s = math.cos(pose[2]), math.sin(pose[2])
            preds = [{**o, 'x': pose[0] + c * o['x'] - s * o['y'], 'y': pose[1] + s * o['x'] + c * o['y']}
                     for o in snaps[r['t']]['objects'] if o['class'] == obj['class']]
            pairs = match(preds, [obj], [1.0])
            if not pairs:
                continue
            est = preds[pairs[0][0]]
            p = states[r['t']][est['object_id']]['p']
            long_, short = max(p[3], p[4]), min(p[3], p[4])
            error = yaw_error(np.array(p), obj['yaw']) if obj['yaw_symmetry_rad'] > 2.0 else 0.0
            rows.append({'variant': name, 'gid': r['gid'], 't': r['t'], 'wrong': error > math.radians(45),
                         'diff': long_ - short, 'ratio': long_ / short, 'tie': ties.get((r['gid'], r['t'])),
                         'square_truth': obj['yaw_symmetry_rad'] < 2.0})
    rules = {'always report': lambda r: False}
    for tau in NS['abs_tau_m']:
        rules[f'null if |l-w| < {tau:g} m'] = lambda r, tau=tau: r['diff'] < tau
    for tau in NS['ratio_tau']:
        rules[f'null if l/w < {tau:g}'] = lambda r, tau=tau: r['ratio'] < tau
    for tau in NS['cost_tie']:
        rules[f'null if |cost keep - turn| < {tau:g}'] = lambda r, tau=tau: r['tie'] is not None and r['tie'] < tau
    out = {}
    for label, rule in rules.items():
        selected = [r for r in rows if not label.startswith('null if |cost') or r['tie'] is not None]
        per = {}
        for gid in sorted({r['gid'] for r in selected}) + ['all']:
            mine = [r for r in selected if gid in ('all', r['gid'])]
            kept = [r for r in mine if not rule(r)]
            gone = [r for r in mine if rule(r)]
            per[gid] = {'images': len(mine), 'coverage': len(kept) / len(mine),
                        'wrong_reported': sum(r['wrong'] for r in kept), 'wrong_share_reported':
                        sum(r['wrong'] for r in kept) / len(kept) if kept else None,
                        'wrong_withheld': sum(r['wrong'] for r in gone),
                        'right_withheld': sum(not r['wrong'] for r in gone),
                        'wrong_share_withheld': sum(r['wrong'] for r in gone) / len(gone) if gone else None}
        out[label] = {'variants': sorted({r['variant'] for r in selected}), 'per_object': per}
    return out


def markdown(info: dict, pol: dict) -> str:
    L = ['# Near-square footprints\n', 'Generated by `experiments/image_feasibility/nearsquare.py`.\n',
         '## What noise-free boxes can say (identity; the solver\'s own cost, priors included)\n',
         'Cost delta: quarter-turned minimum above the right one. P: chance of the right pick if every box had '
         'independent noise of the solver\'s sigma (optimistic).\n',
         '| object | class | long x short m (ratio) | views | bearing range from long axis, deg | cost delta | P | '
         'sigma(l-w) m: with priors / boxes only |', '|---|---|---|---|---|---|---|---|']
    for g, e in info.items():
        a = e['actual_views']
        s = e['size_long_short']
        L.append(f'| {g} | {e["class"]} | {s[0]:.2f} x {s[1]:.2f} ({e["ratio"]:.2f}) | {a["views"]} | '
                 f'{e["bearing_from_long_axis_deg"][0]:.0f} to {e["bearing_from_long_axis_deg"][1]:.0f} | '
                 f'{a["cost_delta"]:.2f} | {a["p_correct_if_noise_independent"]:.0%} | '
                 f'{a["sigma_l_minus_w_with_priors"]:.3f} / {a["sigma_l_minus_w_boxes_only"]:.3f} |')
    L += ['\nInvented views (20 boxes, 4 m from the object; angles from its long axis). Cost delta (sigma(l-w) with '
          'priors):\n']
    names = [k for k in info['row_6'] if k.startswith(('end', 'diag', 'arc'))]
    L.append('| object | ' + ' | '.join(names) + ' |\n|---|' + '---|' * len(names))
    for g, e in info.items():
        if names[0] in e:
            L.append(f'| {g} | ' + ' | '.join(
                f'{e[k]["cost_delta"]:.2f} ({e[k]["sigma_l_minus_w_with_priors"]:.3f})' if e[k]['views'] else '-'
                for k in names) + ' |')
    L += ['\n## Reporting `yaw: null` (it000 estimates, all images with a matched estimate)\n']
    for label, p in pol.items():
        L.append(f'### {label} ({len(p["variants"])} variant(s))\n')
        L.append('| object | images | yaw coverage | wrong share among reported | withheld: wrong / right | wrong share '
                 'among withheld |\n|---|---|---|---|---|---|')
        for g, r in p['per_object'].items():
            f = lambda v: '-' if v is None else f'{v:.0%}'  # noqa: E731
            L.append(f'| {g} | {r["images"]} | {r["coverage"]:.0%} | {f(r["wrong_share_reported"])} | '
                     f'{r["wrong_withheld"]} / {r["right_withheld"]} | {f(r["wrong_share_withheld"])} |')
        L.append('')
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    args = ap.parse_args(argv)
    run = args.run.resolve()
    info = information_study(Variant(run, 'identity'))
    variants = list(json.loads((run / 'summary.json').read_text())['variants'])
    pol = policies(run, variants)
    (RESULTS / 'image_feasibility_nearsquare.json').write_text(
        json.dumps(rounded({'run': run.name, 'information': info, 'policies': pol}), separators=(',', ':')) + '\n')
    text = markdown(info, pol)
    (RESULTS / 'image_feasibility_nearsquare.md').write_text(text)
    print(text)


if __name__ == '__main__':
    main()
