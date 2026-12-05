"""Camera model, object footprints and box overlap. Moved unchanged from baseline/solve.py."""
import math

import numpy as np

NEAR = 0.3       # m, near clipping plane of the projection
NCYL = 16        # sides of the polygon that stands for a drum's circle


def footprint(cls):
    if cls == 'drum':
        a = np.arange(NCYL) * 2 * math.pi / NCYL
        return np.stack([0.5 * np.cos(a), 0.5 * np.sin(a)], 1)
    return np.array([[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]])


_EDGES = {}


def _edges(n):
    """Edge table (3n,2) of a prism over an n-sided ring: floor, top and vertical edges."""
    if n not in _EDGES:
        idx = np.arange(n)
        _EDGES[n] = np.concatenate([np.c_[idx, (idx + 1) % n], np.c_[idx + n, (idx + 1) % n + n], np.c_[idx, idx + n]])
    return _EDGES[n]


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

    def cam_xy(self, pose):
        """World x, y of the camera centre."""
        c, s = math.cos(pose[2]), math.sin(pose[2])
        return pose[0] + c * self.t[0] - s * self.t[1], pose[1] + s * self.t[0] + c * self.t[1]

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
        P = np.zeros((2 * n, 3))                                         # 2n,3: floor ring, top ring
        P[:n, :2] = ring
        P[n:, :2] = ring
        P[n:, 2] = h
        Pc = P @ np.transpose(Rcw, (0, 2, 1)) + tcw[:, None, :]          # N,2n,3
        return self._boxes(Pc, _edges(n), shrink)

    def project_prisms(self, Rcw, tcw, rings, heights, shrink=None):
        """Several prisms at once: rings (K,n,2), heights (K,) -> boxes (K,N,4). One pass
        over a K times larger array instead of K calls of ``project_prism``."""
        K, n = rings.shape[0], rings.shape[1]
        P = np.zeros((K, 2 * n, 3))
        P[:, :n, :2] = rings
        P[:, n:, :2] = rings
        P[:, n:, 2] = heights[:, None]
        Pc = P[:, None] @ np.transpose(Rcw, (0, 2, 1))[None] + tcw[None, :, None, :]     # K,N,2n,3
        return self._boxes(Pc.reshape(-1, 2 * n, 3), _edges(n), shrink).reshape(K, len(tcw), 4)

    def _boxes(self, Pc, E, shrink):
        """Camera-frame prism vertices (M,2n,3) and the edge table -> boxes (M,4)."""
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
    """(intersection over union, share of `b` inside `a`) of two inclusive pixel boxes."""
    ix = min(a[2], b[2]) - max(a[0], b[0]) + 1
    iy = min(a[3], b[3]) - max(a[1], b[1]) + 1
    if ix <= 0 or iy <= 0:
        return 0.0, 0.0
    inter = ix * iy
    aa = (a[2] - a[0] + 1) * (a[3] - a[1] + 1)
    ab = (b[2] - b[0] + 1) * (b[3] - b[1] + 1)
    return inter / (aa + ab - inter), inter / ab
