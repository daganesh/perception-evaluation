"""Tests of the strategy of it062, observation_model ``predicted_occlusion_person_cap``:
a person track is an occluder only while its stated radius is within the cap.

    python -m unittest discover -s solver/tests -v

Only session_a's calibration and prefixes of its inputs are used.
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
from worldmodel import settings as settings_mod  # noqa: E402
from worldmodel.geometry import Camera, ring_of  # noqa: E402
from worldmodel.person import PERSON_VMAX, PersonTrack  # noqa: E402
from worldmodel.runner import run  # noqa: E402
from worldmodel.static import StaticTrack  # noqa: E402
from worldmodel.trace import Trace, read as read_trace  # noqa: E402
from worldmodel.world import WorldModel  # noqa: E402

CAMERA = Camera(json.loads((REPO / 'session_a' / 'input' / 'calibration.json').read_text()))
IT060 = {'moved_edge_px': 2.0, 'person_diameter_m': 0.5, 'person_height_m': 1.75}
POSE = np.zeros(3)
CAM_XY = np.array(CAMERA.cam_xy(POSE))
STEP = round(0.1e9)      # one image, ns


def settings_with(cap):
    """it060's strategy for ``cap`` None, else the capped one."""
    s = settings_mod.load()
    s['algorithms']['observation_model'] = (
        {'name': 'predicted_occlusion', 'params': dict(IT060)} if cap is None else
        {'name': 'predicted_occlusion_person_cap', 'params': {**IT060, 'person_max_radius_m': cap}})
    return s


def scene(cap, target_xy=(8.0, 0.0)):
    """A model with one confirmed container; the strategy and the container."""
    model = WorldModel(CAMERA, settings_with(cap))
    target = StaticTrack('container_x', 'container', model, POSE, np.array([300, 200, 340, 240]), 0)
    target.p, target.confirmed = np.array([*target_xy, math.pi / 2, 1.2, 1.0, 0.77]), True
    model.tracks.append(target)
    return model, target, model.seams['observation_model']


def person_box(xy, arms=0.8):
    """The box of a person standing at ``xy`` with the arms out, cut at the image border;
    which of its sides the image cut."""
    foot = CAMERA.project_point(POSE, [*xy, 0.0])
    head = CAMERA.project_point(POSE, [*xy, 1.75])
    hands = [CAMERA.project_point(POSE, [xy[0], xy[1] + s * arms, 1.4])[0] for s in (1, -1)]
    box = np.array([min(hands), head[1], max(hands), foot[1]])
    cut = np.clip(box, 0, [CAMERA.W - 1, CAMERA.H - 1, CAMERA.W - 1, CAMERA.H - 1])
    return cut, {'side': bool(cut[0] != box[0] or cut[2] != box[2]), 'feet': bool(cut[3] != box[3])}


def tracked_person(model, xy, boxes=8, t=0):
    """A confirmed person track fed ``boxes`` boxes of a person standing at ``xy``."""
    box, _ = person_box(xy)
    z, R = model.person_meas(POSE, box, xy)
    person = PersonTrack('person_x', CAMERA, model.cfg, z, R, t)
    for _ in range(boxes - 1):
        t += STEP
        person.advance(t)
        person.update(*model.person_meas(POSE, box, person.x[:2]), t)
    person.confirmed = True
    model.tracks.append(person)
    return person


def radius(person):
    return person.report_xy(person.t)[1]


def occluder_ids(strategy, model, target):
    return [i for i, _, _ in strategy.occluders(model, target, CAM_XY)]


