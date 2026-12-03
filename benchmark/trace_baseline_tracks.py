#!/usr/bin/env python3
"""Which detection boxes built a track of the baseline, and whether they are labelled false.

    trace_baseline_tracks.py VARIANT OBJECT_ID ... [--include-held-out]

Needs a built variant (benchmark/run.py or build_variants.py). Runs baseline/solve.py,
unchanged on disk, with a snapshot at every image, and observes its tracks from
outside. Diagnostic tooling that reads ground truth: never part of a solver.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
import sys

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / "baseline"), str(REPO / "benchmark"), str(REPO / "tools")]
import build_variants as bv  # noqa: E402
import run  # noqa: E402
import solve  # noqa: E402


def trace(session: Path, wanted: set[str], work: Path) -> dict:
    """id -> report times, world positions and the ``(time, box)`` list behind the track."""
    measured: dict[tuple, tuple] = {}
    person_boxes: dict[str, list] = {}
    found: dict[str, dict] = {}
    measure, birth, update = solve.WorldModel.person_meas, solve.PersonTrack.__init__, solve.PersonTrack.update
    snapshot = solve.WorldModel.snapshot

    def person_meas(self, pose, box, prior_xy=None):
        result = measure(self, pose, box, prior_xy)
        if result is not None:
            measured[tuple(np.round(result[0], 6))] = tuple(box)
        return result

    def person_birth(self, tid, cam, cfg, z, R, t):
        birth(self, tid, cam, cfg, z, R, t)
        person_boxes[tid] = [(t, measured.get(tuple(np.round(z, 6))))]

    def person_update(self, z, R, t):
        update(self, z, R, t)
        person_boxes[self.id].append((t, measured.get(tuple(np.round(z, 6)))))

    def world_snapshot(self, t, pose):
        result = snapshot(self, t, pose)
        c, s = math.cos(pose[2]), math.sin(pose[2])
        for track in self.tracks:
            row = next((o for o in result["objects"] if o["object_id"] == track.id), None)
            if track.id not in wanted or row is None:
                continue
            entry = found.setdefault(track.id, {"times": [], "xy": []})
            entry["times"].append(t)
            entry["xy"].append((pose[0] + c * row["x"] - s * row["y"], pose[1] + s * row["x"] + c * row["y"]))
            entry["boxes"] = (list(person_boxes[track.id]) if track.cls == "person"
                              else [(o[3], tuple(o[1])) for o in track.obs])
        return result

    solve.WorldModel.person_meas, solve.WorldModel.snapshot = person_meas, world_snapshot
    solve.PersonTrack.__init__, solve.PersonTrack.update = person_birth, person_update
    try:
        solve.run(str(run.all_frames_input(session, work)))
    finally:
        solve.WorldModel.person_meas, solve.WorldModel.snapshot = measure, snapshot
        solve.PersonTrack.__init__, solve.PersonTrack.update = birth, update
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("variant")
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--include-held-out", action="store_true")
    args = ap.parse_args()
    names, _ = run.select(bv.load_definition(bv.DEFAULT_DEFINITION), [args.variant], args.include_held_out)
    if not names:
        ap.error(f"{args.variant} is held out")
    session = bv.DEFAULT_OUT / args.variant
    found = trace(session, set(args.ids), REPO / "benchmark_out" / "trace" / args.variant)
    detections = bv.read_jsonl(session / "input" / "detections.jsonl")
    associations = bv.read_jsonl(session / "ground_truth" / "detection_associations.jsonl")
    source = {r["timestamp_ns"]: r["source_index"]
              for r in bv.read_jsonl(session / "ground_truth" / "frames.jsonl")}
    statics = [o for o in bv.read_jsonl(session / "ground_truth" / "ground_truth.jsonl")[0]["objects"]
               if not o["moving"]]
    labels = {(d["timestamp_ns"], tuple(map(float, b["bbox"]))): (a["gt_id"], b["confidence"])
              for d, row in zip(detections, associations)
              for b, a in zip(d["detections"], row["associations"])}
    for tid in args.ids:
        if tid not in found:
            print(f"== {tid}: never reported")
            continue
        entry = found[tid]
        x, y = np.mean(entry["xy"], 0)
        print(f"== {tid}: reported in {len(entry['times'])} images, {entry['times'][0] / 1e9:.2f} to "
              f"{entry['times'][-1] / 1e9:.2f} s, mean world position ({x:.2f}, {y:.2f})")
        if not tid.startswith("person"):
            near = sorted((math.hypot(o["x"] - x, o["y"] - y), o["gt_id"], o["class"]) for o in statics)[:3]
            print("   nearest static objects:", ", ".join(f"{g} ({c}) {d:.2f} m" for d, g, c in near))
        for t, box in entry["boxes"]:
            label, confidence = labels.get((t, tuple(map(float, box))), ("?", None)) if box else ("?", None)
            print(f"   box at {t / 1e9:6.2f} s (source image {source[t]:3d}) "
                  f"{None if box is None else [int(v) for v in box]} label {label or 'FALSE'} conf {confidence}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
