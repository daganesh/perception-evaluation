"""Tests of the ceiling (oracle) input transforms. No solver is run.

    python -m unittest discover -s benchmark/tests -v
"""
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "benchmark"), str(REPO / "tools")]
import build_variants as bv  # noqa: E402
import ceiling  # noqa: E402
import detector_noise as dn  # noqa: E402


def iou(a, b):
    ix = min(a[2], b[2]) - max(a[0], b[0]) + 1
    iy = min(a[3], b[3]) - max(a[1], b[1]) + 1
    if ix <= 0 or iy <= 0:
        return 0.0
    inter = ix * iy
    area = lambda r: (r[2] - r[0] + 1) * (r[3] - r[1] + 1)  # noqa: E731
    return inter / (area(a) + area(b) - inter)


class Ceiling(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.definition = ceiling.definition()
        path = cls.out / "definition.json"
        path.write_text(json.dumps(cls.definition))
        wanted = [f"{b}__{o}" for b in ("identity", "noise_s0")
                  for o in ("no_false_boxes", "true_edges", "fill_missing", "fill_missing_noisy")]
        cls.records = {r["name"]: r for r in bv.build(path, cls.out / "sessions", wanted)}
        bv.build(bv.DEFAULT_DEFINITION, cls.out / "sessions", ["identity", "noise_s0"])
        cls.source = bv.Source(REPO / "session_a")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def load(self, name):
        d = self.out / "sessions" / name
        return (bv.read_jsonl(d / "input/detections.jsonl"), bv.read_jsonl(d / "ground_truth/detection_associations.jsonl"),
                bv.read_jsonl(d / "ground_truth/ground_truth.jsonl"))

    def test_never_built_on_held_out_variants(self):
        bases = {v["base_variant"] for v in self.definition["variants"]}
        held = {v["name"] for v in bv.load_definition(bv.DEFAULT_DEFINITION)["variants"] if v.get("held_out")}
        self.assertTrue(bases)
        self.assertFalse(bases & held)

    def test_remove_false_boxes(self):
        for base in ("identity", "noise_s0"):
            with self.subTest(base=base):
                d0, a0, g0 = self.load(base)
                d1, a1, g1 = self.load(f"{base}__no_false_boxes")
                for x0, y0, x1, y1 in zip(d0, a0, d1, a1):
                    kept = [(b, a["gt_id"]) for b, a in zip(x0["detections"], y0["associations"]) if a["gt_id"]]
                    self.assertEqual([(b, a["gt_id"]) for b, a in zip(x1["detections"], y1["associations"])], kept)
                self.assertEqual(g0, g1)      # eligibility depends on labelled boxes only

    def test_true_edges_close_to_detections(self):
        d0, a0, _ = self.load("identity")
        d1, a1, g1 = self.load("identity__true_edges")
        statics = {o["gt_id"] for o in g1[0]["objects"] if not o["moving"]}
        overlaps, offsets, changed = [], [], 0
        for x0, y0, x1, y1 in zip(d0, a0, d1, a1):
            self.assertEqual([a["gt_id"] for a in y0["associations"]], [a["gt_id"] for a in y1["associations"]])
            for b0, b1, a in zip(x0["detections"], x1["detections"], y1["associations"]):
                if a["gt_id"] in statics:
                    overlaps.append(iou(b0["bbox"], b1["bbox"]))
                    offsets.append(np.subtract(b0["bbox"], b1["bbox"]))
                    changed += b0["bbox"] != b1["bbox"]
                else:
                    self.assertEqual(b0, b1)
        # the detector's boxes are the true silhouette (with the assumed bottom
        # shortfall) plus a few pixels of noise, except where a part is hidden: no
        # systematic offset on any edge. Boxes are small (tens of pixels), so a few
        # pixels per edge already lower the overlap to about 0.75.
        self.assertGreater(changed, 0.9 * len(overlaps))
        self.assertTrue(np.all(np.abs(np.median(offsets, 0)) <= 3), np.median(offsets, 0))
        self.assertGreater(float(np.median(overlaps)), 0.65)

    def test_fill_missing_adds_only_labelled_static_boxes_after_the_first(self):
        for base in ("identity", "noise_s0"):
            with self.subTest(base=base):
                d0, a0, g0 = self.load(base)
                d1, a1, g1 = self.load(f"{base}__fill_missing")
                self.assertGreater(self.records[f"{base}__fill_missing"]["oracle"]["fill_missing"]["boxes_added"], 0)
                seen = set()
                for x0, y0, x1, y1 in zip(d0, a0, d1, a1):
                    n = len(x0["detections"])
                    self.assertEqual(x1["detections"][:n], x0["detections"])
                    for b, a in zip(x1["detections"][n:], y1["associations"][n:]):
                        self.assertIn(a["gt_id"], seen)
                        self.assertNotEqual(b["class"], "person")
                    seen |= {a["gt_id"] for a in y1["associations"] if a["gt_id"]}
                # filling after the first box never changes when an object becomes due
                first = lambda g: {(r["timestamp_ns"], o["gt_id"]): o["first_observable_timestamp_ns"]  # noqa: E731
                                   for r in g for o in r["objects"]}
                self.assertEqual(first(g0), first(g1))

    def test_noisy_fill_restores_the_boxes_of_the_perfect_fill_with_other_edges(self):
        for base in ("identity", "noise_s0"):
            with self.subTest(base=base):
                d0, _, g0 = self.load(base)
                d1, a1, g1 = self.load(f"{base}__fill_missing")
                d2, a2, g2 = self.load(f"{base}__fill_missing_noisy")
                self.assertEqual(a1, a2)            # the same objects in the same images
                self.assertEqual(g1, g2)
                perfect, noisy = [], []
                for x0, x1, x2 in zip(d0, d1, d2):
                    n = len(x0["detections"])
                    self.assertEqual(x2["detections"][:n], x0["detections"])
                    for p, q in zip(x1["detections"][n:], x2["detections"][n:]):
                        self.assertEqual((p["class"], p["confidence"]), (q["class"], q["confidence"]))
                        x_min, y_min, x_max, y_max = q["bbox"]
                        self.assertTrue(0 <= x_min <= x_max <= 640 and 0 <= y_min <= y_max <= 360, q)
                        perfect.append(p["bbox"])
                        noisy.append(q["bbox"])
                self.assertGreater(float(np.mean(np.any(np.array(perfect) != np.array(noisy), 1))), 0.95)
                note = self.records[f"{base}__fill_missing_noisy"]["oracle"]["fill_missing_noisy"]
                self.assertEqual(note["boxes_added"], len(noisy))
                self.assertGreater(note["boxes_with_a_hidden_edge"], 0)

    def test_noisy_fill_is_deterministic(self):
        path = self.out / "definition.json"
        name = "noise_s0__fill_missing_noisy"
        bv.build(path, self.out / "again", [name])
        again = (self.out / "again" / name / "input/detections.jsonl").read_bytes()
        self.assertEqual(again, (self.out / "sessions" / name / "input/detections.jsonl").read_bytes())

    def test_noise_model_and_its_use_on_the_labelled_boxes(self):
        calibration = json.loads((REPO / "session_a/input/calibration.json").read_text())
        scene = dn.Scene(self.source, calibration)
        model = dn.estimate(scene)
        edges = model["edges"]
        self.assertAlmostEqual(edges["ymax"]["bias"], -0.055, delta=0.015)      # the bottom shortfall
        for name, edge in edges.items():
            with self.subTest(edge=name):
                self.assertTrue(0.03 < edge["sigma"] < 0.15, edge)
                self.assertGreater(edge["n_clean"], 500)
        # boxes sampled for labelled detections miss them by about as much as the true
        # prism's perfect box does not: median edge error within 2 px of the detector's own
        real, sampled = [], []
        rng = random.Random(1)
        for i in range(0, 151, 3):
            for det, a in zip(self.source.detections[i]["detections"], self.source.associations[i]["associations"]):
                if a["gt_id"] not in scene.statics:
                    continue
                seen = scene.boxes(i, a["gt_id"])
                if seen is None or seen[1] is None:
                    continue
                full, visible, _ = seen
                box, _ = dn.sample(model, full, visible, rng, 640, 360)
                real.append(np.abs(np.subtract(det["bbox"], visible)))
                sampled.append(np.abs(np.subtract(box, visible)))
        self.assertTrue(np.all(np.abs(np.median(real, 0) - np.median(sampled, 0)) <= 2),
                        (np.median(real, 0), np.median(sampled, 0)))

    def test_visible_part_lies_inside_the_silhouette(self):
        calibration = json.loads((REPO / "session_a/input/calibration.json").read_text())
        scene = dn.Scene(self.source, calibration)
        shares = []
        for gid in scene.statics:
            seen = scene.boxes(0, gid)
            if seen is None or seen[1] is None:
                continue
            full, visible, share = seen
            self.assertTrue(visible[0] >= full[0] and visible[1] >= full[1] and visible[2] <= full[2]
                            and visible[3] <= full[3], (gid, full, visible))
            shares.append(share)
        self.assertGreater(max(shares), 0.99)
        self.assertLess(min(shares), 0.9)

    def test_true_box_of_an_object_behind_the_camera_is_none(self):
        statics = ceiling._statics(self.source)
        obj = statics["row_3"]
        calibration = json.loads((REPO / "session_a/input/calibration.json").read_text())
        # robot 5 m in front of the object, looking away from it
        self.assertIsNone(ceiling.true_box(calibration, (obj["x"] + 5, obj["y"], 0.0), obj, 0.055))
        self.assertIsNotNone(ceiling.true_box(calibration, (obj["x"] - 5, obj["y"], 0.0), obj, 0.055))


if __name__ == "__main__":
    unittest.main()
