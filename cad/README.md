# CAD

This folder is the real CAD for the printer, exported on Aug 15, 2026. It is
70 STL files and nothing else. The source files (STEP / native Onshape or
Fusion parts) are not exported yet, so STLs are what we have for now.

Everything here is the current state of the design. These are not the old
iterations from before. The old assembly and part drafts were removed and
replaced with this export.

## What is in here

All 70 files are in `stl/`. They fall into two groups.

### Parts I designed

The printable / designed parts of the machine:

- `Round Bed Mount (1).stl` - the rotating bed platform mount
- `C Axis Main Body.stl`, `C Axis Middle Hub.stl`, `C Axis Top Hub.stl` -
  the printed hubs that drive the rotating bed (the C axis)
- `C Axis 405mm GT2 Belt.stl` - the belt loop that wraps the bed drive
- `X-B Back Case Plate.stl`, `X-B Front Case Plate.stl` - the two plates of
  the belt differential case
- `X-B Belt Pulleys Mount.stl`, `X-B Belt Pulleys Mount (1).stl` - pulley
  mounts inside the differential
- `X-B Idlers Front Mount.stl` - idler mount for the differential
- `X-B Belt Pulley Screw.stl` - the belt tension screw
- `X Axis Belt Idler.stl`, `X Axis Belt Idler Mount.stl`,
  `X Axis Toolhead Bracket.stl` - the X axis belt path and toolhead bracket
- `Toolhead Mount - H2S.stl` - the BIQU H2 toolhead mount
- `Z Stepper Mount.stl` - the Z motor mount
- `Electronics Case - Placeholder Bottom Electronics Case.stl`,
  `Electronics Case toplid.stl` - the electronics enclosure
- `Fan Bracket.stl` - part cooling fan bracket
- `Homing Big Micro Switch Probe Mount.stl`,
  `Homing Micro Switch Probe Mount.stl` - endstop / probe mounts
- `PSU Terminal Cover.stl`, `Placeholder PSU-2040 Base.stl` - power supply
  mounting and terminal cover
- `45mm x 5mm Shaft.stl`, `5.1x10x5mm Wheel Collar Locker Shaft.stl` - the
  toolhead shaft and collar
- `Coupler.stl` - shaft coupler
- `4020p2.stl`, `v.stl` - small bracket parts

### Off the shelf part models

These are vendor / bought part models used in the assembly. They are here so
the full assembly can be checked for fit, not because I designed them:

- `Toolhead Mount - H2S` is for a BIQU H2 V2S (matches the BOM)
- `FLY E3 Pro V3 (1).stl` - the control board
- `350W 24V PSU S-350-24 - S-350-24.stl` - the power supply
- `Nema 17 model.stl` (and copies 1 through 3) - stepper motors
- `MGN9 Z Rail 250mm.stl`, `MGN12 - 250mm.stl` - linear rails
- `MGN12H Carriage.stl` - rail carriages
- `40T GT2 Pulley.stl`, `AF Pulley 16T 5mm Bore.stl`, `GT2 Pulley.stl`,
  `Body, GT2 Idler Pulley, 16T W6 B3 Without T.stl` (with 5 copies) - pulleys
  and idlers
- `GT2 6mm loop belt.stl` - the belt model
- `MR85ZZ Outer Ring.stl` (with 5 copies) - the small bearings
- `Lead screws nut_T8.stl` - the T8 leadscrew nut
- `2040 v-slot frame 350mm.stl`, `V-Slot 2020.stl` - frame extrusion
- `220mm Heated Bed (1).stl` - the heated bed
- `Two Conductor Slip Ring v2 (1).stl` - the slip ring
- `5015 fan (1).stl` - part cooling fan
- `IEC socket AC-14-F16C.stl` - AC inlet
- `Micro Switch.stl`, `Switch - WK11-3Z.stl` - endstops and power switch
- `Heat Insert M3 Short 5x4.stl` - brass heat set inserts

## What this export settles

A few open questions from the earlier audit got answered by this export:

- The toolhead is the BIQU H2, not the Sovol SV06. The old assembly STEP had
  SV06 parts in it. This export has the H2S mount, which lines up with the BOM
  and the journal.
- The control board is the FLY E3 Pro V3. The BOM lists a SKR Mini E3 V3.0,
  but the CAD has the Fly board. This needs a decision before ordering, since
  the Fly board is the one with enough drivers for five steppers.
- The Z axis is a T8 leadscrew with a coupler and a separate stepper mount.
  The journal describes a NEMA 17 linear stepper with a 2 mm lead instead.
  These are not the same thing.
- The slip ring is now in the design. The earlier journal said it was left out
  because it was too risky. It is back in now.
- The power supply is the 350 W unit.

## Still open

- The C axis (bed) reduction ratio. The motor side is 16T and there is a 40T
  pulley in the export, but the bed is driven by the printed `C Axis` hubs.
  The tooth count on those hubs is not in the filename, so the 3:1 versus
  84:16 question from the journal is still not settled from these files alone.
- No STEP exports yet. If anyone wants to remix the printed parts they need
  the source files, which are still in Onshape / Fusion and not in this repo.

See `CONSOLIDATION-REPORT.md` at the repo root for the full list of open
questions.
