#!/usr/bin/env python3
"""Evidence images: mask, proxy, don't-care and both candidates on chosen boxes.

    overlays.py RUN_DIR --variant identity --out DIR --pick GID:IMAGE_INDEX [...]
    overlays.py RUN_DIR --variant identity --out DIR --segmentation GID:IMAGE_INDEX [...]

IMAGE_INDEX: position among the object's boxes (0-based).
"""
from __future__ import annotations

import argparse
from pathlib import Path
import pickle

import cv2
import numpy as np

import shapes
from common import CACHE, Variant, true_params, yaw_error
from evaluate import right_side
from worldmodel.geometry import ring_of

GREEN, RED, YELLOW, CYAN, MAGENTA, WHITE = (60, 220, 60), (40, 40, 235), (0, 230, 255), (255, 255, 0), (255, 0, 255), (255, 255, 255)


def tile(variant, gid, rec, views, index: int, candidates: bool, scale_to: int = 360):
    keys = list(rec['obs'])
    key = keys[min(index, len(keys) - 1)]
    view = views[gid][key]
    # the fit made when this box arrived
    fit = next(f for f in rec['fits'] if key in f['keys'] and f['t'] >= key[0])
    x0, y0, x1, y1 = view['window']
    img = cv2.imread(str(variant.images[key[0]]))[y0:y1 + 1, x0:x1 + 1].copy()
    z = max(1.0, scale_to / max(img.shape[:2]))
    big = cv2.resize(img, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)

    def up(mask):
        return cv2.resize(mask.astype(np.uint8), (big.shape[1], big.shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool)

    def tint(mask, colour, a=0.4):
        m = up(mask)
        big[m] = (big[m] * (1 - a) + np.array(colour) * a).astype(np.uint8)

    def outline(mask, colour):
        c, _ = cv2.findContours(up(mask).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(big, c, -1, colour, 1)

    tint(view['mask'], GREEN)
    if candidates:
        tint(view['dc_causal'], MAGENTA, 0.3)
        true_yaw = variant.truth[gid]['yaw']
        right = right_side(fit, true_yaw)
        for side in ('keep', 'turn'):
            ring, h = ring_of(rec['cls'], fit[side]['p'])
            hull = shapes.silhouette(variant.cam, view['Rcw'], view['tcw'], ring, h)
            pts = np.rint((hull - (x0, y0)) * z).astype(np.int32)
            cv2.polylines(big, [pts], True, CYAN if side == right else RED, 1, cv2.LINE_AA)
    else:
        outline(view['proxy'], YELLOW)
    b = view['box']
    cv2.rectangle(big, (int((b[0] - x0) * z), int((b[1] - y0) * z)), (int((b[2] - x0 + 1) * z), int((b[3] - y0 + 1) * z)), WHITE, 1)
    canvas = np.zeros((scale_to + 20, scale_to, 3), np.uint8)
    big = big[:scale_to, :scale_to]
    canvas[20:20 + big.shape[0], :big.shape[1]] = big
    label = f'{gid} {key[0] / 1e9:.1f}s' + ('' if candidates else f' IoU {view["proxy_iou"]:.2f}')
    cv2.putText(canvas, label, (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, WHITE, 1, cv2.LINE_AA)
    return canvas


def sheet(tiles, columns=4):
    while len(tiles) % columns:
        tiles.append(np.zeros_like(tiles[0]))
    return np.vstack([np.hstack(tiles[i:i + columns]) for i in range(0, len(tiles), columns)])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('run', type=Path)
    ap.add_argument('--variant', default='identity')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--pick', nargs='+', default=[])
    ap.add_argument('--segmentation', nargs='+', default=[])
    ap.add_argument('--columns', type=int, default=4)
    args = ap.parse_args(argv)
    variant = Variant(args.run.resolve(), args.variant)
    with open(CACHE / f'{args.variant}.pkl', 'rb') as fh:
        cache = pickle.load(fh)
    with open(CACHE / f'{args.variant}.views.pkl', 'rb') as fh:
        views = pickle.load(fh)
    picks = args.pick or args.segmentation
    tiles = []
    for item in picks:
        gid, index = item.split(':')
        tiles.append(tile(variant, gid, cache['objects'][gid], views, int(index), bool(args.pick)))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(args.out), sheet(tiles, args.columns))


if __name__ == '__main__':
    main()
