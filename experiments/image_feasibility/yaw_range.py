#!/usr/bin/env python3
"""(f) Additional metric (tooling only): yaw accuracy by the range to the object.

    yaw_range.py RUNS_DIR [--runs NAME ...] [--out image_feasibility_yaw_range]

Definitions: docs/image-feasibility.md section 1.1 and params.json ``range_yaw``.
Reads recorded submissions and ground truth; the run folders are not written to.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import pickle

import numpy as np

import shapes
from common import CACHE, PARAMS, RESULTS, Variant, read_jsonl, true_params, wrap_angle, yaw_error
from evaluate import object_images, pick, rounded
from evaluate_submission import match
from worldmodel.geometry import ring_of

RY = PARAMS['range_yaw']
BANDS = RY['bands']
KINDS = ('within', 'outside', 'null', 'missing')


def band_of(d: float) -> dict:
    return next(b for b in BANDS if b['max_m'] is None or d < b['max_m'])


def classify(pred, obj, band) -> tuple:
    if pred is None:
        return 'missing', None
    if pred['yaw'] is None:
        return 'null', None
    e = math.degrees(abs(wrap_angle(pred['world_yaw'] - obj['yaw'], obj['yaw_symmetry_rad'])))
    return ('within' if e <= band['tolerance_deg'] else 'outside'), e


def variant_rows(run: Path, name: str) -> list:
    variant = Variant(run, name)
    statics = [o for o in variant.truth.values() if not o['moving']]
    base = run / 'variants' / name
    times = sorted(variant.images)
    in_view = {r['timestamp_ns']: {o['gt_id'] for o in r['objects'] if o['in_view']} for r in variant.truth_rows}
    rows = []
    for source, path in (('all', base / 'submission_all_frames.jsonl'), ('official', base / 'submission.jsonl')):
        snaps = {s['timestamp_ns']: s for s in read_jsonl(path)}
        seen = set()
        for k, t in enumerate(times):
            boxed = {g for g in variant.labels[t] if g}
            seen |= boxed
            if t not in snaps:
                continue
            pose = variant.poses.at(t)
            c, s = math.cos(pose[2]), math.sin(pose[2])
            preds = [{**o, 'x': pose[0] + c * o['x'] - s * o['y'], 'y': pose[1] + s * o['x'] + c * o['y'],
                      'world_yaw': None if o['yaw'] is None else o['yaw'] + pose[2]}
                     for o in snaps[t]['objects'] if o['class'] != 'person']
            due = [o for o in statics if o['gt_id'] in seen]
            pairs = {j: preds[i] for i, j, _ in match(preds, due, [RY['gate_m']] * len(due))}
            for j, obj in enumerate(due):
                if obj['class'] == 'drum':
                    continue
                d = shapes.nearest_distance(ring_of(obj['class'], true_params(obj))[0], pose[:2])
                band = band_of(d)
                kind, e = classify(pairs.get(j), obj, band)
                near_ok = e is not None and e <= BANDS[0]['tolerance_deg']
                rows.append({'variant': name, 'source': source, 'gid': obj['gt_id'], 'k': k, 't': t, 'range': d,
                             'band': band['name'], 'kind': kind, 'error': e, 'near_ok': near_ok,
                             'boxed': obj['gt_id'] in boxed, 'in_view': obj['gt_id'] in in_view.get(t, ())})
    return rows


SCOPES = {'all images': lambda r: r['source'] == 'all',
          'all images, boxed': lambda r: r['source'] == 'all' and r['boxed'],
          'all images, not boxed': lambda r: r['source'] == 'all' and not r['boxed'],
          'official instants': lambda r: r['source'] == 'official',
          'official instants, in view': lambda r: r['source'] == 'official' and r['in_view']}


def tally(rows: list) -> dict:
    n = len(rows)
    c = {k: sum(r['kind'] == k for r in rows) for k in KINDS}
    e = np.array([r['error'] for r in rows if r['error'] is not None])
    out = {'n': n, **c, 'share_within_of_yaw': c['within'] / len(e) if len(e) else None,
           'share_within_of_due': c['within'] / n if n else None}
    if len(e):
        out['error_deg'] = {'mean': float(e.mean()), 'median': float(np.median(e)), 'p90': float(np.percentile(e, 90)),
                            'p95': float(np.percentile(e, 95)), 'max': float(e.max())}
        out['over_45deg'] = int((e > 45).sum())
    return out


def banded(rows: list) -> dict:
    out = {}
    for scope, keep in SCOPES.items():
        sel = [r for r in rows if keep(r)]
        out[scope] = {b['name']: {'all': tally([r for r in sel if r['band'] == b['name']]),
                                  'per_object': {g: tally([r for r in sel if r['band'] == b['name'] and r['gid'] == g])
                                                 for g in sorted({r['gid'] for r in sel if r['band'] == b['name']})}}
                      for b in BANDS}
    return out


def lock_ranges(rows: list) -> list:
    out = []
    sel = [r for r in rows if r['source'] == 'all']
    for name, gid in sorted({(r['variant'], r['gid']) for r in sel}):
        mine = sorted((r for r in sel if r['variant'] == name and r['gid'] == gid), key=lambda r: r['k'])
        first = mine[0]
        nearest = min(range(len(mine)), key=lambda i: (round(mine[i]['range'], 6), i))
        row = {'variant': name, 'gid': gid, 'range_first_box_m': first['range'], 'range_nearest_m': mine[nearest]['range'],
               'approached': first['range'] - mine[nearest]['range'] >= RY['approach_min_gain_m'],
               'kind_at_nearest': mine[nearest]['kind'], 'error_at_nearest_deg': mine[nearest]['error'],
               'within_near_tolerance_at_nearest': mine[nearest]['near_ok']}
        if row['approached']:
            bad = [i for i in range(nearest + 1) if not mine[i]['near_ok']]
            if bad and bad[-1] == nearest:
                row['lock_range_m'] = None
            else:
                row['lock_range_m'] = mine[bad[-1] + 1 if bad else 0]['range']
                row['locked_from_first_box'] = not bad
        out.append(row)
    return out


def selectors_by_band(run: Path, names: list) -> dict:
    """The candidate each selector picks, judged with the band tolerance (cached variants only)."""
    rows = []
    for name in names:
        if not (CACHE / f'{name}.scores.pkl').exists():
            continue
        variant = Variant(run, name)
        with open(CACHE / f'{name}.pkl', 'rb') as fh:
            cache = pickle.load(fh)
        with open(CACHE / f'{name}.scores.pkl', 'rb') as fh:
            scores = pickle.load(fh)
        refits = {}
        for path in CACHE.glob(f'{name}.refit_*.pkl'):
            with open(path, 'rb') as fh:
                for gid, modes in pickle.load(fh).items():
                    refits.setdefault(gid, {}).update(modes)
        order = {t: i for i, t in enumerate(sorted(variant.images))}
        for r in object_images(variant, name):
            obj = variant.truth[r['gid']]
            pose = variant.poses.at(r['t'])
            band = band_of(shapes.nearest_distance(ring_of(obj['class'], true_params(obj))[0], pose[:2]))
            rec = cache['objects'][r['gid']]
            image = next(i for i in rec['images'] if i['t'] == r['t'])
            fit = rec['fits'][r['fit']]
            deg = lambda p: math.degrees(yaw_error(p, obj['yaw']))  # noqa: E731
            row = {'variant': name, 'gid': r['gid'], 'band': band['name'], 'tol': band['tolerance_deg'],
                   'it000': deg(image['solver_p'])}
            for s in ('cost', 'S1', 'S2', 'S3', 'S6', 'H1'):
                side = pick(s, fit, scores[r['gid']]['fits'][r['fit']])
                row[s] = deg(fit[side]['p']) if side else row['it000']
            for mode, data in refits.get(r['gid'], {}).items():
                if order[r['t']] % data['every'] == 0 and r['fit'] in data['fits']:
                    sectors = data['fits'][r['fit']]
                    side = min(('keep', 'turn'), key=lambda x: sectors[x]['cost'])
                    row[mode] = deg(sectors[side]['p'])
            rows.append(row)
    out = {}
    names_present = sorted({r['variant'] for r in rows})
    for band in [b['name'] for b in BANDS]:
        sel = [r for r in rows if r['band'] == band]
        entry = {}
        for gid in sorted({r['gid'] for r in sel}) + ['all']:
            mine = [r for r in sel if gid in ('all', r['gid'])]
            e = {'n': len(mine)}
            for s in ('it000', 'cost', 'S1', 'S2', 'S3', 'S6', 'H1', 'C1', 'C1t', 'F1', 'F2'):
                have = [r for r in mine if s in r]
                if have:
                    e[s] = {'n': len(have), 'within': sum(r[s] <= r['tol'] for r in have),
                            'over_45': sum(r[s] > 45 for r in have),
                            'it000_within_same_images': sum(r['it000'] <= r['tol'] for r in have),
                            'it000_over_45_same_images': sum(r['it000'] > 45 for r in have)}
            entry[gid] = e
        out[band] = entry
    return {'variants': names_present, 'bands': out}


def _pct(v):
    return '-' if v is None else f'{v:.0%}'


def markdown(records: dict, selectors: dict, base: str) -> str:
    L = ['# Yaw accuracy by range (additional metric, analysis tooling)\n',
         'Generated by `experiments/image_feasibility/yaw_range.py`; definitions in docs/image-feasibility.md '
         'section 1.1. The bands and tolerances are an assumption.\n']
    rec = records[base]
    for scope in SCOPES:
        L.append(f'## `{base}`, {scope} (all listed variants pooled)\n')
        L.append('| band (tolerance) | object | n | within / outside / null / missing | share within (of yaw) | error deg '
                 'median / p90 / max | over 45 deg |\n|---|---|---|---|---|---|---|')
        for b in BANDS:
            data = rec['banded'][scope][b['name']]
            for g, t in [('**all**', data['all']), *data['per_object'].items()]:
                if not t['n']:
                    continue
                e = t.get('error_deg')
                L.append(f'| {b["name"]} ({b["tolerance_deg"]}) | {g} | {t["n"]} | {t["within"]} / {t["outside"]} / '
                         f'{t["null"]} / {t["missing"]} | {_pct(t["share_within_of_yaw"])} | '
                         + (f'{e["median"]:.1f} / {e["p90"]:.1f} / {e["max"]:.0f}' if e else '-')
                         + f' | {t.get("over_45deg", 0)} |')
        L.append('')
    L.append('## `identity` and all variants: share within tolerance per band, by variant (all images)\n')
    L.append('| variant | near | mid | far |\n|---|---|---|---|')
    for v, per in rec['per_variant'].items():
        L.append(f'| {v} | ' + ' | '.join(f'{_pct(per[b["name"]]["share_within_of_yaw"])} of {per[b["name"]]["n"]}'
                                          for b in BANDS) + ' |')
    L.append(f'\n## Yaw lock range (`{base}`)\n')
    L.append('Objects that get at least 1 m closer than at their first box. Lock range: true range from which yaw stays '
             'within 10 deg through the closest approach.\n')
    L.append('| variant | object | range at first box m | closest m | lock range m | at closest: error deg |\n|---|---|---|---|---|---|')
    for r in rec['lock']:
        if not r['approached']:
            continue
        lock = 'not locked' if r['lock_range_m'] is None else (
            f'{r["lock_range_m"]:.1f}' + (' (from first box)' if r.get('locked_from_first_box') else ''))
        e = r['error_at_nearest_deg']
        L.append(f'| {r["variant"]} | {r["gid"]} | {r["range_first_box_m"]:.1f} | {r["range_nearest_m"]:.1f} | {lock} | '
                 f'{r["kind_at_nearest"] if e is None else f"{e:.1f}"} |')
    never = sorted({r['gid'] for r in rec['lock'] if not r['approached']})
    L.append(f'\nObjects that never get 1 m closer than at their first box (in some variant): {", ".join(never) or "none"}.\n')
    if len(records) > 1:
        L.append('## Phase 1 runs: share within tolerance (of estimates with yaw)\n')
        L.append('| run | all images near | mid | far | official near | mid | far | locked / approached (variant-objects) |\n'
                 '|---|---|---|---|---|---|---|---|')
        for name, r in records.items():
            cells = [f'{_pct(r["banded"][s][b["name"]]["all"]["share_within_of_yaw"])} of {r["banded"][s][b["name"]]["all"]["n"]}'
                     for s in ('all images', 'official instants') for b in BANDS]
            approached = [x for x in r['lock'] if x['approached']]
            locked = sum(x['lock_range_m'] is not None for x in approached)
            L.append(f'| {name} | ' + ' | '.join(cells) + f' | {locked} / {len(approached)} |')
        L.append('')
    L.append(f'## Selectors by band: candidate picked, judged with the band tolerance (variants: '
             f'{", ".join(selectors["variants"])}; post hoc for bands)\n')
    L.append('Cells: within tolerance / n (it000 on the same images). Only the wrong-yaw-capable objects; C1, C1t, F1, F2 '
             'on their evaluated images only.\n')
    keys = ('cost', 'S1', 'S2', 'S3', 'S6', 'H1', 'C1', 'C1t', 'F1', 'F2')
    L.append('| band | object | ' + ' | '.join(keys) + ' |\n|---|---|' + '---|' * len(keys))
    for band, per in selectors['bands'].items():
        for g, e in per.items():
            L.append(f'| {band} | {g} | ' + ' | '.join(
                f'{e[k]["within"]}/{e[k]["n"]} ({e[k]["it000_within_same_images"]})' if k in e else '-' for k in keys) + ' |')
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('runs_dir', type=Path)
    ap.add_argument('--base', default='it000_baseline_refactor')
    ap.add_argument('--runs', nargs='+')
    ap.add_argument('--out', default='image_feasibility_yaw_range')
    args = ap.parse_args(argv)
    root = args.runs_dir.resolve()
    names = args.runs or sorted(p.parent.name for p in root.glob('*/summary.json'))
    records = {}
    for name in [args.base] + [n for n in names if n != args.base]:
        run = root / name
        summary = json.loads((run / 'summary.json').read_text())
        rows = [r for v in summary['variants'] for r in variant_rows(run, v)]
        records[name] = {'variants': list(summary['variants']), 'banded': banded(rows), 'lock': lock_ranges(rows),
                         'per_variant': {v: {b['name']: tally([r for r in rows if r['variant'] == v and r['source'] == 'all'
                                                               and r['band'] == b['name']]) for b in BANDS}
                                         for v in summary['variants']}}
        print(name, len(rows), flush=True)
    selectors = selectors_by_band(root / args.base, records[args.base]['variants'])
    slim = {n: (r if n == args.base else {'variants': r['variants'], 'per_variant': r['per_variant'], 'lock': r['lock'],
                                          'banded': {s: {b: {'all': v['all']} for b, v in d.items()}
                                                     for s, d in r['banded'].items()}}) for n, r in records.items()}
    (RESULTS / f'{args.out}.json').write_text(
        json.dumps(rounded({'definitions': RY, 'runs': slim, 'selectors_by_band': selectors}), separators=(',', ':')) + '\n')
    text = markdown(records, selectors, args.base)
    (RESULTS / f'{args.out}.md').write_text(text)
    print(text)


if __name__ == '__main__':
    main()
