# Firmware

Firmware is Klipper, with the belt differential done as a custom kinematics
class.

## Files

- `klipper/printer.cfg` is the full draft config. Not tested.
- `klipper/macros.cfg` has START_PRINT, END_PRINT, E_STOP, and a homing stub.
- `klipper/core_r_theta_hybrid.py` is the kinematics class.
- `klipper/README.md` has the install steps, the driver count problem, the
  blocker list, and the safety notes.

## Numbers from the journal, not hardware checked

| Axis | Value | Status |
|---|---|---|
| X/Y differential | 80 steps/mm from a 20T, or 100 from a 16T | unresolved |
| Z | 1600 for a 2 mm linear, or 400 for a TR8x8 | unresolved |
| Tool | about 8.89 steps per degree | documented |
| Bed | about 0.0375 degrees per step at 3:1 | reduction unresolved |

## Reference config

Bird's RepRapFirmware config lives in
`../third_party/Core-R-Theta-4-Axis-Printer-Bird/reprap firmware config/`. It
is a different board and firmware (Fly E3 Pro V3, RRF 3.5), but it is where
the M669 K0 4 axis and M669 K7 polar mode math comes from.

## Status

Draft, not tested. Do not flash it. Every pin is a placeholder, homing is not
implemented, and the open items in `../docs/kinematics.md` section 12 have to
be settled first.
