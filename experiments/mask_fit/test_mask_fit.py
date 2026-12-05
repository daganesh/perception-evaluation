"""Tests of the mask-overlap fit on a small synthetic scene (no recording needed).

    python -m unittest discover -s experiments/mask_fit

The scene is rendered, its boxes are run through the real solver with a trace, and the
method replays that run. The synthetic run has no ground-truth directory at all.
"""
from __future__ import annotations

import copy
import gzip
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import PARAMS, REPO, RunInputs, Camera  # noqa: E402
import method  # noqa: E402
import overlap  # noqa: E402
import seg  # noqa: E402
import shapes  # noqa: E402
from worldmodel.geometry import ring_of  # noqa: E402
from worldmodel.runner import run as run_solver  # noqa: E402
from worldmodel.trace import Trace  # noqa: E402

N_IMAGES = 12
STEP_NS = 100_000_000
CUT = 6 * STEP_NS            # the causality test changes everything after this instant

OBJECTS = (('container', np.array([7.0, 1.1, 0.5, 1.2, 1.0, 0.77]), (40, 60, 200)),
           ('pallet', np.array([6.0, -1.4, 0.2, 1.08, 1.08, 0.8]), (60, 170, 60)))

CALIBRATION = {
    'camera_id': 'front', 'image': {'width': 640, 'height': 360}, 'model': 'pinhole',
    'intrinsics': {'fx': 381.91, 'fy': 381.91, 'cx': 330.4, 'cy': 177.24},
    'distortion': {'model': 'none', 'coefficients': []},
    'T_robot_camera': {'matrix': [[0.0, -0.342020143, 0.939692621, 1.26], [-1.0, 0.0, 0.0, 0.0],
                                  [0.0, -0.939692621, -0.342020143, 1.5], [0.0, 0.0, 0.0, 1.0]]}}


def pose_of(i):
    return (0.18 * i, 0.03 * i, 0.012 * i)


def render(cam, pose, rng):
    image = np.full((cam.H, cam.W, 3), 175, np.uint8)
    Rcw, tcw = cam.cam_from_world(pose)
    boxes = []
    for cls, p, colour in OBJECTS:
        ring, h = ring_of(cls, p)
        hull = shapes.silhouette(cam, Rcw[0], tcw[0], ring, h)
        cv2.fillConvexPoly(image, np.rint(hull).astype(np.int32), colour)
        top = shapes.convex_hull(np.array([cam.project_point(pose, (x, y, h)) for x, y in ring]))
        cv2.fillConvexPoly(image, np.rint(top).astype(np.int32), tuple(min(255, c + 40) for c in colour))
        box = cam.project_prism(Rcw, tcw, ring, h, [0, 0, 0, 0.055])[0]
        boxes.append({'class': cls, 'bbox': [int(round(v)) for v in box], 'confidence': 1.0})
    noise = rng.integers(-4, 5, image.shape)
    return np.clip(image.astype(int) + noise, 0, 255).astype(np.uint8), boxes


def make_run(root: Path):
    inp = root / 'sessions' / 'identity' / 'input'
    (inp / 'recording' / 'images').mkdir(parents=True)
    (root / 'variants' / 'identity').mkdir(parents=True)
    (inp / 'calibration.json').write_text(json.dumps(CALIBRATION))
    cam = Camera(CALIBRATION)
    rng = np.random.default_rng(1)
    poses, dets, images = [], [], []
    for i in range(N_IMAGES):
        t = i * STEP_NS
        pose = pose_of(i)
        image, boxes = render(cam, pose, rng)
        name = f'recording/images/{i:03d}.png'
        cv2.imwrite(str(inp / name), image)
        images.append({'timestamp_ns': t, 'image': name})
        poses.append({'timestamp_ns': t, 'position_m': [pose[0], pose[1], 0.0],
                      'orientation_xyzw': [0.0, 0.0, math.sin(pose[2] / 2), math.cos(pose[2] / 2)]})
        dets.append({'timestamp_ns': t, 'detections': boxes})
    lines = lambda rows: ''.join(json.dumps(r) + '\n' for r in rows)  # noqa: E731
    (inp / 'recording' / 'images.jsonl').write_text(lines(images))
    (inp / 'robot_poses.jsonl').write_text(lines(poses))
    (inp / 'detections.jsonl').write_text(lines(dets))
    (inp / 'evaluation_timestamps.json').write_text(json.dumps({'timestamps_ns': [d['timestamp_ns'] for d in dets]}))
    settings = json.loads((REPO / 'solver' / 'settings.json').read_text())
    (root / 'resolved_settings.json').write_text(json.dumps(settings))
    trace = Trace(root / 'variants' / 'identity' / 'trace.jsonl.gz', {})
    run_solver(str(inp), settings, trace)
    trace.close()


