#!/usr/bin/env python3
"""Judge a combination of flags: against the baseline, against each flag alone, and
whether the effects add.

    python experiments/combine.py COMBO --flags A B [C ...] [--baseline NAME]
           [--rt auto|on|off] [--out OUT.md] [--json OUT.json]
    python experiments/combine.py --check A B [C ...]      # can these flags be set together?

COMBO, the flags and the baseline are iteration names with a recorded result
(experiments/results/<name>.json), all run on the same variants. COMBO is the run
with every flag switched on. Nothing is run here.

Per metric and variant, with d_X = X - baseline:

    interaction = d_COMBO - (d_A + d_B + ...)

"larger than additive" / "smaller than additive" is reported only when the interaction
is consistent over the variants (paired.systematic_harm on either side); otherwise
"no departure from additive shown", which with 11 variants of one scene is weak
evidence that the effects add. The combination itself is judged by rule R2 (flags.py)
against the baseline, and compared with each flag alone by the same paired tests.

Combinations must be declared in experiments/combinations.json before they are run;
an undeclared one is reported as exploratory.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flags as flag_rule  # noqa: E402
import iterations  # noqa: E402
import paired  # noqa: E402
import revised_rules as r1  # noqa: E402
from metrics import METRICS  # noqa: E402

DECLARED = Path(__file__).resolve().parent / 'combinations.json'
METRIC_SET = list(flag_rule.PRIMARY) + ['off_pos_p95', 'af_wrong_yaw_images', 'af_wrong_yaw_longest', 'af_yaw_flips']


def load(name: str) -> dict:
    data = iterations.result(name)
    if data is None:
        raise SystemExit(f'no recorded result for {name!r} (experiments/results/{name}.json)')
    data.pop('variants_full', None)
    return data


def conflicts(settings: dict, baseline: dict) -> dict:
    """path -> {flag: value} for every setting two flags change to different values,
    and seam -> flags for every seam two flags give a non-baseline strategy.
    ``settings``: flag name -> its complete settings."""
    changed = {name: {d['path']: d['after'] for d in iterations.settings_diff(baseline, s)}
               for name, s in settings.items()}
    paths, seams = {}, {}
    for name, diff in changed.items():
        for path, value in diff.items():
            paths.setdefault(path, {})[name] = value
            parts = path.split('.')
            if parts[0] == 'algorithms':
                seams.setdefault(parts[1], set()).add(name)
    return {'paths': {p: v for p, v in paths.items() if len({json.dumps(x, sort_keys=True) for x in v.values()}) > 1},
            'seams': {s: sorted(n) for s, n in seams.items() if len(n) > 1}}


def merged(settings: dict, baseline: dict) -> dict:
    """The baseline settings with every flag's changes applied. Raises on a conflict."""
    bad = conflicts(settings, baseline)
    if bad['seams'] or bad['paths']:
        raise ValueError(f'flags cannot be set together: seams {bad["seams"]}, settings {sorted(bad["paths"])}')
    out = json.loads(json.dumps(baseline))
    for s in settings.values():
        for d in iterations.settings_diff(baseline, s):
            node, parts = out, d['path'].split('.')
            for p in parts[:-1]:
                node = node.setdefault(p, {})
            node[parts[-1]] = d['after']
    return out


def declared(combo: str, flag_names: list) -> dict | None:
    if not DECLARED.exists():
        return None
    for c in json.loads(DECLARED.read_text())['combinations']:
        if c['name'] == combo and sorted(c['flags']) == sorted(flag_names):
            return c
    return None


def exceptions(name: str) -> set:
    """Guardrail exceptions the iteration's definition declares (empty if it has none)."""
    try:
        return set(iterations.load(name).get('guardrail_exceptions') or [])
    except (OSError, ValueError):
        return set()


