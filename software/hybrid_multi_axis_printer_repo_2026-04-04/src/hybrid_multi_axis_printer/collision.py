from __future__ import annotations

import math

import numpy as np
from scipy.spatial import cKDTree
import trimesh

from .config import CollisionConfig


class CollisionChecker:
    def __init__(self, mesh: trimesh.Trimesh, config: CollisionConfig) -> None:
        self.mesh = mesh
        self.config = config
        self._vertex_tree = cKDTree(np.asarray(mesh.vertices, dtype=np.float64))
        self._proximity = None
        try:
            self._proximity = trimesh.proximity.ProximityQuery(mesh)
        except Exception:
            self._proximity = None

    def _radial_direction(self, position: np.ndarray) -> np.ndarray:
        radial = np.array([position[0], position[1], 0.0], dtype=np.float64)
        norm = np.linalg.norm(radial)
        if norm < 1e-9:
            return np.array([1.0, 0.0, 0.0], dtype=np.float64)
        return radial / norm

    def _body_axis(self, position: np.ndarray, b_angle: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
        radial = self._radial_direction(position)
        tangent = np.cross(up, radial)
        tangent_norm = np.linalg.norm(tangent)
        if tangent_norm < 1e-9:
            tangent = np.array([0.0, 1.0, 0.0], dtype=np.float64)
        else:
            tangent = tangent / tangent_norm
        body_axis = math.cos(b_angle) * up - math.sin(b_angle) * radial
        body_axis = body_axis / np.linalg.norm(body_axis)
        ring_axis = np.cross(body_axis, tangent)
        ring_axis = ring_axis / np.linalg.norm(ring_axis)
        return body_axis, tangent, ring_axis

    def _sample_nozzle(self, position: np.ndarray, b_angle: float) -> np.ndarray:
        body_axis, tangent, ring_axis = self._body_axis(position, b_angle)
        axial = np.linspace(
            self.config.tip_exclusion_mm,
            self.config.nozzle_length_mm,
            self.config.axial_samples,
        )
        angles = np.linspace(0.0, 2.0 * np.pi, self.config.angular_samples, endpoint=False)
        samples = []
        half_angle = math.radians(self.config.cone_half_angle_deg)
        for distance in axial:
            radius = self.config.nozzle_radius_mm + math.tan(half_angle) * distance
            axis_point = position + body_axis * distance
            samples.append(axis_point)
            for theta in angles:
                offset = radius * (math.cos(theta) * tangent + math.sin(theta) * ring_axis)
                samples.append(axis_point + offset)
        return np.asarray(samples, dtype=np.float64)

    def clearance(self, position: np.ndarray, b_angle: float) -> float:
        samples = self._sample_nozzle(position, b_angle)
        if self._proximity is not None:
            try:
                distances = np.abs(self._proximity.signed_distance(samples))
            except Exception:
                distances, _ = self._vertex_tree.query(samples)
        else:
            distances, _ = self._vertex_tree.query(samples)
        bed_clearance = np.min(samples[:, 2] - self.config.bed_z_mm)
        return float(min(np.min(distances), bed_clearance))

    def resolve_orientation(self, position: np.ndarray, desired_b: float, previous_b: float | None = None) -> tuple[float, float]:
        if not self.config.enabled:
            return desired_b, float("inf")

        window = math.radians(self.config.max_reorientation_deg)
        candidates = np.linspace(desired_b - window, desired_b + window, self.config.candidate_count)
        if previous_b is not None:
            candidates = np.unique(np.concatenate((candidates, [previous_b, desired_b, 0.0])))

        best_b = desired_b
        best_clearance = -float("inf")
        target_clearance = self.config.clearance_mm
        for candidate in candidates:
            clearance = self.clearance(position, float(candidate))
            if clearance >= target_clearance:
                return float(candidate), float(clearance)
            if clearance > best_clearance:
                best_b = float(candidate)
                best_clearance = float(clearance)
        return best_b, best_clearance
