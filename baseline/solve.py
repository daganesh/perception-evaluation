#!/usr/bin/env python3
"""World model from one camera, robot poses and noisy 2D detections.

Static objects: one prism (box or cylinder) per object in the world frame,
fitted to every box attributed to it so far (robust least squares on the four
box edges, class size priors, occluded and image-cut edges one-sided).
Person: constant-velocity Kalman filter on the floor point under the box.
Causal: the state written at an instant uses detections up to that instant.

usage: solve.py <input_dir> <submission.jsonl>
"""
import json, math, sys
import numpy as np
from scipy.optimize import least_squares, linear_sum_assignment

# ---- class knowledge: footprint (long, short) and height, metres ----------
PRIOR = {  # mean, sigma
    'pallet':    dict(l=(1.08, 0.20), w=(1.08, 0.20), h=(0.80, 0.35)),
    'container': dict(l=(1.20, 0.05), w=(1.00, 0.05), h=(0.77, 0.20)),
    'case':      dict(l=(0.70, 0.12), w=(0.43, 0.05), h=(0.31, 0.08)),
    'drum':      dict(l=(0.60, 0.07), w=(0.60, 0.07), h=(0.90, 0.15)),
}
PERSON_VMAX = 1.5
CFG = dict(
    # detector model
    px_sigma=1.0, rel_sigma=0.05,      # box edge noise: a pixel floor plus a share of the box size
    shrink=(0.0, 0.0, 0.0, 0.055),     # share of the box cut off at xmin, ymin, xmax, ymax:
                                       # the reported bottom edge sits above the silhouette's
    f_scale=2.0,                       # robust loss scale, in sigmas
    # shape fit
    yaw_sigma=0.6,                     # weak pull of a footprint to the world axes
    multistart_hits=6,                 # boxes during which a fan of ranges is tried
    flip_every=2,                      # every n-th box the quarter-turned footprint is tried
    switch_margin=1.0,                 # cost another minimum must win by
    snap_start=True,
    max_obs=300,                       # boxes kept per fit (newest third whole, rest thinned)
    # occlusion: an edge inside a nearer box is one-sided
    occ_margin_px=2.0, occ_margin_rel=0.06, occ_frac=0.8, occ_frac_side=0.6,
    # tracks
    gate=0.25, gate_young=0.12, young_hits=10,   # association score gate, looser while young
    confirm_hits=3, tentative_ttl=6,   # boxes to confirm, frames a tentative track may wait
    report_hits=2, report_conf=0.8,    # a young track is reported with two boxes, or one this sure
    dup_iou=0.5,                       # an unmatched box this much over a matched one is its double
    merge_dist=0.5,                    # two tracks this close that never show together are one
    # person
    person_acc=0.5,                    # m/s^2, process noise of the constant-velocity filter
    person_shoulder=1.4,               # m, height of the arm tips that make the box's sides
    person_cut_sigma=1.5,              # m, range doubt when the feet are below the image
    person_coast=0.5,                  # s, how long a missed person is carried on at their velocity
    person_chi2=16.0, person_slack=0.3, person_gate=1.0,
    person_fresh=1.0,                  # s, after which a person counts as out of sight
    person_return_hits=3, person_return_s=0.6,   # boxes, within this time, that make a return real
    person_confirm=4, person_merge=1.0,
)
NEAR = 0.3
NCYL = 16


def footprint(cls):
    if cls == 'drum':
        a = np.arange(NCYL) * 2 * math.pi / NCYL
        return np.stack([0.5 * np.cos(a), 0.5 * np.sin(a)], 1)
    return np.array([[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]])


