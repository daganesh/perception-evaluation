"""Classical segmentation of the object inside a detection box (OpenCV GrabCut).

Uses the image and the box only.
"""
from __future__ import annotations

import math

import cv2
import numpy as np

cv2.setNumThreads(1)


def _expand(box, W, H, left, top, right, bottom):
    return (max(0, int(math.floor(box[0] - left))), max(0, int(math.floor(box[1] - top))),
            min(W - 1, int(math.ceil(box[2] + right))), min(H - 1, int(math.ceil(box[3] + bottom))))


def windows(box, W, H, cfg):
    """(region of interest, GrabCut crop, scoring window), inclusive pixel rectangles."""
    w, h = box[2] - box[0] + 1, box[3] - box[1] + 1
    px = cfg['roi_px']
    roi = _expand(box, W, H, cfg['roi_side_rel'] * w + px, cfg['roi_top_rel'] * h + px,
                  cfg['roi_side_rel'] * w + px, cfg['roi_bottom_rel'] * h + px)
    mx, my = cfg['context_rel'] * w + cfg['context_px'], cfg['context_rel'] * h + cfg['context_px']
    crop = _expand(roi, W, H, mx, my, mx, my)
    sx, sy = cfg['window_rel'] * w + cfg['window_px'], cfg['window_rel'] * h + cfg['window_px']
    window = _expand(roi, W, H, sx, sy, sx, sy)
    return roi, crop, window


def segment(image: np.ndarray, box, cfg):
    """(mask over the scoring window, window). Foreground only inside the region of interest."""
    H, W = image.shape[:2]
    roi, crop, window = windows(box, W, H, cfg)
    cx0, cy0, cx1, cy1 = crop
    sub = image[cy0:cy1 + 1, cx0:cx1 + 1]
    mask = np.full(sub.shape[:2], cv2.GC_BGD, np.uint8)
    mask[roi[1] - cy0:roi[3] - cy0 + 1, roi[0] - cx0:roi[2] - cx0 + 1] = cv2.GC_PR_FGD
    full = np.zeros((H, W), bool)
    if (mask == cv2.GC_BGD).sum() >= 20 and (mask == cv2.GC_PR_FGD).sum() >= 20:
        cv2.setRNGSeed(0)
        cv2.grabCut(sub, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), cfg['iterations'], cv2.GC_INIT_WITH_MASK)
        full[cy0:cy1 + 1, cx0:cx1 + 1] = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)
    else:                                   # no background to learn from: the whole region
        full[roi[1]:roi[3] + 1, roi[0]:roi[2] + 1] = True
    return full[window[1]:window[3] + 1, window[0]:window[2] + 1], window
