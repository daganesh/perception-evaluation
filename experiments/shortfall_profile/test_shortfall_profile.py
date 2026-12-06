"""Tests of the shortfall profile (experiments/shortfall_profile).

    python -m unittest discover -s experiments/shortfall_profile -p 'test_*.py' -v
"""
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO / 'experiments'), str(REPO / 'benchmark'), str(REPO / 'tools'), str(REPO / 'solver')]
import analyse  # noqa: E402
import build_variants as bv  # noqa: E402
import fit_cost  # noqa: E402
import measure  # noqa: E402
import truth_check  # noqa: E402
from worldmodel import settings as settings_mod  # noqa: E402
from worldmodel.geometry import Camera, ring_of  # noqa: E402
from worldmodel.static import StaticTrack  # noqa: E402

GRID = [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08]
APPROACH = [(-9.0, 0.0), (-7.5, 0.3), (-6.0, -0.3), (-4.5, 0.4), (-3.0, -0.4), (-1.5, 0.3), (-0.5, -0.2), (0.3, 0.2)]


def camera():
    return Camera(json.loads((REPO / 'session_a/input/calibration.json').read_text()))


def synthetic_track(cls, truth, shortfall, positions=APPROACH, start=None):
    """A track whose boxes are the exact projections of ``truth`` with ``shortfall``."""
    settings = settings_mod.load()
    cam = camera()
    model = fit_cost._Model(cam, settings)
    ring, h = ring_of(cls, np.array(truth, float))
    track = None
    for n, (x, y) in enumerate(positions):
        pose = (x, y, math.atan2(truth[1] - y, truth[0] - x) * 0.5)
        Rcw, tcw = cam.cam_from_world(np.array(pose))
        box = cam.project_prism(Rcw, tcw, ring, h, [0, 0, 0, shortfall])[0]
        if np.any(np.isnan(box)):
            continue
        if track is None:
            track = StaticTrack(f'{cls}_001', cls, model, pose, box, n)
        track.add(pose, box, [False] * 4, n, 1.0)
    track.p = np.array(truth if start is None else start, float)
    return track


class Estimate(unittest.TestCase):
    def test_vertex_curvature_and_depth_of_a_parabola(self):
        cost = [3.0 + 2000.0 * (s - 0.033) ** 2 for s in GRID]
        e = analyse.estimate(GRID, cost)
        self.assertTrue(e['bracketed'])
        self.assertAlmostEqual(e['s_hat'], 0.033, places=6)
        self.assertAlmostEqual(e['curvature'], 4000.0, places=3)
        self.assertAlmostEqual(e['half_width'], 1 / math.sqrt(4000.0), places=6)
        self.assertAlmostEqual(e['depth'], 2000.0 * (0.05 - 0.033) ** 2 - 2000.0 * (0.03 - 0.033) ** 2, places=6)

    def test_a_minimum_at_the_end_of_the_grid_is_not_bracketed(self):
        e = analyse.estimate(GRID, [float(i) for i in range(len(GRID))])
        self.assertFalse(e['bracketed'])
        self.assertEqual(e['s_hat'], 0.0)
        self.assertIsNone(e['half_width'])
        self.assertFalse(analyse.passes(e, 0.0, 0.015))          # within tolerance, but not bracketed

    def test_passes_needs_the_truth_within_tolerance(self):
        e = analyse.estimate(GRID, [(s - 0.04) ** 2 for s in GRID])
        self.assertTrue(analyse.passes(e, 0.05, 0.015))
        self.assertFalse(analyse.passes(e, 0.06, 0.015))
        self.assertFalse(analyse.passes(e, None, 0.015))