class Camera:
    def __init__(self, cal):
        k = cal['intrinsics']
        self.fx, self.fy, self.cx, self.cy = k['fx'], k['fy'], k['cx'], k['cy']
        self.W, self.H = cal['image']['width'], cal['image']['height']
        T = np.array(cal['T_robot_camera']['matrix'], float)
        self.R, self.t = T[:3, :3], T[:3, 3]

    def cam_from_world(self, pose):
        """pose (N,3) x,y,yaw -> rotation (N,3,3) and translation (N,3): p_c = Rcw p_w + tcw."""
        pose = np.atleast_2d(pose)
        c, s = np.cos(pose[:, 2]), np.sin(pose[:, 2])
        z, o = np.zeros_like(c), np.ones_like(c)
        Rwr = np.stack([np.stack([c, -s, z], 1), np.stack([s, c, z], 1), np.stack([z, z, o], 1)], 1)
        twr = np.stack([pose[:, 0], pose[:, 1], z], 1)
        Rwc = Rwr @ self.R
        twc = twr + Rwr @ self.t
        Rcw = np.transpose(Rwc, (0, 2, 1))
        tcw = -(Rcw @ twc[:, :, None])[:, :, 0]
        return Rcw, tcw

    def ray_floor(self, pose, u, v, z=0.0):
        """World point where the pixel ray meets the plane at height z (None if it does not)."""
        Rcw, tcw = self.cam_from_world(pose)
        Rwc = Rcw[0].T
        o = -Rwc @ tcw[0]
        d = Rwc @ np.array([(u - self.cx) / self.fx, (v - self.cy) / self.fy, 1.0])
        if d[2] > -1e-3:
            return None
        s = (z - o[2]) / d[2]
        return o + s * d

    def project_point(self, pose, p):
        Rcw, tcw = self.cam_from_world(pose)
        q = Rcw[0] @ np.asarray(p, float) + tcw[0]
        return self.fx * q[0] / q[2] + self.cx, self.fy * q[1] / q[2] + self.cy

    def project_prism(self, Rcw, tcw, ring, h, shrink=None):
        """ring (n,2) world footprint polygon, height h -> boxes (N,4) clipped to the
        image, nan where nothing is in front of the camera or in the image."""
        n = len(ring)
        P = np.concatenate([np.c_[ring, np.zeros(n)], np.c_[ring, np.full(n, h)]])  # 2n,3
        idx = np.arange(n)
        E = np.concatenate([np.c_[idx, (idx + 1) % n], np.c_[idx + n, (idx + 1) % n + n], np.c_[idx, idx + n]])
        Pc = P @ np.transpose(Rcw, (0, 2, 1)) + tcw[:, None, :]          # N,2n,3
        A, B = Pc[:, E[:, 0]], Pc[:, E[:, 1]]                           # N,E,3
        za, zb = A[..., 2], B[..., 2]
        with np.errstate(divide='ignore', invalid='ignore'):
            ta = np.clip((NEAR - za) / (zb - za), 0, 1)
        A2 = np.where((za < NEAR)[..., None], A + ta[..., None] * (B - A), A)
        B2 = np.where((zb < NEAR)[..., None], A + ta[..., None] * (B - A), B)
        dead = (za < NEAR) & (zb < NEAR)
        za, zb = np.where(dead, 1.0, A2[..., 2]), np.where(dead, 1.0, B2[..., 2])
        p0 = np.stack([self.fx * A2[..., 0] / za + self.cx, self.fy * A2[..., 1] / za + self.cy], -1)
        p1 = np.stack([self.fx * B2[..., 0] / zb + self.cx, self.fy * B2[..., 1] / zb + self.cy], -1)
        # cut every edge to the image rectangle (Liang-Barsky): the box is around what shows
        d = p1 - p0
        t0 = np.zeros(d.shape[:-1]); t1 = np.ones(d.shape[:-1])
        for p, q in ((-d[..., 0], p0[..., 0]), (d[..., 0], self.W - 1 - p0[..., 0]),
                     (-d[..., 1], p0[..., 1]), (d[..., 1], self.H - 1 - p0[..., 1])):
            with np.errstate(divide='ignore', invalid='ignore'):
                r = q / p
            t0 = np.where(p < 0, np.maximum(t0, r), t0)
            t1 = np.where(p > 0, np.minimum(t1, r), t1)
            dead = dead | ((p == 0) & (q < 0))
        dead = dead | (t0 > t1)
        a = p0 + t0[..., None] * d
        b = p0 + t1[..., None] * d
        pts = np.concatenate([a, b], 1)
        dd = np.concatenate([dead, dead], 1)
        u = np.where(dd, np.nan, pts[..., 0])
        v = np.where(dd, np.nan, pts[..., 1])
        out = dd.all(1)
        u[out] = 0
        v[out] = 0
        box = np.stack([np.nanmin(u, 1), np.nanmin(v, 1), np.nanmax(u, 1), np.nanmax(v, 1)], 1)
        if shrink is not None:   # what the detector reports of that
            w, h = box[:, 2] - box[:, 0], box[:, 3] - box[:, 1]
            box = box + np.stack([shrink[0] * w, shrink[1] * h, -shrink[2] * w, -shrink[3] * h], 1)
        box[out] = np.nan
        return box


