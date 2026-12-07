"""Revised acceptance rules R1 (docs/experiment-plan.md section 5.2, dated 2026-12-05).

A RULE CHANGE MADE AFTER SEEING RESULTS. It re-reads each definition's own criteria
with paired statistics over the variants (paired.py) and gives the guardrails explicit
tolerances. The pre-registered verdict (compare.compare, key ``verdict``) is computed
as before and shown beside this one. A run finished before the revision date is
marked post hoc: its R1 verdict is not a pre-registered pass.

How each kind of criterion is read (``form`` in the output):

=================  ===========================================================
gain               mean/sum over variants had to improve by a threshold:
                   now a CONSISTENT GAIN over the paired variants (paired.py);
                   the threshold is reported, not required
unchanged          mean/sum no-harm bounds, absolute bounds, counted criteria
                   ("on at least k of n"), recorded checks, objects_improved
each-in-spread     "not worse on any variant/seed": no variant worse than
                   max(tolerance, seed range of the reference) AND the mean over
                   those variants within the tolerance
any-beyond-spread  "worse by T on any variant" (rejection): the variant must
                   also be worse by more than the seed range of the reference
objects            "no object worse on any variant": an object counts only if it
                   is SYSTEMATICALLY worse over the variants, by more than the
                   definition's limit on the mean
real-time only     run-time metrics: evaluated only for a run made in real-time
                   mode, otherwise not applicable (neither accepts nor rejects)
=================  ===========================================================

Acceptance: every applicable criterion that is not a gain criterion holds, no gain
criterion is worse on the mean, and at least one gain criterion shows a consistent
gain. No rejection criterion holds. No guardrail breach.
"""
from __future__ import annotations

import datetime as dt

import paired
from metrics import METRICS
from records import fmt, pair, select_variants

REVISION = 'R1'
DATE = '2026-12-05'
WRITTEN_UTC = '2026-12-05T09:20:00+00:00'    # every run finished before this is judged post hoc
IMAGES_PER_INSTANT = 5       # all-images metrics have 5 images per official instant (1358 / 270 object-images)

# Guardrails: what is compared, and the smallest tolerance on one variant (``floor``).
# The tolerance on one variant is max(floor, seed range of the reference run); see
# guardrails(). ``material``: the mean over variants must be worse by more than this
# before a systematic worsening counts.
_ONE = ('one event; plan section 2 (written before any run): a change of one is never on its own a reason')
_IMG = (f'{IMAGES_PER_INSTANT} object-images = one official sampling interval: a shorter event cannot be '
        'relied on to show in the official metric at all')
GUARDRAILS = {
    'off_in_view_found': {'metrics': ('off_in_view_found',), 'better': 'higher', 'floor': 1, 'material': 0, 'why': _ONE},
    'off_spurious': {'metrics': ('off_fp', 'off_dup'), 'better': 'lower', 'floor': 1, 'material': 0,
                     'why': _ONE + '; false positives and duplicates are added because the same extra track is '
                                   'labelled one or the other depending on where it sits'},
    'af_static_missed': {'metrics': ('af_static_missed',), 'better': 'lower', 'floor': IMAGES_PER_INSTANT,
                         'material': 0, 'why': _IMG},
    'af_static_spurious': {'metrics': ('af_static_fp', 'af_static_dup'), 'better': 'lower',
                           'floor': IMAGES_PER_INSTANT, 'material': 0, 'why': _IMG + '; added as off_spurious'},
    'af_person_images_missing': {'metrics': ('af_person_images_missing',), 'better': 'lower',
                                 'floor': IMAGES_PER_INSTANT, 'material': 0, 'why': _IMG},
    'off_mem_found': {'metrics': ('off_mem_found',), 'better': 'higher', 'floor': 1, 'material': 0, 'why': _ONE},
    'off_person_ooview_found': {'metrics': ('off_person_ooview_found',), 'better': 'higher', 'floor': 1,
                                'material': 0, 'why': _ONE},
    'off_person_contained': {'metrics': ('off_person_contained',), 'better': 'higher', 'floor': 0.0, 'material': 0.0,
                             'why': 'unchanged: a share that no seed and no iteration has moved'},
    'off_mem_pos_mean': {'metrics': ('off_mem_pos_mean',), 'better': 'lower', 'floor': 0.01, 'material': 0.01,
                         'why': 'the 1 cm of the original rule, kept for the mean; one variant may move by the seed range'},
    'off_id_switches': {'metrics': ('off_id_switches',), 'better': 'lower', 'floor': 1, 'material': 0, 'why': _ONE},
    'af_id_switches': {'metrics': ('af_id_switches',), 'better': 'lower', 'floor': 1, 'material': 0, 'why': _ONE},
}
PAIRED_HEADLINE = ['off_pos_mean', 'off_pos_p95', 'af_pos_mean', 'af_pos_p95', 'off_yaw_mean', 'af_yaw45_share',
                   'af_wrong_yaw_images', 'af_wrong_yaw_longest', 'af_yaw_flips', 'af_person_images_extra']
