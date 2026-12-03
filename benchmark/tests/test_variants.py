"""Tests of the variant builder and the all-frames metrics. No solver is run.

    python -m unittest discover -s benchmark/tests -v
"""
import copy
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "benchmark"), str(REPO / "tools")]
import all_frames  # noqa: E402
import build_variants as bv  # noqa: E402
import run  # noqa: E402
from wm_frames import interpolate_pose, quat_yaw, world_to_robot, wrap_angle  # noqa: E402


class Built(unittest.TestCase):
    """Builds every variant once into a temporary directory."""

    @classmethod
    def setUpClass(cls):
        if not hasattr(Built, "out"):
            Built.tmp = tempfile.TemporaryDirectory()
            Built.out = Path(Built.tmp.name) / "sessions"
            Built.definition = bv.load_definition(bv.DEFAULT_DEFINITION)
            Built.source = bv.Source(REPO / "session_a")
            Built.records = {r["name"]: r for r in bv.build(out=Built.out)}
            Built.specs = {v["name"]: v for v in Built.definition["variants"]}

    def load(self, name):
        d = self.out / name
        return {
            "images": bv.read_jsonl(d / "input/recording/images.jsonl"),
            "detections": bv.read_jsonl(d / "input/detections.jsonl"),
            "poses": bv.read_jsonl(d / "input/robot_poses.jsonl"),
            "evaluation": json.loads((d / "input/evaluation_timestamps.json").read_text())["timestamps_ns"],
            "truth": bv.read_jsonl(d / "ground_truth/ground_truth.jsonl"),
            "associations": bv.read_jsonl(d / "ground_truth/detection_associations.jsonl"),
            "frames": bv.read_jsonl(d / "ground_truth/frames.jsonl"),
        }

    def variants(self):
        for name in self.specs:
            with self.subTest(variant=name):
                yield name, self.load(name)


class Identity(Built):
    def test_reproduces_the_original_files(self):
        result = run.validate_identity(self.source.session, self.out / "identity", None, None, None)
        self.assertTrue(all(result["files_equal_parsed"].values()), result["files_equal_parsed"])
        self.assertTrue(all(result["files_equal_bytes"].values()), result["files_equal_bytes"])

    def test_evidence_is_unambiguous(self):
        self.assertEqual(self.records["identity"]["evidence_ambiguous_entries"], 0)


class Inputs(Built):
    def test_timestamps_strictly_increase_from_zero(self):
        for _, v in self.variants():
            for key in ("images", "detections", "poses", "associations", "frames"):
                times = [r["timestamp_ns"] for r in v[key]]
                self.assertEqual(times[0], 0, key)
                self.assertTrue(all(isinstance(t, int) for t in times), key)
                self.assertTrue(all(a < b for a, b in zip(times, times[1:])), key)

    def test_clocks_agree(self):
        for _, v in self.variants():
            times = [r["timestamp_ns"] for r in v["images"]]
            for key in ("detections", "associations", "frames"):
                self.assertEqual([r["timestamp_ns"] for r in v[key]], times, key)
            poses = [p["timestamp_ns"] for p in v["poses"]]
            self.assertLessEqual(set(times), set(poses))
            self.assertEqual(poses[-1], times[-1])
            self.assertLess(max(b - a for a, b in zip(poses, poses[1:])), 34_000_000)
            self.assertLessEqual(set(v["evaluation"]), set(times))
            self.assertTrue(all(a < b for a, b in zip(v["evaluation"], v["evaluation"][1:])))
            self.assertGreater(v["evaluation"][0], 0)
            self.assertEqual([g["timestamp_ns"] for g in v["truth"]], v["evaluation"])

    def test_pose_and_image_show_the_source_frame(self):
        for name, v in self.variants():
            poses = {p["timestamp_ns"]: p for p in v["poses"]}
            for image, frame in zip(v["images"], v["frames"]):
                i, t = frame["source_index"], image["timestamp_ns"]
                original = self.source.pose_at_time[self.source.times[i]]
                self.assertEqual(poses[t], {**original, "timestamp_ns": t})
                link = self.out / name / "input" / image["image"]
                self.assertTrue(link.is_symlink())
                self.assertEqual(link.resolve(),
                                 (self.source.session / "input" / self.source.images[i]["image"]).resolve())

    def test_time_is_source_time_travelled_over_speed(self):
        for name, v in self.variants():
            speed = self.specs[name].get("speed", 1.0)
            travelled = 0
            for a, b in zip(v["frames"], v["frames"][1:]):
                travelled += abs(b["source_timestamp_ns"] - a["source_timestamp_ns"])
                self.assertAlmostEqual(b["timestamp_ns"], travelled / speed, delta=0.5)

    def test_interpolated_poses_follow_the_source_path(self):
        v = self.load("speed_1p5")
        images = {f["timestamp_ns"]: f["source_timestamp_ns"] for f in v["frames"]}
        marks = sorted(images)
        for p in v["poses"]:
            t = p["timestamp_ns"]
            a = max(m for m in marks if m <= t)
            b = min(m for m in marks if m >= t)
            s = images[a] if a == b else images[a] + (t - a) / (b - a) * (images[b] - images[a])
            x, y, yaw = interpolate_pose(self.source.pose_tuples, round(s), 200_000_000)
            self.assertAlmostEqual(p["position_m"][0], x, places=5)
            self.assertAlmostEqual(p["position_m"][1], y, places=5)
            self.assertAlmostEqual(wrap_angle(quat_yaw(*p["orientation_xyzw"]) - yaw), 0.0, places=5)

    def test_input_folder_holds_no_answers(self):
        for name, _ in self.variants():
            self.assertEqual(sorted(p.name for p in (self.out / name / "input").iterdir()),
                             ["calibration.json", "detections.jsonl", "evaluation_timestamps.json",
                              "recording", "robot_poses.jsonl"])
            self.assertNotIn("gt_id", (self.out / name / "input/detections.jsonl").read_text())


