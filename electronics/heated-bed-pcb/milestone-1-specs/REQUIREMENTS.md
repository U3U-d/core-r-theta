# Milestone 1 — Requirements & Specifications (v2.0)

## 1.1 Mechanical Constraints

| Parameter                | Value              | Notes                                      |
|--------------------------|--------------------|--------------------------------------------|
| Outer Diameter           | 220.0 mm           | Circular PCB                               |
| Usable Heater Diameter   | ~180.0 mm          | r=10mm to r=90mm annulus                   |
| PCB Thickness            | 1.6 mm             | Standard FR-4                              |
| Copper Layers            | 2                  | Bottom=heater, Top=balancing hatch         |
| Material                 | FR-4 TG 150        | Rated for 150°C continuous                 |
| Mounting Holes           | 4 × M3 (3.2mm)     | On 200mm BCD, at 45°/135°/225°/315°       |
| Board Edge Clearance     | 2.0 mm             | Copper-to-edge                             |

## 1.2 Electrical Requirements

- **Supply voltage:** 24V DC
- **Target power:** ~150 W (cold)
- **Target resistance:** ~3.84 Ω @ 20°C
- **Heated area:** ~254 cm² (annulus r=10–90mm)
- **Power density (cold):** ~0.59 W/cm²

## 1.3 Two Design Variants

### Variant A: 1oz Copper (Standard)

| Parameter              | Value          |
|------------------------|----------------|
| Copper thickness       | 35 µm (1 oz)   |
| Trace width            | 1.0 mm         |
| Trace spacing          | 2.2 mm         |
| Pitch                  | 3.2 mm         |
| Number of turns        | 25             |
| Trace length           | 7.85 m         |
| **Fill factor**        | **31.2%**      |
| Resistance (cold)      | 3.86 Ω         |
| Current (cold)         | 6.22 A         |
| Power (cold)           | 149 W          |
| Current density        | 177.7 A/mm²    |

### Variant B: 2oz Copper (High Fill) — **RECOMMENDED**

| Parameter              | Value          |
|------------------------|----------------|
| Copper thickness       | 70 µm (2 oz)   |
| Trace width            | 1.0 mm         |
| Trace spacing          | 0.6 mm         |
| Pitch                  | 1.6 mm         |
| Number of turns        | 50             |
| Trace length           | 15.71 m        |
| **Fill factor**        | **62.5%**      |
| Resistance (cold)      | 3.86 Ω         |
| Current (cold)         | 6.22 A         |
| Power (cold)           | 149 W          |
| Current density        | 88.8 A/mm²     |

> **Recommendation: Variant B (2oz)** provides 2× better fill factor for more uniform heating, half the current density for improved reliability, and the tighter 0.6 mm spacing is well within JLCPCB's 0.15 mm minimum.

## 1.4 Hot Performance (Both Variants)

At 100°C (TCR α = 0.00393/°C, ΔT = 80°C):

$$R_{\text{hot}} = 3.86 \times (1 + 0.00393 \times 80) = 5.07\ \Omega$$
$$P_{\text{hot}} = \frac{24^2}{5.07} = 114\ \text{W}$$
$$I_{\text{hot}} = \frac{24}{5.07} = 4.73\ \text{A}$$

## 1.5 Thermistor

| Parameter        | Value                    |
|------------------|--------------------------|
| Type             | NTC 100kΩ (β=3950)       |
| Package          | 0805 SMD (or TH bead)    |
| Placement        | Centre (x=0, y=0)        |
| LCSC Candidates  | C919175 (Sunlord SDNT2012X104F3950FTF, in stock), C2892545 (0603 alt, in stock) |

## 1.6 Copper Balancing

A cross-hatch copper pour on the top layer compensates for the bottom-heavy heater spiral. This prevents board warpage during heating.

| Parameter        | Value           |
|------------------|-----------------|
| Hatch trace width| 0.5 mm          |
| Hatch grid pitch | 2.5 mm          |
| Coverage area    | r=10mm to r=90mm|
| Electrical       | Floating (isolated) |

---

## Changelog

| Date       | Change                                           |
|------------|--------------------------------------------------|
| 2026-08-03 | v1.0 — Initial specifications (1oz only)          |
| 2026-08-03 | v2.0 — Added 2oz variant, copper hatch, Gerbers   |

## Remaining Tasks

- [ ] Validate 2oz copper availability and pricing at JLCPCB
- [ ] Thermal simulation to verify fill factor adequacy
- [ ] Prototype and measure actual resistance

## Risk Assessment

| Risk                           | Severity | Mitigation                                   |
|--------------------------------|----------|----------------------------------------------|
| Low fill factor (1oz: 31%)     | Medium   | Use 2oz variant (62.5%) or aluminium plate    |
| 2oz cost premium               | Low      | ~$5–10 extra per batch; justified by quality  |
| TCR reduces hot power          | Low      | 114W hot still adequate for 110°C            |
| Trace open circuit             | Low      | DRC validates continuity; multimeter test     |