TIME_HEADLINE = ['time_step_p50_ms', 'time_step_p95_ms']


def real_time(result: dict, override: str = 'auto') -> bool:
    """Whether a run was made in the solver's real-time mode (``--rt``).

    An iteration turns the mode on with ``settings["rt"]["enabled"]`` (docs/rt-mode.md); the
    other places are kept for a runner that records the command-line flag instead. ``override``: 'on' / 'off'
    (compare.py --rt) decide regardless of the record."""
    if override in ('on', 'off'):
        return override == 'on'
    solver = result.get('solver') if isinstance(result.get('solver'), dict) else {}
    args = solver.get('args') or result.get('solver_args') or []
    settings = result.get('settings') or {}
    return bool((settings.get('rt') or {}).get('enabled') or result.get('real_time') or solver.get('real_time')
                or '--rt' in args)


def post_hoc(result: dict) -> bool:
    """A run finished before the revision was written cannot have been judged by it in advance."""
    finished = result.get('finished_utc')
    if not finished:
        return True
    return dt.datetime.fromisoformat(finished) < dt.datetime.fromisoformat(WRITTEN_UTC)


def _value(rec: dict | None, names) -> float | None:
    if rec is None:
        return None
    vals = [rec['metrics'].get(m) for m in names]
    return None if any(v is None for v in vals) else sum(vals)


def seed_range(ref: dict | None, names) -> float | None:
    """max - min of a metric (or a sum of metrics) over the reference's noise seeds."""
    if ref is None:
        return None
    return paired.spread([_value(ref['variants'][n], names) for n in select_variants(ref, 'noise')])


def diffs(this: dict, ref: dict, names, variants=None) -> tuple[list, list]:
    """(variant names, iteration - reference) for the variants both have a value on."""
    matched = pair(this, ref)
    labels, out = [], []
    for n in (variants or list(this['variants'])):
        a, b = _value(this['variants'][n], names), _value(matched.get(n), names)
        if a is not None and b is not None:
            labels.append(n)
            out.append(a - b)
    return labels, out


def describe(s: dict) -> str:
    """One line for a paired summary."""
    if not s['n']:
        return 'no pairs'
    sg, iv = s['sign'], s['interval']
    word = 'better' if s['better'] else 'gain'
    return (f'mean {s["mean"]:+.4g}, median {s["median"]:+.4g}; {word} on {sg["gains"]}, worse on {sg["losses"]}, '
            f'equal on {sg["ties"]} of {s["n"]} (sign test p = {sg["p"]:.3f}); 95% interval of the mean '
            + (f'{iv[0]:+.4g} .. {iv[1]:+.4g}' if iv else '-'))


