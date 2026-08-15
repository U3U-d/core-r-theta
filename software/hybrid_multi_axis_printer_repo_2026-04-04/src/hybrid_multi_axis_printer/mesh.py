from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from itertools import product

import numpy as np
import trimesh
from scipy.spatial import Delaunay

from .config import VolumeConfig
from .types import ArrayF, ArrayI, VolumeMesh

_LOCAL_FACES = np.array(
    [
        [1, 2, 3],
        [0, 3, 2],
        [0, 1, 3],
        [0, 2, 1],
    ],
    dtype=np.int64,
)

_CUBE_TETS = np.array(
    [
        [0, 1, 3, 7],
        [0, 3, 2, 7],
        [0, 2, 6, 7],
        [0, 6, 4, 7],
        [0, 4, 5, 7],
        [0, 5, 1, 7],
    ],
    dtype=np.int64,
)


def load_mesh(path: str) -> trimesh.Trimesh:
    mesh = trimesh.load(path, force="mesh")
    if isinstance(mesh, trimesh.Scene):
        mesh = trimesh.util.concatenate(tuple(mesh.geometry.values()))
    mesh = mesh.copy()
    if hasattr(mesh, "remove_degenerate_faces"):
        mesh.remove_degenerate_faces()
    else:
        try:
            mesh.update_faces(mesh.nondegenerate_faces())
        except Exception:
            pass
    if hasattr(mesh, "remove_duplicate_faces"):
        mesh.remove_duplicate_faces()
    else:
        try:
            mesh.update_faces(mesh.unique_faces())
        except Exception:
            pass
    mesh.remove_unreferenced_vertices()
    bounds = mesh.bounds
    center_xy = 0.5 * (bounds[0, :2] + bounds[1, :2])
    z_min = bounds[0, 2]
    mesh.apply_translation((-center_xy[0], -center_xy[1], -z_min))
    if not mesh.is_watertight:
        try:
            trimesh.repair.fill_holes(mesh)
        except Exception:
            pass
    return mesh


def signed_tetra_volumes(vertices: ArrayF, tetrahedra: ArrayI) -> ArrayF:
    p0 = vertices[tetrahedra[:, 0]]
    p1 = vertices[tetrahedra[:, 1]]
    p2 = vertices[tetrahedra[:, 2]]
    p3 = vertices[tetrahedra[:, 3]]
    return np.einsum("ij,ij->i", np.cross(p1 - p0, p2 - p0), p3 - p0) / 6.0


def _orient_tetrahedra(vertices: ArrayF, tetrahedra: ArrayI) -> ArrayI:
    tetrahedra = tetrahedra.copy()
    negative = signed_tetra_volumes(vertices, tetrahedra) < 0.0
    if np.any(negative):
        tetrahedra[negative, 0], tetrahedra[negative, 1] = (
            tetrahedra[negative, 1].copy(),
            tetrahedra[negative, 0].copy(),
        )
    return tetrahedra


def build_volume_mesh(mesh: trimesh.Trimesh, config: VolumeConfig) -> VolumeMesh:
    if config.prefer_delaunay:
        try:
            return _finalize_volume(*_build_delaunay_volume(mesh, config), config=config, method="delaunay")
        except Exception:
            pass
    return _finalize_volume(*_build_voxel_tetra_volume(mesh, config), config=config, method="voxel_tets")


def _adaptive_pitch(mesh: trimesh.Trimesh, config: VolumeConfig) -> float:
    pitch = config.voxel_pitch_mm
    for _ in range(8):
        voxel = mesh.voxelized(pitch).fill()
        count = len(voxel.sparse_indices)
        if count * len(_CUBE_TETS) <= config.max_tetrahedra:
            return pitch
        pitch *= 1.25
    return pitch