class Rule(unittest.TestCase):
    D = {'must_pass': ['identity', 'no_bottom_bias'], 'noise_seeds': ['s0', 's1', 's2'], 'noise_seeds_passing_min': 2}

    def test_rule(self):
        ok = {'identity': True, 'no_bottom_bias': True, 's0': True, 's1': True, 's2': False}
        self.assertTrue(analyse.rule(ok, self.D))
        self.assertFalse(analyse.rule({**ok, 'no_bottom_bias': False}, self.D))
        self.assertFalse(analyse.rule({**ok, 's1': False}, self.D))
        self.assertFalse(analyse.rule({'identity': True}, self.D))

    def test_verdict(self):
        self.assertEqual(analyse.verdict(True, {2.0: (False, True)}), ('identifiable', None))
        self.assertEqual(analyse.verdict(False, {1.5: (False, True), 2.0: (True, True), 3.0: (True, True)}),
                         ('only_with_enough_approach', 2.0))
        self.assertEqual(analyse.verdict(False, {1.5: (True, False), 2.0: (False, True)}), ('not_identifiable', None))

    def test_stable_from(self):
        self.assertEqual(analyse.stable_from([0.2, 0.4, 0.6, 0.8], [True, False, True, True]), 0.6)
        self.assertIsNone(analyse.stable_from([0.2, 0.4], [True, False]))
        self.assertEqual(analyse.stable_from([0.2, 0.4], [True, True]), 0.2)


class Cost(unittest.TestCase):
    def test_at_the_run_shortfall_the_cost_is_the_solvers(self):
        track = synthetic_track('container', (4.0, 1.0, 0.3, 1.2, 1.0, 0.77), 0.055)
        before, obs = track.p.copy(), list(track.obs)
        res, lo, hi = measure.residual_at(track, 0.055)
        p = np.array([4.1, 0.9, 0.2, 1.15, 1.05, 0.8])
        np.testing.assert_allclose(res(p), fit_cost.residual_of(track)(p))
        np.testing.assert_array_equal(track.p, before)             # nothing is changed
        self.assertEqual(len(track.obs), len(obs))
        self.assertIs(type(track.model.seams['observation_model']).__name__, 'BaselineObservationModel')
        self.assertEqual(list(lo[3:]), [0.2, 0.2, 0.1])
        self.assertEqual(list(hi[3:]), [2.5, 2.5, 2.5])

    def test_another_shortfall_moves_only_the_predicted_bottom_edge(self):
        track = synthetic_track('drum', (5.0, 0.5, 0.6, 0.9), 0.055)
        n = len(track.obs)
        a = measure.residual_at(track, 0.055)[0](track.p)[:4 * n].reshape(n, 4)
        b = measure.residual_at(track, 0.0)[0](track.p)[:4 * n].reshape(n, 4)
        np.testing.assert_allclose(a, 0.0, atol=1e-9)
        np.testing.assert_allclose(b[:, :3], 0.0, atol=1e-9)
        self.assertTrue(np.all(b[:, 3] > 0))                       # predicted bottom lower than the box's

    def test_without_the_height_prior_one_term_fewer_and_height_is_free(self):
        for cls, truth in (('container', (4.0, 1.0, 0.3, 1.2, 1.0, 0.77)), ('drum', (5.0, 0.5, 0.6, 0.9))):
            track = synthetic_track(cls, truth, 0.055)
            full = measure.residual_at(track, 0.055)[0]
            free = measure.residual_at(track, 0.055, height_prior=False)[0]
            self.assertEqual(len(free(track.p)), len(full(track.p)) - 1)
            # the missing term is the one that depends on the prior height alone
            prior_h = track.prior['h']
            want = np.delete(full(track.p), np.argmin(np.abs(full(track.p) - (truth[-1] - prior_h[0]) / prior_h[1])))
            np.testing.assert_allclose(np.sort(free(track.p)), np.sort(want))

    def test_clean_boxes(self):
        cam = camera()
        obs = lambda box, flags: (None, np.array(box, float), np.array(flags, bool), 0, 1.0)  # noqa: E731
        self.assertTrue(measure.is_clean(obs([100, 100, 200, 200], [False] * 4), cam, 3))
        self.assertFalse(measure.is_clean(obs([100, 100, 200, 200], [False, False, False, True]), cam, 3))
        self.assertFalse(measure.is_clean(obs([2, 100, 200, 200], [False] * 4), cam, 3))
        self.assertFalse(measure.is_clean(obs([100, 100, 200, cam.H - 2], [False] * 4), cam, 3))