def ring_of(cls, p):
    """World footprint polygon of a static object from its parameter vector."""
    if cls == 'drum':
        x, y, d, h = p
        return np.array([x, y]) + d * footprint(cls), h
    x, y, yaw, l, w, h = p
    c, s = math.cos(yaw), math.sin(yaw)
    f = footprint(cls) * np.array([l, w])
    return np.array([x, y]) + f @ np.array([[c, s], [-s, c]]), h


def iou(a, b):
    ix = min(a[2], b[2]) - max(a[0], b[0]) + 1
    iy = min(a[3], b[3]) - max(a[1], b[1]) + 1
    if ix <= 0 or iy <= 0:
        return 0.0, 0.0
    inter = ix * iy
    aa = (a[2] - a[0] + 1) * (a[3] - a[1] + 1)
    ab = (b[2] - b[0] + 1) * (b[3] - b[1] + 1)
    return inter / (aa + ab - inter), inter / ab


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


class StaticTrack:
    def __init__(self, tid, cls, cam, cfg, pose, box, t):
        self.id, self.cls, self.cam, self.cfg = tid, cls, cam, cfg
        self.obs = []          # (pose, box, flags)
        self.hits = 0
        self.born = t
        self.last_seen = t
        self.confirmed = False
        self.p = self._init(pose, box)

    def _init(self, pose, box):
        pr = PRIOR[self.cls]
        l, w, h = pr['l'][0], pr['w'][0], pr['h'][0]
        u = 0.5 * (box[0] + box[2])
        g = None
        if box[3] < self.cam.H - 2:
            g = self.cam.ray_floor(pose, u, box[3])
            if g is not None:  # bottom edge is the near face: step half a footprint back
                cam_xy = np.array(self._cam_xy(pose))
                d = g[:2] - cam_xy
                g = g + np.r_[d / (np.linalg.norm(d) + 1e-9) * 0.5 * w, 0]
        if g is None:
            g = self.cam.ray_floor(pose, u, 0.5 * (box[1] + box[3]), z=0.5 * h)
        if g is None:
            c, s = math.cos(pose[2]), math.sin(pose[2])
            g = np.array([pose[0] + 10 * c, pose[1] + 10 * s, 0])
        if self.cls == 'drum':
            return np.array([g[0], g[1], l, h])
        return np.array([g[0], g[1], 0.0, l, w, h])

    def _cam_xy(self, pose):
        c, s = math.cos(pose[2]), math.sin(pose[2])
        return pose[0] + c * self.cam.t[0] - s * self.cam.t[1], pose[1] + s * self.cam.t[0] + c * self.cam.t[1]

    def predict(self, pose):
        ring, h = ring_of(self.cls, self.p)
        Rcw, tcw = self.cam.cam_from_world(pose)
        return self.cam.project_prism(Rcw, tcw, ring, h, self.cfg['shrink'])[0]

    def add(self, pose, box, flags, t):
        self.obs.append((np.array(pose), np.array(box, float), np.array(flags, bool), t))
        self.hits += 1
        self.last_seen = t

    def fit(self):
        cfg = self.cfg
        obs = self.obs
        if len(obs) > cfg['max_obs']:   # keep the newest, thin the rest evenly
            keep = cfg['max_obs'] // 3
            old = np.linspace(0, len(obs) - keep - 1, cfg['max_obs'] - keep).astype(int)
            obs = [obs[i] for i in old] + obs[-keep:]
        poses = np.array([o[0] for o in obs])
        boxes = np.array([o[1] for o in obs])
        flags = np.array([o[2] for o in obs])
        Rcw, tcw = self.cam.cam_from_world(poses)
        bw = boxes[:, 2] - boxes[:, 0] + 1
        bh = boxes[:, 3] - boxes[:, 1] + 1
        sx = np.hypot(cfg['px_sigma'], cfg['rel_sigma'] * bw)
        sy = np.hypot(cfg['px_sigma'], cfg['rel_sigma'] * bh)
        sig = np.stack([sx, sy, sx, sy], 1)
        sign = np.array([1.0, 1.0, -1.0, -1.0])   # inward direction of each edge
        pr = PRIOR[self.cls]
        drum = self.cls == 'drum'
        fs = cfg['f_scale']

        def res(p):
            ring, h = ring_of(self.cls, p)
            pred = self.cam.project_prism(Rcw, tcw, ring, h, cfg['shrink'])
            r = (pred - boxes) / sig
            r = np.where(np.isnan(r), 5.0, r)
            # one-sided where the edge may be hidden: the model may reach further out
            r = np.where(flags, np.maximum(0.0, r * sign), r)
            r = fs * np.sign(r) * np.sqrt(2 * (np.sqrt(1 + (r / fs) ** 2) - 1))  # soft-l1
            if drum:
                prior = [(p[2] - pr['l'][0]) / pr['l'][1], (p[3] - pr['h'][0]) / pr['h'][1]]
            else:
                prior = [(p[3] - pr['l'][0]) / pr['l'][1], (p[4] - pr['w'][0]) / pr['w'][1],
                         (p[5] - pr['h'][0]) / pr['h'][1], math.sin(2 * p[2]) / cfg['yaw_sigma']]
            return np.concatenate([r.ravel(), prior])

        lo = [-np.inf, -np.inf, 0.2, 0.1] if drum else [-np.inf, -np.inf, -np.inf, 0.2, 0.2, 0.1]
        hi = [np.inf, np.inf, 1.5, 2.5] if drum else [np.inf, np.inf, np.inf, 2.5, 2.5, 2.5]
        starts = [np.clip(self.p, np.array(lo) + 1e-6, np.array(hi) - 1e-6)]
        if self.hits <= cfg['multistart_hits'] or self._cut(obs[-1][1]):
            # one box, or a box cut by the image, leaves the range open: try a fan of places
            cand = self._candidates(obs[-1][0], obs[-1][1])
            cost = [float(np.sum(res(c) ** 2)) for c in cand]
            for i in np.argsort(cost)[:2]:
                starts.append(cand[i])
        if not drum and self.hits % cfg['flip_every'] == 0:
            # the footprint turned a quarter: same silhouette family, another minimum
            x, y, yaw, l, w, h = starts[0]
            starts.append(np.array([x, y, yaw + math.pi / 2, w, l, h]))
            starts.append(np.array([x, y, yaw + math.pi / 2, l, w, h]))
            if cfg['snap_start']:   # and squared up with the building
                starts.append(np.array([x, y, round(yaw / (math.pi / 2)) * math.pi / 2, l, w, h]))
        best = None
        for n, p0 in enumerate(starts):
            try:
                sol = least_squares(res, p0, bounds=(lo, hi), x_scale='jac', max_nfev=40)
            except Exception:
                continue
            # another minimum has to be clearly better than the one the track is in
            margin = cfg['switch_margin'] if (n > 0 and self.hits > cfg['multistart_hits']) else 1e-6
            if best is None or sol.cost < best.cost - margin:
                best = sol
        if best is not None:
            self.p = best.x

    def _cut(self, box):
        m = max(3.0, 0.1 * max(box[2] - box[0], box[3] - box[1]))
        return box[0] < m or box[1] < m or box[2] > self.cam.W - 1 - m or box[3] > self.cam.H - 1 - m

    def _candidates(self, pose, box):
        pr = PRIOR[self.cls]
        l, w, h = pr['l'][0], pr['w'][0], pr['h'][0]
        cam_xy = np.array(self._cam_xy(pose))
        us = [0.5 * (box[0] + box[2])]
        ww = box[2] - box[0] + 1
        if box[0] < 3:
            us += [box[0] - 0.5 * ww, box[2] - 0.5 * l / 1.5 * self.cam.fx]
        if box[2] > self.cam.W - 4:
            us += [box[2] + 0.5 * ww, box[0] + 0.5 * l / 1.5 * self.cam.fx]
        out = []
        for u in us:
            # horizontal direction of the pixel column, in the world
            g = self.cam.ray_floor(pose, u, self.cam.H - 1)
            if g is None:
                continue
            d = g[:2] - cam_xy
            d /= np.linalg.norm(d) + 1e-9
            for r in (0.7, 1.0, 1.4, 1.9, 2.5, 3.3, 4.5, 6.0, 8.0, 11.0, 15.0, 20.0):
                c = cam_xy + r * d
                out.append(np.array([c[0], c[1], l, h]) if self.cls == 'drum'
                           else np.array([c[0], c[1], pose[2], l, w, h]))
                if self.cls != 'drum':
                    out.append(np.array([c[0], c[1], 0.0, l, w, h]))
        return out

    def state(self):
        if self.cls == 'drum':
            return self.p[0], self.p[1], None
        x, y, yaw, l, w, h = self.p
        return x, y, (yaw if l >= w else yaw + math.pi / 2)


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