def small_params():
    p = copy.deepcopy(PARAMS)
    p['optimiser'].update(restarts=3, max_evals_per_start=40, polish_evals=30)
    return p


def replay(root, config_id, **kwargs):
    r = method.Replay(RunInputs(root, 'identity'), PARAMS['configs'][config_id], small_params(), **kwargs)
    return r.run().result()


def flatten(result, until=None):
    return {(t, tid): p.tolist() for t, per in result['estimates'].items() if until is None or t <= until
            for tid, p in per.items()}


class Overlap(unittest.TestCase):
    def test_subpixel_iou_matches_fine_raster(self):
        rng = np.random.default_rng(0)
        window = (20, 30, 119, 109)
        w, h = window[2] - window[0] + 1, window[3] - window[1] + 1
        mask = np.zeros((h, w), bool)
        mask[10:60, 15:70] = True
        valid = np.ones((h, w), bool)
        valid[30:45, 40:90] = False
        view = overlap.MaskView(mask, valid, window, 640, 360)
        s = 16
        u = window[0] - 0.5 + (np.arange(w * s) + 0.5) / s
        v = window[1] - 0.5 + (np.arange(h * s) + 0.5) / s
        U, V = np.meshgrid(u, v)
        big = lambda m: np.repeat(np.repeat(m, s, 0), s, 1)  # noqa: E731
        for _ in range(8):
            hull = shapes.convex_hull(rng.uniform((25, 35), (115, 105), (8, 2)))
            inside = np.ones(U.shape, bool)
            for a, b in zip(hull, np.roll(hull, -1, 0)):
                inside &= (b[0] - a[0]) * (V - a[1]) - (b[1] - a[1]) * (U - a[0]) >= 0
            inter = (inside & big(mask & valid)).sum()
            union = (inside & big(valid)).sum() + big(mask & valid).sum() - inter
            self.assertAlmostEqual(view.iou(hull), inter / union, delta=0.01)

    def test_predicted_area_outside_the_window_is_in_the_union(self):
        window = (100, 100, 149, 149)
        mask = np.ones((50, 50), bool)
        view = overlap.MaskView(mask, mask, window, 640, 360)
        square = lambda x0, x1: shapes.convex_hull(  # noqa: E731
            np.array([[x0, 99.5], [x1, 99.5], [x1, 149.5], [x0, 149.5]], float))
        self.assertAlmostEqual(view.iou(square(99.5, 149.5)), 1.0, places=6)
        self.assertAlmostEqual(view.iou(square(99.5, 199.5)), 0.5, places=6)

    def test_area_off_the_image_does_not_count(self):
        window = (0, 0, 49, 49)
        mask = np.ones((50, 50), bool)
        view = overlap.MaskView(mask, mask, window, 640, 360)
        hull = shapes.convex_hull(np.array([[-300, -0.5], [49.5, -0.5], [49.5, 49.5], [-300, 49.5]], float))
        self.assertAlmostEqual(view.iou(hull), 1.0, places=6)


class TimePrior(unittest.TestCase):
    def test_both_namings_of_a_footprint_cost_the_same(self):
        mode, sizes = PARAMS['exploration']['modes']['normal'], PARAMS['priors_in_time']
        prev = np.array([1.0, 2.0, 0.3, 1.2, 1.0, 0.8])
        p = np.array([1.05, 2.0, 0.35, 1.21, 1.0, 0.8])
        q = np.array([1.05, 2.0, 0.35 + math.pi / 2, 1.0, 1.21, 0.8])
        self.assertAlmostEqual(method.time_cost(p, prev, mode, sizes, True),
                               method.time_cost(q, prev, mode, sizes, True))


