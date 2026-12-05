#!/usr/bin/env python3
"""EVALUATION ONLY (reads ground truth): scores the round-2 estimates of method.py.

    analyse_round2.py RUN_DIR [--round1-cache DIR]

Criteria: docs/mask-overlap-round2.md section 1. P1 to P3 and the population are round 1's own
code (analyse.py, params.json). Reads cache/round2/ (and cache/round2_timing/ if present).
Writes experiments/results/mask_fit_round2_{criteria,objects,runtime,descriptive}.{json,md}.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import pickle

import numpy as np

import analyse as r1
from analyse import REPO, Truth, criteria, judge, lockin, object_images, object_table, pct, rounded, summarise, table
from common import CACHE, HERE, RESULTS, read_jsonl

PARAMS = json.loads((HERE / 'params_round2.json').read_text())
R2 = PARAMS['round2']
CACHE2 = CACHE / 'round2'
TIMING = CACHE / 'round2_timing'
P4_MAX = R2['P4_static_official_in_view_position_max_increase_m']


def load(folder: Path, config_id: str, name: str) -> dict:
    with open(folder / f'{config_id}__{name}.pkl', 'rb') as fh:
        return pickle.load(fh)


def official(v: Truth, estimates, label: str) -> dict:
    """The official scorer's own figures (all objects) and the same for static objects only."""
    from evaluate_submission import Config, score
    out = r1.official_scorer(v, estimates, 'r2_' + label)
    folder = CACHE / 'official' / f'r2_{label}__{v.name}'
    _, details = score(folder / 'submission.jsonl', v.session / 'ground_truth' / 'ground_truth.jsonl',
                       v.session / 'input', REPO / 'submission_schema' / 'submission.schema.json', Config())
    found = [m for d in details for m in d['matches'] if m['group'] == 'in_view' and m['class'] != 'person']
    missing = sum(1 for d in details for m in d['missing'] if m['group'] == 'in_view' and m['class'] != 'person')
    err = np.array([m['error_m'] for m in found])
    yaw = np.array([m['yaw_error_rad'] for m in found if m['yaw_error_rad'] is not None])
    out['static'] = {'matched': len(found), 'missed': missing, 'pos_mean': float(err.mean()),
                     'pos_p95': float(np.percentile(err, 95)),
                     'within_25cm': float((err <= 0.25).sum() / (len(err) + missing)),
                     'yaw_mean_rad': float(yaw.mean()), 'yaw_over_45': int((yaw > math.pi / 4).sum()),
                     'yaw_n': len(yaw)}
    return out


def p4(method: dict, reference: dict) -> dict:
    delta = method['static']['pos_mean'] - reference['static']['pos_mean']
    return {'holds': bool(delta <= P4_MAX + 1e-12), 'static_pos_it000': reference['static']['pos_mean'],
            'static_pos_method': method['static']['pos_mean'], 'delta_m': delta,
            'all_pos_it000': reference['pos_mean'], 'all_pos_method': method['pos_mean']}


def runtime(result: dict) -> dict:
    times = list(result['times'].values())
    per = np.array([sum(t.values()) for t in times])
    recs = result['records']
    could = [r for r in recs if r['p_prev'] is not None and r['n_obs'] >= PARAMS['optimiser']['min_boxes']]
    got = [r for r in recs if not r.get('skipped', False)]
    why: dict = {}
    for r in recs:
        if 'why' in r:
            k = '+'.join(r['why']) or 'sure'
            why[k] = why.get(k, 0) + 1
    return {'images': len(per), 'total_s': float(per.sum()), 'wall_s': result['seconds'], 'load': result.get('load'),
            'mean_s': float(per.mean()), 'median_s': float(np.median(per)), 'p95_s': float(np.percentile(per, 95)),
            **{f'{k}_mean_s': float(np.mean([t.get(k, 0.0) for t in times])) for k in ('unsure', 'seg', 'fit')},
            'box_steps': len(recs), 'mask_step': len(got), 'mask_step_share': len(got) / len(recs),
            'mature_box_steps': sum(r['n_obs'] > PARAMS['unsure']['young_boxes'] for r in recs),
            'mature_mask_step': sum(r['n_obs'] > PARAMS['unsure']['young_boxes'] for r in got),
            'fittable': len(could), 'fits': sum(r['fit'] for r in recs), 'reasons': why}


