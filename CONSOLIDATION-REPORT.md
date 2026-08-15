# Consolidation report, August 2026

This file explains how I turned my messy Downloads folder into this repo.
Nothing in Downloads was deleted or changed. The repo was built from copies.
It lives at `~/Downloads/.freebuff/core-r-theta/`.

## What was copied where

| Source in Downloads | Where it went |
|---|---|
| `github repo/Core-R-Theta-4-Axis-Printer-main (2).zip` | `third_party/Core-R-Theta-4-Axis-Printer-Bird/`, extracted as is |
| `.freebuff/heated-bed-pcb/` | `electronics/heated-bed-pcb/` |
| `hybrid_multi_axis_printer_repo_2026-04-04/` | `software/` (cleaned of pycache and egg-info) |
| `JOURNAL.md`, `Fallout_Compatible_Journal.md` | `research/journal/` |
| `github repo/Project_ 4 Axis 3D Printer.pdf` | `research/journal/` |
| Six BOM CSVs | `bom/raw/` |
| Printer CAD (step and stl) | `cad/step/`, `cad/stl/`, `cad/_archive/`, `cad/_unfiled/` |
| Nine vendor part STEP files | `cad/step/vendor-parts/` |

## How the CAD was deduped

I kept the newest version of each part by file date. Older copies went to
`cad/_archive/` so nothing is lost. The full list of which version won is in
the table below.

| Part | Kept | Archived copies |
|---|---|---|
| Assembly | `Core R Theta Assembly.step` | `Core R Theta Assembly.txt.step` |
| Chassis | `Chassis (6).step`, `Chassis pulley.stl` | `Chassis.step`, `Chassis (1..5).step`, `Chassisgoy.step` |
| Mk2 V9 | `Mk2 V9 (2).step`, `Mk2 V9 - Part 10.*`, `Mk2 V9.stl` | `Mk2 V9.step`, `Mk2 V9 (1).step`, `Print 6 of these intotal.step` |
| Master | `Master (2).step` | `Master.step`, `Master - outer.step`, `Master (1).step` |
| 20T HTD3 | `20T HTD3 Pulley (1) (2).stl` | `(1).stl`, `(1) (1).stl` |
| 22T GT2 | `22T GT2 Pulley (1) (1).stl` | `(1).stl` |
| 56T GT2 | `56T GT2 Pulley (1) (1).stl` + `.step` | `(1).stl` |
| 60T GT2 | `60T GT2 Pulley (1) (4).stl` | `(1).stl`, `(1)(1)`, `(1)(2)`, `(1)(3)` |
| DeadAxleHub 48T | `48T GT2 Pulley (1).stl` | `48T GT2 Pulley.stl` |
| DeadAxleHub 92T | `92T HTD3 Pulley (2).stl` | `.stl`, `(1).stl` |
| Assembly 1 | `Assembly 1.step`, `Assembly 1 (1).stl` | `Assembly 1.stl` |

## Parts I still need to sort out

These are in `cad/_unfiled/`. I could not tell if they belong to the printer
or to another project (Dingo quadruped, mecanum intake, gearbox, InMoov hand).

- `C - 32mm Hub Mount Gear (GB).step`, probably the gearbox project
- `full assy.step` and `full assy.stl`, an early generic assembly
- `motor hub.stl`
- `60T GT2 Pulley (3).stl`, different geometry from the other 60T files
- `Servo Horn rex - Part 2.stl`, `roller.stl`, `Servo-PulleyV2.stl`,
  `servo-pulleyX5*.stl`
- `Part Studio 1.step` and `Part Studio 1 (1).step`

## Left out on purpose

- Other projects: Dingo quadruped, InMoov hand, mecanum intake, SPIRAL, Mold,
  wrist and finger parts, benchy, and the 3mf slice files.
- `gearbox/` and its `gearbox_bom.csv` are a separate cycloidal gearbox side
  project.
- `generated_bom.csv` is in `bom/raw/` but it is a Voron 2.4 BOM, not this
  printer. It should be dropped in the next BOM cleanup.
- The large Onshape `.goo` exports.

## Big files and git

- `cad/stl/Core R Theta Assembly Copy 1 Copy 1.stl` is 434 MB and is
  git-ignored. GitHub's hard limit is 100 MB per file.
- `cad/stl/Mk2 V9.stl` is about 53 MB and `wheel-assembly - Wheel Base - 8mm
  rex L v8_1.stl` is about 46 MB. Both are in the repo but over the 50 MB
  warning line. They should go to a GitHub Release or Git LFS.

## Facts the journal settled

- Firmware is Klipper on a SKR Mini E3 V3.0. The "Marlin" line in one BOM
  entry is outdated.
- The 4th axis is the rotating toolhead (theta), driven through the belt
  differential. The polar bed is a separate stepper with a 3:1 reduction.
- Belt differential math: X = (A + B) / 2, Y = (A - B) / 2, with two motors.
- Step values from the journal: X/Y 80 steps/mm, Z 1600 steps/mm, tool about
  8.89 steps/deg.
- Build volume 250x250x250 mm, budget US$300.
- Design lineage: Joshua Bird, then @Bolado's Onshape remix, then this
  project. Onshape links are in `third_party/README.md`.

Still open: the exact axis letters for bed (A or C) and tool (B or theta).

## Contradictions found in the CAD

Reading `cad/step/Core R Theta Assembly.step` against the journal turned up
three conflicts.

1. Toolhead. The assembly is built around a Sovol SV06 extruder plus a H2S
   mount. The journal and BOM say BIQU H2 V2S.
2. Controller. The assembly has a Fly E3 Pro V3. The journal and BOM say SKR
   Mini E3 V3.0.
3. Z axis. The assembly uses a TR8x8 300 mm leadscrew plus coupler (400
   steps/mm). The journal describes a NEMA 17 linear stepper with a 2 mm lead
   (1600 steps/mm).

The polar bed reduction is also still unresolved. The journal says 3:1, an
image caption says 84:16t, and the assembly has a 40T plus a 16T pulley. Full
details are in `docs/kinematics.md`.

## Still to do

1. Canonical `bom/bom.csv` is done. Track parts through ordered, received,
   and actual as they arrive.
2. Write the real Klipper config once the axis letters and the four open
   items in `docs/kinematics.md` are settled.
3. Write the full README, LICENSE, CONTRIBUTING, and the rest of `docs/`.
4. Run the pipeline tests and record what it actually produces.