class Segmentation(unittest.TestCase):
    def test_a_wrong_projected_seed_is_poor_when_it_misses_the_box(self):
        cfg = PARAMS['projected_seed']
        window = (0, 0, 199, 149)
        roi = np.ones((150, 200), bool)
        sil = np.zeros((150, 200), bool)
        sil[20:80, 120:190] = True
        seed, reason = seg.projected_seed(sil, np.zeros_like(sil), roi, (10, 20, 80, 80), window, cfg)
        self.assertIsNone(seed)
        self.assertEqual(reason, 'box_disagrees')
        seed, reason = seg.projected_seed(sil, np.zeros_like(sil), roi, (120, 20, 190, 80), window, cfg)
        core, band = seed
        self.assertTrue(core.any() and band.any() and not (core & band).any())
        self.assertTrue((core <= sil).all())


class Replayed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix='maskfit_'))
        make_run(cls.tmp / 'run')
        cls.first = replay(cls.tmp / 'run', 'comb_proj', keep_masks=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_the_method_fits_and_uses_the_projected_start(self):
        records = self.first['records']
        self.assertGreater(sum(r['fit'] for r in records), 10)
        self.assertGreater(sum(r.get('init') == 'projected' for r in records), 10)

    def test_same_input_same_output(self):
        again = replay(self.tmp / 'run', 'comb_proj')       # also without the analysis masks
        self.assertEqual(flatten(self.first), flatten(again))

    def test_causal_the_future_cannot_change_the_past(self):
        other = self.tmp / 'changed'
        shutil.copytree(self.tmp / 'run', other)
        inp = other / 'sessions' / 'identity' / 'input'
        rng = np.random.default_rng(5)
        for i in range(N_IMAGES):
            if i * STEP_NS > CUT:
                cv2.imwrite(str(inp / f'recording/images/{i:03d}.png'),
                            rng.integers(0, 256, (360, 640, 3)).astype(np.uint8))
        poses = [json.loads(line) for line in (inp / 'robot_poses.jsonl').read_text().splitlines()]
        for r in poses:
            if r['timestamp_ns'] > CUT:
                r['position_m'][0] += 3.0
        (inp / 'robot_poses.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in poses))
        path = other / 'variants' / 'identity' / 'trace.jsonl.gz'
        with gzip.open(path, 'rt') as fh:
            rows = [json.loads(line) for line in fh]
        for r in rows:
            if r.get('type') == 'step' and r['t'] > CUT:
                for s in r['tracks']:
                    if s['cls'] != 'person':
                        s['p'][0] += 2.0
                for d in r['dets']:
                    d[1] = [v + 7 for v in d[1]]
        with gzip.open(path, 'wt') as fh:
            fh.write(''.join(json.dumps(r) + '\n' for r in rows))
        changed = replay(other, 'comb_proj')
        self.assertEqual(flatten(self.first, CUT), flatten(changed, CUT))
        self.assertNotEqual(flatten(self.first), flatten(changed))

    def test_every_configuration_runs_without_ground_truth(self):
        self.assertFalse((self.tmp / 'run' / 'sessions' / 'identity' / 'ground_truth').exists())
        for config_id in PARAMS['configs']:
            if config_id != 'comb_proj':
                self.assertTrue(replay(self.tmp / 'run', config_id)['estimates'], config_id)
        for name in ('method.py', 'common.py', 'seg.py', 'overlap.py'):
            code = (HERE / name).read_text()
            self.assertNotIn("'ground_truth'", code, name)
            self.assertNotIn('detection_labels', code, name)

    def test_held_out_variants_are_refused(self):
        with self.assertRaises(ValueError):
            RunInputs(self.tmp / 'run', 'reversed')


if __name__ == '__main__':
    unittest.main()
