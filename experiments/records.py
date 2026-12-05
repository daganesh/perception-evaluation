"""Small helpers on recorded results (experiments/results/<name>.json) shared by the
comparison (compare.py) and the revised rules (revised_rules.py)."""
from __future__ import annotations


def pair(this: dict, other: dict | None) -> dict:
    """variant of ``this`` -> the matching variant record of ``other`` (or None)."""
    if other is None:
        return {}
    out = {}
    for name, v in this['variants'].items():
        out[name] = other['variants'].get(name) or other['variants'].get(v.get('base_variant'))
    return out


def select_variants(result: dict, which) -> list[str]:
    names = list(result['variants'])
    base = {n: result['variants'][n].get('base_variant', n) for n in names}
    if which in (None, 'dev'):
        return names
    if which == 'noise':
        return [n for n in names if base[n].startswith('noise_')]
    if which == 'clean':
        return [n for n in names if not base[n].startswith('noise_')]
    return [n for n in names if base[n] in which or n in which]


def fmt(v) -> str:
    if v is None:
        return '-'
    if isinstance(v, float):
        return f'{v:.3f}' if abs(v) < 100 else f'{v:.1f}'
    return str(v)
