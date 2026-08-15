# Firmware

**Decision (journal): Klipper**, with the belt differential as a custom
kinematics class.

## Where things live

- `klipper/printer.cfg` — full **DRAFT** config (NOT TESTED)
- `klipper/macros.cfg` — START_PRINT / END_PRINT / E_STOP / homing stub
- `klipper/core_r_theta_hybrid.py` — custom kinematics class (scaffold)
- `klipper/README.md` — install steps, driver-count issue, blocker list, safety

## Key derived values (journal — not hardware-validated)

| Axis | Value | Status |
|---|---|---|
| X/Y differential | 80 steps/mm (journal, 20T) **vs** 100 (16T) | unresolved |
| Z | 1600 (2 mm linear) **vs** 400 (TR8x8) | unresolved |
| Tool θ | ~8.89 steps/deg | documented |
| Bed | ~0.0375°/step @ 3:1 | reduction unresolved |

## Reference (third-party)

Bird's RepRapFirmware config (`config.g`, `to4axis.g`, `topolar.g`,
`homeall.g`) lives verbatim in
`../third_party/Core-R-Theta-4-Axis-Printer-Bird/reprap firmware config/`.
It is a **different board and firmware** (Fly E3 Pro V3, RRF 3.5) but is the
source of the `M669 K0` (4-axis) vs `M669 K7` (polar) mode math.

## Status

**DRAFT — NOT TESTED.** Do not flash. All pins are placeholders, homing is
unimplemented, and the open items in `../docs/kinematics.md` §12 must be
resolved first.
