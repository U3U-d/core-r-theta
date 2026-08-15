from __future__ import annotations

from pathlib import Path

from hybrid_multi_axis_printer.config import PipelineConfig
from hybrid_multi_axis_printer.pipeline import HybridMultiAxisPipeline


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    sample_stl = root / "examples" / "assets" / "pi_3mm.stl"
    output_dir = root / "example_output"

    config = PipelineConfig()
    config.slicer.engine = "synthetic"
    config.collision.enabled = True
    config.volume.voxel_pitch_mm = 2.5
    config.motion.segment_length_mm = 1.0

    pipeline = HybridMultiAxisPipeline(config)
    artifacts = pipeline.run(sample_stl, output_dir)
    print("Artifacts:")
    print(f"  Deformed STL: {artifacts.deformed_stl}")
    print(f"  Sliced G-code: {artifacts.sliced_gcode}")
    print(f"  Multi-axis G-code: {artifacts.multi_axis_gcode}")
    print(f"  Summary JSON: {artifacts.summary_json}")
    print(f"  Visualization HTML: {artifacts.visualization_html}")


if __name__ == "__main__":
    main()
