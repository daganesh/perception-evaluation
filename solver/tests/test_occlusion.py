"""Tests of the strategy of it060, observation_model ``predicted_occlusion``.

    python -m unittest discover -s solver/tests -v

The geometry is checked against a brute-force sampling of every boundary on random
scenes. Only session_a's inputs and prefixes of them are used.
"""
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'solver'), str(REPO / 'benchmark'), str(REPO / 'tools')]
import build_variants as bv  # noqa: E402
from worldmodel import occlusion as occ, seams, settings as settings_mod  # noqa: E402
from worldmodel.geometry import Camera, footprint, ring_of  # noqa: E402
from worldmodel.runner import run  # noqa: E402
from worldmodel.static import StaticTrack  # noqa: E402
from worldmodel.trace import Trace, read as read_trace  # noqa: E402
from worldmodel.world import WorldModel  # noqa: E402

CAMERA = Camera(json.loads((REPO / 'session_a' / 'input' / 'calibration.json').read_text()))
PARAMS = {'moved_edge_px': 2.0, 'person_diameter_m': 0.5, 'person_height_m': 1.75}
NO_SHRINK = [0.0, 0.0, 0.0, 0.0]


def settings_with_occlusion():
    s = settings_mod.load()
    s['algorithms']['observation_model'] = {'name': 'predicted_occlusion', 'params': dict(PARAMS)}
    return s


def pose_arrays(*poses):
    return CAMERA.cam_from_world(np.array(poses, float))


def inside(points, poly, tol):
    """Which points are inside the convex polygon by more than ``tol`` px."""
    d = np.roll(poly, -1, 0) - poly
    cross = (d[None, :, 0] * (points[:, None, 1] - poly[None, :, 1])
             - d[None, :, 1] * (points[:, None, 0] - poly[None, :, 0])) / np.maximum(np.linalg.norm(d, axis=1), 1e-12)
    return (cross > tol).all(1)


def sampled_visible_box(target, hulls, n=4000):
    """The visible box by sampling every boundary densely (independent of the code under test)."""
    rect = np.array([[0, 0], [CAMERA.W - 1, 0], [CAMERA.W - 1, CAMERA.H - 1], [0, CAMERA.H - 1]], float)
    points = []
    for poly in [target, rect, *hulls]:
        a, b = poly, np.roll(poly, -1, 0)
        points.append((a[:, None, :] + np.linspace(0, 1, n)[None, :, None] * (b - a)[:, None, :]).reshape(-1, 2))
    p = np.concatenate(points)
    keep = (p[:, 0] >= -1e-6) & (p[:, 0] <= CAMERA.W - 1 + 1e-6) & (p[:, 1] >= -1e-6) & (p[:, 1] <= CAMERA.H - 1 + 1e-6)
    keep &= inside(p, target, -1e-6)
    for h in hulls:
        keep &= ~inside(p, h, 1e-5)
    if not keep.any():
        return None
    return np.r_[p[keep].min(0), p[keep].max(0)]


def random_prism(rng, near):
    x = rng.uniform(1.2, 2.5) if near else rng.uniform(3.0, 12.0)
    y = rng.uniform(-0.6, 0.6) * x
    if rng.random() < 0.3:
        return np.array([x, y]) + rng.uniform(0.4, 0.9) * footprint('drum'), rng.uniform(0.5, 1.8)
    return ring_of('pallet', [x, y, rng.uniform(-math.pi, math.pi), rng.uniform(0.3, 1.4), rng.uniform(0.3, 1.4),
                              rng.uniform(0.3, 1.8)])