class Profile(unittest.TestCase):
    def test_exact_boxes_seen_on_an_approach_put_the_minimum_at_their_shortfall(self):
        for cls, truth in (('container', (4.0, 1.0, 0.0, 1.2, 1.0, 0.77)), ('drum', (5.0, 0.5, 0.6, 0.9))):
            for shortfall in (0.0, 0.03, 0.06):
                # the solver's estimate is off, as if it had been fitted with another shortfall
                start = np.array(truth, float)
                start[0] += 0.15
                start[-1] += 0.05
                track = synthetic_track(cls, truth, shortfall, start=start)
                before = track.p.copy()
                prof = measure.profile_track(track, GRID)
                np.testing.assert_array_equal(track.p, before)
                i = GRID.index(shortfall)
                self.assertEqual(int(np.argmin(prof['cost'])), i, (cls, shortfall))
                self.assertLess(prof['cost'][i], 1e-4)
                self.assertTrue(all(prof['converged']))
                np.testing.assert_allclose(prof['p'][i][:2], truth[:2], atol=0.02)
                near, far = measure.range_seen(track)
                self.assertGreater(far / near, 2.0)

    def test_a_previous_minimiser_is_used_as_a_start(self):
        track = synthetic_track('container', (4.0, 1.0, 0.0, 1.2, 1.0, 0.77), 0.03, start=(9.0, 6.0, 1.2, 0.6, 0.6, 0.4))
        cold = measure.profile_track(track, [0.03], sweeps=1, quarter=False, max_nfev=3)
        warm = measure.profile_track(track, [0.03], sweeps=1, quarter=False, max_nfev=3,
                                     previous={0: np.array([4.0, 1.0, 0.0, 1.2, 1.0, 0.77])})
        self.assertLess(warm['cost'][0], 1e-6)
        self.assertGreater(cold['cost'][0], warm['cost'][0])

    def test_sweep_order_starts_at_the_solvers_value(self):
        order = measure.sweep_order([0.0, 0.02, 0.04, 0.06, 0.08], centre=0.055)
        self.assertEqual(order, [3, 4, 2, 1, 0])

    def test_checkpoints(self):
        self.assertEqual(measure.checkpoint_steps(151, [0.1, 0.5, 1.0]), {15: 0.1, 75: 0.5, 150: 1.0})
        self.assertEqual(measure.checkpoint_steps(10, [0.1, 1.0]), {0: 0.1, 9: 1.0})


class Truth(unittest.TestCase):
    def test_true_shortfall_of_an_exact_box(self):
        cam = camera()
        for cls, obj, p in (('container', {'class': 'container', 'x': 4.0, 'y': 1.0, 'yaw': 0.3, 'size_m': [1.0, 1.2, 0.77]},
                             (4.0, 1.0, 0.3, 1.2, 1.0, 0.77)),
                            ('drum', {'class': 'drum', 'x': 5.0, 'y': 0.5, 'yaw': 0.0, 'size_m': [0.6, 0.6, 0.9]},
                             (5.0, 0.5, 0.6, 0.9))):
            track = synthetic_track(cls, p, 0.03)
            got = [measure.true_shortfall(cam, o, obj, 1) for o in track.obs]
            got = [g for g in got if g is not None]
            self.assertGreater(len(got), 3)
            np.testing.assert_allclose(got, 0.03, atol=0.004)      # a drum: 16 sides against 64

    def test_a_true_box_cut_by_the_image_is_not_used(self):
        cam = camera()
        obj = {'class': 'container', 'x': 1.0, 'y': 0.0, 'yaw': 0.0, 'size_m': [1.2, 1.0, 0.77]}
        obs = (np.array([0.0, 0.0, 0.0]), np.array([0.0, 100.0, 639.0, 359.0]), np.zeros(4, bool), 0, 1.0)
        self.assertIsNone(measure.true_shortfall(cam, obs, obj, 1))

    def test_majority_label(self):
        self.assertEqual(measure.majority_label({1: ['a'], 2: ['a'], 3: ['b']}), ('a', 2, 3))
        self.assertEqual(measure.majority_label({1: ['a'], 2: [None]})[0], None)
        self.assertEqual(measure.majority_label({})[0], None)

    def test_variant_truth_is_the_median_by_class(self):
        tracks = [{'cls': 'drum', 'true_shortfalls': [0.04, 0.05, 0.06]}, {'cls': 'pallet', 'true_shortfalls': [0.01]},
                  {'cls': 'case'}]
        t = analyse.variant_truth(tracks)
        self.assertAlmostEqual(t['all'], 0.045)
        self.assertAlmostEqual(t['drum'], 0.05)
        self.assertAlmostEqual(t['box_shaped'], 0.01)
        self.assertEqual(t['boxes_used'], 4)


