# Hybrid Multi-Axis Printer Pipeline

This project turns an STL into executable `X/Y/Z/A/B/E/F` G-code for a hybrid Core-R-Theta style printer:

- `X/Y`: differential belt carriage
- `Z`: leadscrew axis
- `A`: rotating bed
- `B`: rotating toolhead tilt

The implementation follows the deformation-based slicing idea from S4, but packages it as a modular Python pipeline that also covers multi-axis inverse mapping, motion planning, collision heuristics, and firmware-side kinematics math.

## What It Does

1. Loads an STL mesh with `trimesh`
2. Builds a volumetric tetrahedral representation from a voxelized interior fallback
3. Solves a shortest-path printability field `phi`
4. Generates a smooth deformation field that flattens `phi` iso-surfaces into printable layers
5. Exports a deformed STL for conventional slicing
6. Slices with:
   - a built-in synthetic planar slicer, or
   - CuraEngine / PrusaSlicer adapters
7. Inversely maps the planar toolpath back to the original geometry
8. Computes `A` bed rotation and `B` tool tilt
9. Applies motion smoothing and constraint-aware feed planning
10. Emits multi-axis G-code, a self-contained interactive HTML visualization report, and Klipper integration assets

## Project Layout

- `src/hybrid_multi_axis_printer/mesh.py`: volumetric representation and topology
- `src/hybrid_multi_axis_printer/graph.py`: geodesic printability field
- `src/hybrid_multi_axis_printer/deformation.py`: smooth forward/inverse deformation map
- `src/hybrid_multi_axis_printer/slicer.py`: slicer adapters and synthetic fallback
- `src/hybrid_multi_axis_printer/toolpath.py`: inverse deformation and orientation recovery
- `src/hybrid_multi_axis_printer/motion.py`: feed planning and rotary smoothing
- `src/hybrid_multi_axis_printer/kinematics.py`: forward/inverse motor math
- `src/hybrid_multi_axis_printer/visualization.py`: interactive HTML report generation
- `klipper/`: firmware-facing integration scaffold and sample config
- `docs/mathematical_derivations.md`: derivations and assumptions
- `docs/ARCHITECTURE.md`: system structure and module boundaries
- `examples/run_sample_pipeline.py`: sample STL to G-code run

## Repository Resources

- `CONTRIBUTING.md`: contribution workflow
- `CODE_OF_CONDUCT.md`: community expectations
- `SECURITY.md`: security reporting guidance
- `.github/workflows/ci.yml`: GitHub Actions test pipeline
- `.github/ISSUE_TEMPLATE/`: issue templates for bugs and features
- `scripts/publish_checklist.md`: final publish steps for creating the remote repository

## Engineering Assumptions

- World frame uses `+Z` as the bed normal.
- `A` rotates the part about `+Z`.
- `B` tilts the tool in the radial plane, about the local tangential axis.
- The default volumetric backend is a voxel-derived tetrahedral mesh because it is stable and dependency-light.
- The default slicer is a synthetic perimeter slicer for offline validation. For production, point the config at CuraEngine or PrusaSlicer.
- Klipper APIs vary by branch; the provided wrapper is a grounded scaffold that preserves the machine math and the config surface, but may need minor API alignment inside a live Klipper checkout.

## Quick Start

```powershell
cd C:\Users\ahmme\.vscode\hybrid_multi_axis_printer
C:\Users\ahmme\.vscode\.venv\Scripts\python.exe -m pip install -e .[dev]
C:\Users\ahmme\.vscode\.venv\Scripts\python.exe -m hybrid_multi_axis_printer.cli `
  "C:\Users\ahmme\.vscode\hybrid_multi_axis_printer\examples\assets\pi_3mm.stl" `
  --output-dir "C:\Users\ahmme\.vscode\hybrid_multi_axis_printer\example_output"
```

## Example Output Shape

The emitted machine program uses logical hybrid axes:

```gcode
G1 X18.22451 Y-2.30742 Z4.18033 A-7.22011 B11.54090 E0.02140 F1080.00
G1 X18.39762 Y-1.92284 Z4.23177 A-5.97230 B12.11882 E0.02110 F1125.33
G0 X20.00000 Y0.00000 Z6.00000 A0.00000 B4.00000 F3600.00
```

`A` and `B` are emitted in degrees, while the internal math is performed in radians.

Each pipeline run also emits `pipeline_visualization.html`, a self-contained Plotly report that visualizes:

- the normalized input STL on the bed
- the tetrahedral printability field and sampled gradients
- original vs deformed geometry with displacement vectors
- deformed planar slicing path vs recovered hybrid toolpath
- `A/B` rotary histories, clearance, feedrate, and risk hotspots

## Current Limitations

- The synthetic slicer generates perimeter-only paths. Use an external slicer for richer infill/support policies.
- Collision checking is conservative and heuristic. It samples the nozzle cone against the full part mesh, not the exact partial print state.
- The Klipper wrapper is intentionally explicit about its assumptions instead of pretending to be a drop-in for every branch.
