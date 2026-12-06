#!/usr/bin/env python3
"""Compare an iteration with its parent and with the baseline, per variant.

    python experiments/compare.py ITERATION [--parent NAME] [--baseline NAME]
           [--rt auto|on|off] [--detail] [--json OUT.json] [--out OUT.md]

ITERATION, --parent and --baseline are iteration names (read from
experiments/results/<name>.json) or paths to a result or a run's summary.json.
The parent defaults to the iteration's own, the baseline to it000_baseline_refactor
(byte-identical to baseline/solve.py), or to it001_baseline_dev11 (the same settings)
if the iteration has variants that it000 did not run. A ceiling variant (``<base>__<oracle>``) is
compared with its base variant.

Three readings are computed and shown side by side: the flag-level rule R2 (flags.py:
accepted as an opt-in flag; candidate for promotion to default; plan section 5.3), and two
verdicts on the definition's own criteria: the pre-registered one (criteria and
zero-tolerance guardrails exactly as before) and the one under the revised rules R1
(revised_rules.py: paired statistics per variant and per object-variant, guardrail
tolerances, run-time criteria only for real-time runs; plan section 5.2).

Reports, for both metric sets: the iteration's pre-registered acceptance and
rejection criteria, evaluated; guardrail regressions (detection, memory, ids) vs
parent and vs baseline; the revised reading with its paired statistics; a headline table per variant; per-object yaw and position
changes; wrong-yaw episodes and yaw flips; the duplicate person; run time (recorded,
not optimised). Everything printed is Markdown.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import iterations  # noqa: E402
from metrics import GUARDRAILS, METRICS, aggregate, worse  # noqa: E402
from records import fmt, pair, select_variants  # noqa: E402
import revised_rules  # noqa: E402
import flags  # noqa: E402

BASELINE = 'it000_baseline_refactor'
BASELINE_DEV11 = 'it001_baseline_dev11'    # the same settings on all 11 dev variants
HEADLINE = ['off_pos_mean', 'off_pos_p95', 'off_yaw_mean', 'af_pos_mean', 'af_yaw45_share', 'af_yaw_flips',
            'af_wrong_yaw_longest', 'af_person_images_extra', 'off_fp', 'af_static_fp', 'af_static_missed',
            'af_id_switches', 'time_official_s']
OBJECT_YAW_IMAGES = 5        # report an object whose wrong-yaw images change by at least this
OBJECT_POS_M = 0.03          # or whose mean position error changes by at least this


def load(ref: str) -> dict:
    path = Path(ref)
    if path.suffix == '.json' and path.exists():
        data = json.loads(path.read_text())
    else:
        data = iterations.result(ref)
        if data is None:
            raise SystemExit(f'no recorded result for {ref!r} (experiments/results/{ref}.json)')
    data.pop('variants_full', None)
    return data


def evaluate(c: dict, this: dict, refs: dict) -> dict:
    """One criterion -> {holds, detail}. ``refs``: {'parent': result, 'baseline': result}."""
    if 'check' in c:
        return check(c, this, refs)
    names = select_variants(this, c.get('variants', 'dev'))
    against = c.get('against', 'parent')
    ref = refs.get(against) if against != 'absolute' else None
    if against != 'absolute' and ref is None:
        return {'holds': None, 'detail': f'no {against} result'}
    matched = pair(this, ref) if ref else {}
    how = c.get('aggregate', 'each')
    metric = c['metric']

    def value(rec):
        return None if rec is None else rec['metrics'][metric]

    def ok(v, r):
        if v is None or (ref is not None and r is None):
            return None
        checks = []
        if 'max' in c:
            checks.append(v <= c['max'])
        if 'min' in c:
            checks.append(v >= c['min'])
        if 'max_delta' in c:
            checks.append(v - r <= c['max_delta'])
        if 'min_delta' in c:
            checks.append(v - r >= c['min_delta'])
        return all(checks)

    if how in ('each', 'any'):
        parts, verdicts = [], []
        for n in names:
            v, r = value(this['variants'][n]), value(matched.get(n))
            verdicts.append(ok(v, r))
            parts.append(f'{n} {fmt(v)}' + (f' (ref {fmt(r)})' if ref else ''))
        known = [x for x in verdicts if x is not None]
        if how == 'any':
            holds = any(known)
        elif 'min_count' in c:
            holds = sum(known) >= c['min_count']
            parts.insert(0, f'{sum(known)} of {len(names)} hold, {c["min_count"]} needed')
        else:
            holds = None if len(known) < len(verdicts) else all(known)
        return {'holds': holds, 'detail': '; '.join(parts)}
    v = aggregate([value(this['variants'][n]) for n in names], how)
    r = aggregate([value(matched.get(n)) for n in names], how) if ref else None
    return {'holds': ok(v, r), 'detail': f'{how} over {len(names)}: {fmt(v)}' + (f' vs {against} {fmt(r)}' if ref else '')}


def check(c: dict, this: dict, refs: dict) -> dict:
    """Criteria that are not one metric: recorded checks and per-object conditions."""
    kind = c['check']
    if kind in ('reproduction_passed', 'identity_validation_passed'):
        key = {'reproduction_passed': 'reproduction', 'identity_validation_passed': 'identity_validation'}[kind]
        rec = this.get(key)
        return {'holds': bool(rec and rec.get('passed')), 'detail': f'{key}: {rec and rec.get("passed")}'}
    ref = refs.get(c.get('against', 'parent'))
    if ref is None:
        return {'holds': None, 'detail': f'no {c.get("against", "parent")} result'}
    if kind == 'metrics_reproduced':
        return reproduced(this, ref)
    changes = []
    for name, rv in pair(this, ref).items():
        if rv is None:
            continue
        for gid, o in this['variants'][name]['objects'].items():
            r = rv['objects'].get(gid)
            if r is not None:
                dp = (o['pos_mean'] - r['pos_mean']) if None not in (o['pos_mean'], r['pos_mean']) else 0.0
                changes.append((name, gid, o['yaw_over_45deg'] - r['yaw_over_45deg'], dp))
    if kind == 'object_regressions':
        bad = [f'{n}/{g} yaw {dy:+d} pos {dp:+.3f}' for n, g, dy, dp in changes
               if dy > c.get('max_yaw_images', 10) or dp > c.get('max_pos_m', 0.05)]
        return {'holds': not bad, 'detail': '; '.join(bad) or 'no object worse beyond the limits'}
    if kind == 'objects_improved':
        good = sorted({g for n, g, dy, dp in changes
                       if dy <= -c.get('min_yaw_images', 10) or dp <= -c.get('min_pos_m', 1e9)})
        return {'holds': len(good) >= c.get('min_objects', 2), 'detail': f'improved: {", ".join(good) or "none"}'}
    raise ValueError(f'unknown check {kind!r}')


def reproduced(this: dict, ref: dict) -> dict:
    """Whether every variant present in both records the same results (run times apart)."""
    shared = [n for n in this['variants'] if n in ref['variants']]
    differing = []
    for name in shared:
        a, b = this['variants'][name], ref['variants'][name]
        differing += [f'{name}/{m}' for m, (_, group, _) in METRICS.items()
                      if group != 'time' and a['metrics'].get(m) != b['metrics'].get(m)]
        differing += [f'{name}/{k}' for k in ('input_sha256', 'objects', 'episodes', 'yaw_flip_events',
                                              'id_switch_events', 'official_never_found')
                      if a.get(k) != b.get(k)]
    detail = f'{len(shared)} shared variants: ' + ('; '.join(differing[:20]) or 'every record equal')
    return {'holds': bool(shared) and not differing, 'detail': detail}


def default_baseline(this: dict) -> str:
    old = iterations.result(BASELINE) or {'variants': {}}
    new = any(v.get('base_variant', n) not in old['variants'] for n, v in this['variants'].items())
    return BASELINE_DEV11 if new and iterations.result(BASELINE_DEV11) else BASELINE


def delta(a, b) -> str:
    if a is None or b is None:
        return ''
    d = a - b
    if d == 0:
        return '='
    return f'{d:+.3f}' if isinstance(d, float) else f'{d:+d}'


def guardrails(this: dict, ref: dict | None, label: str, exceptions: set) -> list[dict]:
    out = []
    for name, rv in pair(this, ref).items():
        if rv is None:
            continue
        tv = this['variants'][name]
        for metric, tol in GUARDRAILS.items():
            a, b = rv['metrics'][metric], tv['metrics'][metric]
            if worse(metric, a, b, tol):
                out.append({'against': label, 'variant': name, 'metric': metric, 'before': a, 'after': b,
                            'excepted': metric in exceptions})
    return out


def accuracy_changes(this: dict, ref: dict | None) -> list[dict]:
    """Position and yaw metrics that got worse (any amount): context for the guardrails."""
    out = []
    for name, rv in pair(this, ref).items():
        if rv is None:
            continue
        for metric in ('off_pos_mean', 'off_pos_p95', 'off_yaw_mean', 'af_pos_mean', 'af_yaw45_share',
                       'af_yaw_flips', 'af_wrong_yaw_longest', 'af_person_images_extra'):
            a, b = rv['metrics'][metric], this['variants'][name]['metrics'][metric]
            if worse(metric, a, b):
                out.append({'variant': name, 'metric': metric, 'before': a, 'after': b})
    return out


def object_changes(this: dict, ref: dict | None) -> list[dict]:
    out = []
    for name, rv in pair(this, ref).items():
        if rv is None:
            continue
        for gid, o in this['variants'][name]['objects'].items():
            r = rv['objects'].get(gid)
            if r is None:
                continue
            dy = o['yaw_over_45deg'] - r['yaw_over_45deg']
            dp = (o['pos_mean'] - r['pos_mean']) if o['pos_mean'] is not None and r['pos_mean'] is not None else 0.0
            if abs(dy) >= OBJECT_YAW_IMAGES or abs(dp) >= OBJECT_POS_M or o['yaw_flips'] != r['yaw_flips']:
                out.append({'variant': name, 'object': gid, 'yaw_over_45deg': (r['yaw_over_45deg'], o['yaw_over_45deg']),
                            'yaw_flips': (r['yaw_flips'], o['yaw_flips']), 'pos_mean': (r['pos_mean'], o['pos_mean'])})
    return out


def seed_spread(result: dict) -> dict:
    """max - min over the noise seeds, per headline metric: a rough noise band."""
    names = select_variants(result, 'noise')
    out = {}
    for m in HEADLINE:
        vals = [result['variants'][n]['metrics'][m] for n in names if result['variants'][n]['metrics'][m] is not None]
        if len(vals) >= 2:
            out[m] = max(vals) - min(vals)
    return out


def compare(this: dict, parent: dict | None, baseline: dict | None, rt: str = 'auto') -> dict:
    """``verdict``, ``criteria`` and ``regressions`` are the pre-registered reading, computed as
    before the revision. ``r1`` holds the revised reading (revised_rules.py) beside it."""
    definition = None
    try:
        definition = iterations.load(this['iteration'])
    except (OSError, ValueError):
        pass
    refs = {'parent': parent, 'baseline': baseline}
    crit = {}
    for kind in ('acceptance', 'rejection'):
        crit[kind] = [{**c, **evaluate(c, this, refs)} for c in (definition or {}).get(kind, [])]
    exceptions = set((definition or {}).get('guardrail_exceptions', []))
    regressions = guardrails(this, parent, 'parent', exceptions) + guardrails(this, baseline, 'baseline', exceptions)
    blocking = [r for r in regressions if not r['excepted']]
    accept = crit['acceptance'] and all(c['holds'] for c in crit['acceptance'])
    reject = any(c['holds'] for c in crit['rejection'])
    verdict = ('meets rejection criteria' if reject else
               'meets acceptance criteria, no guardrail regression' if accept and not blocking else
               'acceptance met but guardrail regression' if accept else 'inconclusive')
    r1 = revised_rules.judge(definition, this, refs, crit, rt)
    flag = flags.judge(this, baseline or parent, r1['real_time'], exceptions)
    return {
        'iteration': this['iteration'], 'parent': parent and parent['iteration'],
        'r1': r1, 'verdict_r1': r1['verdict'],
        'flag': flag, 'verdict_flag': flag['verdict'],
        'promotion_candidate': bool(flag['promotion'] and flag['promotion']['candidate']),
        'baseline': baseline and baseline['iteration'], 'verdict': verdict,
        'definition_changed_since_run': bool(definition) and iterations.sha256_of(this['iteration']) != this.get('definition_sha256'),
        'criteria': crit, 'regressions': regressions,
        'accuracy_worse_than_parent': accuracy_changes(this, parent),
        'objects_vs_parent': object_changes(this, parent), 'objects_vs_baseline': object_changes(this, baseline),
        'seed_spread_baseline': seed_spread(baseline) if baseline else {},
    }


def markdown(this: dict, parent: dict | None, baseline: dict | None, c: dict, detail: bool) -> str:
    L = []
    L.append(f'# {this["iteration"]} vs parent {c["parent"] or "-"} and baseline {c["baseline"] or "-"}\n')
    L.append(f'**Verdict (pre-registered criteria and guardrails): {c["verdict"]}.** The owner decides.\n')
    post = ', post hoc' if c['r1']['post_hoc'] else ''
    L.append(f'**Verdict under the revised rules {c["r1"]["revision"]} ({c["r1"]["date"]}{post}): {c["verdict_r1"]}.** '
             'Details in the section "Revised rules" below.\n')
    post = ', post hoc' if c['flag']['post_hoc'] else ''
    L.append(f'**Under rule {c["flag"]["revision"]} ({c["flag"]["date"]}{post}): {c["verdict_flag"]}; '
             f'{"a candidate" if c["promotion_candidate"] else "not a candidate"} for promotion to default.**\n')
    L.append(f'- Hypothesis: {this["hypothesis"]}')
    L.append(f'- Expected effect: {this["expected_effect"]}')
    g = this['git']
    L.append(f'- Code: {g["commit"][:12]}{" (DIRTY)" if g["dirty"] else ""}; inputs: {this["inputs"]["set"]}'
             f'{" / " + this["inputs"]["oracle"] if this["inputs"].get("oracle") else ""}; '
             f'held out, not run: {", ".join(this["inputs"]["held_out_not_run"]) or "-"}')
    if c['definition_changed_since_run']:
        L.append('- **The definition file changed after this run** (criteria shown are the current ones).')
    if this.get('reproduction'):
        L.append(f'- Byte-identical to {this["reproduction"]["reference"]}: {this["reproduction"]["passed"]}')
    diff = this.get('settings_diff_vs_parent') or []
    L.append(f'- Settings changed vs parent: ' + (', '.join(f'`{d["path"]}` {json.dumps(d["before"])} -> '
                                                         f'{json.dumps(d["after"])}' for d in diff) or 'none'))
    L.append('')
    for kind in ('acceptance', 'rejection'):
        if c['criteria'][kind]:
            L.append(f'## {kind.capitalize()} criteria\n')
            L.append('| id | holds | criterion | values |')
            L.append('|---|---|---|---|')
            for x in c['criteria'][kind]:
                L.append(f'| {x["id"]} | {x["holds"]} | {x["text"]} | {x["detail"]} |')
            L.append('')
    L.append('## Guardrail regressions (detection, memory, ids), pre-registered: no tolerance\n')
    if c['regressions']:
        L.append('| vs | variant | metric | before | after | excepted |')
        L.append('|---|---|---|---|---|---|')
        for r in c['regressions']:
            L.append(f'| {r["against"]} | {r["variant"]} | {r["metric"]} | {fmt(r["before"])} | {fmt(r["after"])} | '
                     f'{"yes" if r["excepted"] else ""} |')
    else:
        L.append('None.')
    L.append('')
    L += flags.markdown(c['flag'])
    L += revised_rules.markdown(c['r1'], c['verdict'])
    L.append('## Headline per variant: this (delta vs parent / vs baseline)\n')
    pp, pb = pair(this, parent), pair(this, baseline)
    L.append('| variant | ' + ' | '.join(HEADLINE) + ' |')
    L.append('|---|' + '---|' * len(HEADLINE))
    for name, v in this['variants'].items():
        cells = []
        for m in HEADLINE:
            a = v['metrics'][m]
            dp = delta(a, pp[name]['metrics'][m]) if pp.get(name) else ''
            db = delta(a, pb[name]['metrics'][m]) if pb.get(name) else ''
            cells.append(f'{fmt(a)} ({dp or "-"} / {db or "-"})')
        L.append(f'| {name} | ' + ' | '.join(cells) + ' |')
    L.append('')
    if c['seed_spread_baseline']:
        L.append(f'Seed spread of the baseline over its {len(select_variants(baseline, "noise"))} noise seeds (max - min), '
                 'a rough noise band: ' +
                 ', '.join(f'{m} {fmt(v)}' for m, v in c['seed_spread_baseline'].items()) + '\n')
    L.append('## Accuracy worse than parent (any amount)\n')
    if c['accuracy_worse_than_parent']:
        for r in c['accuracy_worse_than_parent']:
            L.append(f'- {r["variant"]}: {r["metric"]} {fmt(r["before"])} -> {fmt(r["after"])}')
    else:
        L.append('None.')
    L.append('')
    for key, label in (('objects_vs_parent', 'parent'), ('objects_vs_baseline', 'baseline')):
        L.append(f'## Objects that changed vs {label} (wrong-yaw images >= {OBJECT_YAW_IMAGES}, '
                 f'position >= {OBJECT_POS_M} m, or flips)\n')
        if c[key]:
            L.append('| variant | object | images yaw > 45 deg | yaw flips | position mean m |')
            L.append('|---|---|---|---|---|')
            for o in c[key]:
                L.append(f'| {o["variant"]} | {o["object"]} | {o["yaw_over_45deg"][0]} -> {o["yaw_over_45deg"][1]} | '
                         f'{o["yaw_flips"][0]} -> {o["yaw_flips"][1]} | {fmt(o["pos_mean"][0])} -> {fmt(o["pos_mean"][1])} |')
        else:
            L.append('None.')
        L.append('')
    L.append('## Wrong-yaw episodes (over 45 deg) and duplicate person, this iteration\n')
    for name, v in this['variants'].items():
        wrong = ', '.join(f'{e["name"]} {e["first_s"]:.1f}-{e["last_s"]:.1f} s ({e["images"]})'
                          for e in v['episodes']['wrong_yaw_over_45deg']) or 'none'
        extra = ', '.join(f'{e["first_s"]:.1f}-{e["last_s"]:.1f} s ({e["images"]})'
                          for e in v['episodes']['person_extra']) or 'none'
        L.append(f'- **{name}**: wrong yaw: {wrong}. Extra person: {extra}.')
    L.append('')
    L.append('## Run time (recorded, not optimised; shared machine)\n')
    L.append('Real-time run: ' + ('yes; run-time criteria apply.' if c['r1']['real_time'] else
             'no; under the revised rules run-time criteria apply to real-time runs only.') + '\n')
    env = this['environment']
    L.append(f'{env["parallel_jobs"]} jobs on {env["cpus"]} CPUs; load average start '
             f'{env.get("load_average_at_start")}, end {env.get("load_average_at_end")}.\n')
    L.append('| variant | official s | all-frames s | step p50 ms | step p95 ms | step max ms | baseline official s |')
    L.append('|---|---|---|---|---|---|---|')
    for name, v in this['variants'].items():
        m = v['metrics']
        b = pb.get(name)
        L.append(f'| {name} | {fmt(m["time_official_s"])} | {fmt(m["time_all_frames_s"])} | {fmt(m["time_step_p50_ms"])} | '
                 f'{fmt(m["time_step_p95_ms"])} | {fmt(m["time_step_max_ms"])} | '
                 f'{fmt(b["metrics"]["time_official_s"]) if b else "-"} |')
    L.append('')
    if detail:
        for name, v in this['variants'].items():
            L.append(f'## {name}: every metric\n')
            L.append('| metric | better | baseline | parent | this | vs parent | vs baseline |')
            L.append('|---|---|---|---|---|---|---|')
            for m, (better, group, _) in METRICS.items():
                a = v['metrics'][m]
                p = pp[name]['metrics'][m] if pp.get(name) else None
                b = pb[name]['metrics'][m] if pb.get(name) else None
                L.append(f'| {m} | {better or ""} | {fmt(b)} | {fmt(p)} | {fmt(a)} | {delta(a, p)} | {delta(a, b)} |')
            L.append('')
    return '\n'.join(L) + '\n'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('iteration')
    ap.add_argument('--parent')
    ap.add_argument('--baseline')
    ap.add_argument('--detail', action='store_true', help='every metric of every variant')
    ap.add_argument('--rt', choices=('auto', 'on', 'off'), default='auto',
                    help='whether the run was made in real-time mode (run-time criteria apply only then); '
                         'auto reads the record')
    ap.add_argument('--json', type=Path, help='write the structured comparison here')
    ap.add_argument('--out', type=Path, help='write the Markdown here instead of printing it')
    args = ap.parse_args(argv)
    this = load(args.iteration)
    parent_name = args.parent or this.get('parent')
    parent = load(parent_name) if parent_name else None
    baseline_name = args.baseline or default_baseline(this)
    baseline = load(baseline_name) if baseline_name != this['iteration'] else None
    c = compare(this, parent, baseline, args.rt)
    text = markdown(this, parent, baseline, c, args.detail)
    if args.out:
        args.out.write_text(text)
    else:
        print(text)
    if args.json:
        args.json.write_text(json.dumps(c, indent=1, default=list) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