class TruthCheck(unittest.TestCase):
    def test_line_recovers_a_share_and_an_offset(self):
        h = np.linspace(20, 200, 50)
        fit = truth_check.line(h, 1.5 + 0.06 * h)
        for key, want in (('ls_share', 0.06), ('ls_offset_px', 1.5), ('theil_sen_share', 0.06), ('theil_sen_offset_px', 1.5)):
            self.assertAlmostEqual(fit[key], want, places=6)


def fake_track(tid, cls, s0, near, far, grid, weight=1000.0, true=()):
    cost = [weight * (s - s0) ** 2 for s in grid]
    prof = {'cost': cost, 'converged': [True] * len(grid), 'p': [[0.0, 0.0, 0.6, 0.9]] * len(grid)}
    return {'id': tid, 'cls': cls, 'boxes': 10, 'clean_boxes': 10, 'solver_p': [0, 0, 0.6, 0.9], 'range_near_m': near,
            'range_far_m': far, 'object': tid, 'boxes_of_object': 10, 'labelled_boxes': 10,
            'profiles': {'all_boxes': prof, 'clean_boxes': prof, 'no_height_prior': prof}, 'true_shortfalls': list(true)}


class Analyse(unittest.TestCase):
    def setUp(self):
        self.params = measure.load_params()
        self.params['time_fractions'] = [1.0]
        self.grid = self.params['grid']

    def measured(self, estimates):
        """variant -> one checkpoint of three far-seen tracks (minimum at the truth) and three
        tracks seen over a narrow range (minimum at ``estimates[variant]``, heavier)."""
        out = {}
        for v, (truth, narrow) in estimates.items():
            tracks = [fake_track(f'd{i}', 'drum', truth, 2.0, 8.0, self.grid, true=[truth] * 5) for i in range(3)]
            tracks += [fake_track(f'p{i}', 'pallet', narrow, 6.0, 7.0, self.grid, weight=5000.0) for i in range(3)]
            out[v] = {'variant': v, 'images': 10, 'grid': self.grid, 'run_shortfall': 0.055,
                      'checkpoints': [{'fraction': 1.0, 'image': 9, 't_s': 1.0, 'tracks': tracks}],
                      'rebuild_cost_error': {'fits_compared': 5, 'median': 0.0, 'max': 0.001}}
        return out

    def variants(self, narrow_offset):
        d = self.params['decision']
        return {v: ((0.0 if v == 'no_bottom_bias' else 0.05), (0.0 if v == 'no_bottom_bias' else 0.05) + narrow_offset)
                for v in d['must_pass'] + d['noise_seeds']}

    def test_identifiable(self):
        a = analyse.analyse(self.measured(self.variants(0.0)), self.params)
        self.assertEqual(a['verdict'], 'identifiable')
        self.assertTrue(a['rebuild_check']['passed'])
        self.assertAlmostEqual(a['variants']['no_bottom_bias']['final']['all_boxes']['s_hat'], 0.0, places=6)
        self.assertEqual(a['variants']['identity']['stable_from'], 1.0)
        self.assertIn('**Verdict: identifiable**', analyse.markdown(a, self.params, {'run': 'x'}))

    def test_only_with_enough_approach(self):
        a = analyse.analyse(self.measured(self.variants(0.04)), self.params)
        self.assertEqual((a['verdict'], a['approach_ratio']), ('only_with_enough_approach', 1.5))
        self.assertFalse(a['variants']['identity']['final']['all_boxes']['passes'])
        self.assertTrue(a['variants']['identity']['final']['ratio_ge_3.0']['passes'])
        self.assertFalse(a['variants']['identity']['classes']['agree'])
        bands = {b['ratio_from']: b for b in a['per_track']['bands']}
        self.assertEqual(bands[0.0]['within_tolerance'], 0)
        self.assertEqual(bands[3.0]['within_tolerance'], bands[3.0]['tracks'])
        self.assertLess(a['per_track']['spearman_error_vs_ratio'], 0)

    def test_not_identifiable(self):
        m = self.measured(self.variants(0.04))
        for v in m.values():                                   # nothing was seen over a wide range
            for t in v['checkpoints'][0]['tracks']:
                t['range_far_m'] = t['range_near_m'] * 1.2
        a = analyse.analyse(m, self.params)
        self.assertEqual(a['verdict'], 'not_identifiable')
        analyse.markdown(a, self.params, {'run': 'x'})

    def test_a_failed_rebuild_is_reported(self):
        m = self.measured(self.variants(0.0))
        m['identity']['rebuild_cost_error']['max'] = 1.0
        self.assertFalse(analyse.analyse(m, self.params)['rebuild_check']['passed'])


