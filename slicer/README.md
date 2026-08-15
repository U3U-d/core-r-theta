# Slicer

Two different "slicers" exist in this project — do not conflate them.

## 1. The multi-axis toolpath pipeline (the real slicer)

`software/hybrid_multi_axis_printer_repo_2026-04-04/` turns an STL into
`X/Y/Z/A/B/E/F` G-code via deformation + slicing + inverse mapping. That is
what generates the machine-specific toolpaths. Run it with:

```powershell
python -m pip install -e software/hybrid_multi_axis_printer_repo_2026-04-04[dev]
python -m hybrid_multi_axis_printer.cli examples/assets/pi_3mm.stl --output-dir example_output
```

Status: IMPLEMENTED in code, **NOT validated on hardware**.

## 2. Conventional slicer profile (for standard geometry)

A conventional slicer (OrcaSlicer/PrusaSlicer/Cura) can only slice the
**deformed** STL for normal 3-axis printing. Use `start-end-gcode.md` for the
machine profile. It is a DRAFT and pairs with the DRAFT `printer.cfg`.

## Start / end G-code

See `start-end-gcode.md`. It calls the `START_PRINT` / `END_PRINT` macros in
`firmware/klipper/macros.cfg`.

## Notes

- The pipeline emits `A` (bed) and `B` (tool) in degrees; conventional slicers
  do not emit rotary axes, so multi-axis output must come from the pipeline.
- `G93` inverse-time feedrate is used in Bird's RRF config; Klipper handles
  coordinated motion differently. Validate the feed model before trusting
  fast rotary moves.