class Labels(Built):
    def test_one_label_per_box_in_order(self):
        for _, v in self.variants():
            for det, ass in zip(v["detections"], v["associations"]):
                self.assertEqual([a["detection_index"] for a in ass["associations"]],
                                 list(range(len(det["detections"]))))

    def test_labels_stay_with_their_boxes(self):
        for name, v in self.variants():
            steps = {s["type"] for s in self.specs[name].get("perturbations", [])}
            for det, ass, frame in zip(v["detections"], v["associations"], v["frames"]):
                i = frame["source_index"]
                original = list(zip(self.source.detections[i]["detections"],
                                    (a["gt_id"] for a in self.source.associations[i]["associations"])))
                built = list(zip(det["detections"], (a["gt_id"] for a in ass["associations"])))
                if not steps:
                    self.assertEqual(built, original)
                    continue
                if "drop" not in steps:
                    self.assertEqual(len(built), len(original))
                remaining = iter(original)      # kept boxes stay in source order
                for box, label in built:
                    self.assertTrue(any(self.same(box, label, b, l, steps) for b, l in remaining),
                                    (name, i, box, label))

    def same(self, box, label, source_box, source_label, steps):
        if (box["class"], box["confidence"], label) != (source_box["class"], source_box["confidence"], source_label):
            return False
        a, b = box["bbox"], source_box["bbox"]
        if "edge_jitter" in steps:      # 5 % sigma: no edge moves by more than 5 sigma
            size = (b[2] - b[0] + 1, b[3] - b[1] + 1)
            return all(abs(a[n] - b[n]) <= 0.25 * size[n % 2] + 1 for n in range(4))
        if "remove_bottom_bias" in steps:
            return a[:3] == b[:3] and b[3] <= a[3] <= b[3] + 0.06 * (b[3] - b[1]) + 1
        return a == b

    def test_boxes_stay_inside_the_image(self):
        for _, v in self.variants():
            for det in v["detections"]:
                for d in det["detections"]:
                    x0, y0, x1, y1 = d["bbox"]
                    self.assertTrue(0 <= x0 <= x1 <= 639 and 0 <= y0 <= y1 <= 359, d)


