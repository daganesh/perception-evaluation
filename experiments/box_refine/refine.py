"""Refinement of one detection box from the image: masks (GrabCut, SAM 2.1), the shared
post-processing to a box, and the corner / face reconstruction of box-shaped objects.

Uses the image, the detection box, the person boxes of the same image and (for the
single-view yaw only) the calibration and the input robot pose. No ground truth.
"""
from __future__ import annotations

import math

import cv2
import numpy as np

from common import PARAMS
from segment import segment as grabcut_segment, windows

cv2.setNumThreads(1)
POST = PARAMS['post']
CORN = PARAMS['corners']


# ---- region of interest and masks -----------------------------------------------------

def roi_of(box, W: int, H: int):
    """Inclusive region of interest, as GrabCut's (the box widened 8%, 12% below, + 3 px)."""
    return windows(box, W, H, PARAMS['grabcut'])[0]


def grabcut_mask(image: np.ndarray, box) -> np.ndarray:
    """Full-image boolean mask from the reference GrabCut."""
    H, W = image.shape[:2]
    sub, window = grabcut_segment(image, box, PARAMS['grabcut'])
    full = np.zeros((H, W), bool)
    full[window[1]:window[3] + 1, window[0]:window[2] + 1] = sub
    return full


class Sam:
    """SAM 2.1, box-prompted; one forward pass per image for all its prompts."""

    def __init__(self):
        import torch
        from transformers import Sam2Model, Sam2Processor
        cfg = PARAMS['sam']
        self.torch = torch
        torch.manual_seed(0)
        self.model = Sam2Model.from_pretrained(cfg['model'], revision=cfg['revision']).eval()
        self.processor = Sam2Processor.from_pretrained(cfg['model'], revision=cfg['revision'])

    def masks(self, image_bgr: np.ndarray, prompts: list) -> list:
        """Full-image boolean masks, one per prompt box [x0, y0, x1, y1]."""
        if not prompts:
            return []
        from PIL import Image
        rgb = Image.fromarray(cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB))
        inp = self.processor(images=rgb, input_boxes=[[[float(v) for v in b] for b in prompts]],
                             return_tensors='pt')
        with self.torch.no_grad():
            out = self.model(**inp, multimask_output=PARAMS['sam']['multimask_output'])
        m = self.processor.post_process_masks(out.pred_masks, inp['original_sizes'])[0]
        return [m[k, 0].numpy().astype(bool) for k in range(len(prompts))]


# ---- mask -> refined box --------------------------------------------------------------

def _inside(point, box, margin: float) -> bool:
    return (box[0] - margin <= point[0] <= box[2] + margin) and (box[1] - margin <= point[1] <= box[3] + margin)


def component(mask: np.ndarray, box, roi) -> np.ndarray:
    """The 8-connected component of ``mask`` (cut to ``roi``) overlapping ``box`` most."""
    cut = np.zeros_like(mask)
    cut[roi[1]:roi[3] + 1, roi[0]:roi[2] + 1] = mask[roi[1]:roi[3] + 1, roi[0]:roi[2] + 1]
    n, lab = cv2.connectedComponents(cut.astype(np.uint8), connectivity=8)
    if n <= 1:
        return np.zeros_like(mask)
    inbox = lab[box[1]:box[3] + 1, box[0]:box[2] + 1]
    overlap = np.bincount(inbox.ravel(), minlength=n)
    area = np.bincount(lab.ravel(), minlength=n)
    overlap[0] = -1
    best = max(range(1, n), key=lambda k: (overlap[k], area[k]))
    if overlap[best] <= 0:
        return np.zeros_like(mask)
    return lab == best


