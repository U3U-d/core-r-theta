from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
import trimesh

from .config import SlicerConfig


class BaseSlicerAdapter:
    def __init__(self, config: SlicerConfig) -> None:
        self.config = config

    def slice(self, mesh: trimesh.Trimesh, mesh_path: str | Path, output_gcode: str | Path) -> Path:
        raise NotImplementedError


class SyntheticPlanarSlicer(BaseSlicerAdapter):
    def _extract_polylines(self, section: object) -> list[np.ndarray]:
        if hasattr(section, "discrete"):
            polylines = [np.asarray(poly, dtype=np.float64) for poly in section.discrete]
            if polylines and polylines[0].shape[1] == 3:
                return polylines
        planar, to_3d = section.to_planar()
        polylines = []
        for poly in planar.discrete:
            points_2d = np.asarray(poly, dtype=np.float64)
            points_3d = trimesh.transform_points(
                np.column_stack((points_2d, np.zeros(len(points_2d), dtype=np.float64))),
                to_3d,
            )
            polylines.append(points_3d)
        return polylines

    def slice(self, mesh: trimesh.Trimesh, mesh_path: str | Path, output_gcode: str | Path) -> Path:
        output_gcode = Path(output_gcode)
        z_min = float(np.min(mesh.vertices[:, 2]))
        z_max = float(np.max(mesh.vertices[:, 2]))
        layer_height = self.config.layer_height_mm
        layers = np.arange(z_min + layer_height, z_max + layer_height * 0.5, layer_height)
        filament_area = np.pi * (self.config.filament_diameter_mm * 0.5) ** 2
        line_area = self.config.extrusion_width_mm * self.config.layer_height_mm * self.config.flow_multiplier
        extrusion_per_mm = line_area / filament_area

        lines = [
            "; Synthetic slicer fallback",
            "G90",
            "M83",
            f"M104 S{self.config.nozzle_temp_c}",
            f"M140 S{self.config.bed_temp_c}",
            "G92 E0",
        ]

        for z in layers:
            section = mesh.section(plane_origin=[0.0, 0.0, float(z)], plane_normal=[0.0, 0.0, 1.0])
            if section is None:
                continue
            for polyline in self._extract_polylines(section):
                if len(polyline) < 2:
                    continue
                if np.linalg.norm(polyline[0] - polyline[-1]) > 1e-6:
                    polyline = np.vstack((polyline, polyline[0]))

                lines.append(f"G1 E{-self.config.retract_length_mm:.5f} F{self.config.retract_speed_mm_min:.1f}")
                start = polyline[0]
                lines.append(
                    f"G0 X{start[0]:.5f} Y{start[1]:.5f} Z{start[2]:.5f} F{self.config.travel_speed_mm_min:.1f}"
                )
                lines.append(f"G1 E{self.config.retract_length_mm:.5f} F{self.config.retract_speed_mm_min:.1f}")

                for p0, p1 in zip(polyline[:-1], polyline[1:]):
                    length = float(np.linalg.norm(p1 - p0))
                    if length < 1e-9:
                        continue
                    extrusion = extrusion_per_mm * length
                    lines.append(
                        f"G1 X{p1[0]:.5f} Y{p1[1]:.5f} Z{p1[2]:.5f} "
                        f"E{extrusion:.5f} F{self.config.print_speed_mm_min:.1f}"
                    )
        output_gcode.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return output_gcode


class CuraEngineAdapter(BaseSlicerAdapter):
    def slice(self, mesh: trimesh.Trimesh, mesh_path: str | Path, output_gcode: str | Path) -> Path:
        if not self.config.executable:
            raise ValueError("CuraEngine executable is required for the Cura adapter.")
        output_gcode = Path(output_gcode)
        command = [
            self.config.executable,
            "slice",
            "-l",
            str(mesh_path),
            "-o",
            str(output_gcode),
            "-s",
            f"layer_height={self.config.layer_height_mm}",
            "-s",
            f"speed_print={self.config.print_speed_mm_min / 60.0}",
            "-s",
            f"speed_travel={self.config.travel_speed_mm_min / 60.0}",
        ]
        if self.config.profile_path:
            command.extend(["-j", self.config.profile_path])
        command.extend(self.config.extra_args)
        subprocess.run(command, check=True)
        return output_gcode


class PrusaSlicerAdapter(BaseSlicerAdapter):
    def slice(self, mesh: trimesh.Trimesh, mesh_path: str | Path, output_gcode: str | Path) -> Path:
        if not self.config.executable:
            raise ValueError("PrusaSlicer executable is required for the Prusa adapter.")
        output_gcode = Path(output_gcode)
        command = [
            self.config.executable,
            "--export-gcode",
            str(mesh_path),
            "--output",
            str(output_gcode),
            "--layer-height",
            str(self.config.layer_height_mm),
            "--fill-density",
            "0%",
            "--perimeters",
            "1",
            "--travel-speed",
            str(self.config.travel_speed_mm_min / 60.0),
            "--perimeter-speed",
            str(self.config.print_speed_mm_min / 60.0),
        ]
        if self.config.profile_path:
            command.extend(["--load", self.config.profile_path])
        command.extend(self.config.extra_args)
        subprocess.run(command, check=True)
        return output_gcode


def make_slicer_adapter(config: SlicerConfig) -> BaseSlicerAdapter:
    engine = config.engine.lower()
    if engine == "cura":
        return CuraEngineAdapter(config)
    if engine == "prusaslicer":
        return PrusaSlicerAdapter(config)
    return SyntheticPlanarSlicer(config)
