# Consolidation Report — 2026-08-15

This documents how `~/Downloads` was turned into this `core-r-theta/` tree.
**Nothing in `~/Downloads` was modified or deleted** — the repo is built from
copies. The consolidated tree lives at:

```
~/Downloads/.freebuff/core-r-theta/
```

## What was copied where

| Source (in `~/Downloads`) | Destination |
|---|---|
| `github repo/Core-R-Theta-4-Axis-Printer-main (2).zip` | `third_party/Core-R-Theta-4-Axis-Printer-Bird/` (extracted, verbatim) |
| `.freebuff/heated-bed-pcb/` | `electronics/heated-bed-pcb/` (minus `__pycache__`) |
| `hybrid_multi_axis_printer_repo_2026-04-04/` | `software/hybrid_multi_axis_printer_repo_2026-04-04/` (minus `__pycache__`, `*.egg-info`, `.test-output`) |
| `JOURNAL.md`, `Fallout_Compatible_Journal.md` | `research/journal/` |
| `github repo/Project_ 4 Axis 3D Printer.pdf` | `research/journal/` |
| 6 BOM CSVs | `bom/raw/` |
| printer CAD (`*.step` / `*.stl`) | `cad/step/`, `cad/stl/`, `cad/_archive/`, `cad/_unfiled/` |
| 9 vendor part STEP models | `cad/step/vendor-parts/` |

## CAD dedup decisions (rule: latest file mtime wins per part group)

| Part group | Canonical (kept) | Archived duplicates |
|---|---|---|
| Assembly | `Core R Theta Assembly.step` | `Core R Theta Assembly.txt.step` |
| Chassis | `Chassis (6).step`, `Chassis pulley.stl` | `Chassis.step`, `Chassis (1..5).step`, `Chassisgoy.step` |
| Mk2 V9 | `Mk2 V9 (2).step`, `Mk2 V9 - Part 10.*`, `Mk2 V9.stl` | `Mk2 V9.step`, `Mk2 V9 (1).step`, `Print 6 of these intotal.step` |
| Master | `Master (2).step` | `Master.step`, `Master - outer.step`, `Master (1).step` |
| 20T HTD3 pulley | `20T HTD3 Pulley (1) (2).stl` | `(1).stl`, `(1) (1).stl` |
| 22T GT2 pulley | `22T GT2 Pulley (1) (1).stl` | `(1).stl` |
| 56T GT2 pulley | `56T GT2 Pulley (1) (1).stl` + `.step` | `(1).stl` |
| 60T GT2 pulley | `60T GT2 Pulley (1) (4).stl` | `(1).stl`, `(1)(1)`, `(1)(2)`, `(1)(3)` |
| DeadAxleHub 48T | `… 48T GT2 Pulley (1).stl` | `… 48T GT2 Pulley.stl` |
| DeadAxleHub 92T | `… 92T HTD3 Pulley (2).stl` | `.stl`, `(1).stl` |
| Assembly 1 | `Assembly 1.step`, `Assembly 1 (1).stl` | `Assembly 1.stl` |

## Needs your decision (`cad/_unfiled/`)

I could not confirm whether these belong to the printer or another project
(Dingo quadruped, mecanum intake, cycloidal gearbox, InMoov hand, etc.):

- `C - 32mm Hub Mount Gear (GB).step` — likely the gearbox project
- `full assy.step` / `full assy.stl` — early generic assembly (Mar 18)
- `motor hub.stl`
- `60T GT2 Pulley (3).stl` — different geometry than the other 60T files
- `Servo Horn rex - Part 2.stl`, `roller.stl`, `Servo-PulleyV2.stl`,
  `servo-pulleyX5*.stl` — "servo"/"rex" parts, unclear origin
- `Part Studio 1.step` / `Part Studio 1 (1).step`

Tell me which of these are printer parts and I will move them into `cad/`;
otherwise they can be dropped.

## Intentionally left out of the repo (still in `~/Downloads`)

