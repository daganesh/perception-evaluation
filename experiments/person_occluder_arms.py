#!/usr/bin/env python3
"""it062: the three arms that isolate the person occluder, side by side.

    python experiments/person_occluder_arms.py [--runs experiments/runs] [--out it062_arms]
    python experiments/person_occluder_arms.py --with-arms --out it063_arms     # adds arm S (it063)

Reads the recorded results (experiments/results/<name>.json) of the baseline and the
arms (for the baseline and it060 their re-runs, it062_rerun_<name>.json, if present), and, where the run folders exist, their traces. Writes
experiments/results/<out>.md and .json: per object and per variant for every arm,
the pre-declared readings P1 to P5 (docs/it062-results.md, section 1.4), every
per-object regression against the baseline over the limits of criterion OA5, how
often a person was offered as an occluder and refused, and the run times.

The limits of P1 to P3 are computed from the baseline and arm A as declared: half
of arm A's excess over the baseline removed, half of its gain kept.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'solver')]
import iterations  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402

BASE = 'it001_baseline_dev11'
ARMS = {'A': 'it060_obs_predicted_occlusion', 'N': 'it062a_probe_occlusion_no_person',
        'C': 'it062_obs_occlusion_person_cap_1m'}
ARM_S = 'it063_obs_occlusion_person_arms'      # the 1 m cap with the arms-out silhouette
SINGLED = ('side_3', 'row_6', 'row_5')
MAX_YAW_IMAGES, MAX_POS_M = 10, 0.05          # OA5
P5_IMAGES = 10
BORDER = 3                                    # px: a box this near the image border counts as cut (observation.BORDER_PX)
VARIANT_METRICS = ('off_pos_mean', 'af_pos_mean', 'af_yaw45_share', 'af_wrong_yaw_images', 'af_yaw_flips',
                   'af_static_fp', 'af_static_dup', 'af_static_missed', 'time_step_p50_ms')


def per_object(result):
    """object -> {'yaw': sum of wrong-yaw images, 'pos': mean over variants, 'flips': sum}."""
    out = {}
    for v in result['variants'].values():
        for gid, o in v['objects'].items():
            e = out.setdefault(gid, {'yaw': 0, 'pos': [], 'flips': 0})
            e['yaw'] += o['yaw_over_45deg']
            e['flips'] += o['yaw_flips']
            if o['pos_mean'] is not None:
                e['pos'].append(o['pos_mean'])
    return {g: {'yaw': e['yaw'], 'flips': e['flips'], 'pos': sum(e['pos']) / len(e['pos']) if e['pos'] else None}
            for g, e in out.items()}


def regressions(result, base):
    """[variant, object, wrong-yaw images gained, position gained] over OA5's limits."""
    out = []
    for name, v in result['variants'].items():
        for gid, o in v['objects'].items():
            r = base['variants'][name]['objects'].get(gid)
            if r is None:
                continue
            dy = o['yaw_over_45deg'] - r['yaw_over_45deg']
            dp = (o['pos_mean'] - r['pos_mean']) if None not in (o['pos_mean'], r['pos_mean']) else 0.0
            if dy > MAX_YAW_IMAGES or dp > MAX_POS_M:
                out.append([name, gid, dy, round(dp, 3)])
    return out


def readings(objects):
    """P1 to P5 with their limits, from the per-object sums of the baseline and the arms."""
    base, a, n, c = (objects[k] for k in ('base', 'A', 'N', 'C'))
    limit = {g: (base[g]['yaw'] + a[g]['yaw']) / 2 for g in SINGLED}       # half the excess, or half the gain
    rows = []
    for pid, gid, text in (('P1', 'side_3', 'the person occluder accounts for the harm to side_3'),
                           ('P2', 'row_6', 'the person occluder accounts for the harm to row_6'),
                           ('P3', 'row_5', "row_5's gain does not depend on the person")):
        premise = a[gid]['yaw'] < base[gid]['yaw'] if gid == 'row_5' else a[gid]['yaw'] > base[gid]['yaw']
        rows.append({'id': pid, 'text': text, 'object': gid, 'baseline': base[gid]['yaw'], 'A': a[gid]['yaw'],
                     'limit': limit[gid], 'N': n[gid]['yaw'], 'premise_holds': premise,
                     'holds': premise and n[gid]['yaw'] <= limit[gid]})
    rows.append({'id': 'P4', 'text': 'the 1 m cap is enough to get that',
                 'C': {g: c[g]['yaw'] for g in SINGLED}, 'limits': limit,
                 'holds': all(r['premise_holds'] for r in rows) and all(c[g]['yaw'] <= limit[g] for g in SINGLED)})
    d = {g: c[g]['yaw'] - n[g]['yaw'] for g in ('side_3', 'row_6')}
    rows.append({'id': 'P5', 'text': 'a recently seen person is a useful occluder', 'C_minus_N': d,
                 'holds': min(d.values()) < -P5_IMAGES and max(d.values()) <= P5_IMAGES})
    return rows


