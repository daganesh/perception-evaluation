"""GrabCut segmentation of one detection, started from the box alone or from the
method's own previous estimate projected into the view. Uses image, box and estimate.
"""
from __future__ import annotations

import math

import cv2
import numpy as np

import shapes
from segment import windows

cv2.setNumThreads(1)


def _kernel(r: int):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def dilate(mask: np.ndarray, r: int) -> np.ndarray:
    if r <= 0 or not mask.any():
        return mask
    return cv2.dilate(mask.astype(np.uint8), _kernel(r)).astype(bool)


def erode(mask: np.ndarray, r: int) -> np.ndarray:
    if r <= 0 or not mask.any():
        return mask
    return cv2.erode(mask.astype(np.uint8), _kernel(r)).astype(bool)


def box_rect(box, window) -> np.ndarray:
    """The detection box as a mask over ``window``."""
    x0, y0, x1, y1 = window
    out = np.zeros((y1 - y0 + 1, x1 - x0 + 1), bool)
    out[max(0, int(box[1]) - y0):int(box[3]) - y0 + 1, max(0, int(box[0]) - x0):int(box[2]) - x0 + 1] = True
    return out


def bbox_iou(a, b) -> float:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union


def projected_seed(silhouette: np.ndarray, occluded: np.ndarray, roi_mask: np.ndarray, box, window, cfg):
    """(core, band) masks over the window from the projected silhouette of the previous
    estimate, or (None, reason) if the projection is poor."""
    inside = silhouette & roi_mask
    visible = inside & ~occluded
    n = int(visible.sum())
    if n < cfg['poor_min_visible_px']:
        return None, 'few_visible_pixels'
    vs, us = np.nonzero(visible)
    bb = (us.min() + window[0], vs.min() + window[1], us.max() + window[0], vs.max() + window[1])
    if bbox_iou(bb, box) < cfg['poor_min_boxiou']:
        return None, 'box_disagrees'
    radius = math.sqrt(n / math.pi)
    r_core = max(cfg['core_erode_min_px'], int(round(cfg['core_erode_rel'] * radius)))
    r_band = int(round(cfg['band_dilate_rel'] * radius)) + cfg['band_dilate_px']
    core = erode(silhouette, r_core) & roi_mask & ~occluded
    if core.sum() < cfg['min_core_px']:
        core = np.zeros_like(core)
    band = dilate(silhouette, r_band) & roi_mask & ~occluded & ~core
    return (core, band), None


def segment(image: np.ndarray, box, cfg, seed=None):
    """(mask over the scoring window, window). ``seed``: None (box initialisation) or
    (core, band) over the window. Foreground only inside the region of interest."""
    H, W = image.shape[:2]
    roi, crop, window = windows(box, W, H, cfg)
    cx0, cy0, cx1, cy1 = crop
    sub = image[cy0:cy1 + 1, cx0:cx1 + 1]
    mask = np.full(sub.shape[:2], cv2.GC_BGD, np.uint8)
    roi_slice = (slice(roi[1] - cy0, roi[3] - cy0 + 1), slice(roi[0] - cx0, roi[2] - cx0 + 1))
    if seed is None:
        mask[roi_slice] = cv2.GC_PR_FGD
    else:
        mask[roi_slice] = cv2.GC_PR_BGD
        # the scoring window lies inside the crop (context >= window margin)
        view = mask[window[1] - cy0:window[3] - cy0 + 1, window[0] - cx0:window[2] - cx0 + 1]
        core, band = seed
        view[band] = cv2.GC_PR_FGD
        view[core] = cv2.GC_FGD
    full = np.zeros((H, W), bool)
    fg = int(((mask == cv2.GC_PR_FGD) | (mask == cv2.GC_FGD)).sum())
    if fg >= 20 and mask.size - fg >= 20:
        cv2.setRNGSeed(0)
        cv2.grabCut(sub, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), cfg['iterations'], cv2.GC_INIT_WITH_MASK)
        full[cy0:cy1 + 1, cx0:cx1 + 1] = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)
    else:                                   # nothing to learn from: the whole region
        full[roi[1]:roi[3] + 1, roi[0]:roi[2] + 1] = True
    return full[window[1]:window[3] + 1, window[0]:window[2] + 1], window


def roi_mask(box, width, height, cfg):
    roi, _, window = windows(box, width, height, cfg)
    return box_rect(roi, window), window


def silhouette_mask(cam, Rcw, tcw, ring, h, window) -> np.ndarray:
    return shapes.fill(shapes.silhouette(cam, Rcw, tcw, ring, h), window)
