"""Paired statistics for comparing an iteration with a reference run.

The unit is the pair (variant of the iteration, the same variant of the reference),
or (object on a variant, the same object on the same variant of the reference).
Differences are ``iteration - reference``; ``better`` says which sign is a gain.

* ``sign_test``: exact two-sided sign test, ties dropped. Ignores sizes, so one
  large variant or object cannot carry it.
* ``bootstrap_mean``: percentile interval of the mean difference, resampling whole
  units (variants). Deterministic: a fixed seed, pure stdlib.
* ``consistent_gain`` / ``systematic_harm``: the two decisions the revised rules
  (docs/experiment-plan.md section 5.2) build on. A gain needs BOTH tests, a harm
  EITHER: with 11 non-independent variants the tests have little power, and the
  rules should err against a change both ways.

The variants re-use one scene and are not independent (``loop`` contains
``identity``'s path; the noise seeds share every image). The p-values and intervals
describe consistency across these variants, not what an unseen recording would show.
"""
from __future__ import annotations

from math import comb
import random

ALPHA = 0.05                 # sign test, two-sided
LEVEL = 0.95                 # bootstrap interval
RESAMPLES = 10000
SEED = 20261205              # fixed: the same input gives the same interval


def direction(better: str | None) -> int:
    """+1 if a positive difference is a gain, -1 if a negative one is."""
    if better not in ('lower', 'higher'):
        raise ValueError(f'a paired comparison needs a direction, got {better!r}')
    return 1 if better == 'higher' else -1


def sign_test(diffs: list, better: str) -> dict:
    """Exact two-sided sign test of the differences against "as many gains as losses"."""
    s = direction(better)
    gains = sum(1 for d in diffs if s * d > 0)
    losses = sum(1 for d in diffs if s * d < 0)
    n = gains + losses
    if n == 0:
        p = 1.0
    else:
        tail = sum(comb(n, k) for k in range(max(gains, losses), n + 1)) / 2 ** n
        p = min(1.0, 2 * tail)
    return {'gains': gains, 'losses': losses, 'ties': len(diffs) - n, 'p': p}


def _quantile(sorted_values: list, q: float) -> float:
    k = (len(sorted_values) - 1) * q
    lo = int(k)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (k - lo)


def bootstrap_mean(diffs: list, level: float = LEVEL, resamples: int = RESAMPLES, seed: int = SEED) -> tuple | None:
    """Percentile interval (low, high) of the mean of ``diffs``; None for fewer than 2."""
    n = len(diffs)
    if n < 2:
        return None
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(resamples))
    return _quantile(means, (1 - level) / 2), _quantile(means, 1 - (1 - level) / 2)


def bootstrap_clusters(clusters: list, level: float = LEVEL, resamples: int = RESAMPLES, seed: int = SEED) -> tuple | None:
    """Interval of the pooled mean over all values when whole clusters are resampled.
    ``clusters``: one list of differences per variant (its objects)."""
    clusters = [c for c in clusters if c]
    n = len(clusters)
    if n < 2:
        return None
    sums = [(sum(c), len(c)) for c in clusters]
    rng = random.Random(seed)
    means = []
    for _ in range(resamples):
        pick = rng.choices(sums, k=n)
        means.append(sum(s for s, _ in pick) / sum(k for _, k in pick))
    means.sort()
    return _quantile(means, (1 - level) / 2), _quantile(means, 1 - (1 - level) / 2)


def summary(diffs: list, better: str, labels: list | None = None) -> dict:
    """Everything reported about one set of paired differences."""
    diffs = list(diffs)
    out = {'n': len(diffs), 'better': better, 'diffs': diffs, 'labels': labels,
           'mean': sum(diffs) / len(diffs) if diffs else None,
           'median': _quantile(sorted(diffs), 0.5) if diffs else None,
           'sign': sign_test(diffs, better), 'interval': bootstrap_mean(diffs)}
    out['gain'] = consistent_gain(out)
    out['harm'] = systematic_harm(out)
    return out


