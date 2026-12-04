"""Tests of the strategies added in phase 2 (it030, it031, it020, it022).

    python -m unittest discover -s solver/tests -v

Only session_a's inputs and short prefixes are used; held-out variants are never run.
"""
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'solver'), str(REPO / 'benchmark'), str(REPO / 'tools')]
import build_variants as bv  # noqa: E402
from worldmodel import seams, settings as settings_mod  # noqa: E402
from worldmodel.geometry import Camera, ring_of  # noqa: E402
from worldmodel.runner import run  # noqa: E402
from worldmodel.static import Observation  # noqa: E402
from worldmodel.trace import Trace, read as read_trace  # noqa: E402
from worldmodel.world import WorldModel  # noqa: E402

CAMERA = Camera(json.loads((REPO / 'session_a' / 'input' / 'calibration.json').read_text()))
VIEW_QUALITY = ('observation_model', 'view_quality',
                {'cut_px': 3, 'cut_scale': 3.0, 'small_px': 25, 'small_scale': 2.0})
SHORTFALL = ('observation_model', 'online_shortfall', {'min_tracks': 3, 'min_boxes': 30, 'prior_boxes': 50})
THREE_BOXES = ('reporting', 'person_min_boxes', {'min_boxes': 3, 'window_s': 0.5})
NEAR_TRACKED = ('person_tracks', 'suppress_near_tracked', {'near_m': 1.5})


def settings_with(*choices):
    s = settings_mod.load()
    for seam, name, params in choices:
        s['algorithms'][seam] = {'name': name, 'params': params}
    return s


def strategy(choice):
    seam, name, params = choice
    s = settings_with(choice)
    return seams.build(s['algorithms'], dict(s['params']))[seam]


class Person:
    cls = 'person'

    def __init__(self, times_s, confirmed=False, conf0=0.95):
        self.path = [(round(x * 1e9), None) for x in times_s]
        self.hits, self.born, self.conf0, self.confirmed = len(times_s), self.path[0][0], conf0, confirmed


class Static(Person):
    cls = 'pallet'


class PersonMinBoxes(unittest.TestCase):
    def setUp(self):
        self.reporting = strategy(THREE_BOXES)

    def included(self, track, at_s):
        return self.reporting.include(track, round(at_s * 1e9))

    def test_a_person_needs_three_boxes_within_the_window(self):
        self.assertFalse(self.included(Person([0.0]), 0.0))             # one confident box
        self.assertFalse(self.included(Person([0.0, 0.2]), 0.2))        # the two false boxes of the trace
        self.assertTrue(self.included(Person([0.0, 0.1, 0.2]), 0.2))
        self.assertTrue(self.included(Person([0.0, 0.2, 0.5]), 0.5))
        self.assertFalse(self.included(Person([0.0, 0.3, 0.6]), 0.6))

    def test_once_reported_it_stays(self):
        self.assertTrue(self.included(Person([0.0, 0.1, 0.2]), 0.9))
        self.assertTrue(self.included(Person([0.0, 0.3, 0.6, 0.7, 0.8]), 0.8))
        self.assertTrue(self.included(Person([0.0], confirmed=True), 5.0))

    def test_boxes_after_the_instant_do_not_count(self):
        self.assertFalse(self.included(Person([0.0, 0.1, 0.2]), 0.1))

    def test_static_tracks_keep_the_baseline_rule(self):
        self.assertTrue(self.included(Static([0.0]), 0.0))               # one confident box
        self.assertFalse(self.included(Static([0.0], conf0=0.5), 0.0))
        self.assertTrue(self.included(Static([0.0, 0.1]), 0.1))