class Geometry(unittest.TestCase):
    def check(self, target_ring, h, occluder_prisms, poses):
        Rcw, tcw = pose_arrays(*poses)
        per_pose = []
        for i in range(len(poses)):
            hulls = [occ.silhouette(CAMERA, Rcw[i], tcw[i], r, oh) for r, oh in occluder_prisms[i]]
            per_pose.append(occ.Occluders(hulls, CAMERA.W, CAMERA.H))
        got = occ.visible_boxes(CAMERA, Rcw, tcw, target_ring, h, occ.Stack(per_pose))
        empty = 0
        for i in range(len(poses)):
            target = occ.silhouette(CAMERA, Rcw[i], tcw[i], target_ring, h)
            want = sampled_visible_box(target, per_pose[i].hulls) if len(target) else None
            if want is None:
                self.assertTrue(np.isnan(got[i]).all(), got[i])
                empty += 1
                continue
            self.assertFalse(np.isnan(got[i]).any(), (got[i], want))
            # sampling can only fall short of the exact box, by at most the sample spacing
            slack = 1.0 + 3e-3 * np.abs(target).max()
            grow = np.r_[want[:2] - got[i][:2], got[i][2:] - want[2:]]
            self.assertGreater(grow.min(), -1e-4, (got[i], want))
            self.assertLess(grow.max(), slack, (got[i], want))
        return got, empty

    def test_random_scenes_against_sampling(self):
        rng = np.random.default_rng(7)
        for trial in range(120):
            with self.subTest(trial=trial):
                ring, h = random_prism(rng, near=trial % 6 == 0)
                poses = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.3)) for _ in range(4)]
                occluders = [[random_prism(rng, near=True) for _ in range(int(rng.integers(0, 4)))] for _ in poses]
                self.check(ring, h, occluders, poses)

    def test_without_occluders_it_is_the_projected_box_for_an_object_inside_the_image(self):
        Rcw, tcw = pose_arrays((0.0, 0.0, 0.0), (0.3, 0.2, 0.05))
        for cls, p in (('pallet', [7.0, 0.4, 0.6, 1.1, 0.9, 0.8]), ('drum', [6.0, -0.5, 0.6, 0.9])):
            ring, h = ring_of(cls, np.array(p))
            got = occ.visible_boxes(CAMERA, Rcw, tcw, ring, h, occ.Stack([occ.Occluders([], CAMERA.W, CAMERA.H)] * 2))
            np.testing.assert_allclose(got, CAMERA.project_prism(Rcw, tcw, ring, h), atol=1e-6)

    def test_a_target_behind_the_near_plane(self):
        ring, h = ring_of('pallet', np.array([1.6, 0.1, 0.3, 1.4, 1.2, 0.8]))     # reaches behind the camera
        _, empty = self.check(ring, h, [[], []], [(0.0, 0.0, 0.0), (6.0, 0.0, 0.0)])
        self.assertEqual(empty, 1)                                                 # wholly behind at the second

    def test_wholly_hidden(self):
        ring, h = ring_of('case', np.array([8.0, 0.0, 0.0, 0.7, 0.43, 0.3]))
        wall = ring_of('pallet', np.array([4.0, 0.0, 0.0, 0.2, 3.0, 2.4]))
        _, empty = self.check(ring, h, [[wall]], [(0.0, 0.0, 0.0)])
        self.assertEqual(empty, 1)


def confirmed(model, cls, p):
    track = StaticTrack(f'{cls}_x{len(model.tracks)}', cls, model, (0.0, 0.0, 0.0), np.array([300, 200, 340, 240]), 0)
    track.p, track.confirmed = np.array(p, float), True
    model.tracks.append(track)
    return track


def box_of(model, pose, ring, h):
    Rcw, tcw = CAMERA.cam_from_world(pose)
    return CAMERA.project_prism(Rcw, tcw, ring, h, model.cfg['shrink'])[0]


class Strategy(unittest.TestCase):
    pose = np.array([0.0, 0.0, 0.0])

    def scene(self):
        model = WorldModel(CAMERA, settings_with_occlusion())
        target = confirmed(model, 'container', [8.0, 0.0, math.pi / 2, 1.2, 1.0, 0.77])
        return model, target, model.seams['observation_model']

    def stored(self, model, target, strategy):
        return strategy.occlusion(model, target, self.pose, box_of(model, self.pose, *ring_of(target.cls, target.p)))

    def test_a_nearer_drum_moves_the_edge_it_covers(self):
        model, target, strategy = self.scene()
        drum = confirmed(model, 'drum', [5.0, 0.45, 0.6, 1.5])        # in front, left of the middle
        got = self.stored(model, target, strategy)
        self.assertEqual(got.ids, [drum.id])
        self.assertEqual(got.moved.tolist(), [True, False, False, False])

    def test_farther_unconfirmed_and_small_overlaps_do_not_count(self):
        model, target, strategy = self.scene()
        self.assertIsNone(self.stored(model, target, strategy))
        far = confirmed(model, 'drum', [11.0, 0.45, 0.6, 1.5])
        self.assertIsNone(self.stored(model, target, strategy))
        far.p[:2] = 5.0, 0.45
        far.confirmed = False
        self.assertIsNone(self.stored(model, target, strategy))
        far.confirmed = True
        far.p[:2] = 5.0, 3.0                                           # nearer but beside it
        self.assertIsNone(self.stored(model, target, strategy))

    def test_a_person_is_a_cylinder(self):
        model, target, strategy = self.scene()

        class Walker:
            id, cls, confirmed, x = 'person_x', 'person', True, np.array([5.0, 0.4, 0.0, 0.0])
        model.tracks.append(Walker())
        near = strategy.occluders(model, target, np.array(CAMERA.cam_xy(self.pose)))
        self.assertEqual([n[0] for n in near], ['person_x'])
        self.assertEqual(near[0][2], 1.75)
        np.testing.assert_allclose(np.ptp(near[0][1], axis=0), [0.5, 0.5])
        self.assertIsNotNone(self.stored(model, target, strategy))

    def test_the_moved_edge_is_two_sided_in_the_fit(self):
        model, target, strategy = self.scene()
        confirmed(model, 'drum', [5.0, 0.45, 0.6, 1.5])
        occlusion = self.stored(model, target, strategy)
        box = box_of(model, self.pose, *ring_of(target.cls, target.p))
        target.add(self.pose, box, [True, False, False, False], 0, 0.9, occlusion)
        Rcw, tcw = CAMERA.cam_from_world(self.pose)
        two_sided, predict = strategy.replacement(target.obs, Rcw, tcw, strategy.shrink(), CAMERA)
        self.assertEqual(two_sided.tolist(), [[True, False, False, False]])
        ring, h = ring_of(target.cls, target.p)
        full = CAMERA.project_prism(Rcw, tcw, ring, h, strategy.shrink())
        pred = predict(ring, h, full)
        self.assertGreater(pred[0, 0] - full[0, 0], 2.0)               # the left edge is the visible one
        np.testing.assert_array_equal(pred[0, 1:], full[0, 1:])        # the others are untouched
        seen = box.copy()
        seen[0] = pred[0, 0]

        def left_residual(edge, with_occlusion):
            target.obs = []
            observed = seen.copy()
            observed[0] = edge
            target.add(self.pose, observed, [True, False, False, False], 0, 0.9,
                       occlusion if with_occlusion else None)
            return residual_of(target)(target.p)[0]
        # the box edge where the visible part begins: no residual; either side of it: some
        self.assertAlmostEqual(left_residual(seen[0], True), 0.0, places=6)
        self.assertGreater(left_residual(seen[0] - 8, True), 0.5)
        self.assertLess(left_residual(seen[0] + 8, True), -0.5)
        # the baseline only objects if the box reaches further out than the whole prism
        self.assertEqual(left_residual(seen[0], False), 0.0)
        self.assertEqual(left_residual(seen[0] + 8, False), 0.0)

    def test_nothing_stored_means_the_baseline(self):
        model, target, strategy = self.scene()
        target.add(self.pose, [300, 200, 340, 240], [False] * 4, 0, 0.9)
        Rcw, tcw = CAMERA.cam_from_world(self.pose)
        self.assertIsNone(strategy.replacement(target.obs, Rcw, tcw, strategy.shrink(), CAMERA))
        base = seams.build(settings_mod.load()['algorithms'], dict(model.cfg))['observation_model']
        self.assertIsNone(base.occlusion(model, target, self.pose, None))
        self.assertIsNone(base.replacement(target.obs, Rcw, tcw, base.shrink(), CAMERA))


