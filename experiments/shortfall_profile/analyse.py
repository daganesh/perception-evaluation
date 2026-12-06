#!/usr/bin/env python3
"""Sum the per-track profiles of ``measure.py``, apply the pre-declared decision rule
and write the tables.

    python experiments/shortfall_profile/analyse.py MEASURE_DIR [--json OUT.json] [--out OUT.md]

EVALUATION TOOLING ONLY (the truth of each variant comes from ground truth, via the
``true_shortfalls`` that ``measure.py`` stored). Definitions:
docs/shortfall-identifiability.md section 1.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np

BOX_CLASSES = ('pallet', 'container', 'case')
BANDS = ((0.0, 1.5), (1.5, 2.0), (2.0, 3.0), (3.0, math.inf))
VERDICTS = ('identifiable', 'only_with_enough_approach', 'not_identifiable')


# ---- one profile ---------------------------------------------------------------------------

def estimate(grid: list, cost: list) -> dict:
    """Location and sharpness of the minimum of a profile on an evenly spaced grid.

    ``s_hat``: vertex of the parabola through the lowest grid value and its neighbours
    (that grid value if it is at an end: not bracketed). ``curvature``: second
    difference / step^2. ``half_width``: 1 / sqrt(curvature). ``depth``: the smaller
    rise of the cost two grid steps to either side (None if the grid ends before)."""
    g, c = np.asarray(grid, float), np.asarray(cost, float)
    i = int(np.argmin(c))
    step = float(g[1] - g[0])
    out = {'s_min_grid': float(g[i]), 'cost_min': float(c[i]), 'bracketed': 0 < i < len(g) - 1,
           's_hat': float(g[i]), 'curvature': None, 'half_width': None, 'depth': None}
    if out['bracketed']:
        second = c[i - 1] - 2 * c[i] + c[i + 1]
        if second > 0:
            out['s_hat'] = float(g[i] + 0.5 * step * (c[i - 1] - c[i + 1]) / second)
            out['curvature'] = float(second / step ** 2)
            out['half_width'] = float(1 / math.sqrt(out['curvature']))
    if i - 2 >= 0 and i + 2 < len(g):
        out['depth'] = float(min(c[i - 2], c[i + 2]) - c[i])
    return out


def passes(est: dict | None, truth: float | None, tolerance: float) -> bool:
    return bool(est is not None and truth is not None and est['bracketed']
                and abs(est['s_hat'] - truth) <= tolerance)


# ---- sums over tracks ----------------------------------------------------------------------

def range_ratio(track: dict):
    near, far = track['range_near_m'], track['range_far_m']
    return None if not near else far / near


def summed(tracks: list, config: str, keep=lambda t: True):
    """(summed cost per grid value or None, number of tracks in the sum)."""
    rows = [t['profiles'][config]['cost'] for t in tracks
            if config in t['profiles'] and keep(t) and None not in t['profiles'][config]['cost']]
    if not rows:
        return None, 0
    return [float(v) for v in np.sum(np.array(rows, float), 0)], len(rows)


def profile_estimate(grid, tracks, config, keep=lambda t: True):
    cost, n = summed(tracks, config, keep)
    if cost is None:
        return None
    return {**estimate(grid, cost), 'tracks': n, 'cost': cost}


def median(values):
    return float(np.median(values)) if len(values) else None


def variant_truth(final_tracks: list) -> dict:
    """Median true shortfall over the clean labelled boxes: all, drums, box-shaped classes."""
    every = [(t['cls'], v) for t in final_tracks for v in t.get('true_shortfalls', [])]
    drums = [v for c, v in every if c == 'drum']
    boxes = [v for c, v in every if c in BOX_CLASSES]
    return {'all': median([v for _, v in every]), 'boxes_used': len(every),
            'drum': median(drums), 'drum_boxes_used': len(drums),
            'box_shaped': median(boxes), 'box_shaped_boxes_used': len(boxes)}


# ---- the decision rule ---------------------------------------------------------------------

def rule(passed: dict, decision: dict) -> bool:
    """The pre-declared rule on ``variant -> passed``: every must-pass variant and at
    least ``noise_seeds_passing_min`` of the noise seeds."""
    if not all(passed.get(v, False) for v in decision['must_pass']):
        return False
    return sum(passed.get(v, False) for v in decision['noise_seeds']) >= decision['noise_seeds_passing_min']


def stable_from(fractions: list, flags: list):
    """The earliest time from which every later time passes (None if the last fails)."""
    first = None
    for f, ok in zip(fractions, flags):
        if ok:
            first = f if first is None else first
        else:
            first = None
    return first


def verdict(primary_rule: bool, restricted: dict) -> tuple:
    """``restricted``: R -> (rule met, every variant has enough tracks). Returns
    (verdict, smallest R that qualifies or None)."""
    if primary_rule:
        return 'identifiable', None
    for r in sorted(restricted):
        met, enough = restricted[r]
        if met and enough:
            return 'only_with_enough_approach', r
    return 'not_identifiable', None


def spearman(x, y):
    if len(x) < 3 or len(set(x)) < 2 or len(set(y)) < 2:
        return None
    from scipy.stats import spearmanr
    r = spearmanr(x, y).statistic
    return None if np.isnan(r) else float(r)


# ---- everything ----------------------------------------------------------------------------

def analyse(measured: dict, params: dict) -> dict:
    """``measured``: variant -> the dict ``measure.measure_variant`` returns."""
    d = params['decision']
    tol = d['tolerance']
    thresholds = params['range_ratio_thresholds']
    grid = params['grid']
    out = {'variants': {}, 'tolerance': tol, 'grid': grid}
    track_rows = []
    for v, m in measured.items():
        final = m['checkpoints'][-1]
        truth = variant_truth(final['tracks'])
        T = truth['all']
        rec = {'truth': truth, 'images': m['images'], 'rebuild_cost_error': m['rebuild_cost_error'],
               'times': [], 'final': {}}
        for cp in m['checkpoints']:
            row = {'fraction': cp['fraction'], 't_s': cp['t_s'], 'tracks': len(cp['tracks'])}
            for config in params['configurations']:
                est = profile_estimate(grid, cp['tracks'], config)
                if est is not None:
                    row[config] = {**est, 'passes': passes(est, T, tol)}
            for r in thresholds:
                est = profile_estimate(grid, cp['tracks'], 'all_boxes',
                                       lambda t, r=r: (range_ratio(t) or 0) >= r)
                row[f'ratio_ge_{r}'] = None if est is None else {**est, 'passes': passes(est, T, tol)}
            rec['times'].append(row)
        last = rec['times'][-1]
        fractions = [r['fraction'] for r in rec['times']]
        rec['stable_from'] = stable_from(fractions, [r.get('all_boxes', {}).get('passes', False)
                                                     for r in rec['times']])
        rec['final'] = {k: last.get(k) for k in list(params['configurations']) + [f'ratio_ge_{r}' for r in thresholds]}
        # classes
        drum = profile_estimate(grid, final['tracks'], 'all_boxes', lambda t: t['cls'] == 'drum')
        box = profile_estimate(grid, final['tracks'], 'all_boxes', lambda t: t['cls'] in BOX_CLASSES)
        agree = bool(drum and box and drum['bracketed'] and box['bracketed']
                     and abs(drum['s_hat'] - box['s_hat']) <= d['class_agreement_tolerance'])
        rec['classes'] = {'drum': drum, 'box_shaped': box, 'agree': agree}
        # convergence of the fits
        conv = [c for cp in m['checkpoints'] for t in cp['tracks'] for p in t['profiles'].values()
                for c in p['converged'] if c is not None]
        rec['fits'] = {'minimisations': len(conv), 'not_converged': int(len(conv) - sum(conv))}
        # per track
        rec['tracks'] = []
        for t in final['tracks']:
            if 'all_boxes' not in t['profiles'] or None in t['profiles']['all_boxes']['cost']:
                continue
            est = estimate(grid, t['profiles']['all_boxes']['cost'])
            ratio = range_ratio(t)
            own = median(t.get('true_shortfalls', []))
            row = {'id': t['id'], 'cls': t['cls'], 'object': t['object'], 'boxes': t['boxes'],
                   'clean_boxes': t['clean_boxes'], 'range_near_m': t['range_near_m'],
                   'range_far_m': t['range_far_m'], 'range_ratio': ratio,
                   'true_shortfall_own_boxes': own, 'true_boxes_used': len(t.get('true_shortfalls', [])),
                   **{k: est[k] for k in ('s_hat', 'bracketed', 'half_width', 'depth')},
                   'error': None if T is None else abs(est['s_hat'] - T),
                   'passes': passes(est, T, tol)}
            # how the fit absorbs the shortfall: height and distance of the minimiser along the grid
            ps = t['profiles']['all_boxes'].get('p')
            if ps and None not in ps:
                h = [p[-1] for p in ps]
                row['height_at_grid_ends'] = [h[0], h[-1]]
                shift = math.hypot(ps[-1][0] - ps[0][0], ps[-1][1] - ps[0][1])
                row['position_shift_over_grid_m'] = shift
            rec['tracks'].append(row)
            track_rows.append({**row, 'variant': v})
        out['variants'][v] = rec

    # the rule, on the primary configuration and the others, at the final time
    def met(key):
        return rule({v: bool(r['final'].get(key) and r['final'][key]['passes']) for v, r in out['variants'].items()}, d)

    out['rule'] = {key: met(key) for key in params['configurations']}
    restricted = {}
    for r in thresholds:
        key = f'ratio_ge_{r}'
        enough = all(rec['final'].get(key) is not None and rec['final'][key]['tracks'] >= d['approach_min_tracks']
                     for rec in out['variants'].values())
        restricted[r] = (met(key), enough)
    out['restricted_rule'] = {str(r): {'rule_met': a, 'enough_tracks_everywhere': b} for r, (a, b) in restricted.items()}
    out['verdict'], out['approach_ratio'] = verdict(out['rule']['all_boxes'], restricted)
    out['cut_or_occluded_boxes_need_excluding'] = bool(out['rule'].get('clean_boxes') and not out['rule']['all_boxes'])
    out['minimum_rests_on_height_priors'] = bool(out['rule']['all_boxes'] and not out['rule'].get('no_height_prior', True))
    worst = max((rec['rebuild_cost_error']['max'] or 0.0) for rec in out['variants'].values())
    out['rebuild_check'] = {'max_abs_cost_difference': worst,
                            'passed': worst <= params['rebuild_check']['max_abs_cost_difference']}

    # per track over all variants, by range ratio
    usable = [t for t in track_rows if t['error'] is not None and t['range_ratio'] is not None]
    bands = []
    for lo, hi in BANDS:
        sel = [t for t in usable if lo <= t['range_ratio'] < hi]
        bands.append({'ratio_from': lo, 'ratio_below': None if math.isinf(hi) else hi, 'tracks': len(sel),
                      'median_error': median([t['error'] for t in sel]),
                      'bracketed': sum(t['bracketed'] for t in sel),
                      'within_tolerance': sum(t['passes'] for t in sel)})
    out['per_track'] = {'bands': bands, 'tracks': len(usable),
                        'spearman_error_vs_ratio': spearman([t['range_ratio'] for t in usable],
                                                            [t['error'] for t in usable]),
                        'by_class': {name: {'tracks': len(sel), 'median_error': median([t['error'] for t in sel]),
                                            'within_tolerance': sum(t['passes'] for t in sel)}
                                     for name, sel in (('drum', [t for t in usable if t['cls'] == 'drum']),
                                                       ('box_shaped', [t for t in usable if t['cls'] != 'drum']))}}
    return out


# ---- tables --------------------------------------------------------------------------------

def _f(v, nd=3, plus=False):
    if v is None:
        return '-'
    return f'{v:+.{nd}f}' if plus else f'{v:.{nd}f}'


def _est(e, with_pass=True):
    if e is None:
        return '-'
    s = _f(e['s_hat']) if e['bracketed'] else f'{_f(e["s_hat"])} (end)'
    return s + (' ok' if with_pass and e.get('passes') else ' **no**' if with_pass else '')


def markdown(a: dict, params: dict, meta: dict) -> str:
    V = a['variants']
    L = [f'# Shortfall profile on `{meta["run"]}`\n',
         'Generated by `experiments/shortfall_profile/analyse.py` from the output of `measure.py`. Definitions and '
         'decision rule: `docs/shortfall-identifiability.md` section 1. '
         f'Tolerance {a["tolerance"]}; grid {a["grid"][0]} to {a["grid"][-1]}.\n',
         f'**Verdict: {a["verdict"].replace("_", " ")}**'
         + (f' (range ratio >= {a["approach_ratio"]})' if a['approach_ratio'] else '') + '\n',
         '## Rebuild check and fits\n',
         '| variant | fits compared | median abs cost difference | max | profile minimisations | not converged |',
         '|---|---|---|---|---|---|']
    for v, r in V.items():
        e = r['rebuild_cost_error']
        L.append(f'| {v} | {e["fits_compared"]} | {_f(e["median"], 4)} | {_f(e["max"], 4)} | '
                 f'{r["fits"]["minimisations"]} | {r["fits"]["not_converged"]} |')
    L += ['', f'Rebuild check {"passed" if a["rebuild_check"]["passed"] else "FAILED"} '
              f'(limit {params["rebuild_check"]["max_abs_cost_difference"]}).', '',
          '## Final time (all images): truth, minimum and sharpness\n',
          '`ok` / **no**: bracketed and within tolerance of the truth.\n',
          '| variant | truth T (boxes used) | T drums | T box-shaped | tracks | all_boxes s_hat | half-width w | depth | '
          'clean_boxes s_hat | no_height_prior s_hat | passes from |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for v, r in V.items():
        t, f = r['truth'], r['final']
        p = f.get('all_boxes')
        L.append(f'| {v} | {_f(t["all"])} ({t["boxes_used"]}) | {_f(t["drum"])} | {_f(t["box_shaped"])} | '
                 f'{p["tracks"] if p else "-"} | {_est(p)} | {_f(p and p["half_width"], 4)} | {_f(p and p["depth"], 1)} | '
                 f'{_est(f.get("clean_boxes"))} | {_est(f.get("no_height_prior"))} | '
                 f'{"-" if r["stable_from"] is None else format(r["stable_from"], ".0%")} |')
    L += ['', '## Rule\n', '| profile | rule met |', '|---|---|']
    for k, ok in a['rule'].items():
        L.append(f'| {k} | {"yes" if ok else "no"} |')
    for r, x in a['restricted_rule'].items():
        L.append(f'| all_boxes, range ratio >= {r} | {"yes" if x["rule_met"] else "no"}'
                 f'{"" if x["enough_tracks_everywhere"] else " (fewer than the required tracks on some variant)"} |')
    L += ['', f'Cut or occluded boxes need excluding: {"yes" if a["cut_or_occluded_boxes_need_excluding"] else "no"}. '
              f'Minimum rests on the height priors: {"yes" if a["minimum_rests_on_height_priors"] else "no"}.', '',
          '## Over time (all_boxes): s_hat after each share of the images\n']
    fractions = params['time_fractions']
    L += ['| variant | T | ' + ' | '.join(f'{f:.0%}' for f in fractions) + ' |', '|---|---|' + '---|' * len(fractions)]
    for v, r in V.items():
        by = {x['fraction']: x for x in r['times']}
        L.append(f'| {v} | {_f(r["truth"]["all"])} | ' + ' | '.join(_est(by.get(f, {}).get('all_boxes')) for f in fractions) + ' |')
    L += ['', 'Half-width w over time:\n',
          '| variant | ' + ' | '.join(f'{f:.0%}' for f in fractions) + ' |', '|---|' + '---|' * len(fractions)]
    for v, r in V.items():
        by = {x['fraction']: x for x in r['times']}
        L.append(f'| {v} | ' + ' | '.join(_f((by.get(f, {}).get('all_boxes') or {}).get('half_width'), 4) for f in fractions) + ' |')
    L += ['', '## Restricted to tracks seen over a range ratio of at least R (final time)\n',
          '| variant | T | ' + ' | '.join(f'R = {r}: s_hat (tracks)' for r in params['range_ratio_thresholds']) + ' |',
          '|---|---|' + '---|' * len(params['range_ratio_thresholds'])]
    for v, r in V.items():
        cells = []
        for th in params['range_ratio_thresholds']:
            e = r['final'].get(f'ratio_ge_{th}')
            cells.append('-' if e is None else f'{_est(e)} ({e["tracks"]})')
        L.append(f'| {v} | {_f(r["truth"]["all"])} | ' + ' | '.join(cells) + ' |')
    L += ['', '## Drums and box-shaped classes (all_boxes, final time)\n',
          '| variant | T drums | drums s_hat (tracks) | T box-shaped | box-shaped s_hat (tracks) | agree |', '|---|---|---|---|---|---|']
    for v, r in V.items():
        c, t = r['classes'], r['truth']
        cell = lambda e: '-' if e is None else f'{_est(e, False)} ({e["tracks"]})'  # noqa: E731
        L.append(f'| {v} | {_f(t["drum"])} | {cell(c["drum"])} | {_f(t["box_shaped"])} | {cell(c["box_shaped"])} | '
                 f'{"yes" if c["agree"] else "no"} |')
    pt = a['per_track']
    L += ['', '## Per track, all variants, by range ratio (all_boxes, final time)\n',
          '| range ratio | tracks | bracketed | within tolerance | median abs(s_hat - T) |', '|---|---|---|---|---|']
    for b in pt['bands']:
        name = f'>= {b["ratio_from"]}' if b['ratio_below'] is None else f'{b["ratio_from"]} - {b["ratio_below"]}'
        L.append(f'| {name} | {b["tracks"]} | {b["bracketed"]} | {b["within_tolerance"]} | {_f(b["median_error"])} |')
    L += ['', f'Spearman rank correlation of abs(s_hat - T) with the range ratio over {pt["tracks"]} tracks: '
              f'{_f(pt["spearman_error_vs_ratio"], 2, True)}. '
          + '; '.join(f'{k}: {x["within_tolerance"]} of {x["tracks"]} within tolerance, median error {_f(x["median_error"])}'
                      for k, x in pt['by_class'].items()) + '.', '']
    for v in ('identity', 'no_bottom_bias'):
        if v not in V:
            continue
        L += [f'## Per track: `{v}` (T = {_f(V[v]["truth"]["all"])})\n',
              '| track | object | boxes (clean) | range near - far m (ratio) | s_hat | w | depth | true shortfall of its own '
              'clean boxes (n) | fitted height at s = grid ends | position shift over the grid, m |',
              '|---|---|---|---|---|---|---|---|---|---|']
        for t in sorted(V[v]['tracks'], key=lambda t: -(t['range_ratio'] or 0)):
            h = t.get('height_at_grid_ends')
            L.append(f'| {t["id"]} | {t["object"] or "-"} | {t["boxes"]} ({t["clean_boxes"]}) | '
                     f'{_f(t["range_near_m"], 1)} - {_f(t["range_far_m"], 1)} ({_f(t["range_ratio"], 2)}) | '
                     f'{_est(t)} | {_f(t["half_width"], 4)} | {_f(t["depth"], 2)} | '
                     f'{_f(t["true_shortfall_own_boxes"])} ({t["true_boxes_used"]}) | '
                     f'{"-" if not h else f"{h[0]:.2f} - {h[1]:.2f}"} | {_f(t.get("position_shift_over_grid_m"), 2)} |')
        L.append('')
    L += ['## Summed profiles, cost minus its minimum (all_boxes, final time)\n',
          '| variant | ' + ' | '.join(f'{s:g}' for s in a['grid']) + ' |', '|---|' + '---|' * len(a['grid'])]
    for v, r in V.items():
        p = r['final'].get('all_boxes')
        if p:
            L.append(f'| {v} | ' + ' | '.join(f'{c - p["cost_min"]:.1f}' for c in p['cost']) + ' |')
    return '\n'.join(L) + '\n'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('measured', type=Path, help='the output folder of measure.py')
    ap.add_argument('--json', type=Path)
    ap.add_argument('--out', type=Path)
    args = ap.parse_args(argv)
    meta = json.loads((args.measured / '_meta.json').read_text())
    params = meta['params']
    measured = {v: json.loads((args.measured / f'{v}.json').read_text()) for v in meta['variants']}
    a = analyse(measured, params)
    text = markdown(a, params, meta)
    if args.out:
        args.out.write_text(text)
    else:
        print(text)
    if args.json:
        record = {'run': meta['run'], 'run_commit': meta['run_commit'], 'settings_sha256': meta['settings_sha256'],
                  'params': params, **a}
        args.json.write_text(json.dumps(record, separators=(',', ':')) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
