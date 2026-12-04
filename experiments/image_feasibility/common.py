"""Shared loading for the image-feasibility analysis.

ANALYSIS TOOLING ONLY: it reads ground truth. Nothing here is imported by the solver.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import sys

os.environ.setdefault('OMP_NUM_THREADS', '1')

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path[:0] = [str(REPO / 'experiments'), str(REPO / 'solver'), str(REPO / 'tools'), str(REPO / 'benchmark')]
import fit_cost as fc  # noqa: E402
from build_variants import read_jsonl  # noqa: E402
from wm_frames import wrap_angle  # noqa: E402
from worldmodel.geometry import Camera  # noqa: E402
from worldmodel.runner import Poses  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402

PARAMS = json.loads((HERE / 'params.json').read_text())
CACHE = HERE / 'cache'
RESULTS = REPO / 'experiments' / 'results'
BOX_CLASSES = ('pallet', 'container', 'case')
WRONG_RAD = math.radians(PARAMS['wrong_yaw_deg'])


class Variant:
    """One variant of a recorded run (read only)."""

    def __init__(self, run: Path, name: str):
        summary = json.loads((run / 'summary.json').read_text())
        if name in summary['inputs']['held_out_not_run'] or name in ('reversed', 'later_start_b'):
            raise ValueError('held-out variants are never analysed')
        self.run, self.name = run, name
        self.settings = json.loads((run / 'resolved_settings.json').read_text())
        self.session = run / 'sessions' / name
        self.cam = Camera(json.loads((self.session / 'input' / 'calibration.json').read_text()))
        self.poses = Poses(self.session / 'input' / 'robot_poses.jsonl')
        self.labels = fc.detection_labels(self.session, set(self.settings['priors']) | {'person'})
        gt = read_jsonl(self.session / 'ground_truth' / 'ground_truth.jsonl')
        self.truth_rows = gt
        self.truth = {o['gt_id']: o for o in gt[0]['objects']}
        self.images = {r['timestamp_ns']: self.session / 'input' / r['image']
                       for r in read_jsonl(self.session / 'input' / 'recording' / 'images.jsonl')}
        frames = read_jsonl(self.session / 'ground_truth' / 'frames.jsonl')
        self.source_time = {r['timestamp_ns']: r['source_timestamp_ns'] for r in frames}

    def rows(self):
        return read_trace(self.run / 'variants' / self.name / 'trace.jsonl.gz')

    def box_objects(self):
        """Static box-shaped objects whose yaw can be wrong by more than 45 degrees."""
        return [g for g, o in self.truth.items()
                if o['class'] in BOX_CLASSES and not o['moving'] and o['yaw_symmetry_rad'] > 2.0]

    def all_box_objects(self):
        return [g for g, o in self.truth.items() if o['class'] in BOX_CLASSES and not o['moving']]

    def person_xy(self, t):
        """True person positions at image time ``t``, interpolated between snapshots (APPROXIMATE)."""
        if not hasattr(self, '_person'):
            from build_variants import Source, person_track
            self._person = person_track(Source(REPO / 'session_a'))
        u = self.source_time[t]
        out = []
        for points in self._person.values():
            ts, xs, ys = zip(*points)
            out.append((float(np.interp(u, ts, xs)), float(np.interp(u, ts, ys))))
        return out


def true_params(obj: dict) -> np.ndarray:
    """(x, y, yaw, long, short, h); for a drum (x, y, diameter, h)."""
    a, b, h = obj['size_m']
    if obj['class'] == 'drum':
        return np.array([obj['x'], obj['y'], 0.5 * (a + b), h])
    return np.array([obj['x'], obj['y'], obj['yaw'], max(a, b), min(a, b), h])


def yaw_error(p, true_yaw: float) -> float:
    return fc.yaw_error(p, true_yaw)


def source_name(variant: Variant, t: int) -> str:
    return f'{variant.source_time[t]:011d}'
