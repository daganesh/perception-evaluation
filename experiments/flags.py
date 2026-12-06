"""Rule R2 (docs/experiment-plan.md section 5.3, dated 2026-12-06): two levels.

**Accepted as a flag**: the variant may be offered as an opt-in setting, so that
flags can be combined. The default settings do not change.
**Promoted to default**: the owner's decision; this module only says whether a
variant meets the stricter checklist that makes it a candidate.

A RULE CHANGE MADE AFTER SEEING RESULTS (the owner's decision of 2026-12-05/06).
A run finished before ``WRITTEN_UTC`` is judged post hoc.

Accepted as a flag =
  at least one PRIMARY metric shows a significant gain (paired.consistent_gain:
  mean better, sign test p < 0.05 AND the bootstrap interval excludes zero), and
  nothing is significantly harmed (paired.systematic_harm: mean worse beyond the
  limit and sign test p < 0.05 OR the interval excludes zero):
    - no primary metric (limit 0);
    - no guardrail breach (revised_rules.guardrails: tolerances from the seed range);
    - no object systematically worse by more than 10 wrong-yaw images or 5 cm;
    - in real-time mode only: no run-time metric.
The same primary metrics are used for every variant, whatever its own definition
says, so that flags and combinations of flags are judged on one yardstick. The
definition's own criteria stay visible in the two other verdicts.

Promotion candidate = accepted as a flag, and
    - no primary metric worse on the mean;
    - no object worse on its mean over variants by more than the limits (tested or not);
    - no pooled per-object gain that rests on one object (plan section 6);
    - run time judged: the run was made in real-time mode.
"""
from __future__ import annotations

import datetime as dt

import paired
import revised_rules as r1
from metrics import METRICS
from records import pair, select_variants

REVISION = 'R2'
DATE = '2026-12-06'
WRITTEN_UTC = '2026-12-06T00:00:00+00:00'
PRIMARY = ('off_pos_mean', 'af_pos_mean', 'af_yaw45_share', 'af_person_images_extra')
TIME = ('time_step_p50_ms', 'time_step_p95_ms')
OBJECT_LIMITS = {'yaw_over_45deg': 10, 'pos_mean': 0.05}


def post_hoc(result: dict) -> bool:
    finished = result.get('finished_utc')
    return not finished or dt.datetime.fromisoformat(finished) < dt.datetime.fromisoformat(WRITTEN_UTC)


def metric_summaries(this: dict, ref: dict, metrics, variants=None) -> dict:
    out = {}
    for m in metrics:
        labels, d = r1.diffs(this, ref, (m,), variants)
        out[m] = paired.summary(d, METRICS[m][0] or 'lower', labels)
    return out


def judge(this: dict, ref: dict | None, rt: bool, exceptions: set = frozenset()) -> dict:
    """The flag-level reading of ``this`` against ``ref`` (the baseline settings)."""
    if ref is None:
        return {'revision': REVISION, 'date': DATE, 'post_hoc': post_hoc(this), 'real_time': rt,
                'verdict': 'not judged (no reference)', 'gains': [], 'harms': [], 'promotion': None}
    primary = metric_summaries(this, ref, PRIMARY)
    timing = metric_summaries(this, ref, TIME) if rt else {}
    # amendment 2026-12-06 (owner, after the first real-time runs were read): in a real-time run a
    # significantly lower step time is a gain like any primary metric
    gains = [m for m, s in {**primary, **timing}.items() if s['gain']]
    harms = [f'{m}: {r1.describe(s)}' for m, s in {**primary, **timing}.items() if s['harm']]
    rails = r1.guardrails(this, ref, 'reference', set(exceptions))
    for g in rails:
        if g['breach'] and not g['excepted']:
            how = ', '.join((['one variant beyond tolerance: ' + ' '.join(g['single'])] if g['single'] else [])
                            + (['systematic'] if g['systematic'] else []))
            harms.append(f'guardrail {g["guardrail"]} ({how}): {r1.describe(g["paired"])}')
    excepted = [g['guardrail'] for g in rails if g['breach'] and g['excepted']]
    objects = r1.objects(this, ref)
    worse_on_mean, rests_on = [], []
    for q, limit in OBJECT_LIMITS.items():
        o = objects[q]
        for gid, s in o['per_object'].items():
            if paired.systematic_harm(s, limit):
                harms.append(f'object {gid} {q}: {r1.describe(s)}')
            if s['n'] and s['mean'] > limit:
                worse_on_mean.append(f'{gid} {q} {s["mean"]:+.3g} (limit {limit:g})')
        if o['rests_on']:
            rests_on.append(f'{q}: {o["rests_on"]}')
    verdict = ('not accepted as a flag: significant harm' if harms else
               'accepted as a flag' if gains else 'not accepted as a flag: no significant gain')
    d = {m: paired.direction(s['better']) * s['mean'] for m, s in primary.items() if s['n']}
    checklist = {
        'accepted as a flag': verdict == 'accepted as a flag',
        'no primary metric worse on the mean': all(v >= 0 for v in d.values()),
        'no object worse on its mean beyond the limits': not worse_on_mean,
        'the gain does not rest on one object': not rests_on,
        'run time judged (real-time run)': rt,
    }
    if excepted:      # an exception is given for the opt-in flag; it does not carry to the default
        checklist['no guardrail breach passed by an exception'] = False
    return {'revision': REVISION, 'date': DATE, 'post_hoc': post_hoc(this), 'real_time': rt, 'verdict': verdict,
            'reference': ref['iteration'], 'primary': primary, 'timing': timing, 'gains': gains, 'harms': harms,
            'objects_worse_on_mean': worse_on_mean, 'rests_on': rests_on, 'excepted': excepted,
            'promotion': {'candidate': all(checklist.values()), 'checklist': checklist,
                          'failed': [k for k, v in checklist.items() if not v]}}


