"""Tests of the strategy of it063, observation_model ``predicted_occlusion_person_arms``:
a person's silhouette is the body column plus an arm bar along the direction of travel.

    python -m unittest discover -s solver/tests -v

Only session_a's calibration and prefixes of its inputs are used.
"""
import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'solver'), str(REPO / 'benchmark'), str(REPO / 'tools'), str(REPO / 'solver' / 'tests')]
from worldmodel import occlusion as occ, settings as settings_mod  # noqa: E402
from worldmodel.geometry import ring_of  # noqa: E402
from worldmodel.observation import arm_bar  # noqa: E402
from worldmodel.runner import run  # noqa: E402
from worldmodel.static import StaticTrack  # noqa: E402
from worldmodel.trace import Trace, read as read_trace  # noqa: E402
from worldmodel.world import WorldModel  # noqa: E402
import test_person_occluder_cap as cap  # noqa: E402

CAMERA, POSE, CAM_XY, STEP = cap.CAMERA, cap.POSE, cap.CAM_XY, cap.STEP
ARMS = {'arm_span_m': 1.5, 'arm_depth_m': 0.15, 'arm_thickness_m': 0.2, 'arm_min_speed_mps': 0.2}
PARAMS = {**cap.IT060, 'person_max_radius_m': 1.0, **ARMS}


def settings_with_arms(**changes):
    s = settings_mod.load()
    s['algorithms']['observation_model'] = {'name': 'predicted_occlusion_person_arms',
                                            'params': {**PARAMS, **changes}}
    return s


def scene(target, **changes):
    """A model with one confirmed pallet ``target`` (x, y, yaw, l, w, h) and the strategy."""
    model = WorldModel(CAMERA, settings_with_arms(**changes))
    track = StaticTrack('pallet_x', 'pallet', model, POSE, np.array([300, 200, 340, 240]), 0)
    track.p, track.confirmed = np.array(target, float), True
    model.tracks.append(track)
    return model, track, model.seams['observation_model']


def walking(model, xy, velocity):
    person = cap.tracked_person(model, xy)
    person.x[2:] = velocity
    return person


def stored(model, track, strategy):
    Rcw, tcw = CAMERA.cam_from_world(POSE)
    box = CAMERA.project_prism(Rcw, tcw, *ring_of(track.cls, track.p), model.cfg['shrink'])[0]
    return strategy.occlusion(model, track, POSE, box)


class Bar(unittest.TestCase):
    def test_it_lies_along_the_direction_of_travel_at_shoulder_height(self):
        ring, top, bottom = arm_bar(np.array([5.0, 0.4, 0.0, -0.8]), 1.4, ARMS)
        np.testing.assert_allclose(np.ptp(ring, axis=0), [0.15, 1.5], atol=1e-12)
        np.testing.assert_allclose(ring.mean(0), [5.0, 0.4], atol=1e-12)
        self.assertEqual((round(bottom, 9), round(top, 9)), (1.3, 1.5))
        ring, _, _ = arm_bar(np.array([5.0, 0.4, 0.6, 0.6]), 1.4, ARMS)
        ends = ring[[0, 1]].mean(0) - ring[[2, 3]].mean(0)                    # across the bar
        self.assertAlmostEqual(abs(float(ends @ np.array([1.0, 1.0]))), 0.0, places=9)
        self.assertAlmostEqual(float(np.linalg.norm(ring[1] - ring[0])), 1.5, places=9)

    def test_the_sign_of_the_velocity_does_not_matter(self):
        a = arm_bar(np.array([5.0, 0.4, 0.3, -0.8]), 1.4, ARMS)[0]
        b = arm_bar(np.array([5.0, 0.4, -0.3, 0.8]), 1.4, ARMS)[0]
        np.testing.assert_allclose(np.sort(a, axis=0), np.sort(b, axis=0), atol=1e-12)

    def test_no_heading_no_arms(self):
        self.assertIsNone(arm_bar(np.array([5.0, 0.4, 0.1, 0.1]), 1.4, ARMS))
        self.assertIsNotNone(arm_bar(np.array([5.0, 0.4, 0.2, 0.0]), 1.4, ARMS))

    def test_a_silhouette_from_a_height_is_the_hull_of_that_slab(self):
        Rcw, tcw = CAMERA.cam_from_world(POSE)
        ring, top, bottom = arm_bar(np.array([5.0, 0.4, 0.0, -0.8]), 1.4, ARMS)
        hull = occ.silhouette(CAMERA, Rcw[0], tcw[0], ring, top, bottom)
        corners = np.array([CAMERA.project_point(POSE, [x, y, z]) for x, y in ring for z in (bottom, top)])
        np.testing.assert_allclose([hull.min(0), hull.max(0)], [corners.min(0), corners.max(0)], atol=1e-9)
        floor = occ.silhouette(CAMERA, Rcw[0], tcw[0], ring, top)              # the default still stands on the floor
        self.assertGreater(floor[:, 1].max(), hull[:, 1].max() + 20)


