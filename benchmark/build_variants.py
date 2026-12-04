#!/usr/bin/env python3
"""Build variant sessions of a recording from a JSON definition file.

    build_variants.py [--definition benchmark/variants.json] [--out benchmark_out/sessions]
                      [--variants NAME ...]

Writes OUT/<variant>/{input,ground_truth}/ in the layout of session_a. Images are
symlinked, never copied. Evaluation tooling only: it reads ground truth and must
never be imported by a solver. docs/variants.md describes the rules and their limits.

A variant is a sequence of source frames (image indices of the source recording)
plus optional detection perturbations. Output time advances by the source time
between consecutive frames (in either direction) divided by `speed`.
"""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import random
import shutil
import sys

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
from wm_frames import interpolate_pose, quat_yaw, wrap_angle  # noqa: E402

DEFAULT_DEFINITION = REPO / "benchmark" / "variants.json"
DEFAULT_OUT = REPO / "benchmark_out" / "sessions"
POSE_PERIOD_NS = 1e9 / 30
PERSON_VMAX = 1.5
EVIDENCE = ("none", "glimpsed", "visible")


def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")


class Source:
    """The source recording with its ground truth, checked for the assumptions used here."""

    def __init__(self, session: Path):
        self.session = session
        inp, gt = session / "input", session / "ground_truth"
        self.images = read_jsonl(inp / "recording" / "images.jsonl")
        self.detections = read_jsonl(inp / "detections.jsonl")
        self.poses = read_jsonl(inp / "robot_poses.jsonl")
        self.associations = read_jsonl(gt / "detection_associations.jsonl")
        self.truth = read_jsonl(gt / "ground_truth.jsonl")
        self.times = [r["timestamp_ns"] for r in self.images]
        assert self.times == [r["timestamp_ns"] for r in self.detections]
        assert self.times == [r["timestamp_ns"] for r in self.associations]
        assert self.times[0] == 0 and all(a < b for a, b in zip(self.times, self.times[1:]))
        for det, ass in zip(self.detections, self.associations):
            assert [a["detection_index"] for a in ass["associations"]] == list(range(len(det["detections"])))
        index = {t: i for i, t in enumerate(self.times)}
        #: source frame index -> ground truth record
        self.snapshots = {index[g["timestamp_ns"]]: g for g in self.truth}
        self.pose_at_time = {p["timestamp_ns"]: p for p in self.poses}
        assert all(t in self.pose_at_time for t in self.times)
        self.pose_tuples = sorted((p["timestamp_ns"], p["position_m"][0], p["position_m"][1],
                                   quat_yaw(*p["orientation_xyzw"])) for p in self.poses)
        #: source frame index -> ids with a labelled box in the original detections
        self.boxed = [{a["gt_id"] for a in row["associations"] if a["gt_id"] is not None}
                      for row in self.associations]
        self.statics = {}
        for g in self.truth:
            for o in g["objects"]:
                if not o["moving"]:
                    fixed = (o["x"], o["y"], o["yaw"])
                    assert self.statics.setdefault(o["gt_id"], fixed) == fixed, "a static object moved"


def frame_sequence(source: Source, spec: dict) -> tuple[list[int], list[int]]:
    """``(source frame indices, output timestamps)`` of a variant."""
    speed = float(spec.get("speed", 1.0))
    frames: list[int] = []
    for first, last in spec["segments"]:
        step = 1 if last >= first else -1
        frames += list(range(first, last + step, step))
    if speed != 1.0:
        if speed < 1.0:
            raise ValueError("speed below 1 is not supported")
        if len(spec["segments"]) != 1 or frames[-1] < frames[0]:
            raise ValueError("speed is supported for one forward segment only")
        # keep every snapshot frame; between two of them keep evenly spread frames,
        # as many as the elapsed time divided by the speed allows
        start, end = frames[0], frames[-1]
        anchors = sorted({start, end} | {i for i in source.snapshots if start < i < end})
        kept = [start]
        for a, b in zip(anchors, anchors[1:]):
            n = math.floor((b - start) / speed + 0.5) - math.floor((a - start) / speed + 0.5)
            n = max(n, 1)
            kept += [math.floor(a + k * (b - a) / n + 0.5) for k in range(1, n + 1)]
        frames = kept
    times, travelled = [0], 0
    for a, b in zip(frames, frames[1:]):
        travelled += abs(source.times[b] - source.times[a])
        times.append(travelled if speed == 1.0 else round(travelled / speed))
    assert all(a < b for a, b in zip(times, times[1:])), "timestamps not strictly increasing"
    return frames, times


