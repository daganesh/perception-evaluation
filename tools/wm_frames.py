"""Frame math shared by the dataset preparation and the evaluator.

Conventions (the same ones `package/submission_schema/conventions.md` gives
the candidate):

* ``T_a_b`` maps coordinates expressed in frame ``b`` into frame ``a``:
  ``p_a = R_a_b @ p_b + t_a_b``.
* The robot frame is x forward, y left, z up, on the floor.
* Yaw is the rotation about +z, radians, positive counterclockwise.
* Quaternions are ``[x, y, z, w]``.
"""
from __future__ import annotations

import math

import numpy as np


def quat_matrix(x: float, y: float, z: float, w: float) -> np.ndarray:
    """Rotation matrix of a unit quaternion ``[x, y, z, w]``."""
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def quat_yaw(x: float, y: float, z: float, w: float) -> float:
    """Yaw of a quaternion ``[x, y, z, w]``."""
    return math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))


def wrap_angle(angle: float, period: float = 2 * math.pi) -> float:
    """``angle`` wrapped into ``[-period / 2, period / 2)``.

    ``period`` is 2 pi for a heading; pi for an object whose front and back
    cannot be told apart, so a 180 degree flip is no error.
    """
    return (angle + period / 2) % period - period / 2


def world_to_robot(x: float, y: float, yaw: float,
                   robot: tuple[float, float, float]) -> tuple[float, float, float]:
    """A planar world pose expressed in the robot frame.

    ``robot`` is ``T_world_robot`` as ``(x, y, yaw)``.
    """
    rx, ry, ryaw = robot
    dx, dy = x - rx, y - ry
    c, s = math.cos(ryaw), math.sin(ryaw)
    return c * dx + s * dy, -s * dx + c * dy, wrap_angle(yaw - ryaw)


class PoseGapError(ValueError):
    """No robot pose close enough to the requested timestamp."""


def interpolate_pose(poses: list[tuple[int, float, float, float]], t_ns: int,
                     max_gap_ns: int) -> tuple[float, float, float]:
    """``T_world_robot`` as ``(x, y, yaw)`` at ``t_ns``.

    ``poses`` is ``(timestamp_ns, x, y, yaw)`` sorted by time. Position is
    interpolated linearly and yaw along the shorter arc, between the two
    poses that bracket ``t_ns``. Nothing is extrapolated: a timestamp outside
    the poses, or inside a gap longer than ``max_gap_ns``, raises.
    """
    times = [p[0] for p in poses]
    hi = int(np.searchsorted(times, t_ns, side="left"))
    if hi < len(poses) and times[hi] == t_ns:
        return poses[hi][1:]
    if hi == 0 or hi == len(poses):
        raise PoseGapError(f"timestamp {t_ns} is outside the robot poses "
                           f"[{times[0]}, {times[-1]}]")
    (t0, x0, y0, yaw0), (t1, x1, y1, yaw1) = poses[hi - 1], poses[hi]
    if t1 - t0 > max_gap_ns:
        raise PoseGapError(f"timestamp {t_ns} falls in a {t1 - t0} ns gap "
                           f"between robot poses (limit {max_gap_ns} ns)")
    a = (t_ns - t0) / (t1 - t0)
    return (x0 + a * (x1 - x0), y0 + a * (y1 - y0),
            wrap_angle(yaw0 + a * wrap_angle(yaw1 - yaw0)))
