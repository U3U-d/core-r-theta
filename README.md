# Core-R-Theta

> ⚠️ **Repository under consolidation.** This tree was assembled from scattered
> files on 2026-08-15. It is a *file organization*, not yet a finished
> open-source release. Read `CONSOLIDATION-REPORT.md` before treating anything
> here as final.

An experimental 4-axis (polar + belt-differential) 3D printer design that adds
a rotating build platform and a rotating toolhead to reduce the need for
support material. Currently at the **design stage** — CAD, BOM, firmware
reference, a heated-bed PCB, and a software toolpath pipeline exist. No
physical machine has been built or validated yet.

## Status

| Area | Status |
|---|---|
| Mechanical design (CAD) | In progress — organized, not yet fully documented |
| Electronics (heated bed PCB) | Designed & ERC/DRC-validated (KiCad), not yet manufactured |
| Firmware | **Klipper** draft `printer.cfg` + macros written (NOT TESTED); blocked on docs/kinematics.md §12 |
| Bill of materials | Canonical `bom/bom.csv` (29 rows, from journal); ordered/received/actual tiers pending |
| Software toolpath pipeline | Implemented (AI-assisted), not yet validated on hardware |
| Physical build | Not started |
| Printing | Not started |

## Layout

- `docs/kinematics.md` — coordinate systems, axis semantics, and the
  belt-differential math (with verified vs unresolved clearly separated)
- `firmware/klipper/` — DRAFT `printer.cfg`, macros, and kinematics class
- `slicer/` — slicer machine profile (draft) + pointer to the multi-axis pipeline
- `cad/` — your CAD: `step/` (canonical), `stl/` (canonical), `_archive/`
  (older duplicates), `_unfiled/` (awaiting your decision)
- `electronics/heated-bed-pcb/` — 220 mm circular heated-bed PCB (EasyEDA Pro + KiCad + Gerbers)
- `firmware/` — *placeholder* — your own firmware config will go here
- `software/hybrid_multi_axis_printer_repo_2026-04-04/` — the deformation-based
  toolpath pipeline (X/Y/Z/A/B), AI-assisted and unvalidated
- `research/journal/` — Hack Club journal entries (your own writing)
- `bom/raw/` — all six conflicting BOM CSVs, pending reconciliation
- `third_party/Core-R-Theta-4-Axis-Printer-Bird/` — **Joshua Bird's**
  open-source Core R-Theta printer, kept verbatim as credited reference
  (GPLv3 + no-sale exception). See `third_party/README.md`.

## Attribution

This design builds on Joshua Bird's open-source
[Core R-Theta printer](https://github.com/jyjblrd/Core-R-Theta-4-Axis-Printer)
(GPLv3 + non-commercial exception). That project's files are in `third_party/`
and must remain attributed and license-compatible. Everything outside
`third_party/` is this project's own work-in-progress.

## License

Not yet decided. The third-party reference is GPLv3 + no-sale exception, which
constrains derivative licensing. Choose and add a `LICENSE` file before sharing.