def directions(frames: list[int]) -> list[int]:
    """+1 where playback runs forwards into a frame, -1 where backwards (first frame: outgoing)."""
    out = [1 if b > a else -1 for a, b in zip(frames, frames[1:])]
    return [out[0] if out else 1] + out


def build_poses(source: Source, frames: list[int], times: list[int], speed: float) -> list[dict]:
    """Robot poses on the variant clock, about 30 Hz, with one at every image timestamp.

    At speed 1 these are the source poses themselves, re-timed. Otherwise they are
    interpolated from the source poses (position linear, yaw on the shorter arc).
    """
    pose_times = [p[0] for p in source.pose_tuples]
    out = [{**source.pose_at_time[source.times[frames[0]]], "timestamp_ns": 0}]
    for k in range(1, len(frames)):
        sa, sb = source.times[frames[k - 1]], source.times[frames[k]]
        ta, tb = times[k - 1], times[k]
        end = {**source.pose_at_time[sb], "timestamp_ns": tb}
        if speed == 1.0:
            between = [s for s in pose_times if min(sa, sb) < s < max(sa, sb)]
            if sb < sa:
                between.reverse()
            out += [{**source.pose_at_time[s], "timestamp_ns": ta + abs(s - sa)} for s in between]
        else:
            n = max(1, round((tb - ta) / POSE_PERIOD_NS))
            for j in range(1, n):
                f = j / n
                x, y, yaw = interpolate_pose(source.pose_tuples, round(sa + f * (sb - sa)), 200_000_000)
                out.append({**source.pose_at_time[sa], "timestamp_ns": round(ta + f * (tb - ta)),
                            "position_m": [x, y, 0.0],
                            "orientation_xyzw": [0.0, 0.0, math.sin(yaw / 2), math.cos(yaw / 2)]})
        out.append(end)
    return out


def perturb(boxes: list[dict], labels: list[str | None], steps: list[dict], rng: random.Random,
            width: int, height: int) -> tuple[list[dict], list[str | None]]:
    """Apply the perturbations to one image's boxes; labels stay with their boxes."""
    out_boxes, out_labels = [], []
    for box, label in zip(boxes, labels):
        box = {**box, "bbox": list(box["bbox"])}
        keep = True
        for step in steps:
            x0, y0, x1, y1 = box["bbox"]
            w, h = x1 - x0 + 1, y1 - y0 + 1
            if step["type"] == "drop":
                if rng.random() < step["probability"]:
                    keep = False
                    break
            elif step["type"] == "edge_jitter":
                s = step["sigma_rel"]
                b = [x0 + rng.gauss(0, s * w), y0 + rng.gauss(0, s * h),
                     x1 + rng.gauss(0, s * w), y1 + rng.gauss(0, s * h)]
                b = [max(0, min(lim - 1, round(v))) for v, lim in zip(b, (width, height, width, height))]
                box["bbox"] = [b[0], b[1], max(b[0], b[2]), max(b[1], b[3])]
            elif step["type"] == "remove_bottom_bias":
                f = step["fraction"]
                if y1 < height - 2:     # a box cut by the image border has no shortfall to undo
                    box["bbox"][3] = min(height - 1, round(y1 + f / (1 - f) * (y1 - y0)))
            else:
                raise ValueError(f"unknown perturbation {step['type']!r}")
        if keep:
            out_boxes.append(box)
            out_labels.append(label)
    return out_boxes, out_labels


def evidence_bounds(source: Source, gt_id: str, shown: set[int]) -> tuple[int, int]:
    """Lower and upper bound of ``image_evidence`` after the source frames ``shown``.

    The source gives evidence only cumulatively, at its snapshot frames. A level
    is certain if a shown frame has a labelled box or is a snapshot with the object
    in view (visible), or if the whole run of frames in which the source's level
    first rose to it has been shown. It is possible if a shown frame is not later
    than a source snapshot at that level.
    """
    snaps = sorted(source.snapshots)
    level_at = {}
    in_view_at = set()
    for i in snaps:
        o = next(o for o in source.snapshots[i]["objects"] if o["gt_id"] == gt_id)
        level_at[i] = EVIDENCE.index(o["image_evidence"])
        if o["in_view"]:
            in_view_at.add(i)
    low = 0
    if any(gt_id in source.boxed[i] or i in in_view_at for i in shown):
        low = 2
    previous, level = -1, 0
    for i in snaps:
        if level_at[i] > level and all(j in shown for j in range(previous + 1, i + 1)):
            low = max(low, level_at[i])
        previous, level = i, level_at[i]
    high = 0
    for j in shown:
        later = next((i for i in snaps if i >= j), snaps[-1])
        high = max(high, level_at[later])
    return low, max(low, high)


