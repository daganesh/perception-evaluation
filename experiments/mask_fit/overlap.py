"""Sub-pixel IoU between a projected convex silhouette and a segmented mask over the
valid pixels of one view. Pure geometry.

Pixel (u, v) covers [u - 0.5, u + 0.5] x [v - 0.5, v + 0.5]. Each pixel row is cut once,
in the middle of its overlap with the polygon's height; the row's interval is measured
against cumulative sums, so the value changes continuously with the polygon.
"""
from __future__ import annotations

import numpy as np

import shapes


def clip_to_image(hull: np.ndarray, width: int, height: int) -> np.ndarray:
    """The part of the polygon over the image's pixel area."""
    if len(hull) < 3:
        return np.zeros((0, 2))
    out = shapes.clip_to_rect(hull + 0.5, width + 1, height + 1)
    return out - 0.5 if len(out) >= 3 else np.zeros((0, 2))


def area(poly: np.ndarray) -> float:
    if len(poly) < 3:
        return 0.0
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * abs(float(x @ np.roll(y, -1) - y @ np.roll(x, -1)))


class MaskView:
    """Mask and valid pixels of one view over ``window`` (x0, y0, x1, y1 inclusive)."""

    def __init__(self, mask: np.ndarray, valid: np.ndarray, window, width: int, height: int):
        self.window, self.W, self.H = tuple(window), width, height
        both = mask & valid
        pad = np.zeros((mask.shape[0], 1))
        self.cum_valid = np.hstack([pad, np.cumsum(valid, 1, dtype=float)])
        self.cum_both = np.hstack([pad, np.cumsum(both, 1, dtype=float)])
        self.mask_valid = float(both.sum())

    def _rows(self, poly):
        """(row index in the window, weight, left, right) of the polygon's row intervals."""
        x0, y0, x1, y1 = self.window
        ys = poly[:, 1]
        lo, hi = max(float(ys.min()), y0 - 0.5), min(float(ys.max()), y1 + 0.5)
        if hi <= lo:
            return None
        v = np.arange(int(np.floor(lo + 0.5)), int(np.ceil(hi - 0.5)) + 1)
        v = v[(v >= y0) & (v <= y1)]
        bottom, top = np.maximum(v - 0.5, lo), np.minimum(v + 0.5, hi)
        keep = top > bottom
        v, bottom, top = v[keep], bottom[keep], top[keep]
        mid = 0.5 * (bottom + top)
        a, b = poly, np.roll(poly, -1, 0)
        dy = b[:, 1] - a[:, 1]
        flat = np.abs(dy) < 1e-12
        a, b, dy = a[~flat], b[~flat], dy[~flat]
        f = (mid[:, None] - a[:, 1]) / dy
        x = a[:, 0] + f * (b[:, 0] - a[:, 0])
        spans = (f >= -1e-12) & (f <= 1 + 1e-12)
        left = np.where(spans, x, np.inf).min(1)
        right = np.where(spans, x, -np.inf).max(1)
        keep = right > left
        return v[keep] - y0, (top - bottom)[keep], left[keep], right[keep]

    @staticmethod
    def _lookup(cum, row, x):
        n = cum.shape[1] - 1
        x = np.clip(x, 0.0, n)
        i = np.minimum(x.astype(int), n - 1)
        return cum[row, i] + (x - i) * (cum[row, i + 1] - cum[row, i])

    def counts(self, hull: np.ndarray):
        """(intersection, predicted valid area) of the silhouette ``hull``."""
        poly = clip_to_image(hull, self.W, self.H)
        if len(poly) < 3:
            return 0.0, 0.0
        rows = self._rows(poly)
        inter = pred = in_window = 0.0
        if rows is not None and len(rows[0]):
            row, w, left, right = rows
            x0, _, x1, _ = self.window
            a = np.clip(left - (x0 - 0.5), 0, x1 - x0 + 1)
            b = np.clip(right - (x0 - 0.5), 0, x1 - x0 + 1)
            inter = float(w @ (self._lookup(self.cum_both, row, b) - self._lookup(self.cum_both, row, a)))
            pred = float(w @ (self._lookup(self.cum_valid, row, b) - self._lookup(self.cum_valid, row, a)))
            in_window = float(w @ (b - a))
        # predicted area in the image but outside the window counts in the union
        return inter, pred + max(0.0, area(poly) - in_window)

    def iou(self, hull: np.ndarray) -> float:
        inter, pred = self.counts(hull)
        union = pred + self.mask_valid - inter
        return inter / union if union > 0 else 0.0
