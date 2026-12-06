"""Tests of the round-2 additions (size from the box fit, mask step only where unsure), on the
synthetic scene of test_mask_fit.py (no recording needed).

    python -m unittest discover -s experiments/mask_fit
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
from common import PARAMS, RunInputs, fc  # noqa: E402
import method  # noqa: E402
import test_mask_fit as scene  # noqa: E402

PARAMS2 = json.loads((HERE / 'params_round2.json').read_text())


def small_params(**unsure):
    p = copy.deepcopy(PARAMS2)
    p['optimiser'].update(restarts=3, max_evals_per_start=40, polish_evals=30)
    p['unsure'].update(unsure)
    return p


def replay(root, config_id, params=None):
    params = params or small_params()
    return method.Replay(RunInputs(root, 'identity'), params['configs'][config_id], params).run().result()


class Parameters(unittest.TestCase):
    def test_shared_blocks_are_round_one_unchanged(self):
        # round 2 has no evaluation block of its own: the criteria are read from params.json
        self.assertNotIn('evaluation', PARAMS2)
        for key, value in PARAMS.items():
            if key not in ('comment', 'configs', 'evaluation'):
                self.assertEqual(PARAMS2[key], value, key)

    def test_reference_and_a_are_round_one_configurations(self):
        for new, old in (('r1_main', 'comb_proj'), ('a', 'comb_proj_noexplore')):
            c = PARAMS2['configs'][new]
            self.assertEqual((c['size'], c['unsure']), ('fit', False))
            for key in ('mask', 'box', 'init', 'explore'):
                self.assertEqual(c[key], PARAMS['configs'][old][key], key)


class SizeFromTheSolver(unittest.TestCase):
    def test_alignment_matches_side_lengths(self):
        prev = np.array([0, 0, 0.2, 1.2, 0.8, 0.5])
        self.assertAlmostEqual(method.aligned_yaw(prev, 1.19, 0.82), 0.2)
        self.assertAlmostEqual(method.aligned_yaw(prev, 0.82, 1.19), 0.2 + math.pi / 2)

    def test_the_two_namings_of_one_footprint_cost_the_same(self):
        mode = PARAMS2['exploration']['modes']['normal']
        prev = np.array([1.0, 2.0, 0.3, 1.2, 0.8, 0.5])
        p = np.array([1.05, 2.0, 0.4, 1.25, 0.85, 0.5])
        q = np.array([1.05, 2.0, 0.4 + math.pi / 2, 0.85, 1.25, 0.5])
        self.assertAlmostEqual(method.pose_time_cost(p, prev, mode), method.pose_time_cost(q, prev, mode))
        turned = p + np.array([0, 0, math.pi / 2, 0, 0, 0])      # a real quarter turn is not free
        self.assertGreater(method.pose_time_cost(turned, prev, mode), method.pose_time_cost(p, prev, mode) + 1)


class Unsure(unittest.TestCase):
    @staticmethod
    def residual(yaw_weight: float, edge: float):
        """Eight boxes' worth of edge residuals of size ``edge`` plus a yaw term, four priors."""
        def r(p):
            data = np.full(32, edge)
            data[0] += yaw_weight * math.sin(fc.long_axis(p))
            return np.concatenate([data, np.zeros(4)])
        return r

    def test_each_criterion(self):
        cfg = PARAMS2['unsure']
        long_box = np.array([0.0, 0.0, 0.0, 1.4, 0.6, 0.5])
        sure = method.unsure_test(self.residual(10.0, 0.1), long_box, 20, cfg)
        self.assertEqual(sure['why'], [])
        self.assertGreater(sure['gap'], cfg['yaw_gap_below'])
        self.assertEqual(method.unsure_test(self.residual(10.0, 0.1), long_box, 6, cfg)['why'], ['young'])
        self.assertEqual(method.unsure_test(self.residual(0.0, 0.1), long_box, 20, cfg)['why'], ['yaw_gap'])
        self.assertEqual(method.unsure_test(self.residual(10.0, 1.2), long_box, 20, cfg)['why'], ['poor_fit'])
        square = np.array([0.0, 0.0, 0.0, 1.0, 0.95, 0.5])
        self.assertIsNone(method.unsure_test(self.residual(0.0, 0.1), square, 20, cfg)['gap'])

    def test_recent_fit_cost_uses_the_newest_boxes_only(self):
        r = lambda p: np.concatenate([np.zeros(40), np.ones(8), np.full(4, 100.0)])  # noqa: E731
        self.assertAlmostEqual(method.recent_fit_cost(r, np.zeros(6), 2), 2.0)
        self.assertAlmostEqual(method.recent_fit_cost(r, np.zeros(6), 20), 4.0 / 12)


