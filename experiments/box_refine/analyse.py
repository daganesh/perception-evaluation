#!/usr/bin/env python3
"""Score the refined boxes against the projected true prisms (ANALYSIS ONLY: reads ground truth).

    python experiments/box_refine/analyse.py [--cache experiments/box_refine/cache]
        [--out experiments/results/box_refine]

Writes ``<out>.md`` and ``<out>.json``. Definitions: docs/box-refine.md section 1.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path

import numpy as np

from common import CACHE, EDGES, PARAMS, RESULTS, Inputs
import truth as T

V = PARAMS['verdict']
BOX_METHODS = ('det', 'grabcut', 'sam', 'sam_roi', 'corners_grabcut', 'corners_sam')
PRIMARY = ('grabcut', 'sam')
CORNER_METHODS = ('corners_grabcut', 'corners_sam')
CORNER_NAMES = ('B_left', 'B_front', 'B_right', 'T_left', 'T_front', 'T_right')
CLASS_ORDER = ('pallet', 'container', 'case', 'drum')


# ---- per-box scoring ------------------------------------------------------------------

def method_box(rec: dict, m: str):
    """The box a method reports for a record; a corner method falls back to its mask's box
    where no corners were found, and keeps the mask's per-edge fallbacks."""
    if m == 'det':
        return rec['det']
    if m in CORNER_METHODS:
        base = rec['methods'][m.replace('corners_', '')]
        c = rec['methods'].get(m)
        if c is None:
            return base['box']
        box = list(c['box'])
        for e in range(4):
            if base['fallback'][e] is not None:
                box[e] = rec['det'][e]
        return box
    return rec['methods'][m]['box']


def extent(vis, e: int) -> float:
    return float(vis[2] - vis[0]) if e in (0, 2) else float(vis[3] - vis[1])


def gross(abs_err: float, ext: float) -> bool:
    return abs_err > max(V['gross_px'], V['gross_rel'] * ext)


def box_iou(a, b) -> float:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    i = ix * iy
    return i / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i)


def score_records(records: list, inputs: Inputs, truth: T.Truth) -> tuple:
    """(scored rows, counts) with per-method signed edge errors against the visible truth."""
    rows, counts = [], defaultdict(int)
    for rec in records:
        gid = truth.gid(rec['t'], rec['index'])
        if gid is None:
            counts['false_boxes'] += 1
            continue
        objects = truth.objects(rec['t'])
        vt = T.visible_truth(inputs.cam, rec['pose'], objects, gid)
        if vt is None or vt['visible'] is None:
            counts['no_visible_truth'] += 1
            continue
        vis = vt['visible']
        row = {'rec': rec, 'gid': gid, 'class': rec['class'], 'vis': vis, 'clip': vt['clipped'],
               'hull': vt['hull'], 'states': vt['states'], 'clean': all(s == 'clean' for s in vt['states']),
               'err': {}, 'over': {}, 'iou': {}}
        for m in BOX_METHODS:
            if m != 'det' and m.replace('corners_', '') not in rec['methods']:
                continue
            if m in CORNER_METHODS and rec['class'] not in PARAMS['box_classes']:
                continue
            b = method_box(rec, m)
            row['err'][m] = T.signed_errors(b, vis)
            row['over'][m] = T.overshoot(b, vt['clipped'])
            row['iou'][m] = box_iou([b[0], b[1], b[2] + 1, b[3] + 1], [vis[0], vis[1], vis[2] + 1, vis[3] + 1])
        if rec['class'] in PARAMS['box_classes']:
            row['true_corners'] = T.true_corners(inputs.cam, rec['pose'], objects[gid])
            row['true_yaw'] = objects[gid]['yaw']
            row['yaw_sym'] = objects[gid]['yaw_symmetry_rad']
        rows.append(row)
        counts['scored'] += 1
        counts['clean' if row['clean'] else 'hidden'] += 1
    return rows, dict(counts)


# ---- statistics and the verdict -------------------------------------------------------

def edge_stats(rows: list, m: str, e: int) -> dict | None:
    xs = [(r['err'][m][e], extent(r['vis'], e)) for r in rows if m in r['err']]
    if not xs:
        return None
    s = np.array([x for x, _ in xs])
    ext = np.array([x for _, x in xs])
    a = np.abs(s)
    return {'n': len(s), 'med_signed_px': float(np.median(s)), 'med_abs_px': float(np.median(a)),
            'p90_abs_px': float(np.percentile(a, 90)), 'med_signed_rel': float(np.median(s / ext)),
            'med_abs_rel': float(np.median(a / ext)),
            'gross_share': float(np.mean([gross(x, y) for x, y in zip(a, ext)]))}


