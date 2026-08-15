# Klipper firmware, draft

These files are a starting point only. They came from my journal, the BOM,
the assembly STEP metadata, and the pipeline's Klipper scaffold. Several
values are placeholders and a few contradict other sources. Do not flash this
and do not power anything on with it.

## Files

| File | What it is |
|---|---|
| `printer.cfg` | MCU, kinematics, five steppers, extruder, heaters, fans |
| `macros.cfg` | START_PRINT, END_PRINT, E_STOP, homing stub |
| `core_r_theta_hybrid.py` | The custom kinematics class, copied from the pipeline |

## How to install it later

1. Copy `core_r_theta_hybrid.py` into Klipper's `klippy/kinematics/` folder on
   the host.
2. Flash the board and fix the `[mcu] serial` line.
3. Replace every `PLACEHOLDER` pin with the real wiring.
4. Clear the blockers below, then bench test the motors with the power supply
   current limited.

## Blockers before power

1. Driver count. The machine needs five steppers: two for the differential,
   Z, bed, and extruder. Bird's config maps drivers 0 through 4. The SKR Mini
   E3 V3.0 in the BOM is a four driver board and cannot run all five. The Fly
   E3 Pro V3 in the assembly matches a five axis map. Pick a board with five
   or more drivers.
2. X/Y steps per mm. 16T GT2 is 100 steps/mm and matches the assembly, BOM,
   and Bird. The journal works out 80 steps/mm from a 20T pulley. Confirm the
   real pulley.
3. Z mechanism. TR8x8 at 8 mm lead is 400 steps/mm in the assembly. The
   journal says a 2 mm linear stepper at 1600 steps/mm.
4. Rotary steps. Bed at 3:1 is about 1528 steps per radian. Tool at 3200
   steps per rev is about 509 steps per radian. The pipeline scaffold used
   712 for both as placeholders. See docs/kinematics.md sections 6 to 8.
5. Toolhead and board. SV06 vs BIQU H2 V2S, and Fly E3 Pro V3 vs SKR Mini E3.
6. Homing. The kinematics class raises NotImplementedError in home(). Homing
   has to be written before G28 works: sensorless for the differential and
   tool, probe for Z, and G92 A0 for the continuous bed.
7. Axis letters. X/Y/Z plus A bed and B tool here, vs C bed and B tool in
   Bird's config. Settle in docs/kinematics.md section 3.

## Safety

- Do not run any generated G-code on hardware until the config passes a dry
  test with motors only, no heaters, no filament.
- Wire a physical emergency cutoff. The journal calls for a power cut button.
- Check software limits and mechanical endstops before homing.
- Treat the rotary axes as dangerous. The tool tilts and the bed spins.
