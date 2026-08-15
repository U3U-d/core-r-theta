from __future__ import annotations

import argparse

from .config import PipelineConfig
from .pipeline import HybridMultiAxisPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Hybrid multi-axis STL to G-code pipeline.")
    parser.add_argument("input_stl", help="Input STL file.")
    parser.add_argument("--output-dir", default="output", help="Directory for generated artifacts.")
    parser.add_argument("--config", help="Optional JSON config file.")
    parser.add_argument("--sliced-gcode", help="Optional externally sliced G-code for the deformed STL.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    config = PipelineConfig.from_json(args.config) if args.config else PipelineConfig()
    pipeline = HybridMultiAxisPipeline(config)
    artifacts = pipeline.run(args.input_stl, args.output_dir, sliced_gcode=args.sliced_gcode)
    print(f"Deformed STL: {artifacts.deformed_stl}")
    print(f"Sliced G-code: {artifacts.sliced_gcode}")
    print(f"Hybrid G-code: {artifacts.multi_axis_gcode}")
    print(f"Summary JSON: {artifacts.summary_json}")
    print(f"Visualization HTML: {artifacts.visualization_html}")
