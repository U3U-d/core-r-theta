# Slicer

There are two different slicers in this project and they are easy to mix up.

## 1. The multi axis pipeline, the real slicer

`software/hybrid_multi_axis_printer_repo_2026-04-04/` turns an STL into
X/Y/Z/A/B/E/F G-code through deformation, slicing, and inverse mapping. That
is what makes the machine specific toolpaths. Run it like this:

```powershell
python -m pip install -e software/hybrid_multi_axis_printer_repo_2026-04-04[dev]
python -m hybrid_multi_axis_printer.cli examples/assets/pi_3mm.stl --output-dir example_output
```

Status: the code is there, but it has not been validated on hardware.

## 2. A normal slicer profile

OrcaSlicer, PrusaSlicer, or Cura can only slice the deformed STL for plain 3
axis printing. Use `start-end-gcode.md` for the machine profile. It is a
draft and pairs with the draft `printer.cfg`.

## Notes

- The pipeline emits A for the bed and B for the tool in degrees. Normal
  slicers do not emit rotary axes, so multi axis output has to come from the
  pipeline.
- Bird's RRF config uses G93 inverse time feedrate. Klipper handles
  coordinated motion differently, so check the feed model before trusting
  fast rotary moves.