class EndToEnd(unittest.TestCase):
    def test_a_short_recorded_run(self):
        images = 25
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            bv.build(bv.DEFAULT_DEFINITION, run / 'sessions', ['identity'])
            inp = run / 'sessions' / 'identity' / 'input'
            rows = bv.read_jsonl(inp / 'detections.jsonl')
            bv.write_jsonl(inp / 'detections.jsonl', rows[:images])
            clock = json.loads((inp / 'evaluation_timestamps.json').read_text())
            clock['timestamps_ns'] = [rows[images - 1]['timestamp_ns']]
            (inp / 'evaluation_timestamps.json').write_text(json.dumps(clock))
            (run / 'variants' / 'identity').mkdir(parents=True)
            subprocess.run([sys.executable, str(REPO / 'solver/solve.py'), str(inp), str(run / 's.jsonl'),
                            '--trace', str(run / 'variants' / 'identity' / 'trace.jsonl.gz')], check=True,
                           capture_output=True, env={**os.environ, 'OMP_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'})
            (run / 'resolved_settings.json').write_text(json.dumps(settings_mod.load()))
            params = measure.load_params()
            params['grid'] = [0.035, 0.055, 0.075]
            params['time_fractions'] = [0.4, 1.0]
            params['configurations']['clean_boxes']['time_fractions'] = [1.0]
            params['configurations']['no_height_prior']['time_fractions'] = [1.0]
            params['optimiser']['max_nfev'] = 30
            m = measure.measure_variant(run, 'identity', params)
        self.assertEqual(m['images'], images)
        self.assertEqual([c['image'] for c in m['checkpoints']], [9, 24])
        self.assertGreater(m['rebuild_cost_error']['fits_compared'], 100)
        self.assertLess(m['rebuild_cost_error']['max'], params['rebuild_check']['max_abs_cost_difference'])
        first, last = m['checkpoints']
        self.assertGreater(len(last['tracks']), 5)
        for t in first['tracks']:
            self.assertEqual(set(t['profiles']), {'all_boxes'})
            self.assertNotIn('true_shortfalls', t)
        for t in last['tracks']:
            self.assertGreaterEqual(t['boxes'], 3)
            self.assertIn('true_shortfalls', t)
            prof = t['profiles']['all_boxes']
            self.assertEqual(len(prof['cost']), 3)
        self.assertTrue(any(t['true_shortfalls'] for t in last['tracks']))
        a = analyse.analyse({'identity': json.loads(json.dumps(measure._rounded(m)))}, params)
        self.assertIn(a['verdict'], analyse.VERDICTS)
        self.assertIsNotNone(a['variants']['identity']['truth']['all'])


if __name__ == '__main__':
    unittest.main()