- Unrelated projects: Dingo quadruped, InMoov hand, mecanum intake, SPIRAL,
  Mold, Mk2/`Mold`, wrist/finger parts, benchy, 3mf slice files.
- `generated_bom.csv` **is included in `bom/raw/` but is a Voron 2.4 BOM, not
  this printer** — flagged for removal during BOM reconciliation.
- `gearbox/` (separate cycloidal-gearbox side project) and its `gearbox_bom.csv`.
- Large Onshape `.goo` exports (kept out; duplicative).

## Size warnings for git

- `cad/stl/Core R Theta Assembly Copy 1 Copy 1.stl` — **454 MB**
- `cad/stl/Mk2 V9.stl` — **55 MB**
- `cad/stl/wheel-assembly - Wheel Base - 8mm rex L v8_1.stl` — **48 MB**
- `cad/step/Core R Theta Assembly.step` — **39 MB**

GitHub blocks files > 100 MB. Decide whether to attach these to a Release,
use Git LFS, or regenerate smaller exports before the first commit.

## Journal-confirmed facts (2026-08-15)

Your pasted journal resolves several contradictions from the discovery audit:

- **Firmware = Klipper** on SKR Mini E3 V3.0 (the "Marlin" line in one BOM entry is superseded).
- **θ = rotating toolhead** (the 4th axis driven via the belt differential); the **polar bed** is a separate stepper with 3:1 belt reduction (~0.0375°/step).
- Belt differential = CoreXY-style: `X=(A+B)/2`, `Y=(A−B)/2`, shared with θ, using **two** steppers.
- Documented calc values: X/Y = 80 steps/mm, Z = 1600 steps/mm, θ ≈ 8.89 steps/deg.
- Build volume 250×250×250 mm; budget US$300.
- Design lineage is explicit: Joshua Bird → @Bolado's Onshape remix → this project (Onshape links now in `third_party/README.md`).

Open question remaining: the exact axis letters for bed (`A` vs `C`) and tool (`B` vs `θ`) across firmware/pipeline/docs.

## Canonical BOM (2026-08-15)

The final BOM table from your journal is now `bom/bom.csv` (29 rows), with
`bom/README.md` documenting the reconciliation tiers and the flagged
discrepancies (sum ≈ $350.73 vs the $300 budget, T-nut qty=3 typo, label-not-URL
links, SKR vs Fly board). The Voron BOM stays excluded.

## CAD-vs-journal discrepancies (found while writing docs/kinematics.md)

Reading `cad/step/Core R Theta Assembly.step` metadata against the journal
revealed three conflicts beyond the axis letters:

1. **Toolhead:** the assembly is built around a **Sovol SV06 extruder**
   (JXHSV06-08000 series parts) plus a "Toolhead Mount - H2S"; the journal/BOM
   say **BIQU H2 V2S**.
2. **Controller:** the assembly contains a **Fly E3 Pro V3**; the journal/BOM
   say **SKR Mini E3 V3.0** (Klipper).
3. **Z axis:** the assembly uses a **TR8x8 300 mm leadscrew + coupler + NEMA 17**
   (8 mm lead → 400 steps/mm); the journal describes a **NEMA 17 linear stepper,
   2 mm lead → 1600 steps/mm**.

The polar-bed reduction is also still unresolved (journal "3:1" vs caption
"84:16t" vs assembly's 40T+16T pulleys). Full details in `docs/kinematics.md`.

## Still to do (not part of this consolidation)

1. ✅ Canonical `bom.csv` created — remaining: track parts through
   planned → ordered → received → actual as you buy them.
2. Author your own Klipper `printer.cfg`/macros after settling the axis
   letters (`A` vs `C` for bed, `B` vs `θ` for tool).
3. Write the real README, LICENSE (GPLv3-compatible), CONTRIBUTING,
   CODE_OF_CONDUCT, and the `docs/` set.
4. Verify the pipeline actually runs (`pytest`) and document what it produces.
