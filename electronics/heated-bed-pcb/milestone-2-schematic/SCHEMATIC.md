# Milestone 2 — Schematic Design

## 2.1 Circuit Topology

The heated bed PCB is electrically simple. All "active" components reside on the printer's controller board; the bed PCB carries only passive elements.

### Net List

| Net Name    | Description                    | Connection          |
|-------------|--------------------------------|---------------------|
| H+          | Heater positive (24V)          | Controller → Bed    |
| H-          | Heater negative (GND return)   | Controller → Bed    |
| TH          | Thermistor signal              | Controller → Bed    |
| TH_GND     | Thermistor ground reference    | Controller → Bed    |
| BED_GND    | Bed frame ground (optional)    | Bed → Frame         |

### Schematic Diagram (ASCII)

```
                    ┌─────────────────────────────────────┐
                    │          HEATED BED PCB              │
                    │                                     │
    H+  ────────────┤─[ Heater Trace ~3.84Ω @ 20°C ]──────┤─── H-
                    │                                     │
    TH  ────────────┤─[ NTC 100K B=3950 ]─────────────────┤─── TH_GND
                    │                                     │
    BED_GND ────────┤─[ Optional frame ground pad ]───────┤
                    │                                     │
                    └─────────────────────────────────────┘
```

## 2.2 Component Selection

### C1: Heater Trace (PCB-integrated)

| Property          | Value                     |
|-------------------|---------------------------|
| Type              | Copper trace (resistive)  |
| Resistance (cold) | 3.84 Ω ± 5%               |
| Power Rating      | 150 W continuous          |
| Layer             | Bottom copper             |
| Copper Weight     | 1 oz (35 µm)              |
| Trace Width       | 1.0 mm                    |
| Trace Length      | ~7,800 mm                 |
| Current           | 6.25 A                    |
| Current Density   | ~6.25 A/mm² (safe)       |

### C2: Thermistor

| Property            | Value                           |
|---------------------|---------------------------------|
| Type                | NTC Thermistor                  |
| Resistance @ 25°C   | 100 kΩ                          |
| Beta Value (B)      | 3950 K (25/50°C or 25/85°C)     |
| Package             | 0805 SMD or through-hole glass bead |
| Placement           | Centre of bed                   |
| LCSC Candidates     | Search for "NTC 100K 3950"       |

**Recommended LCSC Parts:**

| Part #        | Package | Notes                          |
|---------------|---------|--------------------------------|
| C143396       | 0805    | SMD NTC 100K B=3950            |
| C919175       | 0805    | SMD NTC 100K B=3950 ±1% (Sunlord SDNT2012X104F3950FTF) |
| C145178       | TH      | Glass bead NTC 100K B=3950     |

> **Recommendation:** Use an 0805 SMD NTC soldered at centre. If centre is a mounting hole, place thermistor as close to centre as possible (r ≤ 5mm). For through-hole glass bead, provide two 1.0mm PTH pads.

### C3: LED Indicator (Optional)

| Property        | Value               |
|-----------------|---------------------|
| Type            | Red LED 0805        |
| Series Resistor | 2.2 kΩ (for 24V)    |
| LCSC LED        | C2286 or similar    |
| LCSC Resistor   | C17540 (2.2k 0805)  |

> The LED lights when heater is powered — useful for visual confirmation. Optional; populate only if desired.

## 2.3 Connector Pads

Provide large through-hole pads for high-current heater connections:

| Pad         | Drill  | Outer Diameter | Connection |
|-------------|--------|----------------|-------------|
| H+          | 1.3 mm | 3.0 mm         | Heater +    |
| H-          | 1.3 mm | 3.0 mm         | Heater -    |
| TH          | 1.0 mm | 2.2 mm         | Thermistor  |
| TH_GND      | 1.0 mm | 2.2 mm         | Thermistor GND |
| BED_GND     | 2.5 mm | 5.0 mm         | M3 ground screw |

Solder pads should be exposed (no solder mask) with thermal relief spoke connections.

## 2.4 ERC (Electrical Rules Check)

Since this PCB has only passive components (no ICs, no polarity-sensitive parts), the ERC is straightforward:

| Rule                       | Status |
|----------------------------|--------|
| Unconnected nets           | Check  |
| Power/ground short         | Check  |
| Single pin nets            | OK     |
| Pin type mismatches        | N/A    |

**ERC Checklist:**
- [ ] Heater trace continuous (no opens) — verified by DRC
- [ ] Thermistor pads not shorted
- [ ] No copper islands
- [ ] All pads have net assignments

## 2.5 EasyEDA Schematic Implementation

In EasyEDA Pro:

1. Create new schematic sheet
2. Place these symbols:
   - `H+` and `H-` pads → use generic "Connector" or custom pad symbol
   - `TH` and `TH_GND` pads → generic connector
   - Heater resistor → custom symbol or "RES" with value 3.84Ω
   - Thermistor → "NTC" symbol with value "100K B=3950"
3. Connect nets as shown in §2.1
4. Annotate schematic
5. Run ERC
6. Export netlist to PCB

> **Note:** The heater is a PCB-integrated trace, not a discrete component. In EasyEDA, represent it as a resistor symbol with value "3.84Ω / PCB TRACE" connected between H+ and H- pads. The actual trace geometry is defined in the PCB layout, not the schematic.

---

## Changelog

| Date       | Change                                    |
|------------|-------------------------------------------|
| 2026-08-03 | Initial Milestone 2 — schematic design     |

## Remaining Tasks

- [ ] Confirm LCSC part availability for thermistor
- [ ] Create custom EasyEDA symbols if standard ones don't match
- [ ] Implement schematic in EasyEDA Pro

## Risk Assessment

| Risk                        | Severity | Mitigation                              |
|-----------------------------|----------|-----------------------------------------|
| Wrong thermistor B value    | High     | Verify with controller firmware; 3950 is common for Marlin/Klipper |
| SMD thermistor delamination | Low      | Use through-hole glass bead for better thermal coupling to PCB |
| Heater trace open circuit   | Medium   | Test continuity before assembly; DRC validates no trace breaks |
