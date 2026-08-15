# Kinematics

**Status: PARTIALLY IMPLEMENTED / NOT TESTED.** The math is documented in the
journal and implemented in the software pipeline, but no firmware config for
the physical machine exists yet, and nothing has been run on hardware.

This document is the single authoritative source for coordinate systems and
kinematics. It deliberately separates what is **verified from files** from
what is **claimed in the journal** from what is **unresolved**.

---

## 1. Machine layout (agreed by CAD, journal, and BOM)

Four degrees of freedom:

| Axis | Motion | Drive |
|---|---|---|
| X/Y | planar toolhead motion | belt **differential** gantry (2 steppers, T-bot/CoreXY-like) |
| Z | vertical toolhead/bed motion | leadscrew (mechanism disputed, see §7) |
| Bed rotation | rotating build platform about vertical | separate stepper + belt reduction |
| Tool rotation | toolhead tilt about radial-plane axis | shared with the X/Y differential |

The bed is ~220 mm diameter; target build volume ~250×250×250 mm.

## 2. Coordinate systems

Four frames must not be conflated:

1. **Model frame** — the input STL's coordinates.
2. **Deformed frame** — the pipeline's geometry after the printability-field
   deformation (`software/…/deformation.py`). Planar slicing happens here.
3. **Machine/logical frame** — the axes emitted to firmware
   (`X Y Z A B` in the pipeline; `X Y Z θ + bed` in the journal).
4. **Physical frame** — the actual nozzle pose in space (position + tilt).

The pipeline flow is: model → deform → slice → inverse-map → machine axes.

## 3. Axis naming — UNRESOLVED (pick one and delete the others)

| Source | Bed rotation | Tool rotation | Notes |
|---|---|---|---|
| Joshua Bird's RRF config | `C` | `B` | `M669 K0` 4-axis vs `M669 K7` polar |
| Your journal / BOM | "polar/A" | `θ` | "C-axis rotating bed", "B-axis rotation" in the old BOM |
| Software pipeline | `A` | `B` | `A = atan2(y, x)`, `B = surface-normal tilt` |

Until this is settled, no firmware config or G-code contract can be final.

## 4. Belt differential (X/Y)

Journal form (CoreXY-style):

```
X = (A + B) / 2
Y = (A − B) / 2
```

where A and B are the two gantry steppers. Same direction → one axis;
opposite → the other.

Pipeline form (with tool-tilt coupling `k`, default 4.0 mm/rad):

```
M1 = X + Y + k·B
M2 = X − Y − k·B
```

so the differential also carries the tool-rotation component. Source:
`software/…/kinematics.py` (implemented, unit-tested round-trip only).

**Step resolution (journal calc):** GT2 2 mm pitch, 20T pulley → 40 mm/rev;
(200 steps × 16 µsteps) / 40 mm = **80 steps/mm**.
Status: DOCUMENTED, NOT hardware-verified.

## 5. Tool rotation (B/θ)

- Driven through the same differential (assembly has `X/B Belt Pulleys Mount`,
  `X/B Idlers Front Mount`).
- Journal: **3200 steps / 360° ≈ 8.89 steps/deg**; software limits **±180°**
  until a slip ring is integrated.
- BOM/assembly: a **40T GT2 pulley "connected to the nozzle"** and a **16T**
  motor pulley → 40:16 = **2.5:1** if that is the tool stage. The 8.89 steps/deg
  and 2.5:1 statements are not yet reconciled against each other.

## 6. Polar bed (C/A) — the reduction question

The journal gives **two conflicting numbers** and the CAD gives a third:

| Evidence | Ratio | Implied step resolution |
|---|---|---|
| Journal text ("3:1 belt reduction") | 3:1 | ~0.0375°/step |
| Journal image caption ("84:16t") | 84:16 = 5.25:1 | ~0.0214°/step |
| Main assembly pulleys (40T + 16T) | 40:16 = 2.5:1 | ~0.045°/step |

**Result: UNRESOLVED.** What the files show:

- The main assembly drives the bed with a **"C Axis 405mm GT2 Belt"** around
  3D-printed parts (`C Axis Main Body`, `C Axis Middle Hub`, `C Axis Top Hub`)
  and a `Round Bed Mount`. The driven tooth count is embedded in a printed part,
  not a named COTS pulley, so it cannot be read from STEP metadata.
- Standalone pulleys in `cad/stl/` are 20T HTD3, 22T GT2, 56T GT2, 60T GT2,
  48T GT2 (DeadAxleHub), and 92T HTD3 (DeadAxleHub). **None is 84T**, and none
  of these appear in the main assembly.