def refine_box(mask: np.ndarray, box, person_boxes: list):
    """(refined inclusive box, per-edge fallback reasons or None, kept component).

    Fallbacks (pre-declared): the whole box if the component is empty or below 25% of the
    box area; an edge if the detection edge is at the image border, the mask is stopped by
    the region-of-interest limit, or the edge's midpoint lies inside a person box."""
    H, W = mask.shape
    roi = roi_of(box, W, H)
    comp = component(mask, box, roi)
    box_area = (box[2] - box[0] + 1) * (box[3] - box[1] + 1)
    if comp.sum() < POST['min_area_share_of_box'] * box_area:
        return list(box), ['empty'] * 4, comp
    vs, us = np.nonzero(comp)
    est = [int(us.min()), int(vs.min()), int(us.max()), int(vs.max())]
    b = POST['border_px']
    at_border = [box[0] <= b, box[1] <= b, box[2] >= W - 1 - b, box[3] >= H - 1 - b]
    limit_inside = [roi[0] > 0, roi[1] > 0, roi[2] < W - 1, roi[3] < H - 1]
    touches = [est[0] <= roi[0], est[1] <= roi[1], est[2] >= roi[2], est[3] >= roi[3]]
    ym, xm = 0.5 * (box[1] + box[3]), 0.5 * (box[0] + box[2])
    mids = [(box[0], ym), (xm, box[1]), (box[2], ym), (xm, box[3])]
    reasons = []
    for e in range(4):
        r = None
        if at_border[e]:
            r = 'border'
        elif touches[e] and limit_inside[e]:
            r = 'roi_limit'
        elif any(_inside(mids[e], p, POST['person_box_margin_px']) for p in person_boxes):
            r = 'person'
        if r is not None:
            est[e] = int(box[e])
        reasons.append(r)
    return est, reasons, comp


# ---- corners and faces ----------------------------------------------------------------

def simplify(comp: np.ndarray) -> np.ndarray | None:
    """Convex hull of the component simplified to 4..6 vertices, (k, 2) float, image order."""
    cs, _ = cv2.findContours(comp.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs:
        return None
    hull = cv2.convexHull(np.concatenate(cs))
    eps = CORN['approx_eps_rel'] * cv2.arcLength(hull, True)
    poly = cv2.approxPolyDP(hull, eps, True)
    for _ in range(60):
        if len(poly) <= CORN['max_vertices']:
            break
        eps *= CORN['approx_eps_growth']
        poly = cv2.approxPolyDP(hull, eps, True)
    if len(poly) < CORN['min_vertices']:
        return None
    return poly.reshape(-1, 2).astype(float)


def _line_hit(p, d, q, e):
    """Intersection of p + s d and q + t e, or None if parallel."""
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-9:
        return None
    w = q - p
    s = (w[0] * e[1] - w[1] * e[0]) / den
    return p + s * d


def _gradient(image: np.ndarray):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32) if image.ndim == 3 else image.astype(np.float32)
    return cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)


def inner_edge(gx, gy, start, direction, length: float):
    """Direction (unit) of the strongest straight edge from ``start`` within the search cone."""
    H, W = gx.shape
    base = math.atan2(direction[1], direction[0])
    best, best_dir = -1.0, direction / np.linalg.norm(direction)
    step = CORN['inner_edge_step_deg']
    for k in range(-CORN['inner_edge_search_deg'], CORN['inner_edge_search_deg'] + 1, step):
        a = base + math.radians(k)
        d = np.array([math.cos(a), math.sin(a)])
        n = np.array([-d[1], d[0]])
        s = np.arange(3.0, max(4.0, length - 3.0), 1.0)
        pts = start[None, :] + s[:, None] * d[None, :]
        u = np.clip(np.rint(pts[:, 0]).astype(int), 0, W - 1)
        v = np.clip(np.rint(pts[:, 1]).astype(int), 0, H - 1)
        score = float(np.mean(np.abs(gx[v, u] * n[0] + gy[v, u] * n[1])))
        if score > best:
            best, best_dir = score, d
    return best_dir


