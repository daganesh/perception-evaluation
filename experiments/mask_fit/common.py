"""Shared set-up of the mask-overlap fit: paths, parameters and the loader of a run's
*inputs*.

Nothing here reads ground truth. The method (method.py) uses only this loader.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys

os.environ.setdefault('OMP_NUM_THREADS', '1')

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
IMGFEAS = REPO / 'experiments' / 'image_feasibility'
sys.path[:0] = [str(HERE), str(REPO / 'experiments'), str(REPO / 'solver'), str(REPO / 'tools'),
                str(REPO / 'benchmark')]
sys.path.append(str(IMGFEAS))           # shapes.py, segment.py (pure geometry / image code)

import fit_cost as fc  # noqa: E402
from build_variants import read_jsonl  # noqa: E402
from worldmodel.geometry import Camera  # noqa: E402
from worldmodel.runner import Poses  # noqa: E402
from worldmodel.trace import read as read_trace  # noqa: E402

PARAMS = json.loads((HERE / 'params.json').read_text())
CACHE = HERE / 'cache'
RESULTS = REPO / 'experiments' / 'results'
HELD_OUT = ('reversed', 'later_start_b')


class RunInputs:
    """One variant of a recorded run, without its ground truth (read only)."""

    def __init__(self, run: Path, name: str):
        if name in HELD_OUT:
            raise ValueError('held-out variants are never analysed')
        self.run, self.name = Path(run), name
        self.settings = json.loads((self.run / 'resolved_settings.json').read_text())
        inp = self.run / 'sessions' / name / 'input'
        self.cam = Camera(json.loads((inp / 'calibration.json').read_text()))
        self.poses = Poses(inp / 'robot_poses.jsonl')
        self.images = {r['timestamp_ns']: inp / r['image'] for r in read_jsonl(inp / 'recording' / 'images.jsonl')}

    def rows(self):
        return read_trace(self.run / 'variants' / self.name / 'trace.jsonl.gz')

    def replay(self, rows):
        """fit_cost.replay without detection labels (they come from ground truth)."""
        labels = {r['t']: [None] * len(r['dets']) for r in rows if r['type'] == 'step'}
        return fc.replay(rows, self.cam, self.poses, self.settings, labels)
