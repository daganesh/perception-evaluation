#!/usr/bin/env python3
"""Draft a new iteration definition from its parent, with status ``planned``.

    python experiments/new_iteration.py NAME --parent PARENT
           [--set params.switch_margin=2.0 ...] [--strategy yaw_selection=hysteresis ...]
           [--strategy-param yaw_selection.hold_images=5 ...] [--inputs dev | --oracle SET]

The settings are copied whole from the parent and then changed; every text field
(hypothesis, change, expected effect, criteria, ...) starts empty and must be written
before the owner sets ``"status": "ready"``. Values are JSON (``2.0``, ``true``,
``[1.2, 0.05]``). Refuses to overwrite an existing definition.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import iterations  # noqa: E402


def set_path(settings: dict, dotted: str, value) -> None:
    *head, last = dotted.split('.')
    node = settings
    for key in head:
        node = node[key]
    if last not in node and head[:1] != ['algorithms']:
        raise KeyError(f'{dotted}: no such setting')
    node[last] = value


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('name')
    ap.add_argument('--parent', required=True)
    ap.add_argument('--set', action='append', default=[], metavar='PATH=JSON')
    ap.add_argument('--strategy', action='append', default=[], metavar='SEAM=NAME')
    ap.add_argument('--strategy-param', action='append', default=[], metavar='SEAM.PARAM=JSON')
    ap.add_argument('--oracle', help='ceiling input set (benchmark/ceilings.json); default: dev inputs')
    args = ap.parse_args(argv)
    target = iterations.path_of(args.name)
    if target.exists():
        print(f'refused: {target} exists', file=sys.stderr)
        return 2
    parent = iterations.load(args.parent)
    settings = copy.deepcopy(parent['settings'])
    for item in args.set:
        path, value = item.split('=', 1)
        set_path(settings, path, json.loads(value))
    for item in args.strategy:
        seam, name = item.split('=', 1)
        settings['algorithms'][seam] = {'name': name, 'params': {}}
    for item in args.strategy_param:
        path, value = item.split('=', 1)
        seam, key = path.split('.', 1)
        settings['algorithms'][seam]['params'][key] = json.loads(value)
    d = {
        'name': args.name, 'status': 'planned', 'decision': None, 'parent': args.parent,
        'hypothesis': '', 'change': '', 'expected_effect': '',
        'interfaces': sorted({p.split('.')[0] for p in (s.split('=')[0] for s in args.strategy)}),
        'inputs': {'set': 'ceiling', 'oracle': args.oracle} if args.oracle else {'set': 'dev'},
        'solver': parent['solver'], 'settings': settings,
        'acceptance': [], 'rejection': [], 'depends_on': [args.parent], 'decision_gate': '', 'overfitting_risk': '',
        'notes': '',
    }
    problems = iterations.validate(d, target)
    if problems:
        print('refused:', '; '.join(problems), file=sys.stderr)
        return 2
    target.write_text(json.dumps(d, indent=1) + '\n')
    print('written', target)
    for change in iterations.settings_diff(parent['settings'], settings):
        print('  ', change['path'], ':', json.dumps(change['before']), '->', json.dumps(change['after']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