# guardrails ----------------------------------------------------------------------------
def guardrails(this: dict, ref: dict | None, label: str, exceptions: set) -> list[dict]:
    """One row per guardrail: tolerance, the worst variant, the paired summary, and
    whether it is breached. A breach is either

    * ``single``: some variant worse by more than max(floor, seed range of ``ref``); or
    * ``systematic``: the mean worse by more than ``material`` and the worsening
      consistent over the variants (paired.systematic_harm)."""
    if ref is None:
        return []
    rows = []
    for name, g in GUARDRAILS.items():
        labels, d = diffs(this, ref, g['metrics'])
        if not d:
            continue
        s = paired.summary(d, g['better'], labels)
        spread = seed_range(ref, g['metrics'])
        tolerance = max(g['floor'], spread or 0)
        sign = paired.direction(g['better'])
        worsening = [-sign * x for x in d]
        worst = max(range(len(d)), key=lambda i: worsening[i])
        single = [labels[i] for i, w in enumerate(worsening) if w > tolerance]
        systematic = paired.systematic_harm(s, g['material'])
        excepted = bool(set(g['metrics']) & exceptions)
        rows.append({'against': label, 'guardrail': name, 'metrics': list(g['metrics']), 'floor': g['floor'],
                     'seed_range': spread, 'tolerance': tolerance, 'worst_variant': labels[worst],
                     'worst_worsening': worsening[worst], 'sum_worsening': sum(worsening), 'paired': s,
                     'single': single, 'systematic': systematic, 'breach': bool(single) or systematic,
                     'excepted': excepted, 'changed': any(d)})
    return rows


# criteria ------------------------------------------------------------------------------
def _harm_bound(c: dict, better: str):
    """(key, tolerance) if the criterion bounds a worsening against a reference, else None.
    Lower is better: ``max_delta >= 0`` (not worse by more than) or ``min_delta > 0``
    (worse by at least). Higher is better: mirrored."""
    if better == 'lower':
        if c.get('max_delta', -1) >= 0 and 'min_delta' not in c:
            return 'max_delta', c['max_delta']
        if c.get('min_delta', 0) > 0 and 'max_delta' not in c:
            return 'min_delta', c['min_delta']
    elif better == 'higher':
        if c.get('min_delta', 1) <= 0 and 'max_delta' not in c:
            return 'min_delta', -c['min_delta']
        if c.get('max_delta', 0) < 0 and 'min_delta' not in c:
            return 'max_delta', -c['max_delta']
    return None


def _gain_required(c: dict, better: str) -> bool:
    if set(c) & {'max', 'min'}:
        return False
    if better == 'lower':
        return c.get('max_delta', 0) < 0 and 'min_delta' not in c
    if better == 'higher':
        return c.get('min_delta', 0) > 0 and 'max_delta' not in c
    return False


def evaluate(c: dict, old: dict, this: dict, refs: dict, rt: bool) -> dict:
    """One criterion under R1. ``old``: its pre-registered evaluation ({holds, detail}).
    Returns {form, applicable, holds, detail} and, for a gain criterion, ``not_worse``."""
    same = {'form': 'unchanged', 'applicable': True, 'holds': old['holds'], 'detail': 'as pre-registered'}
    if 'check' in c:
        if c['check'] != 'object_regressions':
            return same
        ref = refs.get(c.get('against', 'parent'))
        if ref is None:
            return same
        return object_regressions(c, this, ref)
    metric = c['metric']
    better, group, _ = METRICS[metric]
    if group == 'time':
        if not rt:
            return {'form': 'real-time only', 'applicable': False, 'holds': None,
                    'detail': 'not applicable: not a real-time run'}
        return {**same, 'form': 'real-time only', 'detail': 'real-time run: as pre-registered'}
    against = c.get('against', 'parent')
    ref = refs.get(against) if against != 'absolute' else None
    how = c.get('aggregate', 'each')
    if ref is None or better is None:
        return same
    names = select_variants(this, c.get('variants', 'dev'))
    labels, d = diffs(this, ref, (metric,), names)
    if how in ('mean', 'sum'):
        if not _gain_required(c, better):
            return same
        s = paired.summary(d, better, labels)
        threshold = c.get('max_delta', c.get('min_delta'))
        reached = old['holds']
        return {'form': 'gain', 'applicable': True, 'holds': s['gain'],
                'not_worse': bool(s['n']) and paired.direction(better) * s['mean'] >= 0, 'paired': s,
                'detail': describe(s) + f'; pre-registered effect size {threshold:+g} on the {how} '
                                        f'{"reached" if reached else "not reached"}'}
    bound = _harm_bound(c, better)
    if bound is None or 'min_count' in c or how not in ('each', 'any') or len(d) < len(names):
        return same
    key, tolerance = bound
    spread = seed_range(ref, (metric,)) or 0
    worsening = [-paired.direction(better) * x for x in d]
    worst = max(range(len(d)), key=lambda i: worsening[i])
    where = f'worst {labels[worst]} {worsening[worst]:+.4g}; seed range of {against} {spread:.4g}'
    no_harm = (better == 'lower') == (key == 'max_delta')     # "not worse by more than" (else: "worse by at least")
    if how == 'each' and no_harm:
        mean = sum(worsening) / len(worsening)
        holds = max(worsening) <= max(tolerance, spread) and mean <= tolerance
        return {'form': 'each-in-spread', 'applicable': True, 'holds': holds,
                'detail': f'{where}; limit on one variant {max(tolerance, spread):.4g}; mean worsening '
                          f'{mean:+.4g} (limit {tolerance:g})'}
    if how == 'any' and not no_harm:
        fired = [labels[i] for i, w in enumerate(worsening) if w >= tolerance and w > spread]
        return {'form': 'any-beyond-spread', 'applicable': True, 'holds': bool(fired),
                'detail': f'{where}; fires at {max(tolerance, spread):.4g}: {", ".join(fired) or "no variant"}'}
    return same


