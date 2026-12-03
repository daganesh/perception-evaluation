"""Per-snapshot table rows and totals. Matching comes from the official scorer."""
from __future__ import annotations

import math

from evaluate_submission import DUE, _stats

from viewer.geometry import Camera, pose_at, robot_to_world, world_to_robot_xy
from viewer.sessions import CONFIG, Run, Session

GROUPS = ("in_view", "out_of_view", "moving_out_of_view")


def totals(details: list[dict]) -> dict:
    """The scorer's headline numbers over ``details`` (one entry per timestamp)."""
    matches = [m for d in details for m in d["matches"]]
    missing = [m for d in details for m in d["missing"]]
    unmatched = [u for d in details for u in d["unmatched_predictions"]]
    kinds = {k: sum(u["kind"] == k for u in unmatched) for k in ("duplicate", "false_positive", "excluded")}

    def in_group(rows, g):
        return [r for r in rows if r["group"] == g]

    iv, ov = in_group(matches, "in_view"), in_group(matches, "out_of_view")
    iv_total = len(iv) + len(in_group(missing, "in_view"))
    ov_total = len(ov) + len(in_group(missing, "out_of_view"))
    judged = len(matches) + kinds["duplicate"] + kinds["false_positive"]
    within = {}
    for tol in CONFIG.tolerances_m:
        ids = [(d["timestamp_ns"], g) for d in details for g in d["found_within_m"][str(tol)]]
        by_group = {(d["timestamp_ns"], m["gt_id"]): m["group"] for d in details
                    for m in d["matches"] + d["missing"]}
        n = sum(by_group.get(k) == "in_view" for k in ids)
        within[str(tol)] = n / iv_total if iv_total else None
    yaw = [m["yaw_error_rad"] for m in iv if m["yaw_error_rad"] is not None]
    return {
        "recall": len(iv) / iv_total if iv_total else None,
        "found": len(iv), "ground_truth": iv_total,
        "precision": len(matches) / judged if judged else None,
        "false_positives": kinds["false_positive"], "duplicates": kinds["duplicate"],
        "excluded": kinds["excluded"],
        "error_m": _stats([m["error_m"] for m in iv]),
        "recall_within_m": within,
        "yaw_error_rad_mean": _stats(yaw)["mean"],
        "retention": len(ov) / ov_total if ov_total else None,
        "id_switches": sum(len(d["id_switches"]) for d in details),
    }


def detection_totals(session: Session, frames: list[int]) -> dict:
    out = {"true": 0, "false": 0, "duplicate": 0}
    for i in frames:
        for o in detection_outcomes(session, i):
            if o["outcome"] is not None:
                out[o["outcome"]] += 1
    return out


def detection_outcomes(session: Session, i: int) -> list[dict]:
    """Each detection of frame ``i`` as true / false / duplicate (None without GT)."""
    dets = session.detections[i]
    if session.associations is None:
        return [{"outcome": None, "gt_id": None} for _ in dets]
    assoc = session.associations[i]
    best = {}
    for j, d in enumerate(dets):
        g = assoc.get(j)
        if g is not None and (g not in best or d["confidence"] > dets[best[g]]["confidence"]):
            best[g] = j
    out = []
    for j in range(len(dets)):
        g = assoc.get(j)
        out.append({"gt_id": g, "outcome": "false" if g is None else
                    "true" if best[g] == j else "duplicate"})
    return out


def world_rows(session: Session, run: Run | None, k: int) -> list[dict]:
    """Rows of the world-model tab for snapshot ``k``; GT-only rows when ``run`` is None."""
    if session.gt is None:
        return []
    t = session.eval_ts[k]
    cam = Camera(session.camera, session.T_robot_camera)
    pose = pose_at(session.poses, t)
    truth = {g["gt_id"]: g for g in session.gt[t]}

    def gt_fields(g):
        rx, ry = world_to_robot_xy(g["x"], g["y"], pose)
        uv = cam.point((g["x"], g["y"], 0.0), pose)
        return {"gt_id": g["gt_id"], "class": g["class"], "gt_world_x": g["x"], "gt_world_y": g["y"],
                "gt_robot_x": rx, "gt_robot_y": ry, "range_m": math.hypot(rx, ry),
                "image_u": uv and uv[0], "image_v": uv and uv[1],
                "expected_status": g["eligibility"], "in_view": g["in_view"]}

    if run is None or run.details is None:
        return [{"run": None, **gt_fields(g)} for g in session.gt[t]]

    detail = run.details[k]
    snap = run.chosen[t]
    preds = {o["object_id"]: o for o in snap["objects"]} if snap else {}
    snap_pose = pose_at(session.poses, snap["timestamp_ns"]) if snap else pose
    switched = {s["gt_id"] for s in detail["id_switches"]}

    def pred_fields(p):
        wx, wy = robot_to_world(p["x"], p["y"], snap_pose)
        return {"object_id": p["object_id"], "pred_world_x": wx, "pred_world_y": wy,
                "pred_robot_x": p["x"], "pred_robot_y": p["y"], "status": p["status"],
                "since_seen_s": (t - p["last_seen_timestamp_ns"]) / 1e9,
                "uncertainty_m": p.get("position_uncertainty_m")}

    rows = []
    for m in detail["matches"]:
        p, g = preds[m["object_id"]], truth[m["gt_id"]]
        row = {"run": run.name, "outcome": "matched", "group": m["group"], **gt_fields(g), **pred_fields(p),
               "error_m": m["error_m"], "dx_m": m["dx_m"], "dy_m": m["dy_m"],
               "yaw_error_rad": m["yaw_error_rad"], "id_switch": m["gt_id"] in switched}
        u = m["position_uncertainty_m"]
        row["uncertainty_contains"] = None if u is None else m["error_m"] <= u
        rows.append(row)
    for m in detail["missing"]:
        rows.append({"run": run.name, "outcome": "missing", "group": m["group"], **gt_fields(truth[m["gt_id"]])})
    for u in detail["unmatched_predictions"]:
        row = {"run": run.name, "outcome": u["kind"], "nearest_gt_id": u["nearest_gt_id"],
               **pred_fields(preds[u["object_id"]])}
        rows.append(row)
    return rows