def build_truth(source: Source, frames: list[int], times: list[int],
                labels: list[list[str | None]]) -> tuple[list[dict], list[dict], list[dict]]:
    """``(ground truth, ground truth with upper-bound evidence, ambiguous evidence entries)``.

    Snapshots are the output frames (after the first instant) that show a source
    snapshot frame: only there are in_view and the person's position known.
    """
    direction = directions(frames)
    first: dict[str, int] = {}
    last: dict[str, int] = {}
    shown: set[int] = set()
    low_rows, high_rows, ambiguous = [], [], []
    for k, (i, t) in enumerate(zip(frames, times)):
        shown.add(i)
        here = {label for label in labels[k] if label is not None}
        for gt_id in here:
            first.setdefault(gt_id, t)
            last[gt_id] = t
        if t == 0 or i not in source.snapshots:
            continue
        low_objects, high_objects = [], []
        for o in source.snapshots[i]["objects"]:
            gt_id = o["gt_id"]
            low, high = evidence_bounds(source, gt_id, shown)
            row = dict(o)
            if o["moving"] and direction[k] < 0 and o["yaw"] is not None:
                row["yaw"] = wrap_angle(o["yaw"] + math.pi)     # walks the other way in playback
            row["eligibility"] = ("observed" if gt_id in here else
                                  "remembered" if gt_id in first else "never_observable")
            row["first_observable_timestamp_ns"] = first.get(gt_id)
            row["last_observable_timestamp_ns"] = last.get(gt_id)
            row["image_evidence"] = EVIDENCE[low]
            low_objects.append(row)
            high_objects.append({**row, "image_evidence": EVIDENCE[high]})
            if low != high:
                ambiguous.append({"timestamp_ns": t, "gt_id": gt_id, "low": EVIDENCE[low],
                                  "high": EVIDENCE[high], "due": gt_id in first})
        base = {**source.snapshots[i], "timestamp_ns": t}
        low_rows.append({**base, "objects": low_objects})
        high_rows.append({**base, "objects": high_objects})
    return low_rows, high_rows, ambiguous


def person_track(source: Source) -> dict[str, list[tuple[int, float, float]]]:
    """Source ``(timestamp, x, y)`` of every moving object at the source snapshots."""
    tracks: dict[str, list] = {}
    for i in sorted(source.snapshots):
        for o in source.snapshots[i]["objects"]:
            if o["moving"]:
                tracks.setdefault(o["gt_id"], []).append((source.times[i], o["x"], o["y"]))
    return tracks


def peak_speed(truth: list[dict]) -> float:
    """Peak mean speed of a moving object between consecutive snapshots of a ground truth."""
    peak = 0.0
    for a, b in zip(truth, truth[1:]):
        before = {o["gt_id"]: o for o in a["objects"] if o["moving"]}
        for o in b["objects"]:
            if o["gt_id"] in before:
                d = math.hypot(o["x"] - before[o["gt_id"]]["x"], o["y"] - before[o["gt_id"]]["y"])
                peak = max(peak, d / ((b["timestamp_ns"] - a["timestamp_ns"]) / 1e9))
    return peak


