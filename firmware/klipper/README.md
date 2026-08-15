# Klipper firmware — DRAFT

> **NOT TESTED. DO NOT FLASH OR POWER ON WITH THESE FILES.**
> They are a *starting point* assembled from your journal, `bom/bom.csv`,
> the assembly STEP metadata, and the pipeline's Klipper scaffold. Several
> values are placeholders and several contradict other sources.

## Files

| File | Purpose |
|---|---|
| `printer.cfg` | Main config: MCU, kinematics, 5 steppers, extruder, heaters, fans |
| `macros.cfg` | START_PRINT / END_PRINT / E_STOP / homing stub |
| `core_r_theta_hybrid.py` | Custom kinematics class (copy of the pipeline's scaffold) |

## Install (when you have a board + wiring)

1. Copy `core_r_theta_hybrid.py` into Klipper's
   `klippy/kinematics/` directory on the host.
2. Flash the host board (choice below) and fix `[mcu] serial`.
3. Replace every `PLACEHOLDER` pin with your real wiring.
4. Resolve the blockers below, then bench-test motors with the
   power supply current-limited.

## Blocker list — resolve before power

1. **Driver count.** The machine needs **5 steppers** (2 differential + Z +
   bed + extruder). Bird's config maps drivers 0–4 (5 slots). The SKR Mini
   E3 V3.0 in the BOM is a 4-driver board and **cannot** drive all 5 as-is;
   the Fly E3 Pro V3 in the assembly matches a 5-axis map. Pick a board with
   ≥5 drivers.
2. **Steps/mm (X/Y):** 16T GT2 → 100 steps/mm (assembly/BOM/Bird). The journal
   derives 80 steps/mm from a 20T pulley. Confirm the real pulley.
3. **Z mechanism:** TR8x8 (8 mm lead → 400 steps/mm) per the assembly vs
   2 mm linear stepper (1600 steps/mm) per the journal.
4. **Rotary steps:** bed `a_steps_per_rad` (3:1 → ~1528/rad) and tool
   `b_steps_per_rad` (~509/rad) are derived from the journal; the pipeline
   scaffold used 712/rad placeholders. See `docs/kinematics.md` §6–8.
5. **Toolhead / board:** SV06 vs BIQU H2 V2S; Fly E3 Pro V3 vs SKR Mini E3.
6. **Homing:** the kinematics class's `home()` raises `NotImplementedError`.
   Homing must be implemented (sensorless for the differential and tool, probe
   for Z, `G92 A0` for the continuous bed) before `G28` works.
7. **Axis letters:** X/Y/Z + A(bed)/B(tool) here vs `C`/`B` in Bird's config.
   Settle in `docs/kinematics.md` §3.

## Safety

- Never run generated or hand-written G-code on hardware until the config is
  validated dry (motors only, no heaters, no filament).
- Wire a physical emergency cut-off (the journal calls for a power-cut button).
- Validate limits in software AND mechanical endstops before homing.
- Treat the rotary axes as dangerous: the tool tilts and the bed spins.
