#!/usr/bin/env python3
"""Refine every static-class detection box on the 30 snapshot images.

    python experiments/box_refine/run.py [--no-sam] [--out experiments/box_refine/cache]

Writes ``refined.json`` (boxes, fallbacks, corners, single-view yaw, run time per method)
and ``masks.npz`` (the kept mask component per box and method, for overlays). Reads the
session's input only; no ground truth.
"""
from __future__ import annotations

import argparse
import json
import time

import cv2
import numpy as np

from common import CACHE, PARAMS, Inputs
import refine

MASK_METHODS = ('grabcut', 'sam', 'sam_roi')


def _jsonable(c):
    if c is None:
        return None
    return {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in c.items()}


def run(inputs: Inputs, use_sam: bool = True, progress: bool = True):
    sam = refine.Sam() if use_sam else None
    records, masks = [], {}
    for t in inputs.times:
        image = cv2.imread(str(inputs.images[t]))
        H, W = image.shape[:2]
        persons = inputs.person_boxes(t)
        items = [(i, d) for tt, i, d in inputs.boxes() if tt == t]
        sam_out, sam_time = {}, 0.0
        if sam is not None and items:
            prompts = [d['bbox'] for _, d in items] + [list(refine.roi_of(d['bbox'], W, H)) for _, d in items]
            t0 = time.perf_counter()
            ms = sam.masks(image, prompts)
            sam_time = (time.perf_counter() - t0) / len(items)
            for k, (i, _) in enumerate(items):
                sam_out[('sam', i)] = ms[k]
                sam_out[('sam_roi', i)] = ms[k + len(items)]
        for i, d in items:
            box = [int(v) for v in d['bbox']]
            rec = {'t': t, 'index': i, 'class': d['class'], 'confidence': d['confidence'], 'det': box,
                   'pose': list(inputs.poses.at(t)), 'methods': {}}
            for m in MASK_METHODS:
                if m == 'grabcut':
                    t0 = time.perf_counter()
                    mask = refine.grabcut_mask(image, box)
                    dt = time.perf_counter() - t0
                elif sam is None:
                    continue
                else:
                    mask, dt = sam_out[(m, i)], sam_time
                est, reasons, comp = refine.refine_box(mask, box, persons)
                entry = {'box': est, 'fallback': reasons, 'seconds': dt, 'mask_px': int(comp.sum())}
                masks[f'{t}_{i}_{m}'] = np.packbits(comp)
                if d['class'] in PARAMS['box_classes'] and m in ('grabcut', 'sam') and comp.any():
                    c = refine.corners(comp, image, inputs.cam, inputs.poses.at(t))
                    centry = None
                    if c is not None:
                        yaw, axis = refine.single_view_yaw(c, inputs.cam, inputs.poses.at(t))
                        centry = _jsonable(c)
                        centry.update(box=refine.poly_box(c), yaw=yaw, axis=axis,
                                      quads=[[list(map(float, p)) for p in q] for q in refine.face_quads(c)])
                    rec['methods'][f'corners_{m}'] = centry
                rec['methods'][m] = entry
            records.append(rec)
        if progress:
            print(f'{t}: {len(items)} boxes', flush=True)
    return records, masks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-sam', action='store_true')
    ap.add_argument('--out', default=str(CACHE))
    a = ap.parse_args()
    from pathlib import Path
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    inputs = Inputs()
    records, masks = run(inputs, use_sam=not a.no_sam)
    (out / 'refined.json').write_text(json.dumps({'shape': [inputs.cam.H, inputs.cam.W], 'records': records}))
    np.savez_compressed(out / 'masks.npz', **masks)
    print(f'{len(records)} boxes -> {out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