- A geometric tooth-count on the STLs was attempted and was not reliable enough
  to trust (noisy facets), so it is not used as evidence.

**Action required from you:** open the Onshape/Fusion source and read the tooth
counts of (a) the pulley on the C-axis driven stage and (b) the motor pulley.
Report them and this section becomes definitive.

Wiring limits the bed to 0–360°; the final BOM adds a slip ring.

## 7. Z axis — CONTRADICTION

| Source | Mechanism | Steps/mm |
|---|---|---|
| Journal | NEMA 17 **linear** stepper, 2 mm lead | 1600 |
| Main assembly STEP | **TR8x8 300 mm** leadscrew + T8 nut + coupler + NEMA 17 | 400 |

These are different mechanisms (integrated linear stepper vs leadscrew+coupler).
The journal describes the linear stepper as a deliberate choice, but the full
assembly export contains a TR8x8. **Confirm which is current**; they cannot both
be the machine.

## 8. Step-resolution summary

| Axis | Value | Status |
|---|---|---|
| X/Y | 80 steps/mm | DOCUMENTED (journal), NOT TESTED |
| Z | 1600 (2 mm lead) **or** 400 (8 mm lead) | CONTRADICTED, see §7 |
| Tool θ | ~8.89 steps/deg | DOCUMENTED (journal), NOT TESTED |
| Bed | ~0.0375°/step (3:1) — disputed | UNRESOLVED, see §6 |

## 9. Forward / inverse kinematics (software pipeline, THEORETICAL)

`software/…/kinematics.py` defines the logical→motor map (inverse):

```
M1 = X + Y + k·B          k = belt_theta_coupling_mm_per_rad (4.0)
M2 = X − Y − k·B
Z_steps = (Z / lead) · steps_per_rev · gear
A_steps = A · steps_per_rad
B_steps = B · steps_per_rad
```

and motor→logical (forward):

```
X = (M1 + M2) / 2
Y = (M1 − M2) / 2 − k·B
```

In the toolpath stage, the bed angle is recovered as `A = atan2(y, x)` and the
tool tilt from the surface normal projected into the radial plane
(`software/…/toolpath.py`). Status: IMPLEMENTED in code; round-trip unit test
exists; NOT validated against the physical machine.

## 10. Machine modes (reference, from Bird's RRF config)

Bird's `third_party/` firmware defines two modes worth mirroring in Klipper:

- **4-axis mode** (`to4axis.g`): `M584 C0 Z4 X1 B2 E3`, `M669 K0` with a custom
  axis matrix; uses inverse-time feedrate (`G93`) because rotary and linear axes
  are treated together.
- **Polar mode** (`topolar.g`): `M584 Y0 Z4 X1:2 U1 V2 E3`, `M669 K7`; the two
  `U/V` motors of the differential map to radius and tool rotation.

Your Klipper config will need the equivalent decision (custom kinematics class
vs `[corexy]`-style approximation), documented before any G-code is trusted.

## 11. Singularities and limits

- **Bed-center singularity:** at r ≈ 0, `A = atan2(y, x)` is undefined. The
  pipeline falls back to `radial_fallback_x` for the tool-tilt direction.
- **Tool tilt limits:** ±70° in the pipeline defaults; ±180° in the journal.
- **Bed travel:** 0–360° wiring-limited (pre-slip-ring).
- **Toolhead wiring:** the single most cited mechanical risk in the journal.

## 12. Blocker list (must resolve before firmware/G-code are trusted)

1. Polar bed driven/motor pulley tooth counts (3:1 vs 84:16 vs 40:16).
2. Z mechanism: linear stepper (2 mm) vs TR8x8 leadscrew (8 mm).
3. Toolhead: SV06 extruder (in assembly) vs BIQU H2 V2S (journal/BOM).
4. Controller: Fly E3 Pro V3 (in assembly) vs SKR Mini E3 V3.0 (journal/BOM).
5. Axis letters for bed and tool.

## 13. Verified vs not

- **VERIFIED (from files):** main assembly contains a 220 mm bed, slip ring,
  `C Axis 405mm GT2 Belt`, 40T + 16T pulleys, X/B differential mounts, TR8x8
  Z leadscrew, Fly E3 Pro V3, S-350-24 PSU, and an SV06-family extruder.
- **DOCUMENTED (journal, not hardware-validated):** 80 steps/mm X/Y, 8.89
  steps/deg θ, 3:1 bed reduction, ±180° tool limit, 250 mm cube volume.
- **THEORETICAL (pipeline):** deformation-based inverse mapping, `A = atan2`,
  surface-normal tool tilt, feed planning.
- **NOT TESTED:** everything physical — no build exists yet.