class Strategy(unittest.TestCase):
    # a tall pallet far behind and beside the person: the column misses it, an arm covers its whole top
    TARGET = [12.0, 1.5, 0.0, 1.1, 1.1, 1.1]
    PERSON = (5.0, 0.0)

    def test_an_arm_hides_what_the_column_does_not(self):
        model, track, strategy = scene(self.TARGET)
        walking(model, self.PERSON, (0.0, 0.8))                               # walking across the view
        got = stored(model, track, strategy)
        self.assertIsNotNone(got)
        self.assertEqual(got.ids, ['person_x'])
        self.assertEqual(len(got.occluders.hulls), 2)                         # the column and the bar
        self.assertEqual(got.moved.tolist(), [False, True, False, False])          # the top edge only
        column_only = scene(self.TARGET, arm_min_speed_mps=99.0)
        walking(column_only[0], self.PERSON, (0.0, 0.8))
        self.assertIsNone(stored(*column_only))

    def test_walking_along_the_view_the_bar_adds_nothing_sideways(self):
        model, track, strategy = scene(self.TARGET)
        walking(model, self.PERSON, (0.8, 0.0))
        self.assertIsNone(stored(model, track, strategy))

    def test_standing_still_is_the_column_alone(self):
        model, track, strategy = scene(self.TARGET)
        walking(model, self.PERSON, (0.05, 0.05))
        Rcw, tcw = CAMERA.cam_from_world(POSE)
        self.assertEqual(strategy.more_silhouettes(model, ['person_x'], Rcw[0], tcw[0]), [])

    def test_the_cap_still_decides_whether_the_person_counts(self):
        model, track, strategy = scene(self.TARGET)
        person = walking(model, self.PERSON, (0.0, 0.8))
        velocity = person.x[2:].copy()
        person.advance(person.last_seen + 10 * STEP)                          # 1 s out of sight: over the cap
        person.x[:2], person.x[2:] = self.PERSON, velocity
        self.assertGreater(cap.radius(person), 1.0)
        self.assertIsNone(stored(model, track, strategy))

    def test_only_the_persons_among_the_occluders_get_arms(self):
        model, track, strategy = scene(self.TARGET)
        walking(model, self.PERSON, (0.0, 0.8))
        Rcw, tcw = CAMERA.cam_from_world(POSE)
        self.assertEqual(strategy.more_silhouettes(model, [], Rcw[0], tcw[0]), [])
        self.assertEqual(len(strategy.more_silhouettes(model, ['person_x'], Rcw[0], tcw[0])), 1)


class Runs(cap.Runs):
    """The causality and tracing tests of the cap, with the arms on. On session_a the
    arms first change a stored box at image 35, so the prefixes are longer."""
    SHORT, LONG, CAP = 40, 50, 1.0

    @classmethod
    def setUpClass(cls):
        import tempfile
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.short = cls.prefix(cls.SHORT)
        cls.long = cls.prefix(cls.LONG)
        cls.trace_path = cls.root / 'trace.jsonl.gz'
        trace = Trace(cls.trace_path, {})
        cls.traced, _ = run(str(cls.long), settings_with_arms(), trace)
        trace.close()
        cls.column, _ = run(str(cls.long), cap.settings_with(1.0))

    def test_the_cap_acts_both_ways_within_the_short_prefix(self):
        """Replaced: with the arms on, the output differs from the column's within the short prefix."""
        self.assertNotEqual(json.dumps(self.traced[:self.SHORT]), json.dumps(self.column[:self.SHORT]),
                            'the arms change nothing in the prefix: the causality test would be empty')
        steps = [r for r in read_trace(self.trace_path) if r['type'] == 'step'][:self.SHORT]
        self.assertTrue(any(p[3] for s in steps for p in s['observation_model']['people']))

    def test_a_longer_input_changes_nothing_before(self):
        short, _ = run(str(self.short), settings_with_arms())
        self.assertEqual(json.dumps(self.traced[:self.SHORT]), json.dumps(short))

    def test_tracing_changes_nothing(self):
        plain, _ = run(str(self.long), settings_with_arms())
        self.assertEqual(json.dumps(plain), json.dumps(self.traced))



if __name__ == '__main__':
    unittest.main()
