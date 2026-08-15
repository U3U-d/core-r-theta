# BOM — canonical and reconciliation

The canonical BOM is `bom.csv`, derived from the **final BOM table in your
journal** (29 rows, posted with the "BOM Optimization and Final Approval"
entry). It matches `raw/bom_3d_printer.csv` in `github repo/`.

## Where each source CSV stands

| File | Role | Verdict |
|---|---|---|
| `bom/bom.csv` | **Canonical** | Built from the journal's final BOM |
| `raw/bom_3d_printer.csv` | The same table, CSV form | Redundant with `bom.csv` |
| `raw/4Axis 3d Printer-bom (1).csv` | Pre-final draft | Superseded |
| `raw/3d_printer_bom.csv`, `raw/4Axis 3d Printer-bom.csv` | Early drafts, placeholder URLs | Superseded |
| `raw/4_axis_printer_bom.csv` | Early draft | Superseded |
| `raw/generated_bom.csv` | **Voron 2.4 BOM — not this printer** | Exclude |

## Reconciliation tiers

```
Planned  →  Ordered  →  Received  →  Actual build
```

Right now only **Planned** is populated (`Status=planned` in `bom.csv`).
Fill in Ordered/Received/Actual columns (or a separate sheet) as parts arrive;
the build-ship must cite the *actual* BOM, not this list.

## Discrepancies flagged (not silently fixed)

1. **Total vs budget:** the listed prices sum to **≈ $350.73**, above the
   stated US$300 Macondo limit. Some rows are $0 ("free with purchase",
   "comes with rail") and the source's "Total Cost" column is ambiguous
   (per-row vs per-unit), so the true landed cost is unverified.
2. **2020 T-nuts quantity = 3** in the source — almost certainly a typo for 50
   (the M3 square nut row is 50). Kept as 3 and flagged.
3. **"Link" column in the source is a label, not a URL** (e.g. "PSU",
   "COOLING", "2040EXTRUSION"). Purchase URLs are therefore empty; add real
   links before ordering.
4. **Board:** final BOM says SKR Mini E3 V3.0 (Klipper); the Bolado remix and
   Bird's original used Fly E3 V2/Pro. Your firmware decision is Klipper on
   the SKR — keep the BOM and `firmware/README.md` consistent.
5. **Unit Price** was derived (total ÷ quantity) and rounded; treat 2-decimal
   unit prices as approximate.