def object_regressions(c: dict, this: dict, ref: dict) -> dict:
    matched = pair(this, ref)
    bad, excursions = [], 0
    for quantity, key, default in (('yaw_over_45deg', 'max_yaw_images', 10), ('pos_mean', 'max_pos_m', 0.05)):
        limit = c.get(key, default)
        pairs = paired.object_pairs(this, matched, quantity)
        excursions += sum(1 for row in pairs.values() for x in row.values() if x > limit)
        for gid, s in paired.object_summary(pairs, 'lower')['per_object'].items():
            if paired.systematic_harm(s, limit):
                bad.append(f'{gid} {quantity}: {describe(s)}')
    return {'form': 'objects', 'applicable': True, 'holds': not bad,
            'detail': ('; '.join(bad) or 'no object systematically worse beyond the limits')
                      + f' ({excursions} object-variant pairs beyond the limit on one variant, not blocking)'}


# everything ----------------------------------------------------------------------------
def objects(this: dict, ref: dict | None) -> dict:
    if ref is None:
        return {}
    matched = pair(this, ref)
    return {q: paired.object_summary(paired.object_pairs(this, matched, q), better)
            for q, better in paired.OBJECT_QUANTITIES.items()}


def headline(this: dict, ref: dict | None, rt: bool) -> dict:
    """Paired summaries of the headline metrics: over all variants and over the noise seeds."""
    if ref is None:
        return {}
    out = {}
    for m in PAIRED_HEADLINE + (TIME_HEADLINE if rt else []):
        better = METRICS[m][0] or 'lower'
        out[m] = {'seed_range': seed_range(ref, (m,))}
        for key, which in (('all', 'dev'), ('noise', 'noise')):
            labels, d = diffs(this, ref, (m,), select_variants(this, which))
            out[m][key] = paired.summary(d, better, labels)
    return out