class Replayed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix='maskfit2_'))
        scene.make_run(cls.tmp / 'run')
        # never unsure beyond the young boxes: every later step must be skipped
        cls.quiet = small_params(yaw_gap_below=-1e12, fit_cost_per_box_above=1e12)
        cls.main = replay(cls.tmp / 'run', 'abc')

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_b_the_size_is_the_box_fits(self):
        result = replay(self.tmp / 'run', 'ab')
        fitted = [r for r in result['records'] if r['fit']]
        self.assertGreater(len(fitted), 5)
        for r in fitted:
            np.testing.assert_array_equal(r['p'][3:], r['p_now'][3:])
        self.assertTrue(any(not np.array_equal(r['p'][:3], r['p_now'][:3]) for r in fitted))

    def test_c_sure_steps_are_the_box_fit_and_make_no_view(self):
        result = replay(self.tmp / 'run', 'abc', self.quiet)
        skipped = [r for r in result['records'] if r['skipped']]
        self.assertTrue(skipped)
        for r in result['records']:
            self.assertEqual(r['skipped'], r['n_obs'] > self.quiet['unsure']['young_boxes'])
        for r in skipped:
            np.testing.assert_array_equal(r['p'], r['p_now'])
            self.assertFalse(r['fit'])
            self.assertNotIn('c', r)

    def test_c_always_unsure_equals_ab(self):
        always = small_params(yaw_gap_below=1e12, fit_cost_per_box_above=-1.0, square_rel=0.0)
        a = replay(self.tmp / 'run', 'abc', always)
        b = replay(self.tmp / 'run', 'ab', always)
        self.assertEqual(scene.flatten(a), scene.flatten(b))

    def test_every_configuration_runs_without_ground_truth(self):
        self.assertFalse((self.tmp / 'run' / 'sessions' / 'identity' / 'ground_truth').exists())
        for config_id in PARAMS2['configs']:
            self.assertTrue(replay(self.tmp / 'run', config_id)['estimates'], config_id)

    def test_same_input_same_output(self):
        self.assertEqual(scene.flatten(self.main), scene.flatten(replay(self.tmp / 'run', 'abc')))

    def test_causal_the_future_cannot_change_the_past(self):
        other = self.tmp / 'changed'
        shutil.copytree(self.tmp / 'run', other)
        inp = other / 'sessions' / 'identity' / 'input'
        rng = np.random.default_rng(5)
        for i in range(scene.N_IMAGES):
            if i * scene.STEP_NS > scene.CUT:
                cv2.imwrite(str(inp / f'recording/images/{i:03d}.png'),
                            rng.integers(0, 256, (360, 640, 3)).astype(np.uint8))
        path = other / 'variants' / 'identity' / 'trace.jsonl.gz'
        with gzip.open(path, 'rt') as fh:
            rows = [json.loads(line) for line in fh]
        for r in rows:
            if r.get('type') == 'step' and r['t'] > scene.CUT:
                for s in r['tracks']:
                    if s['cls'] != 'person':
                        s['p'][0] += 2.0
                for d in r['dets']:
                    d[1] = [v + 7 for v in d[1]]
        with gzip.open(path, 'wt') as fh:
            fh.write(''.join(json.dumps(r) + '\n' for r in rows))
        changed = replay(other, 'abc')
        self.assertEqual(scene.flatten(self.main, scene.CUT), scene.flatten(changed, scene.CUT))
        self.assertNotEqual(scene.flatten(self.main), scene.flatten(changed))


if __name__ == '__main__':
    unittest.main()
