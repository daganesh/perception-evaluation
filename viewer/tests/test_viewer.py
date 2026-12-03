import json
import math
import shutil
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

import numpy as np
import pytest

from conftest import ROOT, oracle_run
from viewer import frames, metrics, sessions
from viewer.geometry import Camera, box_edges, pose_at, robot_to_world, world_to_robot_xy
from viewer.server import State, make_handler


# ---- geometry -----------------------------------------------------------
def test_projection_hand_computed():
    # camera 1 m above the robot origin looking along +x, identity-ish optical mapping
    T = np.array([[0, 0, 1, 0], [-1, 0, 0, 0], [0, -1, 0, 1.0], [0, 0, 0, 1]])
    cam = Camera({"intrinsics": {"fx": 100, "fy": 100, "cx": 50, "cy": 40},
                  "image": {"width": 100, "height": 80}}, T)
    # a floor point 5 m ahead, 1 m to the left: X_cam = -1 (right is -y), Y_cam = +1 (down), Z = 5
    u, v = cam.point((5.0, 1.0, 0.0), (0, 0, 0))
    assert (u, v) == pytest.approx((100 * -1 / 5 + 50, 100 * 1 / 5 + 40))
    # the robot at (2, 0) facing +y facing -x does not see the same world point
    assert cam.point((5.0, 1.0, 0.0), (2.0, 0.0, math.pi)) is None  # facing away


def test_world_robot_round_trip():
    pose = (3.0, -2.0, 0.7)
    x, y = world_to_robot_xy(5.0, 1.0, pose)
    assert robot_to_world(x, y, pose) == pytest.approx((5.0, 1.0))


def test_segment_clipped_at_near_plane():
    T = np.array([[0, 0, 1, 0], [-1, 0, 0, 0], [0, -1, 0, 1.0], [0, 0, 0, 1]])
    cam = Camera({"intrinsics": {"fx": 100, "fy": 100, "cx": 50, "cy": 40},
                  "image": {"width": 100, "height": 80}}, T)
    assert cam.segment((-3, 0, 0), (-1, 0, 0), (0, 0, 0)) is None          # wholly behind
    seg = cam.segment((-3, 0, 1), (3, 0, 1), (0, 0, 0))                    # straddles the plane
    assert seg is not None and all(math.isfinite(c) for c in seg)
    assert seg[2:] == pytest.approx([50, 40])                              # far end: Z=3, on the axis


def test_box_longer_side_along_yaw():
    edges = box_edges(0, 0, 0.0, (1.0, 3.0), 1.0)
    xs = [p[0] for e in edges for p in e]
    assert max(xs) == pytest.approx(1.5)


# ---- loading ------------------------------------------------------------
def test_load_all(kit):
    ss, errors = sessions.load_all(kit / "inputs", kit / "outputs")
    assert list(ss) == ["session_a"] and not errors
    s = ss["session_a"]
    assert len(s.frames) == 151 and len(s.eval_ts) == 30
    assert s.runs["good"].error is None and s.runs["good"].details
    assert s.runs["bad"].error and s.runs["bad"].details is None


def test_missing_gt_and_runs(kit, tmp_path):
    shutil.copytree(kit / "inputs" / "session_a", tmp_path / "in" / "s1")
    shutil.rmtree(tmp_path / "in" / "s1" / "ground_truth")
    ss, errors = sessions.load_all(tmp_path / "in", None)
    s = ss["s1"]
    assert s.gt is None and not s.runs and not errors
    f = frames.build_frame(s, 10)
    assert f["gt"] == [] and f["tables"]["world"] == [] and f["detections"]
    assert all(d["outcome"] is None for d in f["detections"])


def test_several_sessions_and_broken_session(kit, tmp_path):
    for n in ("a", "b"):
        shutil.copytree(kit / "inputs" / "session_a", tmp_path / n)
    (tmp_path / "b" / "input" / "calibration.json").write_text("{")
    ss, errors = sessions.load_all(tmp_path, None)
    assert list(ss) == ["a"] and len(errors) == 1 and errors[0].startswith("b:")


def test_missing_snapshot_counts_as_missing(kit, tmp_path):
    oracle_run(ROOT / "session_a", tmp_path / "session_a" / "gap.jsonl", drop_snapshot=3)
    s = sessions.load_session(kit / "inputs", "session_a", tmp_path)
    run = s.runs["gap"]
    assert run.chosen[s.eval_ts[3]] is None
    assert run.details[3]["matches"] == [] and run.details[3]["missing"]
    f = frames.build_frame(s, s.frame_of_time(s.eval_ts[3]))
    assert f["runs"]["gap"]["missing_snapshot"]


# ---- frames -------------------------------------------------------------
def test_frame_before_first_snapshot_and_held(kit):
    s = sessions.load_session(kit / "inputs", "session_a", kit / "outputs")
    f0 = frames.build_frame(s, 0)
    assert f0["snapshot"] is None and f0["gt"] == []
    f7 = frames.build_frame(s, 7)
    assert f7["snapshot"] == 0 and not f7["is_snapshot"] and f7["age_s"] > 0
    f5 = frames.build_frame(s, 5)
    assert f5["is_snapshot"] and f5["age_s"] == pytest.approx(0, abs=1e-6)
    assert f5["gt"] and f5["runs"]["good"]["objects"]


