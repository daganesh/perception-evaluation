#!/usr/bin/env python3
"""Paired object-variant statistics for the mask-overlap replay (descriptive only).

    python experiments/mask_fit/paired_objects.py [--config comb_proj] [--out OUT.md] [--json OUT.json]

Reads experiments/results/mask_fit_objects.json (all images, per object: ``it000`` and
``method``) and applies experiments/paired.py to the differences method - it000. The
replay has three variants and is not an iteration: it has no criteria of the plan's
kind and no guardrail metrics, so the revised rules R1 give it no verdict. With three
variants a sign test over variants cannot go below p = 0.25.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'experiments'))
import paired  # noqa: E402

QUANTITIES = {'wrong_yaw': 'wrong-yaw object-images', 'pos_mean': 'position mean, m'}


def pairs(record: dict, config: str, quantity: str) -> dict:
    out = {}
    for variant, v in record.items():
        if config in v:
            out[variant] = {g: o['method'][quantity] - o['it000'][quantity]
                            for g, o in v[config]['all_images']['per_object'].items()
                            if o['method'].get(quantity) is not None and o['it000'].get(quantity) is not None}
    return out


def num(v) -> str:
    return '-' if v is None else f'{v:+.4g}'


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--config', default='comb_proj')
    ap.add_argument('--out', type=Path)
    ap.add_argument('--json', type=Path)
    args = ap.parse_args(argv)
    record = json.loads((REPO / 'experiments' / 'results' / 'mask_fit_objects.json').read_text())
    result, L = {}, [f'# Mask-overlap replay `{args.config}` against `it000`: paired differences per object and variant\n',
                     'Descriptive only: three variants, an offline replay, no verdict under the revised rules '
                     '(docs/rules-revision-r1.md, section 6). Differences are method - it000, all images.\n']
    for q, label in QUANTITIES.items():
        p = pairs(record, args.config, q)
        o = paired.object_summary(p, 'lower')
        result[q] = {'pairs': p, 'summary': o}
        L.append(f'## {label} ({", ".join(p)})\n')
        L.append('| object | ' + ' | '.join(p) + ' | mean | better / worse / equal | pooled mean without this object |')
        L.append('|---|' + '---|' * (len(p) + 3))
        for g, s in o['per_object'].items():
            if any(s['diffs']):
                cells = [num(p[v].get(g)) for v in p]
                L.append(f'| {g} | ' + ' | '.join(cells) + f' | {num(s["mean"])} | {s["sign"]["gains"]} / '
                         f'{s["sign"]["losses"]} / {s["sign"]["ties"]} | {num(o["leave_one_out"][g]["mean"])} |')
        pooled = o['pooled']
        L.append(f'\nPooled over {pooled["n"]} object-variant pairs: mean {num(pooled["mean"])}; better on '
                 f'{pooled["sign"]["gains"]}, worse on {pooled["sign"]["losses"]}, equal on {pooled["sign"]["ties"]} '
                 f'(sign test over pairs p = {pooled["sign"]["p"]:.3f}; the pairs are not independent). Objects better '
                 f'on the mean: {", ".join(o["objects_better"]) or "none"}; worse: {", ".join(o["objects_worse"]) or "none"}. '
                 + (f'The pooled gain rests on {o["rests_on"]}.' if o['rests_on'] else
                    'No single object carries the pooled gain.' if pooled['mean'] and pooled['mean'] < 0 else '') + '\n')
    text = '\n'.join(L) + '\n'
    if args.out:
        args.out.write_text(text)
    else:
        print(text)
    if args.json:
        args.json.write_text(json.dumps(result, indent=1) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