def baseline_step(v: Truth) -> dict:
    """The recorded baseline's own step time on this variant (another session's load)."""
    return json.loads((v.run / 'variants' / v.name / 'result.json').read_text())['timing']['step']


# ---- descriptive, not pre-declared -----------------------------------------------------------

def unsure_hits(rows: list, result: dict) -> dict:
    """For object-images where it000 is wrong: was the track's latest decision 'sure'?"""
    decisions: dict = {}
    for r in result['records']:
        decisions.setdefault(r['tid'], []).append((r['t'], r.get('skipped', False)))
    out = {}
    for label, wrong in (('it000_wrong_yaw', lambda r: r['yaw0'] > 45), ('it000_pos_over_25cm', lambda r: r['pos0'] > 0.25),
                         ('all', lambda r: True)):
        n = sure = 0
        for r in rows:
            if r['gid'] in r1.PROBLEM and wrong(r):
                before = [s for t, s in decisions.get(r['tid'], []) if t <= r['t']]
                if before:
                    n += 1
                    sure += before[-1]
        out[label] = {'object_images': n, 'latest_decision_sure': sure}
    return out


def flips(rows: list, v: Truth, estimates: dict) -> dict:
    """Turns of the long axis by more than 45 degrees between consecutive images of one object."""
    out = {'it000': 0, 'method': 0}
    by: dict = {}
    for r in rows:
        if r['tid'] is not None:
            by.setdefault((r['gid'], r['tid']), []).append(r['t'])
    for (gid, tid), times in by.items():
        if not v.yaw_capable(gid):
            continue
        for key in out:
            axes = []
            for t in sorted(times):
                p0 = v.it000[t][tid]
                p = p0 if key == 'it000' else estimates[t].get(tid, p0)
                axes.append(p[2] if p[3] >= p[4] else p[2] + math.pi / 2)
            d = (np.diff(axes) + math.pi / 2) % math.pi - math.pi / 2
            out[key] += int((np.abs(d) > math.pi / 4).sum())
    return out


def final_sizes(v: Truth, results: dict) -> dict:
    counts: dict = {}
    for r in judge(v, object_images(v, 'all'), results['abc']['estimates']):
        counts.setdefault(r['gid'], {}).setdefault(r['tid'], []).append(r['t'])
    out = {}
    for gid, per in sorted(counts.items()):
        tid, times = max(per.items(), key=lambda x: len(x[1]))
        t = max(times)
        o = v.truth[gid]
        row = {'truth': f'{max(o["size_m"][:2]):.2f} x {min(o["size_m"][:2]):.2f}'}
        for key, p in [('it000', v.it000[t][tid]), *[(c, x['estimates'][t][tid]) for c, x in results.items()]]:
            row[key] = f'{max(p[3], p[4]):.2f} x {min(p[3], p[4]):.2f}; {v.errors(gid, p)[0]:.3f}'
        out[gid] = row
    return out


def reproduction(objs: dict, results: dict, round1_cache: Path | None) -> dict:
    """r1_main and a against round 1's committed figures and, if given, its cached estimates."""
    committed = json.loads((RESULTS / 'mask_fit_objects.json').read_text())
    out = {}
    for new, old in (('r1_main', 'comb_proj'), ('a', 'comb_proj_noexplore')):
        mine = rounded(objs['identity'][new]['all_images'])
        out[new] = {'against': old, 'committed_object_table_identical': mine == committed['identity'][old]['all_images']}
        if round1_cache:
            theirs = load(round1_cache, old, 'identity')['estimates']
            ours = results[new]['estimates']
            keys = [(t, k) for t in theirs for k in theirs[t]]
            same = set(theirs) == set(ours) and all(set(theirs[t]) == set(ours[t]) for t in theirs)
            out[new].update(estimates=len(keys), bit_identical=bool(
                same and all(np.array_equal(theirs[t][k], ours[t][k]) for t, k in keys)))
    return out


