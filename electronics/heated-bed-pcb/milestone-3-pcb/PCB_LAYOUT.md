# Milestone 3 — PCB Layout (v2.0)

## 3.1 Board Stackup

| Layer              | Material      | Notes                               |
|--------------------|---------------|-------------------------------------|
| Top Silkscreen     | White epoxy   | Labels, polarity, board info         |
| Top Solder Mask    | Matte Black   |                                     |
| Top Copper         | 1 oz (35 µm)  | Balancing cross-hatch (floating)     |
| FR-4 Core          | 1.6 mm TG 150 | Rated 150°C                         |
| Bottom Copper      | 1 or 2 oz     | **Heater trace** (primary)           |
| Bottom Solder Mask | Matte Black   |                                     |

## 3.2 Board Outline

- Shape: Circle, Ø 220.0 mm
- Edge clearance: 2.0 mm
- Mounting: 4× M3 NPTH on Ø 200 mm BCD at 45°, 135°, 225°, 315°

## 3.3 Heater Trace — Both Variants

### Variant A: 1oz Copper

| Parameter             | Value          |
|-----------------------|----------------|
| Copper thickness      | 35 µm          |
| Trace width           | 1.0 mm         |
| Trace spacing         | 2.2 mm         |
| Pitch                 | 3.2 mm         |
| Inner/outer radius    | 10 / 90 mm     |
| Turns                 | 25             |
| Length                | 7,854 mm       |
| Resistance @ 20°C     | 3.86 Ω         |
| Power @ 24V           | 149 W          |
| Fill factor           | 31.2%          |

### Variant B: 2oz Copper (RECOMMENDED)

| Parameter             | Value          |
|-----------------------|----------------|
| Copper thickness      | 70 µm          |
| Trace width           | 1.0 mm         |
| Trace spacing         | 0.6 mm         |
| Pitch                 | 1.6 mm         |
| Inner/outer radius    | 10 / 90 mm     |
| Turns                 | 50             |
| Length                | 15,708 mm      |
| Resistance @ 20°C     | 3.86 Ω         |
| Power @ 24V           | 149 W          |
| Fill factor           | 62.5%          |

### Spiral Equation

Archimedean spiral: r(θ) = a·θ where a = pitch/(2π)

- 1oz: a = 0.5093 mm/rad, θ = 19.6 → 176.7 rad
- 2oz: a = 0.2546 mm/rad, θ = 39.3 → 353.4 rad

## 3.4 Top Copper — Balancing Hatch

| Parameter        | Value           |
|------------------|-----------------|
| Trace width      | 0.5 mm          |
| Grid pitch       | 2.5 mm          |
| Coverage         | Full plate r=0–109mm (1mm from edge), TH corridor + zone/hole cutouts |
| Pattern          | Cross-hatch (orthogonal grid) |
| Electrical       | Floating (isolated copper) |

## 3.5 Pads & Connections

| Pad      | Location         | Size         | Net       |
|----------|------------------|--------------|-----------|
| H+       | Centre           | Ø 16 mm pad  | Heater +  |
| H-       | At r=90mm, spiral end | Ø 6 mm pad | Heater - |
| TH+      | Centre (left)    | 1.5×1.5 mm   | Thermistor|
| TH-      | Centre (right)   | 1.5×1.5 mm   | Thermistor|
| 4× Mount | Ø 200mm BCD      | Drill 3.2mm  | NPTH      |

## 3.6 Design Rules (JLCPCB)

| Rule                    | Design (2oz) | JLCPCB Min (2oz) | Pass |
|-------------------------|-------------|-------------------|------|
| Min trace width         | 1.0 mm      | 0.15 mm          | ✅   |
| Min trace spacing       | 0.6 mm      | 0.15 mm          | ✅   |
| Min drill               | 3.2 mm      | 0.30 mm          | ✅   |
| Annular ring            | 1.4 mm      | 0.25 mm rec.     | ✅   |
| Copper-to-edge          | 2.0 mm      | 0.20 mm          | ✅   |
| Board size              | Ø 220 mm    | 670×600 mm max   | ✅   |

## 3.7 Generated Files

### SVGs (for EasyEDA import)
```
svg-exports/
├── 1oz/
│   ├── pcb-bottom-copper.svg    ← Heater spiral
│   ├── pcb-top-copper.svg       ← Balancing hatch
│   ├── pcb-outline.svg          ← Board + mounting holes
│   ├── pcb-silkscreen.svg       ← Labels
│   ├── pcb-soldermask-bot.svg   ← Solder mask openings
│   └── pcb-combined.svg         ← All layers reference
└── 2oz/
    └── (same structure)
```

### Gerbers (RS-274X, JLCPCB-ready)
```
gerbers/
├── 1oz/
│   ├── heated-bed.GBL    ← Bottom copper (heater)
│   ├── heated-bed.GTL    ← Top copper (hatch)
│   ├── heated-bed.GKO    ← Board outline
│   ├── heated-bed.GBS    ← Bottom solder mask
│   ├── heated-bed.GTS    ← Top solder mask
│   ├── heated-bed.GTO    ← Top silkscreen
│   └── heated-bed.TXT    ← NC Drill (Excellon)
└── 2oz/
    └── (same structure)
```

## 3.8 EasyEDA Pro Import

1. **New Project** → `Core-RTheta-Heated-Bed-220mm`
2. **Import SVG** → `pcb-outline.svg` → Board Outline layer
3. **Import SVG** → `pcb-bottom-copper.svg` → Bottom Copper layer
4. **Import SVG** → `pcb-top-copper.svg` → Top Copper layer
5. **Import SVG** → `pcb-silkscreen.svg` → Top Silkscreen layer
6. Scale: **1 SVG unit = 1 mm**
7. Convert spiral path → native copper track (Right-click → Convert to Track)
8. Place thermistor footprint (0805) at centre
9. Run DRC
10. Export Gerbers

---

## Changelog

| Date       | Change                                    |
|------------|-------------------------------------------|
| 2026-08-03 | v1.0 — 1oz variant only, basic SVGs       |
| 2026-08-03 | v2.0 — 1oz+2oz, top hatch, Gerber output  |

## Remaining Tasks

- [ ] Import into EasyEDA Pro
- [ ] Convert SVG tracks to native EasyEDA copper
- [ ] Route thermistor signal traces
- [ ] Run DRC
- [ ] Export Gerbers from EasyEDA

## Risk Assessment

| Risk                              | Severity | Mitigation                            |
|-----------------------------------|----------|---------------------------------------|
| SVG import precision loss         | Medium   | Verify dimensions post-import         |
| 2oz fill factor still imperfect   | Low      | 62.5% is excellent for a spiral       |
| Top hatch floating copper         | Low      | Floating is fine for balancing        |
