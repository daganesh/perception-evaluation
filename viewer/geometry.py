"""Transforms and pinhole projection. The server computes, the browser draws."""
from __future__ import annotations

import math

import numpy as np

from wm_frames import interpolate_pose

MAX_POSE_GAP_NS = 200_000_000
NEAR_M = 0.1


def pose_at(poses, t: int) -> tuple[float, float, float]:
    """``T_world_robot`` as (x, y, yaw), the scorer's interpolation."""
    return interpolate_pose(poses, t, MAX_POSE_GAP_NS)


def robot_to_world(x: float, y: float, pose) -> tuple[float, float]:
    rx, ry, yaw = pose
    c, s = math.cos(yaw), math.sin(yaw)
    return rx + c * x - s * y, ry + s * x + c * y


def world_to_robot_xy(x: float, y: float, pose) -> tuple[float, float]:
    rx, ry, yaw = pose
    dx, dy = x - rx, y - ry
    c, s = math.cos(yaw), math.sin(yaw)
    return c * dx + s * dy, -s * dx + c * dy


class Camera:
    def __init__(self, calibration: dict, T_robot_camera: np.ndarray):
        k = calibration["intrinsics"]
        self.fx, self.fy, self.cx, self.cy = k["fx"], k["fy"], k["cx"], k["cy"]
        self.width, self.height = calibration["image"]["width"], calibration["image"]["height"]
        self.R, self.t = T_robot_camera[:3, :3], T_robot_camera[:3, 3]

    def world_to_camera(self, p, pose) -> np.ndarray:
        """World point(s) ``(..., 3)`` in the camera frame, robot at ``pose``."""
        p = np.asarray(p, dtype=float)
        rx, ry, yaw = pose
        c, s = math.cos(yaw), math.sin(yaw)
        d = p - np.array([rx, ry, 0.0])
        pr = np.stack([c * d[..., 0] + s * d[..., 1], -s * d[..., 0] + c * d[..., 1], d[..., 2]], -1)
        return (pr - self.t) @ self.R   # R^T (p - t), row-vector form

    def to_pixel(self, pc) -> tuple[float, float]:
        return self.fx * pc[0] / pc[2] + self.cx, self.fy * pc[1] / pc[2] + self.cy

    def point(self, p_world, pose):
        """Pixel of a world point, or None when it is not in front of the camera."""
        pc = self.world_to_camera(p_world, pose)
        return None if pc[2] < NEAR_M else self.to_pixel(pc)

    def segment(self, a_world, b_world, pose):
        """``[u0, v0, u1, v1]`` of a 3D segment clipped at the near plane, or None."""
        a, b = self.world_to_camera([a_world, b_world], pose)
        if a[2] < NEAR_M and b[2] < NEAR_M:
            return None
        if a[2] < NEAR_M or b[2] < NEAR_M:
            near, far = (a, b) if a[2] < NEAR_M else (b, a)
            f = (NEAR_M - near[2]) / (far[2] - near[2])
            clipped = near + f * (far - near)
            a, b = (clipped, far) if a[2] < NEAR_M else (a, clipped)
        return [*self.to_pixel(a), *self.to_pixel(b)]

    def segments(self, pairs, pose) -> list:
        out = [self.segment(a, b, pose) for a, b in pairs]
        return [s for s in out if s is not None]

    def heading_world(self, pose) -> float:
        """World heading of the optical axis."""
        return pose[2] + math.atan2(self.R[1, 2], self.R[0, 2])

    def half_fov(self) -> float:
        return math.atan(self.cx / self.fx)

    def origin_world(self, pose) -> tuple[float, float]:
        return robot_to_world(self.t[0], self.t[1], pose)


def footprint_corners(cx, cy, yaw, sides) -> list[tuple[float, float]]:
    """Footprint corners; the longer side runs along ``yaw``."""
    length, width = max(sides), min(sides)
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + c * a - s * b, cy + s * a + c * b)
            for a, b in ((length / 2, width / 2), (-length / 2, width / 2),
                         (-length / 2, -width / 2), (length / 2, -width / 2))]


def box_edges(cx, cy, yaw, sides, height):
    corners = footprint_corners(cx, cy, yaw, sides)
    edges = []
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        edges += [((*a, 0.0), (*b, 0.0)), ((*a, height), (*b, height)), ((*a, 0.0), (*a, height))]
    return edges


def circle_edges(cx, cy, radius, z=0.0, n=24):
    pts = [(cx + radius * math.cos(2 * math.pi * i / n), cy + radius * math.sin(2 * math.pi * i / n), z)
           for i in range(n)]
    return [(pts[i], pts[(i + 1) % n]) for i in range(n)]


def cylinder_edges(cx, cy, radius, height, n=24):
    edges = circle_edges(cx, cy, radius, 0.0, n) + circle_edges(cx, cy, radius, height, n)
    edges += [((cx + dx, cy + dy, 0.0), (cx + dx, cy + dy, height))
              for dx, dy in ((radius, 0), (-radius, 0), (0, radius), (0, -radius))]
    return edges
