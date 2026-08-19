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
| `4 axis polar 3d printer parts - stls.zip` | `cad/stl/`, extracted Aug 15 2026 |

## How the CAD ended up

I first deduped the old scattered CAD by file date and kept the newest version
of each part. That turned out to be the wrong call. The old assembly STEP was
an earlier revision of the machine with an SV06 toolhead and other parts that
no longer match the journal.

So on Aug 15 I threw all of that out and replaced `cad/` with the real export
from the current model: 70 STL files, nothing else. See `cad/README.md` for
the full part list. The old files are not in the repo anymore, but they still
exist in Downloads and in the git history.

## Big files and git

The old `cad/` had a 434 MB STL and two more files over 45 MB. They are gone
with the replacement. The largest file in `cad/stl/` now is the 17 MB power
supply model, so nothing is close to GitHub's 50 MB warning line anymore.

## Facts the journal settled

- Firmware is Klipper. The board question is still open, see below.
- The 4th axis is the rotating toolhead (theta), driven through the belt
  differential. The polar bed is a separate stepper.
- Belt differential math: X = (A + B) / 2, Y = (A - B) / 2, with two motors.
- Step values from the journal: X/Y 80 steps/mm, Z 1600 steps/mm, tool about
  8.89 steps/deg.
- Build volume 250x250x250 mm, budget US$300.
- Design lineage: Joshua Bird, then @Bolado's Onshape remix, then this
  project. Onshape links are in `third_party/README.md`.

Still open: the exact axis letters for bed (A or C) and tool (B or theta).

## What the Aug 15 CAD export settled

The new STLs line up with the journal on these points:

- Toolhead is the BIQU H2. The `Toolhead Mount - H2S` part matches the BOM
  and journal. The old assembly's SV06 parts were wrong.
- The slip ring is back in the design. The earlier journal said it was left
  out, but the export has a two conductor slip ring.
- The power supply is the 350 W unit.
- The board in the CAD is the Fly E3 Pro V3. The BOM still says SKR Mini E3
  V3.0. These two need to be reconciled, and the Fly board is the one with
  enough drivers for five steppers.

## Contradictions still open

1. Controller. CAD says Fly E3 Pro V3, BOM says SKR Mini E3 V3.0.
2. Z axis. The export has a T8 leadscrew nut, a coupler, and a separate Z
   stepper mount. The journal describes a NEMA 17 linear stepper with a 2 mm
   lead instead. These are not the same mechanism.
3. Polar bed reduction. The journal says 3:1, an image caption says 84:16t,
   and the export has 16T and 40T pulleys. The bed is driven by the printed
   C axis hubs, so the real ratio is still not readable from the filenames.

Details on the last one are in `docs/kinematics.md`.

## Still to do

1. Canonical `bom/bom.csv` is done. Track parts through ordered, received,
   and actual as they arrive.
2. Write the real Klipper config once the axis letters and the open items
   above are settled.
3. Write the full README, LICENSE, CONTRIBUTING, and the rest of `docs/`.
4. Run the pipeline tests and record what it actually produces.
