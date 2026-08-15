from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray


ArrayF = NDArray[np.float64]
ArrayI = NDArray[np.int64]
ArrayB = NDArray[np.bool_]


@dataclass
class VolumeMesh:
    vertices: ArrayF
    tetrahedra: ArrayI
    cell_centers: ArrayF
    cell_volumes: ArrayF
    cell_neighbors: list[ArrayI]
    vertex_neighbors: list[ArrayI]
    vertex_to_cells: list[ArrayI]
    surface_faces: ArrayI
    surface_face_normals: ArrayF
    surface_face_centers: ArrayF
    cell_to_surface_faces: list[ArrayI]
    cell_surface_normals: ArrayF
    bottom_mask: ArrayB
    method: str


@dataclass
class PrintabilityField:
    phi_cells: ArrayF
    phi_vertices: ArrayF
    cell_gradients: ArrayF
    vertex_gradients: ArrayF
    predecessors: ArrayI


@dataclass
class DeformationStats:
    blend_alpha: float
    min_signed_volume_ratio: float
    max_displacement_mm: float


@dataclass
class LinearMove:
    command: str
    start: ArrayF
    end: ArrayF
    extrusion: float | None
    feed_mm_min: float
    raw_line: str = ""

    @property
    def length(self) -> float:
        return float(np.linalg.norm(self.end - self.start))

    @property
    def is_printing(self) -> bool:
        return self.extrusion is not None and self.extrusion > 0.0

    @property
    def is_retraction(self) -> bool:
        return self.extrusion is not None and self.extrusion < 0.0

    @property
    def is_travel(self) -> bool:
        return not self.is_printing


@dataclass
class MultiAxisMove:
    command: str
    x: float
    y: float
    z: float
    a: float
    b: float
    e: float | None
    feed_mm_min: float
    source_position: ArrayF | None = None
    deformed_position: ArrayF | None = None
    surface_normal: ArrayF | None = None
    clearance_mm: float | None = None


@dataclass
class PipelineArtifacts:
    deformed_stl: Path
    sliced_gcode: Path
    multi_axis_gcode: Path
    summary_json: Path
    visualization_html: Path
