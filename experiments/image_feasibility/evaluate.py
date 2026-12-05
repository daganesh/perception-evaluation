#!/usr/bin/env python3
"""Step 3: the pre-declared image sets and what each score picks on them.

    evaluate.py RUN_DIR --variants identity [...] [--name image_feasibility_selectors]

Writes experiments/results/<name>.json and .md. Reads ground truth (analysis only).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import pickle

import numpy as np

from common import CACHE, PARAMS, RESULTS, WRONG_RAD, Variant, true_params, yaw_error

MARGIN = PARAMS['cost_margin']
TH = PARAMS['thresholds']
SELECTORS = ('cost', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'H1')


def pick(selector: str, fit: dict, score: dict):
    """'keep', 'turn' or None."""
    if selector == 'cost':
        return 'keep' if fit['keep']['cost'] <= fit['turn']['cost'] else 'turn'
    if selector == 'H1':
        if abs(fit['keep']['cost'] - fit['turn']['cost']) > MARGIN:
            return pick('cost', fit, score)
        return pick('S2', fit, score)
    a, b = score['keep'][selector], score['turn'][selector]
    if not (math.isfinite(a) and math.isfinite(b)) or abs(a - b) <= 1e-9:
        return None
    return 'keep' if a > b else 'turn'


def right_side(fit: dict, true_yaw: float):
    ok = [s for s in ('keep', 'turn') if yaw_error(fit[s]['p'], true_yaw) <= WRONG_RAD]
    return ok[0] if len(ok) == 1 else None


def object_images(variant: Variant, name: str) -> list:
    """One row per object-image of the box objects whose yaw can be wrong."""
    with open(CACHE / f'{name}.pkl', 'rb') as fh:
        cache = pickle.load(fh)
    with open(CACHE / f'{name}.scores.pkl', 'rb') as fh:
        scores = pickle.load(fh)
    rows = []
    for gid in variant.box_objects():
        rec = cache['objects'].get(gid)
        if not rec or not rec['images']:
            continue
        true_yaw = variant.truth[gid]['yaw']
        for image in rec['images']:
            fit = rec['fits'][image['fit']]
            score = scores[gid]['fits'][image['fit']]
            right = right_side(fit, true_yaw)
            row = {'variant': name, 'gid': gid, 't': image['t'], 'fit': image['fit'], 'boxed': image['boxed'],
                   'wrong': bool(yaw_error(image['solver_p'], true_yaw) > WRONG_RAD),
                   'usable': right is not None, 'boxes': len(fit['keys'])}
            if right is not None:
                other = 'turn' if right == 'keep' else 'keep'
                row['cost_delta'] = fit[other]['cost'] - fit[right]['cost']      # positive: right is cheaper
                for s in SELECTORS:
                    got = pick(s, fit, score)
                    row[s] = None if got is None else ('right' if got == right else 'wrong')
                for s in ('S1', 'S2', 'S3', 'S4', 'S5', 'S6'):
                    row[s + '_delta'] = score[right][s] - score[other][s]
            rows.append(row)
    return rows


def sets(rows: list) -> dict:
    usable = [r for r in rows if r['usable']]
    return {'bad': [r for r in usable if r['wrong'] and r['cost_delta'] <= MARGIN],
            'good': [r for r in usable if not r['wrong']],
            'wrong_all': [r for r in usable if r['wrong']]}


def tally(rows: list, selector: str) -> dict:
    s = sets(rows)
    out = {}
    for key, rs in s.items():
        n = len(rs)
        right = sum(r[selector] == 'right' for r in rs)
        wrong = sum(r[selector] == 'wrong' for r in rs)
        out[key] = {'n': n, 'picks_right': right, 'picks_wrong': wrong, 'no_pick': n - right - wrong,
                    'share_right': right / n if n else None, 'share_wrong': wrong / n if n else None}
    usable = [r for r in rows if r['usable']]
    # counterfactual: wrong object-images if the selector alone chose (no pick: it000's yaw)
    out['wrong_if_selected'] = sum((r[selector] == 'wrong') if r[selector] else r['wrong'] for r in usable)
    out['wrong_it000'] = sum(r['wrong'] for r in usable)
    out['usable'] = len(usable)
    out['left_out'] = len(rows) - len(usable)
    return out


def verdict(pooled: dict, without: dict) -> str:
    def ok(t):
        b, g = t['bad']['share_right'], t['good']['share_wrong']
        return (b is not None and g is not None and b >= TH['bad_set_pick_right_min']
                and g <= TH['good_set_pick_wrong_max'])
    a, b = ok(pooled), ok(without)
    return 'passes' if a and b else ('passes partly' if a or b else 'fails')


def summarise(rows: list, selectors=SELECTORS) -> dict:
    out = {}
    objects = sorted({r['gid'] for r in rows})
    for s in selectors:
        per = {g: tally([r for r in rows if r['gid'] == g], s) for g in objects}
        pooled = tally(rows, s)
        without = tally([r for r in rows if r['gid'] != 'row_5'], s)
        out[s] = {'per_object': per, 'pooled': pooled, 'without_row_5': without, 'verdict': verdict(pooled, without)}
    return out


def _share(t, key, which):
    n = t[key]['n']
    return '-' if not n else f'{t[key]["picks_" + which]}/{n} ({t[key]["picks_" + which] / n:.0%})'


def markdown(summary: dict, title: str, selectors=SELECTORS) -> str:
    L = [f'### {title}\n',
         'Bad set: picks the **right** candidate (needs >= 60%). Good set: picks the **wrong** one (needs <= 5%).\n',
         '| score | pooled bad: right | pooled good: wrong | without row_5 bad: right | without row_5 good: wrong | verdict |',
         '|---|---|---|---|---|---|']
    for s in selectors:
        p, w = summary[s]['pooled'], summary[s]['without_row_5']
        L.append(f'| {s} | {_share(p, "bad", "right")} | {_share(p, "good", "wrong")} | {_share(w, "bad", "right")} | '
                 f'{_share(w, "good", "wrong")} | {summary[s]["verdict"]} |')
    L += ['', 'Per object, bad set picks right / good set picks wrong:\n',
          '| object | ' + ' | '.join(selectors) + ' |', '|---|' + '---|' * len(selectors)]
    for g in summary[selectors[0]]['per_object']:
        cells = []
        for s in selectors:
            t = summary[s]['per_object'][g]
            cells.append(f'{_share(t, "bad", "right")} / {_share(t, "good", "wrong")}')
        L.append(f'| {g} | ' + ' | '.join(cells) + ' |')
    L += ['', 'Counterfactual wrong object-images if the score alone chose between the two candidates '
          '(no pick keeps it000\'s; not a simulation of a solver):\n',
          '| set | it000 | ' + ' | '.join(selectors) + ' |', '|---|---|' + '---|' * len(selectors)]
    for key, label in (('pooled', 'all objects'), ('without_row_5', 'without row_5')):
        first = summary[selectors[0]][key]
        L.append(f'| {label} (of {first["usable"]}, {first["left_out"]} left out) | {first["wrong_it000"]} | '
                 + ' | '.join(str(summary[s][key]['wrong_if_selected']) for s in selectors) + ' |')
    return '\n'.join(L) + '\n'


def segmentation_quality(variant: Variant, name: str) -> dict:
    with open(CACHE / f'{name}.views.pkl', 'rb') as fh:
        views = pickle.load(fh)
    out = {}
    for gid, per in views.items():
        if not per:
            continue
        iou = np.array([v['proxy_iou'] for v in per.values()])
        rect = np.array([v['boxrect_iou'] for v in per.values()])
        hidden = np.array([v['true_hidden_share'] for v in per.values()])
        clear = hidden < 0.05
        out[gid] = {'cls': variant.truth[gid]['class'], 'boxes': len(iou),
                    'iou_median': float(np.nanmedian(iou)), 'iou_p10': float(np.nanpercentile(iou, 10)),
                    'iou_below_0p5': float(np.nanmean(iou < 0.5)),
                    'iou_median_unhidden': float(np.nanmedian(iou[clear])) if clear.any() else None,
                    'iou_median_hidden': float(np.nanmedian(iou[~clear])) if (~clear).any() else None,
                    'hidden_over_5pct': float(np.mean(~clear)),
                    'box_rectangle_iou_median': float(np.nanmedian(rect))}
    return out


def dontcare_quality(variant: Variant, name: str) -> dict:
    """Causal don't-care against the true one: share of the truly covered target pixels it also covers."""
    with open(CACHE / f'{name}.views.pkl', 'rb') as fh:
        views = pickle.load(fh)
    out = {}
    for gid, per in views.items():
        both = true = causal = 0
        for v in per.values():
            both += int((v['dc_causal'] & v['dc_true']).sum())
            true += int(v['dc_true'].sum())
            causal += int(v['dc_causal'].sum())
        out[gid] = {'true_pixels': true, 'causal_pixels': causal,
                    'recall': both / true if true else None, 'precision': both / causal if causal else None}
    return out


