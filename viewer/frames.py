"""Everything the browser draws for one frame."""
from __future__ import annotations

import math

from viewer import metrics
from viewer.geometry import (Camera, box_edges, circle_edges, cylinder_edges, pose_at,
                             robot_to_world, world_to_robot_xy)
from viewer.sessions import Run, Session

ROUND = ("drum", "person")
POST_HEIGHT_M = 0.5
YAW_ARROW_M = 0.6
MAP_RANGE_M = 15.0


def _labels(cam, p_world, pose):
    rx, ry = world_to_robot_xy(p_world[0], p_world[1], pose)
    uv = cam.point((p_world[0], p_world[1], 0.0), pose)
    return {"world": [p_world[0], p_world[1]], "robot": [rx, ry], "image": uv and list(uv)}


def gt_overlay(cam, g, pose) -> dict:
    sx, sy, h = g["size_m"]
    if g["class"] in ROUND:
        edges = cylinder_edges(g["x"], g["y"], max(sx, sy) / 2, h)
    else:
        edges = box_edges(g["x"], g["y"], g["yaw"], (sx, sy), h)
    return {"id": g["gt_id"], "class": g["class"], "in_view": g["in_view"],
            "segments": cam.segments(edges, pose), **_labels(cam, (g["x"], g["y"]), pose)}


def run_overlay(cam, p, snap_pose, pose) -> dict:
    wx, wy = robot_to_world(p["x"], p["y"], snap_pose)
    z = (wx, wy)
    pairs = [((wx, wy, 0.0), (wx, wy, POST_HEIGHT_M))]
    if p["yaw"] is not None and p["class"] not in ("drum", "person"):
        yaw = snap_pose[2] + p["yaw"]
        pairs.append(((wx, wy, 0.0), (wx + YAW_ARROW_M * math.cos(yaw), wy + YAW_ARROW_M * math.sin(yaw), 0.0)))
    u = p.get("position_uncertainty_m")
    if u:
        pairs += circle_edges(wx, wy, u)
    return {"id": p["object_id"], "class": p["class"], "status": p["status"],
            "segments": cam.segments(pairs, pose), "uncertainty_m": u, **_labels(cam, z, pose)}


def build_frame(s: Session, i: int) -> dict:
    cam = Camera(s.camera, s.T_robot_camera)
    f = s.frames[i]
    t = f["t"]
    pose = pose_at(s.poses, t)
    k = s.snapshot_index_at(t)
    snap_t = s.eval_ts[k] if k is not None else None
    out = {"index": i, "timestamp_ns": t, "robot": list(pose), "snapshot": k,
           "snapshot_timestamp_ns": snap_t,
           "age_s": None if k is None else (t - snap_t) / 1e9,
           "is_snapshot": k is not None and snap_t == t, "has_gt": s.gt is not None}

    outcomes = metrics.detection_outcomes(s, i)
    out["detections"] = [{**d, **o} for d, o in zip(s.detections[i], outcomes)]
    out["detection_totals"] = metrics.detection_totals(s, [i])

    gt_world = s.gt[snap_t] if (s.gt is not None and k is not None) else []
    out["gt"] = [gt_overlay(cam, g, pose) for g in gt_world]

    runs, links = {}, []
    for name, run in s.runs.items():
        entry = {"error": run.error, "objects": [], "missing_snapshot": False}
        snap = run.chosen.get(snap_t) if k is not None else None
        if run.snapshots and k is not None and snap is None:
            entry["missing_snapshot"] = True
        if snap:
            snap_pose = pose_at(s.poses, snap["timestamp_ns"])
            entry["objects"] = [run_overlay(cam, p, snap_pose, pose) for p in snap["objects"]]
            if run.details is not None:
                pw = {o["object_id"]: robot_to_world(o["x"], o["y"], snap_pose) for o in snap["objects"]}
                gw = {g["gt_id"]: g for g in gt_world}
                for m in run.details[k]["matches"]:
                    g = gw[m["gt_id"]]
                    links.append({"run": name, "from": list(pw[m["object_id"]]), "to": [g["x"], g["y"]],
                                  "gt_id": m["gt_id"], "object_id": m["object_id"]})
        runs[name] = entry
    out["runs"] = runs

    h = cam.heading_world(pose)
    o = cam.origin_world(pose)
    fov = cam.half_fov()
    out["map"] = {
        "robot": list(pose),
        "path": [[p[1], p[2]] for p in s.poses if p[0] <= t],
        "fov": [list(o)] + [[o[0] + MAP_RANGE_M * math.cos(h + a), o[1] + MAP_RANGE_M * math.sin(h + a)]
                            for a in (fov, -fov)],
        "gt": [{"id": g["gt_id"], "class": g["class"], "x": g["x"], "y": g["y"], "yaw": g["yaw"],
                "in_view": g["in_view"]} for g in gt_world],
        "runs": {n: [{"id": p["id"], "class": p["class"], "x": p["world"][0], "y": p["world"][1]}
                     for p in r["objects"]] for n, r in runs.items()},
        "links": links}

    # tables
    tables = {"world": [], "detections": []}
    totals = {}
    if k is not None:
        if s.runs:
            for name, run in s.runs.items():
                tables["world"] += metrics.world_rows(s, run, k)
                if run.details is not None:
                    totals[name] = {"snapshot": metrics.totals([run.details[k]]),
                                    "recording": metrics.totals(run.details)}
        else:
            tables["world"] = metrics.world_rows(s, None, k)
    for j, d in enumerate(out["detections"]):
        tables["detections"].append({"index": j, "class": d["class"], "bbox": d["bbox"],
                                     "confidence": d["confidence"], "gt_id": d["gt_id"],
                                     "outcome": d["outcome"]})
    if s.gt is not None and k is not None and out["is_snapshot"]:
        seen = {d["gt_id"] for d in out["detections"] if d["gt_id"]}
        tables["detections"] += [{"index": None, "class": g["class"], "bbox": None, "confidence": None,
                                  "gt_id": g["gt_id"], "outcome": "missed"}
                                 for g in s.gt[snap_t] if g["in_view"] and g["gt_id"] not in seen]
    out["tables"] = tables
    out["totals"] = totals
    out["detection_totals_recording"] = metrics.detection_totals(s, range(len(s.frames))) \
        if s.associations is not None else None
    return out


def session_summary(s: Session) -> dict:
    cam = Camera(s.camera, s.T_robot_camera)
    snap_frames = [s.frame_of_time(t) for t in s.eval_ts]
    return {
        "name": s.name, "has_gt": s.gt is not None,
        "image": {"width": cam.width, "height": cam.height},
        "frames": [{"i": f["i"], "t": f["t"]} for f in s.frames],
        "snapshot_frames": snap_frames, "evaluation_timestamps": s.eval_ts,
        "runs": {n: {"error": r.error,
                     "totals": metrics.totals(r.details) if r.details is not None else None}
                 for n, r in s.runs.items()},
    }
