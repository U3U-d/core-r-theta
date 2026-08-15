# Architecture

## Pipeline Stages

1. `mesh.py`
   Loads and normalizes the STL, then builds a tetrahedral volumetric fallback from a voxelized interior.
2. `graph.py`
   Computes the shortest-path printability field from bed-connected cells.
3. `deformation.py`
   Builds a smooth deformation field so `phi` iso-surfaces behave like slicable layers.
4. `slicer.py`
   Sends the deformed mesh through either a synthetic fallback slicer or an external slicer adapter.
5. `toolpath.py`
   Inversely maps planar toolpaths back into original geometry and computes rotary orientation.
6. `motion.py`
   Smooths rotary motion and enforces feed limits with simple acceleration and jerk-aware heuristics.
7. `gcode.py`
   Emits executable `X Y Z A B E F` machine code.
8. `visualization.py`
   Produces a self-contained interactive HTML report showing the whole process.

## Design Priorities

- Precision over raw speed
- Numerical stability over aggressive deformation
- Clear intermediate artifacts over opaque optimization
- Modular components that can be replaced independently

## Key Interfaces

- `PipelineConfig`: central configuration object
- `HybridMultiAxisPipeline.run(...)`: end-to-end entry point
- `DeformationField.forward_points(...)` and `inverse_points(...)`: geometry map interface
- `HybridKinematics`: machine transform interface
