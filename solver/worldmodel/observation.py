"""Seam ``observation_model``: how much a detection box says about a static object.

A strategy provides
  * ``flags(box, others) -> [bool] * 4``: which edges (xmin, ymin, xmax, ymax) may
    be cut short by a nearer object, and so enter the fit one-sided;
  * ``sigmas(boxes, flags, confidences, cam) -> (N, 4)``: the noise scale of each
    edge of each stored box, in pixels; the residual is divided by it;
  * ``shrink() -> [float] * 4``: the detector model applied to every predicted box,
    in the fit and in association (shares of the box size each edge is reported
    inside the silhouette);
  * ``update(model) -> dict or None``: called at the end of every step with the
    world model, for strategies that learn from the tracks so far. It must use
    nothing newer than that step. What it returns is only written to the trace.
"""
import numpy as np

from .geometry import ring_of
from .seams import register

BORDER_PX = 3       # a box with an edge this near the image border counts as cut by it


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

    def shrink(self):
        return self.cfg['shrink']

    def update(self, model):
        return None

    def sigmas(self, boxes, flags, confidences, cam):
        cfg = self.cfg
        bw = boxes[:, 2] - boxes[:, 0] + 1
        bh = boxes[:, 3] - boxes[:, 1] + 1
        sx = np.hypot(cfg['px_sigma'], cfg['rel_sigma'] * bw)
        sy = np.hypot(cfg['px_sigma'], cfg['rel_sigma'] * bh)
        return np.stack([sx, sy, sx, sy], 1)


def near_border(boxes, cam, px):
    """Which boxes (N, 4) have an edge within ``px`` pixels of the image border."""
    return ((boxes[:, 0] <= px) | (boxes[:, 1] <= px)
            | (boxes[:, 2] >= cam.W - 1 - px) | (boxes[:, 3] >= cam.H - 1 - px))


@register('observation_model', 'view_quality')
class ViewQualityObservationModel(BaselineObservationModel):
    """The baseline's edge noise, larger for views that say less than they seem to:
    every edge of a box within ``cut_px`` of the image border times ``cut_scale``, of a
    box under ``small_px`` pixels high times ``small_scale`` (both: the product).
    """

    def sigmas(self, boxes, flags, confidences, cam):
        p = self.params
        sig = super().sigmas(boxes, flags, confidences, cam)
        height = boxes[:, 3] - boxes[:, 1] + 1
        scale = np.where(near_border(boxes, cam, p['cut_px']), p['cut_scale'], 1.0)
        scale = scale * np.where(height < p['small_px'], p['small_scale'], 1.0)
        return sig * scale[:, None]


@register('observation_model', 'online_shortfall')
class OnlineShortfallObservationModel(BaselineObservationModel):
    """The baseline's edge noise; the bottom-edge shortfall estimated while running.

    After every step, over the stored boxes of every confirmed static track: a box is
    *clean* if no edge of it was flagged as possibly hidden, no edge is within
    ``BORDER_PX`` of the image border, and the track's current prism projects inside
    the image at the top and bottom. Its shortfall is (bottom of the projected
    silhouette - bottom of the box) / (height of the projected silhouette). With at
    least ``min_boxes`` clean boxes on at least ``min_tracks`` tracks, the shortfall
    used from the next step on is the median over all clean boxes (n of them),
    shrunk to the configured ``shrink[3]`` as if ``prior_boxes`` boxes had said
    that: (n * median + prior_boxes * shrink[3]) / (n + prior_boxes). Otherwise it
    is the configured value. Nothing is kept between steps but that number.
    """

    def __init__(self, cfg, params):
        super().__init__(cfg, params)
        self.bottom = cfg['shrink'][3]

    def shrink(self):
        return [*self.cfg['shrink'][:3], self.bottom]

    def residuals(self, track):
        """The shortfall seen by each clean box of ``track`` under its current prism."""
        cam = track.cam
        boxes = np.array([o[1] for o in track.obs])
        flags = np.array([o[2] for o in track.obs])
        poses = np.array([o[0] for o in track.obs])
        clean = ~flags.any(1) & ~near_border(boxes, cam, BORDER_PX)
        if not clean.any():
            return np.zeros(0)
        ring, h = ring_of(track.cls, track.p)
        Rcw, tcw = cam.cam_from_world(poses[clean])
        full = cam.project_prism(Rcw, tcw, ring, h, [*self.cfg['shrink'][:3], 0.0])
        with np.errstate(invalid='ignore'):
            inside = (full[:, 1] > 0) & (full[:, 3] < cam.H - 1) & (full[:, 3] > full[:, 1])
        full, found = full[inside], boxes[clean][inside]
        return (full[:, 3] - found[:, 3]) / (full[:, 3] - full[:, 1])

    def update(self, model):
        p = self.params
        seen = [r for r in (self.residuals(k) for k in model.tracks if k.cls != 'person' and k.confirmed)
                if len(r)]
        n = sum(len(r) for r in seen)
        prior = self.cfg['shrink'][3]
        median = None
        if n >= p['min_boxes'] and len(seen) >= p['min_tracks']:
            median = float(np.median(np.concatenate(seen)))
            self.bottom = (n * median + p['prior_boxes'] * prior) / (n + p['prior_boxes'])
        else:
            self.bottom = prior
        return {'bottom_shortfall': round(self.bottom, 4), 'clean_boxes': n, 'tracks': len(seen),
                'median': None if median is None else round(median, 4)}
