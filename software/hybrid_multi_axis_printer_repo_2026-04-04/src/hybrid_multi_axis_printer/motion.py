from __future__ import annotations

import math

import numpy as np

from .config import MotionConfig
from .types import MultiAxisMove


def _weighted_vector(a: MultiAxisMove, b: MultiAxisMove, weight: float) -> np.ndarray:
    return np.array(
        [
            b.x - a.x,
            b.y - a.y,
            b.z - a.z,
            weight * math.degrees(b.a - a.a),
            weight * math.degrees(b.b - a.b),
        ],
        dtype=np.float64,
    )


def _turn_angle(prev_move: MultiAxisMove, move: MultiAxisMove, next_move: MultiAxisMove, weight: float) -> float:
    v1 = _weighted_vector(prev_move, move, weight)
    v2 = _weighted_vector(move, next_move, weight)
    n1 = np.linalg.norm(v1)
    n2 = np.linalg.norm(v2)
    if n1 < 1e-9 or n2 < 1e-9:
        return 0.0
    cosine = np.clip(np.dot(v1, v2) / (n1 * n2), -1.0, 1.0)
    return float(np.arccos(cosine))


def _smooth_rotary_axis(moves: list[MultiAxisMove], attribute: str, alpha: float, max_delta_deg: float) -> None:
    if not moves:
        return
    max_delta = math.radians(max_delta_deg)
    previous = getattr(moves[0], attribute)
    for move in moves[1:]:
        raw_value = getattr(move, attribute)
        blended = alpha * raw_value + (1.0 - alpha) * previous
        delta = np.clip(blended - previous, -max_delta, max_delta)
        new_value = previous + float(delta)
        setattr(move, attribute, new_value)
        previous = new_value


def plan_motion(moves: list[MultiAxisMove], config: MotionConfig) -> list[MultiAxisMove]:
    if not moves:
        return []

    planned = [MultiAxisMove(**vars(move)) for move in moves]
    _smooth_rotary_axis(planned, "a", config.rotary_smoothing_alpha, config.max_a_speed_deg_s * 0.25)
    _smooth_rotary_axis(planned, "b", config.rotary_smoothing_alpha, config.max_b_speed_deg_s * 0.25)

    n = len(planned)
    segment_lengths = np.zeros(n, dtype=np.float64)
    max_speeds = np.full(n, config.max_translational_speed_mm_s, dtype=np.float64)

    for index in range(1, n):
        prev = planned[index - 1]
        current = planned[index]
        dxyz = np.array([current.x - prev.x, current.y - prev.y, current.z - prev.z], dtype=np.float64)
        translational = float(np.linalg.norm(dxyz))
        da = abs(current.a - prev.a)
        db = abs(current.b - prev.b)
        segment_lengths[index] = max(translational, 1e-6)

        limits = [translational / config.max_translational_speed_mm_s if translational > 1e-9 else 0.0]
        if da > 1e-9:
            limits.append(da / math.radians(config.max_a_speed_deg_s))
        if db > 1e-9:
            limits.append(db / math.radians(config.max_b_speed_deg_s))
        min_time = max(max(limits), 1e-6)
        max_speeds[index] = segment_lengths[index] / min_time

        if translational < 1e-9 and current.e is not None:
            current.feed_mm_min = config.retract_feed_mm_min

    velocities = max_speeds.copy()
    velocities[0] = min(velocities[0], config.max_translational_speed_mm_s)

    for index in range(1, n):
        velocities[index] = min(
            velocities[index],
            math.sqrt(velocities[index - 1] ** 2 + 2.0 * config.max_translational_accel_mm_s2 * segment_lengths[index]),
        )

    for index in range(n - 2, -1, -1):
        velocities[index] = min(
            velocities[index],
            math.sqrt(velocities[index + 1] ** 2 + 2.0 * config.max_translational_accel_mm_s2 * segment_lengths[index + 1]),
        )

    for index in range(1, n - 1):
        turn_angle = _turn_angle(planned[index - 1], planned[index], planned[index + 1], config.rotation_weight_mm_per_deg)
        if turn_angle > 1e-6:
            velocities[index] = min(velocities[index], config.jerk_limit_mm_s / turn_angle)

    for index, move in enumerate(planned):
        if move.e is None and index > 0 and segment_lengths[index] < 1e-9:
            continue
        move.feed_mm_min = max(config.min_feed_mm_min, float(velocities[index] * 60.0))
    return planned
