"""Inputs of the box-refinement experiment: snapshot images, their detections, robot
poses and the camera. Nothing here reads ground truth (see ``truth.py`` for that).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys

os.environ.setdefault('OMP_NUM_THREADS', '1')

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path[:0] = [str(HERE), str(REPO / 'experiments' / 'image_feasibility'), str(REPO / 'solver')]
from worldmodel.geometry import Camera  # noqa: E402
from worldmodel.runner import Poses  # noqa: E402

PARAMS = json.loads((HERE / 'params.json').read_text())
CACHE = HERE / 'cache'
RESULTS = REPO / 'experiments' / 'results'
EDGES = ('left', 'top', 'right', 'bottom')


def read_jsonl(path: Path) -> list:
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


class Inputs:
    """What a refinement method may see: images, detections, poses, calibration."""

    def __init__(self, session: Path = REPO / 'session_a'):
        self.session = Path(session)
        inp = self.session / 'input'
        self.calibration = json.loads((inp / 'calibration.json').read_text())
        self.cam = Camera(self.calibration)
        self.poses = Poses(inp / 'robot_poses.jsonl')
        self.times = json.loads((inp / 'evaluation_timestamps.json').read_text())['timestamps_ns']
        self.detections = {r['timestamp_ns']: r['detections'] for r in read_jsonl(inp / 'detections.jsonl')}
        self.images = {r['timestamp_ns']: inp / r['image'] for r in read_jsonl(inp / 'recording' / 'images.jsonl')}

    def boxes(self):
        """(t, detection index, detection) of every static-class box on the snapshot images."""
        for t in self.times:
            for i, d in enumerate(self.detections[t]):
                if d['class'] in PARAMS['classes']:
                    yield t, i, d

    def person_boxes(self, t) -> list:
        return [d['bbox'] for d in self.detections[t] if d['class'] == 'person']
