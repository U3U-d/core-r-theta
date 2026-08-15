# OrcaSlicer / PrusaSlicer machine profile (DRAFT)

Paste into a new machine profile. **DRAFT — NOT TESTED.** Pairs with
`firmware/klipper/printer.cfg` + `macros.cfg`.

## Machine settings

| Setting | Value | Note |
|---|---|---|
| G-code flavor | Klipper | |
| Bed shape | Rectangular 250 × 250 mm | build volume target |
| Z height | 250 mm | |
| Nozzle diameter | 0.4 mm | |
| Filament diameter | 1.75 mm | |

> The bed is actually round (220 mm). Set a 220 mm round bed if your slicer
> supports it; a 250 mm square is a conservative superset.

## Start G-code

```gcode
START_PRINT BED_TEMP=[bed_temperature_initial_layer_single] EXTRUDER_TEMP=[nozzle_temperature_initial_layer]
```

## End G-code

```gcode
END_PRINT
```

## Before-print / after-print macros

Keep the temperature handoff in the slicer placeholders so the macros stay
single-sourced. Do not hardcode temps in the macros.

## Safety

- Never slice-and-print until `printer.cfg` pins, steps/mm, and homing are
  validated dry (docs/kinematics.md §12 blockers).
- Multi-axis prints must come from the pipeline, not this profile.
