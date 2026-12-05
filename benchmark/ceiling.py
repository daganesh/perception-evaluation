#!/usr/bin/env python3
"""Ceiling (oracle) experiments: detection inputs corrected with ground truth.

    ceiling.py [--definition benchmark/ceilings.json] [--out DIR] [--oracles NAME ...]

EVALUATION TOOLING ONLY. Each oracle is a transform that writes a *modified input*
(detections.jsonl and its labels) for an unchanged solver; ground truth never
reaches the solver any other way. A ceiling run answers "how good could the world
model be if the detector were better in this one respect", which bounds what work on
the solver can gain against that error source.

Oracles (``type`` in benchmark/ceilings.json):

* ``remove_false_boxes``: drop every box labelled false (no ``gt_id``), which
  includes second boxes on an object.
* ``true_edges``: replace the edges of every box of a static object with the box of
  its true prism (true position, yaw and size) projected with the calibration,
  clipped to the image, then moved by the detector's assumed bottom shortfall
  (``bottom_shrink``, the share of the box height the reported bottom edge sits
  above the silhouette; 0.055 is the solver's own detector model). Occlusion is
  ignored: a hidden part is boxed as if it showed, the best case for the fit.
  Person boxes keep their edges (no true person silhouette is known).
* ``fill_missing``: add a box for a static object in an image that has none of it,
  after its first box in the sequence, where (a) the image is a ground-truth
  snapshot with the object ``in_view``, or (b) the image lies in a gap of at most
  ``max_gap_images`` images between two boxes of it. The box is the ``true_edges``
  box, with ``confidence``. People are not filled (their position is known only at
  snapshots).
* ``fill_missing_noisy``: the same boxes as ``fill_missing`` (same objects, same
  images, same confidence) with detector-like edges instead of perfect ones: the box
  of the part of the true prism that shows, with the bottom shortfall, per-edge
  jitter and occlusion behaviour estimated from the labelled detections
  (benchmark/detector_noise.py), then the base variant's own box perturbations
  (everything but ``drop``). Deterministic: every added box has its own random
  stream, seeded by ``seed``, the base variant, the output image and the object.

Oracles compose in the order given. A ceiling variant is a base variant of
benchmark/variants.json (held-out ones are never used) plus one oracle set, named
``<base>__<set>``.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import random
import sys

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / "benchmark"), str(REPO / "tools")]
import build_variants as bv  # noqa: E402

DEFAULT_DEFINITION = REPO / "benchmark" / "ceilings.json"
NEAR_M = 0.05
SEPARATOR = "__"


# ---- projection of a true object ---------------------------------------------------

def _prism(obj: dict) -> tuple[np.ndarray, float]:
    """World footprint polygon (n, 2) and height of a static ground-truth object."""
    a, b, h = obj["size_m"]
    if obj["class"] == "drum":
        r = 0.25 * (a + b)
        ang = np.arange(32) * 2 * math.pi / 32
        ring = np.stack([obj["x"] + r * np.cos(ang), obj["y"] + r * np.sin(ang)], 1)
        return ring, h
    length, width = max(a, b), min(a, b)
    c, s = math.cos(obj["yaw"]), math.sin(obj["yaw"])
    local = np.array([[0.5, 0.5], [-0.5, 0.5], [-0.5, -0.5], [0.5, -0.5]]) * [length, width]
    ring = np.stack([obj["x"] + c * local[:, 0] - s * local[:, 1], obj["y"] + s * local[:, 0] + c * local[:, 1]], 1)
    return ring, h


def _hull(points: np.ndarray) -> list:
    pts = sorted(set(map(tuple, points)))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _clip(poly: list, width: int, height: int) -> list:
    """Sutherland-Hodgman clip of a convex polygon to the pixel rectangle."""
    for axis, limit, keep_below in ((0, 0.0, False), (0, width - 1.0, True), (1, 0.0, False), (1, height - 1.0, True)):
        out = []
        for k, p in enumerate(poly):
            q = poly[k - 1]
            pin = p[axis] <= limit if keep_below else p[axis] >= limit
            qin = q[axis] <= limit if keep_below else q[axis] >= limit
            if pin != qin:
                f = (limit - q[axis]) / (p[axis] - q[axis])
                out.append((q[0] + f * (p[0] - q[0]), q[1] + f * (p[1] - q[1])))
            if pin:
                out.append(p)
        poly = out
        if not poly:
            break
    return poly


def true_box(calibration: dict, pose: tuple, obj: dict, bottom_shrink: float) -> list | None:
    """Integer ``[xmin, ymin, xmax, ymax]`` of a static object's true prism as the
    camera at robot ``pose`` (x, y, yaw) sees it, or None if it is not in the image."""
    k = calibration["intrinsics"]
    width, height = calibration["image"]["width"], calibration["image"]["height"]
    T = np.array(calibration["T_robot_camera"]["matrix"], float)
    ring, h = _prism(obj)
    n = len(ring)
    pts = np.concatenate([np.c_[ring, np.zeros(n)], np.c_[ring, np.full(n, h)]])
    edges = [(i, (i + 1) % n) for i in range(n)] + [(i + n, (i + 1) % n + n) for i in range(n)] + \
            [(i, i + n) for i in range(n)]
    x, y, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    d = pts - [x, y, 0.0]
    robot = np.stack([c * d[:, 0] + s * d[:, 1], -s * d[:, 0] + c * d[:, 1], d[:, 2]], 1)
    cam = (robot - T[:3, 3]) @ T[:3, :3]          # R^T (p - t)
    front = []
    for a, b in edges:
        pa, pb = cam[a], cam[b]
        if pa[2] < NEAR_M and pb[2] < NEAR_M:
            continue
        if pa[2] < NEAR_M or pb[2] < NEAR_M:
            near, far = (pa, pb) if pa[2] < NEAR_M else (pb, pa)
            near = near + (NEAR_M - near[2]) / (far[2] - near[2]) * (far - near)
            pa, pb = near, far
        front += [pa, pb]
    if not front:
        return None
    front = np.array(front)
    uv = np.stack([k["fx"] * front[:, 0] / front[:, 2] + k["cx"], k["fy"] * front[:, 1] / front[:, 2] + k["cy"]], 1)
    poly = _clip(_hull(uv), width, height)
    if len(poly) < 3:
        return None
    poly = np.array(poly)
    x0, y0 = poly.min(0)
    x1, y1 = poly.max(0)
    y1 = y1 - bottom_shrink * (y1 - y0)
    box = [round(x0), round(y0), round(x1), round(y1)]
    box = [max(0, min(lim - 1, v)) for v, lim in zip(box, (width, height, width, height))]
    if box[2] - box[0] < 1 or box[3] - box[1] < 1:
        return None
    return box


# ---- the oracles --------------------------------------------------------------------

def _statics(source: bv.Source) -> dict:
    first = source.truth[0]["objects"]
    return {o["gt_id"]: o for o in first if not o["moving"]}


def _pose(source: bv.Source, i: int) -> tuple:
    """Robot (x, y, yaw) at source image ``i`` (every image has its own pose)."""
    p = source.pose_at_time[source.times[i]]
    return p["position_m"][0], p["position_m"][1], bv.quat_yaw(*p["orientation_xyzw"])


def apply(source: bv.Source, steps: list[dict], frames: list[int], per_frame: list, calibration: dict,
          spec: dict | None = None):
    """Apply the oracle ``steps`` to a variant's ``[(boxes, labels)]`` per output image.
    ``spec``: the variant's definition (``fill_missing_noisy`` needs it). Returns the
    new list and a record of what changed."""
    statics = _statics(source)
    record = {}
    for step in steps:
        kind = step["type"]
        if kind == "remove_false_boxes":
            removed = sum(g is None for _, ids in per_frame for g in ids)
            per_frame = [([b for b, g in zip(boxes, ids) if g is not None], [g for g in ids if g is not None])
                         for boxes, ids in per_frame]
            record[kind] = {"boxes_removed": removed}
        elif kind == "true_edges":
            changed = kept = 0
            out = []
            for i, (boxes, ids) in zip(frames, per_frame):
                pose = _pose(source, i)
                new = []
                for box, g in zip(boxes, ids):
                    tb = true_box(calibration, pose, statics[g], step["bottom_shrink"]) if g in statics else None
                    if tb is None:
                        kept += 1
                        new.append(box)
                    else:
                        changed += 1
                        new.append({**box, "bbox": tb})
                out.append((new, ids))
            per_frame = out
            record[kind] = {"boxes_replaced": changed, "boxes_kept": kept}
        elif kind == "fill_missing":
            per_frame, added = _fill(source, statics, step, frames, per_frame, calibration)
            record[kind] = {"boxes_added": added}
        elif kind == "fill_missing_noisy":
            make, note = _noisy_boxes(source, step, calibration, spec or {})
            per_frame, added = _fill(source, statics, step, frames, per_frame, calibration, make)
            record[kind] = {"boxes_added": added, **note}
        else:
            raise ValueError(f"unknown oracle {kind!r}")
    return per_frame, record


def _fill(source, statics, step, frames, per_frame, calibration, make=None):
    in_view = {i: {o["gt_id"] for o in g["objects"] if o["in_view"]} for i, g in source.snapshots.items()}
    boxed = [{g for g in ids if g is not None} for _, ids in per_frame]
    gap = step["max_gap_images"]
    out, added = [], 0
    for k, (i, (boxes, ids)) in enumerate(zip(frames, per_frame)):
        boxes, ids = list(boxes), list(ids)
        pose = _pose(source, i)
        for gid, obj in statics.items():
            if gid in boxed[k] or not any(gid in b for b in boxed[:k]):
                continue
            if i in in_view:
                wanted = gid in in_view[i]
            else:
                before = next((a for a in range(1, gap + 2) if k - a >= 0 and gid in boxed[k - a]), None)
                after = next((b for b in range(1, gap + 2) if k + b < len(boxed) and gid in boxed[k + b]), None)
                wanted = before is not None and after is not None and before + after - 1 <= gap
            if not wanted:
                continue
            tb = true_box(calibration, pose, obj, step["bottom_shrink"])
            if tb is None:
                continue
            if make is not None:    # the same boxes, other edges
                tb = make(k, i, gid)
            boxes.append({"class": obj["class"], "bbox": tb, "confidence": step["confidence"]})
            ids.append(gid)
            added += 1
        out.append((boxes, ids))
    return out, added


_SCENES: dict = {}


def _scene(source, calibration):
    """The depth-tested scene of a source recording and the noise model estimated from
    its labels: the same for every variant built from it, so computed once."""
    import detector_noise as dn
    key = (str(source.session.resolve()), json.dumps(calibration, sort_keys=True))
    if key not in _SCENES:
        scene = dn.Scene(source, calibration)
        _SCENES[key] = scene, dn.estimate(scene)
    return _SCENES[key]


def _noisy_boxes(source, step, calibration, spec):
    """``make(output image, source image, object) -> bbox`` of ``fill_missing_noisy``,
    and the record of the noise model it used (counts are filled in as it is called)."""
    import detector_noise as dn
    scene, model = _scene(source, calibration)
    width, height = calibration["image"]["width"], calibration["image"]["height"]
    name = spec.get("base_variant") or spec.get("name", "")
    extra = [p for p in spec.get("perturbations", []) if p["type"] != "drop"]
    note = {"boxes_with_a_hidden_edge": 0, "boxes_with_nothing_visible": 0, "noise_model": model}

    def make(k, i, gid):
        rng = random.Random(f"{step['seed']}:{name}:{k}:{gid}")
        seen = scene.boxes(i, gid)
        full, visible, _ = seen
        box, hidden = dn.sample(model, full, visible, rng, width, height)
        note["boxes_with_a_hidden_edge"] += hidden > 0
        note["boxes_with_nothing_visible"] += visible is None
        shaped, _ = bv.perturb([{"bbox": box}], [gid], extra, rng, width, height)
        return shaped[0]["bbox"]
    return make, note


# ---- ceiling variant definitions -------------------------------------------------------

def definition(path: Path = DEFAULT_DEFINITION, oracles: list[str] | None = None) -> dict:
    """A variants.json-shaped definition: every non-held-out base variant crossed with
    every chosen oracle set."""
    spec = json.loads(Path(path).read_text())
    base = bv.load_definition(REPO / spec["base_definition"])
    sets = spec["oracle_sets"]
    unknown = set(oracles or []) - set(sets)
    if unknown:
        raise ValueError(f"unknown oracle sets: {sorted(unknown)}")
    variants = []
    for name in (oracles or list(sets)):
        for v in base["variants"]:
            if v.get("held_out"):
                continue
            variants.append({**v, "name": f"{v['name']}{SEPARATOR}{name}", "description":
                             f"{v['description']} Oracle: {name}.", "oracle": sets[name]["steps"],
                             "base_variant": v["name"], "oracle_set": name})
    return {"source_session": base["source_session"], "variants": variants}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--definition", type=Path, default=DEFAULT_DEFINITION)
    ap.add_argument("--out", type=Path, default=REPO / "benchmark_out" / "ceiling_sessions")
    ap.add_argument("--oracles", nargs="+")
    args = ap.parse_args()
    generated = definition(args.definition, args.oracles)
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / "definition.json"
    path.write_text(json.dumps(generated, indent=1) + "\n")
    for record in bv.build(path, args.out):
        print(json.dumps(record))
    return 0


if __name__ == "__main__":
    sys.exit(main())