def interaction(combo: dict, parts: dict, baseline: dict, metric: str) -> dict:
    """Paired summary of d_combo - sum(d_flag) over the variants every run has."""
    better = METRICS[metric][0] or 'lower'
    labels, d_combo = r1.diffs(combo, baseline, (metric,))
    per_flag = {}
    for name, res in parts.items():
        # a flag's variants may be named differently (ceilings): match through the baseline's names
        by_base = {(res['variants'][n].get('base_variant') or n): v for n, v in zip(*r1.diffs(res, baseline, (metric,)))}
        per_flag[name] = by_base
    rows = []
    for n, dc in zip(labels, d_combo):
        base = combo['variants'][n].get('base_variant') or n
        if all(base in f for f in per_flag.values()):
            rows.append((n, dc, {name: f[base] for name, f in per_flag.items()}))
    inter = [dc - sum(f.values()) for _, dc, f in rows]
    s = paired.summary(inter, better, [n for n, _, _ in rows])
    mean = lambda xs: sum(xs) / len(xs) if xs else None  # noqa: E731
    combo_mean = mean([dc for _, dc, _ in rows])
    sum_mean = mean([sum(f.values()) for _, _, f in rows])
    worse_than_sum = paired.systematic_harm(s)          # combined effect worse than the sum of the parts
    better_than_sum = paired.systematic_harm({**s, 'better': 'higher' if better == 'lower' else 'lower',
                                              'sign': paired.sign_test(inter, 'higher' if better == 'lower' else 'lower')})
    if not rows:
        reading = 'no shared variants'
    elif better_than_sum:
        reading = 'larger than additive'
    elif worse_than_sum:
        reading = 'smaller than additive'
    else:
        reading = 'no departure from additive shown'
    return {'metric': metric, 'better': better, 'n': len(rows), 'combo_mean': combo_mean, 'sum_of_flags_mean': sum_mean,
            'flag_means': {name: mean([f[name] for _, _, f in rows]) for name in parts},
            'interaction': s, 'reading': reading}


def combine(combo: dict, parts: dict, baseline: dict, rt: str = 'auto') -> dict:
    is_rt = r1.real_time(combo, rt)
    base_settings = baseline.get('settings')
    settings = {n: p['settings'] for n, p in parts.items() if p.get('settings')}
    bad = conflicts(settings, base_settings) if base_settings and len(settings) == len(parts) else None
    vs_flags = {}
    for name, res in parts.items():
        by_base = {(v.get('base_variant') or n): v for n, v in res['variants'].items()}
        shared = {'iteration': name, 'variants': {n: by_base[v.get('base_variant') or n]
                                                  for n, v in combo['variants'].items()
                                                  if (v.get('base_variant') or n) in by_base}}
        vs_flags[name] = flag_rule.metric_summaries(combo, shared, flag_rule.PRIMARY) if shared['variants'] else {}
    return {'combination': combo['iteration'], 'flags': list(parts), 'baseline': baseline['iteration'],
            'declared': declared(combo['iteration'], list(parts)), 'conflicts': bad,
            'flag_level': {name: flag_rule.judge(res, baseline, r1.real_time(res, rt), exceptions(name))
                           for name, res in parts.items()},
            'combination_level': flag_rule.judge(combo, baseline, is_rt, exceptions(combo['iteration'])),
            'vs_each_flag': vs_flags,
            'additivity': [interaction(combo, parts, baseline, m) for m in METRIC_SET]}