def compare(rows: list, m: str, ref: str, e: int) -> dict | None:
    """The pre-declared better/worse rule of method ``m`` against ``ref`` on edge ``e``."""
    pairs = [(abs(r['err'][m][e]), abs(r['err'][ref][e]), extent(r['vis'], e)) for r in rows
             if m in r['err'] and ref in r['err']]
    if not pairs:
        return None
    am = np.array([p[0] for p in pairs])
    ar = np.array([p[1] for p in pairs])
    ext = np.array([p[2] for p in pairs])
    gm = np.mean([gross(x, y) for x, y in zip(am, ext)])
    gr = np.mean([gross(x, y) for x, y in zip(ar, ext)])
    differ = np.abs(am - ar) > V['paired_tie_px']
    share_m = float(np.mean(am[differ] < ar[differ])) if differ.any() else 0.5

    def wins(a, b, share, ga, gb):
        return (np.median(b) - np.median(a) >= V['median_gain_px'] and share >= V['paired_better_share']
                and ga - gb <= V['gross_extra_share'])
    better = wins(am, ar, share_m, gm, gr)
    worse = wins(ar, am, 1 - share_m if differ.any() else 0.5, gr, gm)
    return {'n': len(pairs), 'med_abs_gain_px': float(np.median(ar) - np.median(am)),
            'paired_better_share': share_m, 'paired_n': int(differ.sum()),
            'gross_m': float(gm), 'gross_ref': float(gr),
            'verdict': 'better' if better else 'worse' if worse else 'neither'}


def overall(cmp_by_edge: list) -> str:
    vs = [c['verdict'] for c in cmp_by_edge if c is not None]
    if any(v == 'worse' for v in vs):
        return 'does not beat (worse on ' + ', '.join(EDGES[i] for i, c in enumerate(cmp_by_edge)
                                                       if c and c['verdict'] == 'worse') + ')'
    if any(v == 'better' for v in vs):
        return 'beats (better on ' + ', '.join(EDGES[i] for i, c in enumerate(cmp_by_edge)
                                               if c and c['verdict'] == 'better') + ')'
    return 'does not beat (better on no edge)'


# ---- corners and yaw ------------------------------------------------------------------

def corner_stats(rows: list, m: str) -> dict:
    sel = [r for r in rows if r['clean'] and r['class'] in PARAMS['box_classes'] and r.get('true_corners')]
    found, agree, errs = 0, 0, defaultdict(list)
    yaw, axis, per_box = [], [], []
    for r in sel:
        c = r['rec']['methods'].get(m)
        tc = r['true_corners']
        if c is None:
            continue
        found += 1
        agree += c['faces'] == tc['faces']
        names = ['B_left', 'B_right', 'T_left', 'T_right']
        if c['faces'] == 2 and tc['faces'] == 2:
            names += ['B_front', 'T_front']
        e_box = []
        for n in names:
            d = float(np.hypot(*(np.array(c[n]) - np.array(tc[n]))))
            errs[n].append(d)
            e_box.append(d)
        per_box.append((float(np.mean(e_box)), r))
        if c.get('yaw') is not None:
            yaw.append((math.degrees(T.yaw_error(c['yaw'], r['true_yaw'], r['yaw_sym'])), r['class'], r['gid']))
        if c.get('axis') is not None:
            axis.append((math.degrees(T.yaw_error(c['axis'], r['true_yaw'], math.pi / 2)), r['class'], r['gid']))
    out = {'boxes': len(sel), 'found': found, 'faces_agree': agree,
           'corner_px': {n: {'n': len(v), 'median': float(np.median(v)), 'p90': float(np.percentile(v, 90))}
                         for n, v in errs.items() if v}}
    y = PARAMS['yaw']

    def ysum(vals):
        if not vals:
            return None
        a = np.array(vals)
        return {'n': len(a), 'median_deg': float(np.median(a)), 'p90_deg': float(np.percentile(a, 90)),
                'wrong_side_share': float(np.mean(a > y['wrong_side_deg']))}
    out['yaw'] = ysum([v for v, _, _ in yaw])
    out['axis'] = ysum([v for v, _, _ in axis])
    out['yaw_by_class'] = {c: ysum([v for v, k, _ in yaw if k == c]) for c in PARAMS['box_classes']}
    out['axis_by_class'] = {c: ysum([v for v, k, _ in axis if k == c]) for c in PARAMS['box_classes']}
    out['yaw_by_object'] = {g: ysum([v for v, _, k in yaw if k == g]) for g in sorted({g for _, _, g in yaw})}
    ys, ax = out['yaw'], out['axis']
    out['yaw_usable'] = bool(ys and ys['median_deg'] <= y['usable_median_deg']
                             and ys['wrong_side_share'] <= y['usable_wrong_side_share'])
    out['axis_usable'] = bool(ax and ax['median_deg'] <= y['axis_usable_median_deg'])
    no6 = [v for v, _, g in yaw if g != 'row_6']
    out['yaw_without_row_6_post_hoc'] = ysum(no6)
    out['_per_box'] = per_box
    return out