def residual_of(track):
    """The residual function ``fit`` builds for the track's boxes."""
    from worldmodel import static
    caught = {}

    def capture(res, p0, **kwargs):
        caught['res'] = res
        raise RuntimeError('capture only')
    saved, p = static.least_squares, track.p.copy()
    static.least_squares = capture
    try:
        track.fit()
    finally:
        static.least_squares, track.p = saved, p
    return caught['res']


class Runs(unittest.TestCase):
    """On prefixes of session_a: the strategy acts, is traced, and is causal."""
    SHORT, LONG = 30, 40

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.short = cls.prefix(cls.SHORT)
        cls.long = cls.prefix(cls.LONG)
        cls.trace_path = cls.root / 'trace.jsonl.gz'
        trace = Trace(cls.trace_path, {})
        cls.traced, _ = run(str(cls.long), settings_with_occlusion(), trace)
        trace.close()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @classmethod
    def prefix(cls, images):
        inp = REPO / 'session_a' / 'input'
        out = cls.root / str(images)
        out.mkdir()
        dets = bv.read_jsonl(inp / 'detections.jsonl')[:images]
        end = dets[-1]['timestamp_ns']
        bv.write_jsonl(out / 'detections.jsonl', dets)
        bv.write_jsonl(out / 'robot_poses.jsonl', [p for p in bv.read_jsonl(inp / 'robot_poses.jsonl')
                                                   if p['timestamp_ns'] <= end])
        (out / 'calibration.json').write_text((inp / 'calibration.json').read_text())
        (out / 'evaluation_timestamps.json').write_text(json.dumps({'timestamps_ns': [d['timestamp_ns'] for d in dets]}))
        return out

    def moved_before(self, images):
        steps = [r for r in read_trace(self.trace_path) if r['type'] == 'step'][:images]
        return [m for s in steps for m in s['observation_model']['moved_boxes']]

    def test_it_acts_within_the_prefix(self):
        self.assertTrue(self.moved_before(self.SHORT), 'no box with a moved edge: the causality test would be empty')
        baseline, _ = run(str(self.long), settings_mod.load())
        self.assertNotEqual(json.dumps(self.traced), json.dumps(baseline))

    def test_a_longer_input_changes_nothing_before(self):
        short, _ = run(str(self.short), settings_with_occlusion())
        self.assertEqual(json.dumps(self.traced[:self.SHORT]), json.dumps(short))

    def test_tracing_changes_nothing(self):
        plain, _ = run(str(self.long), settings_with_occlusion())
        self.assertEqual(json.dumps(plain), json.dumps(self.traced))


if __name__ == '__main__':
    unittest.main()