def _build_voxel_tetra_volume(mesh: trimesh.Trimesh, config: VolumeConfig) -> tuple[ArrayF, ArrayI]:
    pitch = _adaptive_pitch(mesh, config)
    voxel = mesh.voxelized(pitch).fill()
    indices = np.asarray(voxel.sparse_indices, dtype=np.int64)
    if len(indices) == 0:
        raise ValueError("Voxelization produced no occupied cells.")

    centers = np.asarray(voxel.points, dtype=np.float64)
    pitch_vec = np.asarray(voxel.pitch, dtype=np.float64)
    if pitch_vec.ndim == 0:
        pitch_vec = np.repeat(pitch_vec, 3)
    origin = centers[0] - (indices[0].astype(np.float64) + 0.5) * pitch_vec

    vertex_lookup: dict[tuple[int, int, int], int] = {}
    vertices: list[list[float]] = []
    tetrahedra: list[list[int]] = []
    corner_offsets = np.array(list(product([0, 1], repeat=3)), dtype=np.int64)

    for cell in indices:
        cube_vertices: list[int] = []
        for offset in corner_offsets:
            key = tuple((cell + offset).tolist())
            if key not in vertex_lookup:
                coord = origin + np.asarray(key, dtype=np.float64) * pitch_vec
                vertex_lookup[key] = len(vertices)
                vertices.append(coord.tolist())
            cube_vertices.append(vertex_lookup[key])
        cube_vertices_arr = np.asarray(cube_vertices, dtype=np.int64)
        tetrahedra.extend(cube_vertices_arr[_CUBE_TETS].tolist())

    return np.asarray(vertices, dtype=np.float64), np.asarray(tetrahedra, dtype=np.int64)


