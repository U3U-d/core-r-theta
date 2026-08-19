# Core-R-Theta

This repo holds my 4 axis 3D printer, Core-R-Theta. It is a polar plus belt
differential design. The bed rotates and the toolhead tilts, so overhangs can
print from more than one direction. The whole point is to need less support
material.

This is a design stage project. The CAD, the BOM, my journal, the heated bed
PCB, and a software toolpath pipeline are all here. There is no physical
machine yet, and nothing has been built, printed, or tested on hardware.

## Where things stand

| Area | Status |
|---|---|
| Mechanical design (CAD) | Current export in cad/. No STEP source yet. |
| Heated bed PCB | Designed and passed ERC/DRC in KiCad. Not manufactured. |
| Firmware | Draft Klipper config and macros written. Not tested. |
| Bill of materials | Canonical bom/bom.csv exists. Ordered/received/actual still to come. |
| Toolpath software | Code runs. Not validated on hardware. |
| Physical build | Not started |
| Printing | Not started |

## What is in here

- `cad/` is the current model as 70 STL files in `stl/`, exported Aug 15,
  2026. It replaced the older scattered STEP and STL drafts. See
  `cad/README.md` for the part list.
- `electronics/heated-bed-pcb/` is the 220 mm round heated bed PCB. It exists
  as an EasyEDA Pro project and a KiCad project, with gerbers and JLCPCB
  exports.
- `firmware/klipper/` is a draft `printer.cfg`, macros, and the kinematics
  class. All pins are placeholders. Do not flash it.
- `software/` has the deformation based toolpath pipeline. It works in X/Y/Z
  and A (bed) and B (tool).
- `research/journal/` has my Hack Club journal entries.
- `bom/bom.csv` is the canonical bill of materials. `bom/raw/` keeps the six
  older drafts for reference.
- `third_party/` holds Joshua Bird's open source Core-R-Theta printer, kept
  as is for credit. See `third_party/README.md`.

## Credit

This design builds on Joshua Bird's Core-R-Theta printer, which is GPLv3 with
a no sale exception. His files live in `third_party/` and stay attributed.
Everything outside `third_party/` is my own work in progress.

## License

Not picked yet. The third party reference is GPLv3 with a no sale exception,
so whatever I choose has to stay compatible with that. I will add a LICENSE
file before sharing this more widely.

## Read this first

`CONSOLIDATION-REPORT.md` explains how this repo was put together from the
scattered files in my Downloads folder, and lists the open questions.
