"""Unit checks from the code review (docs/code-review.md).

    python -m unittest solver.tests.test_review_findings -v      # from the repository root
    python -m unittest discover -s solver/tests -p 'test_review*' -v

A test marked ``expectedFailure`` demonstrates a confirmed defect: it states what the
code should do and fails today. Nothing here changes the solver; when a defect is
fixed in a later iteration its test reports an unexpected success and the marker is
removed. The other tests pin behaviour that the review checked and found correct.
All run in a few seconds (no full recording).
"""
import importlib.util
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'solver')]
from worldmodel import settings as settings_mod  # noqa: E402
from worldmodel.geometry import NEAR, Camera, ring_of  # noqa: E402
from worldmodel.person import PersonTrack  # noqa: E402
from worldmodel.runner import run as run_solver  # noqa: E402
from worldmodel.world import WorldModel  # noqa: E402

INPUT = REPO / 'session_a' / 'input'
ORIGIN = (0.0, 0.0, 0.0)


def camera():
    return Camera(json.loads((INPUT / 'calibration.json').read_text()))


def load_baseline():
    spec = importlib.util.spec_from_file_location('baseline_solve', REPO / 'baseline' / 'solve.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def visible_box(cam, pose, ring, h, n=160):
    """Box around the part of the prism's surface that is in front of the near plane and
    inside the image, by dense sampling of all its faces (independent of project_prism)."""
    Rcw, tcw = cam.cam_from_world(pose)
    s = np.linspace(0, 1, n)
    m = len(ring)
    pts = []
    for i in range(m):
        a, b = ring[i], ring[(i + 1) % m]
        xy = a[None] + s[:, None] * (b - a)[None]
        pts += [np.c_[xy, np.full(n, z)] for z in s * h]
    a, b, _, d = ring
    uu, vv = np.meshgrid(s, s)
    xy = (a + uu[..., None] * (b - a) + vv[..., None] * (d - a)).reshape(-1, 2)
    pts += [np.c_[xy, np.full(len(xy), z)] for z in (0.0, h)]
    P = np.concatenate(pts) @ Rcw[0].T + tcw[0]
    P = P[P[:, 2] > NEAR]
    u = cam.fx * P[:, 0] / P[:, 2] + cam.cx
    v = cam.fy * P[:, 1] / P[:, 2] + cam.cy
    k = (u >= 0) & (u <= cam.W - 1) & (v >= 0) & (v <= cam.H - 1)
    return np.array([u[k].min(), v[k].min(), u[k].max(), v[k].max()]) if k.any() else None


def predicted(cam, p, shrink=None, pose=ORIGIN):
    ring, h = ring_of('pallet', p)
    Rcw, tcw = cam.cam_from_world(pose)
    return cam.project_prism(Rcw, tcw, ring, h, shrink)[0], ring, h


class Projection(unittest.TestCase):
    def test_class_sized_prisms_match_the_sampled_surface(self):
        """Checked and correct: for prisms of the sizes the classes have, anywhere in view."""
        cam = camera()
        rng = np.random.default_rng(3)
        worst = 0.0
        for _ in range(120):
            r, bearing = rng.uniform(0.5, 12), rng.uniform(-0.8, 0.8)
            p = [1.26 + r * math.cos(bearing), r * math.sin(bearing), rng.uniform(0, math.pi),
                 rng.uniform(0.4, 1.5), rng.uniform(0.4, 1.5), rng.uniform(0.25, 1.3)]
            box, ring, h = predicted(cam, p)
            truth = visible_box(cam, ORIGIN, ring, h, 120)
            if truth is None:
                self.assertTrue(np.isnan(box[0]))
                continue
            worst = max(worst, float(np.abs(box - truth).max()))
        self.assertLess(worst, 4.0)     # sampling spacing, not a modelling difference

    def test_footprint_rotation_is_counterclockwise(self):
        ring, _ = ring_of('pallet', [0, 0, math.pi / 2, 2.0, 1.0, 1.0])
        self.assertTrue(np.allclose(ring[1], [0.5, 1.0]))     # corner (+l/2, -w/2) turned a quarter left

    def test_camera_and_floor_ray_round_trip(self):
        cam = camera()
        pose = (3.0, -2.0, 0.7)
        u, v = cam.project_point(pose, [7.0, 1.0, 0.0])
        self.assertTrue(np.allclose(cam.ray_floor(pose, u, v), [7.0, 1.0, 0.0], atol=1e-9))

    @unittest.expectedFailure
    def test_bottom_edge_cut_by_the_image_is_not_shrunk(self):
        """Finding F1. A silhouette whose bottom is below the image has its box bottom on the
        last row (session_a: 46 of 79 such boxes are at row 359, median offset 0); the model
        still moves it up by 5.5 % of the box height."""
        cam = camera()
        p = [1.26 + 2.2, 0.0, 0.0, 1.2, 1.0, 1.0]
        raw, _, _ = predicted(cam, p)
        self.assertAlmostEqual(raw[3], cam.H - 1, places=6)       # the silhouette is cut by the border
        shrunk, _, _ = predicted(cam, p, [0.0, 0.0, 0.0, 0.055])
        self.assertAlmostEqual(shrunk[3], cam.H - 1, places=6)

    @unittest.expectedFailure
    def test_oversized_prism_close_to_the_camera(self):
        """Finding F5. Inside the fit's bounds (sides and height up to 2.5 m) a face can cover
        an image border that no prism edge crosses; the edge-wise clipping then misses it."""
        cam = camera()
        box, ring, h = predicted(cam, [2.86, -0.02, 3.09, 1.95, 1.35, 2.08])
        truth = visible_box(cam, ORIGIN, ring, h)
        self.assertLess(float(np.abs(box - truth).max()), 4.0)


class PersonFilter(unittest.TestCase):
    def setUp(self):
        self.settings = settings_mod.load()
        self.cam = camera()

    def track(self):
        k = PersonTrack('person_001', self.cam, self.settings['params'], np.array([5.0, 0.0]), np.eye(2) * 0.01, 0)
        k.P = np.diag([0.01] * 4)
        return k

    @unittest.expectedFailure
    def test_process_noise_does_not_depend_on_how_an_interval_is_cut(self):
        """Finding F3. One second of prediction should leave the same covariance whether it is
        taken in one step or in ten (10 Hz images); the velocity variance differs sevenfold."""
        one, ten = self.track(), self.track()
        one.advance(1_000_000_000)
        for i in range(1, 11):
            ten.advance(i * 100_000_000)
        self.assertTrue(np.allclose(np.diag(one.P), np.diag(ten.P), rtol=0.2), (np.diag(one.P), np.diag(ten.P)))

    def person_box(self, pose, xy):
        """The box of an arms-out person standing at ``xy``: feet to 1.75 m, 1.5 m wide."""
        u, v_feet = self.cam.project_point(pose, [xy[0], xy[1], 0.0])
        _, v_head = self.cam.project_point(pose, [xy[0], xy[1], 1.75])
        ul, _ = self.cam.project_point(pose, [xy[0], xy[1] + 0.75, 1.4])
        ur, _ = self.cam.project_point(pose, [xy[0], xy[1] - 0.75, 1.4])
        return {'class': 'person', 'confidence': 0.95,
                'bbox': [int(round(ul)), int(round(v_head)), int(round(ur)), int(round(v_feet))]}

    def walk_away_and_back(self, absent_s):
        """A person walks across the view at 1.2 m/s for 2 s, is not boxed for ``absent_s``,
        and then stands where they were last seen. Returns the ids matched at the return."""
        wm = WorldModel(self.cam, self.settings)
        t, xy = 0, np.array([6.0, -1.2])
        for i in range(21):
            t = i * 100_000_000
            xy = np.array([6.0, -1.2 + 0.12 * i])
            wm.step(t, ORIGIN, [self.person_box(ORIGIN, xy)])
        self.assertEqual([k.id for k in wm.tracks], ['person_001'])
        for _ in range(int(absent_s * 10)):
            t += 100_000_000
            wm.step(t, ORIGIN, [])
        ids = set()
        for _ in range(4):
            t += 100_000_000
            wm.step(t, ORIGIN, [self.person_box(ORIGIN, xy)])
            ids |= {k.id for k in wm.tracks if k.last_seen == t}
        return ids

    def test_return_after_one_second_keeps_the_track(self):
        self.assertEqual(self.walk_away_and_back(1.0), {'person_001'})

    @unittest.expectedFailure
    def test_return_after_three_seconds_keeps_the_track(self):
        """Finding F2. Out of sight the filter state keeps moving at the last velocity (3.6 m in
        3 s) while the report holds near the last sighting; a return at that very spot is
        outside the association gate and starts a second person."""
        self.assertEqual(self.walk_away_and_back(3.0), {'person_001'})


class Causality(unittest.TestCase):
    """Finding F4: a snapshot must not change when only poses after its instant change."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        dets = [json.loads(line) for line in (INPUT / 'detections.jsonl').read_text().splitlines()[:6]]
        self.instant = dets[3]['timestamp_ns']
        end = dets[-1]['timestamp_ns']
        poses = [json.loads(line) for line in (INPUT / 'robot_poses.jsonl').read_text().splitlines()]
        # no pose at the instant itself (a recording whose poses and images are not synchronised)
        poses = [p for p in poses if p['timestamp_ns'] <= end and p['timestamp_ns'] != self.instant]
        later = [dict(p, position_m=[p['position_m'][0] + (1.0 if p['timestamp_ns'] > self.instant else 0.0),
                                     p['position_m'][1], 0.0]) for p in poses]
        self.inputs = []
        for name, rows in (('a', poses), ('b', later)):
            d = self.tmp / name
            d.mkdir()
            shutil.copy(INPUT / 'calibration.json', d)
            (d / 'detections.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in dets))
            (d / 'robot_poses.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows))
            (d / 'evaluation_timestamps.json').write_text(json.dumps({'timestamps_ns': [self.instant]}))
            self.inputs.append(d)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_solver_ignores_later_poses(self):
        settings = settings_mod.load()
        a, b = (run_solver(str(d), settings)[0] for d in self.inputs)
        self.assertEqual(a, b)

    @unittest.expectedFailure
    def test_baseline_ignores_later_poses(self):
        baseline = load_baseline()
        a, b = (baseline.run(str(d))[0] for d in self.inputs)
        self.assertEqual(a, b)


class FitDetails(unittest.TestCase):
    def test_thinning_keeps_distinct_ordered_boxes(self):
        """Checked and correct (never reached on session_a: at most 128 boxes per track)."""
        max_obs = settings_mod.load()['params']['max_obs']
        keep = max_obs // 3
        for n in list(range(max_obs + 1, max_obs + 400)) + [5000, 20000]:
            old = np.linspace(0, n - keep - 1, max_obs - keep).astype(int)
            idx = list(old) + list(range(n - keep, n))
            self.assertEqual(len(set(idx)), max_obs)
            self.assertEqual(idx, sorted(idx))

    def test_hand_written_soft_l1_equals_scipy(self):
        from scipy.optimize import least_squares
        fs = 2.0
        r = np.array([-7.0, -1.0, 0.0, 0.3, 4.0, 5.0])
        mine = fs * np.sign(r) * np.sqrt(2 * (np.sqrt(1 + (r / fs) ** 2) - 1))
        ref = least_squares(lambda x: r + 0 * x[0], [0.0], loss='soft_l1', f_scale=fs, max_nfev=1)
        self.assertAlmostEqual(0.5 * float(np.sum(mine ** 2)), float(ref.cost), places=9)

    def test_reported_yaw_is_the_longer_side_in_the_robot_frame(self):
        wm = WorldModel(camera(), settings_mod.load())
        from worldmodel.static import StaticTrack
        k = StaticTrack('case_001', 'case', wm, ORIGIN, np.array([300.0, 150.0, 340.0, 200.0]), 0)
        k.confirmed = True
        k.p = np.array([4.0, 1.0, 0.2, 0.4, 0.9, 0.3])       # the second side is the longer one
        wm.tracks = [k]
        o = wm.snapshot(0, (1.0, 0.0, 0.5))['objects'][0]
        self.assertAlmostEqual(o['yaw'], round(0.2 + math.pi / 2 - 0.5, 4))
        self.assertAlmostEqual(o['x'], round(3.0 * math.cos(0.5) + 1.0 * math.sin(0.5), 3))
        self.assertAlmostEqual(o['y'], round(-3.0 * math.sin(0.5) + 1.0 * math.cos(0.5), 3))


if __name__ == '__main__':
    unittest.main()
