"""Per box of a track: the segmented mask and the two don't-care masks, and the image
scores of a candidate over a set of such views.

The mask and the causal don't-care use the image, the box and the solver's own state
at that image. The true don't-care and the proxy mask use ground truth (analysis only).
"""
from __future__ import annotations

import math
import time

import cv2
import numpy as np

import shapes
from common import PARAMS, true_params
from segment import segment
from worldmodel.geometry import ring_of

DC = PARAMS['dont_care']
EDGE = PARAMS['edges']
N_BINS = 18


def _dilate(mask: np.ndarray, r: int) -> np.ndarray:
    if not mask.any():
        return mask
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(mask.astype(np.uint8), k).astype(bool)


def causal_occluders(states_t: list, own_id: str, own_ring, cam_xy) -> list:
    """(ring, height) of the solver's confirmed tracks nearer to the camera than its target estimate."""
    limit = shapes.nearest_distance(own_ring, cam_xy)
    out = []
    for s in states_t:
        if s['id'] == own_id or not s['confirmed']:
            continue
        if s['cls'] == 'person':
            ring, h = shapes.cylinder_ring(s['x'][0], s['x'][1], DC['person_diameter_m']), DC['person_height_m']
        else:
            ring, h = ring_of(s['cls'], np.array(s['p'], float))
        if shapes.nearest_distance(ring, cam_xy) < limit:
            out.append((ring, h))
    return out


def true_occluders(variant, gid: str, t: int, cam_xy) -> list:
    own = variant.truth[gid]
    limit = shapes.nearest_distance(ring_of(own['class'], true_params(own))[0], cam_xy)
    out = []
    for other, o in variant.truth.items():
        if other == gid or o['moving']:
            continue
        ring, h = ring_of(o['class'], true_params(o))
        if shapes.nearest_distance(ring, cam_xy) < limit:
            out.append((ring, h))
    for x, y in variant.person_xy(t):
        ring = shapes.cylinder_ring(x, y, DC['person_diameter_m'])
        if shapes.nearest_distance(ring, cam_xy) < limit:
            out.append((ring, DC['person_height_m']))
    return out


class ImageStore:
    """Images and their edge maps, loaded once."""

    def __init__(self, variant):
        self.variant, self._img, self._edge = variant, {}, {}

    def image(self, t):
        if t not in self._img:
            self._img[t] = cv2.imread(str(self.variant.images[t]))
        return self._img[t]

    def support(self, t, b: int):
        """Pixels within ``match_px`` of an image edge whose gradient lies within
        ``orientation_deg`` of the direction of bin ``b``."""
        if t not in self._edge:
            gray = cv2.cvtColor(self.image(t), cv2.COLOR_BGR2GRAY)
            canny = cv2.Canny(gray, EDGE['canny_low'], EDGE['canny_high']) > 0
            gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0)
            gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1)
            angle = np.degrees(np.arctan2(gy, gx)) % 180
            self._edge[t] = (canny, angle, {})
        canny, angle, maps = self._edge[t]
        if b not in maps:
            centre = (b + 0.5) * 180 / N_BINS
            diff = np.abs((angle - centre + 90) % 180 - 90)
            maps[b] = _dilate(canny & (diff <= EDGE['orientation_deg']), EDGE['match_px'])
        return maps[b]


