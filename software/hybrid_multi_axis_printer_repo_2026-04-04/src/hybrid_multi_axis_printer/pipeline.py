from __future__ import annotations

import json
from pathlib import Path

from .collision import CollisionChecker
from .config import PipelineConfig
from .deformation import generate_deformation_field
from .gcode import parse_gcode_file, write_multi_axis_gcode
from .graph import compute_printability_field
from .mesh import build_volume_mesh, load_mesh
from .motion import plan_motion
from .optimizer import summarize_failure_risks
from .slicer import make_slicer_adapter
from .toolpath import inverse_transform_toolpath
from .types import PipelineArtifacts
from .visualization import generate_pipeline_report


class HybridMultiAxisPipeline:
    def __init__(self, config: PipelineConfig | None = None) -> None:
        self.config = config or PipelineConfig()

    def run(
        self,
        input_stl: str | Path,
        output_dir: str | Path,
        sliced_gcode: str | Path | None = None,
    ) -> PipelineArtifacts:
        input_stl = Path(input_stl)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        mesh = load_mesh(str(input_stl))
        volume = build_volume_mesh(mesh, self.config.volume)
        field = compute_printability_field(volume)
        deformation = generate_deformation_field(volume, field, self.config.deformation)

        deformed_mesh = deformation.deform_surface_mesh(mesh)
        deformed_stl = output_dir / f"{input_stl.stem}_deformed.stl"
        deformed_mesh.export(deformed_stl)

        slicer_gcode_path = Path(sliced_gcode) if sliced_gcode else output_dir / f"{input_stl.stem}_deformed.gcode"
        if sliced_gcode is None:
            slicer = make_slicer_adapter(self.config.slicer)
            slicer.slice(deformed_mesh, deformed_stl, slicer_gcode_path)

        deformed_moves = parse_gcode_file(slicer_gcode_path)
        collision_checker = CollisionChecker(mesh, self.config.collision) if self.config.collision.enabled else None
        hybrid_moves = inverse_transform_toolpath(
            deformed_moves,
            deformation,
            mesh,
            self.config.orientation,
            self.config.motion,
            collision_checker,
        )
        planned_moves = plan_motion(hybrid_moves, self.config.motion)

        multi_axis_gcode = output_dir / f"{input_stl.stem}_hybrid_multi_axis.gcode"
        write_multi_axis_gcode(
            multi_axis_gcode,
            planned_moves,
            nozzle_temp_c=self.config.slicer.nozzle_temp_c,
            bed_temp_c=self.config.slicer.bed_temp_c,
        )

        summary = summarize_failure_risks(volume, deformation.stats, planned_moves, self.config.collision.clearance_mm)
        summary.update(
            {
                "input_stl": str(input_stl),
                "deformed_stl": str(deformed_stl),
                "sliced_gcode": str(slicer_gcode_path),
                "multi_axis_gcode": str(multi_axis_gcode),
                "volume_method": volume.method,
                "cell_count": int(len(volume.tetrahedra)),
                "surface_face_count": int(len(volume.surface_faces)),
                "printability_distance_max": float(field.phi_cells.max()),
            }
        )
        visualization_html = output_dir / "pipeline_visualization.html"
        generate_pipeline_report(
            output_path=visualization_html,
            original_mesh=mesh,
            volume=volume,
            field=field,
            deformation=deformation,
            deformed_mesh=deformed_mesh,
            deformed_moves=deformed_moves,
            hybrid_moves=planned_moves,
            summary=summary,
            title=f"{input_stl.stem} Hybrid STL Process Report",
        )
        summary["visualization_html"] = str(visualization_html)
        summary_json = output_dir / "pipeline_summary.json"
        summary_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")

        return PipelineArtifacts(
            deformed_stl=deformed_stl,
            sliced_gcode=slicer_gcode_path,
            multi_axis_gcode=multi_axis_gcode,
            summary_json=summary_json,
            visualization_html=visualization_html,
        )
