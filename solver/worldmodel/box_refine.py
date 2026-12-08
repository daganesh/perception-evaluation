"""Refine each static detection box from its own image with GrabCut (docs/box-refine-default.md).

Settings section ``box_refine`` (optional; absent or ``enabled: false`` = detection boxes as given).
Each static box is refined independently from the image of the same instant: no tracking, no
other image. The method and its constants are those of the offline experiment
(experiments/box_refine on branch experiment/box-refine, docs/box-refine.md and
docs/box-refine-replay.md), ported unchanged:

* GrabCut on a crop around the box: probably-foreground inside the region of interest (the box
  widened by ``roi_side_rel`` at the sides and top, ``roi_bottom_rel`` below, plus ``roi_px``),
  background in the context band around it;
* the 8-connected component of the mask that overlaps the box most;
* fallbacks: the detection box if that component is under ``min_area_share_of_box`` of the box;
  an edge keeps the detection edge if it is at the image border, if the mask reaches the region
  of interest's limit, or if its midpoint is inside a person box of the same image.

The boxes of one image are refined in ``workers`` threads (OpenCV releases the GIL). Each box's
GrabCut seeds the random generator of its own thread first, so the result does not depend on
``workers``.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path

import numpy as np

KEYS = ('enabled', 'classes', 'roi_side_rel', 'roi_top_rel', 'roi_bottom_rel', 'roi_px', 'context_rel',
        'context_px', 'iterations', 'min_area_share_of_box', 'border_px', 'person_box_margin_px', 'workers')


def _cv2():
    import cv2
    cv2.setNumThreads(1)
    return cv2


def _expand(box, W, H, left, top, right, bottom):
    return (max(0, int(math.floor(box[0] - left))), max(0, int(math.floor(box[1] - top))),
            min(W - 1, int(math.ceil(box[2] + right))), min(H - 1, int(math.ceil(box[3] + bottom))))


def windows(box, W, H, cfg):
    """(region of interest, GrabCut crop), inclusive pixel rectangles."""
    w, h = box[2] - box[0] + 1, box[3] - box[1] + 1
    px = cfg['roi_px']
    roi = _expand(box, W, H, cfg['roi_side_rel'] * w + px, cfg['roi_top_rel'] * h + px,
                  cfg['roi_side_rel'] * w + px, cfg['roi_bottom_rel'] * h + px)
    mx, my = cfg['context_rel'] * w + cfg['context_px'], cfg['context_rel'] * h + cfg['context_px']
    return roi, _expand(roi, W, H, mx, my, mx, my)


def roi_mask(image, box, cfg):
    """(GrabCut foreground inside the region of interest, as a boolean array over it; roi)."""
    cv2 = _cv2()
    H, W = image.shape[:2]
    roi, crop = windows(box, W, H, cfg)
    cx0, cy0, cx1, cy1 = crop
    sub = image[cy0:cy1 + 1, cx0:cx1 + 1]
    mask = np.full(sub.shape[:2], cv2.GC_BGD, np.uint8)
    mask[roi[1] - cy0:roi[3] - cy0 + 1, roi[0] - cx0:roi[2] - cx0 + 1] = cv2.GC_PR_FGD
    if (mask == cv2.GC_BGD).sum() >= 20 and (mask == cv2.GC_PR_FGD).sum() >= 20:
        cv2.setRNGSeed(0)
        cv2.grabCut(sub, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), cfg['iterations'], cv2.GC_INIT_WITH_MASK)
        fg = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)
        return fg[roi[1] - cy0:roi[3] - cy0 + 1, roi[0] - cx0:roi[2] - cx0 + 1], roi
    return np.ones((roi[3] - roi[1] + 1, roi[2] - roi[0] + 1), bool), roi   # no background to learn from


def component(m, box, roi):
    """The 8-connected component of ``m`` (over ``roi``) that overlaps ``box`` most, as (us, vs)
    image coordinates of its pixels, or None."""
    cv2 = _cv2()
    n, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=8)
    if n <= 1:
        return None
    x0, y0 = roi[0], roi[1]
    inbox = lab[max(box[1] - y0, 0):box[3] - y0 + 1, max(box[0] - x0, 0):box[2] - x0 + 1]
    overlap = np.bincount(inbox.ravel(), minlength=n)
    area = np.bincount(lab.ravel(), minlength=n)
    overlap[0] = -1
    best = max(range(1, n), key=lambda k: (overlap[k], area[k]))
    if overlap[best] <= 0:
        return None
    vs, us = np.nonzero(lab == best)
    return us + x0, vs + y0


def _inside(point, box, margin):
    return (box[0] - margin <= point[0] <= box[2] + margin) and (box[1] - margin <= point[1] <= box[3] + margin)


def refine_box(image, box, person_boxes, cfg):
    """The refined inclusive box [x0, y0, x1, y1] (ints) of detection ``box``."""
    H, W = image.shape[:2]
    box = [int(v) for v in box]
    m, roi = roi_mask(image, box, cfg)
    comp = component(m, box, roi)
    box_area = (box[2] - box[0] + 1) * (box[3] - box[1] + 1)
    if comp is None or len(comp[0]) < cfg['min_area_share_of_box'] * box_area:
        return list(box)
    us, vs = comp
    est = [int(us.min()), int(vs.min()), int(us.max()), int(vs.max())]
    b = cfg['border_px']
    at_border = [box[0] <= b, box[1] <= b, box[2] >= W - 1 - b, box[3] >= H - 1 - b]
    limit_inside = [roi[0] > 0, roi[1] > 0, roi[2] < W - 1, roi[3] < H - 1]
    touches = [est[0] <= roi[0], est[1] <= roi[1], est[2] >= roi[2], est[3] >= roi[3]]
    ym, xm = 0.5 * (box[1] + box[3]), 0.5 * (box[0] + box[2])
    mids = [(box[0], ym), (xm, box[1]), (box[2], ym), (xm, box[3])]
    for e in range(4):
        if (at_border[e] or (touches[e] and limit_inside[e])
                or any(_inside(mids[e], p, cfg['person_box_margin_px']) for p in person_boxes)):
            est[e] = box[e]
    return est


class BoxRefiner:
    """Replaces the bbox of every static detection by its refined box, from the image at its instant."""

    def __init__(self, inp, cfg):
        self.cfg = cfg
        self.classes = set(cfg['classes'])
        self.pool = ThreadPoolExecutor(cfg['workers']) if cfg['workers'] > 1 else None
        self.images = {}
        path = Path(inp) / 'recording' / 'images.jsonl'
        if path.exists():
            with open(path) as fh:
                for line in fh:
                    r = json.loads(line)
                    self.images[r['timestamp_ns']] = Path(inp) / r['image']

    def __call__(self, t, detections):
        if not any(d['class'] in self.classes for d in detections) or t not in self.images:
            return detections
        image = _cv2().imread(str(self.images[t]))
        if image is None:
            return detections
        persons = [d['bbox'] for d in detections if d['class'] == 'person']
        idx = [k for k, d in enumerate(detections) if d['class'] in self.classes]

        def one(k):
            return refine_box(image, detections[k]['bbox'], persons, self.cfg)
        boxes = list(self.pool.map(one, idx)) if self.pool is not None else [one(k) for k in idx]
        out = list(detections)
        for k, b in zip(idx, boxes):
            out[k] = {**detections[k], 'bbox': b}
        return out

    def close(self):
        if self.pool is not None:
            self.pool.shutdown()
            self.pool = None


def of(settings, inp):
    """A BoxRefiner for the ``box_refine`` section of ``settings``, or None when it is off."""
    cfg = settings.get('box_refine')
    if not cfg or not cfg['enabled']:
        return None
    return BoxRefiner(inp, cfg)
