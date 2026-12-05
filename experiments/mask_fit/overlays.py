#!/usr/bin/env python3
"""EVALUATION ONLY (draws ground truth): a few overlay images of the main configuration.

    overlays.py RUN_DIR

Writes docs/evidence/images/maskfit_*.png from cache/comb_proj__identity.pkl. The views
shown are picked after the results were known, by the rules in the captions.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import pickle

import cv2
import numpy as np

from common import CACHE, REPO
import shapes
from analyse import PROBLEM, Truth, unpack, view_rows
from worldmodel.geometry import ring_of

OUT = REPO / 'docs' / 'evidence' / 'images'
YELLOW, RED, CYAN, GREEN, MAGENTA, WHITE = ((0, 230, 255), (0, 0, 255), (255, 220, 0), (0, 200, 0),
                                            (255, 0, 255), (255, 255, 255))
TILE = (360, 270)


def panel(v: Truth, result: dict, row: dict, bits: str, title: str) -> np.ndarray:
    key = next(k for k in result['views'] if k[0] == row['tid'] and k[1][0] == row['t'])
    w = result['views'][key]
    window = w['window']
    image = cv2.imread(str(v.images[row['t']]))
    sub = image[window[1]:window[3] + 1, window[0]:window[2] + 1].copy()
    shape = w['shape']
    for name, colour in ((bits, GREEN), ('occluded', MAGENTA)):
        m = unpack(w[name], shape)
        sub[m] = (0.65 * sub[m] + 0.35 * np.array(colour)).astype(np.uint8)
    scale = min(TILE[0] / shape[1], TILE[1] / shape[0])
    big = cv2.resize(sub, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    Rcw, tcw = v.cam.cam_from_world(w['pose'])
    cls = v.truth[row['gid']]['class']
    record = next(r for r in result['records'] if r['tid'] == row['tid'] and r['t'] == row['t'])

    def outline(p, colour, ring_h=None):
        ring, h = ring_h or ring_of(cls, p)
        hull = shapes.silhouette(v.cam, Rcw[0], tcw[0], ring, h)
        if len(hull) >= 3:
            q = (hull - (window[0], window[1]) + 0.5) * scale
            cv2.polylines(big, [np.rint(q).astype(np.int32)], True, colour, 1, cv2.LINE_AA)

    outline(None, YELLOW, v.true_ring(row['gid']))
    outline(record['p_now'], RED)
    outline(record['p'], CYAN)
    box = (np.array(w['box'], float) - (window[0], window[1], window[0] - 1, window[1] - 1)) * scale
    cv2.rectangle(big, (int(box[0]), int(box[1])), (int(box[2]), int(box[3])), WHITE, 1)
    tile = np.full((TILE[1] + 34, TILE[0], 3), 40, np.uint8)
    tile[34:34 + big.shape[0], :big.shape[1]] = big[:TILE[1], :TILE[0]]
    e0, e1 = v.errors(row['gid'], record['p_now']), v.errors(row['gid'], record['p'])
    cv2.putText(tile, title, (4, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, WHITE, 1, cv2.LINE_AA)
    cv2.putText(tile, f'{row["gid"]} t={row["t"] / 1e9:.1f}s it000 {e0[0]:.2f}m/{e0[1]:.0f}deg '
                      f'method {e1[0]:.2f}m/{e1[1]:.0f}deg', (4, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.36, WHITE, 1,
                cv2.LINE_AA)
    return tile


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    args = ap.parse_args(argv)
    v = Truth(args.run.resolve(), 'identity')
    with open(CACHE / 'comb_proj__identity.pkl', 'rb') as fh:
        result = pickle.load(fh)
    rows = view_rows(v, result)
    OUT.mkdir(parents=True, exist_ok=True)
    # segmentation: where the two starts differ most, either way
    projected = sorted((r for r in rows if r['init'] == 'projected'), key=lambda r: r['iou_used'] - r['iou_box'])
    tiles = []
    for label, picks in (('projected start worse', projected[:12]), ('projected start better', projected[::-1][:12])):
        chosen, seen = [], set()
        for r in picks:
            if r['gid'] not in seen and len(chosen) < 3:
                chosen.append(r)
                seen.add(r['gid'])
        line = []
        for r in chosen:
            line.append(np.hstack([panel(v, result, r, 'box_mask', f'{label}: box start (IoU {r["iou_box"]:.2f})'),
                                   panel(v, result, r, 'mask', f'projected start (IoU {r["iou_used"]:.2f}), '
                                                               f'previous {r["prev"]}')]))
        while len(line) < 3:
            line.append(np.zeros_like(line[0]))
        tiles.append(np.vstack(line))
    cv2.imwrite(str(OUT / 'maskfit_segmentation_starts.png'), np.vstack(tiles))
    # fits: per problem object the boxed view where the method moved the position error most
    fits = []
    for gid in PROBLEM:
        mine = [r for r in rows if r['gid'] == gid]
        if not mine:
            continue

        def change(r):
            rec = next(x for x in result['records'] if x['tid'] == r['tid'] and x['t'] == r['t'])
            return v.errors(gid, rec['p'])[0] - v.errors(gid, rec['p_now'])[0]
        ranked = sorted(mine, key=change)
        fits.append(np.hstack([panel(v, result, ranked[0], 'mask', 'largest position gain over it000'),
                               panel(v, result, ranked[-1], 'mask', 'largest position loss')]))
    cv2.imwrite(str(OUT / 'maskfit_fits.png'), np.vstack(fits))
    print('written', OUT / 'maskfit_segmentation_starts.png', OUT / 'maskfit_fits.png')


if __name__ == '__main__':
    main()
