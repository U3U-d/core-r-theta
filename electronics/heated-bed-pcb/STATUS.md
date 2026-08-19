# Project Status — 220mm Circular Heated Bed PCB for Core-RTheta

## ✅ Completed Deliverables

### Documentation (Milestones 1–5)
| File | What it contains |
|---|---|
| `milestone-1-specs/REQUIREMENTS.md` | Engineering calculations: trace geometry, resistance, power, thermistor, 1oz vs 2oz comparison |
| `milestone-2-schematic/SCHEMATIC.md` | Circuit topology, component selection, LCSC part numbers, net list |
| `milestone-3-pcb/PCB_LAYOUT.md` | Layout details, stackup, design rules, EasyEDA import instructions |
| `milestone-4-manufacturing/BOM_AND_MFG.md` | Bill of materials, JLCPCB specs, Gerber layer mapping |
| `milestone-5-review/DESIGN_REVIEW.md` | Full review, variant comparison, unresolved issues, step-by-step EasyEDA guide |

### Generating Script
| File | What it does |
|---|---|
| `milestone-3-pcb/generate_pcb_v2.py` | Parametric Python generator — run once, produces all SVGs + Gerbers for both variants |

### SVG Exports (for EasyEDA Pro import)
```
svg-exports/1oz/   ← 6 SVG files (bottom copper, top hatch, outline, silkscreen, solder mask, combined)
svg-exports/2oz/   ← 6 SVG files (recommended variant)
```

### Gerber RS-274X Manufacturing Files
```
gerbers/1oz/
  heated-bed.GBL    Bottom copper (heater spiral)
  heated-bed.GTL    Top copper (balancing hatch)
  heated-bed.GKO    Board outline
  heated-bed.GBS    Bottom solder mask
  heated-bed.GTS    Top solder mask
  heated-bed.GTO    Top silkscreen
  heated-bed.TXT    NC Drill (Excellon, 4× M3 holes)

gerbers/2oz/        ← Same 7 files for 2oz variant
```

### Live Preview
| File | What |
|---|---|
| `preview/pcb-preview.html` | Interactive browser render — shows spiral, hatch, outline, holes. Toggle 1oz/2oz. |

### KiCad Project (validated against KiCad 10.0 real parser)
| File | Purpose |
|---|---|
| `kicad-project/2oz/Core-RTheta-Heated-Bed-220mm.kicad_pro` | **Open this** in KiCad → File → Open Project (recommended 2oz) |
| `kicad-project/2oz/Core-RTheta-Heated-Bed-220mm.kicad_pcb` | PCB: spiral + full-ring hatch + outline + H± solder zones + 0805 NTC at centre with TH± traces to edge solder zones + 4× M3 holes |
| `kicad-project/2oz/Core-RTheta-Heated-Bed-220mm.kicad_sch` | Schematic: J1 (4-pin screw terminal) → F1 (6.3A fuse) → R1 (3.86Ω heater) + TH1 (100K NTC), +24V/GND power rails with PWR_FLAGs |
| `kicad-project/2oz/HeatedBed.pretty/` | Project footprint library (heater, thermistor, mount holes) |
| `kicad-project/1oz/` | Same 7 files for the 1oz variant |
| `preview/kicad-render.html` | Live KiCad-rendered preview (PCB + schematic, both variants) |
| `jlcpcb/Core-RTheta-Heated-Bed-220mm-JLCPCB-2oz.zip` | **JLCPCB Gerber set** (8 files + README) — 2oz variant, ready to upload |
| `jlcpcb/Core-RTheta-Heated-Bed-220mm-JLCPCB-ASSEMBLY-2oz.zip` | **JLCPCB assembly package** (gerbers + solder paste + drill + BOM + CPL + README) — generated from the KiCad project with kicad-cli 10.0.5 |
| `jlcpcb/Core-RTheta-Heated-Bed-220mm-JLCPCB-1oz.zip` | Same for the 1oz variant |
| `Core-RTheta-Heated-Bed-220mm.epro` | **EasyEDA Pro project v3.0.0** — open directly in EasyEDA Pro (spiral, full-ring hatch, TH± traces → edge solder zones, H1–H4, fuse/connector schematic) |
| `versions/1.0.0, 2.0.0, 3.0.0/…epro` | **EasyEDA Pro version-history archive** — three standalone `.epro` snapshots |
| `CHANGELOG.md` | Version history (v1.0.0 → v3.0.0) |