class SuppressNearTracked(unittest.TestCase):
    def associate(self, distance_m):
        """One tracked person boxed again, and a second person box ``distance_m`` beside."""
        choice = ('person_tracks', 'suppress_near_tracked', {'near_m': 1.5})
        model = WorldModel(CAMERA, settings_with(choice))
        pose = (0.0, 0.0, 0.0)

        def box(x, y):
            u0, v0 = CAMERA.project_point(pose, [x, y, 1.7])
            u1, v1 = CAMERA.project_point(pose, [x, y, 0.0])
            return [int(u0 - 15), int(v0), int(u0 + 15), int(v1)]

        det = lambda b: {'class': 'person', 'bbox': b, 'confidence': 0.9}
        model.step(0, pose, [det(box(6.0, 0.0))])
        model.step(100_000_000, pose, [det(box(6.0, 0.0)), det(box(6.0, -distance_m))])
        return [k for k in model.tracks if k.cls == 'person']

    def test_a_box_near_a_matched_person_starts_no_track(self):
        self.assertEqual(len(self.associate(1.0)), 1)

    def test_a_box_further_off_starts_a_track(self):
        self.assertEqual(len(self.associate(2.5)), 2)

    def test_nothing_is_suppressed_without_a_matched_person(self):
        model = WorldModel(CAMERA, settings_with(('person_tracks', 'suppress_near_tracked', {'near_m': 1.5})))
        model.step(0, (0.0, 0.0, 0.0), [{'class': 'person', 'bbox': [300, 100, 330, 250], 'confidence': 0.9}])
        self.assertEqual(len(model.tracks), 1)


class ViewQuality(unittest.TestCase):
    def test_scales(self):
        boxes = np.array([[100, 100, 160, 160],      # clean
                          [3, 100, 60, 160],         # 3 px from the left border
                          [4, 100, 60, 160],         # 4 px: not cut
                          [100, 100, 160, 123],      # 24 px high
                          [100, 100, 160, 124],      # 25 px high
                          [600, 300, 636, 320]],     # cut on the right and small
                         float)
        flags = np.zeros((len(boxes), 4), bool)
        conf = np.ones(len(boxes))
        base = strategy(('observation_model', 'baseline', {})).sigmas(boxes, flags, conf, CAMERA)
        got = strategy(VIEW_QUALITY).sigmas(boxes, flags, conf, CAMERA)
        np.testing.assert_allclose(got / base, np.array([1, 3, 1, 2, 1, 6])[:, None] * np.ones(4))


class Track:
    """A confirmed static track whose boxes are its own projection with a given shortfall."""
    cls, cam, confirmed = 'pallet', CAMERA, True

    def __init__(self, x, y, shortfall, n):
        self.p = np.array([x, y, 0.0, 1.1, 1.1, 0.8])
        ring, h = ring_of(self.cls, self.p)
        self.obs = []
        for k in range(n):
            pose = np.array([0.05 * k, 0.0, 0.0])
            Rcw, tcw = CAMERA.cam_from_world(pose)
            box = CAMERA.project_prism(Rcw, tcw, ring, h, [0.0, 0.0, 0.0, shortfall])[0]
            self.obs.append(Observation(pose, box, np.zeros(4, bool), k, 0.9))


class Model:
    def __init__(self, tracks):
        self.tracks = tracks