def build_variant(source: Source, spec: dict, out: Path) -> dict:
    """Write one variant session to ``out`` and return its build record."""
    speed = float(spec.get("speed", 1.0))
    frames, times = frame_sequence(source, spec)
    calibration = json.loads((source.session / "input" / "calibration.json").read_text())
    width, height = calibration["image"]["width"], calibration["image"]["height"]
    rng = random.Random(spec.get("seed", 0))
    per_frame = [perturb(source.detections[i]["detections"],
                         [a["gt_id"] for a in source.associations[i]["associations"]],
                         spec.get("perturbations", []), rng, width, height) for i in frames]
    oracle_record = None
    if spec.get("oracle"):      # ceiling experiments: see benchmark/ceiling.py
        import ceiling
        per_frame, oracle_record = ceiling.apply(source, spec["oracle"], frames, per_frame, calibration, spec)
    detections, associations, labels = [], [], []
    for (i, t), (boxes, ids) in zip(zip(frames, times), per_frame):
        detections.append({**source.detections[i], "timestamp_ns": t, "detections": boxes})
        associations.append({**source.associations[i], "timestamp_ns": t,
                             "associations": [{"detection_index": n, "gt_id": g} for n, g in enumerate(ids)]})
        labels.append(ids)
    truth, truth_high, ambiguous = build_truth(source, frames, times, labels)
    speed_peak = peak_speed(truth)
    if speed_peak > PERSON_VMAX:
        raise ValueError(f"{spec['name']}: a person moves at {speed_peak:.2f} m/s, above {PERSON_VMAX}")

    if out.exists():
        shutil.rmtree(out)
    inp, gt = out / "input", out / "ground_truth"
    (inp / "recording" / "images").mkdir(parents=True)
    gt.mkdir()
    images = []
    for i, t in zip(frames, times):
        name = f"recording/images/{t:011d}.png"
        target = (source.session / "input" / source.images[i]["image"]).resolve()
        os.symlink(os.path.relpath(target, (inp / "recording" / "images").resolve()), inp / name)
        images.append({**source.images[i], "timestamp_ns": t, "image": name})
    write_jsonl(inp / "recording" / "images.jsonl", images)
    shutil.copyfile(source.session / "input" / "calibration.json", inp / "calibration.json")
    write_jsonl(inp / "detections.jsonl", detections)
    write_jsonl(inp / "robot_poses.jsonl", build_poses(source, frames, times, speed))
    clock = json.loads((source.session / "input" / "evaluation_timestamps.json").read_text())
    clock["timestamps_ns"] = [g["timestamp_ns"] for g in truth]
    (inp / "evaluation_timestamps.json").write_text(json.dumps(clock, indent=2) + "\n")
    write_jsonl(gt / "ground_truth.jsonl", truth)
    write_jsonl(gt / "ground_truth_evidence_upper.jsonl", truth_high)
    write_jsonl(gt / "detection_associations.jsonl", associations)
    write_jsonl(gt / "frames.jsonl", [{"timestamp_ns": t, "source_index": i, "source_timestamp_ns": source.times[i]}
                                      for i, t in zip(frames, times)])
    record = {
        "name": spec["name"], "held_out": bool(spec.get("held_out", False)),
        "frames": len(frames), "duration_s": times[-1] / 1e9, "snapshots": len(truth),
        "boxes": sum(len(d["detections"]) for d in detections),
        "boxes_false": sum(g is None for ids in labels for g in ids),
        "person_peak_speed_mps": speed_peak,
        "evidence_ambiguous_entries": len(ambiguous),
        "evidence_ambiguous_not_due": sum(not a["due"] for a in ambiguous),
    }
    if oracle_record is not None:
        record["oracle"] = oracle_record
    (gt / "build.json").write_text(json.dumps({**record, "evidence_ambiguous": ambiguous}, indent=2) + "\n")
    return record


def load_definition(path: Path) -> dict:
    definition = json.loads(path.read_text())
    names = [v["name"] for v in definition["variants"]]
    if len(names) != len(set(names)):
        raise ValueError("variant names must be unique")
    return definition


def build(definition_path: Path = DEFAULT_DEFINITION, out: Path = DEFAULT_OUT,
          names: list[str] | None = None) -> list[dict]:
    """Build the variants (all by default, held-out ones included: building is not scoring)."""
    definition = load_definition(definition_path)
    source = Source(REPO / definition["source_session"])
    specs = [v for v in definition["variants"] if names is None or v["name"] in names]
    unknown = set(names or []) - {v["name"] for v in specs}
    if unknown:
        raise ValueError(f"unknown variants: {sorted(unknown)}")
    out.mkdir(parents=True, exist_ok=True)
    schema = out / "submission_schema"       # score_session.py looks for it beside a session
    if not schema.exists():
        os.symlink(os.path.relpath(REPO / "submission_schema", out.resolve()), schema)
    return [build_variant(source, spec, out / spec["name"]) for spec in specs]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--definition", type=Path, default=DEFAULT_DEFINITION)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--variants", nargs="+")
    args = ap.parse_args()
    for record in build(args.definition, args.out, args.variants):
        print(json.dumps(record))
    return 0


if __name__ == "__main__":
    sys.exit(main())