class Truth(Built):
    def test_eligibility_follows_the_variant_boxes(self):
        for _, v in self.variants():
            for g in v["truth"]:
                t = g["timestamp_ns"]
                for o in g["objects"]:
                    boxed = [a["timestamp_ns"] for a in v["associations"] if a["timestamp_ns"] <= t
                             and any(q["gt_id"] == o["gt_id"] for q in a["associations"])]
                    expected = ("never_observable" if not boxed else
                                "observed" if boxed[-1] == t else "remembered")
                    self.assertEqual(o["eligibility"], expected)
                    self.assertEqual(o["first_observable_timestamp_ns"], boxed[0] if boxed else None)
                    self.assertEqual(o["last_observable_timestamp_ns"], boxed[-1] if boxed else None)
                    if boxed:
                        self.assertEqual(o["image_evidence"], "visible")

    def test_per_image_facts_come_from_the_source_snapshot(self):
        for _, v in self.variants():
            frame_at = {f["timestamp_ns"]: n for n, f in enumerate(v["frames"])}
            order = [f["source_index"] for f in v["frames"]]
            direction = bv.directions(order)
            for g in v["truth"]:
                k = frame_at[g["timestamp_ns"]]
                original = {o["gt_id"]: o for o in self.source.snapshots[order[k]]["objects"]}
                self.assertEqual([o["gt_id"] for o in g["objects"]], list(original))
                for o in g["objects"]:
                    s = original[o["gt_id"]]
                    for key in ("class", "x", "y", "z", "size_m", "in_view", "yaw_symmetry_rad", "moving"):
                        self.assertEqual(o[key], s[key], key)
                    turn = math.pi if s["moving"] and direction[k] < 0 else 0.0
                    self.assertAlmostEqual(wrap_angle(o["yaw"] - s["yaw"] - turn), 0.0)

    def test_truth_up_to_an_instant_ignores_what_follows(self):
        """Causality: cutting a variant short leaves the truth before the cut as it was."""
        for name, v in self.variants():
            order = [f["source_index"] for f in v["frames"]]
            times = [f["timestamp_ns"] for f in v["frames"]]
            labels = [[a["gt_id"] for a in row["associations"]] for row in v["associations"]]
            for cut in (len(order) // 3, 2 * len(order) // 3):
                low, _, _ = bv.build_truth(self.source, order[:cut], times[:cut], labels[:cut])
                self.assertEqual(low, v["truth"][:len(low)], name)
                self.assertEqual([g["timestamp_ns"] for g in low],
                                 [t for t in v["evaluation"] if t <= times[cut - 1]])

    def test_inputs_up_to_an_instant_ignore_what_follows(self):
        """The same for what a solver reads, perturbed variants included."""
        for name in ("noise_s0", "speed_1p5", "loop"):
            full = self.load(name)
            spec = copy.deepcopy(self.specs[name])
            spec["name"] = f"cut_{name}"
            spec["segments"] = [[0, 60]]
            bv.build_variant(self.source, spec, self.out / spec["name"])
            cut = self.load(spec["name"])
            for key in ("detections", "poses", "associations", "truth"):
                self.assertEqual(cut[key], full[key][:len(cut[key])], (name, key))

    def test_evidence_bounds_are_ordered(self):
        for name, _ in self.variants():
            low = bv.read_jsonl(self.out / name / "ground_truth/ground_truth.jsonl")
            high = bv.read_jsonl(self.out / name / "ground_truth/ground_truth_evidence_upper.jsonl")
            for a, b in zip(low, high):
                for x, y in zip(a["objects"], b["objects"]):
                    self.assertLessEqual(bv.EVIDENCE.index(x["image_evidence"]),
                                         bv.EVIDENCE.index(y["image_evidence"]))
                    self.assertEqual({**x, "image_evidence": 0}, {**y, "image_evidence": 0})

    def test_premise_a_labelled_box_means_visible(self):
        for i, g in self.source.snapshots.items():
            for o in g["objects"]:
                if o["gt_id"] in self.source.boxed[i]:
                    self.assertTrue(o["in_view"])
                if o["in_view"]:
                    self.assertEqual(o["image_evidence"], "visible")

    def test_person_stays_within_walking_speed(self):
        for name, v in self.variants():
            self.assertLessEqual(bv.peak_speed(v["truth"]), bv.PERSON_VMAX, name)
        too_fast = {"name": "too_fast", "segments": [[0, 150]], "speed": 2.0}
        with self.assertRaises(ValueError):
            bv.build_variant(self.source, too_fast, self.out / "too_fast")


class Sequences(Built):
    def test_expected_orders(self):
        order = lambda name: [f["source_index"] for f in self.load(name)["frames"]]
        self.assertEqual(order("identity"), list(range(151)))
        self.assertEqual(order("reversed"), list(range(150, -1, -1)))
        self.assertEqual(order("loop"), list(range(151)) + list(range(149, -1, -1)))
        self.assertEqual(order("later_start_a"), list(range(45, 151)))
        self.assertEqual(order("later_start_b"), list(range(90, 151)))
        fast = order("speed_1p5")
        self.assertEqual(len(fast), 101)
        self.assertLessEqual(set(self.source.snapshots), set(fast))
        self.assertEqual({b - a for a, b in zip(fast, fast[1:])}, {1, 2})


class HeldOut(Built):
    def test_two_variants_are_held_out_and_skipped(self):
        names, skipped = run.select(self.definition, None, False)
        self.assertEqual(skipped, ["reversed", "later_start_b"])
        self.assertFalse(set(names) & set(skipped))
        self.assertEqual(run.select(self.definition, ["reversed", "loop"], False), (["loop"], ["reversed"]))
        self.assertEqual(run.select(self.definition, None, True)[1], [])


class AllFrames(Built):
    """The metrics against answers made from the truth itself (identity variant)."""

    def oracle(self):
        v = self.load("identity")
        pose_list = sorted((p["timestamp_ns"], p["position_m"][0], p["position_m"][1],
                            quat_yaw(*p["orientation_xyzw"])) for p in v["poses"])
        track = bv.person_track(self.source)["worker_1"]
        ts, xs, ys = zip(*track)
        objects = v["truth"][0]["objects"]
        seen, out = set(), []
        for image, ass in zip(v["images"], v["associations"]):
            t = image["timestamp_ns"]
            seen |= {q["gt_id"] for q in ass["associations"]}
            robot = interpolate_pose(pose_list, t, 200_000_000)
            rows = []
            for o in objects:
                if o["gt_id"] not in seen:
                    continue
                wx, wy = o["x"], o["y"]
                if o["moving"]:
                    import numpy as np
                    wx, wy = float(np.interp(t, ts, xs)), float(np.interp(t, ts, ys))
                x, y, yaw = world_to_robot(wx, wy, o["yaw"], robot)
                rows.append({"object_id": o["gt_id"], "class": o["class"], "x": x, "y": y,
                             "yaw": None if o["yaw_symmetry_rad"] is None else yaw,
                             "last_seen_timestamp_ns": t, "status": "observed"})
            out.append({"timestamp_ns": t, "frame_id": "base_link", "objects": rows})
        return out

    def metrics(self, snapshots):
        return all_frames.evaluate_session(self.out / "identity", snapshots, self.source)

    def test_perfect_answers_score_clean(self):
        m = self.metrics(self.oracle())
        for key in ("missed", "duplicate", "false_positive", "on_object_without_box_yet",
                    "id_switches", "yaw_over_30deg", "yaw_flips"):
            self.assertEqual(m["static"][key], 0, key)
        self.assertEqual(m["static"]["matched"], m["static"]["due_instances"])
        self.assertAlmostEqual(m["static"]["position_error_m"]["all"]["max"], 0.0, places=6)
        self.assertEqual((m["person"]["images_missing"], m["person"]["images_extra"]), (0, 0))
        self.assertAlmostEqual(m["person"]["position_APPROXIMATE"]["error_m"]["boxed_in_image"]["max"],
                               0.0, places=6)

    def test_injected_faults_are_counted(self):
        snapshots = copy.deepcopy(self.oracle())
        def find(k, gid):
            return next(o for o in snapshots[k]["objects"] if o["object_id"] == gid)
        find(50, "row_5")["yaw"] += math.pi / 2                    # a quarter turn and back
        find(60, "row_6")["object_id"] = "other"                   # id changes and changes back
        snapshots[70]["objects"].remove(find(70, "row_2"))         # a miss
        snapshots[80]["objects"].append({**find(80, "back_2"), "object_id": "twin"})
        snapshots[90]["objects"].append({**find(90, "back_2"), "object_id": "ghost", "x": 40.0, "y": 40.0})
        person = find(100, "worker_1")
        snapshots[100]["objects"].append({**person, "object_id": "second"})
        snapshots[110]["objects"].remove(find(110, "worker_1"))
        m = self.metrics(snapshots)
        s = m["static"]
        self.assertEqual((s["missed"], s["duplicate"], s["false_positive"]), (1, 1, 1))
        self.assertEqual((s["yaw_over_45deg"], s["yaw_flips"], s["id_switches"]), (1, 2, 2))
        self.assertEqual(s["by_object"]["row_2"]["missed"], 1)
        self.assertEqual([(e["name"], e["images"]) for e in s["episodes"]["yaw_over_45deg"]], [("row_5", 1)])
        self.assertEqual((m["person"]["images_extra"], m["person"]["images_missing"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
