# Kinematics

This file is where I keep the coordinate systems and the motion math. The
status right now: the math is written down in my journal and implemented in
the software pipeline, but there is no working firmware config for the
physical machine yet, and none of it has run on hardware.

Every claim below is tagged with where it came from, so nothing gets
presented as more certain than it is.

## 1. The machine

Four degrees of freedom, agreed on by the CAD, the journal, and the BOM.

| Axis | Motion | Drive |
|---|---|---|
| X/Y | planar toolhead motion | belt differential gantry, two steppers, CoreXY style |
| Z | vertical motion | leadscrew, but which kind is disputed, see section 7 |
| Bed | build platform rotates about vertical | separate stepper plus belt reduction |
| Tool | toolhead tilts in the radial plane | shared with the X/Y differential |

Bed is about 220 mm diameter. Target build volume is 250x250x250 mm.

## 2. Coordinate systems

There are four frames and they are not the same thing.

1. Model frame, the input STL coordinates.
2. Deformed frame, the geometry after the printability field deformation in
   `software/.../deformation.py`. Planar slicing happens here.
3. Machine frame, the axes the firmware receives. The pipeline emits X Y Z A
   B. The journal writes X Y Z plus theta and the bed.
4. Physical frame, where the nozzle actually is and which way it points.

The pipeline flow is model, then deform, then slice, then inverse map, then
machine axes.

## 3. Axis naming, still open

Different sources name the rotary axes differently. This has to get settled
before any firmware or G-code contract is final.

| Source | Bed rotation | Tool rotation | Notes |
|---|---|---|---|
| Bird's RRF config | C | B | M669 K0 4 axis vs M669 K7 polar |
| My journal and BOM | polar or A | theta | older BOM said C for bed, B for tool |
| Software pipeline | A | B | A = atan2(y, x), B = surface normal tilt |

## 4. Belt differential, X/Y

Journal form, CoreXY style:

```
X = (A + B) / 2
Y = (A - B) / 2
```

where A and B are the two gantry motors. Same direction moves one axis,
opposite direction moves the other.

Pipeline form, with a tool tilt coupling k that defaults to 4.0 mm per radian:

```
M1 = X + Y + k*B
M2 = X - Y - k*B
```

so the differential also carries the tool rotation part. Source:
`software/.../kinematics.py`. It has a round trip unit test and nothing more.

Steps per mm from the journal: GT2 belt at 2 mm pitch, 20 tooth pulley, so 40
mm per rev. That is (200 steps x 16 microsteps) / 40 = 80 steps per mm. Not
checked on hardware.

Note the assembly and BOM use 16 tooth pulleys, which would be 100 steps per
mm. The journal says 20 tooth. See section 8.

## 5. Tool rotation

Driven through the same differential. The assembly has X/B belt pulley mounts
and X/B idler mounts.

Journal numbers: 3200 steps per rev over 360 degrees is about 8.89 steps per
degree. Software limit of 180 degrees either way until a slip ring goes in.

The BOM and assembly show a 40T pulley on the nozzle and a 16T on the motor,
which is 2.5:1 if that is the tool stage. That has not been reconciled with
the 8.89 steps per degree number yet.

## 6. Polar bed, and the reduction question

The journal gives two numbers and the CAD gives a third, so this is still
open.

| Evidence | Ratio | Step size |
|---|---|---|
| Journal text, 3:1 belt reduction | 3:1 | about 0.0375 deg/step |
| Journal image caption, 84:16t | 5.25:1 | about 0.0214 deg/step |
| Main assembly pulleys, 40T + 16T | 2.5:1 | about 0.045 deg/step |

What the files actually show:

- The assembly drives the bed with a "C Axis 405mm GT2 Belt" around printed
  parts called C Axis Main Body, C Axis Middle Hub, and C Axis Top Hub, plus a
  Round Bed Mount. The driven tooth count lives inside a printed part, so it
  cannot be read from STEP metadata.
- The standalone pulleys in cad/stl are 20T HTD3, 22T GT2, 56T GT2, 60T GT2,
  48T GT2, and 92T HTD3. None is 84T, and none of them show up in the main
  assembly.