def markdown(f: dict) -> list[str]:
    L = [f'## Rule {f["revision"]} ({f["date"]}): accepted as a flag, promoted to default\n']
    L.append(f'**Level 1, opt-in flag: {f["verdict"]}.**')
    p = f.get('promotion')
    if p:
        L.append(f'**Level 2, default: {"candidate for promotion" if p["candidate"] else "not a candidate for promotion"}** '
                 '(the owner decides; the default settings stay the baseline\'s until then).')
    if f['post_hoc']:
        L.append(f'\n**Post hoc.** {f["revision"]} was written on {f["date"]}, after this run and with its results known.')
    if 'primary' not in f:
        return L + ['']
    L.append(f'\nAgainst `{f["reference"]}`, differences per variant. Run time '
             + ('counts (real-time run).' if f['real_time'] else 'does not count (not a real-time run).') + '\n')
    L.append('| primary metric (better) | mean | better / worse / equal | sign p | 95% interval of the mean | significant |')
    L.append('|---|---|---|---|---|---|')
    for m, s in {**f['primary'], **f['timing']}.items():
        iv, sg = s['interval'], s['sign']
        L.append(f'| {m} ({s["better"]}) | {s["mean"]:+.4g} | {sg["gains"]} / {sg["losses"]} / {sg["ties"]} | {sg["p"]:.3f} | '
                 f'{f"{iv[0]:+.4g} .. {iv[1]:+.4g}" if iv else "-"} | {"gain" if s["gain"] else "harm" if s["harm"] else "no"} |')
    L.append('')
    L.append('Significant gains: ' + (', '.join(f['gains']) or 'none') + '.')
    if any(g in TIME for g in f['gains']):
        L.append('\nStep time counts as a gain by the amendment of 2026-12-06, made after the first real-time '
                 'runs had been read: for runs before it this is a post hoc reading.')
    L.append('\nSignificant harms: ' + ('none.' if not f['harms'] else ''))
    L += [f'- {h}' for h in f['harms']]
    if f.get('excepted'):
        L.append('\nGuardrail breaches passed by an exception in the definition (level 1 only; they block promotion): '
                 + ', '.join(f['excepted']) + '.')
    if p:
        L.append('\n| promotion checklist | met |')
        L.append('|---|---|')
        L += [f'| {k} | {"yes" if v else "**no**"} |' for k, v in p['checklist'].items()]
        if f['rests_on']:
            L.append('\nGain rests on one object: ' + '; '.join(f['rests_on']) + '.')
        if f['objects_worse_on_mean']:
            L.append('\nObjects worse on their mean beyond the limits: ' + '; '.join(f['objects_worse_on_mean']) + '.')
    L.append('')
    return L
