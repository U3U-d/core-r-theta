# Milestone 4 — BOM & Manufacturing Specifications (v2.0)

## 4.1 Bill of Materials

### PCB Fabrication (JLCPCB)

| Item               | Variant A (1oz)     | Variant B (2oz, RECOMMENDED) |
|--------------------|---------------------|------------------------------|
| Layers             | 2                   | 2                            |
| Dimensions         | Ø 220 mm            | Ø 220 mm                     |
| Thickness          | 1.6 mm              | 1.6 mm                       |
| Base Material      | FR-4 TG 150         | FR-4 TG 150                  |
| Outer Copper       | 1 oz (35 µm)        | 2 oz (70 µm)                 |
| Surface Finish     | HASL (lead-free)    | HASL (lead-free) or ENIG     |
| Solder Mask        | Matte Black         | Matte Black                  |
| Silkscreen         | White               | White                        |
| Estimated Cost (5pcs) | ~$15–25         | ~$20–35                      |

### Components (LCSC)

| Ref  | Description                  | Package | LCSC Part #  | Qty |
|------|------------------------------|---------|--------------|-----|
| TH1  | NTC 100K B=3950 ±1% (Sunlord SDNT2012X104F3950FTF) | 0805 | C919175 | 1 |
| TH1  | (alt) 0603, fits 0805 pads, verified in stock | 0603 | C2892545 | 1 |

> Fix (Aug 18 2026): the original LCSC number **C917692 was wrong** — it matches an
> isolated DC-DC power module, not a thermistor. Replaced with **C919175**
> (Sunlord SDNT2012X104F3950FTF, 0805, 100K, B=3950, verified in stock) which
> matches the board footprint exactly. Previous alt candidates C143396/C145178
> are through-hole glass-bead types and do not fit the 0805 SMD pads.
| LED1 | Red LED (optional)           | 0805    | C2286        | 1   |
| R1   | 2.2kΩ 0805 (optional)       | 0805    | C17540       | 1   |
| J1   | JST-XH 2-pin header          | TH      | C157990      | 1   |
| J2   | Screw terminal 5.08mm 2-pin  | TH      | C84369       | 2   |

### External Hardware

| Item                     | Spec                      | Qty |
|--------------------------|---------------------------|-----|
| M3 × 10mm screws         | Socket head, stainless    | 4   |
| M3 washers               | Stainless                 | 4   |
| Aluminium build plate    | Ø 220 mm × 2–3 mm        | 1   |
| Thermal pad              | Ø 220 mm, 0.5 mm thick   | 1   |

## 4.2 Gerber Layer Mapping

| File              | Layer                    |
|-------------------|--------------------------|
| heated-bed.GBL    | Bottom Copper (heater)   |
| heated-bed.GTL    | Top Copper (hatch)       |
| heated-bed.GKO    | Board Outline            |
| heated-bed.GBS    | Bottom Solder Mask       |
| heated-bed.GTS    | Top Solder Mask          |
| heated-bed.GTO    | Top Silkscreen           |
| heated-bed.TXT    | NC Drill (Excellon)      |

Gerbers are pre-generated in `gerbers/1oz/` and `gerbers/2oz/`.

## 4.3 JLCPCB Manufacturing Check (2oz Variant)

| Rule                        | Design | JLCPCB Capability | Pass |
|-----------------------------|--------|---------------------|------|
| Min trace width             | 1.0 mm | 0.15 mm (2oz)      | ✅   |
| Min trace spacing           | 0.6 mm | 0.15 mm (2oz)      | ✅   |
| Min drill                   | 3.2 mm | 0.30 mm            | ✅   |
| Annular ring                | 1.4 mm | 0.25 mm rec.       | ✅   |
| Copper-to-edge              | 2.0 mm | 0.20 mm            | ✅   |
| Board size (Ø)              | 220 mm | 670×600 mm max     | ✅   |
| Solder mask bridge          | >0.5mm | 0.10 mm            | ✅   |
| Copper balancing            | Yes    | —                  | ✅   |

> **All checks pass** for JLCPCB standard capabilities.

## 4.4 Thermal Reliefs

Connector pads should use thermal relief (4-spoke, 0.5mm spoke width) when connected to large copper areas. The centre H+ pad at Ø 16mm is large enough for direct connection without thermal relief — the heater trace itself acts as the relief.

---

## Changelog

| Date       | Change                                        |
|------------|-----------------------------------------------|
| 2026-08-03 | v1.0 — Initial BOM (1oz only)                  |
| 2026-08-03 | v2.0 — Added 2oz variant, Gerber mapping       |