def corners(comp: np.ndarray, image: np.ndarray, cam=None, pose=None):
    """Face corners of a box-shaped object from its mask component, or None (failure).

    Returns dict with 'poly', 'faces' (1 or 2), 'B_left', 'B_right', 'T_left', 'T_right',
    and for two faces 'B_front', 'T_front'; points are (u, v) floats."""
    poly = simplify(comp)
    if poly is None:
        return None
    k = len(poly)
    max_rad = math.radians(CORN['side_edge_max_deg_from_vertical'])
    sides = []
    for i in range(k):
        a, b = poly[i], poly[(i + 1) % k]
        dx, dy = b - a
        if abs(dy) > 0 and math.atan2(abs(dx), abs(dy)) <= max_rad:
            sides.append((0.5 * (a[0] + b[0]), i))
    if len(sides) < 2:
        return None
    left_i, right_i = min(sides)[1], max(sides)[1]
    if left_i == right_i:
        return None

    def ends(i):
        a, b = (i, (i + 1) % k)
        return (a, b) if poly[a][1] > poly[b][1] else (b, a)      # (bottom index, top index)
    lb, lt = ends(left_i)
    rb, rt = ends(right_i)
    # walk from left-bottom to right-bottom the way that avoids left-top
    step = 1 if (lb + 1) % k != lt else -1
    chain, j = [], (lb + step) % k
    while j != rb and len(chain) < k:
        chain.append(j)
        j = (j + step) % k
    if j != rb:
        return None
    BL, BR = poly[lb], poly[rb]
    out = {'poly': poly, 'B_left': BL, 'B_right': BR, 'T_left': poly[lt], 'T_right': poly[rt], 'faces': 1}
    chord = BR - BL
    cn = np.linalg.norm(chord)
    if chain and cn > 0:
        dist = [abs(chord[0] * (poly[j][1] - BL[1]) - chord[1] * (poly[j][0] - BL[0])) / cn for j in chain]
        m = int(np.argmax(dist))
        width = comp.any(0).sum()
        if dist[m] > max(CORN['front_vertex_min_px'], CORN['front_vertex_min_rel_width'] * width):
            BF = poly[chain[m]]
            up = (poly[lt] - BL) / max(np.linalg.norm(poly[lt] - BL), 1e-9) + \
                (poly[rt] - BR) / max(np.linalg.norm(poly[rt] - BR), 1e-9)
            length = 0.5 * (np.linalg.norm(poly[lt] - BL) + np.linalg.norm(poly[rt] - BR))
            gx, gy = _gradient(image)
            d = inner_edge(gx, gy, BF, up, length)
            TF = None
            if cam is not None:
                guess = front_top(cam, pose, BL, BR, BF, poly[lt], poly[rt])
                if guess is not None:
                    TF = BF + ((guess - BF) @ d) * d          # nearest point of the inner-edge line
            if TF is None:
                TF = poly[lt] + (BF - BL)                     # parallelogram completion
            out.update(faces=2, B_front=BF, T_front=TF)
    return out


def _height_above(cam, pose, floor_xy, target) -> float | None:
    """Height (m) of the point above ``floor_xy`` whose projection is nearest to ``target``."""
    zs = np.arange(0.0, 3.0, 0.005)
    best, best_z = None, None
    for z in zs:
        u, v = cam.project_point(pose, (floor_xy[0], floor_xy[1], z))
        dd = (u - target[0]) ** 2 + (v - target[1]) ** 2
        if best is None or dd < best:
            best, best_z = dd, z
    return best_z


def front_top(cam, pose, BL, BR, BF, TL, TR):
    """Projection of the top of the front vertical edge: the front bottom corner on the floor,
    raised by the mean height read off the two outer vertical edges (calibrated camera)."""
    f = [cam.ray_floor(pose, *p) for p in (BL, BR, BF)]
    if any(x is None for x in f):
        return None
    h = 0.5 * (_height_above(cam, pose, f[0], TL) + _height_above(cam, pose, f[1], TR))
    return np.array(cam.project_point(pose, (f[2][0], f[2][1], h)))


def face_quads(c: dict) -> list:
    if c['faces'] == 2:
        return [[c['B_left'], c['B_front'], c['T_front'], c['T_left']],
                [c['B_front'], c['B_right'], c['T_right'], c['T_front']]]
    return [[c['B_left'], c['B_right'], c['T_right'], c['T_left']]]


def poly_box(c: dict) -> list:
    p = c['poly']
    return [int(round(p[:, 0].min())), int(round(p[:, 1].min())), int(round(p[:, 0].max())), int(round(p[:, 1].max()))]


def single_view_yaw(c: dict, cam, pose):
    """(yaw of the longer floor edge or None, axis angle mod pi/2) from the bottom corners."""
    names = ['B_left', 'B_front', 'B_right'] if c['faces'] == 2 else ['B_left', 'B_right']
    floor = [cam.ray_floor(pose, *c[n]) for n in names]
    if any(f is None for f in floor):
        return None, None
    floor = [np.asarray(f)[:2] for f in floor]
    edges = [floor[i + 1] - floor[i] for i in range(len(floor) - 1)]
    lengths = [float(np.linalg.norm(e)) for e in edges]
    e = edges[int(np.argmax(lengths))]
    axis = math.atan2(e[1], e[0]) % (math.pi / 2)
    if c['faces'] == 1:
        return None, axis
    return math.atan2(e[1], e[0]), axis