def readings_arms(objects, limit):
    """S1 to S4 of it063 (docs/it063-results.md, 1.4), with it062's limits."""
    c, s_ = objects['C'], objects['S']
    rows = [{'id': pid, 'text': text, 'object': g, 'C': c[g]['yaw'], 'S': s_[g]['yaw'], 'limit': limit[g],
             'holds': s_[g]['yaw'] <= limit[g]}
            for pid, g, text in (('S1', 'side_3', 'the arms repair side_3'), ('S2', 'row_6', 'the arms repair row_6'),
                                 ('S3', 'row_5', 'the arms do not cost row_5 its gain'))]
    d = {g: s_[g]['yaw'] - c[g]['yaw'] for g in ('side_3', 'row_6')}
    rows.append({'id': 'S4', 'text': 'the arms matter at all', 'S_minus_C': d,
                 'holds': max(abs(x) for x in d.values()) > P5_IMAGES})
    return rows


def cut_by_border(box, width, height):
    return box[0] <= BORDER or box[1] <= BORDER or box[2] >= width - 1 - BORDER or box[3] >= height - 1 - BORDER


def people_of(run: Path, width, height):
    """From a capped arm's traces: per variant, the decisions and the boxed persons."""
    out = {}
    for trace in sorted(run.glob('variants/*/trace.jsonl.gz')):
        variant = trace.parent.name
        e = out[variant] = {'offered': 0, 'refused': 0, 'offered_boxed': 0, 'refused_boxed': 0,
                            'offered_boxed_cut': 0, 'refused_boxed_cut': 0, 'offered_unboxed': 0,
                            'refused_unboxed': 0, 'person_images': 0, 'person_images_over_1m': 0,
                            'person_images_cut': 0, 'person_images_cut_over_1m': 0,
                            'moved_boxes': 0, 'moved_boxes_with_person': 0, 'radius_refused': []}
        for row in read_trace(trace):
            if row['type'] != 'step':
                continue
            om = row['observation_model']
            people = {k['id'] for k in row['tracks'] if k['cls'] == 'person'}
            e['moved_boxes'] += len(om['moved_boxes'])
            e['moved_boxes_with_person'] += sum(1 for m in om['moved_boxes'] if people & set(m[2]))
            cut = {pid: cut_by_border(row['dets'][i][1], width, height) for pid, i in row['matched'].items()
                   if pid in people}
            stated = {}
            for _, pid, radius, used, boxed in om.get('people', []):
                kind = ('boxed_cut' if cut.get(pid) else 'boxed') if boxed else 'unboxed'
                e['offered'] += 1
                e['refused'] += not used
                for key in {kind, 'boxed'} if boxed else {kind}:
                    e[f'offered_{key}'] += 1
                    e[f'refused_{key}'] += not used
                if not used:
                    e['radius_refused'].append(radius)
                if boxed:
                    stated[pid] = radius
            # once per person and image (a person is offered once per target it is nearer than)
            for pid, radius in stated.items():
                e['person_images'] += 1
                e['person_images_over_1m'] += radius > 1.0
                e['person_images_cut'] += bool(cut.get(pid))
                e['person_images_cut_over_1m'] += bool(cut.get(pid)) and radius > 1.0
        r = sorted(e.pop('radius_refused'))
        e['refused_radius_median'] = r[len(r) // 2] if r else None
        e['refused_radius_max'] = r[-1] if r else None
    return out


def moved_of(run: Path):
    """From any arm's traces: boxes stored with a moved edge, and with a person among the occluders."""
    moved = person = 0
    for trace in sorted(run.glob('variants/*/trace.jsonl.gz')):
        for row in read_trace(trace):
            if row['type'] != 'step':
                continue
            people = {k['id'] for k in row['tracks'] if k['cls'] == 'person'}
            boxes = row['observation_model']['moved_boxes']
            moved += len(boxes)
            person += sum(1 for m in boxes if people & set(m[2]))
    return {'moved_boxes': moved, 'moved_boxes_with_person': person}


def fmt(x, nd=3):
    return '-' if x is None else (f'{x:.{nd}f}' if isinstance(x, float) else str(x))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--runs', type=Path, default=iterations.RUNS)
    ap.add_argument('--out', default='it062_arms')
    ap.add_argument('--with-arms', action='store_true', help='add arm S, it063')
    args = ap.parse_args(argv)
    arms = {**ARMS, 'S': ARM_S} if args.with_arms else dict(ARMS)
    names = {'base': BASE, **arms}
    # the baseline and it060 have recorded results from another machine: their re-runs on
    # this one are stored beside them as it062_rerun_<name>.json and are what is compared
    results = {k: iterations.result(f'it062_rerun_{n}') or iterations.result(n) for k, n in names.items()}
    missing = [names[k] for k, r in results.items() if r is None]
    if missing:
        print('no recorded result for', ', '.join(missing), file=sys.stderr)
        return 2
    variants = list(results['base']['variants'])
    objects = {k: per_object(r) for k, r in results.items()}
    order = sorted(objects['base'], key=lambda g: -objects['base'][g]['yaw'])
    keys = tuple(names)
    head = ' / '.join(keys)
    data = {
        'arms': names, 'commits': {k: r['git']['commit'] for k, r in results.items()},
        'objects': objects,
        'variants': {v: {k: {m: results[k]['variants'][v]['metrics'][m] for m in VARIANT_METRICS} for k in keys}
                     for v in variants},
        'singled': {g: {v: {k: {'yaw': results[k]['variants'][v]['objects'][g]['yaw_over_45deg'],
                                'pos': results[k]['variants'][v]['objects'][g]['pos_mean']} for k in keys}
                        for v in variants} for g in SINGLED},
        'readings': readings(objects),
        'regressions': {k: regressions(results[k], results['base']) for k in arms},
        'means': {k: {m: sum(results[k]['variants'][v]['metrics'][m] for v in variants) / len(variants)
                      for m in VARIANT_METRICS} for k in keys},
    }
    image = json.loads((REPO / 'session_a' / 'input' / 'calibration.json').read_text())['image']
    width, height = image['width'], image['height']
    data['people'] = {k: people_of(args.runs / arms[k], width, height) for k in ('N', 'C', 'S')
                      if k in arms and (args.runs / arms[k]).exists()}
    data['moved'] = {k: moved_of(args.runs / n) for k, n in arms.items() if (args.runs / n).exists()}
    if args.with_arms:
        limit = {r['object']: r['limit'] for r in data['readings'] if 'object' in r}
        data['readings_arms'] = readings_arms(objects, limit)

    L = ['# it062: arms isolating the person occluder', '',
         'Generated by `experiments/person_occluder_arms.py`. Arms: ' + ', '.join(
             f'**{k}** `{n}` ({data["commits"][k][:7]})' for k, n in names.items()) + '.',
         'A: person always an occluder (it060). N: never. C: while its stated radius is at most 1 m.'
         + (' S: as C, with the arm bar added to the body column.' if args.with_arms else ''), '',
         '## Per object, 11 variants', '',
         f'| object | wrong-yaw images (sum) {head} | position mean, m {head} | flips (sum) {head} |',
         '|---|---|---|---|']
    for g in order:
        L.append(f'| {g} | ' + ' | '.join(' / '.join(fmt(objects[k][g][f]) for k in keys) for f in ('yaw', 'pos', 'flips'))
                 + ' |')
    L += ['', '## Per variant', '',
          f'| variant | wrong-yaw images {head} | wrong-yaw share | all-images position m | official position m |',
          '|---|---|---|---|---|']
    for v in [*variants, 'mean']:
        src = data['means'] if v == 'mean' else {k: data['variants'][v][k] for k in keys}
        L.append(f'| {v} | ' + ' | '.join(' / '.join(fmt(src[k][m], 1 if (v == "mean" and m == "af_wrong_yaw_images") else 3)
                                                     for k in keys)
                                          for m in ('af_wrong_yaw_images', 'af_yaw45_share', 'af_pos_mean', 'off_pos_mean')) + ' |')
    for g in SINGLED:
        L += ['', f'## {g} per variant', '', f'| variant | wrong-yaw images {head} | position m {head} |',
              '|---|---|---|']
        for v in variants:
            e = data['singled'][g][v]
            L.append(f'| {v} | ' + ' / '.join(fmt(e[k]['yaw']) for k in keys) + ' | '
                     + ' / '.join(fmt(e[k]['pos']) for k in keys) + ' |')
        L.append('| sum / mean | ' + ' / '.join(fmt(objects[k][g]['yaw']) for k in keys) + ' | '
                 + ' / '.join(fmt(objects[k][g]['pos']) for k in keys) + ' |')
    L += ['', '## Pre-declared readings', '', '| id | statement | numbers | holds |', '|---|---|---|---|']
    for r in data['readings']:
        if 'object' in r:
            num = (f'{r["object"]}: base {r["baseline"]}, A {r["A"]}, limit {r["limit"]:g}, N {r["N"]}'
                   + ('' if r['premise_holds'] else ' (premise fails: A is not on the declared side of the baseline)'))
        elif r['id'] == 'P4':
            num = ', '.join(f'{g}: C {r["C"][g]} (limit {r["limits"][g]:g})' for g in SINGLED)
        else:
            num = ', '.join(f'{g}: C - N = {d:+d}' for g, d in r['C_minus_N'].items())
        L.append(f'| {r["id"]} | {r["text"]} | {num} | {"yes" if r["holds"] else "**no**"} |')
    if args.with_arms:
        L += ['', '## Pre-declared readings of it063', '', '| id | statement | numbers | holds |', '|---|---|---|---|']
        for r in data['readings_arms']:
            num = (f'{r["object"]}: C {r["C"]}, S {r["S"]}, limit {r["limit"]:g}' if 'object' in r
                   else ', '.join(f'{g}: S - C = {d:+d}' for g, d in r['S_minus_C'].items()))
            L.append(f'| {r["id"]} | {r["text"]} | {num} | {"yes" if r["holds"] else "**no**"} |')
    L += ['', f'## Object regressions against the baseline (over {MAX_YAW_IMAGES} wrong-yaw images or '
              f'{MAX_POS_M * 100:g} cm on a variant)', '']
    for k in arms:
        bad = data['regressions'][k]
        L.append(f'* **{k}** ({len(bad)}): ' + ('; '.join(f'{v}/{g} yaw {dy:+d} pos {dp:+.3f}' for v, g, dy, dp in bad)
                                                or 'none'))
    if data['moved']:
        L += ['', '## Boxes stored with a moved edge (all tracks, 11 variants)', '',
              '| arm | boxes with a moved edge | of them with a person among the stored occluders |', '|---|---|---|']
        L += [f'| {k} | {m["moved_boxes"]} | {m["moved_boxes_with_person"]} |' for k, m in data['moved'].items()]
    for k, per in data['people'].items():
        L += ['', f'## Arm {k}: the person offered as an occluder (once per target box stored while a confirmed person is nearer)',
              '', '| variant | offered | refused | boxed in that image: offered / refused | of those, box cut by the image: offered / refused '
              '| not boxed: offered / refused | refused radius median / max, m |', '|---|---|---|---|---|---|---|']
        total = {}
        for v, e in per.items():
            for key, x in e.items():
                if isinstance(x, (int, bool)) and not key.startswith('refused_radius'):
                    total[key] = total.get(key, 0) + x
            L.append(f'| {v} | {e["offered"]} | {e["refused"]} | {e["offered_boxed"]} / {e["refused_boxed"]} | '
                     f'{e["offered_boxed_cut"]} / {e["refused_boxed_cut"]} | {e["offered_unboxed"]} / {e["refused_unboxed"]} | '
                     f'{fmt(e["refused_radius_median"])} / {fmt(e["refused_radius_max"])} |')
        L.append(f'| sum | {total["offered"]} | {total["refused"]} | {total["offered_boxed"]} / {total["refused_boxed"]} | '
                 f'{total["offered_boxed_cut"]} / {total["refused_boxed_cut"]} | {total["offered_unboxed"]} / '
                 f'{total["refused_unboxed"]} | |')
        L += ['', f'Images in which a confirmed person nearer than some stored box was itself boxed (arm {k}): '
                  f'{total["person_images"]}, stated radius over 1 m in {total["person_images_over_1m"]}; '
                  f'with the box cut by the image: {total["person_images_cut"]}, over 1 m in '
                  f'{total["person_images_cut_over_1m"]}.']
        data['people'][k]['_sum'] = total
    L += ['', '## Run time (recorded, not a criterion)', '', '| arm | mean over variants of the median step, ms |', '|---|---|']
    L += [f'| {k} | {data["means"][k]["time_step_p50_ms"]:.0f} |' for k in keys]
    iterations.RESULTS.mkdir(parents=True, exist_ok=True)
    (iterations.RESULTS / f'{args.out}.md').write_text('\n'.join(L) + '\n')
    (iterations.RESULTS / f'{args.out}.json').write_text(json.dumps(data, indent=1) + '\n')
    print('\n'.join(L))
    return 0


if __name__ == '__main__':
    sys.exit(main())
