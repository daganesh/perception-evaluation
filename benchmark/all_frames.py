#!/usr/bin/env python3
"""Metrics over every image of a session, beside the official 30-snapshot scorer.

    all_frames.py SESSION_DIR SUBMISSION.jsonl [OUT.json]

SUBMISSION needs one snapshot at every image timestamp. SESSION_DIR is a variant
written by build_variants.py (ground_truth/frames.jsonl maps images to the source).
Evaluation tooling only: it reads ground truth.

Static objects have constant true positions, so they are scored at every image.
The person's position is known only at the source snapshots; between them it is
interpolated linearly and every figure built on that is APPROXIMATE.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / "tools"), str(REPO / "benchmark")]
from build_variants import Source, person_track, read_jsonl  # noqa: E402
from evaluate_submission import match, read_robot_poses  # noqa: E402
from wm_frames import interpolate_pose, wrap_angle  # noqa: E402

GATE_M = 1.0
WRONG_YAW_RAD = (math.radians(30), math.radians(45))
FLIP_RAD = math.radians(45)


def stats(values: list[float]) -> dict:
    if not values:
        return {"count": 0, "mean": None, "median": None, "p95": None, "max": None}
    a = np.asarray(values, dtype=float)
    return {"count": len(a), "mean": float(a.mean()), "median": float(np.median(a)),
            "p95": float(np.percentile(a, 95)), "max": float(a.max())}


def episodes(events: list[tuple[str, int, int]], times: list[int]) -> list[dict]:
    """Runs of consecutive images from ``(name, image number, count)`` events."""
    out: list[dict] = []
    open_runs: dict[str, dict] = {}
    for name, k, n in sorted(events, key=lambda e: (e[1], e[0])):
        run = open_runs.get(name)
        if run is None or k > run["_k"] + 1:
            run = {"name": name, "first_s": times[k] / 1e9, "last_s": times[k] / 1e9, "images": 0,
                   "instances": 0, "_k": k}
            out.append(run)
            open_runs[name] = run
        if k != run["_k"] or run["images"] == 0:
            run["images"] += 1
        run["instances"] += n
        run["_k"] = k
        run["last_s"] = times[k] / 1e9
    return [{key: v for key, v in r.items() if key != "_k"} for r in out]


def evaluate_static(times, poses, statics, labels, snapshots) -> dict:
    """``statics``: id -> truth object (world). ``labels[k]``: ids boxed in image k."""
    seen: set[str] = set()
    per = {}
    errors = {"all": [], "observed": [], "remembered": []}
    by_class: dict[str, dict] = {}
    yaw_errors: list[float] = []
    totals = {"due_instances": 0, "predictions": 0, "matched": 0, "missed": 0, "duplicate": 0,
              "false_positive": 0, "on_object_without_box_yet": 0, "id_switches": 0,
              "yaw_over_30deg": 0, "yaw_over_45deg": 0, "yaw_flips": 0}
    events = {"missed": [], "duplicate": [], "false_positive": [], "on_object_without_box_yet": []}
    yaw_events, switch_events, wrong_yaw = [], [], []

    def record(gid):
        return per.setdefault(gid, {"errors": [], "yaw_errors": [], "missed": 0, "id_switches": 0,
                                    "yaw_over_30deg": 0, "yaw_over_45deg": 0, "yaw_flips": 0,
                                    "last_id": None, "last_yaw": None})

    for k, t in enumerate(times):
        rx, ry, ryaw = poses[k]
        c, s = math.cos(ryaw), math.sin(ryaw)
        here = labels[k]
        seen |= here
        due = [o for i, o in statics.items() if i in seen]
        undue = [o for i, o in statics.items() if i not in seen]
        preds = [{**p, "x": rx + c * p["x"] - s * p["y"], "y": ry + s * p["x"] + c * p["y"],
                  "yaw": None if p["yaw"] is None else p["yaw"] + ryaw}
                 for p in snapshots[k]["objects"] if p["class"] != "person"]
        totals["due_instances"] += len(due)
        totals["predictions"] += len(preds)
        pairs = match(preds, due, [GATE_M] * len(due))
        for i, j, distance in pairs:
            p, g = preds[i], due[j]
            gid = g["gt_id"]
            o = record(gid)
            totals["matched"] += 1
            errors["all"].append(distance)
            errors["observed" if gid in here else "remembered"].append(distance)
            o["errors"].append(distance)
            by_class.setdefault(g["class"], {"errors": [], "yaw": []})["errors"].append(distance)
            if o["last_id"] is not None and o["last_id"] != p["object_id"]:
                o["id_switches"] += 1
                totals["id_switches"] += 1
                switch_events.append({"gt_id": gid, "t_s": t / 1e9, "from": o["last_id"], "to": p["object_id"]})
            o["last_id"] = p["object_id"]
            period = g["yaw_symmetry_rad"]
            if p["yaw"] is None or period is None:
                continue
            error = abs(wrap_angle(p["yaw"] - g["yaw"], period))
            yaw_errors.append(error)
            o["yaw_errors"].append(error)
            by_class[g["class"]]["yaw"].append(error)
            for limit, key in zip(WRONG_YAW_RAD, ("yaw_over_30deg", "yaw_over_45deg")):
                if error > limit:
                    totals[key] += 1
                    o[key] += 1
            if error > FLIP_RAD:
                wrong_yaw.append((gid, k, 1))
            if o["last_yaw"] is not None and abs(wrap_angle(p["yaw"] - o["last_yaw"], period)) > FLIP_RAD:
                totals["yaw_flips"] += 1
                o["yaw_flips"] += 1
                yaw_events.append({"gt_id": gid, "t_s": t / 1e9, "error_after_deg": math.degrees(error)})
            o["last_yaw"] = p["yaw"]
        found = {j for _, j, _ in pairs}
        for j, g in enumerate(due):
            if j not in found:
                totals["missed"] += 1
                events["missed"].append((g["gt_id"], k, 1))
                record(g["gt_id"])["missed"] += 1
        left = [i for i in range(len(preds)) if i not in {i for i, _, _ in pairs}]
        early = {left[i]: undue[j] for i, j, _ in
                 match([preds[i] for i in left], undue, [GATE_M] * len(undue))}
        for i in left:
            p = preds[i]
            if i in early:
                kind, name = "on_object_without_box_yet", f"{p['object_id']} on {early[i]['gt_id']}"
            elif any(g["class"] == p["class"] and math.hypot(p["x"] - g["x"], p["y"] - g["y"]) <= GATE_M
                     for g in due):
                kind, name = "duplicate", p["object_id"]
            else:
                kind, name = "false_positive", p["object_id"]
            totals[kind] += 1
            events[kind].append((name, k, 1))
    return {
        **totals,
        "position_error_m": {key: stats(v) for key, v in errors.items()},
        "yaw_error_rad": stats(yaw_errors),
        "by_class": {name: {"position_error_m": stats(c["errors"]), "yaw_error_rad": stats(c["yaw"])}
                     for name, c in sorted(by_class.items())},
        "by_object": {gid: {"position_error_m": stats(o["errors"]), "yaw_error_rad": stats(o["yaw_errors"]),
                            **{key: o[key] for key in ("missed", "id_switches", "yaw_over_30deg",
                                                       "yaw_over_45deg", "yaw_flips")}}
                      for gid, o in sorted(per.items())},
        "episodes": {**{key: episodes(v, times) for key, v in events.items()},
                     "yaw_over_45deg": episodes(wrong_yaw, times)},
        "yaw_flip_events": yaw_events,
        "id_switch_events": switch_events,
    }


def evaluate_person(times, poses, source_times, track, labels, moving_ids, snapshots) -> dict:
    """Counts at every image; position against interpolated truth (approximate).

    ``source_times[k]``: time in the source recording that image k shows.
    ``track``: id -> source (t, x, y) at the source snapshots.
    """
    seen: set[str] = set()
    counts = {"images": len(times), "images_person_due": 0, "images_missing": 0, "images_extra": 0,
              "missing_instances": 0, "extra_instances": 0}
    events = {"missing": [], "extra": []}
    errors = {"boxed_in_image": [], "not_boxed_in_image": []}
    worst: list[tuple[float, float]] = []
    without_truth = 0
    for k, t in enumerate(times):
        seen |= labels[k] & moving_ids
        people = [p for p in snapshots[k]["objects"] if p["class"] == "person"]
        due, n = len(seen), len(people)
        counts["images_person_due"] += due > 0
        for kind, amount in (("missing", due - n), ("extra", n - due)):
            if amount > 0:
                counts[f"images_{kind}"] += 1
                counts[f"{kind}_instances"] += amount
                events[kind].append(("person", k, amount))
        rx, ry, ryaw = poses[k]
        c, s = math.cos(ryaw), math.sin(ryaw)
        for gid in sorted(seen):
            ts, xs, ys = zip(*track[gid])
            u = source_times[k]
            if not ts[0] <= u <= ts[-1]:
                without_truth += 1
                continue
            x, y = float(np.interp(u, ts, xs)), float(np.interp(u, ts, ys))
            distances = [math.hypot(rx + c * p["x"] - s * p["y"] - x, ry + s * p["x"] + c * p["y"] - y)
                         for p in people]
            if distances:
                key = "boxed_in_image" if gid in labels[k] else "not_boxed_in_image"
                errors[key].append(min(distances))
                if key == "boxed_in_image":
                    worst.append((min(distances), t / 1e9))
    return {
        **counts,
        "episodes": {key: episodes(v, times) for key, v in events.items()},
        "position_APPROXIMATE": {
            "method": "truth interpolated linearly between source snapshots; nearest person prediction",
            "images_without_truth": without_truth,
            "error_m": {key: stats(v) for key, v in errors.items()},
            "boxed_within_25cm": (sum(e <= 0.25 for e in errors["boxed_in_image"])
                                  / len(errors["boxed_in_image"]) if errors["boxed_in_image"] else None),
            "worst_boxed": [{"error_m": e, "t_s": t} for e, t in sorted(worst, reverse=True)[:3]],
        },
    }


def interpolation_check(track: dict) -> dict:
    """Error of interpolating each source snapshot from its two neighbours (twice the spacing used)."""
    errors = []
    for points in track.values():
        for (t0, x0, y0), (t, x, y), (t1, x1, y1) in zip(points, points[1:], points[2:]):
            f = (t - t0) / (t1 - t0)
            errors.append(math.hypot(x0 + f * (x1 - x0) - x, y0 + f * (y1 - y0) - y))
    return stats(errors)


def evaluate_session(session: Path, snapshots: list[dict], source: Source) -> dict:
    inp, gt = session / "input", session / "ground_truth"
    times = [r["timestamp_ns"] for r in read_jsonl(inp / "recording" / "images.jsonl")]
    by_time = {s["timestamp_ns"]: s for s in snapshots}
    absent = [t for t in times if t not in by_time]
    if absent:
        raise ValueError(f"submission lacks snapshots at {len(absent)} images, first {absent[0]}")
    ordered = [by_time[t] for t in times]
    pose_list = read_robot_poses(inp / "robot_poses.jsonl")
    poses = [interpolate_pose(pose_list, t, 200_000_000) for t in times]
    associations = read_jsonl(gt / "detection_associations.jsonl")
    assert [a["timestamp_ns"] for a in associations] == times
    labels = [{a["gt_id"] for a in row["associations"] if a["gt_id"] is not None} for row in associations]
    objects = read_jsonl(gt / "ground_truth.jsonl")[0]["objects"]
    statics = {o["gt_id"]: o for o in objects if not o["moving"]}
    moving = {o["gt_id"] for o in objects if o["moving"]}
    source_times = [r["source_timestamp_ns"] for r in read_jsonl(gt / "frames.jsonl")]
    track = person_track(source)
    return {
        "images": len(times), "gate_m": GATE_M,
        "static": evaluate_static(times, poses, statics, labels, ordered),
        "person": {**evaluate_person(times, poses, source_times, track, labels, moving, ordered),
                   "interpolation_check_m": interpolation_check(track)},
    }


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    result = evaluate_session(Path(argv[0]), read_jsonl(Path(argv[1])), Source(REPO / "session_a"))
    text = json.dumps(result, indent=2) + "\n"
    if len(argv) == 3:
        Path(argv[2]).write_text(text)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
