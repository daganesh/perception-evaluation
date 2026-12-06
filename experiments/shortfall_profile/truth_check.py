#!/usr/bin/env python3
"""Post-hoc check (NOT pre-declared; added after the profile results were recorded):
is the true bottom shortfall one share of the box height, or a share plus pixels?

    python experiments/shortfall_profile/truth_check.py RUN_DIR [--variants identity no_bottom_bias]

EVALUATION TOOLING ONLY (reads ground truth). For every clean stored box that carries
its track's majority label (the boxes behind the truth of the profile analysis), the
gap ``true silhouette bottom - box bottom`` in pixels is regressed on the true
silhouette height in pixels: ``gap = offset + share * height`` (least squares and
Theil-Sen). Also printed: the median of ``gap / height`` (the pre-declared truth) for
boxes below and above the median height.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure  # noqa: E402
from measure import fit_cost, read_jsonl, read_trace, Camera, Poses  # noqa: E402


def gaps(run: Path, variant: str, params: dict) -> np.ndarray:
    """(n, 2): true silhouette height in px, true bottom minus box bottom in px."""
    settings = json.loads((run / 'resolved_settings.json').read_text())
    session = run / 'sessions' / variant
    cam = Camera(json.loads((session / 'input' / 'calibration.json').read_text()))
    poses = Poses(session / 'input' / 'robot_poses.jsonl')
    labels = fit_cost.detection_labels(session, set(settings['priors']) | {'person'})
    objects = {o['gt_id']: o for o in read_jsonl(session / 'ground_truth' / 'ground_truth.jsonl')[0]['objects']
               if not o['moving']}
    tracks = None
    for _, tracks, _ in fit_cost.replay(read_trace(run / 'variants' / variant / 'trace.jsonl.gz'), cam, poses,
                                        settings, labels):
        pass
    out = []
    inside = params['truth']['true_projection_inside_image_px']
    for k in tracks.values():
        gid, _, _ = measure.majority_label(k['labels'])
        if not k['alive'] or not k['confirmed'] or gid not in objects:
            continue
        for o in k['track'].obs:
            if k['labels'].get(o[3]) != [gid] or not measure.is_clean(o, cam, params['clean_box']['border_px']):
                continue
            share = measure.true_shortfall(cam, o, objects[gid], inside)
            if share is None:
                continue
            ring, h = measure.true_ring(objects[gid])
            full = cam.project_prism(*cam.cam_from_world(np.array(o[0])), ring, h)[0]
            out.append((full[3] - full[1], full[3] - o[1][3]))
    return np.array(out)


def line(height: np.ndarray, gap: np.ndarray) -> dict:
    """``gap = offset + share * height``: least squares and Theil-Sen."""
    from scipy.stats import theilslopes
    share, offset = np.polyfit(height, gap, 1)
    ts = theilslopes(gap, height)
    return {'ls_share': float(share), 'ls_offset_px': float(offset),
            'theil_sen_share': float(ts[0]), 'theil_sen_offset_px': float(ts[1])}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variants', nargs='+', default=['identity', 'no_bottom_bias'])
    args = ap.parse_args(argv)
    params = measure.load_params()
    print('| variant | boxes | median gap / height | same, lower half of heights | upper half | median height px | '
          'least squares: share, offset px | Theil-Sen: share, offset px |')
    print('|---|---|---|---|---|---|---|---|')
    for v in args.variants:
        g = gaps(args.run.resolve(), v, params)
        h, gap = g[:, 0], g[:, 1]
        ratio = gap / h
        mid = np.median(h)
        fit = line(h, gap)
        print(f'| {v} | {len(g)} | {np.median(ratio):.3f} | {np.median(ratio[h <= mid]):.3f} | '
              f'{np.median(ratio[h > mid]):.3f} | {mid:.0f} | {fit["ls_share"]:.3f}, {fit["ls_offset_px"]:+.2f} | '
              f'{fit["theil_sen_share"]:.3f}, {fit["theil_sen_offset_px"]:+.2f} |')
    return 0


if __name__ == '__main__':
    sys.exit(main())