class Cap(unittest.TestCase):
    def test_a_person_just_boxed_is_an_occluder_with_it060s_cylinder(self):
        model, target, strategy = scene(1.0)
        person = tracked_person(model, (5.0, 0.4))
        self.assertLessEqual(radius(person), 1.0)
        near = strategy.occluders(model, target, CAM_XY)
        self.assertEqual([n[0] for n in near], [person.id])
        np.testing.assert_allclose(np.ptp(near[0][1], axis=0), [0.5, 0.5])        # the body column, no arms
        np.testing.assert_allclose(near[0][1].mean(0), person.x[:2], atol=1e-9)
        self.assertEqual(near[0][2], 1.75)
        self.assertEqual(strategy.people, [[target.id, person.id, round(radius(person), 3), 1, 1]])

    def test_the_cap_is_on_the_stated_radius_as_it_grows_out_of_sight(self):
        model, target, strategy = scene(1.0)
        person = tracked_person(model, (5.0, 0.4))
        r0, seen = radius(person), person.last_seen
        within = int((1.0 - r0) / PERSON_VMAX * 10)          # whole images out of sight still within 1 m
        self.assertGreaterEqual(within, 1)
        for images in range(1, within + 3):
            person.advance(seen + images * STEP)
            self.assertAlmostEqual(radius(person), r0 + PERSON_VMAX * images * 0.1, places=9)
            self.assertEqual(occluder_ids(strategy, model, target), [person.id] if images <= within else [],
                             (images, radius(person)))
        self.assertEqual([p[3] for p in strategy.people], [1] * within + [0, 0])
        self.assertEqual({p[4] for p in strategy.people}, {0})                    # never boxed in those images

    def test_exactly_at_the_cap_counts_and_just_over_does_not(self):
        model, target, strategy = scene(1.0)
        person = tracked_person(model, (5.0, 0.4))
        strategy.params['person_max_radius_m'] = radius(person)
        self.assertEqual(occluder_ids(strategy, model, target), [person.id])
        strategy.params['person_max_radius_m'] = radius(person) - 1e-9
        self.assertEqual(occluder_ids(strategy, model, target), [])

    def test_a_cap_of_zero_means_never_and_it060_means_always(self):
        model, target, strategy = scene(0.0)
        person = tracked_person(model, (5.0, 0.4))
        self.assertEqual(occluder_ids(strategy, model, target), [])
        model, target, strategy = scene(None)
        person = tracked_person(model, (5.0, 0.4))
        person.advance(person.last_seen + 50 * STEP)                              # 5 s out of sight
        self.assertGreater(radius(person), 7.0)
        self.assertEqual(occluder_ids(strategy, model, target), [person.id])

    def test_static_occluders_and_the_nearer_rule_are_untouched(self):
        model, target, strategy = scene(0.0)
        drum = StaticTrack('drum_x', 'drum', model, POSE, np.array([300, 200, 340, 240]), 0)
        drum.p, drum.confirmed = np.array([5.0, 0.45, 0.6, 1.5]), True
        model.tracks.append(drum)
        tracked_person(model, (11.0, 0.4))                                        # behind the target: not asked
        self.assertEqual(occluder_ids(strategy, model, target), [drum.id])
        self.assertEqual(strategy.people, [])
        box = CAMERA.project_prism(*CAMERA.cam_from_world(POSE), *ring_of(target.cls, target.p),
                                   model.cfg['shrink'])[0]
        self.assertEqual(strategy.occlusion(model, target, POSE, box).moved.tolist(), [True, False, False, False])

    def test_the_decisions_are_traced_and_cleared_each_step(self):
        model, target, strategy = scene(1.0)
        person = tracked_person(model, (5.0, 0.4))
        occluder_ids(strategy, model, target)
        learned = strategy.update(model)
        self.assertEqual(learned['people'], [[target.id, person.id, round(radius(person), 3), 1, 1]])
        self.assertEqual(strategy.update(model), {'moved_boxes': [], 'people': []})


