"""People: constant-velocity Kalman filter on the floor point under the box.

Seams defined here: ``person_measurement`` (box -> floor point and covariance) and
``person_tracks`` (which box updates which person track; folding one person tracked
twice into one track).
"""
import math

import numpy as np
from scipy.optimize import linear_sum_assignment

from .geometry import iou
from .seams import register

PERSON_VMAX = 1.5    # m/s, the published walking speed limit (conventions.md)


class PersonTrack:
    cls = 'person'

    def __init__(self, tid, cam, cfg, z, R, t):
        self.id, self.cam, self.cfg = tid, cam, cfg
        self.x = np.array([z[0], z[1], 0.0, 0.0])
        self.P = np.diag([R[0, 0] + R[1, 1], R[0, 0] + R[1, 1], 1.0, 1.0])
        self.t = t
        self.hits = 1
        self.born = t
        self.last_seen = t
        self.last_xy = np.array(z[:2])
        self.last_v = np.zeros(2)
        self.P_seen = self.P[:2, :2].copy()
        self.backup = None
        self.path = [(t, self.last_xy)]
        self.confirmed = False

    def advance(self, t):
        dt = (t - self.t) * 1e-9
        if dt <= 0:
            return
        F = np.eye(4); F[0, 2] = F[1, 3] = dt
        q = self.cfg['person_acc'] ** 2
        G = np.array([[dt * dt / 2, 0], [0, dt * dt / 2], [dt, 0], [0, dt]])
        self.x = F @ self.x
        self.P = F @ self.P @ F.T + q * G @ G.T
        v = np.linalg.norm(self.x[2:])
        if v > PERSON_VMAX:
            self.x[2:] *= PERSON_VMAX / v
        self.t = t

    def update(self, z, R, t):
        Hm = np.eye(2, 4)
        S = Hm @ self.P @ Hm.T + R
        K = self.P @ Hm.T @ np.linalg.inv(S)
        self.x = self.x + K @ (np.array(z) - Hm @ self.x)
        self.P = (np.eye(4) - K @ Hm) @ self.P
        self.hits += 1
        self.last_seen = t
        self.last_xy = self.x[:2].copy()
        self.last_v = self.x[2:].copy()
        self.P_seen = self.P[:2, :2].copy()
        self.path.append((t, self.last_xy))

    def hold(self, t):
        self.backup = (t, self.hits, self.x.copy(), self.P.copy(), self.t, self.last_seen,
                       self.last_xy.copy(), self.last_v.copy(), list(self.path), self.P_seen.copy())

    def settle(self, t):
        """A return from out of sight that further boxes did not bear out is undone."""
        if self.backup is None:
            return
        t0, hits0 = self.backup[0], self.backup[1]
        if self.hits - hits0 >= self.cfg['person_return_hits']:
            self.backup = None
        elif (t - t0) * 1e-9 > self.cfg['person_return_s']:
            (_, self.hits, self.x, self.P, self.t, self.last_seen, self.last_xy, self.last_v,
             self.path, self.P_seen) = self.backup
            self.backup = None
            self.advance(t)

    def report_xy(self, t):
        """Position to report and the radius it is believed within."""
        dt = (t - self.last_seen) * 1e-9
        sig = math.sqrt(max(self.P_seen[0, 0] + self.P_seen[1, 1], 0.0))
        r0 = max(0.3, 2.0 * sig)
        if dt <= 0:
            return self.x[:2], r0
        # just missed: carry on along the track. Out of sight for longer: hold near where
        # they were last seen; from there they can have walked PERSON_VMAX * dt
        return self.last_xy + self.last_v * min(dt, self.cfg['person_coast']), r0 + PERSON_VMAX * dt


