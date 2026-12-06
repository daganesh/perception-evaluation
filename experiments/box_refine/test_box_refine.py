"""Unit tests of the box-refinement tooling on synthetic masks and a rendered box.

    python -m unittest discover -s experiments/box_refine -p 'test_*.py' -v

No recording, model or ground-truth file is needed.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Inputs  # noqa: E402
import analyse  # noqa: E402
import refine  # noqa: E402
import truth as T  # noqa: E402
import edge_check  # noqa: E402
import replay  # noqa: E402
import cut_check  # noqa: E402

W, H = 640, 360


def rect_mask(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[y0:y1 + 1, x0:x1 + 1] = True
    return m


class RefineBox(unittest.TestCase):
    def test_mask_extends_box(self):
        box = [200, 100, 260, 160]
        est, reasons, _ = refine.refine_box(rect_mask(198, 99, 262, 165), box, [])
        self.assertEqual(est, [198, 99, 262, 165])
        self.assertEqual(reasons, [None] * 4)

    def test_roi_limit_keeps_detection_edge(self):
        box = [200, 100, 260, 160]
        roi = refine.roi_of(box, W, H)
        est, reasons, _ = refine.refine_box(rect_mask(150, 99, 262, 163), box, [])
        self.assertEqual(roi[0] > 150, True)
        self.assertEqual(reasons[0], 'roi_limit')
        self.assertEqual(est[0], 200)
        self.assertEqual(est[3], 163)

    def test_border_and_person(self):
        box = [0, 100, 60, 160]
        est, reasons, _ = refine.refine_box(rect_mask(0, 97, 63, 166), box, [[55, 90, 120, 200]])
        self.assertEqual(reasons[0], 'border')
        self.assertEqual(reasons[2], 'person')
        self.assertEqual(est[0], 0)
        self.assertEqual(est[2], 60)
        self.assertEqual(est[1], 97)

    def test_small_mask_falls_back(self):
        box = [200, 100, 260, 160]
        est, reasons, _ = refine.refine_box(rect_mask(220, 120, 225, 125), box, [])
        self.assertEqual(est, box)
        self.assertEqual(reasons, ['empty'] * 4)

    def test_component_overlapping_box_is_kept(self):
        box = [200, 100, 260, 160]
        m = rect_mask(202, 102, 258, 158) | rect_mask(270, 100, 275, 160)   # a separate blob in the roi
        est, _, _ = refine.refine_box(m, box, [])
        self.assertEqual(est, [202, 102, 258, 158])


def render_box(inputs, pose, obj):
    """Image with the visible faces of a true box drawn in distinct colours, and its mask."""
    cam = inputs.cam
    ring, h = T.prism(obj)
    Rcw, tcw = cam.cam_from_world(np.array(pose, float))
    import shapes
    P = shapes.prism_points(ring, h) @ Rcw[0].T + tcw[0]
    uv = np.c_[cam.fx * P[:, 0] / P[:, 2] + cam.cx, cam.fy * P[:, 1] / P[:, 2] + cam.cy]
    img = np.full((H, W, 3), 200, np.uint8)
    hull = shapes.silhouette(cam, Rcw[0], tcw[0], ring, h)
    cv2.fillPoly(img, [np.rint(hull).astype(np.int32)], (40, 40, 160))          # top colour as base
    tc = T.true_corners(cam, pose, obj)
    colours = [(30, 160, 30), (160, 60, 30)]
    if tc['faces'] == 2:
        quads = [[tc['B_left'], tc['B_front'], tc['T_front'], tc['T_left']],
                 [tc['B_front'], tc['B_right'], tc['T_right'], tc['T_front']]]
    else:
        quads = [[tc['B_left'], tc['B_right'], tc['T_right'], tc['T_left']]]
    for q, c in zip(quads, colours):
        cv2.fillPoly(img, [np.rint(np.array(q)).astype(np.int32)], c)
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [np.rint(hull).astype(np.int32)], 1)
    return img, mask.astype(bool), tc, uv


class Corners(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = Inputs()
        cls.pose = (0.0, 0.0, 0.0)

    def obj(self, yaw, x=5.0, y=0.3):
        return {'class': 'container', 'x': x, 'y': y, 'yaw': yaw, 'size_m': [1.2, 1.0, 0.9]}

    def test_two_faces_and_yaw(self):
        o = self.obj(math.radians(35))
        img, mask, tc, _ = render_box(self.inputs, self.pose, o)
        self.assertEqual(tc['faces'], 2)
        c = refine.corners(mask, img, self.inputs.cam, self.pose)
        self.assertIsNotNone(c)
        self.assertEqual(c['faces'], 2)
        for n in ('B_left', 'B_right', 'B_front', 'T_left', 'T_right', 'T_front'):
            self.assertLess(np.hypot(*(c[n] - tc[n])), 3.0, n)
        yaw, axis = refine.single_view_yaw(c, self.inputs.cam, self.pose)
        self.assertLess(math.degrees(T.yaw_error(yaw, o['yaw'], math.pi)), 8.0)
        self.assertLess(math.degrees(T.yaw_error(axis, o['yaw'], math.pi / 2)), 8.0)

    def test_one_face(self):
        o = self.obj(math.radians(90), x=5.0, y=0.0)
        img, mask, tc, _ = render_box(self.inputs, self.pose, o)
        c = refine.corners(mask, img, self.inputs.cam, self.pose)
        self.assertIsNotNone(c)
        self.assertEqual(c['faces'], tc['faces'])
        yaw, axis = refine.single_view_yaw(c, self.inputs.cam, self.pose)
        if c['faces'] == 1:
            self.assertIsNone(yaw)
        self.assertLess(math.degrees(T.yaw_error(axis, o['yaw'], math.pi / 2)), 8.0)


class Truth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cam = Inputs().cam

    def test_occluded_and_clean(self):
        far = {'class': 'container', 'x': 8.0, 'y': 0.0, 'yaw': 0.0, 'size_m': [1.2, 1.0, 0.9]}
        near = {'class': 'drum', 'x': 6.0, 'y': -0.6, 'yaw': 0.0, 'size_m': [0.8, 0.8, 1.6]}
        alone = T.visible_truth(self.cam, (0, 0, 0), {'a': far}, 'a')
        both = T.visible_truth(self.cam, (0, 0, 0), {'a': far, 'b': near}, 'a')
        self.assertEqual(alone['states'], ['clean'] * 4)
        self.assertIn('occluded', both['states'])
        self.assertLess(both['visible'][2], alone['visible'][2])     # the drum (to the right) hides the right edge

    def test_cut(self):
        o = {'class': 'container', 'x': 3.5, 'y': 1.6, 'yaw': 0.0, 'size_m': [1.2, 1.0, 0.9]}
        vt = T.visible_truth(self.cam, (0, 0, 0), {'a': o}, 'a')
        self.assertEqual(vt['states'][0], 'cut')

    def test_signed_errors(self):
        self.assertEqual(T.signed_errors([9, 19, 31, 41], [10, 20, 30, 40]), [1, 1, 1, 1])
        self.assertEqual(T.signed_errors([11, 21, 29, 39], [10, 20, 30, 40]), [-1, -1, -1, -1])

    def test_yaw_error_symmetry(self):
        self.assertAlmostEqual(T.yaw_error(math.pi + 0.1, 0.0, math.pi), 0.1)
        self.assertAlmostEqual(T.yaw_error(math.pi / 2 - 0.1, 0.0, math.pi / 2), 0.1)


class EdgeCheck(unittest.TestCase):
    """A diamond silhouette: the extreme vertex on each side points outward, as on a real box."""
    HULL = np.array([[200.0, 125.0], [230.0, 100.0], [260.0, 125.0], [230.0, 150.0]])

    def walk(self, inset: int):
        gray = np.full((H, W), 220, np.uint8)
        obj = np.array([[200 + inset, 125], [230, 100 + inset], [260 - inset, 125], [230, 150 - inset]], np.int32)
        cv2.fillPoly(gray, [obj], 40)
        return [edge_check.first_object_pixel(gray, self.HULL, e, 25) for e in range(4)]

    def test_object_inset_from_true_edge(self):
        self.assertEqual(self.walk(3), [3, 3, 3, 3])

    def test_object_at_true_edge(self):
        self.assertEqual(self.walk(0), [0, 0, 0, 0])


class Replay(unittest.TestCase):
    ROWS = [{'timestamp_ns': 0, 'detections': [
        {'class': 'pallet', 'bbox': [1, 2, 3, 4], 'confidence': 0.9},
        {'class': 'person', 'bbox': [5, 6, 7, 8], 'confidence': 0.8},
        {'class': 'drum', 'bbox': [9, 10, 11, 12], 'confidence': 0.7}]}]
    REFINED = {'grabcut': {'boxes': [[[0, 1, 4, 5], None, [8, 9, 12, 13]]]}}

    def test_only_planned_classes_change(self):
        out = replay.apply_refined(self.ROWS, self.REFINED, {'pallet': 'grabcut'})
        d = out[0]['detections']
        self.assertEqual(d[0], {'class': 'pallet', 'bbox': [0, 1, 4, 5], 'confidence': 0.9})
        self.assertEqual(d[1], self.ROWS[0]['detections'][1])
        self.assertEqual(d[2], self.ROWS[0]['detections'][2])
        self.assertEqual(self.ROWS[0]['detections'][0]['bbox'], [1, 2, 3, 4])      # input untouched

    def test_arm_session_links_all_but_detections(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'v'
            (src / 'input').mkdir(parents=True)
            (src / 'ground_truth').mkdir()
            for n in ('detections.jsonl', 'calibration.json', 'robot_poses.jsonl'):
                (src / 'input' / n).write_text('x\n')
            dst = replay.arm_session(src, Path(tmp) / 'a', self.ROWS)
            self.assertTrue((dst / 'input' / 'calibration.json').is_symlink())
            self.assertFalse((dst / 'input' / 'detections.jsonl').is_symlink())
            self.assertEqual(json.loads((dst / 'input' / 'detections.jsonl').read_text()), self.ROWS[0])
            self.assertTrue((dst / 'ground_truth').is_symlink())

    def test_rule(self):
        names = ['identity'] + [f'v{i}' for i in range(10)]
        def res(pos):
            return {v: {'metrics': {'off_pos_mean': p, 'af_yaw45_share': 0.1, 'off_recall': 1.0}}
                    for v, p in zip(names, pos)}
        r = {'raw': res([0.10] * 11), 'a': res([0.08] * 11), 'b': res([0.08] * 7 + [0.11] * 4)}
        self.assertTrue(replay.verdict(r, 'a', names)['improves'])
        self.assertFalse(replay.verdict(r, 'b', names)['improves'])           # better on 7 of 11 only


class Verdict(unittest.TestCase):
    def rows(self, det_err, m_err, ext=50.0):
        vis = [0, 0, ext, ext]
        return [{'err': {'det': [d] * 4, 'm': [m] * 4}, 'vis': vis} for d, m in zip(det_err, m_err)]

    def test_better(self):
        r = self.rows([-3.0] * 10, [-0.5] * 10)
        self.assertEqual(analyse.compare(r, 'm', 'det', 3)['verdict'], 'better')
        self.assertEqual(analyse.compare(r, 'det', 'm', 3)['verdict'], 'worse')

    def test_gross_blocks(self):
        r = self.rows([-3.0] * 10, [-0.5] * 8 + [-20.0] * 2)
        self.assertEqual(analyse.compare(r, 'm', 'det', 3)['verdict'], 'neither')

    def test_small_gain_is_neither(self):
        r = self.rows([-1.0] * 10, [-0.8] * 10)
        self.assertEqual(analyse.compare(r, 'm', 'det', 3)['verdict'], 'neither')


class CutCheck(unittest.TestCase):
    def test_crop_rect_removes_the_fraction_at_the_corner(self):
        det = [100, 50, 199, 149]
        self.assertEqual(cut_check.crop_rect(det, 'bottom_left', 0.3, W, H), (130, 0, W - 1, 119))
        self.assertEqual(cut_check.crop_rect(det, 'top_right', 0.15, W, H), (0, 65, 184, H - 1))

    def test_refine_cut_keeps_far_edges_on_a_clean_synthetic_object(self):
        rng = np.random.default_rng(0)
        img = (90 + rng.integers(0, 12, (H, W, 3))).astype(np.uint8)
        img[100:201, 200:321] = (30, 60, 200)
        det = [197, 97, 323, 203]
        rect = cut_check.crop_rect(det, 'bottom_left', 0.3, W, H)
        est, dclip = cut_check.refine_cut(img, det, [], rect)
        self.assertEqual(dclip[0], rect[0])            # clipped detection edge at the crop border
        self.assertEqual(est[0], dclip[0])             # border edge falls back to the detection
        self.assertLessEqual(abs(est[1] - 100), 1)     # kept edges found on the object
        self.assertLessEqual(abs(est[2] - 320), 1)
        tb = cut_check.truth_in_crop(np.array([[200, 100], [320, 100], [320, 200], [200, 200]]), rect)
        self.assertEqual(tb, [float(rect[0]), 100.0, 320.0, float(rect[3])])

    def test_protect_only_large_moves_of_kept_edges(self):
        det, est = [0, 100, 99, 199], [0, 130, 103, 199]
        self.assertEqual(cut_check.protect(est, det, (1, 2), 0.2), [0, 100, 103, 199])
        self.assertEqual(cut_check.protect(est, det, (1, 2), 0.35), est)


if __name__ == '__main__':
    unittest.main()