class OnlineShortfall(unittest.TestCase):
    def test_estimate_is_the_median_shrunk_to_the_configured_value(self):
        for truth in (0.0, 0.1):
            with self.subTest(shortfall=truth):
                s = strategy(SHORTFALL)
                state = s.update(Model([Track(7.0, y, truth, 20) for y in (-1.5, 0.0, 1.5)]))
                self.assertEqual(state['clean_boxes'], 60)
                self.assertAlmostEqual(s.shrink()[3], (60 * truth + 50 * 0.055) / 110, places=6)
                self.assertEqual(s.shrink()[:3], [0.0, 0.0, 0.0])

    def test_needs_enough_boxes_and_tracks(self):
        s = strategy(SHORTFALL)
        s.update(Model([Track(7.0, 0.0, 0.0, 40), Track(7.0, 1.5, 0.0, 40)]))       # two tracks
        self.assertEqual(s.shrink()[3], 0.055)
        s.update(Model([Track(7.0, y, 0.0, 9) for y in (-1.5, 0.0, 1.5)]))          # 27 boxes
        self.assertEqual(s.shrink()[3], 0.055)

    def test_hidden_cut_and_unconfirmed_boxes_do_not_count(self):
        s = strategy(SHORTFALL)
        hidden = Track(7.0, 0.0, 0.0, 20)
        hidden.obs = [Observation(o[0], o[1], np.array([True, False, False, False]), o[3], o[4]) for o in hidden.obs]
        cut = Track(7.0, 1.5, 0.0, 20)
        cut.obs = [Observation(o[0], np.array([0.0, *o[1][1:]]), o[2], o[3], o[4]) for o in cut.obs]
        young = Track(7.0, -1.5, 0.0, 20)
        young.confirmed = False
        state = s.update(Model([hidden, cut, young]))
        self.assertEqual((state['clean_boxes'], state['tracks']), (0, 0))

    def test_baseline_learns_nothing(self):
        s = strategy(('observation_model', 'baseline', {}))
        self.assertIsNone(s.update(Model([])))
        self.assertEqual(s.shrink(), [0.0, 0.0, 0.0, 0.055])


class Causality(unittest.TestCase):
    """What a strategy reports up to an instant does not depend on later input."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        inp = REPO / 'session_a' / 'input'
        cls.dets = bv.read_jsonl(inp / 'detections.jsonl')
        cls.poses = bv.read_jsonl(inp / 'robot_poses.jsonl')
        cls.calibration = (inp / 'calibration.json').read_text()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def prefix(self, first, images):
        out = self.root / f'{first}_{images}'
        if not out.exists():
            out.mkdir()
            dets = self.dets[first:first + images]
            end = dets[-1]['timestamp_ns']
            bv.write_jsonl(out / 'detections.jsonl', dets)
            bv.write_jsonl(out / 'robot_poses.jsonl', [p for p in self.poses if p['timestamp_ns'] <= end])
            (out / 'calibration.json').write_text(self.calibration)
            (out / 'evaluation_timestamps.json').write_text(
                json.dumps({'timestamps_ns': [d['timestamp_ns'] for d in dets]}))
        return out

    def test_a_longer_input_changes_nothing_before(self):
        for choice in (THREE_BOXES, NEAR_TRACKED, VIEW_QUALITY, SHORTFALL):
            with self.subTest(strategy=choice[1]):
                settings = settings_with(choice)
                short, _ = run(str(self.prefix(0, 8)), settings)
                long, _ = run(str(self.prefix(0, 12)), settings)
                self.assertEqual(json.dumps(long[:8]), json.dumps(short))

    def test_the_shortfall_estimate_is_used_and_traced(self):
        inp = self.prefix(0, 12)
        path = self.root / 'trace.jsonl.gz'
        settings = settings_with(SHORTFALL)
        trace = Trace(path, {})
        traced, _ = run(str(inp), settings, trace)
        trace.close()
        plain, _ = run(str(inp), settings)
        self.assertEqual(json.dumps(traced), json.dumps(plain))
        states = [r['observation_model'] for r in read_trace(path) if r['type'] == 'step']
        self.assertEqual(len(states), 12)
        self.assertEqual(states[0]['bottom_shortfall'], 0.055)
        self.assertTrue(any(s['bottom_shortfall'] != 0.055 for s in states), states[-1])
        baseline, _ = run(str(inp), settings_mod.load())
        self.assertNotEqual(json.dumps(plain), json.dumps(baseline))

    def test_view_quality_changes_the_estimates(self):
        inp = self.prefix(0, 8)
        got, _ = run(str(inp), settings_with(VIEW_QUALITY))
        baseline, _ = run(str(inp), settings_mod.load())
        self.assertNotEqual(json.dumps(got), json.dumps(baseline))


if __name__ == '__main__':
    unittest.main()