def write(name: str, data, lines: list):
    (RESULTS / f'mask_fit_round2_{name}.json').write_text(json.dumps(rounded(data), separators=(',', ':')) + '\n')
    (RESULTS / f'mask_fit_round2_{name}.md').write_text('\n'.join(lines) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--round1-cache', type=Path, help='cache folder of a round-1 method.py run (read only)')
    args = ap.parse_args(argv)
    configs = PARAMS['configs']
    variants = [*R2['design_variants'], *R2['fresh_variants']]
    crit, objs, run_t, desc, results_identity = {}, {}, {}, {}, {}
    for name in variants:
        v = Truth(args.run.resolve(), name)
        rows = {src: object_images(v, src) for src in ('all', 'official')}
        base = official(v, None, 'passthrough')
        recorded = json.loads((v.run / 'variants' / name / 'official' / 'summary.json').read_text())
        assert abs(base['pos_mean'] - recorded['localization']['position_error_m']['mean']) < 1e-9
        objs[name] = {'object_images': {k: len(x) for k, x in rows.items()},
                      'unmatched_by_it000': {k: sum(r['tid'] is None for r in x) for k, x in rows.items()},
                      'official_scorer': {'it000': base}, 'baseline_step_time': baseline_step(v)}
        desc[name] = {}
        for config_id, config in configs.items():
            if name not in config['variants']:
                continue
            res = load(CACHE2, config_id, name)
            if name == 'identity':
                results_identity[config_id] = res
            judged = judge(v, rows['all'], res['estimates'])
            s = summarise(v, judged)
            off = judge(v, rows['official'], res['estimates'])
            objs[name][config_id] = {'all_images': s, 'boxed_images': summarise(v, [r for r in judged if r['boxed']]),
                                     'official_instants_in_view': summarise(v, [r for r in off if r['in_view']])}
            score = official(v, res['estimates'], config_id)
            objs[name]['official_scorer'][config_id] = score
            c = criteria(s)                                      # round 1's P1, P2, P3, unchanged
            c['P4'] = p4(score, base)
            c['P1_to_P4'] = bool(c['success'] and c['P4']['holds'])
            crit.setdefault(config_id, {})[name] = c
            run_t.setdefault(config_id, {})[name] = runtime(res)
            counts: dict = {}
            for r in judged:
                counts.setdefault(r['tid'], {}).setdefault(r['gid'], 0)
                counts[r['tid']][r['gid']] += 1
            track_gid = {tid: max(x, key=x.get) for tid, x in counts.items()}
            d = {'flips': flips(rows['all'], v, res['estimates']),
                 'lockin': lockin(v, res, res, track_gid, judged), 'lockin_it000': lockin(v, None, res, track_gid, judged)}
            if config['unsure']:
                d['unsure_against_errors'] = unsure_hits(judged, res)
            desc[name][config_id] = d
        print('analysed', name, flush=True)
    desc['final_sizes_identity'] = final_sizes(Truth(args.run.resolve(), 'identity'), results_identity)
    repro = reproduction(objs, results_identity, args.round1_cache and args.round1_cache.resolve())
    desc['reproduction'] = repro
    timing = {}
    for config_id in R2['timing_configs_identity']:
        if (TIMING / f'{config_id}__identity.pkl').exists():
            res = load(TIMING, config_id, 'identity')
            full = load(CACHE2, config_id, 'identity')
            same = all(np.array_equal(res['estimates'][t][k], full['estimates'][t][k])
                       for t in full['estimates'] for k in full['estimates'][t])
            timing[config_id] = {**runtime(res), 'estimates_identical_to_full_run': bool(same)}

    # ---- verdicts of the pre-registration -------------------------------------------------
    main_c = crit[R2['main']]
    success = main_c['identity']['success'] and all(c['P4']['holds'] for c in main_c.values())
    replicated = all(main_c[n]['success'] for n in ('noise_s0', 'later_start_a'))
    fresh_p3 = all(main_c[n]['P3']['holds'] for n in R2['fresh_variants'])
    verdict = {'success': bool(success), 'replicated': bool(replicated), 'fresh_P3_all_hold': bool(fresh_p3),
               'P4_all_variants': all(c['P4']['holds'] for c in main_c.values())}

    L = ['# Mask-overlap round 2: pre-registered criteria\n', 'Generated by `experiments/mask_fit/analyse_round2.py`; '
         'definitions in docs/mask-overlap-round2.md section 1. Against `it000`.\n',
         f'Main configuration `{R2["main"]}`: success {verdict["success"]}, replicated {verdict["replicated"]}, '
         f'P4 on all variants {verdict["P4_all_variants"]}, P3 on all fresh variants {verdict["fresh_P3_all_hold"]}.\n']
    rows = []
    order = [*R2['ablation_order'][::-1], *R2['diagnostic']]
    for config_id in order:
        for name, c in crit[config_id].items():
            a, b, d, e = c['P1'], c['P2'], c['P3'], c['P4']
            rows.append([config_id, name + (' (fresh)' if name in R2['fresh_variants'] else ''),
                         f'{"holds" if a["holds"] else "FAILS"}: {a["problem_pos_it000"]:.3f} -> '
                         f'{a["problem_pos_method"]:.3f} (gain {100 * a["gain_m"]:+.1f} cm)',
                         f'{"holds" if b["holds"] else "FAILS"}: near {pct(b["near_share_it000"])} -> '
                         f'{pct(b["near_share_method"])} (n {b["near_n"] or 0}); wrong yaw {b["wrong_yaw_it000"]} -> '
                         f'{b["wrong_yaw_method"]}',
                         'holds' if d['holds'] else 'FAILS: ' + ', '.join(
                             f'{g} ({100 * w["position_m"]:+.1f} cm, {w["wrong_yaw_images"]:+d} yaw)'
                             for g, w in d['objects_worse'].items()),
                         f'{"holds" if e["holds"] else "FAILS"}: {e["static_pos_it000"]:.4f} -> '
                         f'{e["static_pos_method"]:.4f} ({1000 * e["delta_m"]:+.1f} mm)',
                         'yes' if c['P1_to_P4'] else 'no'])
    L.append(table(['configuration', 'variant', 'P1 position, problem objects', 'P2 yaw', 'P3 no object worse',
                    'P4 official, static, in view', 'P1-P4'], rows))
    L.append('## Near-range support of the problem objects (main configuration)\n')
    L.append(table(['object', *variants], [[g, *[main_c[n]['near_support'][g] for n in variants]] for g in r1.PROBLEM]))
    write('criteria', {'verdict': verdict, 'criteria': crit}, L)

    L = ['# Mask-overlap round 2: per object\n', 'Cells: it000 -> method. All images unless stated.\n']
    for name in variants:
        L.append(f'## `{name}`: official scorer on the official instants, in view\n')
        rows = []
        for k, s in objs[name]['official_scorer'].items():
            t = s['static']
            rows.append([k, f'{t["pos_mean"]:.4f}', f'{t["pos_p95"]:.3f}', f'{t["within_25cm"]:.3f}',
                         f'{t["yaw_mean_rad"]:.3f}', f'{t["yaw_over_45"]} / {t["yaw_n"]}', t['missed'],
                         f'{s["pos_mean"]:.4f}', f'{s["recall_25cm"]:.3f}', f'{s["yaw_mean_rad"]:.3f}'
                         if s['yaw_mean_rad'] is not None else f'{s["yaw"]["error_rad"]["mean"]:.3f}',
                         s['false_positives']])
        L.append(table(['run', 'static: position mean m', 'p95 m', 'within 25 cm', 'yaw mean rad', 'yaw over 45 deg',
                        'missed', 'all objects: position mean m', 'within 25 cm', 'yaw mean rad', 'false positives'], rows))
        L.append(f'Object-images: {objs[name]["object_images"]["all"]} (it000 has no estimate within 1 m: '
                 f'{objs[name]["unmatched_by_it000"]["all"]}, left out).\n')
        for config_id, config in configs.items():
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
            L.append(f'Method estimates more than 1 m off: {o["all_images"]["all"]["method"]["over_1m"]} object-images '
                     f'(it000: {o["all_images"]["all"]["it000"]["over_1m"]}).\n')
    write('objects', objs, L)

    head = ['configuration', 'variant', 'images', 's per image mean', 'median', 'p95', 'of which unsure test',
            'segmentation', 'fit', 'boxed track-steps', 'got the mask step', 'mature steps: got it', 'fits / fittable',
            'load before / after']

    def line(c, n, r):
        return [c, n, r['images'], f'{r["mean_s"]:.2f}', f'{r["median_s"]:.2f}', f'{r["p95_s"]:.2f}',
                f'{r["unsure_mean_s"]:.2f}', f'{r["seg_mean_s"]:.2f}', f'{r["fit_mean_s"]:.2f}', r['box_steps'],
                f'{r["mask_step"]} ({r["mask_step_share"]:.0%})', f'{r["mature_mask_step"]} / {r["mature_box_steps"]}',
                f'{r["fits"]} / {r["fittable"]}', ' / '.join(f'{x:.1f}' for x in r['load'])]

    L = ['# Mask-overlap round 2: run time and use of the mask step\n', 'Python, one 8-core machine. Per image: the '
         'unsure test, segmentation and fitting of all box tracks; the baseline\'s own box fit is not included. A '
         '"boxed track-step" is a box-class track receiving a box in an image.\n',
         '## Timing pass: `identity`, one run at a time\n']
    L.append(table(head, [line(c, 'identity', r) for c, r in timing.items()]) if timing else 'Not run.\n')
    if timing:
        L.append('Estimates identical to the full run: ' + ', '.join(
            f'{c} {r["estimates_identical_to_full_run"]}' for c, r in timing.items()) + '.\n')
    L.append('## All runs (two jobs at a time)\n')
    L.append(table(head, [line(c, n, r) for c in order for n, r in run_t[c].items()]))
    L.append('## Why a box got the mask step (`abc`; counts of boxed track-steps)\n')
    keys = sorted({k for r in run_t['abc'].values() for k in r['reasons']})
    L.append(table(['variant', *keys], [[n, *[r['reasons'].get(k, 0) for k in keys]] for n, r in run_t['abc'].items()]))
    write('runtime', {'runs': run_t, 'timing_pass': timing,
                      'baseline_step_time': {n: objs[n]['baseline_step_time'] for n in variants}}, L)

    L = ['# Mask-overlap round 2: descriptive tables (not pre-declared)\n', '## Reproduction of round 1\n']
    L.append(table(['run', 'round-1 run', 'object table identical to the committed one', 'estimates compared',
                    'bit identical to round-1 cache'],
                   [[k, r['against'], r['committed_object_table_identical'], r.get('estimates', '-'),
                     r.get('bit_identical', '-')] for k, r in repro.items()]))
    L.append('## Final footprint and position error, `identity` (long x short m; position error m)\n')
    fs = desc['final_sizes_identity']
    keys = list(next(iter(fs.values())))
    L.append(table(['object', *keys], [[g, *[r[k] for k in keys]] for g, r in fs.items()]))
    L.append('## C against it000\'s errors: problem-object object-images whose track\'s latest decision was "sure"\n')
    L.append(table(['variant', 'it000 wrong yaw: sure / all', 'it000 position over 25 cm: sure / all',
                    'all object-images: sure / all'],
                   [[n, *[f'{x["latest_decision_sure"]} / {x["object_images"]}'
                          for x in desc[n]['abc']['unsure_against_errors'].values()]] for n in variants]))
    L.append('## Turns of the estimate by more than 45 degrees between consecutive images (all box objects)\n')
    L.append(table(['configuration', 'variant', 'it000', 'method'],
                   [[c, n, desc[n][c]['flips']['it000'], desc[n][c]['flips']['method']]
                    for c in order for n in variants if c in desc[n]]))
    L.append('## Lock-in over boxed views (10 views later), main configuration\n')
    rows = []
    for n in variants:
        for label, key in (('it000', 'lockin_it000'), ('abc', 'lockin')):
            p, y = desc[n]['abc'][key]['position'], desc[n]['abc'][key]['yaw']
            rows.append([n, label, f'{p["wrong_then_right"]}/{p["wrong"]}', f'{p["right_then_wrong"]}/{p["right"]}',
                         f'{y["wrong_then_right"]}/{y["wrong"]}', f'{y["right_then_wrong"]}/{y["right"]}'])
    L.append(table(['variant', 'run', 'position > 25 cm, right later', 'position right, wrong later',
                    'yaw > 45, right later', 'yaw right, wrong later'], rows))
    write('descriptive', desc, L)
    print((RESULTS / 'mask_fit_round2_criteria.md').read_text())


if __name__ == '__main__':
    main()
