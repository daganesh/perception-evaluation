"""Read an input folder and run the world model causally over it."""
import bisect
import json
import math
import time

from . import box_refine
from .geometry import Camera
from .world import WorldModel


class Poses:
    """``T_world_robot`` as (x, y, yaw) at an instant, from poses at or before it only.

    The baseline interpolated between the poses around an instant, which reads the
    next pose. Every image and every evaluation instant of the kit's inputs has a
    pose of its own, so both give the same answer there; between poses this holds
    the newest pose at or before the instant (zero-order hold). ``lookups_without_pose``
    counts how often that happened.
    """

    def __init__(self, path):
        self.by_t = {}
        with open(path) as fh:
            for line in fh:
                p = json.loads(line)
                q = p['orientation_xyzw']
                self.by_t[p['timestamp_ns']] = (p['position_m'][0], p['position_m'][1], 2 * math.atan2(q[2], q[3]))
        self.times = sorted(self.by_t)
        self.lookups_without_pose = 0

    def at(self, t):
        if t in self.by_t:
            return self.by_t[t]
        self.lookups_without_pose += 1
        i = bisect.bisect_right(self.times, t) - 1
        return self.by_t[self.times[max(i, 0)]]


def run(inp, settings, trace=None):
    """Snapshots at the evaluation instants of ``inp``; and the final world model."""
    with open(f'{inp}/calibration.json') as fh:
        cam = Camera(json.load(fh))
    poses = Poses(f'{inp}/robot_poses.jsonl')
    with open(f'{inp}/detections.jsonl') as fh:
        dets = [json.loads(line) for line in fh]
    with open(f'{inp}/evaluation_timestamps.json') as fh:
        ev = json.load(fh)['timestamps_ns']
    refiner = box_refine.of(settings, inp)
    wm = WorldModel(cam, settings, trace)
    out = []
    di = 0
    clock = time.perf_counter
    for t in ev:
        while di < len(dets) and dets[di]['timestamp_ns'] <= t:
            d = dets[di]
            start = clock()
            boxes = d['detections'] if refiner is None else refiner(d['timestamp_ns'], d['detections'])
            wm.step(d['timestamp_ns'], poses.at(d['timestamp_ns']), boxes)
            if trace is not None:
                trace.end_step(1e3 * (clock() - start))
            di += 1
        start = clock()
        for k in wm.tracks:
            if k.cls == 'person':
                k.advance(t)
        snap = wm.snapshot(t, poses.at(t))
        out.append(snap)
        if trace is not None:
            trace.snapshot(t, snap, 1e3 * (clock() - start))
    wm.close()
    if refiner is not None:
        refiner.close()
    wm.poses = poses
    return out, wm
