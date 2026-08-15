# Journal supplement — BOM, failure analysis, and numbered entries

> Saved from your second paste on 2026-08-15 ("this also has my bom").
> This complements `journal-stasis-export.md`. It captures the parts of the
> journal that were not in the first export: the entry numbering, the
> failure-analysis table, the final BOM table, and a pulley-ratio caption.

## Entry numbering (this export)

1. Design Stage Session
2. Concept Lock-In & Expanding the Design Scope
3. Design Stage Session — Journal Entry 3 (component selection)
4. Polar bed design and optimization
5. Z-Axis — Perfect on the first go!?
6. Development of a Belt Differential System
7. Finalizing the Full Assembly (Last Stretch)
8. Design Validation & Failure Analysis (Pre-Prototype Testing)
9. Firmware Initialization & Goal Setting
10. BOM Optimization and Final Approval (Rewritten)

(The firmware implementation, θ-axis, and BOM-selection entries from the first
export are not re-numbered here; the two exports overlap but are not identical.)

## Pulley-ratio note (Journal #4, polar axis)

Image caption in this export: **"84:16t gear ratio"**.

The entry text says the polar axis uses a **3:1** belt reduction
(~0.0375°/step). 84:16 = 5.25:1, which does not equal 3:1 — a consistency
issue to resolve from the CAD before documenting the polar reduction
definitively in `docs/kinematics.md`.

## Failure analysis table (Journal #8)

| Component | Risk | Cause | Mitigation |
|---|---|---|---|
| Polar axis | Wobble / misalignment | Bearing or pulley inaccuracy | Add support bearing, improve tolerances |
| Belt differential | Uneven motion | Inconsistent belt tension | Add tensioners, improve symmetry |
| Toolhead rotation | Cable twisting | No continuous electrical path | Implement slip ring |

## Final BOM table (verbatim, 29 rows)

The canonical `../bom/bom.csv` is built from this table.

| # | Component Name | Purpose | Amount | Total Cost | Distributor |
|---|---|---|---|---|---|
| 1 | BIQU H2 V2S Extruder | Light-weight direct-drive extruder | 1 | $60.27 | BIQU |
| 2 | Volcano Airbrush Nozzle | Improve angled printing capability | 1 | $10.62 | Triangle Lab |
| 3 | MZE DLC V6 Melt Zone Extruder | Longer melt zone for angled printing | 1 | $9.76 | Triangle Lab |
| 4 | Nema 17 | All axes except Z | 3 | $62.15 | Amazon |
| 5 | Nema 17 | X axis | 1 | $18.73 | Amazon |
| 6 | 24V 350W PSU | Power | 1 | $68.99 | Amazon |
| 7 | Aquarium pump | Compressed-air cooling | 1 | $6.66 | AliExpress |
| 8 | SKR Mini E3 V3.0 | Control board | 1 | $26.84 | AliExpress |
| 9 | 2040 extrusion 1000mm | Frame | 1 | $18.78 | Spool3d |
| 10 | 2020 extrusion 1000mm | Frame | 1 | $10.84 | Spool3d |
| 11 | Aluminum 2020 corner bracket | Connect extrusions | 10 | $14.45 | Spool3d |
| 12 | GT2-410 timing belt | Main belt differential | 1 | $1.14 | AliExpress |
| 13 | GT2-760 timing belt | Polar axis (bed) | 1 | $1.14 | AliExpress |
| 14 | GT2-16T pulley | Belt differential | 2 | free | AliExpress |
| 15 | GT2-16T toothed idler | Belt differential | 2 | $1.14 | AliExpress |
| 16 | GT2-16T smooth idler | Belt differential | 4 | $1.14 | AliExpress |
| 17 | GT2-40T pulley | Connected to nozzle (tool rotation) | 1 | $2.98 | AliExpress |
| 18 | 2020 T-nuts | Frame assembly | 3 | $1.77 | AliExpress |
| 19 | MGN9 250mm rail | Y axis | 1 | $1.14 | AliExpress |
| 20 | MGN12 250mm rail | Z axis | 2 | $1.14 | AliExpress |
| 21 | MGN9C block | Y axis carriage | 2 | comes with rail | AliExpress |
| 22 | MGN12 block | Z axis carriage | 2 | comes with rail | AliExpress |
| 23 | M4 screw kit | Larger fasteners | 1 | $6.66 | AliExpress |
| 24 | M3 screw kit | Smaller fasteners | 1 | $6.66 | AliExpress |
| 25 | M3 square nut | Screws to extrusions | 50 | $2.46 | AliExpress |
| 26 | MR85ZZ (5x8x2.5) | Belt differential bearings | 4 | $4.75 | AliExpress |
| 27 | 6810ZZ | Polar axis bearings | 2 | $6.10 | AliExpress |
| 28 | 5mm rod | Support pin for theta axis | 1 | $3.21 | AliExpress |
| 29 | 5mm flange | Endstop for 5mm pin | 1 | $1.21 | AliExpress |
