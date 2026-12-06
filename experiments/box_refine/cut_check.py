#!/usr/bin/env python3
"""POST HOC: do image-corner cuts make GrabCut move a box's remaining edges? (simulated cuts)

    python experiments/box_refine/cut_check.py [--jobs N] [--out experiments/results/box_refine_cut_check]

Pre-declared in docs/box-refine.md section 4.1 and cut_check_params.json. Every clean snapshot box
is cut at each image corner by cropping the image; GrabCut and refine_box run unchanged on the
crop. The two edges away from the corner are scored against the true silhouette clipped to the
crop. Reads ground truth (analysis only); the refinement itself sees only the cropped image, the
clipped detection box and the person boxes.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import cv2
import numpy as np

from common import CACHE, EDGES, RESULTS, Inputs, read_jsonl
import analyse as A
import refine
import shapes
import truth as T

CP = json.loads((Path(__file__).resolve().parent / 'cut_check_params.json').read_text())
# corner -> (cut edges, kept edges); edges are 0 left, 1 top, 2 right, 3 bottom
CORNERS = {'bottom_left': ((0, 3), (1, 2)), 'bottom_right': ((2, 3), (0, 1)),
           'top_left': ((0, 1), (2, 3)), 'top_right': ((1, 2), (0, 3))}
REPLAY = Path(__file__).resolve().parents[1] / 'runs' / 'box_refine_replay' / 'refined' / 'identity.grabcut.json'


def crop_rect(det, corner: str, f: float, W: int, H: int):
    """Inclusive crop [x0, y0, x1, y1] that removes fraction ``f`` of the box at ``corner``."""
    w, h = det[2] - det[0] + 1, det[3] - det[1] + 1
    dx, dy = int(round(f * w)), int(round(f * h))
    x0, y0, x1, y1 = 0, 0, W - 1, H - 1
    cut, _ = CORNERS[corner]
    if 0 in cut:
        x0 = det[0] + dx
    if 2 in cut:
        x1 = det[2] - dx
    if 1 in cut:
        y0 = det[1] + dy
    if 3 in cut:
        y1 = det[3] - dy
    return x0, y0, x1, y1


def clip_box(b, rect):
    """Box clipped to ``rect`` and shifted to its origin, or None if they do not overlap."""
    x0, y0, x1, y1 = rect
    c = [max(b[0], x0), max(b[1], y0), min(b[2], x1), min(b[3], y1)]
    if c[0] > c[2] or c[1] > c[3]:
        return None
    return [int(c[0] - x0), int(c[1] - y0), int(c[2] - x0), int(c[3] - y0)]


def refine_cut(image: np.ndarray, det, persons: list, rect):
    """GrabCut-refined box of the cropped image, in full-image coordinates, and the clipped detection."""
    x0, y0, x1, y1 = rect
    crop = np.ascontiguousarray(image[y0:y1 + 1, x0:x1 + 1])
    d = clip_box(det, rect)
    ps = [p for p in (clip_box(p, rect) for p in persons) if p is not None]
    est, _, _ = refine.refine_box(refine.grabcut_mask(crop, d), d, ps)
    off = [x0, y0, x0, y0]
    return [est[k] + off[k] for k in range(4)], [d[k] + off[k] for k in range(4)]


def truth_in_crop(hull: np.ndarray, rect):
    x0, y0, x1, y1 = rect
    c = shapes.clip_to_rect(np.asarray(hull, float) - [x0, y0], x1 - x0 + 1, y1 - y0 + 1)
    if len(c) < 3:
        return None
    return [float(c[:, 0].min() + x0), float(c[:, 1].min() + y0), float(c[:, 0].max() + x0), float(c[:, 1].max() + y0)]


def protect(est, det, kept, T_rel: float):
    """The protection rule: a kept edge moved by more than T x the detection extent keeps the detection edge."""
    out = list(est)
    for e in kept:
        if abs(est[e] - det[e]) > T_rel * A.extent(det, e):
            out[e] = det[e]
    return out


def _work(job):
    path, items = job
    image = cv2.imread(path)
    H, W = image.shape[:2]
    out = []
    for key, det, persons, hull in items:
        for corner in CORNERS:
            for f in CP['cut_fractions']:
                rect = crop_rect(det, corner, f, W, H)
                tb = truth_in_crop(np.array(hull), rect)
                if tb is None:
                    continue
                est, dclip = refine_cut(image, det, persons, rect)
                out.append({'key': key, 'corner': corner, 'f': f, 'est': est, 'det': dclip, 'truth': tb})
    return out


def edge_rows(sim, rows_by_key):
    """One row per (simulated cut, kept edge) with uncut and cut errors."""
    out = []
    for s in sim:
        r = rows_by_key[s['key']]
        for e in CORNERS[s['corner']][1]:
            ext = A.extent(s['truth'], e)
            out.append({'key': s['key'], 'class': r['class'], 'corner': s['corner'], 'f': s['f'], 'e': e, 'ext': ext,
                        'uncut': r['err']['grabcut'][e], 'uncut_ext': A.extent(r['vis'], e),
                        'cut': T.signed_errors(s['est'], s['truth'])[e],
                        'det': T.signed_errors(s['det'], s['truth'])[e],
                        'est': s['est'], 'det_box': s['det'], 'truth': s['truth']})
    return out


def share(xs) -> float:
    return float(np.mean(xs)) if len(xs) else float('nan')


def summarize(er: list) -> dict:
    g_unc = [A.gross(abs(x['uncut']), x['uncut_ext']) for x in er]
    g_cut = [A.gross(abs(x['cut']), x['ext']) for x in er]
    g_det = [A.gross(abs(x['det']), x['ext']) for x in er]
    return {'n': len(er), 'gross_uncut': share(g_unc), 'gross_cut': share(g_cut), 'gross_det': share(g_det),
            'medabs_uncut': float(np.median([abs(x['uncut']) for x in er])) if er else None,
            'medabs_cut': float(np.median([abs(x['cut']) for x in er])) if er else None,
            'medabs_det': float(np.median([abs(x['det']) for x in er])) if er else None,
            'drift_gt_gross': share([A.gross(abs(x['cut'] - x['uncut']), x['ext']) for x in er])}


def held_out(rows, inputs, Ts):
    """Real border-cut boxes: snapshot boxes with a cut edge, and row_1 on its replay frames."""
    cases = []
    for r in rows:
        if r['states'] and 'cut' in r['states'] and 'grabcut' in r['err']:
            kept = [e for e in range(4) if r['states'][e] == 'clean']
            cases.append(('snapshot', r['gid'], r['rec']['det'], A.method_box(r['rec'], 'grabcut'), r['vis'], kept))
    if REPLAY.exists():
        tr = T.Truth(inputs)
        objs = tr.objects(inputs.times[0])
        boxes = json.loads(REPLAY.read_text())['boxes']
        for rec, bx in zip(read_jsonl(inputs.session / 'input' / 'detections.jsonl'), boxes):
            t = rec['timestamp_ns']
            for i, gid in tr.assoc.get(t, {}).items():
                if gid != 'row_1' or bx[i] is None or t in inputs.times:
                    continue
                vt = T.visible_truth(inputs.cam, inputs.poses.at(t), objs, gid)
                kept = [e for e in range(4) if vt['states'][e] == 'clean']
                cases.append(('replay_row_1', gid, rec['detections'][i]['bbox'], bx[i], vt['visible'], kept))
    res = {}
    for src in ('snapshot', 'replay_row_1', 'all'):
        cs = [c for c in cases if src == 'all' or c[0] == src]
        arms = {'det': [], 'grabcut': []} | {f'T={t}': [] for t in Ts}
        for _, _, det, est, vis, kept in cs:
            for e in kept:
                ext = A.extent(vis, e)
                arms['det'].append((T.signed_errors(det, vis)[e], ext))
                arms['grabcut'].append((T.signed_errors(est, vis)[e], ext))
                for t in Ts:
                    arms[f'T={t}'].append((T.signed_errors(protect(est, det, kept, t), vis)[e], ext))
        res[src] = {'boxes': len(cs), 'edges': len(arms['det'])} | {
            a: {'medabs': float(np.median([abs(x) for x, _ in v])) if v else None,
                'gross': share([A.gross(abs(x), ext) for x, ext in v])} for a, v in arms.items()}
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=str(CACHE))
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--out', default=str(RESULTS / 'box_refine_cut_check'))
    a = ap.parse_args()
    inputs = Inputs()
    records = json.loads((Path(a.cache) / 'refined.json').read_text())['records']
    rows, _ = A.score_records(records, inputs, T.Truth(inputs))
    clean = [r for r in rows if r['clean'] and 'grabcut' in r['err']]
    by_key = {(r['rec']['t'], r['rec']['index']): r for r in clean}
    jobs = defaultdict(list)
    for (t, i), r in by_key.items():
        jobs[str(inputs.images[t])].append(((t, i), r['rec']['det'], inputs.person_boxes(t),
                                            np.asarray(r['hull']).tolist()))
    with ProcessPoolExecutor(a.jobs) as ex:
        sim = [s for part in ex.map(_work, list(jobs.items())) for s in part]
    for s in sim:
        s['key'] = tuple(s['key'])
    er = edge_rows(sim, by_key)
    P = CP['protection']
    Ts = P['T_candidates']

    groups = {}
    for f in CP['cut_fractions']:
        sel = [x for x in er if x['f'] == f]
        groups[f'f={f} all'] = summarize(sel)
        for c in CORNERS:
            groups[f'f={f} {c}'] = summarize([x for x in sel if x['corner'] == c])
        for k in A.CLASS_ORDER:
            groups[f'f={f} {k}'] = summarize([x for x in sel if x['class'] == k])
        for e in range(4):
            groups[f'f={f} edge {EDGES[e]}'] = summarize([x for x in sel if x['e'] == e])
    R = CP['confirm_rule']
    main_g = groups[f"f={R['fraction']} all"]
    rise = main_g['gross_cut'] - main_g['gross_uncut']
    general = rise >= R['min_gross_share_rise']

    sim_T = {}
    for t in Ts:
        errs = []
        for x in er:
            kept = CORNERS[x['corner']][1]
            b = protect(x['est'], x['det_box'], kept, t)
            errs.append(abs(T.signed_errors(b, x['truth'])[x['e']]))
        sim_T[t] = float(np.median(errs))
    best = min(Ts, key=lambda t: (sim_T[t], -t))
    ho = held_out(rows, inputs, Ts)

    md = ['# Box refinement: simulated image-corner cuts (POST HOC)', '',
          'Generated by `experiments/box_refine/cut_check.py`; pre-declared in `docs/box-refine.md` 4.1.', '',
          f'{len(by_key)} clean snapshot boxes x 4 corners x {len(CP["cut_fractions"])} cut sizes = {len(sim)} '
          f'simulated cuts; {len(er)} kept (two-sided) edges scored.', '',
          '**Kept edges, GrabCut, uncut vs cut** (gross = |error| > max(4 px, 15% of extent); '
          'drift = cut minus uncut estimate).', '',
          '| group | n | gross uncut | gross cut | gross det (cut) | median abs uncut / cut / det, px | gross drift |',
          '|---|---|---|---|---|---|---|']
    for name, g in groups.items():
        if g['n'] == 0:
            continue
        md.append(f"| {name} | {g['n']} | {g['gross_uncut']:.1%} | {g['gross_cut']:.1%} | {g['gross_det']:.1%} | "
                  f"{g['medabs_uncut']:.1f} / {g['medabs_cut']:.1f} / {g['medabs_det']:.1f} | {g['drift_gt_gross']:.1%} |")
    md += ['', f"**Rule** (f={R['fraction']}): gross share rise {rise:+.1%} against a required "
           f"{R['min_gross_share_rise']:+.0%}: **{'general failure' if general else 'not a general failure'}**.", '',
           '**Protection threshold on the simulated cuts** (median abs error of kept edges, px): ' +
           ', '.join(f'T={t}: {v:.2f}' for t, v in sim_T.items()) + f' (unprotected: {groups["f=0.15 all"]["medabs_cut"]:.2f} '
           f'at 0.15, {main_g["medabs_cut"]:.2f} at 0.30); chosen T={best}' +
           ('' if general else ' (for information only: the rule did not hold, so no protection is adopted)') + '.', '',
           '**Real border-cut boxes** (clean edges of boxes with a cut edge): median abs error px / gross share.', '',
           '| source | boxes | edges | det | grabcut | ' + ' | '.join(f'T={t}' for t in Ts) + ' |',
           '|---|---|---|---|---|' + '---|' * len(Ts)]
    for src, v in ho.items():
        cells = [f"{v[k]['medabs']:.1f} / {v[k]['gross']:.0%}" if v[k]['medabs'] is not None else '-'
                 for k in ['det', 'grabcut'] + [f'T={t}' for t in Ts]]
        md.append(f"| {src} | {v['boxes']} | {v['edges']} | " + ' | '.join(cells) + ' |')
    md.append('')
    js = {'simulated_cuts': len(sim), 'kept_edges': len(er), 'groups': groups, 'rule': {'rise': rise, 'general': general},
          'protection_sim_medabs': sim_T, 'chosen_T': best, 'held_out': ho,
          'worst_drifts': sorted(({'gid': by_key[x['key']]['gid'], 't': x['key'][0], 'corner': x['corner'], 'f': x['f'],
                                   'edge': EDGES[x['e']], 'uncut': x['uncut'], 'cut': x['cut']} for x in er),
                                 key=lambda d: -abs(d['cut'] - d['uncut']))[:15]}
    Path(a.out + '.md').write_text('\n'.join(md))
    Path(a.out + '.json').write_text(json.dumps(js, indent=1, default=float))
    print('\n'.join(md))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
