"""Ground truth for scoring the refined boxes (ANALYSIS ONLY; never imported by refine.py).

Visible truth box = the true prism's silhouette clipped to the image less the silhouettes
of nearer true objects; per edge whether it is clean, cut by the border or occluded; the
projected face corners of box-shaped objects.
"""
from __future__ import annotations

import math

import numpy as np

import shapes
from common import PARAMS, read_jsonl
from worldmodel.geometry import ring_of

TR = PARAMS['truth']
PERSON_DIAMETER, PERSON_HEIGHT = 1.5, 1.75


class Truth:
    def __init__(self, inputs):
        gt = inputs.session / 'ground_truth'
        self.inputs = inputs
        self.rows = {r['timestamp_ns']: r for r in read_jsonl(gt / 'ground_truth.jsonl')}
        self.assoc = {r['timestamp_ns']: {a['detection_index']: a['gt_id'] for a in r['associations']}
                      for r in read_jsonl(gt / 'detection_associations.jsonl')}

    def gid(self, t, index):
        return self.assoc[t].get(index)

    def objects(self, t) -> dict:
        return {o['gt_id']: o for o in self.rows[t]['objects']}


def prism(obj: dict):
    """(ring, height) of a true object; drums as 32-sided prisms, the person as a cylinder."""
    a, b, h = obj['size_m']
    if obj['class'] == 'person':
        return shapes.cylinder_ring(obj['x'], obj['y'], PERSON_DIAMETER, 16), PERSON_HEIGHT
    if obj['class'] == 'drum':
        n = TR['drum_sides']
        ang = np.arange(n) * 2 * math.pi / n
        return np.array([obj['x'], obj['y']]) + 0.25 * (a + b) * np.stack([np.cos(ang), np.sin(ang)], 1), h
    return ring_of(obj['class'], np.array([obj['x'], obj['y'], obj['yaw'], max(a, b), min(a, b), h]))


def visible_truth(cam, pose, objects: dict, gid: str):
    """dict(full, clipped, visible boxes [u0, v0, u1, v1] (floats), states per edge,
    silhouette hull) for object ``gid``, or None if it is not in front of the camera."""
    Rcw, tcw = cam.cam_from_world(np.array(pose, float))
    Rcw, tcw = Rcw[0], tcw[0]
    cam_xy = cam.cam_xy(pose)
    ring, h = prism(objects[gid])
    hull = shapes.silhouette(cam, Rcw, tcw, ring, h)
    if len(hull) < 3:
        return None
    clipped = shapes.clip_to_rect(hull, cam.W, cam.H)
    if len(clipped) < 3:
        return None
    limit = shapes.nearest_distance(ring, cam_xy)
    occluders = []
    for other, o in objects.items():
        if other == gid:
            continue
        r, hh = prism(o)
        if shapes.nearest_distance(r, cam_xy) < limit:
            s = shapes.silhouette(cam, Rcw, tcw, r, hh)
            if len(s) >= 3:
                occluders.append(s)
    full = np.r_[hull.min(0), hull.max(0)]
    clip_box = np.r_[clipped.min(0), clipped.max(0)]
    vis = shapes.visible_box(clipped, occluders)
    if vis is None:
        return {'full': full, 'clipped': clip_box, 'visible': None, 'states': None, 'hull': hull}
    c = TR['cut_px']
    cut = [full[0] < c, full[1] < c, full[2] > cam.W - 1 - c, full[3] > cam.H - 1 - c]
    states = []
    for e in range(4):
        if cut[e]:
            states.append('cut')
        elif abs(vis[e] - clip_box[e]) > TR['occluded_px']:
            states.append('occluded')
        else:
            states.append('clean')
    return {'full': full, 'clipped': clip_box, 'visible': vis, 'states': states, 'hull': hull}


def signed_errors(est, truth_box) -> list:
    """Per edge (left, top, right, bottom), positive when the estimate is too large there."""
    return [float(truth_box[0] - est[0]), float(truth_box[1] - est[1]),
            float(est[2] - truth_box[2]), float(est[3] - truth_box[3])]


def overshoot(est, clip_box) -> list:
    """Per edge, how far the estimate reaches beyond the unoccluded true edge (>= 0)."""
    return [max(0.0, v) for v in signed_errors(est, clip_box)]


def true_corners(cam, pose, obj: dict):
    """Projected face corners of a box-shaped object: dict like ``refine.corners`` (faces 1 or
    2), or None if not in front of the camera."""
    ring, h = prism(obj)
    Rcw, tcw = cam.cam_from_world(np.array(pose, float))
    Rcw, tcw = Rcw[0], tcw[0]
    P = shapes.prism_points(ring, h) @ Rcw.T + tcw
    if (P[:, 2] < shapes.NEAR).any():
        return None
    uv = np.c_[cam.fx * P[:, 0] / P[:, 2] + cam.cx, cam.fy * P[:, 1] / P[:, 2] + cam.cy]
    cam_xy = np.array(cam.cam_xy(pose))
    centre = ring.mean(0)
    faces = []
    for i in range(4):
        j = (i + 1) % 4
        mid = 0.5 * (ring[i] + ring[j])
        d = ring[j] - ring[i]
        normal = np.array([d[1], -d[0]])
        if normal @ (mid - centre) < 0:
            normal = -normal
        if normal @ (cam_xy - mid) <= 0:
            continue
        quad = uv[[i, j, j + 4, i + 4]]
        if quad[:, 0].max() - quad[:, 0].min() > PARAMS['corners']['truth_face_min_width_px']:
            faces.append((i, j))
    if not faces:
        return None
    if len(faces) == 1:
        i, j = faces[0]
        l, r = (i, j) if uv[i, 0] < uv[j, 0] else (j, i)
        return {'faces': 1, 'B_left': uv[l], 'B_right': uv[r], 'T_left': uv[l + 4], 'T_right': uv[r + 4]}
    (a, b), (c, d) = faces
    shared = ({a, b} & {c, d}).pop()
    others = sorted([x for x in (a, b, c, d) if x != shared], key=lambda x: uv[x, 0])
    l, r = others
    return {'faces': 2, 'B_left': uv[l], 'B_right': uv[r], 'B_front': uv[shared],
            'T_left': uv[l + 4], 'T_right': uv[r + 4], 'T_front': uv[shared + 4]}


def yaw_error(est: float, true_yaw: float, symmetry: float) -> float:
    d = (est - true_yaw) % symmetry
    return min(d, symmetry - d)