def timing(name: str) -> dict:
    with open(CACHE / f'{name}.scores.pkl', 'rb') as fh:
        scores = pickle.load(fh)
    with open(CACHE / f'{name}.views.pkl', 'rb') as fh:
        views = pickle.load(fh)
    keys = ('segment_s', 'dontcare_s', 'silhouette_s', 'silhouette_n', 'edge_s', 'photo_s')
    tot = {k: sum(s['timing'].get(k, 0) for s in scores.values()) for k in keys}
    boxes = sum(len(v) for v in views.values())
    images = len({v['t'] for per in views.values() for v in per.values()})
    n = max(1, tot['silhouette_n'])
    return {'boxes': boxes, 'images': images,
            'segment_ms_per_box': 1e3 * tot['segment_s'] / max(1, boxes),
            'segment_ms_per_image_box_objects': 1e3 * tot['segment_s'] / max(1, images),
            'dontcare_ms_per_box': 1e3 * tot['dontcare_s'] / max(1, boxes),
            'silhouette_us_per_candidate_view': 1e6 * tot['silhouette_s'] / n,
            'edge_us_per_candidate_view': 1e6 * tot['edge_s'] / n,
            'photometric_us_per_candidate_view': 1e6 * tot['photo_s'] / n}


def rounded(v):
    if isinstance(v, float):
        return None if not math.isfinite(v) else round(v, 4)
    if isinstance(v, dict):
        return {k: rounded(x) for k, x in v.items()}
    if isinstance(v, list):
        return [rounded(x) for x in v]
    if isinstance(v, (np.floating, np.integer)):
        return rounded(v.item())
    return v


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variants', nargs='+', default=['identity'])
    ap.add_argument('--name', default='image_feasibility_selectors')
    args = ap.parse_args(argv)
    record = {'run': args.run.name, 'params': PARAMS, 'variants': {}}
    text = [f'# Image-score selectors on `{args.run.name}`\n', 'Generated by `experiments/image_feasibility/evaluate.py`.\n']
    everything = []
    for name in args.variants:
        variant = Variant(args.run.resolve(), name)
        rows = object_images(variant, name)
        everything += rows
        s = summarise(rows)
        seg = segmentation_quality(variant, name)
        record['variants'][name] = {'selectors': s, 'segmentation': seg, 'dont_care': dontcare_quality(variant, name),
                                    'timing': timing(name)}
        text.append(markdown(s, f'Variant `{name}`'))
        text.append('Segmentation against the proxy (true silhouette less true nearer silhouettes):\n\n'
                    '| object | class | boxes | IoU median | IoU p10 | share < 0.5 | median, not hidden | median, hidden '
                    '| box-rectangle IoU median |\n|---|---|---|---|---|---|---|---|---|\n' + ''.join(
                        f'| {g} | {r["cls"]} | {r["boxes"]} | {r["iou_median"]:.2f} | {r["iou_p10"]:.2f} | '
                        f'{r["iou_below_0p5"]:.0%} | {r["iou_median_unhidden"] or float("nan"):.2f} | '
                        f'{r["iou_median_hidden"] or float("nan"):.2f} | {r["box_rectangle_iou_median"]:.2f} |\n'
                        for g, r in seg.items()))
        text.append('Runtime (one process): ' + json.dumps(rounded(record['variants'][name]['timing'])) + '\n')
    if len(args.variants) > 1:
        s = summarise(everything)
        record['all_variants'] = s
        text.append(markdown(s, 'All listed variants pooled (not independent: one recording)'))
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f'{args.name}.json').write_text(json.dumps(rounded(record), separators=(',', ':')) + '\n')
    (RESULTS / f'{args.name}.md').write_text('\n'.join(text))
    print('\n'.join(text))


if __name__ == '__main__':
    main()
