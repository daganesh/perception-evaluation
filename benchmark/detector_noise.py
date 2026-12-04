#!/usr/bin/env python3
"""A box model of the detector, estimated from labelled detections, for the jittered
fill oracle (benchmark/ceiling.py, ``fill_missing_noisy``).

    detector_noise.py            # print the model estimated from session_a

EVALUATION TOOLING ONLY: it reads ground truth and is never imported by a solver.

**Geometry.** Every static object is its true prism (true position, yaw and size).
A depth test per pixel against the other static prisms and the person (a vertical
column of the body, position interpolated between ground-truth snapshots) gives the
part of the silhouette that shows. ``full`` is the box of the whole silhouette
clipped to the image, ``visible`` the box of the part that shows; neither has a
bottom shortfall. Walls and anything else not listed in the ground truth are not
modelled.

**Estimate** (``estimate``), per edge (xmin, ymin, xmax, ymax), over the labelled
static boxes of the source recording. Offsets are relative to the visible box's
width (x edges) or height (y edges):

* *clean* edges (not at the image border, visible = full within 2 px): ``bias`` is
  the median offset (for the bottom edge this is the shortfall), ``sigma`` 1.4826
  times the median absolute deviation from it;
* *hidden* edges (visible and full differ by more than 2 px): ``p_visible``, the
  share of detections nearer to the visible than to the full edge;
* edges where the silhouette reaches the image border: ``p_border``, the share of
  detections that report the border (within 1 px).

**Sampling** (``sample``): per edge, take the visible or (with probability
1 - p_visible) the full edge where the two differ; if that edge is at the image
border report the border with probability p_border; otherwise add
bias + sigma * N(0, 1) times the box size. Offsets are Gaussian and independent
between edges and images (the measured image-to-image correlation of the clean
offsets is small); the detector's rare large errors are not reproduced.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import random
import sys

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / "benchmark"), str(REPO / "tools")]
import build_variants as bv  # noqa: E402
import ceiling  # noqa: E402

EDGES = ("xmin", "ymin", "xmax", "ymax")
NEAR_M = 0.05
PERSON_RADIUS_M = 0.225     # body column: 30 % of the 1.5 m arm span, as the solver's occluder box
PERSON_HEIGHT_M = 1.75
HIDDEN_PX = 2               # visible and full edge differ by more: the edge is hidden
BORDER_PX = 1


def _planes(ring: np.ndarray, height: float) -> tuple[np.ndarray, np.ndarray]:
    """Half-spaces ``n . p <= c`` of a convex prism standing on the floor."""
    ring = np.asarray(ring, float)
    nxt = np.roll(ring, -1, 0)
    if np.sum(ring[:, 0] * nxt[:, 1] - nxt[:, 0] * ring[:, 1]) < 0:
        ring = ring[::-1]
        nxt = np.roll(ring, -1, 0)
    edge = nxt - ring
    normals = np.c_[edge[:, 1], -edge[:, 0], np.zeros(len(ring))]
    offsets = np.sum(normals[:, :2] * ring, 1)
    return np.vstack([normals, [0, 0, 1], [0, 0, -1]]), np.r_[offsets, height, 0.0]


def _entry(origin: np.ndarray, rays: np.ndarray, planes: tuple) -> np.ndarray:
    """Depth at which each ray enters the prism (inf where it misses)."""
    normals, offsets = planes
    den = rays @ normals.T
    num = offsets - normals @ origin
    with np.errstate(divide="ignore", invalid="ignore"):
        s = num / den
    leave = np.where(den > 0, s, np.inf).min(1)
    enter = np.maximum(np.where(den < 0, s, -np.inf).max(1), NEAR_M)
    miss = ((den == 0) & (num < 0)).any(1)
    return np.where((enter <= leave) & ~miss, enter, np.inf)


class Scene:
    """The true scene of a source recording as the camera sees it."""

    def __init__(self, source: bv.Source, calibration: dict):
        self.source, self.calibration = source, calibration
        self.statics = ceiling._statics(source)
        self.planes = {g: _planes(*ceiling._prism(o)) for g, o in self.statics.items()}
        self.people = [tuple(map(np.array, zip(*track))) for track in bv.person_track(source).values()]
        self.width, self.height = calibration["image"]["width"], calibration["image"]["height"]
        self._cache: dict = {}

    def boxes(self, i: int, gid: str) -> tuple[list, list | None, float] | None:
        """``(full, visible, visible share)`` of static object ``gid`` in source image
        ``i``; None if it is not in the image, ``visible`` None if nothing of it shows."""
        if (i, gid) not in self._cache:
            self._cache[i, gid] = self._boxes(i, gid)
        return self._cache[i, gid]

    def _boxes(self, i, gid):
        pose = ceiling._pose(self.source, i)
        full = ceiling.true_box(self.calibration, pose, self.statics[gid], 0.0)
        if full is None:
            return None
        k = self.calibration["intrinsics"]
        T = np.array(self.calibration["T_robot_camera"]["matrix"], float)
        u, v = np.meshgrid(np.arange(full[0], full[2] + 1), np.arange(full[1], full[3] + 1))
        u, v = u.ravel(), v.ravel()
        x, y, yaw = pose
        c, s = math.cos(yaw), math.sin(yaw)
        world_robot = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        origin = world_robot @ T[:3, 3] + [x, y, 0.0]
        rays = np.c_[(u - k["cx"]) / k["fx"], (v - k["cy"]) / k["fy"], np.ones(len(u))] @ (world_robot @ T[:3, :3]).T
        own = _entry(origin, rays, self.planes[gid])
        hit = np.isfinite(own)
        hidden = np.zeros(len(u), bool)
        for other, planes in self.planes.items():
            if other != gid:
                hidden |= _entry(origin, rays, planes) < own
        angle = np.arange(16) * 2 * math.pi / 16
        t = self.source.times[i]
        for times, xs, ys in self.people:
            centre = np.array([np.interp(t, times, xs), np.interp(t, times, ys)])
            column = centre + PERSON_RADIUS_M * np.stack([np.cos(angle), np.sin(angle)], 1)
            hidden |= _entry(origin, rays, _planes(column, PERSON_HEIGHT_M)) < own
        shows = hit & ~hidden
        if not shows.any():
            return full, None, 0.0
        visible = [int(u[shows].min()), int(v[shows].min()), int(u[shows].max()), int(v[shows].max())]
        return full, visible, float(shows.sum() / hit.sum())


def _size(box: list, e: int) -> int:
    return box[2] - box[0] + 1 if e % 2 == 0 else box[3] - box[1] + 1


def _limits(width: int, height: int) -> list:
    return [0, 0, width - 1, height - 1]


def estimate(scene: Scene) -> dict:
    """The noise model, from the labelled static boxes of the source recording."""
    limits = _limits(scene.width, scene.height)
    clean = [[] for _ in EDGES]
    hidden = [[] for _ in EDGES]
    border = [[] for _ in EDGES]
    boxes = unmodelled = 0
    for i, (row, ass) in enumerate(zip(scene.source.detections, scene.source.associations)):
        for det, a in zip(row["detections"], ass["associations"]):
            if a["gt_id"] not in scene.statics:
                continue
            seen = scene.boxes(i, a["gt_id"])
            if seen is None or seen[1] is None:
                unmodelled += 1
                continue
            boxes += 1
            full, visible, _ = seen
            for e in range(4):
                found = det["bbox"][e]
                if abs(visible[e] - full[e]) > HIDDEN_PX:
                    hidden[e].append(abs(found - visible[e]) < abs(found - full[e]))
                elif abs(visible[e] - limits[e]) <= BORDER_PX:
                    border[e].append(abs(found - limits[e]) <= BORDER_PX)
                else:
                    clean[e].append((found - visible[e]) / _size(visible, e))
    edges = {}
    for e, name in enumerate(EDGES):
        offsets = np.array(clean[e])
        bias = float(np.median(offsets))
        edges[name] = {
            "bias": round(bias, 4), "sigma": round(float(1.4826 * np.median(np.abs(offsets - bias))), 4),
            "n_clean": len(offsets),
            "p_visible": round(float(np.mean(hidden[e])), 3) if hidden[e] else 1.0, "n_hidden": len(hidden[e]),
            "p_border": round(float(np.mean(border[e])), 3) if border[e] else 1.0, "n_border": len(border[e]),
        }
    return {"boxes_used": boxes, "boxes_without_visible_part": unmodelled, "edges": edges}


def sample(model: dict, full: list, visible: list | None, rng: random.Random, width: int, height: int) -> tuple[list, int]:
    """A detector-like integer box for a silhouette, and the number of hidden edges.
    With nothing visible (``visible`` None) the full silhouette is used."""
    visible = visible or full
    limits = _limits(width, height)
    box, hidden = [], 0
    for e, name in enumerate(EDGES):
        m = model["edges"][name]
        value = visible[e]
        if abs(visible[e] - full[e]) > HIDDEN_PX:
            hidden += 1
            if rng.random() >= m["p_visible"]:
                value = full[e]
        if abs(value - limits[e]) <= BORDER_PX and rng.random() < m["p_border"]:
            box.append(limits[e])
            continue
        box.append(value + (m["bias"] + m["sigma"] * rng.gauss(0, 1)) * _size(visible, e))
    box = [max(0, min(lim - 1, round(v))) for v, lim in zip(box, (width, height, width, height))]
    return [box[0], box[1], max(box[0] + 1, box[2]), max(box[1] + 1, box[3])], hidden


def main() -> int:
    source = bv.Source(REPO / "session_a")
    calibration = json.loads((source.session / "input" / "calibration.json").read_text())
    print(json.dumps(estimate(Scene(source, calibration)), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