def judge(definition: dict | None, this: dict, refs: dict, old_criteria: dict, rt_override: str = 'auto') -> dict:
    """The R1 reading of one comparison. ``old_criteria``: compare.compare()['criteria']."""
    rt = real_time(this, rt_override)
    crit = {kind: [{'id': c['id'], 'text': c['text'], 'old_holds': c['holds'],
                    **evaluate({k: v for k, v in c.items() if k not in ('holds', 'detail')},
                               {'holds': c['holds'], 'detail': c['detail']}, this, refs, rt)}
                   for c in old_criteria[kind]] for kind in ('acceptance', 'rejection')}
    exceptions = set((definition or {}).get('guardrail_exceptions') or [])
    rails = guardrails(this, refs.get('parent'), 'parent', exceptions)
    if refs.get('baseline') is not None and (refs.get('parent') is None
                                             or refs['baseline']['iteration'] != refs['parent']['iteration']):
        rails += guardrails(this, refs['baseline'], 'baseline', exceptions)
    blocking = [r for r in rails if r['breach'] and not r['excepted']]
    acc = [c for c in crit['acceptance'] if c['applicable']]
    gains = [c for c in acc if c['form'] == 'gain']
    others = [c for c in acc if c['form'] != 'gain']
    accept = (bool(acc) and all(c['holds'] for c in others)
              and (not gains or (any(c['holds'] for c in gains) and all(c['not_worse'] for c in gains))))
    reject = any(c['holds'] for c in crit['rejection'] if c['applicable'])
    verdict = ('meets rejection criteria' if reject else
               'meets revised acceptance criteria, no guardrail breach' if accept and not blocking else
               'revised acceptance met but guardrail breach' if accept else 'inconclusive')
    obj = objects(this, refs.get('parent'))
    concerns = []
    for c in gains:
        if not c['holds']:
            concerns.append(f'{c["id"]}: no consistent gain ({c["detail"]})')
    for q, o in obj.items():
        if o['rests_on']:
            left = o['leave_one_out'][o['rests_on']]
            iv = left['interval']
            concerns.append(f'{q}: the pooled gain over object-variant pairs ({o["pooled"]["mean"]:+.4g}) rests on '
                            f'{o["rests_on"]}; without it {left["mean"]:+.4g}'
                            + (f' (95% interval {iv[0]:+.4g} .. {iv[1]:+.4g})' if iv else '')
                            + '. Plan section 6 asks for generated scenes before accepting a gain from one or two objects')
        worse = sorted(o['objects_worse'], key=lambda g: o['per_object'][g]['mean'], reverse=True)
        if worse:
            concerns.append(f'{q}: worse on the mean over variants for ' + ', '.join(
                f'{g} ({o["per_object"][g]["mean"]:+.3g}; worse on {o["per_object"][g]["sign"]["losses"]}, '
                f'better on {o["per_object"][g]["sign"]["gains"]} variants)' for g in worse))
    for r in rails:
        if r['changed'] and not r['breach'] and r['sum_worsening'] > 0:
            concerns.append(f'guardrail {r["guardrail"]} vs {r["against"]}: worse in sum by {fmt(r["sum_worsening"])} '
                            f'(worst {r["worst_variant"]} {fmt(r["worst_worsening"])}), within tolerance {fmt(r["tolerance"])}')
    skipped = [c['id'] for kind in crit for c in crit[kind] if not c['applicable']]
    if skipped:
        concerns.append(f'not evaluated (run time, not a real-time run): {", ".join(skipped)}')
    return {'revision': REVISION, 'date': DATE, 'post_hoc': post_hoc(this), 'real_time': rt, 'verdict': verdict,
            'criteria': crit, 'guardrails': rails, 'headline': headline(this, refs.get('parent'), rt),
            'objects': obj, 'concerns': concerns}


# Markdown ------------------------------------------------------------------------------
def _num(v) -> str:
    return '-' if v is None else f'{v:+.4g}'


def _row(label: str, s: dict, extra: str = '') -> str:
    sg, iv = s['sign'], s['interval']
    return (f'| {label} | {s["n"]} | {_num(s["mean"])} | {_num(s["median"])} | {sg["gains"]} / {sg["losses"]} / {sg["ties"]} | '
            f'{sg["p"]:.3f} | {(_num(iv[0]) + " .. " + _num(iv[1])) if iv else "-"} | '
            f'{"gain" if s["gain"] else "harm" if s["harm"] else ""} |{extra}')


