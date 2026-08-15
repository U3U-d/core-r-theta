from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
import trimesh

from .config import DeformationConfig
from .mesh import signed_tetra_volumes
from .types import DeformationStats, PrintabilityField, VolumeMesh


@dataclass
class _AffineCache:
    vertices: np.ndarray
    tetrahedra: np.ndarray
    origins: np.ndarray
    inverse_matrices: np.ndarray
    centroids: np.ndarray
    aabb_min: np.ndarray
    aabb_max: np.ndarray
    tree: cKDTree


def _build_vertex_laplacian(volume: VolumeMesh) -> sp.csr_matrix:
    rows: list[int] = []
    cols: list[int] = []
    data: list[float] = []
    for vertex_index, neighbors in enumerate(volume.vertex_neighbors):
        degree = len(neighbors)
        if degree == 0:
            rows.append(vertex_index)
            cols.append(vertex_index)
            data.append(1.0)
            continue
        rows.append(vertex_index)
        cols.append(vertex_index)
        data.append(float(degree))
        for neighbor in neighbors:
            rows.append(vertex_index)
            cols.append(int(neighbor))
            data.append(-1.0)
    n = len(volume.vertices)
    return sp.csr_matrix((data, (rows, cols)), shape=(n, n))


def _solve_coordinate(
    original: np.ndarray,
    target: np.ndarray,
    fixed_mask: np.ndarray,
    laplacian: sp.csr_matrix,
    anchor_weight: float,
    identity_weight: float,
    smoothness_weight: float,
    fixed_weight: float,
) -> np.ndarray:
    diagonal = np.full(len(original), anchor_weight + identity_weight, dtype=np.float64)
    diagonal[fixed_mask] += fixed_weight
    system = sp.diags(diagonal) + smoothness_weight * laplacian
    rhs = anchor_weight * target + identity_weight * original
    rhs[fixed_mask] += fixed_weight * original[fixed_mask]
    return np.asarray(spsolve(system.tocsr(), rhs), dtype=np.float64)