@register('person_measurement', 'baseline')
class BaselinePersonMeasurement:
    """Floor point under the box's bottom edge, corrected for the arm tips that make the
    box's sides; with the feet cut by the image, the bearing only, at a prior's range.

    ``measure(cam, pose, box, prior_xy=None) -> (xy (2,), R (2,2)) or None``.
    """

    def __init__(self, cfg, params):
        self.cfg, self.params = cfg, params

    def measure(self, cam, pose, box, prior_xy=None):
        cfg = self.cfg
        hh = box[3] - box[1] + 1
        ww = box[2] - box[0] + 1
        u = 0.5 * (box[0] + box[2])
        cam_xy = np.array(cam.cam_xy(pose))
        feet_cut = box[3] >= cam.H - 3
        side_cut = box[0] <= 2 or box[2] >= cam.W - 3
        s_u = math.hypot(cfg['px_sigma'], cfg['rel_sigma'] * ww) * 0.7
        if side_cut:
            s_u = math.hypot(s_u, 0.3 * ww)
        zs = cfg['person_shoulder']

        def column_at_shoulder(p):
            """Floor point at p's range whose shoulder-height point lies on column u: the
            box's sides are the arm tips, well above the floor the range comes from."""
            _, vs = cam.project_point(pose, [p[0], p[1], zs])
            return cam.ray_floor(pose, u, vs, z=zs)

        if not feet_cut:
            g = cam.ray_floor(pose, u, box[3])
            if g is None:
                return None
            for _ in range(3):
                ps = column_at_shoulder(g)
                if ps is None:
                    break
                uf, _ = cam.project_point(pose, [ps[0], ps[1], 0.0])
                g2 = cam.ray_floor(pose, uf, box[3])
                if g2 is None:
                    break
                g = g2
            g2 = cam.ray_floor(pose, u, box[3] + 1)
            g1 = cam.ray_floor(pose, u, box[3])
            s_v = math.hypot(cfg['px_sigma'], cfg['rel_sigma'] * hh)
            along = ((g2 - g1)[:2] if g2 is not None else np.array([0.5, 0])) * s_v
            g = g[:2]
            rng = np.linalg.norm(g - cam_xy)
            d = (g - cam_xy) / (rng + 1e-9)
        else:
            if prior_xy is None:
                return None
            rng = max(0.5, float(np.linalg.norm(np.array(prior_xy) - cam_xy)))
            g = np.array(prior_xy, float)
            for _ in range(3):
                ps = column_at_shoulder(g)
                if ps is None:
                    return None
                d = ps[:2] - cam_xy
                d /= np.linalg.norm(d) + 1e-9
                g = cam_xy + rng * d
            along = d * cfg['person_cut_sigma']
        lat = np.array([-d[1], d[0]]) * rng / cam.fx * s_u
        R = np.outer(along, along) + np.outer(lat, lat) + np.eye(2) * 0.05 ** 2
        return g, R


