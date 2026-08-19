# Changelog — Core-RTheta 220mm Heated Bed PCB

All notable changes to the EasyEDA Pro project. Each release is archived as a
standalone `.epro` in `versions/<version>/` (openable directly in EasyEDA Pro).

---

## [3.1.0] — 2026-08-18

### Changed
- **Board moved to the origin** — the board is now placed so the gerber outline
  spans exactly (0,0) to (220,220) mm (KiCad BOARD_OX=110, BOARD_OY=-110; the
  negative OY compensates for KiCad's Y-down vs gerber Y-up). The CPL
  coordinates (110, 110) therefore match the gerber-native origin as well as
  the outline-relative convention, so JLCPCB no longer reports the part as
  offset from the PCB.
- **Thermistor part corrected** — assembly BOM now carries LCSC C919175
  (Sunlord SDNT2012X104F3950FTF, 0805, 100K, B=3950, in stock) in the standard
  JLCPCB BOM template (pure ASCII, no encoding issues).

---

## [3.0.0] — 2026-08-09

### Added
- **TH+/TH− traces on F.Cu** — 1.0 mm traces route from the centre 0805 NTC pads
  straight down the middle, fan out at y = 92 mm, and terminate in **Ø 8 mm edge
  solder zones** at (±8, 100) — the same technique as the H+/H− heater zones.
- **No-net copper thermistor pads** — the NTC pads are now copper-graphic
  rectangles (with solder-mask + paste openings) instead of netted SMD pads, so
  the traces connect seamlessly and EasyEDA DRC stays clean.
- **Hatch corridor** — the F.Cu balancing hatch splits around the TH trace path
  instead of being removed, keeping the full ring on both sides.
- **H1–H4 mounting-hole references** on silkscreen.
- **Centred board** — the board is assembled at the canvas centre (was offset).
- **Fuse + connector in schematic** — schematic now documents the full circuit:
  J1 screw terminal (pins 1–4), F1 6.3 A fuse in the +24 V supply, R1 heater,
  TH1 NTC, +24 V/GND rails.

### Changed
- Silkscreen centre label updated to `TH (NTC)  H+ inner / H- outer`.

---

## [2.0.0] — 2026-08-09

### Added
- **Full-ring balancing hatch** — cross-hatch now covers the complete
  r = 10–90 mm ring (previously only a small central band).
- **H1–H4 silkscreen references** on the mounting holes.

### Changed
- Mounting holes and silkscreen labels refined.

---

## [1.0.0] — 2026-08-03

### Added
- Initial EasyEDA Pro project.
- **Heater spiral** — 50-turn Archimedean spiral on B.Cu, 1.0 mm trace,
  0.6 mm spacing (3.86 Ω, 149 W @ 24 V, 62.5% fill).
- **H+/H− solder pads** — centre pad + outer pad at the spiral end.
- **Thermistor pads** (TH / TH_GND) at centre on B.Cu.
- **Balancing hatch** (central band only, F.Cu).
- **4× M3 mounting holes** on Ø 200 mm BCD at 45°.
- **Schematic** — net description (H+, H−, TH, TH_GND).