class PartlyVisible(unittest.TestCase):
    """The rule looks at the stated radius, not at the box."""

    def test_a_person_cut_by_the_side_of_the_image_is_still_an_occluder_within_the_cap(self):
        model, target, strategy = scene(1.0, target_xy=(8.0, 4.4))
        xy = (5.0, 3.2)
        box, cut = person_box(xy)
        self.assertTrue(cut['side'] and not cut['feet'], box)
        person = tracked_person(model, xy)
        self.assertEqual(person.last_seen, person.t)                              # boxed in this image
        self.assertLessEqual(radius(person), 1.0)
        self.assertEqual(occluder_ids(strategy, model, target), [person.id])

    def returning_with_the_feet_cut(self, cap):
        """A person back at the image border after 4 s out of sight, feet below the image:
        boxed in this image, bearing only, so the stated radius is well over 1 m."""
        model, target, strategy = scene(cap)
        xy = (2.0, 0.2)
        box, cut = person_box(xy)
        self.assertTrue(cut['feet'], box)
        self.assertIsNone(model.person_meas(POSE, box))                           # no range without a prior
        person = tracked_person(model, xy)
        t = person.last_seen + 40 * STEP
        person.advance(t)
        person.update(*model.person_meas(POSE, box, person.x[:2]), t)
        self.assertEqual(person.last_seen, person.t)
        return model, target, strategy, person

    def test_a_partly_visible_person_over_the_cap_is_not_an_occluder(self):
        model, target, strategy, person = self.returning_with_the_feet_cut(1.0)
        self.assertGreater(radius(person), 1.0)
        self.assertEqual(occluder_ids(strategy, model, target), [])
        self.assertEqual(strategy.people, [[target.id, person.id, round(radius(person), 3), 0, 1]])

    def test_it060_uses_the_same_person(self):
        model, target, strategy, person = self.returning_with_the_feet_cut(None)
        self.assertEqual(occluder_ids(strategy, model, target), [person.id])

    def test_a_partly_visible_person_within_the_cap_is_an_occluder(self):
        """Tracked with the whole body in view, then walking in until the image cuts the
        feet: the range is carried by the track and the radius stays within the cap."""
        model, target, strategy = scene(1.0)
        person = tracked_person(model, (3.0, 0.4))
        cut = {'feet': False}
        for step in range(1, 11):                                                 # 1 m/s towards the camera
            xy = (3.0 - 0.1 * step, 0.4 - 0.02 * step)
            box, cut = person_box(xy)
            t = person.t + STEP
            person.advance(t)
            person.update(*model.person_meas(POSE, box, person.x[:2]), t)
        self.assertTrue(cut['feet'])
        self.assertLessEqual(radius(person), 1.0)
        self.assertEqual(occluder_ids(strategy, model, target), [person.id])

    def test_a_person_only_ever_seen_with_the_feet_cut_stays_over_the_cap(self):
        """Bearing only from the first box: eight boxes in a row do not bring the stated
        radius under 1 m, so this person, though boxed in every image, is refused."""
        model, target, strategy = scene(1.0)
        xy = (2.0, 0.2)
        self.assertTrue(person_box(xy)[1]['feet'])
        person = tracked_person(model, xy)
        self.assertEqual(person.last_seen, person.t)
        self.assertGreater(radius(person), 1.0)
        self.assertEqual(occluder_ids(strategy, model, target), [])


class Runs(unittest.TestCase):
    """On prefixes of session_a. The person is boxed in most of the first images, so a
    cap of 1 m refuses nothing there; a cap of 0.4 m refuses the person whenever it was
    not boxed in that image, which makes the prefix exercise both outcomes."""
    SHORT, LONG, CAP = 30, 40, 0.4

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.short = cls.prefix(cls.SHORT)
        cls.long = cls.prefix(cls.LONG)
        cls.trace_path = cls.root / 'trace.jsonl.gz'
        trace = Trace(cls.trace_path, {})
        cls.traced, _ = run(str(cls.long), settings_with(cls.CAP), trace)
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

    def test_the_cap_acts_both_ways_within_the_short_prefix(self):
        steps = [r for r in read_trace(self.trace_path) if r['type'] == 'step'][:self.SHORT]
        people = [p for s in steps for p in s['observation_model']['people']]
        self.assertTrue(any(p[3] for p in people) and any(not p[3] for p in people),
                        'the causality test needs the person both used and refused')
        for _, _, stated, used, _ in people:
            self.assertEqual(bool(used), stated <= self.CAP)
        ids = {s['t']: {p[1] for p in s['observation_model']['people'] if not p[3]} for s in steps}
        for s in steps:                                # a refused person is in no stored occluder set
            for _, _, occluders in s['observation_model']['moved_boxes']:
                self.assertFalse(ids[s['t']] & set(occluders))

    def test_a_longer_input_changes_nothing_before(self):
        short, _ = run(str(self.short), settings_with(self.CAP))
        self.assertEqual(json.dumps(self.traced[:self.SHORT]), json.dumps(short))

    def test_tracing_changes_nothing(self):
        plain, _ = run(str(self.long), settings_with(self.CAP))
        self.assertEqual(json.dumps(plain), json.dumps(self.traced))


if __name__ == '__main__':
    unittest.main()
