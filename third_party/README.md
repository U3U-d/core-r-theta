# Third-party reference: Joshua Bird's Core R-Theta Printer

`Core-R-Theta-4-Axis-Printer-Bird/` is an **unmodified** download of Joshua
Bird's open-source project:

- Repository: https://github.com/jyjblrd/Core-R-Theta-4-Axis-Printer
- Author: Joshua Bird
- License: **GPLv3 with a non-commercial ("no selling") exception**
  (see `Core-R-Theta-4-Axis-Printer-Bird/License`)

It contains his CAD (`.f3z`, `.step`, `stl files/`), his RepRapFirmware
configuration (`config.g`, `to4axis.g`, `topolar.g`, homing macros), his KiCad
buildplate PCB, and his README/citation.

## Why it is here

This project is a derivative design that adapts Bird's architecture
(rotating bed + rotating toolhead + belt-differential gantry). Keeping his
repo verbatim here:

1. preserves the GPLv3 source-of-truth for attribution,
2. documents which concepts are inherited vs. original,
3. keeps license obligations visible.

## Community remix lineage (Onshape)

A community builder (`@Bolado`, comment dated May 29, 2025 on Bird's repo)
published an Onshape remix and physical build ("Core R Theta Build - Standard
with some modifications" — printed base, SV06 toolhead, PCB heated bed with
slip ring, OMC 1504S steppers, Fly E3 V2 + TMC2209s). Your CAD lineage traces
through this branch:

- Original Onshape project:
  https://cad.onshape.com/documents/145a561fa0708031fc59dce6/w/331db64840b847b58d217cbb/e/5fef6e10718c7e4dbfe557d5
- Bolado's branch (printed base):
  https://cad.onshape.com/documents/145a561fa0708031fc59dce6/w/6ec9eada671ba7e27e659e7b/e/5fef6e10718c7e4dbfe557d5

If any of your CAD started from this branch, note it in `docs/related-work.md`
so the attribution chain (Bird → Bolado → you) is explicit.

## Rules

- Do **not** edit files inside `Core-R-Theta-4-Axis-Printer-Bird/`.
- Do **not** present his files as this project's own work.
- Any files derived from his (CAD, firmware, STLs) inherit GPLv3 + no-sale.