class WorldModel:
    def __init__(self, cam, cfg=CFG):
        self.cam, self.cfg = cam, dict(cfg)
        self.tracks = []
        self.n = {}

    def _new_id(self, cls):
        self.n[cls] = self.n.get(cls, 0) + 1
        return f"{cls}_{self.n[cls]:03d}"

    def person_meas(self, pose, box, prior_xy=None):
        """Floor point under a person's box and its covariance. Feet cut by the image:
        the bearing only, at the range of `prior_xy` (None without one)."""
        cam, cfg = self.cam, self.cfg
        hh = box[3] - box[1] + 1
        ww = box[2] - box[0] + 1
        u = 0.5 * (box[0] + box[2])
        c, s = math.cos(pose[2]), math.sin(pose[2])
        cam_xy = np.array([pose[0] + c * cam.t[0] - s * cam.t[1], pose[1] + s * cam.t[0] + c * cam.t[1]])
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

    def step(self, t, pose, dets):
        cam, cfg = self.cam, self.cfg
        dets = [d for d in dets if d['class'] in PRIOR or d['class'] == 'person']
        boxes = [np.array(d['bbox'], float) for d in dets]
        occ = [occluder_box(d) for d in dets]
        used = [False] * len(dets)
        matched = {}
        # --- static objects: match on predicted box --------------------------------
        statics = [k for k in self.tracks if k.cls != 'person']
        preds = {k.id: k.predict(pose) for k in statics}
        for cls in PRIOR:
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
            for a, b in zip(ra, rb):
                if C[a, b] >= (cfg['gate'] if T[a].hits >= cfg['young_hits'] else cfg['gate_young']):
                    matched[T[a].id] = Dn[b]
                    used[Dn[b]] = True
        # --- people: match on the floor --------------------------------------------
        people = [k for k in self.tracks if k.cls == 'person']
        for k in people:
            k.advance(t)
        Dn = [i for i, d in enumerate(dets) if d['class'] == 'person']
        meas = {i: self.person_meas(pose, boxes[i]) for i in Dn}
        # tracks seen lately take their boxes first; a person long out of sight is offered
        # only what is left and is not a second box on someone already matched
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
                    m = meas[i] if meas[i] is not None else self.person_meas(pose, boxes[i], k.x[:2])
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
            for a, b in zip(ra, rb):
                if C[a, b] < 1e5:
                    k, i = group[a], free[b]
                    used[i] = True
                    matched[k.id] = i
                    if group is stale and k.confirmed:
                        k.hold(t)   # one box is not yet a return: keep the old state at hand
                    k.update(M[a, b][0], M[a, b][1], t)
        for k in people:
            k.settle(t)
        # --- static updates, with edges that a nearer thing may hide made one-sided --
        for k in statics:
            if k.id not in matched:
                continue
            i = matched[k.id]
            others = [occ[j] for j in range(len(dets)) if j != i]
            others += [preds[o.id] for o in statics if o.id != k.id and o.id not in matched
                       and o.confirmed and not np.isnan(preds[o.id][0])]
            k.add(pose, boxes[i], occlusion_flags(boxes[i], others, cfg), t)
            k.fit()
        # --- births -----------------------------------------------------------------
        for i, d in enumerate(dets):
            if used[i]:
                continue
            if any(j != i and (used[j] or dets[j]['confidence'] > d['confidence']) and dets[j]['class'] == d['class']
                   and iou(boxes[j], boxes[i])[0] > cfg['dup_iou'] for j in range(len(dets))):
                continue   # a second box on an object
            if d['class'] == 'person':
                if meas.get(i) is None:
                    continue
                k = PersonTrack(self._new_id('person'), cam, cfg, meas[i][0], meas[i][1], t)
                k.t = t
            else:
                k = StaticTrack(self._new_id(d['class']), d['class'], cam, cfg, pose, boxes[i], t)
                others = [occ[j] for j in range(len(dets)) if j != i]
                k.add(pose, boxes[i], occlusion_flags(boxes[i], others, cfg), t)
                k.fit()
            k.conf0 = d['confidence']
            self.tracks.append(k)
            matched[k.id] = i
        # --- one object tracked twice: fold the newer track into the older ---------------
        statics = [k for k in self.tracks if k.cls != 'person']
        gone = set()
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
        self.tracks = [k for k in self.tracks if k.id not in gone]
        # --- one person tracked twice (never boxed in the same image lately) ----------------
        people = [k for k in self.tracks if k.cls == 'person' and k.hits >= cfg['person_confirm']]
        gone = set()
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
        self.tracks = [k for k in self.tracks if k.id not in gone]
        # --- confirm / drop ---------------------------------------------------------
        keep = []
        for k in self.tracks:
            if not k.confirmed:
                if k.hits >= (cfg['person_confirm'] if k.cls == 'person' else cfg['confirm_hits']):
                    k.confirmed = True
                elif (t - k.born) * 1e-9 > (cfg['tentative_ttl'] + (2 if k.cls == 'person' else 0)) * 0.1 + 0.05:
                    continue
            keep.append(k)
        self.tracks = keep
        self.matched_now = set(matched)

    def snapshot(self, t, pose):
        c, s = math.cos(pose[2]), math.sin(pose[2])
        objs = []
        for k in self.tracks:
            if not (k.confirmed or k.hits >= self.cfg['report_hits']
                    or (k.born == t and k.conf0 >= self.cfg['report_conf'])):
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


