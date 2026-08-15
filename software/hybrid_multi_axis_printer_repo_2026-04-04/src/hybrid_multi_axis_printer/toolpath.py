from __future__ import annotations

import math

import numpy as np
from scipy.spatial import cKDTree
import trimesh

from .collision import CollisionChecker
from .config import MotionConfig, OrientationConfig
from .deformation import DeformationField
from .types import LinearMove, MultiAxisMove


def _segment_moves(moves: list[LinearMove], segment_length_mm: float) -> list[LinearMove]:
    segmented: list[LinearMove] = []
    for move in moves:
        if move.length < 1e-9:
            segmented.append(move)
            continue
        count = max(1, int(math.ceil(move.length / segment_length_mm)))
        for step in range(count):
            start = move.start + (move.end - move.start) * (step / count)
            end = move.start + (move.end - move.start) * ((step + 1) / count)
            extrusion = None if move.extrusion is None else move.extrusion / count
            segmented.append(
                LinearMove(
                    command=move.command,
                    start=start,
                    end=end,
                    extrusion=extrusion,
                    feed_mm_min=move.feed_mm_min,
                    raw_line=move.raw_line,
                )
            )
    return segmented


def _unwrap_angle(angle: float, reference: float) -> float:
    while angle - reference > math.pi:
        angle -= 2.0 * math.pi
    while angle - reference < -math.pi:
        angle += 2.0 * math.pi
    return angle


def _radial_direction(position: np.ndarray, config: OrientationConfig) -> np.ndarray:
    radial = np.array([position[0], position[1], 0.0], dtype=np.float64)
    norm = np.linalg.norm(radial)
    if norm < 1e-9:
        return np.array([config.radial_fallback_x, 0.0, 0.0], dtype=np.float64)
    return radial / norm


def _surface_normal_to_b(position: np.ndarray, normal: np.ndarray, config: OrientationConfig) -> float:
    normal = normal / max(np.linalg.norm(normal), 1e-9)
    up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    radial = _radial_direction(position, config)
    tangent = np.cross(up, radial)
    tangent_norm = np.linalg.norm(tangent)
    if tangent_norm > 1e-9:
        tangent = tangent / tangent_norm
        normal = normal - np.dot(normal, tangent) * tangent
        normal = normal / max(np.linalg.norm(normal), 1e-9)
    angle = math.atan2(-float(np.dot(normal, radial)), float(np.dot(normal, up)))
    return float(np.clip(angle, math.radians(config.min_tilt_deg), math.radians(config.max_tilt_deg)))


def _tangent_to_b(position: np.ndarray, tangent: np.ndarray, config: OrientationConfig) -> float:
    radial = _radial_direction(position, config)
    tangent = tangent / max(np.linalg.norm(tangent), 1e-9)
    numerator = float(np.dot(tangent, radial))
    denominator = max(abs(float(tangent[2])), 1e-6)
    angle = math.atan2(-numerator, denominator)
    return float(np.clip(angle, math.radians(config.min_tilt_deg), math.radians(config.max_tilt_deg)))


def inverse_transform_toolpath(
    moves: list[LinearMove],
    deformation: DeformationField,
    original_mesh: trimesh.Trimesh,
    orientation: OrientationConfig,
    motion: MotionConfig,
    collision_checker: CollisionChecker | None = None,
) -> list[MultiAxisMove]:
    segmented = _segment_moves(moves, motion.segment_length_mm)
    face_centers = np.asarray(original_mesh.triangles_center, dtype=np.float64)
    face_normals = np.asarray(original_mesh.face_normals, dtype=np.float64)
    face_tree = cKDTree(face_centers)

    output: list[MultiAxisMove] = []
    previous_b = 0.0
    previous_a = 0.0
    previous_position: np.ndarray | None = None
    previous_surface_normal = np.array([0.0, 0.0, 1.0], dtype=np.float64)

    for move in segmented:
        if move.length < 1e-9 and previous_position is None:
            continue
        if move.length < 1e-9 and previous_position is not None:
            output.append(
                MultiAxisMove(
                    command="G1" if move.extrusion is not None else move.command,
                    x=float(previous_position[0]),
                    y=float(previous_position[1]),
                    z=float(previous_position[2]),
                    a=float(previous_a),
                    b=float(previous_b),
                    e=move.extrusion,
                    feed_mm_min=move.feed_mm_min,
                    source_position=previous_position.copy(),
                    deformed_position=move.end.copy(),
                    surface_normal=previous_surface_normal.copy(),
                    clearance_mm=None,
                )
            )
            continue

        deformed_position = move.end
        position = deformation.inverse_points(np.asarray([deformed_position], dtype=np.float64))[0]
        _, face_index = face_tree.query(position, k=1)
        surface_normal = face_normals[int(face_index)]

        raw_a = math.atan2(position[1], position[0]) if np.linalg.norm(position[:2]) > 1e-9 else previous_a
        a_axis = _unwrap_angle(raw_a, previous_a)
        b_surface = _surface_normal_to_b(position, surface_normal, orientation)

        tangent = None
        if previous_position is not None:
            tangent = position - previous_position
        if tangent is not None and np.linalg.norm(tangent) > 1e-9:
            b_tangent = _tangent_to_b(position, tangent, orientation)
            if orientation.mode == "toolpath_tangent":
                b_axis = b_tangent
            elif orientation.mode == "blended":
                b_axis = (1.0 - orientation.tangent_blend) * b_surface + orientation.tangent_blend * b_tangent
            else:
                b_axis = b_surface
        else:
            b_axis = b_surface

        b_axis = orientation.smoothing_alpha * b_axis + (1.0 - orientation.smoothing_alpha) * previous_b
        clearance = None
        if collision_checker is not None:
            b_axis, clearance = collision_checker.resolve_orientation(position, b_axis, previous_b)

        command = "G1" if move.is_printing or move.is_retraction else move.command
        output.append(
            MultiAxisMove(
                command=command,
                x=float(position[0]),
                y=float(position[1]),
                z=float(position[2]),
                a=float(a_axis),
                b=float(b_axis),
                e=move.extrusion,
                feed_mm_min=move.feed_mm_min,
                source_position=position,
                deformed_position=deformed_position,
                surface_normal=surface_normal,
                clearance_mm=clearance,
            )
        )
        previous_position = position
        previous_a = a_axis
        previous_b = b_axis
        previous_surface_normal = surface_normal
    return output
