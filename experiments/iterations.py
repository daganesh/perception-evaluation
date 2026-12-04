"""Iteration definitions (experiments/iterations/<name>.json) and recorded results
(experiments/results/<name>.json). docs/experiment-plan.md explains the fields.

A definition is complete: ``settings`` holds every hyper-parameter, size prior and
strategy choice the solver runs with, not a difference to the parent. The
difference to the parent is derived (``settings_diff``) and recorded with the result.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'experiments'))
DEFINITIONS = REPO / 'experiments' / 'iterations'
RESULTS = REPO / 'experiments' / 'results'
RUNS = REPO / 'experiments' / 'runs'

STATUSES = ('planned', 'ready', 'done', 'dropped')
DECISIONS = (None, 'accepted', 'rejected', 'inconclusive')
INPUT_SETS = ('dev', 'ceiling')
NAME = re.compile(r'^[a-z][a-z0-9_]*$')
REQUIRED = ('name', 'status', 'parent', 'hypothesis', 'change', 'expected_effect', 'interfaces', 'inputs',
            'solver', 'settings', 'acceptance', 'rejection', 'depends_on', 'decision_gate', 'overfitting_risk')
OPTIONAL = ('checks', 'notes', 'decision', 'created', 'guardrail_exceptions')
CRITERION_KEYS = {'id', 'text', 'metric', 'variants', 'aggregate', 'against', 'max_delta', 'min_delta', 'max', 'min',
                  'min_count'}
CHECK_KEYS = {'id', 'text', 'check', 'against', 'max_yaw_images', 'max_pos_m', 'min_objects', 'min_yaw_images',
              'min_pos_m'}
CHECKS = ('reproduction_passed', 'identity_validation_passed', 'metrics_reproduced', 'object_regressions',
          'objects_improved')
AGGREGATES = ('each', 'any', 'mean', 'sum', 'max', 'min')


def path_of(name: str) -> Path:
    return DEFINITIONS / f'{name}.json'


def load(path_or_name) -> dict:
    path = Path(path_or_name)
    if not path.suffix:
        path = path_of(str(path_or_name))
    d = json.loads(path.read_text())
    problems = validate(d, path)
    if problems:
        raise ValueError(f'{path}: ' + '; '.join(problems))
    return d


def validate(d: dict, path: Path | None = None) -> list[str]:
    """Problems with a definition's structure (an empty list when it is sound).
    Strategy names are not checked here: a planned iteration may name a strategy
    that is not implemented yet. The runner checks them."""
    from metrics import METRICS
    p = []
    missing = [k for k in REQUIRED if k not in d]
    unknown = [k for k in d if k not in REQUIRED + OPTIONAL]
    if missing:
        p.append(f'missing fields {missing}')
    if unknown:
        p.append(f'unknown fields {unknown}')
    if missing:
        return p
    if not NAME.match(d['name']):
        p.append(f'name {d["name"]!r}: lower case, digits and underscores')
    if path is not None and path.stem != d['name']:
        p.append(f'file name {path.name} does not match name {d["name"]!r}')
    if d['status'] not in STATUSES:
        p.append(f'status {d["status"]!r} not in {STATUSES}')
    if d.get('decision') not in DECISIONS:
        p.append(f'decision {d.get("decision")!r} not in {DECISIONS}')
    if d['parent'] is not None and not path_of(d['parent']).exists():
        p.append(f'parent {d["parent"]!r} has no definition')
    for dep in d['depends_on']:
        if not path_of(dep).exists():
            p.append(f'depends_on {dep!r} has no definition')
    if d['inputs'].get('set') not in INPUT_SETS:
        p.append(f'inputs.set must be one of {INPUT_SETS}')
    if d['inputs'].get('set') == 'ceiling' and not d['inputs'].get('oracle'):
        p.append('inputs.oracle is required for the ceiling set')
    if not (REPO / d['solver']).exists():
        p.append(f'solver {d["solver"]} does not exist')
    try:
        sys.path.insert(0, str(REPO / 'solver'))
        from worldmodel.settings import validate as validate_settings
        validate_settings(d['settings'])
    except ValueError as exc:
        p.append(str(exc))
    for kind in ('acceptance', 'rejection'):
        for c in d[kind]:
            bad = set(c) - CRITERION_KEYS
            if 'check' in c:
                if set(c) - CHECK_KEYS or c['check'] not in CHECKS:
                    p.append(f'{kind} {c.get("id")}: a check criterion has keys {sorted(CHECK_KEYS)}, check in {CHECKS}')
            elif bad or not {'id', 'text', 'metric'} <= set(c):
                p.append(f'{kind} {c.get("id")}: keys {sorted(c)}')
            elif c['metric'] not in METRICS:
                p.append(f'{kind} {c["id"]}: unknown metric {c["metric"]!r}')
            elif c.get('aggregate', 'each') not in AGGREGATES:
                p.append(f'{kind} {c["id"]}: aggregate not in {AGGREGATES}')
            elif not any(k in c for k in ('max_delta', 'min_delta', 'max', 'min')):
                p.append(f'{kind} {c["id"]}: needs one of max_delta, min_delta, max, min')
    return p


def sha256_of(name: str) -> str:
    import hashlib
    return hashlib.sha256(path_of(name).read_bytes()).hexdigest()


def all_definitions() -> dict[str, dict]:
    return {path.stem: load(path) for path in sorted(DEFINITIONS.glob('*.json'))}


def result(name: str) -> dict | None:
    path = RESULTS / f'{name}.json'
    return json.loads(path.read_text()) if path.exists() else None


def settings_diff(before: dict | None, after: dict, prefix: str = '') -> list[dict]:
    """Every leaf that differs: ``[{"path", "before", "after"}]``."""
    if before is None:
        return []
    out = []
    for key in sorted(set(before) | set(after)):
        a, b = before.get(key, '<absent>'), after.get(key, '<absent>')
        path = f'{prefix}{key}'
        if isinstance(a, dict) and isinstance(b, dict):
            out += settings_diff(a, b, path + '.')
        elif a != b:
            out.append({'path': path, 'before': a, 'after': b})
    return out
