#!/usr/bin/env python3
"""Overlays of the best and worst clean boxes per method (ANALYSIS ONLY: draws ground truth).

    python experiments/box_refine/overlays.py [--cache experiments/box_refine/cache]
        [--out docs/evidence/images]

Detection white, visible truth box yellow, true silhouette orange, mask green, refined box
cyan, corners and face quadrilaterals magenta. Selection pre-declared in docs/box-refine.md 1.6.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from common import CACHE, PARAMS, REPO, Inputs
import analyse
import truth as T

WHITE, YELLOW, ORANGE, GREEN, CYAN, MAGENTA = (255, 255, 255), (0, 230, 255), (0, 140, 255), (60, 220, 60), \
    (255, 255, 0), (255, 0, 255)
TILE = 300


def tile(inputs, masks, shape, row, m: str, label: str) -> np.ndarray:
    rec = row['rec']
    img = cv2.imread(str(inputs.images[rec['t']]))
    H, W = shape
    base = m.replace('corners_', '')
    key = f"{rec['t']}_{rec['index']}_{base}"
    mask = np.unpackbits(masks[key])[:H * W].reshape(H, W).astype(bool) if key in masks else np.zeros((H, W), bool)
    d = rec['det']
    w, h = d[2] - d[0] + 1, d[3] - d[1] + 1
    pad = int(0.35 * max(w, h)) + 8
    x0, y0 = max(0, d[0] - pad), max(0, d[1] - pad)
    x1, y1 = min(W - 1, d[2] + pad), min(H - 1, d[3] + pad)
    z = TILE / max(x1 - x0 + 1, y1 - y0 + 1)
    crop = img[y0:y1 + 1, x0:x1 + 1].copy()
    big = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
    mk = cv2.resize(mask[y0:y1 + 1, x0:x1 + 1].astype(np.uint8), (big.shape[1], big.shape[0]),
                    interpolation=cv2.INTER_NEAREST).astype(bool)
    big[mk] = (0.6 * big[mk] + 0.4 * np.array(GREEN)).astype(np.uint8)

    def P(u, v):
        return int(round((u - x0 + 0.5) * z)), int(round((v - y0 + 0.5) * z))

    def rect(b, col, th=1):
        cv2.rectangle(big, P(b[0] - 0.5, b[1] - 0.5), P(b[2] + 0.5, b[3] + 0.5), col, th)
    hull = np.array([P(u, v) for u, v in row['hull']], np.int32)
    cv2.polylines(big, [hull], True, ORANGE, 1, cv2.LINE_AA)
    vis = row['vis']
    cv2.rectangle(big, P(vis[0], vis[1]), P(vis[2], vis[3]), YELLOW, 1)
    rect(d, WHITE)
    rect(analyse.method_box(rec, m), CYAN)
    c = rec['methods'].get(m) if m.startswith('corners_') else None
    if c:
        for q in c['quads']:
            cv2.polylines(big, [np.array([P(*p) for p in q], np.int32)], True, MAGENTA, 1, cv2.LINE_AA)
        for n in ('B_left', 'B_front', 'B_right', 'T_left', 'T_front', 'T_right'):
            if n in c:
                cv2.circle(big, P(*c[n]), 3, MAGENTA, -1)
    out = np.full((TILE + 34, TILE, 3), 30, np.uint8)
    out[:big.shape[0], :big.shape[1]] = big[:TILE, :TILE]
    cv2.putText(out, label, (4, TILE + 13), cv2.FONT_HERSHEY_SIMPLEX, 0.38, WHITE, 1, cv2.LINE_AA)
    e = ' '.join(f'{v:+.0f}' for v in row['err'][m])
    ed = ' '.join(f'{v:+.0f}' for v in row['err']['det'])
    cv2.putText(out, f'{m} {e} | det {ed}', (4, TILE + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.36, WHITE, 1, cv2.LINE_AA)
    return out


def grid(tiles: list, cols: int = 4) -> np.ndarray:
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    blank = np.zeros_like(tiles[0])
    return np.vstack([np.hstack(r + [blank] * (cols - len(r))) for r in rows])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=str(CACHE))
    ap.add_argument('--out', default=str(REPO / 'docs' / 'evidence' / 'images'))
    a = ap.parse_args()
    data = json.loads((Path(a.cache) / 'refined.json').read_text())
    masks = dict(np.load(Path(a.cache) / 'masks.npz'))
    inputs = Inputs()
    rows, _ = analyse.score_records(data['records'], inputs, T.Truth(inputs))
    clean = [r for r in rows if r['clean']]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    O = PARAMS['overlays']
    for m in ('grabcut', 'sam'):
        sel = [r for r in clean if m in r['err']]
        delta = sorted(sel, key=lambda r: sum(map(abs, r['err'][m])) - sum(map(abs, r['err']['det'])))
        picks = [(r, 'best') for r in delta[:O['best']]] + [(r, 'worst') for r in delta[::-1][:O['worst']]]
        tiles = [tile(inputs, masks, data['shape'], r, m,
                      f"{tag}: {r['gid']} t={r['rec']['t'] / 1e9:.1f}s "
                      f"d|e|={sum(map(abs, r['err'][m])) - sum(map(abs, r['err']['det'])):+.0f}px")
                 for r, tag in picks]
        cv2.imwrite(str(out / f'box_refine_{m}_best_worst.png'), grid(tiles))
    cs = analyse.corner_stats(rows, 'corners_sam')['_per_box']
    cs.sort(key=lambda x: x[0])
    picks = [(r, 'best', e) for e, r in cs[:O['corner_best']]] + [(r, 'worst', e) for e, r in cs[::-1][:O['corner_worst']]]
    tiles = [tile(inputs, masks, data['shape'], r, 'corners_sam',
                  f"{tag}: {r['gid']} t={r['rec']['t'] / 1e9:.1f}s corner err {e:.1f}px") for r, tag, e in picks]
    cv2.imwrite(str(out / 'box_refine_corners_sam_best_worst.png'), grid(tiles))
    print('written to', out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
