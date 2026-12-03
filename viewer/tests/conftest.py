import json
import math
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import viewer  # noqa: E402,F401  (puts tools/ on the path)


def oracle_run(session_dir: Path, path: Path, dx=0.1, drop_snapshot=None):
    """A submission built from the GT of ``session_dir``, shifted by ``dx`` m."""
    from evaluate_submission import read_jsonl, read_robot_poses
    from wm_frames import interpolate_pose, world_to_robot
    poses = read_robot_poses(session_dir / "input" / "robot_poses.jsonl")
    out = []
    for n, g in enumerate(read_jsonl(session_dir / "ground_truth" / "ground_truth.jsonl")):
        if n == drop_snapshot:
            continue
        t = g["timestamp_ns"]
        pose = interpolate_pose(poses, t, 200_000_000)
        objs = []
        for o in g["objects"]:
            if o["eligibility"] == "never_observable":
                continue
            x, y, yaw = world_to_robot(o["x"], o["y"], o["yaw"], pose)
            objs.append({"object_id": o["gt_id"], "class": o["class"], "x": x + dx, "y": y, "yaw": yaw,
                         "last_seen_timestamp_ns": o["last_observable_timestamp_ns"],
                         "status": o["eligibility"]})
        # a spurious object
        objs.append({"object_id": "ghost", "class": "pallet", "x": 40.0, "y": 40.0, "yaw": None,
                     "last_seen_timestamp_ns": t, "status": "observed"})
        out.append({"timestamp_ns": t, "frame_id": "base_link", "objects": objs})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(s) + "\n" for s in out))


@pytest.fixture(scope="session")
def kit(tmp_path_factory):
    """inputs/ (session_a plus the schema), outputs/ with a good run and a bad one."""
    root = tmp_path_factory.mktemp("kit")
    shutil.copytree(ROOT / "session_a", root / "inputs" / "session_a")
    shutil.copytree(ROOT / "submission_schema", root / "inputs" / "submission_schema")
    oracle_run(ROOT / "session_a", root / "outputs" / "session_a" / "good.jsonl")
    (root / "outputs" / "session_a" / "bad.jsonl").write_text('{"timestamp_ns": 1}\n')
    return root