def test_gt_boxes_project_inside_image_near_detections(kit):
    """Visual check, numerically: a projected GT floor centre lies in the bbox of its detection."""
    s = sessions.load_session(kit / "inputs", "session_a", None)
    i = s.frame_of_time(s.eval_ts[10])
    f = frames.build_frame(s, i)
    boxes = {d["gt_id"]: d["bbox"] for d in f["detections"] if d["gt_id"]}
    hits = total = 0
    for o in f["gt"]:
        if o["id"] in boxes and o["image"] and 0 <= o["image"][0] < 640 and 0 <= o["image"][1] < 360:
            x0, y0, x1, y1 = boxes[o["id"]]
            total += 1
            hits += x0 - 20 <= o["image"][0] <= x1 + 20 and y0 - 20 <= o["image"][1] <= y1 + 20
    assert total >= 3 and hits / total > 0.8


# ---- metrics: parity with the scorer ----------------------------------------
def test_totals_match_score_session(kit, tmp_path):
    s = sessions.load_session(kit / "inputs", "session_a", kit / "outputs")
    run = s.runs["good"]
    out = tmp_path / "res"
    subprocess.run([sys.executable, str(ROOT / "tools" / "score_session.py"), str(kit / "inputs" / "session_a"),
                    str(run.path), str(out)], check=True, capture_output=True)
    summary = json.loads((out / "summary.json").read_text())
    t = metrics.totals(run.details)
    det, loc, mem = summary["detection"], summary["localization"], summary["memory"]
    assert t["recall"] == pytest.approx(det["in_view"]["recall"])
    assert t["precision"] == pytest.approx(det["predictions"]["precision"])
    assert t["false_positives"] == det["predictions"]["false_positive"]
    assert t["duplicates"] == det["predictions"]["duplicate"]
    for k in ("mean", "median", "p95"):
        assert t["error_m"][k] == pytest.approx(loc["position_error_m"][k])
    for tol, v in loc["recall_at_tolerance_m"].items():
        assert t["recall_within_m"][tol] == pytest.approx(v)
    assert t["yaw_error_rad_mean"] == pytest.approx(loc["yaw"]["error_rad"]["mean"])
    assert t["retention"] == pytest.approx(mem["out_of_view"]["recall"])
    assert t["id_switches"] == mem["identity"]["id_switches"]
    assert run.summary["detection"]["in_view"] == det["in_view"]


def test_world_rows_cover_every_due_object_and_prediction(kit):
    s = sessions.load_session(kit / "inputs", "session_a", kit / "outputs")
    run = s.runs["good"]
    rows = metrics.world_rows(s, run, 5)
    d = run.details[5]
    assert len([r for r in rows if r["outcome"] == "matched"]) == len(d["matches"])
    assert len([r for r in rows if r["outcome"] == "missing"]) == len(d["missing"])
    assert any(r["outcome"] == "false_positive" and r["object_id"] == "ghost" for r in rows)
    m = next(r for r in rows if r["outcome"] == "matched")
    assert m["error_m"] == pytest.approx(0.1, abs=1e-6) and m["range_m"] > 0


def test_detection_outcomes_sum(kit):
    s = sessions.load_session(kit / "inputs", "session_a", None)
    t = metrics.detection_totals(s, range(len(s.frames)))
    assert sum(t.values()) == sum(len(d) for d in s.detections) and t["false"] > 0


# ---- server ---------------------------------------------------------------
@pytest.fixture()
def server(kit, tmp_path):
    from http.server import ThreadingHTTPServer
    state = State(tmp_path / "export")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(state))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", state
    srv.shutdown()


def _get(url):
    try:
        with urllib.request.urlopen(url) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def test_api(server, kit):
    base, state = server
    req = urllib.request.Request(base + "/api/load", method="POST", data=json.dumps(
        {"inputs": str(kit / "inputs"), "outputs": str(kit / "outputs")}).encode())
    r = json.loads(urllib.request.urlopen(req).read())
    assert [s["name"] for s in r["sessions"]] == ["session_a"] and r["sessions"][0]["runs"]["bad"]
    code, body = _get(base + "/api/session/session_a")
    summ = json.loads(body)
    assert code == 200 and len(summ["frames"]) == 151 and summ["runs"]["good"]["totals"]
    code, body = _get(base + "/api/session/session_a/frame/10")
    assert code == 200 and "tables" in json.loads(body)
    code, body = _get(base + "/api/session/session_a/image/10")
    assert code == 200 and body[:4] == b"\x89PNG"
    assert _get(base + "/api/session/session_a/frame/999")[0] == 404
    assert _get(base + "/api/session/nope")[0] == 404
    assert _get(base + "/../../etc/passwd")[0] == 404
    assert _get(base + "/")[0] == 200
    req = urllib.request.Request(base + "/api/load", method="POST", data=b'{"inputs": "/nonexistent"}')
    with pytest.raises(urllib.error.HTTPError):
        urllib.request.urlopen(req)
