# OrcaSlicer / PrusaSlicer machine profile, draft

Paste this into a new machine profile. Draft only, not tested. Pairs with
`firmware/klipper/printer.cfg` and `macros.cfg`.

## Machine settings

| Setting | Value | Note |
|---|---|---|
| G-code flavor | Klipper | |
| Bed shape | Rectangular 250 x 250 mm | build volume target |
| Z height | 250 mm | |
| Nozzle diameter | 0.4 mm | |
| Filament diameter | 1.75 mm | |

The real bed is round at 220 mm. Use a round bed in the slicer if it supports
one. A 250 mm square is a safe overestimate.

## Start G-code

```gcode
START_PRINT BED_TEMP=[bed_temperature_initial_layer_single] EXTRUDER_TEMP=[nozzle_temperature_initial_layer]
```

## End G-code

```gcode
END_PRINT
```

Keep the temperatures in the slicer placeholders so the macros stay the
single source. Do not hardcode temps in the macros.

## Safety

- Do not slice and print until the printer.cfg pins, steps per mm, and homing
  pass a dry test. See docs/kinematics.md section 12.
- Multi axis prints come from the pipeline, not this profile.
