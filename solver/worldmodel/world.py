"""The world model: one step per image, one snapshot per output instant.

Seams defined here: ``static_association`` and ``reporting``. The order of work in
``step`` is the baseline's; docs/architecture.md lists it.
"""
import math

import numpy as np
from scipy.optimize import linear_sum_assignment

from . import parallel
from .geometry import iou
from .observation import occluder_box
from .person import PersonTrack
from .realtime import RtPathSelection
from .seams import build, register
from .settings import rt_of
from .static import StaticTrack


@register('static_association', 'baseline')
class BaselineStaticAssociation:
    """Per class, Hungarian assignment on max(IoU, 0.6 x share of the box inside the
    predicted box), times 0.9 for an unconfirmed track; gated at ``gate``, or at
    ``gate_young`` for a track with fewer than ``young_hits`` boxes.

    ``associate(tracks, preds, dets, boxes, classes) -> (matched, log)``: ``matched``
    maps track id -> detection index.
    """

    def __init__(self, cfg, params):
        self.cfg, self.params = cfg, params

    def associate(self, statics, preds, dets, boxes, classes):
        cfg = self.cfg
        matched, log = {}, []
        for cls in classes:
            T = [k for k in statics if k.cls == cls and not np.isnan(preds[k.id][0])]
            Dn = [i for i, d in enumerate(dets) if d['class'] == cls]
            if not T or not Dn:
                continue
            C = np.zeros((len(T), len(Dn)))
            for a, k in enumerate(T):
                for b, i in enumerate(Dn):
                    io, cont = iou(preds[k.id], boxes[i])
                    s = max(io, 0.6 * cont)
                    if not k.confirmed:
                        s *= 0.9
                    C[a, b] = s
            ra, rb = linear_sum_assignment(-C)
            pairs = []
            for a, b in zip(ra, rb):
                if C[a, b] >= (cfg['gate'] if T[a].hits >= cfg['young_hits'] else cfg['gate_young']):
                    matched[T[a].id] = Dn[b]
                    pairs.append((T[a].id, Dn[b]))
            log.append({'class': cls, 'tracks': [k.id for k in T], 'dets': Dn, 'score': C, 'pairs': pairs})
        return matched, log


@register('reporting', 'baseline')
class BaselineReporting:
    """A track is reported once confirmed, or with ``report_hits`` boxes, or in the image
    of its birth if that box's confidence is at least ``report_conf``.

    ``include(track, t) -> bool``.
    """

    def __init__(self, cfg, params):
        self.cfg, self.params = cfg, params

    def include(self, k, t):
        return k.confirmed or k.hits >= self.cfg['report_hits'] or (k.born == t and k.conf0 >= self.cfg['report_conf'])


@register('reporting', 'person_min_boxes')
class PersonMinBoxesReporting(BaselineReporting):
    """Static tracks as the baseline. A person track is reported once confirmed, or from
    the moment ``min_boxes`` of its boxes fell within ``window_s`` seconds (and from
    then on): neither two boxes nor one confident box are enough.
    """

    def include(self, k, t):
        if k.cls != 'person' or k.confirmed:
            return super().include(k, t)
        n, window = self.params['min_boxes'], self.params['window_s'] * 1e9
        times = [p[0] for p in k.path if p[0] <= t]
        return any(times[i + n - 1] - times[i] <= window for i in range(len(times) - n + 1))