def _normalize_rows(values: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(values, axis=1, keepdims=True)
    return np.divide(values, norms, out=np.zeros_like(values), where=norms > 1e-12)


def _volume_ratio(original_vertices: np.ndarray, deformed_vertices: np.ndarray, tetrahedra: np.ndarray) -> float:
    original = np.abs(signed_tetra_volumes(original_vertices, tetrahedra))
    deformed = signed_tetra_volumes(deformed_vertices, tetrahedra)
    original = np.where(original < 1e-12, 1e-12, original)
    return float(np.min(deformed / original))


def _build_cache(vertices: np.ndarray, tetrahedra: np.ndarray) -> _AffineCache:
    origins = vertices[tetrahedra[:, 0]]
    inverse_matrices = np.zeros((len(tetrahedra), 3, 3), dtype=np.float64)
    aabb_min = np.min(vertices[tetrahedra], axis=1)
    aabb_max = np.max(vertices[tetrahedra], axis=1)
    centroids = vertices[tetrahedra].mean(axis=1)
    for index, tet in enumerate(tetrahedra):
        basis = np.column_stack(
            (
                vertices[tet[1]] - vertices[tet[0]],
                vertices[tet[2]] - vertices[tet[0]],
                vertices[tet[3]] - vertices[tet[0]],
            )
        )
        try:
            inverse_matrices[index] = np.linalg.inv(basis)
        except np.linalg.LinAlgError:
            inverse_matrices[index] = np.linalg.pinv(basis)
    return _AffineCache(
        vertices=vertices,
        tetrahedra=tetrahedra,
        origins=origins,
        inverse_matrices=inverse_matrices,
        centroids=centroids,
        aabb_min=aabb_min,
        aabb_max=aabb_max,
        tree=cKDTree(centroids),
    )


class DeformationField:
    def __init__(
        self,
        volume: VolumeMesh,
        original_vertices: np.ndarray,
        deformed_vertices: np.ndarray,
        stats: DeformationStats,
        search_candidates: int,
    ) -> None:
        self.volume = volume
        self.original_vertices = original_vertices
        self.deformed_vertices = deformed_vertices
        self.tetrahedra = volume.tetrahedra
        self.stats = stats
        self.search_candidates = search_candidates
        self._forward_cache = _build_cache(original_vertices, self.tetrahedra)
        self._inverse_cache = _build_cache(deformed_vertices, self.tetrahedra)

    def _locate(self, point: np.ndarray, cache: _AffineCache, tolerance: float = 1e-6) -> tuple[int, np.ndarray]:
        k = min(self.search_candidates, len(cache.centroids))
        _, candidate_indices = cache.tree.query(point, k=k)
        candidate_indices = np.atleast_1d(candidate_indices).astype(np.int64)
        best_score = -np.inf
        best_index = int(candidate_indices[0])
        best_bary = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float64)

        for candidate in candidate_indices:
            if np.any(point < cache.aabb_min[candidate] - tolerance) or np.any(point > cache.aabb_max[candidate] + tolerance):
                continue
            bary123 = cache.inverse_matrices[candidate] @ (point - cache.origins[candidate])
            bary = np.concatenate(([1.0 - np.sum(bary123)], bary123))
            score = float(np.min(bary))
            if score > best_score:
                best_score = score
                best_index = int(candidate)
                best_bary = bary
            if score >= -tolerance and np.max(bary) <= 1.0 + tolerance:
                break
        return best_index, best_bary

    def _map_points(self, points: np.ndarray, source: _AffineCache, target_vertices: np.ndarray) -> np.ndarray:
        mapped = np.zeros_like(points, dtype=np.float64)
        for index, point in enumerate(points):
            tet_index, bary = self._locate(point, source)
            tet_vertices = target_vertices[self.tetrahedra[tet_index]]
            mapped[index] = bary @ tet_vertices
        return mapped

    def forward_points(self, points: np.ndarray) -> np.ndarray:
        return self._map_points(points, self._forward_cache, self.deformed_vertices)

    def inverse_points(self, points: np.ndarray) -> np.ndarray:
        return self._map_points(points, self._inverse_cache, self.original_vertices)

    def deform_surface_mesh(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        deformed_vertices = self.forward_points(np.asarray(mesh.vertices, dtype=np.float64))
        return trimesh.Trimesh(vertices=deformed_vertices, faces=np.asarray(mesh.faces), process=False)


def generate_deformation_field(
    volume: VolumeMesh,
    field: PrintabilityField,
    config: DeformationConfig,
) -> DeformationField:
    vertices = volume.vertices.copy()
    laplacian = _build_vertex_laplacian(volume)
    z_min = float(np.min(vertices[:, 2]))
    z_extent = float(np.ptp(vertices[:, 2]))
    phi_max = float(np.max(field.phi_vertices)) if len(field.phi_vertices) else 1.0
    scale = config.phi_scale if config.phi_scale is not None else (z_extent / phi_max if phi_max > 1e-9 else 1.0)

    gradient_xy = field.vertex_gradients[:, :2]
    gradient_xy = _normalize_rows(np.column_stack((gradient_xy, np.zeros(len(gradient_xy)))))[:, :2]
    lateral_offset = -config.lateral_warp_strength * scale * gradient_xy

    target_vertices = vertices.copy()
    target_vertices[:, 0] += lateral_offset[:, 0]
    target_vertices[:, 1] += lateral_offset[:, 1]
    target_vertices[:, 2] = z_min + scale * field.phi_vertices

    bottom_vertex_mask = np.zeros(len(vertices), dtype=bool)
    bottom_vertices = np.unique(volume.tetrahedra[volume.bottom_mask].reshape(-1))
    bottom_vertex_mask[bottom_vertices] = True
    if not np.any(bottom_vertex_mask):
        bottom_vertex_mask = vertices[:, 2] <= z_min + 1e-6

    solved = np.column_stack(
        (
            _solve_coordinate(
                vertices[:, 0],
                target_vertices[:, 0],
                bottom_vertex_mask,
                laplacian,
                config.xy_anchor_weight,
                config.identity_weight,
                config.smoothness_weight,
                config.fixed_weight,
            ),
            _solve_coordinate(
                vertices[:, 1],
                target_vertices[:, 1],
                bottom_vertex_mask,
                laplacian,
                config.xy_anchor_weight,
                config.identity_weight,
                config.smoothness_weight,
                config.fixed_weight,
            ),
            _solve_coordinate(
                vertices[:, 2],
                target_vertices[:, 2],
                bottom_vertex_mask,
                laplacian,
                config.z_anchor_weight,
                config.identity_weight,
                config.smoothness_weight,
                config.fixed_weight,
            ),
        )
    )

    displacement = solved - vertices
    blend_alpha = 1.0
    min_ratio = _volume_ratio(vertices, solved, volume.tetrahedra)
    while min_ratio < config.min_volume_ratio and blend_alpha > 1e-3:
        blend_alpha *= 0.5
        solved = vertices + blend_alpha * displacement
        min_ratio = _volume_ratio(vertices, solved, volume.tetrahedra)

    stats = DeformationStats(
        blend_alpha=blend_alpha,
        min_signed_volume_ratio=min_ratio,
        max_displacement_mm=float(np.max(np.linalg.norm(solved - vertices, axis=1))),
    )
    return DeformationField(
        volume=volume,
        original_vertices=vertices,
        deformed_vertices=solved,
        stats=stats,
        search_candidates=20,
    )
