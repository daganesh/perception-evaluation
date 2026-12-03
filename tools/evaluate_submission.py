#!/usr/bin/env python3
"""Score a world-model submission against the exercise's private ground truth.

    evaluate_submission.py --exercise EXERCISE_DIR --submission submission.jsonl
                           [--detections noisy] [--out RESULTS_DIR]

Reads the submission (one snapshot per line, `submission.schema.json`), the
private ground truth (world frame) and the robot poses, expresses the ground
truth in the robot frame at each evaluation timestamp, matches predictions to
ground-truth objects one to one, and reports accuracy together with coverage
and identity consistency. `RESULTS_DIR` gets `summary.json` and
`per_timestamp.jsonl`.

The report has three parts, each answering one question, and none of them is
folded into another:

* Detection: is every object the candidate should know of, and that the
  camera sees now, in the world model at all? And is everything in the world
  model a real object?
* Localization: how close to the truth are the objects it has?
* Memory and temporal consistency: does it keep an object that is out of
  view, where, and under one id?

The rules behind them:

* Snapshots. Every timestamp in `evaluation_timestamps.json` needs a
  snapshot within `--timestamp-tolerance-ms` of it. A missing one is
  reported, and every object due at that timestamp counts as missing.
  Ground truth and the robot pose are taken at the required timestamp, not
  at the snapshot's own.
* Robot pose. `T_world_robot` at a timestamp between two poses is
  interpolated (position linearly, yaw along the shorter arc); nothing is
  extrapolated and a gap longer than `--max-pose-gap-ms` is an error.
* What the candidate should know. An object is due from the first image in
  which the detections file the candidate was given (`--detections`) has a
  box of it. A due object is `in_view` at a timestamp when the image there
  shows enough of it to be detected, whether or not the file has a box in
  that very image (the noisy file withholds some); otherwise it is out of
  view.
* Association. Per timestamp, predictions are paired one to one with the due
  objects of their class, no pair farther apart than `--gate-m`: as many
  pairs as possible, then the smallest total distance. The gate only decides
  which prediction speaks for which object; it is not the accuracy
  threshold. Submission ids are never compared to ground-truth ids.
* Detection. Recall is the share of due, in-view objects that have a
  prediction of their own. Per object, the delay is the time from the object
  becoming due to its first prediction.
* What a prediction is. `matched`: paired with a due object. `duplicate`:
  not paired, with a due object inside the gate (a closer prediction took
  it). `excluded`: paired, one to one, with a real object the candidate was
  given no box of but which showed in the images up to then; it is neither
  rewarded nor held against the candidate. `false_positive`: everything
  else, including a prediction that happens to stand on a real object no
  image has shown. Precision is matched / (matched + duplicate +
  false_positive).
* Beyond the detections. Objects the images showed but the file never had a
  box of (`visible`: enough to be detected; `glimpsed`: less) are listed
  with how many of them the submission has all the same. That is where a
  candidate who finds what the given detector missed shows up.
* Localization. Position error is the distance between the predicted and the
  true centre of the object's base on the floor, over the matched in-view
  objects. Recall at a tolerance is the share of due in-view objects with a
  prediction of their own within that distance, from an association redone
  with that distance as the gate. Yaw error is wrapped modulo the symmetry
  the ground truth gives each object (a half turn: its two ends look alike;
  a quarter turn where its footprint is square); coverage is the share of
  matched objects with a yaw.
* Memory. Retention is the share of due, out-of-view objects that still have
  a prediction of their own; their position error and recall at tolerance
  are reported apart from the in-view ones.
* A moving object out of view (a person who walked out of the image). Nobody
  can say where it is now, so it is not asked for to an accuracy; what is
  asked is that the world model still holds it. It is reported on its own:
  it counts as kept when a prediction of its class lies within reach of
  where it really is, the gate plus the object's top speed times the time
  since its last detection. Where such a prediction states a
  `position_uncertainty_m`, the report says how often that radius contained
  the object and how large it was on average, so a radius that covers the
  building shows for what it is. Position error and recall at tolerance
  leave these objects out.
* Classes. Predictions pair only with objects of their own class. Detection
  recall and position error are also given per class. A class whose heading
  is not asked (a drum, a person) has no yaw error. An id switch is a ground-truth
  object matched to a different submission id than at its previous match.
  Status agreement is the share of matched objects whose `status` says what
  the detections file says (a box now, or only earlier).
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import sys

import jsonschema
import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wm_frames import interpolate_pose, quat_yaw, world_to_robot, wrap_angle  # noqa: E402

DUE = ("observed", "remembered")
_NO_PAIR = 1e9


@dataclass(frozen=True)
class Config:
    gate_m: float = 1.0
    tolerances_m: tuple[float, ...] = (0.1, 0.25, 0.5)
    timestamp_tolerance_ns: int = 1_000_000
    max_pose_gap_ns: int = 200_000_000


class SubmissionError(ValueError):
    """The submission cannot be scored as it stands."""


def validate_submission(snapshots: list[dict], schema: dict) -> None:
    """Raise SubmissionError listing every problem found in the submission."""
    validator = jsonschema.Draft7Validator(schema)
    problems = []
    seen_at = {}
    for line, snapshot in enumerate(snapshots, start=1):
        errors = sorted(validator.iter_errors(snapshot), key=lambda e: list(e.path))
        problems += [f"line {line}: {'/'.join(map(str, e.path)) or '<snapshot>'}: {e.message}"
                     for e in errors]
        if errors:
            continue
        t = snapshot["timestamp_ns"]
        if t in seen_at:
            problems.append(f"line {line}: timestamp_ns {t} repeats line {seen_at[t]}")
        seen_at[t] = line
        ids = [o["object_id"] for o in snapshot["objects"]]
        for object_id in sorted({i for i in ids if ids.count(i) > 1}):
            problems.append(f"line {line}: object_id {object_id!r} appears more than once")
        for o in snapshot["objects"]:
            if o["last_seen_timestamp_ns"] > t:
                problems.append(f"line {line}: object {o['object_id']!r} was last seen "
                                f"after the snapshot's own timestamp")
    if problems:
        raise SubmissionError("\n".join(problems))


def select_snapshots(snapshots: list[dict], required: list[int],
                     tolerance_ns: int) -> tuple[dict[int, dict | None], list[int]]:
    """The snapshot answering each required timestamp, and the extras.

    Each snapshot answers the required timestamp nearest to it, if within the
    tolerance; where two answer the same one the nearer is kept.
    """
    chosen: dict[int, dict | None] = {t: None for t in required}
    extras = []
    for snapshot in snapshots:
        t = snapshot["timestamp_ns"]
        nearest = min(required, key=lambda r: abs(r - t))
        if abs(nearest - t) > tolerance_ns:
            extras.append(t)
            continue
        held = chosen[nearest]
        if held is None or abs(nearest - t) < abs(nearest - held["timestamp_ns"]):
            if held is not None:
                extras.append(held["timestamp_ns"])
            chosen[nearest] = snapshot
        else:
            extras.append(t)
    return chosen, sorted(extras)


def match(predictions: list[dict], truths: list[dict], gates_m: list[float]
          ) -> list[tuple[int, int, float]]:
    """One-to-one ``(prediction index, truth index, distance)`` pairs.

    Only same-class pairs within the truth's gate are allowed. The assignment
    takes as many allowed pairs as it can, then the smallest total distance.
    """
    if not predictions or not truths:
        return []
    cost = np.full((len(predictions), len(truths)), _NO_PAIR)
    for i, p in enumerate(predictions):
        for j, g in enumerate(truths):
            d = math.hypot(p["x"] - g["x"], p["y"] - g["y"])
            if p["class"] == g["class"] and d <= gates_m[j]:
                cost[i, j] = d
    rows, cols = linear_sum_assignment(cost)
    return [(int(i), int(j), float(cost[i, j])) for i, j in zip(rows, cols) if cost[i, j] < _NO_PAIR]


def _stats(values: list[float]) -> dict:
    if not values:
        return {"count": 0, "mean": None, "median": None, "p95": None}
    a = np.asarray(values, dtype=float)
    return {"count": len(values), "mean": float(a.mean()), "median": float(np.median(a)),
            "p95": float(np.percentile(a, 95))}


def _group(g: dict) -> str:
    """Which part of the report a due object belongs to at this timestamp."""
    if g["in_view"]:
        return "in_view"
    return "moving_out_of_view" if g["moving"] else "out_of_view"


def _score_timestamp(t: int, snapshot: dict | None, truths_world: list[dict],
                     robot: tuple[float, float, float], last_id: dict[str, str],
                     config: Config) -> dict:
    """Match one snapshot against the ground truth at ``t``; updates ``last_id``."""
    truths = []
    for g in truths_world:
        x, y, yaw = world_to_robot(g["x"], g["y"], g["yaw"], robot)
        gate = config.gate_m
        if g["eligibility"] in DUE and _group(g) == "moving_out_of_view":
            gate += g["max_speed_mps"] * (t - g["last_observable_timestamp_ns"]) / 1e9
        truths.append({**g, "x": x, "y": y, "yaw": yaw, "gate_m": gate})
    due = [g for g in truths if g["eligibility"] in DUE]
    shown = [g for g in truths if g["eligibility"] not in DUE and g["image_evidence"] != "none"]
    predictions = snapshot["objects"] if snapshot else []
    detail = {"timestamp_ns": t,
              "snapshot_timestamp_ns": snapshot["timestamp_ns"] if snapshot else None,
              "robot_pose": {"x": robot[0], "y": robot[1], "yaw": robot[2]},
              "matches": [], "missing": [], "beyond_detections": [], "unmatched_predictions": [],
              "id_switches": [], "found_within_m": {}}

    pairs = match(predictions, due, [g["gate_m"] for g in due])
    for i, j, distance in pairs:
        p, g = predictions[i], due[j]
        yaw_error = (None if p["yaw"] is None or g["yaw_symmetry_rad"] is None else
                     abs(wrap_angle(p["yaw"] - g["yaw"], g["yaw_symmetry_rad"])))
        detail["matches"].append({
            "gt_id": g["gt_id"], "class": g["class"], "object_id": p["object_id"],
            "group": _group(g), "eligibility": g["eligibility"], "error_m": distance,
            "dx_m": p["x"] - g["x"], "dy_m": p["y"] - g["y"], "yaw_error_rad": yaw_error,
            "status": p["status"], "position_uncertainty_m": p.get("position_uncertainty_m")})
        previous = last_id.get(g["gt_id"])
        if previous is not None and previous != p["object_id"]:
            detail["id_switches"].append({"gt_id": g["gt_id"], "from": previous, "to": p["object_id"]})
        last_id[g["gt_id"]] = p["object_id"]
    found = {j for _, j, _ in pairs}
    detail["missing"] = [{"gt_id": g["gt_id"], "class": g["class"], "group": _group(g),
                          "x": g["x"], "y": g["y"]} for j, g in enumerate(due) if j not in found]
    placeable = [g for g in due if _group(g) != "moving_out_of_view"]
    for tolerance in config.tolerances_m:
        detail["found_within_m"][str(tolerance)] = [
            placeable[j]["gt_id"]
            for _, j, _ in match(predictions, placeable, [tolerance] * len(placeable))]

    # What is left may speak for an object the images showed but the file had no box of.
    left = [i for i in range(len(predictions)) if i not in {i for i, _, _ in pairs}]
    excused = {left[i]: (shown[j], distance) for i, j, distance in
               match([predictions[i] for i in left], shown, [config.gate_m] * len(shown))}
    spoken_for = {g["gt_id"]: predictions[i]["object_id"] for i, (g, _) in excused.items()}
    detail["beyond_detections"] = [
        {"gt_id": g["gt_id"], "image_evidence": g["image_evidence"],
         "object_id": spoken_for.get(g["gt_id"])} for g in shown]
    for i in left:
        p = predictions[i]
        if i in excused:
            g, distance = excused[i]
            kind = "excluded"
        else:
            near = sorted(((math.hypot(p["x"] - g["x"], p["y"] - g["y"]), g) for g in truths
                           if g["class"] == p["class"]), key=lambda dg: dg[0])
            near = [(d, g) for d, g in near if d <= g["gate_m"]]
            taken = [(d, g) for d, g in near if g["eligibility"] in DUE]
            kind = "duplicate" if taken else "false_positive"
            distance, g = (taken or near or [(None, None)])[0]
        detail["unmatched_predictions"].append({
            "object_id": p["object_id"], "kind": kind, "nearest_gt_id": g and g["gt_id"],
            "nearest_distance_m": distance,
            "nearest_image_evidence": g and g["image_evidence"]})
    return detail


def _rate(found: int, total: int) -> dict:
    return {"ground_truth": total, "found": found, "missing": total - found,
            "recall": found / total if total else None}


def evaluate(snapshots: list[dict], ground_truth: list[dict],
             robot_poses: list[tuple[int, float, float, float]],
             evaluation_timestamps: list[int], config: Config = Config()) -> tuple[dict, list[dict]]:
    """``(summary, per-timestamp details)`` for a schema-valid submission.

    ``ground_truth`` holds one entry per evaluation timestamp, objects in the
    world frame; ``robot_poses`` is ``(timestamp_ns, x, y, yaw)`` sorted by
    time.
    """
    truth_at = {g["timestamp_ns"]: g["objects"] for g in ground_truth}
    chosen, extras = select_snapshots(snapshots, evaluation_timestamps, config.timestamp_tolerance_ns)
    last_id: dict[str, str] = {}
    details = []
    for t in evaluation_timestamps:
        robot = interpolate_pose(robot_poses, t, config.max_pose_gap_ns)
        details.append(_score_timestamp(t, chosen[t], truth_at[t], robot, last_id, config))

    groups = ("in_view", "out_of_view", "moving_out_of_view")
    errors = {k: [] for k in groups}
    yaw_errors = {k: [] for k in groups}
    missing = {k: 0 for k in groups}
    within = {k: {str(tol): 0 for tol in config.tolerances_m} for k in groups}
    kinds = {"duplicate": 0, "false_positive": 0, "excluded": 0}
    beyond = {e: {"ground_truth": 0, "found": 0} for e in ("visible", "glimpsed")}
    by_class, radii = {}, []
    identity, first_due, first_found = {}, {}, {}
    status_hits = total_predictions = 0
    for detail, t in zip(details, evaluation_timestamps):
        total_predictions += len(chosen[t]["objects"]) if chosen[t] else 0
        group_of = {g["gt_id"]: _group(g) for g in truth_at[t] if g["eligibility"] in DUE}
        for gt_id in group_of:
            first_due.setdefault(gt_id, t)
        for m in detail["matches"]:
            errors[m["group"]].append(m["error_m"])
            status_hits += m["status"] == m["eligibility"]
            if m["yaw_error_rad"] is not None:
                yaw_errors[m["group"]].append(m["yaw_error_rad"])
            ids = identity.setdefault(m["gt_id"], {"ids": [], "switches": 0})["ids"]
            if m["object_id"] not in ids:
                ids.append(m["object_id"])
            first_found.setdefault(m["gt_id"], t)
            if m["group"] == "moving_out_of_view" and m["position_uncertainty_m"] is not None:
                radii.append((m["position_uncertainty_m"], m["error_m"]))
        for m in detail["missing"]:
            missing[m["group"]] += 1
        for m in detail["matches"] + detail["missing"]:
            if m["group"] == "in_view":
                seen = by_class.setdefault(m["class"], {"errors": [], "missing": 0})
                if "error_m" in m:
                    seen["errors"].append(m["error_m"])
                else:
                    seen["missing"] += 1
        for tolerance, gt_ids in detail["found_within_m"].items():
            for gt_id in gt_ids:
                within[group_of[gt_id]][tolerance] += 1
        for b in detail["beyond_detections"]:
            beyond[b["image_evidence"]]["ground_truth"] += 1
            beyond[b["image_evidence"]]["found"] += b["object_id"] is not None
        for u in detail["unmatched_predictions"]:
            kinds[u["kind"]] += 1
        for s in detail["id_switches"]:
            identity[s["gt_id"]]["switches"] += 1

    def found_rate(group):
        return _rate(len(errors[group]), len(errors[group]) + missing[group])

    def at_tolerance(group):
        total = len(errors[group]) + missing[group]
        return {tol: n / total if total else None for tol, n in within[group].items()}

    def yaw(group):
        return {"estimated": len(yaw_errors[group]),
                "coverage": len(yaw_errors[group]) / len(errors[group]) if errors[group] else None,
                "error_rad": _stats(yaw_errors[group])}

    matched = sum(len(errors[k]) for k in groups)
    judged = matched + kinds["duplicate"] + kinds["false_positive"]
    answered = sum(s is not None for s in chosen.values())
    summary = {
        "config": asdict(config),
        "snapshots": {
            "required": len(evaluation_timestamps), "evaluated": answered,
            "missing_timestamps_ns": [t for t in evaluation_timestamps if chosen[t] is None],
            "extra_timestamps_ns": extras,
        },
        "detection": {
            "in_view": found_rate("in_view"),
            "by_class": {name: _rate(len(c["errors"]), len(c["errors"]) + c["missing"])
                         for name, c in sorted(by_class.items())},
            "objects": {
                "due": len(first_due), "discovered": len(first_found),
                "never_found": sorted(set(first_due) - set(first_found)),
                "delay_s": _stats([(first_found[g] - first_due[g]) / 1e9 for g in first_found])},
            "beyond_detections": beyond,
            "predictions": {
                "total": total_predictions, "matched": matched, "duplicate": kinds["duplicate"],
                "false_positive": kinds["false_positive"], "excluded": kinds["excluded"],
                "precision": matched / judged if judged else None,
                "false_positives_per_snapshot": kinds["false_positive"] / answered if answered else None},
        },
        "localization": {
            "position_error_m": _stats(errors["in_view"]),
            "by_class": {name: _stats(c["errors"]) for name, c in sorted(by_class.items())},
            "recall_at_tolerance_m": at_tolerance("in_view"),
            "yaw": yaw("in_view"),
        },
        "memory": {
            "out_of_view": found_rate("out_of_view"),
            "position_error_m": _stats(errors["out_of_view"]),
            "recall_at_tolerance_m": at_tolerance("out_of_view"),
            "yaw": yaw("out_of_view"),
            "moving_out_of_view": {
                **found_rate("moving_out_of_view"),
                "distance_m": _stats(errors["moving_out_of_view"]),
                "uncertainty": {
                    "stated": len(radii),
                    "contained_the_object": (sum(e <= r for r, e in radii) / len(radii)
                                             if radii else None),
                    "mean_radius_m": sum(r for r, _ in radii) / len(radii) if radii else None}},
            "identity": {"id_switches": sum(o["switches"] for o in identity.values()),
                         "by_object": identity},
            "status_agreement": status_hits / matched if matched else None,
        },
    }
    return summary, details


def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def read_robot_poses(path: Path) -> list[tuple[int, float, float, float]]:
    poses = [(p["timestamp_ns"], p["position_m"][0], p["position_m"][1],
              quat_yaw(*p["orientation_xyzw"])) for p in read_jsonl(path)]
    return sorted(poses)


def _fmt(value, unit="") -> str:
    return "n/a" if value is None else f"{value:.3f}{unit}"


def _accuracy(error: dict, at_tolerance: dict) -> str:
    recalls = ", ".join(f"{float(tol) * 100:.0f} cm {_fmt(r)}" for tol, r in at_tolerance.items())
    return (f"position error mean {_fmt(error['mean'], ' m')}, median {_fmt(error['median'], ' m')}, "
            f"p95 {_fmt(error['p95'], ' m')}; recall within {recalls}")


def report(summary: dict) -> str:
    """The summary as the few lines a reviewer reads first."""
    snaps = summary["snapshots"]
    det, loc, mem = summary["detection"], summary["localization"], summary["memory"]
    pred, objects, beyond = det["predictions"], det["objects"], det["beyond_detections"]
    moving = mem["moving_out_of_view"]
    classes = ", ".join(f"{name} {c['found']}/{c['ground_truth']}" for name, c in det["by_class"].items())
    return "\n".join([
        f"snapshots     {snaps['evaluated']}/{snaps['required']} evaluated, "
        f"{len(snaps['missing_timestamps_ns'])} missing, {len(snaps['extra_timestamps_ns'])} extra",
        "DETECTION",
        f"  in view     found {det['in_view']['found']}/{det['in_view']['ground_truth']} "
        f"(recall {_fmt(det['in_view']['recall'])}): {classes}",
        f"  objects     {objects['discovered']}/{objects['due']} discovered, delay mean "
        f"{_fmt(objects['delay_s']['mean'], ' s')}",
        f"  predictions {pred['total']}: matched {pred['matched']}, duplicate {pred['duplicate']}, "
        f"false positive {pred['false_positive']}, excluded {pred['excluded']} "
        f"(precision {_fmt(pred['precision'])})",
        f"  beyond the detections: visible {beyond['visible']['found']}/"
        f"{beyond['visible']['ground_truth']}, glimpsed {beyond['glimpsed']['found']}/"
        f"{beyond['glimpsed']['ground_truth']}",
        "LOCALIZATION (in view)",
        "  " + _accuracy(loc["position_error_m"], loc["recall_at_tolerance_m"]),
        f"  yaw         coverage {_fmt(loc['yaw']['coverage'])}; error mean "
        f"{_fmt(loc['yaw']['error_rad']['mean'], ' rad')}, p95 "
        f"{_fmt(loc['yaw']['error_rad']['p95'], ' rad')}",
        "MEMORY (out of view)",
        f"  retained    {mem['out_of_view']['found']}/{mem['out_of_view']['ground_truth']} "
        f"(recall {_fmt(mem['out_of_view']['recall'])})",
        "  " + _accuracy(mem["position_error_m"], mem["recall_at_tolerance_m"]),
        f"  moving      kept {moving['found']}/{moving['ground_truth']} "
        f"(recall {_fmt(moving['recall'])}); distance mean {_fmt(moving['distance_m']['mean'], ' m')}; "
        f"stated uncertainty contained it {_fmt(moving['uncertainty']['contained_the_object'])} "
        f"of {moving['uncertainty']['stated']} times, mean radius "
        f"{_fmt(moving['uncertainty']['mean_radius_m'], ' m')}",
        f"  identity    {mem['identity']['id_switches']} id switches; status agreement "
        f"{_fmt(mem['status_agreement'])}",
    ])


def score(submission: Path, ground_truth: Path, candidate_input: Path, schema: Path,
          config: Config) -> tuple[dict, list[dict]]:
    """Read a submission, check it against the schema and evaluate it.

    ``candidate_input`` is the folder the candidate worked from (its robot
    poses and evaluation timestamps are read). Raises SubmissionError or
    json.JSONDecodeError for a submission that cannot be scored.
    """
    snapshots = read_jsonl(submission)
    validate_submission(snapshots, json.loads(schema.read_text()))
    return evaluate(
        snapshots, read_jsonl(ground_truth),
        read_robot_poses(candidate_input / "robot_poses.jsonl"),
        json.loads((candidate_input / "evaluation_timestamps.json").read_text())["timestamps_ns"],
        config)


def write_results(out: Path, summary: dict, details: list[dict]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    with open(out / "per_timestamp.jsonl", "w", encoding="utf-8") as fh:
        for detail in details:
            fh.write(json.dumps(detail) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--exercise", type=Path, required=True, help="the prepared exercise directory")
    ap.add_argument("--submission", type=Path, required=True, help="the candidate's submission.jsonl")
    ap.add_argument("--detections", choices=("ideal", "noisy"), default="ideal",
                    help="the detections file the candidate was given")
    ap.add_argument("--out", type=Path, help="directory for summary.json and per_timestamp.jsonl")
    ap.add_argument("--gate-m", type=float, default=Config.gate_m)
    ap.add_argument("--timestamp-tolerance-ms", type=float, default=Config.timestamp_tolerance_ns / 1e6)
    ap.add_argument("--max-pose-gap-ms", type=float, default=Config.max_pose_gap_ns / 1e6)
    args = ap.parse_args(argv)
    config = Config(gate_m=args.gate_m,
                    timestamp_tolerance_ns=round(args.timestamp_tolerance_ms * 1e6),
                    max_pose_gap_ns=round(args.max_pose_gap_ms * 1e6))
    ex = args.exercise
    try:
        summary, details = score(
            args.submission,
            ex / "evaluation_private" / ("ground_truth.jsonl" if args.detections == "ideal"
                                         else "ground_truth_noisy.jsonl"),
            ex / "candidate_input", ex / "submission_schema" / "submission.schema.json", config)
    except (SubmissionError, json.JSONDecodeError) as exc:
        print(f"invalid submission {args.submission}:\n{exc}", file=sys.stderr)
        return 2
    summary["detections"] = args.detections
    summary["ground_truth_notes"] = json.loads(
        (ex / "evaluation_private" / "metadata.json").read_text())["visibility"]
    print(f"detections {args.detections}")
    print(report(summary))
    if args.out:
        write_results(args.out, summary, details)
    return 0


if __name__ == "__main__":
    sys.exit(main())
