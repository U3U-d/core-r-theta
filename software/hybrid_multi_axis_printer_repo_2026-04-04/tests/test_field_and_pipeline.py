import json
import shutil
from pathlib import Path

import trimesh

from hybrid_multi_axis_printer.config import PipelineConfig
from hybrid_multi_axis_printer.graph import compute_printability_field
from hybrid_multi_axis_printer.mesh import build_volume_mesh
from hybrid_multi_axis_printer.pipeline import HybridMultiAxisPipeline


def test_printability_field_reaches_top():
    mesh = trimesh.creation.box(extents=[10.0, 10.0, 10.0])
    mesh.apply_translation((0.0, 0.0, 5.0))
    config = PipelineConfig()
    config.volume.voxel_pitch_mm = 5.0
    volume = build_volume_mesh(mesh, config.volume)
    field = compute_printability_field(volume)

    assert field.phi_cells.min() == 0.0
    assert field.phi_cells.max() > 0.0


def test_pipeline_smoke():
    mesh = trimesh.creation.box(extents=[12.0, 12.0, 8.0])
    mesh.apply_translation((0.0, 0.0, 4.0))
    root = Path(__file__).resolve().parents[1]
    workspace = root / ".test-output"
    if workspace.exists():
        shutil.rmtree(workspace)
    workspace.mkdir(parents=True, exist_ok=True)
    stl_path = workspace / "box.stl"
    mesh.export(stl_path)

    config = PipelineConfig()
    config.volume.voxel_pitch_mm = 4.0
    config.slicer.engine = "synthetic"
    config.collision.enabled = False
    config.motion.segment_length_mm = 2.0
    config.deformation.lateral_warp_strength = 0.1

    artifacts = HybridMultiAxisPipeline(config).run(stl_path, workspace / "out")
    gcode_text = artifacts.multi_axis_gcode.read_text(encoding="utf-8")
    summary = json.loads(artifacts.summary_json.read_text(encoding="utf-8"))
    report_html = artifacts.visualization_html.read_text(encoding="utf-8")

    assert " A" in gcode_text
    assert " B" in gcode_text
    assert summary["cell_count"] > 0
    assert "Hybrid STL Process Report" in report_html