def markdown(r: dict, old_verdict: str) -> list[str]:
    L = [f'## Revised rules {r["revision"]} ({r["date"]}): paired statistics and tolerances\n']
    L.append(f'**Verdict under {r["revision"]}: {r["verdict"]}.** Pre-registered verdict: {old_verdict}.')
    if r['post_hoc']:
        L.append(f'\n**Post hoc.** {r["revision"]} was written on {r["date"]}, after this run and with its results '
                 'known. This is a re-judgement under changed rules, not a pre-registered pass.')
    L.append(f'\nRun-time criteria: {"applied (real-time run)" if r["real_time"] else "not applied (not a real-time run)"}. '
             'Differences are iteration - parent per variant. The variants re-use one scene and are not '
             'independent; p-values and intervals describe consistency over them, nothing more.\n')
    for kind in ('acceptance', 'rejection'):
        if r['criteria'][kind]:
            L.append(f'### {kind.capitalize()} criteria\n')
            L.append(f'| id | pre-registered | {r["revision"]} | read as | values under {r["revision"]} |')
            L.append('|---|---|---|---|---|')
            for c in r['criteria'][kind]:
                new = 'n/a' if not c['applicable'] else c['holds']
                L.append(f'| {c["id"]} | {c["old_holds"]} | {new} | {c["form"]} | {c["detail"]} |')
            L.append('')
    L.append('### Guardrails with tolerances\n')
    changed = [g for g in r['guardrails'] if g['changed']]
    if changed:
        L.append('| vs | guardrail | tolerance on one variant (floor, seed range) | worst variant | sum over variants | '
                 'better / worse / equal | sign p | breach |')
        L.append('|---|---|---|---|---|---|---|---|')
        for g in changed:
            sg = g['paired']['sign']
            breach = ', '.join((['one variant: ' + ' '.join(g['single'])] if g['single'] else [])
                               + (['systematic'] if g['systematic'] else []))
            L.append(f'| {g["against"]} | {g["guardrail"]} | {fmt(g["tolerance"])} ({fmt(g["floor"])}, {fmt(g["seed_range"])}) | '
                     f'{g["worst_variant"]} {_num(g["worst_worsening"])} | {_num(g["sum_worsening"])} | '
                     f'{sg["gains"]} / {sg["losses"]} / {sg["ties"]} | {sg["p"]:.3f} | '
                     f'{("**" + breach + "**" + (" (excepted)" if g["excepted"] else "")) if breach else "no"} |')
        L.append('\n"Worst variant" and "sum" are worsenings (positive = worse than the reference).')
    else:
        L.append('No guardrail metric changed.')
    L.append('')
    if r['headline']:
        L.append('### Paired differences per variant (iteration - parent)\n')
        L.append('| metric (better) | pairs | mean | median | better / worse / equal | sign p | 95% interval of the mean | '
                 'verdict | seed range of the parent |')
        L.append('|---|---|---|---|---|---|---|---|---|')
        for m, h in r['headline'].items():
            better = h['all']['better']
            L.append(_row(f'{m} ({better}), all variants', h['all'], f' {fmt(h["seed_range"])} |'))
            L.append(_row(f'{m}, noise seeds only', h['noise'], ' |'))
        L.append('\n"gain": mean better, sign test p < 0.05 and the interval excludes zero. "harm": mean worse and '
                 'either test says so.\n')
    for q, o in r['objects'].items():
        unit = 'wrong-yaw images' if q == 'yaw_over_45deg' else 'position mean, m'
        L.append(f'### Paired differences per object and variant: {unit}\n')
        L.append('| object | variants | mean | median | better / worse / equal | sign p | 95% interval of the mean | '
                 'verdict | pooled mean without this object |')
        L.append('|---|---|---|---|---|---|---|---|---|')
        for g, s in o['per_object'].items():
            if any(s['diffs']):
                left = o['leave_one_out'][g]
                iv = left['interval']
                L.append(_row(g, s, f' {_num(left["mean"])}' + (f' ({_num(iv[0])} .. {_num(iv[1])})' if iv else '') + ' |'))
        p = o['pooled']
        iv = p['interval']
        L.append(f'\nPooled over {p["n"]} object-variant pairs: mean {_num(p["mean"])}'
                 + (f', 95% interval {_num(iv[0])} .. {_num(iv[1])} (whole variants resampled)' if iv else '')
                 + f'; better on {p["sign"]["gains"]}, worse on {p["sign"]["losses"]}, equal on {p["sign"]["ties"]} pairs. '
                 f'Objects better on the mean: {", ".join(o["objects_better"]) or "none"}; worse: '
                 f'{", ".join(o["objects_worse"]) or "none"}. '
                 + (f'**The pooled gain rests on {o["rests_on"]}.**' if o['rests_on'] else '') + '\n')
    L.append(f'### What still argues against it ({r["revision"]} does not block on these)\n')
    L += [f'- {c}' for c in r['concerns']] or ['Nothing recorded.']
    L.append('')
    return L
