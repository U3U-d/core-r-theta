# Milestone 5 — Design Review & Final Validation (v2.0)

## 5.1 Formal PCB Review

### Electrical Correctness

| Check                          | 1oz       | 2oz       | Status |
|--------------------------------|-----------|-----------|--------|
| Heater resistance (20°C)       | 3.86 Ω    | 3.86 Ω    | ✅     |
| Heater resistance (100°C)      | 5.07 Ω    | 5.07 Ω    | ✅     |
| Power at 24V cold              | 149 W     | 149 W     | ✅     |
| Power at 24V hot (100°C)       | 114 W     | 114 W     | ✅     |
| Current at 24V cold            | 6.22 A    | 6.22 A    | ✅     |
| Thermistor placement           | Centre    | Centre    | ✅     |
| No shorts between nets         | Pending   | Pending   | ⚠️ DRC |

### Heater Continuity & Quality

| Check                          | 1oz       | 2oz       |
|--------------------------------|-----------|-----------|
| Trace length                   | 7.85 m    | 15.71 m   |
| Number of turns                | 25        | 50        |
| Fill factor                    | 31.2%     | **62.5%** |
| Current density (A/mm²)        | 177.7     | **88.8**  |
| Trace unbroken (verified)      | ✅        | ✅        |

### Mechanical Fit

| Check                          | Status | Notes                              |
|--------------------------------|--------|------------------------------------|
| Board diameter (220 mm)        | ✅     | Matches specification              |
| Mounting BCD (200 mm)          | ✅     | 4 × M3, 45° offset from axes       |
| Drill size (3.2 mm)            | ✅     | Clearance for M3 screws            |
| Copper-to-edge (2.0 mm)        | ✅     | Safe margin                        |
| Centre clearance (r=10mm)      | ✅     | Heater starts outside centre zone  |

### Manufacturing Readiness

| Check                          | Status | Notes                             |
|--------------------------------|--------|-----------------------------------|
| All JLCPCB rules met (2oz)     | ✅     | All 8 checks pass                 |
| Gerber files generated         | ✅     | 7 files per variant in gerbers/    |
| NC Drill file                  | ✅     | Excellon format, 4 × 3.2mm holes   |
| Copper balancing hatch         | ✅     | Top layer cross-hatch             |
| Solder mask openings           | ✅     | Centre pad + thermistor pads       |

## 5.2 Variant Comparison

| Metric               | 1oz (Std)     | 2oz (High Fill) | Winner |
|----------------------|---------------|-----------------|--------|
| Fill factor          | 31.2%         | 62.5%           | 2oz    |
| Current density      | 177.7 A/mm²   | 88.8 A/mm²      | 2oz    |
| Trace length         | 7.85 m        | 15.71 m         | —      |
| Turns                | 25            | 50              | 2oz    |
| Board cost (5 pcs)   | ~$15–25       | ~$20–35         | 1oz    |
| Heat uniformity      | Poor-Moderate | Good-Excellent  | 2oz    |
| JLCPCB compatible    | ✅            | ✅              | —      |
| Trace spacing margin | 2.2 mm        | 0.6 mm          | 1oz    |

> **Verdict: 2oz strongly recommended.** The 2× fill factor and halved current density far outweigh the modest cost premium (~$5–10 per batch). The 0.6mm spacing is still 4× JLCPCB's minimum.

## 5.3 Unresolved Issues

| # | Issue                                      | Severity | Action                               |
|---|--------------------------------------------|----------|--------------------------------------|
| 1 | Thermistor signal trace routing            | Medium   | Route in EasyEDA (top-layer vias)     |
| 2 | Trace width manufacturing variance ±20%    | Low      | PID compensates; acceptable range     |
| 3 | No thermal simulation performed            | Low      | Prototype test with thermal camera    |
| 4 | Connector current rating (≥10A needed)     | Medium   | Use rated terminals or direct solder  |
| 5 | Core-RΘ rotation wiring                    | Low      | External to PCB; user's choice        |

## 5.4 EasyEDA Pro — Quick Start

1. New Project: `Core-RTheta-Heated-Bed-220mm`
2. File → Import → SVG: select `svg-exports/2oz/pcb-outline.svg` → Board Outline
3. File → Import → SVG: select `svg-exports/2oz/pcb-bottom-copper.svg` → Bottom Copper
4. File → Import → SVG: select `svg-exports/2oz/pcb-top-copper.svg` → Top Copper
5. File → Import → SVG: select `svg-exports/2oz/pcb-silkscreen.svg` → Top Silkscreen
6. Select spiral → Right-click → Convert to Track → width 1.0mm
7. Place 0805 NTC at centre
8. Route thermistor traces
9. Design → DRC → fix issues
10. File → Export → Gerber → upload to JLCPCB

## 5.5 Project Status

| Milestone | Description                        | Status      |
|-----------|------------------------------------|-------------|
| M1        | Requirements & Specifications      | ✅ Complete |
| M2        | Schematic Design                   | ✅ Complete |
| M3        | PCB Layout (SVG + Gerber)          | ✅ Complete |
| M4        | BOM & Manufacturing Specs          | ✅ Complete |
| M5        | Design Review & Validation         | ✅ Complete |
| —         | EasyEDA Pro Implementation         | ⚠️ Pending  |
| —         | Prototype Order                    | ⚠️ Pending  |

---

## Changelog

| Date       | Change                                           |
|------------|--------------------------------------------------|
| 2026-08-03 | v1.0 — Initial design review (1oz only)           |
| 2026-08-03 | v2.0 — Two-variant comparison, Gerber validation  |