def run(inp, cfg=CFG):
    cal = json.load(open(f'{inp}/calibration.json'))
    cam = Camera(cal)
    poses = {}
    for l in open(f'{inp}/robot_poses.jsonl'):
        p = json.loads(l)
        q = p['orientation_xyzw']
        poses[p['timestamp_ns']] = (p['position_m'][0], p['position_m'][1], 2 * math.atan2(q[2], q[3]))
    pt = np.array(sorted(poses))

    def pose_at(t):
        if t in poses:
            return poses[t]
        i = int(np.searchsorted(pt, t))
        i = min(max(i, 1), len(pt) - 1)
        a, b = poses[pt[i - 1]], poses[pt[i]]
        f = (t - pt[i - 1]) / (pt[i] - pt[i - 1])
        dy = (b[2] - a[2] + math.pi) % (2 * math.pi) - math.pi
        return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]), a[2] + f * dy)

    dets = [json.loads(l) for l in open(f'{inp}/detections.jsonl')]
    ev = json.load(open(f'{inp}/evaluation_timestamps.json'))['timestamps_ns']
    wm = WorldModel(cam, cfg)
    out = []
    di = 0
    for t in ev:
        while di < len(dets) and dets[di]['timestamp_ns'] <= t:
            d = dets[di]
            wm.step(d['timestamp_ns'], pose_at(d['timestamp_ns']), d['detections'])
            di += 1
        for k in wm.tracks:
            if k.cls == 'person':
                k.advance(t)
        out.append(wm.snapshot(t, pose_at(t)))
    return out, wm


if __name__ == '__main__':
    inp, dst = sys.argv[1], sys.argv[2]
    out, _ = run(inp)
    with open(dst, 'w') as f:
        for o in out:
            f.write(json.dumps(o) + '\n')
