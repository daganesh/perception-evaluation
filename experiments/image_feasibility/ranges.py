#!/usr/bin/env python3
"""True robot-to-footprint ranges only (no estimates, no errors): used to fix range bands.

    ranges.py SESSION_DIR

Ground truth and robot poses; nothing a solver produced is read.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np

import shapes
from common import read_jsonl, true_params
from worldmodel.geometry import ring_of
from worldmodel.runner import Poses


def main(argv):
    session = Path(argv[0])
    poses = Poses(session / 'input' / 'robot_poses.jsonl')
    objects = read_jsonl(session / 'ground_truth' / 'ground_truth.jsonl')[0]['objects']
    assoc = read_jsonl(session / 'ground_truth' / 'detection_associations.jsonl')
    print('| object | class | images since first box | boxed images | nearest-point range min / max m '
          '| since first box: < 4 / 4-8 / > 8 m | boxed: < 4 / 4-8 / > 8 m |\n|---|---|---|---|---|---|---|')
    for o in objects:
        if o['moving'] or o['class'] == 'drum':
            continue
        ring = ring_of(o['class'], true_params(o))[0]
        seen, rows = False, []
        for a in assoc:
            boxed = any(x['gt_id'] == o['gt_id'] for x in a['associations'])
            seen |= boxed
            if seen:
                rows.append((shapes.nearest_distance(ring, poses.at(a['timestamp_ns'])[:2]), boxed))
        d = np.array([r[0] for r in rows])
        b = np.array([r[1] for r in rows])
        bands = lambda x: f'{(x < 4).sum()} / {((x >= 4) & (x <= 8)).sum()} / {(x > 8).sum()}'  # noqa: E731
        print(f'| {o["gt_id"]} | {o["class"]} | {len(d)} | {b.sum()} | {d.min():.1f} / {d.max():.1f} | {bands(d)} | {bands(d[b])} |')


if __name__ == '__main__':
    main(sys.argv[1:])