class WorldModel:
    def __init__(self, cam, settings, trace=None):
        self.cam = cam
        self.cfg = dict(settings['params'])
        self.priors = settings['priors']
        self.seams = build(settings['algorithms'], self.cfg)
        rt = rt_of(settings)
        self.rt = rt     # None: real-time mode off
        self.pool = None     # worker processes for the static fits (real-time mode, spare CPUs)
        if rt is not None and parallel.usable(settings, rt['fit_workers']):
            self.pool = parallel.FitPool(cam, {**settings, 'rt': rt}, rt['fit_workers'])
        if rt is not None:     # real-time mode: gate the starts of the static fit
            self.seams['start_generation'] = RtPathSelection(self.seams['start_generation'], self.cfg, rt)
        self.trace = trace
        self.tracks = []
        self.n = {}

    def close(self):
        """Stop the worker processes, if any."""
        if self.pool is not None:
            self.pool.close()
            self.pool = None

    def _new_id(self, cls):
        self.n[cls] = self.n.get(cls, 0) + 1
        return f"{cls}_{self.n[cls]:03d}"

    def person_meas(self, pose, box, prior_xy=None):
        return self.seams['person_measurement'].measure(self.cam, pose, box, prior_xy)

    def step(self, t, pose, dets):
        cam, cfg, trace = self.cam, self.cfg, self.trace
        dets = [d for d in dets if d['class'] in self.priors or d['class'] == 'person']
        boxes = [np.array(d['bbox'], float) for d in dets]
        occ = [occluder_box(d) for d in dets]
        used = [False] * len(dets)
        obs_model = self.seams['observation_model']
        # --- static objects: match on predicted box --------------------------------
        statics = [k for k in self.tracks if k.cls != 'person']
        preds = {k.id: k.predict(pose) for k in statics}
        matched, static_log = self.seams['static_association'].associate(statics, preds, dets, boxes, list(self.priors))
        for i in matched.values():
            used[i] = True
        # --- people: match on the floor --------------------------------------------
        people = [k for k in self.tracks if k.cls == 'person']
        for k in people:
            k.advance(t)
        Dn = [i for i, d in enumerate(dets) if d['class'] == 'person']
        meas = {i: self.person_meas(pose, boxes[i]) for i in Dn}
        person_log = self.seams['person_tracks'].associate(self, people, dets, boxes, Dn, meas, used, matched, t, pose)
        # --- static updates, with edges that a nearer thing may hide made one-sided --
        waiting = []
        for k in statics:
            if k.id not in matched:
                continue
            i = matched[k.id]
            others = [occ[j] for j in range(len(dets)) if j != i]
            others += [preds[o.id] for o in statics if o.id != k.id and o.id not in matched
                       and o.confirmed and not np.isnan(preds[o.id][0])]
            k.add(pose, boxes[i], obs_model.flags(boxes[i], others), t, dets[i]['confidence'],
                  obs_model.occlusion(self, k, pose, boxes[i]))
            if self.pool is None:
                k.fit()
            else:
                waiting.append(k)      # fitted with this image's other tracks, below
        # --- births -----------------------------------------------------------------
        births, doubles = [], []
        for i, d in enumerate(dets):
            if used[i]:
                continue
            if any(j != i and (used[j] or dets[j]['confidence'] > d['confidence']) and dets[j]['class'] == d['class']
                   and iou(boxes[j], boxes[i])[0] > cfg['dup_iou'] for j in range(len(dets))):
                doubles.append(i)
                continue   # a second box on an object
            if d['class'] == 'person':
                if meas.get(i) is None:
                    continue
                k = PersonTrack(self._new_id('person'), cam, cfg, meas[i][0], meas[i][1], t)
                k.t = t
            else:
                k = StaticTrack(self._new_id(d['class']), d['class'], self, pose, boxes[i], t)
                others = [occ[j] for j in range(len(dets)) if j != i]
                k.add(pose, boxes[i], obs_model.flags(boxes[i], others), t, d['confidence'],
                      obs_model.occlusion(self, k, pose, boxes[i]))
                if self.pool is None:
                    k.fit()
                else:
                    waiting.append(k)
            k.conf0 = d['confidence']
            self.tracks.append(k)
            matched[k.id] = i
            births.append((k.id, i))
        if len(waiting) == 1:
            waiting[0].fit()
        elif waiting:      # independent fits: in worker processes, applied in this order
            self.pool.fit(waiting, trace)
        # --- one object tracked twice: fold the newer track into the older ---------------
        statics = [k for k in self.tracks if k.cls != 'person']
        gone = set()
        merges = []
        for a in statics:
            for b in statics:
                if a.id in gone or b.id in gone or a is b or a.cls != b.cls or a.born > b.born:
                    continue
                if a.born == b.born and a.id > b.id:
                    continue
                if min(a.hits, b.hits) < cfg['confirm_hits']:
                    continue
                if math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1]) > cfg['merge_dist']:
                    continue
                ta = {o[3] for o in a.obs}
                if sum(1 for o in b.obs if o[3] in ta) > 1:
                    continue   # seen side by side: two objects
                a.obs = sorted(a.obs + b.obs, key=lambda o: o[3])
                a.hits += b.hits
                a.last_seen = max(a.last_seen, b.last_seen)
                a.confirmed = a.confirmed or b.confirmed
                if b.id in matched:
                    matched[a.id] = matched[b.id]
                a.fit()
                gone.add(b.id)
                merges.append((a.id, b.id))
        self.tracks = [k for k in self.tracks if k.id not in gone]
        # --- one person tracked twice (never boxed in the same image lately) ----------------
        gone, person_merges = self.seams['person_tracks'].merge(self.tracks, t, matched)
        self.tracks = [k for k in self.tracks if k.id not in gone]
        # --- confirm / drop ---------------------------------------------------------
        keep, dropped = [], []
        for k in self.tracks:
            if not k.confirmed:
                if k.hits >= (cfg['person_confirm'] if k.cls == 'person' else cfg['confirm_hits']):
                    k.confirmed = True
                elif (t - k.born) * 1e-9 > (cfg['tentative_ttl'] + (2 if k.cls == 'person' else 0)) * 0.1 + 0.05:
                    dropped.append(k.id)
                    continue
            keep.append(k)
        self.tracks = keep
        self.matched_now = set(matched)
        # --- what the observation model learns for the steps to come ----------------
        learned = obs_model.update(self)
        if trace is not None:
            trace.step(self, t, pose, dets, matched, static_log, person_log, births, doubles,
                       merges + person_merges, dropped)
            if learned is not None:
                trace.annotate(observation_model=learned)

    def snapshot(self, t, pose):
        c, s = math.cos(pose[2]), math.sin(pose[2])
        reporting = self.seams['reporting']
        objs = []
        for k in self.tracks:
            if not reporting.include(k, t):
                continue
            unc = None
            if k.cls == 'person':
                (x, y), unc = k.report_xy(t)
                yaw = None
            else:
                x, y, yaw = k.state()
            dx, dy = x - pose[0], y - pose[1]
            o = {'object_id': k.id, 'class': k.cls,
                 'x': round(float(c * dx + s * dy), 3), 'y': round(float(-s * dx + c * dy), 3),
                 'yaw': None if yaw is None else round(float((yaw - pose[2] + math.pi / 2) % math.pi - math.pi / 2), 4),
                 'last_seen_timestamp_ns': int(k.last_seen),
                 'status': 'observed' if k.last_seen == t else 'remembered'}
            if unc is not None:
                o['position_uncertainty_m'] = round(float(unc), 3)
            objs.append(o)
        return {'timestamp_ns': int(t), 'frame_id': 'base_link', 'objects': objs}
