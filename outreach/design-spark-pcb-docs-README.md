# Core-RTheta Heated Bed PCB — EasyEDA Spark submission package

This is the design package for the Core-RTheta 220 mm heated bed PCB,
submitted to the EasyEDA Spark / OSHWLab support program.

## What is this board

A 220 mm round heated bed for a 4-axis 3D printer (Core-RTheta). The heater
is a 50-turn Archimedean spiral on the bottom copper (2 oz variant: 3.86 ohm,
149 W at 24 V, 62.5% fill). The top copper carries a balancing hatch plus the
thermistor sense traces. One component: a 100K B=3950 NTC thermistor at the
board centre. Four M3 mounting holes on a 200 mm bolt circle.

## Files in this zip

| Path | What it is |
|------|------------|
| `easyeda/Core-RTheta-Heated-Bed-220mm.epro` | Current EasyEDA Pro project (openable in EasyEDA Pro) |
| `easyeda/versions/1.0.0/…` | Archived v1.0.0 project |
| `easyeda/versions/2.0.0/…` | Archived v2.0.0 project |
| `easyeda/versions/3.0.0/…` | Archived v3.0.0 project |
| `bom-cpl/2oz/…-BOM.csv` | Assembly BOM, 2oz variant (recommended) |
| `bom-cpl/2oz/…-CPL.csv` | Pick-and-place, 2oz variant |
| `bom-cpl/1oz/…-BOM.csv` | Assembly BOM, 1oz variant |
| `bom-cpl/1oz/…-CPL.csv` | Pick-and-place, 1oz variant |
| `bom-and-mfg.md` | Full BOM and manufacturing specification |

## BOM quick reference

The only SMT component is the thermistor:

| Designator | Value | Package | LCSC Part # |
|------------|-------|---------|-------------|
| TH1 | NTC 100K B=3950 (Sunlord SDNT2012X104F3950FTF) | 0805 | C919175 |

Placement: TH1 at board centre (110, 110), top layer, rotation 0, relative to
the bottom-left of the 220 mm outline (the outline spans exactly 0-220 in the
gerbers, so this holds in any coordinate convention).

## Recommended order config

- 2 layer, FR-4 TG150, 1.6 mm, 2 oz outer copper, HASL lead-free,
  matte black mask, white silkscreen, 5 boards.

## Notes

- The KiCad project (validated source, ERC/DRC clean) lives in the main repo
  at `electronics/heated-bed-pcb/kicad-project/2oz/`.
- The `.epro` is script-generated from the same geometry; open it in EasyEDA
  Pro and run DRC before using it as the working source.