@register('person_tracks', 'baseline')
class BaselinePersonTracks:
    """Association on the floor: tracks seen within ``person_fresh`` s choose first
    (Mahalanobis gate plus a reach gate), a person long out of sight is offered only what
    is left and is not a second box on someone matched; a return from out of sight is
    held until ``person_return_hits`` boxes bear it out. Two confirmed person tracks
    within ``person_merge`` m that were not boxed in the same image lately are one.
    """

    def __init__(self, cfg, params):
        self.cfg, self.params = cfg, params

    def associate(self, model, people, dets, boxes, Dn, meas, used, matched, t, pose):
        """Update ``people`` with person boxes ``Dn`` (indices into ``dets``); mark the
        boxes ``used`` and record ``matched[track id] = box index``. Returns the cost
        matrices, for the trace."""
        cfg = self.cfg
        log = []
        fresh = [k for k in people if (t - k.last_seen) * 1e-9 <= cfg['person_fresh']]
        stale = [k for k in people if (t - k.last_seen) * 1e-9 > cfg['person_fresh']]
        for group in (fresh, stale):
            free = [i for i in Dn if not used[i] and not any(
                used[j] and iou(boxes[j], boxes[i])[0] > cfg['dup_iou'] for j in Dn)]
            if not group or not free:
                continue
            C = np.full((len(group), len(free)), 1e6)
            M = {}
            for a, k in enumerate(group):
                dt = (t - k.last_seen) * 1e-9
                for b, i in enumerate(free):
                    m = meas[i] if meas[i] is not None else model.person_meas(pose, boxes[i], k.x[:2])
                    if m is None:
                        continue
                    M[a, b] = m
                    v = m[0] - k.x[:2]
                    Sm = k.P[:2, :2] + m[1] + np.eye(2) * cfg['person_slack'] ** 2
                    d2 = float(v @ np.linalg.solve(Sm, v))
                    # within the filter's own doubt, and within reach since the last sighting
                    reach = PERSON_VMAX * dt + 3 * math.sqrt(np.trace(m[1])) + cfg['person_gate']
                    if d2 < cfg['person_chi2'] and np.linalg.norm(m[0] - k.last_xy) < reach:
                        C[a, b] = math.sqrt(d2) + (0 if k.confirmed else 1.0) - 0.2 * dets[i]['confidence']
            ra, rb = linear_sum_assignment(C)
            pairs = []
            for a, b in zip(ra, rb):
                if C[a, b] < 1e5:
                    k, i = group[a], free[b]
                    used[i] = True
                    matched[k.id] = i
                    pairs.append((k.id, i))
                    if group is stale and k.confirmed:
                        k.hold(t)   # one box is not yet a return: keep the old state at hand
                    k.update(M[a, b][0], M[a, b][1], t)
            log.append({'group': 'fresh' if group is fresh else 'stale', 'tracks': [k.id for k in group],
                        'dets': free, 'cost': C, 'pairs': pairs})
        for k in people:
            k.settle(t)
        return log

    def merge(self, tracks, t, matched):
        """Fold one person tracked twice into the older track; returns the ids removed."""
        cfg = self.cfg
        people = [k for k in tracks if k.cls == 'person' and k.hits >= cfg['person_confirm']]
        gone = set()
        merged = []
        for a in people:
            for b in people:
                if a is b or a.id in gone or b.id in gone or (a.born, a.id) > (b.born, b.id):
                    continue
                if np.linalg.norm(a.x[:2] - b.x[:2]) > cfg['person_merge']:
                    continue
                ta = {p[0] for p in a.path if p[0] > t - 1.5e9}
                if any(p[0] in ta for p in b.path):
                    continue
                if b.last_seen > a.last_seen:
                    a.x, a.P, a.last_seen, a.last_xy, a.last_v, a.P_seen = b.x, b.P, b.last_seen, b.last_xy, b.last_v, b.P_seen
                    if b.id in matched:
                        matched[a.id] = matched[b.id]
                a.hits += b.hits
                a.path = sorted(a.path + b.path, key=lambda p: p[0])
                gone.add(b.id)
                merged.append((a.id, b.id))
        return gone, merged


@register('person_tracks', 'suppress_near_tracked')
class SuppressNearTrackedPersonTracks(BaselinePersonTracks):
    """The baseline's association and merging; afterwards a person box left unmatched
    whose floor point lies within ``near_m`` of a person track matched in this image is
    taken as a second box on that person: marked used, so it starts no track.
    """

    def associate(self, model, people, dets, boxes, Dn, meas, used, matched, t, pose):
        log = super().associate(model, people, dets, boxes, Dn, meas, used, matched, t, pose)
        seen = [k for k in people if k.id in matched]
        suppressed = []
        for i in Dn:
            if used[i] or meas[i] is None:
                continue
            if any(np.linalg.norm(meas[i][0] - k.x[:2]) <= self.params['near_m'] for k in seen):
                suppressed.append(i)
        for i in suppressed:
            used[i] = True
        if suppressed:
            log.append({'group': 'suppressed', 'tracks': [k.id for k in seen], 'dets': suppressed, 'cost': [],
                        'pairs': []})
        return log