def build_view(variant, store, states, gid: str, track: str, obs: dict, timing: dict) -> dict:
    """Mask, window and don't-care masks of one box of the track."""
    cam = variant.cam
    t, box, pose = obs['t'], obs['box'], obs['pose']
    image = store.image(t)
    start = time.perf_counter()
    mask, window = segment(image, box, PARAMS['segmentation'])
    timing['segment_s'] += time.perf_counter() - start
    Rcw, tcw = cam.cam_from_world(pose)
    Rcw, tcw = Rcw[0], tcw[0]
    cam_xy = np.array(cam.cam_xy(pose))
    own = variant.truth[gid]
    shape = (window[3] - window[1] + 1, window[2] - window[0] + 1)

    def cover(occluders):
        out = np.zeros(shape, bool)
        for ring, h in occluders:
            out |= shapes.fill(shapes.silhouette(cam, Rcw, tcw, ring, h), window)
        return _dilate(out, DC['dilate_px'])

    start = time.perf_counter()
    est_ring = ring_of(own['class'], obs['p_then'])[0]
    causal = causal_occluders(states[t], track, est_ring, cam_xy)
    dc_causal = cover(causal)
    timing['dontcare_s'] += time.perf_counter() - start
    occ_true = true_occluders(variant, gid, t, cam_xy)
    dc_true = cover(occ_true)
    # proxy for the true visible mask: true silhouette less true nearer silhouettes (not dilated)
    ring, h = ring_of(own['class'], true_params(own))
    proxy = shapes.fill(shapes.silhouette(cam, Rcw, tcw, ring, h), window)
    for r, hh in occ_true:
        proxy &= ~shapes.fill(shapes.silhouette(cam, Rcw, tcw, r, hh), window)
    boxed = np.zeros(shape, bool)
    boxed[max(0, int(box[1]) - window[1]):int(box[3]) - window[1] + 1,
          max(0, int(box[0]) - window[0]):int(box[2]) - window[0] + 1] = True
    full_true = shapes.fill(shapes.silhouette(cam, Rcw, tcw, ring, h), window)
    return {'t': t, 'box': box, 'pose': pose, 'Rcw': Rcw, 'tcw': tcw, 'window': window, 'mask': mask,
            'dc_causal': dc_causal, 'dc_true': dc_true, 'causal_occluders': causal, 'proxy': proxy,
            'proxy_iou': _iou(mask, proxy), 'boxrect_iou': _iou(boxed, proxy),
            'true_hidden_share': 1 - proxy.sum() / max(1, full_true.sum())}


def _iou(a, b, valid=None):
    if valid is not None:
        a, b = a & valid, b & valid
    union = (a | b).sum()
    return float((a & b).sum() / union) if union else float('nan')


# ---- scores of one candidate in one view -------------------------------------------------

def silhouette_scores(cam, view, ring, h) -> tuple:
    """(S1, S2, S3): silhouette IoU with nothing, the causal and the true occluders left out."""
    pred = shapes.fill(shapes.silhouette(cam, view['Rcw'], view['tcw'], ring, h), view['window'])
    out = []
    for dc in (None, view['dc_causal'], view['dc_true']):
        valid = np.ones_like(pred) if dc is None else ~dc
        if (view['mask'] & valid).sum() < DC['min_valid_pixels']:
            out.append(float('nan'))
        else:
            out.append(_iou(pred, view['mask'], valid))
    return tuple(out)


def _samples(segments, view, width, height):
    """Points every few pixels along the segments, inside the image and window and outside
    the causal don't-care, with the orientation bin of each segment's normal."""
    pts, bins = [], []
    x0, y0, x1, y1 = view['window']
    for a, b in segments:
        d = b - a
        length = float(np.hypot(*d))
        if length < 1:
            continue
        # cut long off-image segments before sampling
        n = min(int(length / EDGE['sample_step_px']) + 1, 2000)
        f = (np.arange(n) + 0.5) / n
        p = a + f[:, None] * d
        normal = math.degrees(math.atan2(d[0], -d[1])) % 180
        pts.append(p)
        bins.append(np.full(n, int(normal / (180 / N_BINS)) % N_BINS))
    if not pts:
        return np.zeros((0, 2), int), np.zeros(0, int)
    p, bins = np.concatenate(pts), np.concatenate(bins)
    q = np.rint(p).astype(int)
    keep = ((q[:, 0] >= max(2, x0)) & (q[:, 0] <= min(width - 3, x1))
            & (q[:, 1] >= max(2, y0)) & (q[:, 1] <= min(height - 3, y1)))
    q, bins = q[keep], bins[keep]
    keep = ~view['dc_causal'][q[:, 1] - y0, q[:, 0] - x0]
    return q[keep], bins[keep]


