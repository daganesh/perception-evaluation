"""Seam ``observation_model``: how much a detection box says about a static object.

A strategy provides
  * ``flags(box, others) -> [bool] * 4``: which edges (xmin, ymin, xmax, ymax) may
    be cut short by a nearer object, and so enter the fit one-sided;
  * ``sigmas(boxes, flags, confidences) -> (N, 4)``: the noise scale of each edge
    of each stored box, in pixels; the residual is divided by it.
"""
import numpy as np

from .seams import register


def occlusion_flags(box, others, cfg):
    """Which of the four edges (xmin, ymin, xmax, ymax) of `box` may be cut short by a
    nearer object. `others`: boxes of everything else in the image. Nearer = lower
    bottom edge (flat floor). A side edge is hidden only if the other box covers most
    of its height, the bottom or top edge only if it covers most of the width."""
    flags = [False] * 4
    w, h = box[2] - box[0] + 1, box[3] - box[1] + 1
    mx = cfg['occ_margin_px'] + cfg['occ_margin_rel'] * w
    my = cfg['occ_margin_px'] + cfg['occ_margin_rel'] * h
    for o in others:
        if o[3] <= box[3] + 1:
            continue
        oy = max(0, min(box[3], o[3]) - max(box[1], o[1]) + 1) / h
        ox = max(0, min(box[2], o[2]) - max(box[0], o[0]) + 1) / w
        if oy >= cfg['occ_frac_side']:
            if o[0] - mx <= box[0] <= o[2] + mx:
                flags[0] = True
            if o[0] - mx <= box[2] <= o[2] + mx:
                flags[2] = True
        if ox >= cfg['occ_frac']:
            if o[1] - my <= box[3] <= o[3] + my:
                flags[3] = True
            if o[1] - my <= box[1] <= o[3] + my:
                flags[1] = True
    return flags


def occluder_box(det):
    """The part of a detection box that hides what is behind it. A person's box is
    mostly air (arms out): keep the body column."""
    b = np.array(det['bbox'], float)
    if det['class'] == 'person':
        c, w = 0.5 * (b[0] + b[2]), b[2] - b[0] + 1
        b = np.array([c - 0.15 * w, b[1], c + 0.15 * w, b[3]])
    return b


@register('observation_model', 'baseline')
class BaselineObservationModel:
    """Edge noise: a pixel floor plus a share of the box size; confidence unused."""

    def __init__(self, cfg, params):
        self.cfg, self.params = cfg, params

    def flags(self, box, others):
        return occlusion_flags(box, others, self.cfg)

    def sigmas(self, boxes, flags, confidences):
        cfg = self.cfg
        bw = boxes[:, 2] - boxes[:, 0] + 1
        bh = boxes[:, 3] - boxes[:, 1] + 1
        sx = np.hypot(cfg['px_sigma'], cfg['rel_sigma'] * bw)
        sy = np.hypot(cfg['px_sigma'], cfg['rel_sigma'] * bh)
        return np.stack([sx, sy, sx, sy], 1)
