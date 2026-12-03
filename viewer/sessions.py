"""Discover and load sessions (inputs) and runs (outputs)."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path

import numpy as np

from evaluate_submission import (Config, SubmissionError, evaluate, read_jsonl,
                                 read_robot_poses, select_snapshots, validate_submission)

SCHEMA = Path(__file__).resolve().parent.parent / "submission_schema" / "submission.schema.json"
CONFIG = Config()


@dataclass
class Run:
    name: str
    path: Path
    error: str | None = None
    snapshots: list = field(default_factory=list)
    chosen: dict = field(default_factory=dict)      # eval timestamp -> snapshot | None
    summary: dict | None = None
    details: list | None = None                     # per evaluation timestamp, scorer's own


@dataclass
class Session:
    name: str
    path: Path
    frames: list            # {"i", "t", "image"}
    camera: dict
    T_robot_camera: np.ndarray
    poses: list             # (t, x, y, yaw)
    detections: list        # per frame: list of detections
    eval_ts: list
    gt: dict | None         # eval timestamp -> world-frame GT objects
    associations: list | None   # per frame: {detection_index: gt_id}
    runs: dict = field(default_factory=dict)

    def snapshot_index_at(self, t: int) -> int | None:
        """Index of the newest evaluation timestamp at or before ``t``."""
        k = None
        for j, e in enumerate(self.eval_ts):
            if e <= t + CONFIG.timestamp_tolerance_ns:
                k = j
        return k

    def frame_of_time(self, t: int) -> int | None:
        for f in self.frames:
            if abs(f["t"] - t) <= CONFIG.timestamp_tolerance_ns:
                return f["i"]
        return None


def discover(inputs: Path) -> list[str]:
    """Names of the session folders under ``inputs``."""
    return sorted(p.name for p in inputs.iterdir()
                  if (p / "input" / "recording" / "images.jsonl").is_file())


def load_run(session: Session, path: Path) -> Run:
    run = Run(path.stem, path)
    try:
        snaps = read_jsonl(path)
        validate_submission(snaps, json.loads(SCHEMA.read_text()))
    except (SubmissionError, json.JSONDecodeError, OSError) as exc:
        run.error = str(exc)
        return run
    run.snapshots = snaps
    run.chosen, _ = select_snapshots(snaps, session.eval_ts, CONFIG.timestamp_tolerance_ns)
    if session.gt is not None:
        try:
            run.summary, run.details = evaluate(
                snaps, [{"timestamp_ns": t, "objects": session.gt[t]} for t in session.eval_ts],
                session.poses, session.eval_ts, CONFIG)
        except Exception as exc:  # e.g. a pose gap: show the run, without metrics
            run.error = f"cannot score: {exc}"
    return run


def load_session(inputs: Path, name: str, outputs: Path | None) -> Session:
    root = inputs / name
    inp = root / "input"
    frames = [{"i": i, "t": r["timestamp_ns"], "image": inp / "recording" / Path(r["image"]).relative_to("recording")}
              for i, r in enumerate(read_jsonl(inp / "recording" / "images.jsonl"))]
    calib = json.loads((inp / "calibration.json").read_text())
    by_t = {d["timestamp_ns"]: d["detections"] for d in read_jsonl(inp / "detections.jsonl")}
    eval_ts = json.loads((inp / "evaluation_timestamps.json").read_text())["timestamps_ns"]
    gt = assoc = None
    gt_dir = root / "ground_truth"
    if (gt_dir / "ground_truth.jsonl").is_file():
        gt = {g["timestamp_ns"]: g["objects"] for g in read_jsonl(gt_dir / "ground_truth.jsonl")}
    if (gt_dir / "detection_associations.jsonl").is_file():
        a = {r["timestamp_ns"]: {x["detection_index"]: x["gt_id"] for x in r["associations"]}
             for r in read_jsonl(gt_dir / "detection_associations.jsonl")}
        assoc = [a.get(f["t"], {}) for f in frames]
    session = Session(
        name=name, path=root, frames=frames, camera=calib,
        T_robot_camera=np.array(calib["T_robot_camera"]["matrix"], dtype=float),
        poses=read_robot_poses(inp / "robot_poses.jsonl"),
        detections=[by_t.get(f["t"], []) for f in frames],
        eval_ts=eval_ts, gt=gt, associations=assoc)
    run_dir = outputs / name if outputs else None
    if run_dir and run_dir.is_dir():
        for p in sorted(run_dir.glob("*.jsonl")):
            session.runs[p.stem] = load_run(session, p)
    return session


def load_all(inputs: Path, outputs: Path | None) -> tuple[dict[str, Session], list[str]]:
    """Every loadable session, and one message per session that failed."""
    sessions, errors = {}, []
    for name in discover(inputs):
        try:
            sessions[name] = load_session(inputs, name, outputs)
        except Exception as exc:
            errors.append(f"{name}: {exc}")
    return sessions, errors