def edge_score(cam, store, view, segments) -> float:
    q, bins = _samples(segments, view, cam.W, cam.H)
    if len(q) < 20:
        return float('nan')
    hit = 0
    for b in np.unique(bins):
        m = bins == b
        hit += int(store.support(view['t'], int(b))[q[m, 1], q[m, 0]].sum())
    return hit / len(q)


def edge_scores(cam, store, view, ring, h) -> tuple:
    """(S4 outline, S5 all visible box edges)."""
    hull = shapes.silhouette(cam, view['Rcw'], view['tcw'], ring, h)
    outline = list(zip(hull, np.roll(hull, -1, 0))) if len(hull) >= 3 else []
    return (edge_score(cam, store, view, outline),
            edge_score(cam, store, view, shapes.visible_edges(cam, view['Rcw'], view['tcw'], ring, h)))


GRID = 7


def surface_points(ring, h):
    """World points on the top and the four sides, in box-fixed places, and the face of each."""
    W = shapes.prism_points(ring, h)
    f = (np.arange(GRID) + 0.5) / GRID
    a, b = np.meshgrid(f, f)
    a, b = a.ravel()[:, None], b.ravel()[:, None]
    pts, face, normals, centres = [], [], [], []
    middle = W.mean(0)
    for k, idx in enumerate(shapes.FACES):
        p0, p1, p2, p3 = W[list(idx)]
        pts.append((1 - b) * ((1 - a) * p0 + a * p1) + b * ((1 - a) * p3 + a * p2))
        c = W[list(idx)].mean(0)
        n = np.cross(p1 - p0, p3 - p0)
        normals.append(n if n @ (c - middle) > 0 else -n)
        centres.append(c)
        face.append(np.full(GRID * GRID, k))
    return np.concatenate(pts), np.concatenate(face), np.array(normals), np.array(centres)


def photometric_samples(cam, store, view, surface):
    """Per surface point of one view: colour, usable (faces the camera, in the window, not
    don't-care) and inside the segmented mask."""
    pts, face, normals, centres = surface
    eye = -view['Rcw'].T @ view['tcw']
    front = ((eye - centres) * normals).sum(1) > 0
    P = pts @ view['Rcw'].T + view['tcw']
    z = np.where(P[:, 2] > shapes.NEAR, P[:, 2], np.nan)
    u = cam.fx * P[:, 0] / z + cam.cx
    v = cam.fy * P[:, 1] / z + cam.cy
    x0, y0, x1, y1 = view['window']
    with np.errstate(invalid='ignore'):
        use = front[face] & (u >= x0) & (u <= x1) & (v >= y0) & (v <= y1)
    ui = np.where(use, np.nan_to_num(u), x0).round().astype(int)
    vi = np.where(use, np.nan_to_num(v), y0).round().astype(int)
    use &= ~view['dc_causal'][vi - y0, ui - x0]
    inside = use & view['mask'][vi - y0, ui - x0]
    colour = store.image(view['t'])[vi, ui].astype(np.float32)
    return colour, use, inside


def photometric_score(samples: list, cap: float = 40.0, min_views: int = 5) -> float:
    """S6: minus the mean colour spread of a surface point across views (higher is better);
    the share of a point's usable views that fall outside the object's mask scores ``cap``."""
    if len(samples) < min_views:
        return float('nan')
    colour = np.stack([s[0] for s in samples])          # views, points, 3
    use = np.stack([s[1] for s in samples])
    inside = np.stack([s[2] for s in samples])
    n_use, n_in = use.sum(0), inside.sum(0)
    ok = n_use >= min_views
    if ok.sum() < 20:
        return float('nan')
    w = inside[..., None]
    count = np.maximum(n_in, 1)[:, None]
    mean = (colour * w).sum(0) / count
    var = (((colour - mean) ** 2) * w).sum(0) / count
    spread = np.minimum(np.sqrt(var.mean(1)), cap)
    spread = np.where(n_in >= 2, spread, cap)
    share_in = n_in / np.maximum(n_use, 1)
    value = share_in * spread + (1 - share_in) * cap
    return -float((value[ok] * n_use[ok]).sum() / n_use[ok].sum())
