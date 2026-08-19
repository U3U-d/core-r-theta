# Video link
https://www.youtube.com/
(Placeholder. Add a 60 to 90 second video here: spin the CAD assembly, zoom into the rotating bed and tilting toolhead, then show the heated bed PCB. A screen recording of the CAD plus the PCB is enough, no talking required.)

# Project introduction
This project is Core-R-Theta, an open source 4 axis 3D printer. It started with a failed print. My old printer needed a mountain of support material for even slightly tricky overhangs, and every support was wasted filament plus hours of cleanup. So I decided to build a printer that does not have to print everything from the bottom up.

The idea is simple. Add a rotating bed, like a polar coordinate printer, and a rotating toolhead as a fourth axis. Instead of tilting the whole model or drowning it in supports, the printer changes its own orientation mid print, so an overhang gets printed from a good angle. It is a hybrid machine: a polar bed, a belt differential X/Y gantry, and a tilting toolhead. I designed every part in CAD, the heated bed is my own PCB design, and the whole project is documented openly.

# Project function
The machine is a hybrid 4 axis printer:
- X/Y motion from a belt differential. Two motors combine through belts, CoreXY style, so the motors stay off the moving gantry and the carriage stays light.
- A rotating polar bed driven by its own stepper through a 3:1 belt reduction, so the model can rotate under the toolhead.
- A rotating toolhead (theta axis) driven through the belt system, so the nozzle tilts and prints overhangs from multiple directions.
- A compact lead screw Z axis.

The whole point is less support material. Overhangs that normally need supports can instead be printed by rotating the bed or the toolhead into a better orientation. Build volume is about 250 x 250 x 250 mm.

# Project Parameters
- 4 axes: X/Y belt differential, Z lead screw (2 mm lead), polar bed (C axis), rotating toolhead (B/theta axis)
- GT2 belts and pulleys, MGN9 and MGN12 linear rails
- NEMA 17 steppers. X/Y at 80 steps/mm (GT2 2 mm pitch, 20T pulley, 200 steps per rev, 16x microstepping), Z at 1600 steps/mm, toolhead about 8.89 steps per degree
- BIQU H2 V2S direct drive extruder
- Custom 220 mm round heated bed PCB, designed in EasyEDA Pro and KiCad, gerbers and JLCPCB fabrication files ready, passed ERC and DRC
- Slip ring on the toolhead for continuous rotation, with a software rotation limit as a backup
- Klipper firmware on a SKR Mini E3 V3.0, custom kinematics for the hybrid motion
- Frame of 2020/2040 aluminum extrusions
- 24 V 350 W power supply
- Designed to fit a US$300 budget (Hack Club Macondo)

# Principle analysis (Hardware description)
The printer breaks into subsystems, and each one went through several iterations in CAD before the full assembly came together.

1. Frame and structure. 2020/2040 aluminum extrusions, laid out so the belt paths stay clean and every axis stays aligned.
2. Belt differential (X/Y). Instead of one motor per axis, two motors combine through belts. Same direction moves one axis, opposite direction moves the other. The final version is the third iteration: symmetrical belt path, fewer idlers, adjustable tensioners, and a central carriage on a linear rail.
3. Polar bed (C axis). A rotating platform on bearings, driven by a stepper through a 3:1 belt reduction. Concentricity is critical here. Any wobble shows up in every single layer, so the design uses a support bearing and tight mounting tolerances.
4. Rotating toolhead (B/theta axis). The nozzle tilts through a 40T pulley on the toolhead, driven by the belt differential. A slip ring carries the wiring so the head can keep rotating without tangling.
5. Z axis. A compact lead screw lift, designed to keep moving mass low.
6. Electronics. Custom 220 mm heated bed PCB, SKR Mini E3 V3.0, 24 V 350 W power supply. The bed PCB is the piece designed for this platform: round, sized to the polar bed, with the heater and thermistor layout done in EasyEDA Pro.

# Software code
The control side runs Klipper with custom kinematics for the belt differential and the rotational axes, plus a custom toolpath pipeline that turns an STL into multi axis G-code: volumetric analysis, geometry deformation, slicing, then inverse toolpath recovery back to machine coordinates.

https://github.com/U3U-d/core-r-theta
(Note: the repo is currently private. I can share access or publish the relevant parts before review.)

# Announcements
Lessons learned during design:
- Belt tension is everything on a differential. My first belt path was a mess of pulleys. The final one is symmetrical and easy to tension. Keep it simple.
- The polar bed must stay concentric. A slight bearing misalignment would wreck every layer, so I added a support bearing and tight tolerances.
- Wire management on a rotating toolhead is the classic trap. The slip ring fixes it, and I still keep a software rotation limit as a backup.
- The BOM and the CAD drifted apart at one point (an older export had a different toolhead and control board). The CAD now matches the journal and the BOM.
- Input shaping still needs accelerometer tuning once the machine is built.

# Assembling processes
No physical assembly yet, this is a design stage project. I will fill this section with photos and a step order once the build starts: frame, motion axes, polar bed, toolhead, electronics, wiring, calibration.

# Finished product display
No physical machine yet, the build has not started. I will add real photos here as soon as it is assembled. For now the design is fully modeled: CAD is in the repo, the BOM is finalized, and the heated bed PCB is ready to manufacture.

# Reproduction cost
Total: US$405.73

| Category | Item | Cost | Details |
|---|---|---|---|
| PCB | PCB1 | $20.00 | 220 mm round heated bed, 2-layer FR-4 TG150, matte black, JLCPCB prototype 5 pcs. Estimate. |
| Component | Component1 | $350.73 | Full build from bom/bom.csv, 29 items. Planned prices. |
| 3D Shell | 3D Shell1 | $35.00 | Filament for printed parts, about 2.5 kg PETG. Estimate. |
| SMT | SMT1 | $0.00 | Hand soldered, no assembly service. |
| Panel | Panel1 | $0.00 | No separate panels, case is 3D printed. |
| CNC | CNC1 | $0.00 | No custom CNC parts, off-the-shelf extrusion. |
| FA | FA1 | $0.00 | Self assembled. |

Note: the planned BOM sums to $350.73, over the US$300 target. Some rows are $0 or free with purchase, so the landed cost is uncertain. PCB and filament costs are estimates.