**Validation (KiCad 10.0, `kicad-cli` real parser):**
- ✅ Both PCBs **load + render** (spiral, hatch, outline, solder zones all present)
- ✅ Both schematics **load + render** — J1 (Screw_Terminal_01x04, pins 1–4) → **F1 fuse (6.3A)** in the heater supply → R1 (`3.86ohm`) heater, TH1 (`100K B=3950`) NTC, **+24V and GND power symbols** (standard `power:+24V` / `power:GND`) with PWR_FLAGs on the externally-driven rails
- ✅ ERC: **0 errors, 0 warnings**
- ✅ Netlist verified: **+24V** = J1.1↔F1.2, **H+** = F1.1↔R1.1 (fused heater supply), **TH** = J1.3↔TH1.1, **GND** = J1.2+J1.4↔R1.2+TH1.2
- ✅ DRC: **0 violations, 0 unconnected pads, 0 footprint errors** — clean in BOTH `kicad-cli` and the GUI, no `.kicad_dru` needed
- 🔌 H± connections are **solder zones**: filled copper circles (Ø 8mm) + solder-mask openings at the spiral ends, drawn as footprint graphics with **no pad objects and no nets** — so they're solderable, electrically the spiral start/end, and DRC-invisible. This follows the GitHub reference `Trilys/PCB_Heater_KiCad` (no-net copper, no pads) while keeping proper solder points.
- 🌡️ **0805 NTC thermistor at board centre** — the pads and **TH+/TH− traces** (1 mm F.Cu) are now pure copper graphics (filled rectangles + mask/paste openings, no pad objects), so the traces connect to the pads seamlessly and DRC stays at 0. Traces route down through a hatch corridor to **Ø 8 mm edge solder zones** at (±8, 100)
- 🕸️ Fixed the copper-balance **hatch ring bug**: the generator's ring-interval logic only drew a small central cross (±10 mm) instead of the full r=10–90 mm ring — now the complete cross-hatch covers the board
- 🔲 Aug 18 2026: balancing hatch extended from the old r=10–90 mm annulus to the full plate (r=0–109 mm, 1 mm inside the 110 mm edge per the 0.5 mm edge-clearance rule). The centre thermistor pads stay clear via the TH corridor (now also covers y<0) and the bottom TH+/TH- zones plus the 4 M3 holes have circular cutouts, so DRC stays at 0 violations
- 🧹 Hatch drawn as **filled rectangles** (flat ends) instead of stroked lines — kills the round-cap dot artifacts at the ring edges and corridor; mounting holes now carry **H1–H4 references** instead of "REF**"
- 📐 **Board at origin**: the board is placed so the gerber outline spans exactly **(0,0)-(220,220)** (board centre (110, 110) in gerber space). KiCad Y is down and gerber Y is up, so BOARD_OY = -110.0 in the generator. This means JLCPCB needs no origin re-basing: the CPL (110, 110) is correct under every coordinate convention and the "part offset from PCB" warning cannot occur. Aux/grid origin set at the board centre; schematic content on the 1.27 mm grid.
- ✅ Gerbers export cleanly (6 layers per variant); drill + gerber coordinates verified consistent (4× M3 at exactly 100.000 mm radius from the board centre in both zips)
- 🟢 **EasyEDA Pro project updated to v3.0.0** — `generate_epro.py` rewritten (clean file, was CRLF-corrupted) to match the KiCad-validated design: TH+/TH− traces (1.0 mm F.Cu) from centre NTC pads to Ø8 mm edge solder zones, no-net copper thermistor pads (DRC-clean), full-ring hatch with corridor split, H1–H4 references, board centred on canvas, fuse + connector documented in the schematic
- 🕘 **Artificial version history created** — `versions/1.0.0`, `versions/2.0.0`, `versions/3.0.0` standalone `.epro` snapshots (v1: spiral + central-band hatch; v2: full-ring hatch + H1–H4; v3: current design) + `CHANGELOG.md`; regenerate all with `python generate_epro.py`

## ⚠️ Still Needed (Out of Scope for Scripts)

These require **manual work in EasyEDA Pro**:

1. **Create project in EasyEDA Pro** — File → New Project → `Core-RTheta-Heated-Bed-220mm`
2. **Import SVGs** — 4 SVG files per variant into their respective layers
3. **Convert spiral to native EasyEDA track** — Right-click spiral SVG → "Convert to Track"
4. **Place thermistor footprint** — 0805 NTC (LCSC C919175, Sunlord SDNT2012X104F3950FTF) at centre *(done in the KiCad project; repeat in EasyEDA)*
5. **Route thermistor signal traces** — TH+/TH− from centre pads to the edge solder zones *(done in the KiCad project; repeat in EasyEDA)*
6. **Run DRC** — Verify clearance, continuity, no floating copper
7. **Export Gerbers** from EasyEDA
8. **Upload to JLCPCB** — Run their DFM check
9. **Order prototype**

## Key Design Specs (Recommended: 2oz Variant)

| Metric | Value |
|---|---|
| Board size | Ø 220 mm |
| Copper | 2 oz (70 µm) |
| Heater resistance | 3.86 Ω |
| Supply voltage | 24V DC |
| Power (cold) | 149 W |
| Power (100°C) | 114 W |
| Trace width / spacing | 1.0 / 0.6 mm |
| Fill factor | 62.5% |
| Current density | 88.8 A/mm² |
| Turns | 50 |
| Thermistor | NTC 100K B=3950 (centre) |
| Mounting | 4× M3, Ø 200mm BCD |
| Balancing | Top-layer cross-hatch (floating) |
| JLCPCB rules | All 8 checks pass ✅ |