# ---- report ---------------------------------------------------------------------------

def fmt(x, p=1):
    return '-' if x is None else f'{x:.{p}f}'


def pct(x):
    return '-' if x is None else f'{100 * x:.0f}%'


def edge_table(rows: list, methods, title: str) -> list:
    out = [f'**{title}** ({len(rows)} boxes). Per edge: median signed px (median signed share of '
           'extent) / median abs px / p90 abs px / gross share. Positive = estimate too large.', '',
           '| method | ' + ' | '.join(EDGES) + ' | mean IoU |', '|---|' + '---|' * 5]
    for m in methods:
        cells = []
        for e in range(4):
            s = edge_stats(rows, m, e)
            cells.append('-' if s is None else f"{s['med_signed_px']:+.1f} ({100 * s['med_signed_rel']:+.1f}%) / "
                         f"{s['med_abs_px']:.1f} / {s['p90_abs_px']:.1f} / {pct(s['gross_share'])}")
        ious = [r['iou'][m] for r in rows if m in r['iou']]
        cells.append(fmt(float(np.mean(ious)), 3) if ious else '-')
        out.append(f'| {m} | ' + ' | '.join(cells) + ' |')
    return out + ['']


def verdict_table(rows: list, methods, title: str) -> tuple:
    out = [f'**{title}**: per edge, gain in median abs error (px) / share of differing boxes where the '
           'method is better (n) / gross share method vs detection -> verdict.', '',
           '| method | ' + ' | '.join(EDGES) + ' | overall |', '|---|' + '---|' * 5]
    verdicts = {}
    for m in methods:
        cs = [compare(rows, m, 'det', e) for e in range(4)]
        cells = ['-' if c is None else f"{c['med_abs_gain_px']:+.1f} / {pct(c['paired_better_share'])} "
                 f"({c['paired_n']}) / {pct(c['gross_m'])} vs {pct(c['gross_ref'])} -> **{c['verdict']}**"
                 for c in cs]
        verdicts[m] = {'edges': cs, 'overall': overall(cs)}
        out.append(f'| {m} | ' + ' | '.join(cells) + f' | {verdicts[m]["overall"]} |')
    return out + [''], verdicts


def object_table(rows: list, methods) -> list:
    out = ['**Per object, clean boxes**: median signed error per edge, px (left / top / right / bottom).', '',
           '| object | class | n | ' + ' | '.join(methods) + ' |', '|---|---|---|' + '---|' * len(methods)]
    for g in sorted({r['gid'] for r in rows}):
        sel = [r for r in rows if r['gid'] == g]
        cells = []
        for m in methods:
            vals = [edge_stats(sel, m, e) for e in range(4)]
            cells.append('-' if vals[0] is None else ' / '.join(f"{v['med_signed_px']:+.1f}" for v in vals))
        out.append(f'| {g} | {sel[0]["class"]} | {len(sel)} | ' + ' | '.join(cells) + ' |')
    return out + ['']


def hidden_table(rows: list, methods) -> list:
    out = ['**Hidden edges of cut / occluded boxes** (descriptive): per edge, n / median signed px against the '
           'visible truth / share overshooting the unoccluded true edge by more than '
           f"{PARAMS['hidden_overshoot_px']:.0f} px.", '',
           '| method | ' + ' | '.join(EDGES) + ' |', '|---|' + '---|' * 4]
    for m in methods:
        cells = []
        for e in range(4):
            sel = [r for r in rows if r['states'][e] != 'clean' and m in r['err']]
            if not sel:
                cells.append('-')
                continue
            s = np.array([r['err'][m][e] for r in sel])
            o = np.mean([r['over'][m][e] > PARAMS['hidden_overshoot_px'] for r in sel])
            cells.append(f'{len(sel)} / {np.median(s):+.1f} / {pct(o)}')
        out.append(f'| {m} | ' + ' | '.join(cells) + ' |')
    return out + ['']