- I tried counting teeth from the STL geometry with a script. The result was
  too noisy to trust, so I am not using it as evidence.

To close this I need the tooth counts from the Onshape or Fusion source: the
pulley on the C axis stage and the motor pulley.

The bed is limited to 0 to 360 degrees by the wiring. The final BOM adds a
slip ring.

## 7. Z axis, contradiction

| Source | Mechanism | Steps per mm |
|---|---|---|
| Journal | NEMA 17 linear stepper, 2 mm lead | 1600 |
| Assembly STEP | TR8x8 300 mm leadscrew plus coupler plus NEMA 17 | 400 |

These are different machines. The journal treats the linear stepper as the
deliberate choice, but the full assembly export has a TR8x8. One of them has
to be wrong or outdated.

## 8. Step resolution summary

| Axis | Value | Status |
|---|---|---|
| X/Y | 80 steps/mm | from journal, not tested. 16T would be 100. |
| Z | 1600 or 400 | contradicted, see section 7 |
| Tool | about 8.89 steps/deg | from journal, not tested |
| Bed | about 0.0375 deg/step at 3:1 | disputed, see section 6 |

## 9. Forward and inverse kinematics in the pipeline

`software/.../kinematics.py` maps logical axes to motors, inverse:

```
M1 = X + Y + k*B      k = belt_theta_coupling_mm_per_rad, default 4.0
M2 = X - Y - k*B
Z_steps = (Z / lead) * steps_per_rev * gear
A_steps = A * steps_per_rad
B_steps = B * steps_per_rad
```

and motors back to axes, forward:

```
X = (M1 + M2) / 2
Y = (M1 - M2) / 2 - k*B
```

In the toolpath stage the bed angle comes from `A = atan2(y, x)` and the tool
tilt from the surface normal projected into the radial plane. That is in
`software/.../toolpath.py`. It is implemented and has a round trip test, but
it has never been compared against the real machine.

## 10. Machine modes, from Bird's config

Bird's third party firmware has two modes worth copying in Klipper.

- 4 axis mode in `to4axis.g`: `M584 C0 Z4 X1 B2 E3`, `M669 K0` with a custom
  axis matrix, using inverse time feedrate (G93) because rotary and linear
  axes move together.
- Polar mode in `topolar.g`: `M584 Y0 Z4 X1:2 U1 V2 E3`, `M669 K7`. The two
  U/V motors of the differential map to radius and tool rotation.

My Klipper config will need the same decision, a custom kinematics class
instead of a stock corexy.

## 11. Singularities and limits

- At bed center, r is about 0, so A = atan2(y, x) is undefined. The pipeline
  falls back to radial_fallback_x for the tool tilt direction.
- Tool tilt is clipped to 70 degrees either way in the pipeline defaults, but
  the journal says 180.
- Bed travel is 0 to 360 degrees until the slip ring.
- Toolhead wiring is the risk the journal calls out most.

## 12. Blockers before firmware or G-code is trusted

1. Bed driven and motor pulley tooth counts. 3:1 vs 84:16 vs 40:16.
2. Z mechanism. Linear stepper 2 mm vs TR8x8 8 mm.
3. Toolhead. SV06 extruder in the assembly vs BIQU H2 V2S in the BOM.
4. Controller. Fly E3 Pro V3 in the assembly vs SKR Mini E3 V3.0 in the BOM.
5. Axis letters for bed and tool.

## 13. What is verified and what is not

- Verified from files: the main assembly has a 220 mm bed, a slip ring, a C
  Axis 405mm GT2 belt, 40T and 16T pulleys, X/B differential mounts, a TR8x8
  Z leadscrew, a Fly E3 Pro V3, an S-350-24 PSU, and an SV06 family extruder.
- From the journal, not hardware checked: 80 steps/mm X/Y, 8.89 steps per
  degree for the tool, 3:1 bed reduction, 180 degree tool limit, 250 mm cube
  volume.
- Theoretical, from the pipeline: the deformation based inverse map, A =
  atan2, surface normal tool tilt, and feed planning.
- Not tested: all of the physical stuff. There is no build yet.
