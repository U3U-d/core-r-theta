# Journal

Your Hack Club journal in your own words. Three overlapping files exist:

| File | What it is |
|---|---|
| `journal-stasis-export.md` | Canonical export you pasted on 2026-08-15 (Stasis "Timeline" order, images stripped) |
| `journal-supplement-bom-and-failure-analysis.md` | Second paste (2026-08-15): entry numbering, failure-analysis table, final BOM table |
| `Fallout_Compatible_Journal.md` | Earlier markdown export, same entries with per-entry work dates (Mar–Apr 2026) |
| `JOURNAL.md` | Shortest export (6 entries, Mar 2026) |
| `Project_ 4 Axis 3D Printer.pdf` | PDF export of the journal (older draft) |

## Date note (consistency issue)

The three exports disagree on dates. `Fallout_Compatible_Journal.md` gives
work dates 3/22 → 4/12/2026; the Stasis export re-dates every entry to
Jul 6, 2026 (likely the migration timestamp, not the real work date). Do not
treat either set as authoritative for "hours logged" — pull the correct
figures from your Hack Club account and record them in
`docs/update-ships.md` when you write it.

## Key facts to cite from the journal (so docs stay truthful)

- Firmware: **Klipper** (chosen over Marlin), SKR Mini E3 V3.0.
- X/Y belt differential: 80 steps/mm; Z (2 mm lead linear stepper): 1600 steps/mm.
- θ (rotating toolhead): ~8.89 steps/deg, ±180° software limit until slip ring.
- Polar bed: 3:1 belt reduction, ~0.0375°/step.
- Build volume: 250×250×250 mm; 2020/2040 extrusion; MGN rails; BIQU H2 V2S.
- Budget constraint: US$300 (Macondo).
- Design lineage: Joshua Bird → @Bolado's Onshape remix → this project.
