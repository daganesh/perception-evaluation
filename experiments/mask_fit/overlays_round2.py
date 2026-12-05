#!/usr/bin/env python3
"""EVALUATION ONLY (draws ground truth): one small overlay image of round 2's main run.

    overlays_round2.py RUN_DIR

Per object (problem objects and back_3), on `identity`: the boxed image where the main
configuration gains most position error against it000 and the one where it loses most.
Picked after the results. Writes docs/evidence/images/maskfit2_fits.jpg.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np

from analyse import PROBLEM, Truth, judge, object_images
from analyse_round2 import CACHE2, load
from common import REPO
import shapes
from worldmodel.geometry import ring_of

OUT = REPO / 'docs' / 'evidence' / 'images' / 'maskfit2_fits.jpg'
YELLOW, RED, CYAN, WHITE = (0, 230, 255), (0, 0, 255), (255, 220, 0), (255, 255, 255)
TILE = (320, 200)


def panel(v: Truth, result: dict, row: dict, title: str) -> np.ndarray:
    t, gid, tid = row['t'], row['gid'], row['tid']
    pose = v.poses.at(t)
    Rcw, tcw = v.cam.cam_from_world(pose)
    p0 = v.it000[t][tid]
    p = result['estimates'][t].get(tid, p0)
    cls = v.truth[gid]['class']
    outlines = [(v.true_ring(gid), YELLOW), (ring_of(cls, p0), RED), (ring_of(cls, p), CYAN)]
    hulls = [shapes.silhouette(v.cam, Rcw[0], tcw[0], *ring) for ring, _ in outlines]
    pts = np.vstack([h for h in hulls if len(h) >= 3])
    centre = 0.5 * (pts.min(0) + pts.max(0))
    extent = pts.max(0) - pts.min(0)
    width = max(80.0, 1.4 * extent[0], 1.4 * extent[1] * TILE[0] / TILE[1])
    scale = TILE[0] / width
    origin = centre - np.array([width, width * TILE[1] / TILE[0]]) / 2
    shift = np.array([[scale, 0, -origin[0] * scale], [0, scale, -origin[1] * scale]])
    big = cv2.warpAffine(cv2.imread(str(v.images[t])), shift, TILE, flags=cv2.INTER_LINEAR)
    for hull, (_, colour) in zip(hulls, outlines):
        if len(hull) >= 3:
            cv2.polylines(big, [np.rint((hull - origin) * scale).astype(np.int32)], True, colour, 1, cv2.LINE_AA)
    tile = np.full((TILE[1] + 30, TILE[0], 3), 40, np.uint8)
    tile[30:] = big
    e0, e1 = v.errors(gid, p0), v.errors(gid, p)
    cv2.putText(tile, f'{gid}: {title}, t={t / 1e9:.1f}s', (4, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, WHITE, 1, cv2.LINE_AA)
    cv2.putText(tile, f'it000 {e0[0]:.2f}m/{e0[1]:.0f}deg  round 2 {e1[0]:.2f}m/{e1[1]:.0f}deg', (4, 26),
                cv2.FONT_HERSHEY_SIMPLEX, 0.38, WHITE, 1, cv2.LINE_AA)
    return tile


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    args = ap.parse_args(argv)
    v = Truth(args.run.resolve(), 'identity')
    result = load(CACHE2, 'abc', 'identity')
    rows = [r for r in judge(v, object_images(v, 'all'), result['estimates']) if r['boxed']]
    lines = []
    for gid in [*PROBLEM, 'back_3']:
        mine = sorted((r for r in rows if r['gid'] == gid), key=lambda r: (r['pos'] - r['pos0'], r['t']))
        if mine:
            lines.append(np.hstack([panel(v, result, mine[0], 'largest gain'),
                                    panel(v, result, mine[-1], 'largest loss')]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT), np.vstack(lines), [cv2.IMWRITE_JPEG_QUALITY, 82])
    print('written', OUT, OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
