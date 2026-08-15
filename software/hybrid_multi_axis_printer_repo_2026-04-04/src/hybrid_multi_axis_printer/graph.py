from __future__ import annotations

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra

from .types import PrintabilityField, VolumeMesh


def _estimate_gradient(points: np.ndarray, values: np.ndarray, neighbors: list[np.ndarray]) -> np.ndarray:
    gradients = np.zeros((len(points), 3), dtype=np.float64)
    for index, neighbor_indices in enumerate(neighbors):
        if len(neighbor_indices) < 3:
            continue
        offsets = points[neighbor_indices] - points[index]
        deltas = values[neighbor_indices] - values[index]
        try:
            gradient, _, _, _ = np.linalg.lstsq(offsets, deltas, rcond=None)
        except np.linalg.LinAlgError:
            continue
        gradients[index] = gradient
    return gradients


def compute_printability_field(volume: VolumeMesh) -> PrintabilityField:
    rows: list[int] = []
    cols: list[int] = []
    data: list[float] = []
    for cell_index, neighbors in enumerate(volume.cell_neighbors):
        for neighbor in neighbors:
            if neighbor <= cell_index:
                continue
            weight = float(np.linalg.norm(volume.cell_centers[cell_index] - volume.cell_centers[neighbor]))
            rows.extend([cell_index, int(neighbor)])
            cols.extend([int(neighbor), cell_index])
            data.extend([weight, weight])

    n = len(volume.cell_centers)
    super_source = n
    bottom_indices = np.where(volume.bottom_mask)[0]
    for bottom in bottom_indices:
        rows.extend([super_source, int(bottom)])
        cols.extend([int(bottom), super_source])
        data.extend([0.0, 0.0])

    graph = sp.csr_matrix((data, (rows, cols)), shape=(n + 1, n + 1))
    distances, predecessors = dijkstra(graph, directed=False, indices=super_source, return_predecessors=True)
    phi_cells = np.asarray(distances[:-1], dtype=np.float64)
    predecessors = np.asarray(predecessors[:-1], dtype=np.int64)

    finite = np.isfinite(phi_cells)
    if not np.all(finite):
        max_finite = float(np.max(phi_cells[finite])) if np.any(finite) else 0.0
        phi_cells[~finite] = max_finite + np.abs(volume.cell_centers[~finite, 2] - np.min(volume.cell_centers[:, 2]))

    phi_vertices = np.zeros(len(volume.vertices), dtype=np.float64)
    for vertex_index, cell_indices in enumerate(volume.vertex_to_cells):
        if len(cell_indices) == 0:
            continue
        phi_vertices[vertex_index] = float(np.mean(phi_cells[cell_indices]))

    cell_gradients = _estimate_gradient(volume.cell_centers, phi_cells, volume.cell_neighbors)
    vertex_gradients = _estimate_gradient(volume.vertices, phi_vertices, volume.vertex_neighbors)
    return PrintabilityField(
        phi_cells=phi_cells,
        phi_vertices=phi_vertices,
        cell_gradients=cell_gradients,
        vertex_gradients=vertex_gradients,
        predecessors=predecessors,
    )
