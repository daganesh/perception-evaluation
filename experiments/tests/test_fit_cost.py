"""Tests of the fit-cost diagnostic (experiments/fit_cost.py).

    python -m unittest discover -s experiments/tests -v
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

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'benchmark'), str(REPO / 'tools'), str(REPO / 'solver')]
import build_variants as bv  # noqa: E402
import fit_cost  # noqa: E402
from worldmodel import settings as settings_mod  # noqa: E402
from worldmodel.geometry import Camera, ring_of  # noqa: E402
from worldmodel.runner import Poses  # noqa: E402
from worldmodel.static import StaticTrack  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402


class Pieces(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(fit_cost.categorise(10.0, 9.0, 1.0), 'wrong_cheaper')
        self.assertEqual(fit_cost.categorise(10.0, 10.5, 1.0), 'right_cheaper_within_margin')
        self.assertEqual(fit_cost.categorise(10.0, 12.0, 1.0), 'right_cheaper_beyond_margin')

    def test_long_axis_does_not_depend_on_the_labelling(self):
        a = np.array([0, 0, 0.2, 1.2, 1.0, 0.8])
        b = np.array([0, 0, 0.2 + math.pi / 2, 1.0, 1.2, 0.8])
        self.assertAlmostEqual(fit_cost.yaw_error(a, 0.2), 0.0)
        self.assertAlmostEqual(fit_cost.yaw_error(b, 0.2), 0.0)
        self.assertAlmostEqual(fit_cost.yaw_error(a, 0.2 + math.pi / 2), math.pi / 2)

    def test_exact_boxes_of_a_container_prefer_its_true_orientation(self):
        settings = settings_mod.load()
        cam = Camera(json.loads((REPO / 'session_a/input/calibration.json').read_text()))
        model = fit_cost._Model(cam, settings)
        truth = (4.0, 1.0, 0.0, 1.2, 1.0, 0.77)
        ring, h = ring_of('container', np.array(truth))
        track = None
        for x, y in ((0.0, -1.0), (0.3, -0.6), (0.6, -0.2), (0.9, 0.2)):
            pose = (x, y, 0.2)
            Rcw, tcw = cam.cam_from_world(np.array(pose))
            box = cam.project_prism(Rcw, tcw, ring, h, model.cfg['shrink'])[0]
            if track is None:
                track = StaticTrack('container_001', 'container', model, pose, box, 0)
            track.add(pose, box, [False] * 4, 0, 1.0)
        before = track.p.copy()
        res = fit_cost.residual_of(track)
        np.testing.assert_array_equal(track.p, before)          # capturing the cost changes nothing
        ev = fit_cost.evaluate(res, truth, before, {})
        for mode in fit_cost.MODES:
            self.assertGreater(ev[f'{mode}_wrong']['cost'], ev[f'{mode}_right']['cost'], mode)
        self.assertLess(ev['fixed_right']['cost'], 1e-6)
        for side in ('right', 'wrong'):
            self.assertLessEqual(ev[f'yaw_fixed_{side}']['cost'], ev[f'fixed_{side}']['cost'] + 1e-6)
            self.assertLessEqual(ev[f'half_{side}']['cost'], ev[f'yaw_fixed_{side}']['cost'] + 1e-6)
            p = ev[f'half_{side}']['p']
            self.assertGreaterEqual(p[3], p[4])                  # the long side stays the long side
        self.assertLessEqual(fit_cost.yaw_error(ev['half_right']['p'], 0.0), math.pi / 4 + 1e-6)
        self.assertGreaterEqual(fit_cost.yaw_error(ev['half_wrong']['p'], 0.0), math.pi / 4 - 1e-6)


class Rebuild(unittest.TestCase):
    def test_rebuilt_boxes_give_the_traced_costs(self):
        images = 25
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            bv.build(bv.DEFAULT_DEFINITION, out, ['identity'])
            session = out / 'identity'
            inp = session / 'input'
            rows = bv.read_jsonl(inp / 'detections.jsonl')
            bv.write_jsonl(inp / 'detections.jsonl', rows[:images])
            clock = json.loads((inp / 'evaluation_timestamps.json').read_text())
            clock['timestamps_ns'] = [rows[images - 1]['timestamp_ns']]
            (inp / 'evaluation_timestamps.json').write_text(json.dumps(clock))
            trace = out / 'trace.jsonl.gz'
            subprocess.run([sys.executable, str(REPO / 'solver/solve.py'), str(inp), str(out / 's.jsonl'),
                            '--trace', str(trace)], check=True, capture_output=True,
                           env={**os.environ, 'OMP_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'})
            settings = settings_mod.load()
            cam = Camera(json.loads((inp / 'calibration.json').read_text()))
            labels = fit_cost.detection_labels(session, set(settings['priors']) | {'person'})
            compared = 0
            for row, tracks, fitted in fit_cost.replay(read_trace(trace), cam, Poses(inp / 'robot_poses.jsonl'),
                                                       settings, labels):
                for tid, fit in fitted.items():
                    if tid not in tracks or fit['chosen'] is None:
                        continue
                    track = tracks[tid]['track']
                    traced = fit['starts'][fit['chosen']]['cost']
                    here = fit_cost.cost(fit_cost.residual_of(track), track.p)
                    self.assertAlmostEqual(here, traced, delta=0.01 + 1e-3 * traced, msg=f'{tid} at {row["t"]}')
                    compared += 1
            self.assertGreater(compared, 100)


if __name__ == '__main__':
    unittest.main()
