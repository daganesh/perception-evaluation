"""Image-space geometry of one thing hiding another: convex silhouettes, and the
bounding box of a prism's silhouette with other convex silhouettes taken away.

Exact (no pixel grid): the extremes of what is left of the target lie on its own
vertices, on vertices of the occluders or of the image rectangle, or on crossings
of two of their edges; of those points, the ones inside the target and the image
and not strictly inside an occluder bound the visible part. The occluders of a
stored box do not change, so what depends on them alone is prepared once
(``Occluders``), and ``visible_boxes`` does the rest for many boxes at once.
"""
from functools import lru_cache

import numpy as np

from .geometry import NEAR

ON_TARGET = 1e-7     # px a point may lie outside the target or the image and still count
IN_OCCLUDER = 1e-6   # px inside an occluder beyond which a point is hidden


def footprint_distance(ring, point):
    """Distance on the floor from ``point`` to the convex polygon ``ring`` (0 inside)."""
    p = np.asarray(point, float)
    d = np.roll(ring, -1, 0) - ring
    side = d[:, 0] * (p[1] - ring[:, 1]) - d[:, 1] * (p[0] - ring[:, 0])
    if (side >= 0).all() or (side <= 0).all():
        return 0.0
    f = np.clip(((p - ring) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
    return float(np.sqrt(((ring + f[:, None] * d - p) ** 2).sum(1).min()))


def convex_hull(points):
    """Monotone chain: the hull's vertices (k, 2), with positive cross product inside;
    empty for fewer than three distinct points."""
    pts = sorted(set(map(tuple, np.asarray(points, float).tolist())))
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
    hull = half(pts) + half(pts[::-1])
    return np.array(hull, float) if len(hull) >= 3 else np.zeros((0, 2))


@lru_cache(maxsize=None)
def prism_edges(n):
    """Vertex index pairs of a prism over an n-gon: floor ring, top ring, uprights."""
    i = np.arange(n)
    E = np.concatenate([np.c_[i, (i + 1) % n], np.c_[i + n, (i + 1) % n + n], np.c_[i, i + n]])
    E.setflags(write=False)
    return E


def prism_vertices(ring, h, z0=0.0):
    n = len(ring)
    P = np.empty((2 * n, 3))
    P[:n, :2] = P[n:, :2] = ring
    P[:n, 2] = z0
    P[n:, 2] = h
    return P


def silhouette(cam, Rcw, tcw, ring, h, z0=0.0):
    """Convex hull of the image of the prism from height ``z0`` to ``h`` (one camera
    pose), cut at the near plane but not at the image rectangle; empty if nothing is
    in front."""
    P = prism_vertices(ring, h, z0) @ Rcw.T + tcw
    E = prism_edges(len(ring))
    a, b = P[E[:, 0]], P[E[:, 1]]
    alive = (a[:, 2] >= NEAR) | (b[:, 2] >= NEAR)
    a, b = a[alive], b[alive]
    if not len(a):
        return np.zeros((0, 2))
    with np.errstate(divide='ignore', invalid='ignore'):
        f = ((NEAR - a[:, 2]) / (b[:, 2] - a[:, 2]))[:, None]
    cut = a + np.where(np.isfinite(f), f, 0.0) * (b - a)
    q = np.concatenate([np.where((a[:, 2] < NEAR)[:, None], cut, a), np.where((b[:, 2] < NEAR)[:, None], cut, b)])
    return convex_hull(np.c_[cam.fx * q[:, 0] / q[:, 2] + cam.cx, cam.fy * q[:, 1] / q[:, 2] + cam.cy])


def _edges(poly):
    """(k, 4): each edge of a polygon as x0, y0, x1, y1."""
    return np.concatenate([poly, np.roll(poly, -1, 0)], 1)


def _cross_points(a, b):
    """Segments ``a`` (..., i, 4) against ``b`` (..., j, 4): points (..., i, j, 2) and
    which of them are proper crossings."""
    p, r = a[..., :, None, :2], (a[..., :, None, 2:] - a[..., :, None, :2])
    q, s = b[..., None, :, :2], (b[..., None, :, 2:] - b[..., None, :, :2])
    den = r[..., 0] * s[..., 1] - r[..., 1] * s[..., 0]
    d = q - p
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (d[..., 0] * s[..., 1] - d[..., 1] * s[..., 0]) / den
        u = (d[..., 0] * r[..., 1] - d[..., 1] * r[..., 0]) / den
    ok = (np.abs(den) > 1e-12) & (t >= 0) & (t <= 1) & (u >= 0) & (u <= 1)
    return p + np.where(ok, t, 0.0)[..., None] * r, ok


def _halfplanes(edges, sign):
    """(..., 3): nx, ny, c with nx*x + ny*y + c = distance inside the edge (px);
    ``sign`` +1 where the inside has a positive cross product. A zero edge gives nan."""
    dx, dy = edges[..., 2] - edges[..., 0], edges[..., 3] - edges[..., 1]
    with np.errstate(divide='ignore', invalid='ignore'):
        k = sign / np.hypot(dx, dy)
        nx, ny = -dy * k, dx * k
    return np.stack([nx, ny, -(nx * edges[..., 0] + ny * edges[..., 1])], -1)


def _in_rect(x, y, width, height):
    return (x >= -ON_TARGET) & (x <= width - 1 + ON_TARGET) & (y >= -ON_TARGET) & (y <= height - 1 + ON_TARGET)


def _hidden(points, planes):
    """``points`` (m, 2) against ``planes`` (m, k, v, 3), padded with +inf distance and
    whole absent occluders with -inf: which points lie strictly inside an occluder."""
    d = planes[..., 0] * points[:, None, None, 0] + planes[..., 1] * points[:, None, None, 1] + planes[..., 2]
    return (d > IN_OCCLUDER).all(2).any(1)


class Occluders:
    """The silhouettes that may hide parts of one box, and what follows from them
    alone: their edges with those of the image rectangle, their half planes, and the
    candidate points that do not move with the target."""

    def __init__(self, hulls, width, height):
        self.width, self.height = width, height
        # a silhouette wholly beside the image hides nothing in it
        self.hulls = [h for h in hulls if len(h) >= 3 and h[:, 0].max() > 0 and h[:, 0].min() < width - 1
                      and h[:, 1].max() > 0 and h[:, 1].min() < height - 1]
        rect = np.array([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], float)
        edges = [_edges(h) for h in self.hulls]
        polygons = edges + [_edges(rect)]
        self.cuts = np.concatenate(polygons)
        k, v = len(self.hulls), max((len(h) for h in self.hulls), default=0)
        self.planes = np.zeros((k, v, 3))
        self.planes[..., 2] = np.inf
        for n, e in enumerate(edges):
            self.planes[n, :len(e)] = _halfplanes(e, 1.0)
        points = [rect, *self.hulls]
        for n, a in enumerate(polygons):
            for b in polygons[n + 1:]:
                x, ok = _cross_points(a, b)
                points.append(x[ok])
        points = np.concatenate(points)
        points = points[_in_rect(points[:, 0], points[:, 1], width, height)]
        if k:
            points = points[~_hidden(points, np.broadcast_to(self.planes, (len(points), *self.planes.shape)))]
        self.points = points


class Stack:
    """Several boxes' ``Occluders``, padded to common array shapes."""

    def __init__(self, occluders):
        n = len(occluders)
        self.width, self.height = occluders[0].width, occluders[0].height
        c = max(len(o.cuts) for o in occluders)
        f = max(len(o.points) for o in occluders)
        k = max(len(o.hulls) for o in occluders)
        v = max(o.planes.shape[1] for o in occluders)
        self.cuts = np.zeros((n, c, 4))                  # a zero segment crosses nothing
        self.points = np.zeros((n, f, 2))
        self.has_point = np.zeros((n, f), bool)
        self.planes = np.zeros((n, k, v, 3))
        self.planes[..., 2] = -np.inf                    # an absent occluder hides nothing
        for i, o in enumerate(occluders):
            self.cuts[i, :len(o.cuts)] = o.cuts
            self.points[i, :len(o.points)] = o.points
            self.has_point[i, :len(o.points)] = True
            a, b = o.planes.shape[:2]
            self.planes[i, :a] = [0.0, 0.0, np.inf]      # pads a polygon with fewer edges
            self.planes[i, :a, :b] = o.planes


def _target_edges(cam, Rcw, tcw, ring, h):
    """The edges of each pose's silhouette: (N, e, 4), which are real (N, e), and a
    point inside each silhouette (N, 2)."""
    n = len(ring)
    P = prism_vertices(ring, h)
    Pc = P @ np.transpose(Rcw, (0, 2, 1)) + tcw[:, None, :]
    ahead = (Pc[..., 2] >= NEAR).all(1)
    with np.errstate(divide='ignore', invalid='ignore'):
        uv = np.stack([cam.fx * Pc[..., 0] / Pc[..., 2] + cam.cx, cam.fy * Pc[..., 1] / Pc[..., 2] + cam.cy], -1)
    # a convex solid's outline: the edges between a face turned to the camera and one turned away
    eye = -(np.transpose(Rcw, (0, 2, 1)) @ tcw[:, :, None])[:, :, 0]
    d = np.roll(ring, -1, 0) - ring
    side = ((eye[:, None, 0] - ring[None, :, 0]) * d[None, :, 1]
            - (eye[:, None, 1] - ring[None, :, 1]) * d[None, :, 0]) > 0
    top = (eye[:, 2] > h)[:, None]
    below = (eye[:, 2] < 0)[:, None]
    outline = np.concatenate([side != below, side != top, side != np.roll(side, 1, 1)], 1) & ahead[:, None]
    E = prism_edges(n)
    order = np.argsort(~outline, axis=1, kind='stable')[:, :max(1, int(outline.sum(1).max()))]
    real = np.take_along_axis(outline, order, 1)
    rows = np.arange(len(Rcw))[:, None]
    edges = np.concatenate([uv[rows, E[order, 0]], uv[rows, E[order, 1]]], -1)
    edges = np.where(real[..., None], edges, 0.0)
    with np.errstate(invalid='ignore'):
        inside = np.where(ahead[:, None], uv.mean(1), 0.0)
    # rarely: a prism reaching behind the near plane, cut one pose at a time
    for i in np.flatnonzero(~ahead):
        hull = silhouette(cam, Rcw[i], tcw[i], ring, h)
        if not len(hull):
            continue
        if len(hull) > edges.shape[1]:
            grow = len(hull) - edges.shape[1]
            edges = np.pad(edges, ((0, 0), (0, grow), (0, 0)))
            real = np.pad(real, ((0, 0), (0, grow)))
        edges[i, :len(hull)] = _edges(hull)
        real[i, :len(hull)] = True
        inside[i] = hull.mean(0)
    return edges, real, inside


def visible_boxes(cam, Rcw, tcw, ring, h, stack):
    """For each of N camera poses: the box (xmin, ymin, xmax, ymax) of the part of the
    prism's silhouette inside the image and outside that box's occluders; nan where
    nothing is left."""
    N = len(Rcw)
    edges, real, inside = _target_edges(cam, Rcw, tcw, ring, h)
    towards = ((edges[..., 2] - edges[..., 0]) * (inside[:, None, 1] - edges[..., 1])
               - (edges[..., 3] - edges[..., 1]) * (inside[:, None, 0] - edges[..., 0]))
    planes = _halfplanes(edges, np.where(towards >= 0, 1.0, -1.0))
    use = real & np.isfinite(planes).all(-1)
    low = np.full((N, 2), np.inf)
    high = np.full((N, 2), -np.inf)

    def take(rows, points):
        """Points on the target: those in the image and not hidden bound the visible part."""
        keep = _in_rect(points[:, 0], points[:, 1], stack.width, stack.height)
        rows, points = rows[keep], points[keep]
        if stack.planes.shape[1] and len(points):
            keep = ~_hidden(points, stack.planes[rows])
            rows, points = rows[keep], points[keep]
        np.minimum.at(low, rows, points)
        np.maximum.at(high, rows, points)

    rows, e = np.nonzero(use)
    take(np.concatenate([rows, rows]), np.concatenate([edges[rows, e, :2], edges[rows, e, 2:]]))
    crossings, ok = _cross_points(edges, stack.cuts)
    rows, e, c = np.nonzero(ok & use[:, :, None])
    take(rows, crossings[rows, e, c])
    # the points that stay put (already in the image and not hidden): those on the target
    fixed = np.where(use[..., None], planes, 0.0)
    with np.errstate(invalid='ignore'):
        depth = (stack.points[:, :, None, 0] * fixed[:, None, :, 0]
                 + stack.points[:, :, None, 1] * fixed[:, None, :, 1] + fixed[:, None, :, 2])
    on = stack.has_point & (depth >= -ON_TARGET).all(2) & use.any(1)[:, None]
    rows, f = np.nonzero(on)
    np.minimum.at(low, rows, stack.points[rows, f])
    np.maximum.at(high, rows, stack.points[rows, f])
    box = np.concatenate([low, high], 1)
    box[~np.isfinite(box).all(1)] = np.nan
    return box