def markdown(c: dict) -> str:
    L = [f'# Combination {c["combination"]} = {" + ".join(c["flags"])}, against {c["baseline"]}\n']
    d = c['declared']
    L.append('**Pre-declared** on ' + f'{d["declared"]} ({d.get("status", "declared")}): {d["hypothesis"]}' if d else
             '**Not pre-declared: exploratory.** It does not count as evidence for accepting the combination '
             '(docs/flags-and-combinations.md, section 4).')
    L.append('\nThe variants re-use one scene; every table below is one more set of comparisons on the same recordings.\n')
    if c['conflicts'] and (c['conflicts']['seams'] or c['conflicts']['paths']):
        L.append(f'**These flags change the same settings** (seams {c["conflicts"]["seams"]}; paths '
                 f'{sorted(c["conflicts"]["paths"])}): they cannot both be switched on as recorded.\n')
    L.append('## Each flag and the combination under rule R2 (against the baseline)\n')
    L.append('| run | verdict | significant gains | promotion candidate |')
    L.append('|---|---|---|---|')
    for name, f in list(c['flag_level'].items()) + [(c['combination'] + ' (combination)', c['combination_level'])]:
        L.append(f'| {name} | {f["verdict"]} | {", ".join(f["gains"]) or "-"} | '
                 f'{"yes" if f["promotion"] and f["promotion"]["candidate"] else "no"} |')
    L.append('\n## The combination against each flag alone (combination - flag)\n')
    L.append('| flag | metric | mean | better / worse / equal | sign p | 95% interval | significant |')
    L.append('|---|---|---|---|---|---|---|')
    for name, ms in c['vs_each_flag'].items():
        for m, s in ms.items():
            if s['n']:
                iv, sg = s['interval'], s['sign']
                L.append(f'| {name} | {m} | {s["mean"]:+.4g} | {sg["gains"]} / {sg["losses"]} / {sg["ties"]} | {sg["p"]:.3f} | '
                         f'{f"{iv[0]:+.4g} .. {iv[1]:+.4g}" if iv else "-"} | {"gain" if s["gain"] else "harm" if s["harm"] else "no"} |')
    L.append('\n## Do the effects add?\n')
    L.append('| metric (better) | variants | ' + ' | '.join(c['flags']) + ' | sum of the flags | combination | interaction '
             '(combination - sum) | 95% interval | sign p | reading |')
    L.append('|---|---|' + '---|' * (len(c['flags']) + 6))
    num = lambda v: '-' if v is None else f'{v:+.4g}'  # noqa: E731
    for a in c['additivity']:
        s = a['interaction']
        iv = s['interval']
        L.append(f'| {a["metric"]} ({a["better"]}) | {a["n"]} | ' + ' | '.join(num(a['flag_means'][f]) for f in c['flags'])
                 + f' | {num(a["sum_of_flags_mean"])} | {num(a["combo_mean"])} | {num(s["mean"])} | '
                 f'{(num(iv[0]) + " .. " + num(iv[1])) if iv else "-"} | {s["sign"]["p"]:.3f} | {a["reading"]} |')
    L.append('\nMeans of the differences to the baseline over the shared variants. "smaller than additive": the '
             'combination is consistently worse than the sum of its flags\' effects; "larger": consistently better. '
             '"No departure shown" is not proof that they add.\n')
    return '\n'.join(L) + '\n'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('combination', nargs='?')
    ap.add_argument('--flags', nargs='+')
    ap.add_argument('--check', nargs='+', metavar='FLAG', help='only say whether these flags can be set together')
    ap.add_argument('--baseline', default='it001_baseline_dev11')
    ap.add_argument('--rt', choices=('auto', 'on', 'off'), default='auto')
    ap.add_argument('--out', type=Path)
    ap.add_argument('--json', type=Path)
    args = ap.parse_args(argv)
    if args.check:
        base = iterations.load(args.baseline)['settings']
        bad = conflicts({n: iterations.load(n)['settings'] for n in args.check}, base)
        if bad['seams'] or bad['paths']:
            print(f'cannot be set together: seams {bad["seams"]}; settings {sorted(bad["paths"])}')
            return 1
        print('compatible; merged settings:')
        print(json.dumps(iterations.settings_diff(base, merged({n: iterations.load(n)['settings'] for n in args.check}, base)), indent=1))
        return 0
    if not args.combination or not args.flags or len(args.flags) < 2:
        ap.error('give COMBO and --flags with at least two flags, or --check')
    c = combine(load(args.combination), {n: load(n) for n in args.flags}, load(args.baseline), args.rt)
    text = markdown(c)
    if args.out:
        args.out.write_text(text)
    else:
        print(text, end='')
    if args.json:
        args.json.write_text(json.dumps(c, indent=1, default=list) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