def _build_delaunay_volume(mesh: trimesh.Trimesh, config: VolumeConfig) -> tuple[ArrayF, ArrayI]:
    pitch = _adaptive_pitch(mesh, config)
    bounds = mesh.bounds
    mins = bounds[0] + pitch * 0.5
    maxs = bounds[1] - pitch * 0.5
    axes = [np.arange(mins[i], maxs[i] + pitch * 0.5, pitch) for i in range(3)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
    inside = mesh.contains(grid)
    surface_points = mesh.sample(min(max(400, len(grid) // 8), 2000))
    points = np.unique(np.vstack((mesh.vertices, surface_points, grid[inside])), axis=0)
    simplices = Delaunay(points).simplices
    centroids = points[simplices].mean(axis=1)
    valid = mesh.contains(centroids)
    tetrahedra = simplices[valid]
    if len(tetrahedra) == 0:
        raise ValueError("Delaunay tetrahedralization produced no valid cells.")
    return points.astype(np.float64), tetrahedra.astype(np.int64)


def _finalize_volume(vertices: ArrayF, tetrahedra: ArrayI, config: VolumeConfig, method: str) -> VolumeMesh:
    tetrahedra = _orient_tetrahedra(vertices, tetrahedra)
    valid = np.abs(signed_tetra_volumes(vertices, tetrahedra)) > 1e-10
    tetrahedra = tetrahedra[valid]
    if len(tetrahedra) == 0:
        raise ValueError("No non-degenerate tetrahedra remain after cleanup.")

    num_cells = len(tetrahedra)
    cell_centers = vertices[tetrahedra].mean(axis=1)
    cell_volumes = np.abs(signed_tetra_volumes(vertices, tetrahedra))
    cell_neighbors: list[set[int]] = [set() for _ in range(num_cells)]
    cell_to_surface: list[list[int]] = [[] for _ in range(num_cells)]
    face_map: dict[tuple[int, int, int], list[tuple[int, np.ndarray]]] = defaultdict(list)

    for cell_index, tet in enumerate(tetrahedra):
        for face_local in _LOCAL_FACES:
            face = tet[face_local]
            face_map[tuple(sorted(face.tolist()))].append((cell_index, face))

    surface_faces: list[np.ndarray] = []
    surface_face_normals: list[np.ndarray] = []
    surface_face_centers: list[np.ndarray] = []

    for entries in face_map.values():
        if len(entries) == 2:
            a, b = entries[0][0], entries[1][0]
            cell_neighbors[a].add(b)
            cell_neighbors[b].add(a)
            continue
        cell_index, face = entries[0]
        points = vertices[face]
        center = points.mean(axis=0)
        normal = np.cross(points[1] - points[0], points[2] - points[0])
        if np.linalg.norm(normal) < 1e-12:
            continue
        normal = normal / np.linalg.norm(normal)
        if np.dot(normal, cell_centers[cell_index] - center) > 0.0:
            face = face[[0, 2, 1]]
            points = vertices[face]
            normal = np.cross(points[1] - points[0], points[2] - points[0])
            normal = normal / np.linalg.norm(normal)
        face_index = len(surface_faces)
        surface_faces.append(face)
        surface_face_normals.append(normal)
        surface_face_centers.append(center)
        cell_to_surface[cell_index].append(face_index)

    vertex_edges = []
    for tet in tetrahedra:
        vertex_edges.extend(
            [
                tuple(sorted((tet[0], tet[1]))),
                tuple(sorted((tet[0], tet[2]))),
                tuple(sorted((tet[0], tet[3]))),
                tuple(sorted((tet[1], tet[2]))),
                tuple(sorted((tet[1], tet[3]))),
                tuple(sorted((tet[2], tet[3]))),
            ]
        )
    unique_edges = np.asarray(sorted(set(vertex_edges)), dtype=np.int64)

    vertex_neighbors: list[list[int]] = [[] for _ in range(len(vertices))]
    for u, v in unique_edges:
        vertex_neighbors[u].append(int(v))
        vertex_neighbors[v].append(int(u))

    vertex_to_cells: list[list[int]] = [[] for _ in range(len(vertices))]
    for cell_index, tet in enumerate(tetrahedra):
        for vertex_index in tet:
            vertex_to_cells[int(vertex_index)].append(cell_index)

    cell_surface_normals = np.full((num_cells, 3), np.nan, dtype=np.float64)
    surface_face_normals_arr = np.asarray(surface_face_normals, dtype=np.float64)
    surface_face_centers_arr = np.asarray(surface_face_centers, dtype=np.float64)
    for cell_index, face_indices in enumerate(cell_to_surface):
        if not face_indices:
            continue
        normals = surface_face_normals_arr[face_indices]
        cell_surface_normals[cell_index] = normals[np.argmin(normals[:, 2])]

    z_min = float(np.min(vertices[:, 2]))
    bottom_mask = np.zeros(num_cells, dtype=bool)
    for cell_index, face_indices in enumerate(cell_to_surface):
        if not face_indices:
            continue
        centers = surface_face_centers_arr[face_indices]
        normals = surface_face_normals_arr[face_indices]
        is_bottom = np.any((centers[:, 2] <= z_min + config.bottom_tolerance_mm) & (normals[:, 2] < -0.25))
        bottom_mask[cell_index] = bool(is_bottom)

    if not np.any(bottom_mask):
        lowest = np.argmin(cell_centers[:, 2])
        bottom_mask[lowest] = True

    return VolumeMesh(
        vertices=vertices.astype(np.float64),
        tetrahedra=tetrahedra.astype(np.int64),
        cell_centers=cell_centers.astype(np.float64),
        cell_volumes=cell_volumes.astype(np.float64),
        cell_neighbors=[np.asarray(sorted(x), dtype=np.int64) for x in cell_neighbors],
        vertex_neighbors=[np.asarray(sorted(set(x)), dtype=np.int64) for x in vertex_neighbors],
        vertex_to_cells=[np.asarray(sorted(set(x)), dtype=np.int64) for x in vertex_to_cells],
        surface_faces=np.asarray(surface_faces, dtype=np.int64),
        surface_face_normals=surface_face_normals_arr,
        surface_face_centers=surface_face_centers_arr,
        cell_to_surface_faces=[np.asarray(x, dtype=np.int64) for x in cell_to_surface],
        cell_surface_normals=cell_surface_normals,
        bottom_mask=bottom_mask,
        method=method,
    )
