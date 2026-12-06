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
    nothing newer than that step. What it returns is only written to the trace;
  * ``occlusion(model, track, pose, box) -> object or None``: called when a box is
    about to be stored with ``track``, before the fit that first uses it; what it
    returns stays with that box (``Observation.occlusion``);
  * ``replacement(obs, Rcw, tcw, shrink, cam) -> (two_sided (N, 4), predict) or None``:
    for the fit of the stored boxes ``obs``: the edges that are compared two-sided
    whatever their flags, and ``predict(ring, h, pred) -> pred`` that replaces the
    predicted box edges there.
"""
import numpy as np

from .geometry import footprint, ring_of
from .occlusion import Occluders, Stack, footprint_distance, silhouette, visible_boxes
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

    def occlusion(self, model, track, pose, box):
        return None

    def replacement(self, obs, Rcw, tcw, shrink, cam):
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


class BoxOcclusion:
    """What ``predicted_occlusion`` stores with a box: the occluders' silhouettes, the
    edges they moved at that time, and which tracks they were."""

    def __init__(self, occluders, moved, ids):
        self.occluders, self.moved, self.ids = occluders, moved, ids


@register('observation_model', 'predicted_occlusion')
class PredictedOcclusionObservationModel(BaselineObservationModel):
    """The baseline, with occlusion predicted from the world model itself.

    When a box is stored: the confirmed tracks whose estimated footprint is nearer to
    the camera (on the floor) than the target's estimate of that time are projected as
    convex silhouettes, a person as a cylinder of ``person_diameter_m`` by
    ``person_height_m`` at the track's position. An edge of the target's predicted box
    that taking those silhouettes away moves by more than ``moved_edge_px`` is from
    then on compared two-sided with the box around what is left of the target's
    silhouette in the image (bottom shortfall applied to that box). All other edges,
    those flagged from detection boxes included, are treated as by the baseline. The
    silhouettes and the moved edges are fixed per box. If nothing of the target would
    be left, or nothing of it is in the image, no edge counts as moved.
    """

    def __init__(self, cfg, params):
        super().__init__(cfg, params)
        self.stored = []      # [track id, moved edges, occluder ids] of this step, for the trace

    def occluders(self, model, track, cam_xy):
        """(id, ring, height) of the confirmed tracks nearer to the camera than ``track``."""
        p = self.params
        limit = footprint_distance(ring_of(track.cls, track.p)[0], cam_xy)
        out = []
        for k in model.tracks:
            if k is track or not k.confirmed:
                continue
            if k.cls == 'person':
                ring, h = k.x[:2] + p['person_diameter_m'] * footprint('drum'), p['person_height_m']
            else:
                ring, h = ring_of(k.cls, k.p)
            if footprint_distance(ring, cam_xy) < limit and (k.cls != 'person' or self.person_occludes(track, k)):
                out.append((k.id, ring, h))
        return out

    def person_occludes(self, track, person):
        """Whether a confirmed person track nearer than ``track`` counts as an occluder:
        here always, however long ago the person was last boxed."""
        return True

    def more_silhouettes(self, model, ids, Rcw, tcw):
        """Further convex silhouettes of the occluding tracks ``ids`` (one camera pose),
        besides one prism each: here none."""
        return []

    def occlusion(self, model, track, pose, box):
        cam = model.cam
        near = self.occluders(model, track, np.array(cam.cam_xy(pose)))
        if not near:
            return None
        Rcw, tcw = cam.cam_from_world(pose)
        hulls = [silhouette(cam, Rcw[0], tcw[0], ring, h) for _, ring, h in near]
        hulls += self.more_silhouettes(model, [i for i, _, _ in near], Rcw[0], tcw[0])
        occluders = Occluders(hulls, cam.W, cam.H)
        if not occluders.hulls:
            return None
        ring, h = ring_of(track.cls, track.p)
        whole, left = (shrunk(visible_boxes(cam, Rcw, tcw, ring, h, Stack([o])), self.shrink())[0]
                       for o in (Occluders([], cam.W, cam.H), occluders))
        moved = np.abs(whole - left) > self.params['moved_edge_px']      # False where either is nan
        if not moved.any():
            return None
        ids = [i for i, _, _ in near]
        self.stored.append([track.id, moved.astype(int).tolist(), ids])
        return BoxOcclusion(occluders, moved, ids)

    def replacement(self, obs, Rcw, tcw, shrink, cam):
        index = [i for i, o in enumerate(obs) if o.occlusion is not None]
        if not index:
            return None
        Rcw, tcw = Rcw[index], tcw[index]
        stack = Stack([obs[i].occlusion.occluders for i in index])
        two_sided = np.zeros((len(obs), 4), bool)
        two_sided[index] = [obs[i].occlusion.moved for i in index]
        moved = two_sided[index]

        def predict(ring, h, pred):
            pred = pred.copy()
            pred[index] = np.where(moved, shrunk(visible_boxes(cam, Rcw, tcw, ring, h, stack), shrink), pred[index])
            return pred
        return two_sided, predict

    def update(self, model):
        stored, self.stored = self.stored, []
        return {'moved_boxes': stored}


@register('observation_model', 'predicted_occlusion_person_cap')
class PersonCapPredictedOcclusionObservationModel(PredictedOcclusionObservationModel):
    """``predicted_occlusion``, with a person counted as an occluder only while the
    person track says where the person is.

    A confirmed person track nearer than the target is an occluder (the same body
    cylinder at the filter's position, arms not modelled) only if the radius the
    track states for its own position at this image (``PersonTrack.report_xy``: at
    least 0.3 m, twice the position sigma while boxed, growing by 1.5 m/s since the
    last box) is at most ``person_max_radius_m``. The rule does not look at the
    person's box: a person cut by the image border or half hidden is treated the
    same, by the radius alone. Beyond the radius the person predicts no occlusion
    (the baseline's box-overlap flags still apply). ``person_max_radius_m`` 0 means
    never, since the stated radius is never under 0.3 m.
    """

    def __init__(self, cfg, params):
        super().__init__(cfg, params)
        self.people = []      # [track id, person id, stated radius, used, boxed in this image], for the trace

    def person_occludes(self, track, person):
        radius = float(person.report_xy(person.t)[1])
        use = radius <= self.params['person_max_radius_m']
        self.people.append([track.id, person.id, round(radius, 3), int(use), int(person.last_seen == person.t)])
        return use

    def update(self, model):
        learned = super().update(model)
        learned['people'], self.people = self.people, []
        return learned


def arm_bar(x, shoulder, params):
    """The outstretched arms of a person with filter state ``x`` (x, y, vx, vy) as a
    prism: (ring, top, bottom), a bar ``arm_span_m`` long and ``arm_depth_m`` deep,
    ``arm_thickness_m`` thick around ``shoulder`` height, along the direction of travel
    (the simulator's people hold the arms out along it). None below
    ``arm_min_speed_mps``: no heading, no arms."""
    v = np.asarray(x[2:4], float)
    speed = float(np.hypot(v[0], v[1]))
    if speed < params['arm_min_speed_mps']:
        return None
    along = v / speed
    across = np.array([-along[1], along[0]])
    a, d = 0.5 * params['arm_span_m'] * along, 0.5 * params['arm_depth_m'] * across
    ring = np.asarray(x[:2], float) + np.array([-a - d, a - d, a + d, -a + d])
    return ring, shoulder + 0.5 * params['arm_thickness_m'], shoulder - 0.5 * params['arm_thickness_m']


@register('observation_model', 'predicted_occlusion_person_arms')
class PersonArmsPredictedOcclusionObservationModel(PersonCapPredictedOcclusionObservationModel):
    """``predicted_occlusion_person_cap``, with the arms added to a person's silhouette.

    A person that counts as an occluder (the cap applies as before) hides what its
    body column hides and what its arm bar hides (``arm_bar``): two convex
    silhouettes. The heading is the person filter's velocity; under
    ``arm_min_speed_mps`` the person is the column alone. Which tracks are nearer is
    still decided by the column.
    """

    def more_silhouettes(self, model, ids, Rcw, tcw):
        out = []
        for k in model.tracks:
            if k.cls != 'person' or k.id not in ids:
                continue
            bar = arm_bar(k.x, self.cfg['person_shoulder'], self.params)
            if bar is not None:
                out.append(silhouette(model.cam, Rcw, tcw, *bar))
        return out


def shrunk(box, shrink):
    """The detector model applied to boxes (N, 4), as in ``Camera.project_prism``."""
    w, h = box[:, 2] - box[:, 0], box[:, 3] - box[:, 1]
    return box + np.stack([shrink[0] * w, shrink[1] * h, -shrink[2] * w, -shrink[3] * h], 1)
