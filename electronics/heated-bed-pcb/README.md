# 220mm Circular Heated Bed PCB — Core-RΘ Printer

**CAD Platform:** EasyEDA Pro  
**Manufacturing:** JLCPCB  
**Component Source:** LCSC  

## Project Overview

A 220 mm diameter circular heated bed PCB for a custom Core-RΘ (polar/rotary) 3D printer.  
The bed rotates around its center (θ-axis), requiring symmetric heater trace layout and central or edge-routed power connections.

## Key Parameters

| Parameter          | Value        |
|--------------------|--------------|
| Bed Diameter       | 220 mm       |
| Bed Area           | ~380 cm²     |
| Operating Voltage  | 24V DC       |
| Target Power (cold)| ~150 W       |
| Heater Resistance  | ~3.8 Ω       |
| Copper Weight      | 1 oz (35 µm) |
| Max Temperature    | 110°C        |
| PCB Material       | FR-4 TG 150  |
| Thickness          | 1.6 mm       |

## EasyEDA Pro Project (open this in EasyEDA Pro)

| File | Version | Notes |
|---|---|---|
| `Core-RTheta-Heated-Bed-220mm.epro` | **3.0.0** (current) | Full design: spiral + full-ring hatch + TH± traces to edge solder zones + H1–H4 + fuse/connector schematic |
| `versions/1.0.0/…epro` | 1.0.0 | Initial release (spiral + pads + central-band hatch) |
| `versions/2.0.0/…epro` | 2.0.0 | Full-ring hatch + H1–H4 references |
| `versions/3.0.0/…epro` | 3.0.0 | Current design (identical to the top-level `.epro`) |

Version history: [CHANGELOG.md](CHANGELOG.md) · Regenerate all: `python generate_epro.py`

## Milestones

1. [Milestone 1 — Requirements & Specifications](milestone-1-specs/)
2. [Milestone 2 — Schematic Design](milestone-2-schematic/)
3. [Milestone 3 — PCB Layout](milestone-3-pcb/)
4. [Milestone 4 — Manufacturing Outputs](milestone-4-manufacturing/)
5. [Milestone 5 — Design Review & Final](milestone-5-review/)
