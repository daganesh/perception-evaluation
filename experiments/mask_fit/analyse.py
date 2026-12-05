#!/usr/bin/env python3
"""EVALUATION ONLY (reads ground truth): scores the estimates written by method.py.

    analyse.py RUN_DIR

Definitions and thresholds: docs/mask-overlap-fit.md section 1. Writes
experiments/results/mask_fit_{criteria,objects,segmentation,lockin,runtime}.{json,md}.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import pickle

import numpy as np

from common import CACHE, PARAMS, REPO, RESULTS, RunInputs, fc, read_jsonl
import overlap
import shapes
from build_variants import Source, person_track
from evaluate_submission import match
from wm_frames import wrap_angle
from worldmodel.geometry import ring_of

EV = PARAMS['evaluation']
BANDS = EV['bands']
PROBLEM = EV['problem_objects']
VARIANTS = ('identity', 'noise_s0', 'later_start_a')
OCC = PARAMS['occluders']


class Truth(RunInputs):
    def __init__(self, run: Path, name: str):
        super().__init__(run, name)
        self.session = self.run / 'sessions' / name
        gt = read_jsonl(self.session / 'ground_truth' / 'ground_truth.jsonl')
        self.truth_rows = gt
        self.truth = {o['gt_id']: o for o in gt[0]['objects']}
        self.labels = fc.detection_labels(self.session, set(self.settings['priors']) | {'person'})
        self.source_time = {r['timestamp_ns']: r['source_timestamp_ns']
                            for r in read_jsonl(self.session / 'ground_truth' / 'frames.jsonl')}
        self.trace_rows = self.rows()
        self.steps = {r['t']: r for r in self.trace_rows if r['type'] == 'step'}
        self.it000 = {t: {s['id']: np.array(s['p'], float) for s in r['tracks'] if s['cls'] != 'person'}
                      for t, r in self.steps.items()}
        self._person = person_track(Source(REPO / 'session_a'))

    def true_params(self, gid):
        o = self.truth[gid]
        a, b, h = o['size_m']
        if o['class'] == 'drum':
            return np.array([o['x'], o['y'], 0.5 * (a + b), h])
        return np.array([o['x'], o['y'], o['yaw'], max(a, b), min(a, b), h])

    def true_ring(self, gid):
        return ring_of(self.truth[gid]['class'], self.true_params(gid))

    def yaw_capable(self, gid):
        return self.truth[gid]['yaw_symmetry_rad'] > 2.0

    def errors(self, gid, p):
        """(position error m, yaw error deg) of a box-shaped parameter vector."""
        o = self.truth[gid]
        yaw = p[2] if p[3] >= p[4] else p[2] + math.pi / 2
        return (float(math.hypot(p[0] - o['x'], p[1] - o['y'])),
                math.degrees(abs(wrap_angle(yaw - o['yaw'], o['yaw_symmetry_rad']))))

    def person_xy(self, t):
        u = self.source_time[t]
        out = []
        for points in self._person.values():
            ts, xs, ys = zip(*points)
            out.append((float(np.interp(u, ts, xs)), float(np.interp(u, ts, ys))))
        return out


def band_of(d):
    return next(b for b in BANDS if b['max_m'] is None or d < b['max_m'])


# ---- object-images -------------------------------------------------------------------------

def object_images(v: Truth, source: str) -> list:
    """(object, image) pairs of the static box objects where it000 has an estimate, with the
    id of the track that speaks for it. ``source``: 'all' images or 'official' instants."""
    path = v.run / 'variants' / v.name / ('submission_all_frames.jsonl' if source == 'all' else 'submission.jsonl')
    snaps = {s['timestamp_ns']: s for s in read_jsonl(path)}
    statics = [o for o in v.truth.values() if not o['moving']]
    in_view = {r['timestamp_ns']: {o['gt_id'] for o in r['objects'] if o['in_view']} for r in v.truth_rows}
    rows, seen = [], set()
    for t in sorted(v.images):
        boxed = {g for g in v.labels[t] if g}
        seen |= boxed
        if t not in snaps:
            continue
        pose = v.poses.at(t)
        c, s = math.cos(pose[2]), math.sin(pose[2])
        preds = [{**o, 'x': pose[0] + c * o['x'] - s * o['y'], 'y': pose[1] + s * o['x'] + c * o['y']}
                 for o in snaps[t]['objects'] if o['class'] != 'person']
        due = [o for o in statics if o['gt_id'] in seen]
        pairs = {j: preds[i] for i, j, _ in match(preds, due, [EV['gate_m']] * len(due))}
        for j, obj in enumerate(due):
            if obj['class'] not in PARAMS['box_classes']:
                continue
            gid = obj['gt_id']
            d = shapes.nearest_distance(v.true_ring(gid)[0], pose[:2])
            rows.append({'t': t, 'gid': gid, 'range': d, 'band': band_of(d)['name'], 'boxed': gid in boxed,
                         'in_view': gid in in_view.get(t, ()),
                         'tid': pairs[j]['object_id'] if j in pairs else None})
    return rows


def judge(v: Truth, rows: list, estimates: dict) -> list:
    out = []
    for r in rows:
        if r['tid'] is None:
            continue
        p0 = v.it000[r['t']][r['tid']]
        p = estimates[r['t']].get(r['tid'], p0) if estimates is not None else p0
        pos0, yaw0 = v.errors(r['gid'], p0)
        pos, yaw = v.errors(r['gid'], p)
        out.append({**r, 'pos0': pos0, 'yaw0': yaw0, 'pos': pos, 'yaw': yaw})
    return out


def tally(v: Truth, rows: list) -> dict:
    if not rows:
        return {'n': 0}
    out = {'n': len(rows), 'boxed': sum(r['boxed'] for r in rows)}
    for key, suffix in (('it000', '0'), ('method', '')):
        pos = np.array([r['pos' + suffix] for r in rows])
        yaw = np.array([r['yaw' + suffix] for r in rows])
        e = {'pos_mean': float(pos.mean()), 'pos_p95': float(np.percentile(pos, 95)),
             'over_25cm': int((pos > EV['wrong_pos_m']).sum()), 'over_1m': int((pos > 1.0).sum()),
             'yaw_median': float(np.median(yaw)), 'wrong_yaw': int((yaw > EV['wrong_yaw_deg']).sum()), 'bands': {}}
        for b in BANDS:
            m = [r for r in rows if r['band'] == b['name']]
            if m:
                p = np.array([r['pos' + suffix] for r in m])
                y = np.array([r['yaw' + suffix] for r in m])
                e['bands'][b['name']] = {'n': len(m), 'boxed': sum(r['boxed'] for r in m), 'pos_mean': float(p.mean()),
                                         'within': int((y <= b['tolerance_deg']).sum()),
                                         'share_within': float((y <= b['tolerance_deg']).mean()),
                                         'wrong_yaw': int((y > EV['wrong_yaw_deg']).sum())}
        out[key] = e
    return out


def summarise(v: Truth, rows: list) -> dict:
    objects = sorted({r['gid'] for r in rows})
    return {'per_object': {g: tally(v, [r for r in rows if r['gid'] == g]) for g in objects},
            'problem': tally(v, [r for r in rows if r['gid'] in PROBLEM]),
            'others': tally(v, [r for r in rows if r['gid'] not in PROBLEM]),
            'all': tally(v, rows)}


def criteria(s: dict) -> dict:
    c = EV['criteria']
    pr = s['problem']
    gain = pr['it000']['pos_mean'] - pr['method']['pos_mean']
    near0, near = pr['it000']['bands'].get('near'), pr['method']['bands'].get('near')
    near_ok = near is None or near['share_within'] >= near0['share_within'] - c['P2_near_share_max_drop'] - 1e-12
    wrong_delta = pr['method']['wrong_yaw'] - pr['it000']['wrong_yaw']
    worse = {}
    for g, t in s['per_object'].items():
        dp = t['method']['pos_mean'] - t['it000']['pos_mean']
        dy = t['method']['wrong_yaw'] - t['it000']['wrong_yaw']
        if dp > c['P3_object_max_position_increase_m'] or dy > c['P3_object_max_wrong_yaw_increase']:
            worse[g] = {'position_m': dp, 'wrong_yaw_images': dy}
    thin = {}
    for g in PROBLEM:
        t = s['per_object'].get(g)
        b = t and t['it000']['bands'].get('near')
        if not b:
            thin[g] = 'never near'
        elif b['n'] < c['near_thin_below_object_images'] or b['boxed'] < c['near_thin_below_boxed_images']:
            thin[g] = f'too thin ({b["n"]} object-images, {b["boxed"]} boxed)'
        else:
            thin[g] = f'judged ({b["n"]} object-images, {b["boxed"]} boxed)'
    p1 = gain >= c['P1_pooled_position_gain_m']
    p2 = near_ok and wrong_delta <= c['P2_wrong_yaw_max_increase']
    p3 = not worse
    return {'P1': {'holds': bool(p1), 'problem_pos_it000': pr['it000']['pos_mean'],
                   'problem_pos_method': pr['method']['pos_mean'], 'gain_m': gain},
            'P2': {'holds': bool(p2), 'near_share_it000': near0 and near0['share_within'],
                   'near_share_method': near and near['share_within'], 'near_n': near0 and near0['n'],
                   'wrong_yaw_it000': pr['it000']['wrong_yaw'], 'wrong_yaw_method': pr['method']['wrong_yaw']},
            'P3': {'holds': bool(p3), 'objects_worse': worse},
            'success': bool(p1 and p2 and p3), 'near_support': thin}


def official_scorer(v: Truth, estimates: dict, label: str) -> dict:
    """tools/score_session.py on the official submission with the method's static box
    estimates put in."""
    snaps = read_jsonl(v.run / 'variants' / v.name / 'submission.jsonl')
    changed = []
    for snap in snaps:
        t = snap['timestamp_ns']
        pose = v.poses.at(t)
        c, s = math.cos(pose[2]), math.sin(pose[2])
        objs = []
        for o in snap['objects']:
            p = estimates[t].get(o['object_id']) if estimates is not None else None
            if p is not None:
                yaw = p[2] if p[3] >= p[4] else p[2] + math.pi / 2
                dx, dy = p[0] - pose[0], p[1] - pose[1]
                o = {**o, 'x': round(float(c * dx + s * dy), 3), 'y': round(float(-s * dx + c * dy), 3),
                     'yaw': round(float((yaw - pose[2] + math.pi / 2) % math.pi - math.pi / 2), 4)}
            objs.append(o)
        changed.append({**snap, 'objects': objs})
    out = CACHE / 'official' / f'{label}__{v.name}'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'submission.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in changed))
    from evaluate_submission import Config, score
    summary, _ = score(out / 'submission.jsonl', v.session / 'ground_truth' / 'ground_truth.jsonl', v.session / 'input',
                       REPO / 'submission_schema' / 'submission.schema.json', Config())
    loc, mem = summary['localization'], summary['memory']
    return {'pos_mean': loc['position_error_m']['mean'], 'pos_p95': loc['position_error_m']['p95'],
            'recall_25cm': loc['recall_at_tolerance_m']['0.25'], 'yaw_mean_rad': loc['yaw']['error_rad']['mean']
            if 'error_rad' in loc['yaw'] else None, 'yaw': loc['yaw'], 'in_view_found': summary['detection']['in_view']['found'],
            'false_positives': summary['detection']['predictions']['false_positive'],
            'memory': mem}


# ---- segmentation quality and self-confirmation ---------------------------------------------

def plain_iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else float('nan')


def unpack(bits, shape):
    return np.unpackbits(bits, count=shape[0] * shape[1]).reshape(shape).astype(bool)


def view_rows(v: Truth, result: dict) -> list:
    cam = v.cam
    out = []
    for (tid, key), w in result['views'].items():
        t, box = key
        step = v.steps[t]
        gid = None
        for (cls, bbox, _), label in zip(step['dets'], v.labels[t]):
            if tuple(int(x) for x in bbox) == box:
                gid = label
                break
        if gid is None or v.truth[gid]['class'] not in PARAMS['box_classes']:
            continue
        shape, window = w['shape'], w['window']
        mask, box_mask = unpack(w['mask'], shape), unpack(w['box_mask'], shape)
        occluded = unpack(w['occluded'], shape)
        Rcw, tcw = cam.cam_from_world(w['pose'])
        Rcw, tcw = Rcw[0], tcw[0]
        cam_xy = np.array(cam.cam_xy(w['pose']))
        ring, h = v.true_ring(gid)
        proxy = shapes.fill(shapes.silhouette(cam, Rcw, tcw, ring, h), window)
        limit = shapes.nearest_distance(ring, cam_xy)
        for other, o in v.truth.items():
            if other == gid or o['moving']:
                continue
            r2, h2 = v.true_ring(other)
            if shapes.nearest_distance(r2, cam_xy) < limit:
                proxy &= ~shapes.fill(shapes.silhouette(cam, Rcw, tcw, r2, h2), window)
        for x, y in v.person_xy(t):
            r2 = shapes.cylinder_ring(x, y, OCC['person_diameter_m'])
            if shapes.nearest_distance(r2, cam_xy) < limit:
                proxy &= ~shapes.fill(shapes.silhouette(cam, Rcw, tcw, r2, OCC['person_height_m']), window)
        row = {'tid': tid, 'gid': gid, 't': t, 'init': w['init'], 'fallback': w['fallback'], 'c': w['c'],
               'range': shapes.nearest_distance(ring, w['pose'][:2]),
               'iou_used': plain_iou(mask, proxy), 'iou_box': plain_iou(box_mask, proxy),
               'mask_change': 1 - plain_iou(mask, box_mask), 'prev': None}
        if w['p_prev'] is not None:
            pos, yaw = v.errors(gid, w['p_prev'])
            bad_yaw = v.yaw_capable(gid) and yaw > EV['wrong_yaw_deg']
            row['prev'] = 'wrong_yaw' if bad_yaw else ('wrong_position' if pos > EV['wrong_pos_m'] else 'right')
            row['prev_pos'], row['prev_yaw'] = pos, yaw
            cls = v.truth[gid]['class']
            hull_prev = shapes.silhouette(cam, Rcw, tcw, *ring_of(cls, w['p_prev']))
            hull_true = shapes.silhouette(cam, Rcw, tcw, ring, h)
            for name, m in (('used', mask), ('box', box_mask)):
                mv = overlap.MaskView(m, ~occluded, window, cam.W, cam.H)
                row[f'pull_{name}'] = mv.iou(hull_prev) - mv.iou(hull_true)
        # does the mask term, on this view, prefer the truth to the box fit of that time?
        cls = v.truth[gid]['class']
        mv = overlap.MaskView(mask, ~occluded, window, cam.W, cam.H)
        row['mask_iou_truth'] = mv.iou(shapes.silhouette(cam, Rcw, tcw, ring, h))
        row['mask_iou_it000'] = mv.iou(shapes.silhouette(cam, Rcw, tcw, *ring_of(cls, w['p_now'])))
        pos, yaw = v.errors(gid, w['p_now'])
        row['it000_pos'], row['it000_yaw'] = pos, yaw
        out.append(row)
    return out


def seg_summary(rows: list) -> dict:
    def block(m):
        if not m:
            return {'n': 0}
        a = np.array([r['iou_used'] for r in m])
        b = np.array([r['iou_box'] for r in m])
        d = a - b
        out = {'n': len(m), 'iou_box_median': float(np.median(b)), 'iou_proj_median': float(np.median(a)),
               'iou_box_mean': float(b.mean()), 'iou_proj_mean': float(a.mean()),
               'proj_better_by_0.05': int((d > 0.05).sum()), 'proj_worse_by_0.05': int((d < -0.05).sum()),
               'box_below_0.5': int((b < 0.5).sum()), 'proj_below_0.5': int((a < 0.5).sum()),
               'mask_change_median': float(np.median([r['mask_change'] for r in m]))}
        if 'pull_used' in m[0]:
            out['pull_box_mean'] = float(np.mean([r['pull_box'] for r in m]))
            out['pull_proj_mean'] = float(np.mean([r['pull_used'] for r in m]))
        return out

    projected = [r for r in rows if r['init'] == 'projected']
    out = {'all_views': block([dict(r) for r in rows if r['prev'] is not None]),
           'projected_by_previous': {k: block([r for r in projected if r['prev'] == k])
                                     for k in ('right', 'wrong_position', 'wrong_yaw')},
           'projected_all': block(projected),
           'per_object': {g: block([r for r in projected if r['gid'] == g]) for g in sorted({r['gid'] for r in projected})},
           'fallbacks': {}, 'mask_prefers': {}}
    for r in rows:
        if r['fallback']:
            k = f'{r["fallback"]} (previous {r["prev"]})'
            out['fallbacks'][k] = out['fallbacks'].get(k, 0) + 1
    for g in sorted({r['gid'] for r in rows}):
        m = [r for r in rows if r['gid'] == g]
        d = np.array([r['mask_iou_truth'] - r['mask_iou_it000'] for r in m])
        far = [r for r in m if r['it000_pos'] > 0.10]
        out['mask_prefers'][g] = {'n': len(m), 'truth_over_it000_share': float((d > 0).mean()),
                                  'iou_truth_median': float(np.median([r['mask_iou_truth'] for r in m])),
                                  'iou_it000_median': float(np.median([r['mask_iou_it000'] for r in m])),
                                  'n_it000_off_10cm': len(far),
                                  'truth_over_it000_share_when_off': float(np.mean(
                                      [r['mask_iou_truth'] > r['mask_iou_it000'] for r in far])) if far else None}
    return out


# ---- lock-in ---------------------------------------------------------------------------------

def lockin(v: Truth, result: dict | None, reference: dict, track_gid: dict, images: list) -> dict:
    """Transitions of wrong and right states, over boxed views of each track. ``result``
    None: it000. ``reference``: a result whose records give the boxed steps."""
    horizon = EV['recovery_horizon_views']
    records = (result or reference)['records']
    series: dict = {}
    for r in records:
        if r['boxed'] and r['tid'] in track_gid:
            series.setdefault(r['tid'], []).append(r['p'] if result else r['p_now'])
    out = {}
    for kind in ('position', 'yaw'):
        c = {'wrong': 0, 'wrong_then_right': 0, 'right': 0, 'right_then_wrong': 0}
        for tid, ps in series.items():
            gid = track_gid[tid]
            if kind == 'yaw' and not v.yaw_capable(gid):
                continue
            states = []
            for p in ps:
                pos, yaw = v.errors(gid, p)
                states.append(pos > EV['wrong_pos_m'] if kind == 'position' else yaw > EV['wrong_yaw_deg'])
            for i in range(len(states) - horizon):
                if states[i]:
                    c['wrong'] += 1
                    c['wrong_then_right'] += not states[i + horizon]
                else:
                    c['right'] += 1
                    c['right_then_wrong'] += states[i + horizon]
        out[kind] = c
    longest = {}
    suffix = '' if result else '0'
    for g in sorted({r['gid'] for r in images}):
        for kind in ('position', 'yaw'):
            if kind == 'yaw' and not v.yaw_capable(g):
                continue
            best = run = 0
            for r in sorted((r for r in images if r['gid'] == g), key=lambda r: r['t']):
                bad = (r['pos' + suffix] > EV['wrong_pos_m']) if kind == 'position' else (
                    r['yaw' + suffix] > EV['wrong_yaw_deg'])
                run = run + 1 if bad else 0
                best = max(best, run)
            longest.setdefault(g, {})[kind] = best
    out['longest_wrong_images'] = longest
    return out


def final_estimates(v: Truth, results: dict, name: str) -> dict:
    """DESCRIPTIVE, added after the results had been seen: the last estimate of each box
    object (the track with most boxed steps that are of it) in every configuration."""
    main_result = results['comb_proj', name]
    counts: dict = {}
    for r in judge(v, object_images(v, 'all'), main_result['estimates']):
        counts.setdefault(r['gid'], {}).setdefault(r['tid'], []).append(r['t'])
    out = {}
    for gid, per in sorted(counts.items()):
        tid, times = max(per.items(), key=lambda x: len(x[1]))
        t = max(times)
        o = v.truth[gid]
        rows = {'truth': {'long_m': max(o['size_m'][:2]), 'short_m': min(o['size_m'][:2]), 'height_m': o['size_m'][2]}}
        runs = {'it000': v.it000[t][tid]}
        runs.update({c: results[c, n]['estimates'][t][tid] for c, n in results if n == name})
        for key, p in runs.items():
            pos, yaw = v.errors(gid, p)
            rows[key] = {'long_m': float(max(p[3], p[4])), 'short_m': float(min(p[3], p[4])), 'height_m': float(p[5]),
                         'position_error_m': pos, 'yaw_error_deg': yaw}
        out[gid] = rows
    return out


def runtime(result: dict) -> dict:
    per = np.array([t['seg'] + t['fit'] for t in result['times'].values()])
    segm = np.array([t['seg'] for t in result['times'].values()])
    recs = result['records']
    fitted = [r for r in recs if r['fit']]
    modes: dict = {}
    for r in recs:
        if r['mode']:
            modes[r['mode']] = modes.get(r['mode'], 0) + 1
    gates = [r['gate'] for r in recs if r['gate'] is not None]
    return {'images': len(per), 'total_s': float(per.sum()), 'wall_s': result['seconds'],
            'per_image_mean_s': float(per.mean()), 'per_image_median_s': float(np.median(per)),
            'per_image_p95_s': float(np.percentile(per, 95)), 'segmentation_per_image_mean_s': float(segm.mean()),
            'fits': len(fitted), 'fit_s_each': float(sum(t['fit'] for t in result['times'].values()) / max(1, len(fitted))),
            'modes': modes, 'gate_zero': sum(g <= 0 for g in gates), 'gate_partial': sum(0 < g < 1 for g in gates),
            'gate_full': sum(g >= 1 for g in gates)}


# ---- output ----------------------------------------------------------------------------------

def rounded(x):
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rounded(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return None if math.isnan(x) else round(float(x), 5)
    if isinstance(x, (np.integer, np.bool_)):
        return x.item()
    return x


def write(name: str, data, lines: list):
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f'mask_fit_{name}.json').write_text(json.dumps(rounded(data), separators=(',', ':')) + '\n')
    (RESULTS / f'mask_fit_{name}.md').write_text('\n'.join(lines) + '\n')


def table(header: list, rows: list) -> str:
    return '\n'.join(['| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
                     + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]) + '\n'


def pct(x):
    return '-' if x is None else f'{x:.0%}'


def object_table(s: dict) -> str:
    rows = []
    for g, t in [*s['per_object'].items(), ('**problem objects**', s['problem']), ('others', s['others']),
                 ('all', s['all'])]:
        a, b = t['it000'], t['method']
        cells = [g, t['n'], f'{a["pos_mean"]:.3f} -> {b["pos_mean"]:.3f}', f'{a["pos_p95"]:.3f} -> {b["pos_p95"]:.3f}',
                 f'{a["wrong_yaw"]} -> {b["wrong_yaw"]}']
        for band in BANDS:
            x, y = a['bands'].get(band['name']), b['bands'].get(band['name'])
            cells.append('-' if not x else f'{pct(x["share_within"])} -> {pct(y["share_within"])}; '
                                           f'{x["pos_mean"]:.3f} -> {y["pos_mean"]:.3f} (n {x["n"]})')
        rows.append(cells)
    return table(['object', 'object-images', 'position mean m', 'position p95 m', 'wrong yaw (>45)',
                  'near: within 10 deg; position', 'mid: within 20 deg; position', 'far: within 45 deg; position'], rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    args = ap.parse_args(argv)
    results = {}
    for config_id, config in PARAMS['configs'].items():
        for name in config['variants']:
            with open(CACHE / f'{config_id}__{name}.pkl', 'rb') as fh:
                results[config_id, name] = pickle.load(fh)

    crit, objs, segm, lock, run_t = {}, {}, {}, {}, {}
    for name in VARIANTS:
        v = Truth(args.run.resolve(), name)
        rows = {src: object_images(v, src) for src in ('all', 'official')}
        due = {src: len(r) for src, r in rows.items()}
        unmatched = {src: sum(x['tid'] is None for x in r) for src, r in rows.items()}
        main_result = results['comb_proj', name]
        judged_main = judge(v, rows['all'], main_result['estimates'])
        counts: dict = {}
        for r in judged_main:
            counts.setdefault(r['tid'], {}).setdefault(r['gid'], 0)
            counts[r['tid']][r['gid']] += 1
        track_gid = {tid: max(c, key=c.get) for tid, c in counts.items()}
        lock[name] = {'it000': lockin(v, None, main_result, track_gid, judged_main)}
        official0 = official_scorer(v, None, 'passthrough')
        recorded = json.loads((v.run / 'variants' / name / 'official' / 'summary.json').read_text())
        assert abs(official0['pos_mean'] - recorded['localization']['position_error_m']['mean']) < 1e-9
        objs[name] = {'object_images': due, 'unmatched_by_it000': unmatched,
                      'official_scorer': {'it000': official0}}
        for config_id, config in PARAMS['configs'].items():
            if name not in config['variants']:
                continue
            res = results[config_id, name]
            judged = judge(v, rows['all'], res['estimates'])
            s = summarise(v, judged)
            off = judge(v, rows['official'], res['estimates'])
            objs[name][config_id] = {'all_images': s, 'boxed_images': summarise(v, [r for r in judged if r['boxed']]),
                                     'official_instants_in_view': summarise(v, [r for r in off if r['in_view']]),
                                     'official_instants': summarise(v, off)}
            objs[name]['official_scorer'][config_id] = official_scorer(v, res['estimates'], config_id)
            crit.setdefault(config_id, {})[name] = criteria(s)
            lock[name][config_id] = lockin(v, res, main_result, track_gid, judged)
            run_t.setdefault(config_id, {})[name] = runtime(res)
        segm[name] = seg_summary(view_rows(v, main_result))
        print('analysed', name, flush=True)

    L = ['# Mask-overlap fit: pre-declared criteria\n', 'Generated by `experiments/mask_fit/analyse.py`; '
         'definitions in docs/mask-overlap-fit.md section 1.\n']
    rows = []
    for config_id, per in crit.items():
        for name, c in per.items():
            p1, p2, p3 = c['P1'], c['P2'], c['P3']
            rows.append([config_id, name,
                         f'{"holds" if p1["holds"] else "FAILS"}: {p1["problem_pos_it000"]:.3f} -> '
                         f'{p1["problem_pos_method"]:.3f} m (gain {100 * p1["gain_m"]:+.1f} cm)',
                         f'{"holds" if p2["holds"] else "FAILS"}: near {pct(p2["near_share_it000"])} -> '
                         f'{pct(p2["near_share_method"])} (n {p2["near_n"]}); wrong yaw {p2["wrong_yaw_it000"]} -> '
                         f'{p2["wrong_yaw_method"]}',
                         'holds' if p3['holds'] else 'FAILS: ' + ', '.join(
                             f'{g} ({100 * w["position_m"]:+.1f} cm, {w["wrong_yaw_images"]:+d} yaw)'
                             for g, w in p3['objects_worse'].items()),
                         'yes' if c['success'] else 'no'])
    L.append(table(['configuration', 'variant', 'P1 position, problem objects', 'P2 yaw', 'P3 no object worse', 'success'],
                   rows))
    L.append('## Near-range support of the problem objects\n')
    L.append(table(['object', *VARIANTS], [[g, *[crit['comb_proj'][n]['near_support'][g] for n in VARIANTS]]
                                           for g in PROBLEM]))
    write('criteria', crit, L)

    L = ['# Mask-overlap fit: per object\n', 'Cells: it000 -> method. All images unless stated.\n']
    for name in VARIANTS:
        L.append(f'## `{name}`: official scorer on the official instants (all objects, in view)\n')
        rows = [[k, f'{s["pos_mean"]:.4f}', f'{s["pos_p95"]:.3f}', f'{s["recall_25cm"]:.3f}',
                 json.dumps(rounded(s['yaw'].get('error_rad', {}).get('mean'))), s['false_positives']]
                for k, s in objs[name]['official_scorer'].items()]
        L.append(table(['run', 'position mean m', 'p95 m', 'within 25 cm', 'yaw error mean rad', 'false positives'], rows))
        L.append(f'Object-images: {objs[name]["object_images"]["all"]} (it000 has no estimate within 1 m: '
                 f'{objs[name]["unmatched_by_it000"]["all"]}, left out).\n')
        for config_id, config in PARAMS['configs'].items():
            if name not in config['variants']:
                continue
            o = objs[name][config_id]
            L.append(f'## `{name}`, `{config_id}`, all images\n')
            L.append(object_table(o['all_images']))
            if config.get('main'):
                L.append(f'## `{name}`, `{config_id}`, boxed images\n')
                L.append(object_table(o['boxed_images']))
                L.append(f'## `{name}`, `{config_id}`, official instants, in view\n')
                L.append(object_table(o['official_instants_in_view']))
            far = o['all_images']['all']['method']['over_1m']
            L.append(f'Method estimates more than 1 m off: {far} object-images (it000: '
                     f'{o["all_images"]["all"]["it000"]["over_1m"]}).\n')
    write('objects', objs, L)

    L = ['# Mask-overlap fit: segmentation quality and self-confirmation (`comb_proj`)\n',
         'IoU against the proxy mask (projected true prism less nearer true prisms and the person cylinder). '
         '"Pull": IoU of the mask with the previous estimate minus with the truth.\n']
    keys = ['n', 'iou_box_median', 'iou_proj_median', 'iou_box_mean', 'iou_proj_mean', 'proj_better_by_0.05',
            'proj_worse_by_0.05', 'box_below_0.5', 'proj_below_0.5', 'mask_change_median', 'pull_box_mean',
            'pull_proj_mean']

    def cells(b):
        return [('-' if k not in b else (f'{b[k]:.3f}' if isinstance(b[k], float) else b[k])) for k in keys]

    for name, s in segm.items():
        L.append(f'## `{name}`: views where the projected start was used, by the state of the previous estimate\n')
        rows = [[k, *cells(b)] for k, b in s['projected_by_previous'].items()]
        rows.append(['all projected', *cells(s['projected_all'])])
        rows += [[g, *cells(b)] for g, b in s['per_object'].items()]
        L.append(table(['previous estimate / object', *keys], rows))
        L.append('Fallbacks to the box start: ' + ', '.join(f'{k}: {n}' for k, n in sorted(s['fallbacks'].items())) + '\n')
        L.append(f'### `{name}`: does one view\'s mask prefer the truth to the it000 box fit of that time?\n')
        L.append(table(['object', 'views', 'IoU with truth (median)', 'IoU with it000 (median)', 'truth higher',
                        'views with it000 > 10 cm off', 'truth higher there'],
                       [[g, m['n'], f'{m["iou_truth_median"]:.3f}', f'{m["iou_it000_median"]:.3f}',
                         pct(m['truth_over_it000_share']), m['n_it000_off_10cm'], pct(m['truth_over_it000_share_when_off'])]
                        for g, m in s['mask_prefers'].items()]))
    write('segmentation', segm, L)

    L = ['# Mask-overlap fit: lock-in\n', f'Over boxed views of each track: state now and {EV["recovery_horizon_views"]} '
         'boxed views later. Longest wrong episode in images.\n']
    for name, per in lock.items():
        L.append(f'## `{name}`\n')
        rows = []
        for k, d in per.items():
            p, y = d['position'], d['yaw']
            rows.append([k, f'{p["wrong_then_right"]}/{p["wrong"]}', f'{p["right_then_wrong"]}/{p["right"]}',
                         f'{y["wrong_then_right"]}/{y["wrong"]}', f'{y["right_then_wrong"]}/{y["right"]}'])
        L.append(table(['run', 'position > 25 cm, right later', 'position right, wrong later', 'yaw > 45, right later',
                        'yaw right, wrong later'], rows))
        gids = sorted(per['it000']['longest_wrong_images'])
        L.append(table(['object (longest episode: position / yaw)', *per],
                       [[g, *[' / '.join(str(per[k]['longest_wrong_images'][g].get(x, '-')) for x in ('position', 'yaw'))
                              for k in per]] for g in gids]))
    write('lockin', lock, L)

    L = ['# Mask-overlap fit: run time and use of the modes\n', 'Python on a shared 8-core machine, two jobs at a time; '
         'indicative only. Per image: segmentation plus fitting of all box tracks (the main configuration also computes '
         'the analysis-only box mask, included in segmentation).\n']
    rows = [[c, n, r['images'], f'{r["per_image_mean_s"]:.2f}', f'{r["per_image_median_s"]:.2f}',
             f'{r["per_image_p95_s"]:.2f}', f'{r["segmentation_per_image_mean_s"]:.2f}', r['fits'], f'{r["fit_s_each"]:.2f}',
             ', '.join(f'{k} {v}' for k, v in sorted(r['modes'].items())),
             f'{r["gate_zero"]} / {r["gate_partial"]} / {r["gate_full"]}']
            for c, per in run_t.items() for n, r in per.items()]
    L.append(table(['configuration', 'variant', 'images', 's per image mean', 'median', 'p95', 'segmentation s per image',
                    'fits', 's per fit', 'modes', 'gate zero / partial / full'], rows))
    write('runtime', run_t, L)
    final = {name: final_estimates(Truth(args.run.resolve(), name), results, name) for name in VARIANTS}
    L = ['# Mask-overlap fit: final size and error per object\n', 'DESCRIPTIVE, added after the results had been '
         'seen. Last image of each object\'s main track. Cells: long x short x height m; position error m.\n']
    for name, per in final.items():
        keys = list(next(iter(per.values())))
        L.append(f'## `{name}`\n')
        L.append(table(['object', *keys], [[g, *[f'{r[k]["long_m"]:.2f} x {r[k]["short_m"]:.2f} x {r[k]["height_m"]:.2f}'
                                                 + (f'; {r[k]["position_error_m"]:.3f}' if k != 'truth' else '')
                                                 for k in keys]] for g, r in per.items()]))
    write('final_sizes', final, L)
    print((RESULTS / 'mask_fit_criteria.md').read_text())


if __name__ == '__main__':
    main()
