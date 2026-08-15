# Third party: Joshua Bird's Core-R-Theta Printer

`Core-R-Theta-4-Axis-Printer-Bird/` is an unmodified download of Joshua
Bird's open source project.

- Repo: https://github.com/jyjblrd/Core-R-Theta-4-Axis-Printer
- Author: Joshua Bird
- License: GPLv3 with a no sale exception. See
  `Core-R-Theta-4-Axis-Printer-Bird/License`.

It has his CAD (f3z, step, stl files), his RepRapFirmware config (config.g,
to4axis.g, topolar.g, and the homing macros), his KiCad buildplate PCB, and
his README and citation.

## Why it is here

This project is a derivative of his design, the rotating bed plus rotating
toolhead plus belt differential gantry. Keeping his repo verbatim here does
three things: it keeps the GPLv3 source for credit, it makes clear what is
inherited and what is mine, and it keeps the license terms visible.

## The Onshape lineage

A community builder named @Bolado posted an Onshape remix on Bird's repo on
May 29, 2025. It uses a printed base, an SV06 toolhead, a PCB heated bed with
a slip ring, OMC 1504S steppers, and a Fly E3 V2 with TMC2209s. My CAD traces
through that branch.

- Original Onshape project:
  https://cad.onshape.com/documents/145a561fa0708031fc59dce6/w/331db64840b847b58d217cbb/e/5fef6e10718c7e4dbfe557d5
- Bolado's branch with the printed base:
  https://cad.onshape.com/documents/145a561fa0708031fc59dce6/w/6ec9eada671ba7e27e659e7b/e/5fef6e10718c7e4dbfe557d5

If any of my CAD started from that branch, I need to write out the full chain
Bird to Bolado to me somewhere visible, probably in a related work doc.

## Rules

- Do not edit anything inside `Core-R-Theta-4-Axis-Printer-Bird/`.
- Do not pass his files off as mine.
- Anything derived from his files keeps GPLv3 plus the no sale term.