def consistent_gain(s: dict) -> bool:
    """The mean improves AND the sign test is significant AND the interval excludes zero."""
    if not s['n'] or s['interval'] is None:
        return False
    d = direction(s['better'])
    lo, hi = s['interval']
    return (d * s['mean'] > 0 and s['sign']['p'] < ALPHA and s['sign']['gains'] > s['sign']['losses']
            and (lo > 0 if d > 0 else hi < 0))


def systematic_harm(s: dict, material: float = 0.0) -> bool:
    """The mean is worse by more than ``material`` AND (the sign test is significant
    OR the interval excludes zero), on the worse side."""
    if not s['n']:
        return False
    d = direction(s['better'])
    if not -d * s['mean'] > material:
        return False
    by_sign = s['sign']['p'] < ALPHA and s['sign']['losses'] > s['sign']['gains']
    by_interval = s['interval'] is not None and (s['interval'][1] < 0 if d > 0 else s['interval'][0] > 0)
    return by_sign or by_interval


def spread(values: list) -> float | None:
    """max - min of the values that exist; None for fewer than 2."""
    values = [v for v in values if v is not None]
    return max(values) - min(values) if len(values) >= 2 else None


# object-variant pairs ------------------------------------------------------------------
OBJECT_QUANTITIES = {'yaw_over_45deg': 'lower', 'pos_mean': 'lower'}


def object_pairs(this: dict, matched: dict, quantity: str) -> dict:
    """variant -> {object: difference} for the objects both runs have a value for.
    ``matched``: variant -> the reference's record of it (compare.pair)."""
    out = {}
    for name, rv in matched.items():
        if rv is None:
            continue
        row = {}
        for gid, o in this['variants'][name]['objects'].items():
            r = rv['objects'].get(gid)
            if r is not None and o.get(quantity) is not None and r.get(quantity) is not None:
                row[gid] = o[quantity] - r[quantity]
        out[name] = row
    return out


def object_summary(pairs: dict, better: str) -> dict:
    """Per object: its differences over the variants. Pooled: the mean over every
    object-variant pair, its interval with whole variants resampled, and the same
    mean with each object left out in turn (does one object carry it?)."""
    objects = sorted({g for row in pairs.values() for g in row})
    per_object = {}
    for g in objects:
        names = [n for n, row in pairs.items() if g in row]
        per_object[g] = summary([pairs[n][g] for n in names], better, names)
    everything = [d for row in pairs.values() for d in row.values()]
    pooled = {'n': len(everything), 'mean': sum(everything) / len(everything) if everything else None,
              'interval': bootstrap_clusters([list(row.values()) for row in pairs.values()]),
              'sign': sign_test(everything, better)}
    leave_one_out = {}
    for g in objects:
        rest = {n: {k: d for k, d in row.items() if k != g} for n, row in pairs.items()}
        values = [d for row in rest.values() for d in row.values()]
        leave_one_out[g] = {'mean': sum(values) / len(values) if values else None,
                            'interval': bootstrap_clusters([list(row.values()) for row in rest.values()])}
    d = direction(better)
    moved = [g for g in objects if per_object[g]['mean']]
    carrier = None
    if pooled['mean'] and d * pooled['mean'] > 0 and objects:
        # the object whose removal leaves the least of the pooled gain
        g = min(objects, key=lambda k: d * leave_one_out[k]['mean'])
        left = leave_one_out[g]
        iv = left['interval']
        if d * left['mean'] <= 0 or iv is None or iv[0] <= 0 <= iv[1]:
            carrier = g
    return {'better': better, 'per_object': per_object, 'pooled': pooled, 'leave_one_out': leave_one_out,
            'objects_better': [g for g in moved if d * per_object[g]['mean'] > 0],
            'objects_worse': [g for g in moved if d * per_object[g]['mean'] < 0],
            'rests_on': carrier}