def clean_edge_rows(rows: list, e: int) -> list:
    return [r for r in rows if r['states'][e] == 'clean']


def report(rows: list, counts: dict, records: list) -> tuple:
    clean = [r for r in rows if r['clean']]
    hidden = [r for r in rows if not r['clean']]
    md = ['# Box refinement: results', '',
          'Generated by `experiments/box_refine/analyse.py`; definitions in `docs/box-refine.md` section 1.', '',
          f"Boxes on the 30 snapshot images: {len(records)}; false (unlabelled) {counts.get('false_boxes', 0)}; "
          f"no visible truth {counts.get('no_visible_truth', 0)}; scored {counts.get('scored', 0)} "
          f"(clean {counts.get('clean', 0)}, cut or occluded {counts.get('hidden', 0)}).", '']
    js = {'counts': counts}
    md += ['## Clean boxes, pooled over the four classes (primary)', '']
    md += edge_table(clean, BOX_METHODS, 'All static classes, clean boxes')
    vt, verdicts = verdict_table(clean, ('grabcut', 'sam', 'sam_roi', 'corners_grabcut', 'corners_sam'),
                                 'Verdict against the detection box, clean boxes pooled')
    md += vt
    js['verdict_pooled'] = verdicts
    md += ['**Spread (post hoc, not in the pre-declaration)**: interquartile range of the signed error as a share '
           'of the truth extent, percentage points, clean boxes. A constant bias can be modelled (as the solver\'s '
           'bottom shortfall is); spread cannot.', '', '| method | ' + ' | '.join(EDGES) + ' |', '|---|' + '---|' * 4]
    js['iqr_rel_clean_post_hoc'] = {}
    for m in BOX_METHODS:
        cells = []
        for e in range(4):
            x = np.array([r['err'][m][e] / extent(r['vis'], e) for r in clean if m in r['err']]) * 100
            q = float(np.subtract(*np.percentile(x, [75, 25]))) if len(x) else None
            js['iqr_rel_clean_post_hoc'].setdefault(m, []).append(q)
            cells.append(fmt(q))
        md.append(f'| {m} | ' + ' | '.join(cells) + ' |')
    md += ['']
    md += ['## Per class, clean boxes', '']
    js['verdict_class'] = {}
    for c in CLASS_ORDER:
        sel = [r for r in clean if r['class'] == c]
        if not sel:
            continue
        md += edge_table(sel, BOX_METHODS, f'{c}')
        if len(sel) >= V['min_boxes_per_class']:
            vt, vc = verdict_table(sel, ('grabcut', 'sam', 'sam_roi', 'corners_grabcut', 'corners_sam'), f'{c}: verdict')
            md += vt
            js['verdict_class'][c] = vc
        else:
            md += [f'{c}: fewer than {V["min_boxes_per_class"]} clean boxes, no verdict.', '']
    md += ['## Per object', '']
    md += object_table(clean, ('det', 'grabcut', 'sam', 'corners_sam'))
    md += ['## Cut and occluded boxes', '']
    js['hidden_clean_edges'] = {}
    md += ['**Their clean edges, two-sided** (per edge only the boxes where that edge is clean): median signed / '
           'median abs / p90 abs px, and the verdict against the detection.', '',
           '| method | ' + ' | '.join(EDGES) + ' |', '|---|' + '---|' * 4]
    for m in BOX_METHODS:
        cells = []
        for e in range(4):
            sel = clean_edge_rows(hidden, e)
            s = edge_stats(sel, m, e)
            c = compare(sel, m, 'det', e) if m != 'det' else None
            js['hidden_clean_edges'].setdefault(m, []).append({'stats': s, 'compare': c})
            cells.append('-' if s is None else f"n {s['n']}: {s['med_signed_px']:+.1f} / {s['med_abs_px']:.1f} / "
                         f"{s['p90_abs_px']:.1f}" + (f" -> {c['verdict']}" if c else ''))
        md.append(f'| {m} | ' + ' | '.join(cells) + ' |')
    md += ['']
    md += hidden_table(hidden, BOX_METHODS)
    # fallbacks
    md += ['## Fallbacks to the detection (all boxes)', '', '| method | whole box | border | roi_limit | person |',
           '|---|---|---|---|---|']
    for m in ('grabcut', 'sam', 'sam_roi'):
        f = defaultdict(int)
        n = 0
        for rec in records:
            if m not in rec['methods']:
                continue
            n += 1
            rs = rec['methods'][m]['fallback']
            if rs[0] == 'empty':
                f['empty'] += 1
                continue
            for x in rs:
                if x:
                    f[x] += 1
        md.append(f"| {m} | {f['empty']}/{n} | {f['border']} edges | {f['roi_limit']} edges | {f['person']} edges |")
    md += ['']
    # corners
    md += ['## Corners, faces and single-view yaw (clean boxes of pallets, containers, cases)', '']
    js['corners'] = {}
    for m in CORNER_METHODS:
        cs = corner_stats(rows, m)
        js['corners'][m] = {k: v for k, v in cs.items() if k != '_per_box'}
        md += [f"**{m}**: corners found on {cs['found']}/{cs['boxes']} views; face count agrees with the truth on "
               f"{cs['faces_agree']}/{cs['found']}.", '', '| corner | n | median px | p90 px |', '|---|---|---|---|']
        for n in CORNER_NAMES:
            v = cs['corner_px'].get(n)
            if v:
                md.append(f"| {n} | {v['n']} | {v['median']:.1f} | {v['p90']:.1f} |")
        md += ['', '| yaw | n | median deg | p90 deg | over 45 deg |', '|---|---|---|---|---|']
        for label, v in [('yaw (two faces), all', cs['yaw']), ('axis mod 90 deg, all', cs['axis'])] + \
                [(f'yaw, {c}', cs['yaw_by_class'][c]) for c in PARAMS['box_classes']] + \
                [(f'axis, {c}', cs['axis_by_class'][c]) for c in PARAMS['box_classes']]:
            if v:
                md.append(f"| {label} | {v['n']} | {v['median_deg']:.1f} | {v['p90_deg']:.1f} | {pct(v['wrong_side_share'])} |")
        v = cs['yaw_without_row_6_post_hoc']
        if v:
            md.append(f"| yaw without row_6 (post hoc) | {v['n']} | {v['median_deg']:.1f} | {v['p90_deg']:.1f} | {pct(v['wrong_side_share'])} |")
        md += ['', f"Single-view yaw usable by the pre-declared rule: **{'yes' if cs['yaw_usable'] else 'no'}**; "
               f"axis alone: **{'yes' if cs['axis_usable'] else 'no'}**.", '']
        md += ['Yaw by object (two-face views): ' + ', '.join(
            f"{g} {v['median_deg']:.0f} deg (n {v['n']}, {pct(v['wrong_side_share'])} over 45)"
            for g, v in cs['yaw_by_object'].items() if v), '']
    # runtime
    md += ['## Run time per box (indicative, CPU)', '', '| method | median ms | p90 ms |', '|---|---|---|']
    for m in ('grabcut', 'sam'):
        s = [rec['methods'][m]['seconds'] * 1000 for rec in records if m in rec['methods']]
        if s:
            md.append(f'| {m} | {np.median(s):.0f} | {np.percentile(s, 90):.0f} |')
    md += ['', 'SAM time is the image forward pass with all of its prompts (box and region prompts) divided by '
           'the number of boxes on the image.', '']
    js['edges_clean'] = {m: [edge_stats(clean, m, e) for e in range(4)] for m in BOX_METHODS}
    js['edges_clean_class'] = {c: {m: [edge_stats([r for r in clean if r['class'] == c], m, e) for e in range(4)]
                                   for m in BOX_METHODS} for c in CLASS_ORDER}
    return md, js


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=str(CACHE))
    ap.add_argument('--out', default=str(RESULTS / 'box_refine'))
    ap.add_argument('--person-diameter', type=float, default=None,
                    help='POST HOC sensitivity: person occluder diameter in m (pre-declared 1.5)')
    a = ap.parse_args()
    if a.person_diameter is not None:
        T.PERSON_DIAMETER = a.person_diameter
    data = json.loads((Path(a.cache) / 'refined.json').read_text())
    inputs = Inputs()
    rows, counts = score_records(data['records'], inputs, T.Truth(inputs))
    md, js = report(rows, counts, data['records'])
    if a.person_diameter is not None:
        md.insert(2, f'**POST-HOC SENSITIVITY RUN**: person occluder diameter {a.person_diameter} m instead of the '
                     'pre-declared 1.5 m (docs/box-refine.md section 1.9).')
        md.insert(3, '')
        js['person_diameter_post_hoc'] = a.person_diameter
    Path(a.out + '.md').write_text('\n'.join(md))
    Path(a.out + '.json').write_text(json.dumps(js, indent=1, default=float))
    print('\n'.join(md))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
