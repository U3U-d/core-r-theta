# Bill of materials

The real BOM is `bom.csv`. It came from the final BOM table in my journal,
the one posted with the "BOM Optimization and Final Approval" entry. It has 29
rows and matches `raw/bom_3d_printer.csv`.

## What each CSV is

| File | What it is |
|---|---|
| `bom/bom.csv` | The canonical one |
| `raw/bom_3d_printer.csv` | The same table in CSV form |
| `raw/4Axis 3d Printer-bom (1).csv` | An earlier draft |
| `raw/3d_printer_bom.csv`, `raw/4Axis 3d Printer-bom.csv` | Early drafts with placeholder links |
| `raw/4_axis_printer_bom.csv` | An early draft |
| `raw/generated_bom.csv` | A Voron 2.4 BOM, not this printer. Ignore it. |

## Planned vs actual

The BOM goes through four stages: planned, ordered, received, and the final
actual build list. Right now only planned is filled in (`Status=planned` in
`bom.csv`). The other stages get filled in as parts show up.

## Things I noticed and left as is

1. The prices add up to about $350.73, which is over the US$300 budget. Some
   rows are $0 ("free with purchase", "comes with rail") and the Total Cost
   column is a bit ambiguous, so the real total is not known yet.
2. The 2020 T-nuts row says quantity 3. That is almost certainly a typo for
   50, since the M3 square nut row is 50.
3. The Link column in my old BOM was labels like "PSU" and "COOLING", not
   actual URLs. Real purchase links still need to go in.
4. The board is SKR Mini E3 V3.0 in the final BOM. The Bolado remix and
   Bird's original used Fly E3 boards. The firmware choice is Klipper on the
   SKR, so the BOM and firmware docs need to agree.
5. Unit Price was worked out as total divided by quantity and rounded, so
   treat the two decimal unit prices as approximate.
