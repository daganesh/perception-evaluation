"""Image-space geometry of the candidate prisms: silhouette hull, masks, visible edges,
and the bounding box of a silhouette with other convex silhouettes taken away.

Pure geometry; no ground truth.
"""
from __future__ import annotations

import math

import numpy as np

NEAR = 0.3

# box vertices: 0-3 floor, 4-7 top, in the order of the footprint corners
FACES = ((4, 5, 6, 7),                                   # top
         (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
EDGES = tuple((i, (i + 1) % 4) for i in range(4)) + tuple((i + 4, (i + 1) % 4 + 4) for i in range(4)) + \
    tuple((i, i + 4) for i in range(4))


def prism_points(ring: np.ndarray, h: float) -> np.ndarray:
    n = len(ring)
    return np.concatenate([np.c_[ring, np.zeros(n)], np.c_[ring, np.full(n, h)]])


def project_segment(cam, a, b):
    """Two camera-frame points -> the pixel segment in front of the near plane, or None."""
    if a[2] < NEAR and b[2] < NEAR:
        return None
    if a[2] < NEAR:
        a = a + (NEAR - a[2]) / (b[2] - a[2]) * (b - a)
    elif b[2] < NEAR:
        b = b + (NEAR - b[2]) / (a[2] - b[2]) * (a - b)
    return (np.array([cam.fx * a[0] / a[2] + cam.cx, cam.fy * a[1] / a[2] + cam.cy]),
            np.array([cam.fx * b[0] / b[2] + cam.cx, cam.fy * b[1] / b[2] + cam.cy]))


def convex_hull(points: np.ndarray) -> np.ndarray:
    """Monotone chain; counterclockwise in (u, v) coordinates (positive cross inside)."""
    pts = sorted(map(tuple, points))
    if len(pts) < 3:
        return np.zeros((0, 2))

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return np.array(half(pts) + half(pts[::-1]), float)


def silhouette(cam, Rcw, tcw, ring: np.ndarray, h: float) -> np.ndarray:
    """Convex hull (k, 2) of the prism's image, not clipped to the image; empty if behind."""
    n = len(ring)
    P = prism_points(ring, h) @ Rcw.T + tcw
    if (P[:, 2] >= NEAR).all():
        return convex_hull(np.c_[cam.fx * P[:, 0] / P[:, 2] + cam.cx, cam.fy * P[:, 1] / P[:, 2] + cam.cy])
    edges = [(i, (i + 1) % n) for i in range(n)] + [(i + n, (i + 1) % n + n) for i in range(n)] + \
        [(i, i + n) for i in range(n)]
    pts = []
    for i, j in edges:
        s = project_segment(cam, P[i], P[j])
        if s is not None:
            pts += list(s)
    return convex_hull(np.array(pts)) if pts else np.zeros((0, 2))


def fill(hull: np.ndarray, window) -> np.ndarray:
    """Boolean mask over ``window`` (x0, y0, x1, y1 inclusive) of the pixel centres inside."""
    x0, y0, x1, y1 = window
    out = np.zeros((y1 - y0 + 1, x1 - x0 + 1), bool)
    if len(hull) < 3:
        return out
    lo = np.maximum(np.floor(hull.min(0)).astype(int), (x0, y0))
    hi = np.minimum(np.ceil(hull.max(0)).astype(int), (x1, y1))
    if (hi < lo).any():
        return out
    u = np.arange(lo[0], hi[0] + 1, dtype=float)
    v = np.arange(lo[1], hi[1] + 1, dtype=float)[:, None]
    inside = np.ones((len(v), len(u)), bool)
    for a, b in zip(hull, np.roll(hull, -1, 0)):
        inside &= (b[0] - a[0]) * (v - a[1]) - (b[1] - a[1]) * (u - a[0]) >= 0
    out[lo[1] - y0:hi[1] - y0 + 1, lo[0] - x0:hi[0] - x0 + 1] = inside
    return out


def nearest_distance(ring: np.ndarray, point) -> float:
    """Distance on the floor from ``point`` to the polygon ``ring`` (0 inside)."""
    return float(np.linalg.norm(nearest_point(ring, point) - np.asarray(point, float)))


def nearest_point(ring: np.ndarray, point) -> np.ndarray:
    p = np.asarray(point, float)
    a, b = ring, np.roll(ring, -1, 0)
    d = b - a
    f = np.clip(((p - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
    q = a + f[:, None] * d
    side = d[:, 0] * (p[1] - a[:, 1]) - d[:, 1] * (p[0] - a[:, 0])
    if (side >= 0).all() or (side <= 0).all():
        return p
    return q[np.argmin(((q - p) ** 2).sum(1))]


def visible_edges(cam, Rcw, tcw, ring: np.ndarray, h: float) -> list:
    """Pixel segments of the edges of a box (4-corner ring) that bound a face turned to the camera."""
    W = prism_points(ring, h)
    P = W @ Rcw.T + tcw
    eye = -Rcw.T @ tcw
    centre = W.mean(0)
    front = []
    for f in FACES:
        c = W[list(f)].mean(0)
        normal = np.cross(W[f[1]] - W[f[0]], W[f[2]] - W[f[0]])
        if normal @ (c - centre) < 0:
            normal = -normal
        front.append(normal @ (eye - c) > 0)
    out = []
    for i, j in EDGES:
        if any(front[k] and i in f and j in f for k, f in enumerate(FACES)):
            s = project_segment(cam, P[i], P[j])
            if s is not None:
                out.append(s)
    return out


# ---- the visible part of a silhouette ------------------------------------------------------

def clip_to_rect(poly: np.ndarray, width: int, height: int) -> np.ndarray:
    """Sutherland-Hodgman clip of a polygon to the pixel rectangle."""
    out = [tuple(p) for p in poly]
    for axis, limit, below in ((0, 0.0, False), (0, width - 1.0, True), (1, 0.0, False), (1, height - 1.0, True)):
        new = []
        for k, p in enumerate(out):
            q = out[k - 1]
            pin = p[axis] <= limit if below else p[axis] >= limit
            qin = q[axis] <= limit if below else q[axis] >= limit
            if pin != qin:
                f = (limit - q[axis]) / (p[axis] - q[axis])
                new.append((q[0] + f * (p[0] - q[0]), q[1] + f * (p[1] - q[1])))
            if pin:
                new.append(p)
        out = new
        if not out:
            break
    return np.array(out, float).reshape(-1, 2)


def _intersections(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Crossing points of the edges of two polygons."""
    p, r = a[:, None, :], (np.roll(a, -1, 0) - a)[:, None, :]
    q, s = b[None, :, :], (np.roll(b, -1, 0) - b)[None, :, :]
    den = r[..., 0] * s[..., 1] - r[..., 1] * s[..., 0]
    d = q - p
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (d[..., 0] * s[..., 1] - d[..., 1] * s[..., 0]) / den
        u = (d[..., 0] * r[..., 1] - d[..., 1] * r[..., 0]) / den
    ok = (np.abs(den) > 1e-12) & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)
    return (p + np.where(ok, t, 0)[..., None] * r)[ok]


def _inside(points: np.ndarray, hull: np.ndarray, tol: float) -> np.ndarray:
    """Which points lie inside the counterclockwise convex ``hull`` by more than ``tol`` pixels."""
    d = np.roll(hull, -1, 0) - hull
    n = np.maximum(np.linalg.norm(d, axis=1), 1e-12)
    cross = (d[None, :, 0] * (points[:, None, 1] - hull[None, :, 1])
             - d[None, :, 1] * (points[:, None, 0] - hull[None, :, 0])) / n[None, :]
    return (cross > tol).all(1)


def visible_box(target: np.ndarray, occluders: list):
    """Bounding box of the convex ``target`` polygon minus the convex ``occluders``
    (all counterclockwise), or None if nothing is left. Exact: the extremes of the
    remainder lie on vertices of the polygons or on crossings of their edges."""
    if len(target) < 3:
        return None
    pts = [target]
    for k, o in enumerate(occluders):
        pts.append(o[_inside(o, target, -1e-7)])
        pts.append(_intersections(target, o))
        for other in occluders[k + 1:]:
            x = _intersections(o, other)
            pts.append(x[_inside(x, target, -1e-7)] if len(x) else x)
    pts = np.concatenate([x.reshape(-1, 2) for x in pts])
    keep = np.ones(len(pts), bool)
    for o in occluders:
        keep &= ~_inside(pts, o, 1e-6)
    if not keep.any():
        return None
    pts = pts[keep]
    return np.r_[pts.min(0), pts.max(0)]


def cylinder_ring(x: float, y: float, diameter: float, n: int = 16) -> np.ndarray:
    a = np.arange(n) * 2 * math.pi / n
    return np.stack([x + 0.5 * diameter * np.cos(a), y + 0.5 * diameter * np.sin(a)], 1)
