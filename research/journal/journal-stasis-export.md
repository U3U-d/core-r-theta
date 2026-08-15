# Core-R-Theta — Hack Club Journal (Stasis export)

> Saved verbatim from the export you pasted on 2026-08-15. This is your own
> writing; I have not changed the prose. Order is Stasis "Timeline" order
> (newest first). Images were stripped by the export and are marked `[image]`.
> The per-entry work dates live in `Fallout_Compatible_Journal.md` and
> `JOURNAL.md` (March–April 2026); this export re-dates every entry to
> Jul 6, 2026, which is likely the Stasis migration date, not the work date.

---

## BOM Optimization and Final Approval — 6h

As I moved from full system design to the budgeting and procurement process, I reviewed my BOM with a new perspective. Early in the design process, I prioritized performance and future capabilities, selecting high-end components like the BIQU H2 V2S extruder and Volcano-style hotend extension to support advanced angle printing. At that time, my focus was on maximizing the system's theoretical capabilities. However, after completing firmware integration and validating the full mechanical design, my priorities changed. The challenge was no longer defining what the printer could do, but rather ensuring it could be reliably built within the US$300 funding limit. This forced me to reconsider my earlier component choices.

I was inspired to seriously re-evaluate my design. I realized that some high-performance upgrades weren't necessary to achieve my main objective: reducing print support through controlled rotational speed (θ-axis). Since this functionality depends primarily on motion accuracy and dynamic control, so I focused on optimizing the motion system rather than the extrusion system. Consequently, I prioritized components that directly impact accuracy and reliability. These include the MGN linear rails, the GT2 belt system, and a stable, well-supported control board. Additionally, I downplayed or eliminated non-essential components, such as the extended melt zone hotend and larger power supply options, assuming these could be added later as modular upgrades. In parallel, I addressed known deficiencies in my design. I made some targeted improvements to address these issues. For example, I added slip rings to enable continuous rotation of the toolhead, eliminating previous obstacles caused by wire tangles. I also incorporated toothed idlers to improve belt engagement and stability, as well as to ensure adequate thermal performance during printing. A cooling fan was also installed. This process reinforced an important engineering principle: a successful prototype need not maximize performance in every area, but rather must focus on core functionality, reliability, and feasibility. Advanced features should be designed as modular upgrades rather than as initial requirements. The final BOM reflects this principle. It represents a balanced system that maintains the critical performance needed to validate my multi-axis printing concept while meeting budget constraints.

[image]

---

## BOM Selection and Approval Process — 4h

The development of my 3D printer began with careful component selection to balance cost, performance, and manufacturability. I began by defining the key requirements: a rigid frame, precise motion control, lightweight direct-drive extrusion, and compatibility with angled printing mechanics. From there, I researched individual subsystems, including motion, extrusion, electronics, and structural hardware. For extrusion, I chose the BIQU H2 V2S because it offers a lightweight direct-drive solution, improves filament control, and reduces inertia during high speeds. To support advanced printing angles, I added a volcano-style nozzle system and an extended melt zone extruder to improve flow stability. In the motion system, I chose NEMA 17 stepper motors for their reliability and standard use in desktop printers. Linear motion was provided by MGN9 and MGN12 rails, which offer higher precision than wheel-based systems. Belt-driven components using GT2 pulleys and timing belts were selected to ensure smooth and synchronous motion. The control system is built around the SKR Mini E3 V3.0 board due to strong community support. A 24V 350W power supply was selected. After comparing multiple vendors and pricing options, the final BOM was approved based on affordability, availability, and system compatibility, resulting in a functional and cost-efficient prototype design.

[image]

---

## Component Selection Using Reference BOM — 2h

In this session, I refined my Bill of Materials into a more realistic and final component selection. This process was relatively short because a lot of long-term planning and decisions had already been made in my previous journals. Rather than selecting individual parts, I focused on ensuring compatibility, reliability, and performance across the entire system.

One key learning from this process was how important it is to use proven components. I realized that not everything needs to be designed from scratch. For the motion system, I ensured the use of MGN linear rails and the GT2 belt system. These are widely used in high-performance printers for their accuracy and stability.

For the frame, I ultimately chose a combination of 2020 and 2040 aluminum extrusions. This provides a good balance between rigidity and modularity. For the extrusion system, I selected a BIQU H2 V2S extruder. This is especially important due to the added complexity of the θ-axis.

I also standardized small but important hardware. This includes fasteners, T-nuts, bearings, and pulleys. While these parts are often overlooked, they are essential for a reliable build. Referencing a structured BOM helped ensure that all components are compatible. Using a structured BOM ensured that all components are compatible with each other. It also made the system more realistic to source and assemble.

(here are some tests of the slicer I was working on previously and also something extra 🤫)

[image]

---

## Firmware Implementation & System Integration (Final) — 6.5h

Today was one of the most important phases of my project: the transition from theoretical firmware planning to actual implementation. This phase required me to transform my mechanical system into a functional control system, where every movement of the printer is defined through code and configuration rather than just physical design.

Unlike standard 3-axis printers, my system features an additional rotational degree of freedom (θ-axis) and a belt differential system for X/Y movement. This meant that the firmware was no longer limited to simply connecting motors to axes, but also had to define the relationship between motors and movement.

**Initial Firmware Setup (X/Y/Z Validation)** — I started by setting up a basic environment with Klipper and configuring the three main axes (X, Y, Z). This included: stepper motor pin mapping, steps per millimeter (based on belt pitch and pulley teeth for X/Y, lead screw pitch for Z), endstop logic and homing direction, and acceleration and velocity limits.

For X/Y: GT2 belt (2 mm pitch), 20-tooth pulley → 40 mm per revolution, 200 steps/rev motor → 16× microstepping gives **(200 × 16) / 40 = 80 steps/mm**.

For Z, with a 2 mm lead screw: **(200 × 16) / 2 = 1600 steps/mm**.

**Integrating the Rotational Axis (θ)** — After validating the 3-axis movement, I added the rotational axis. This required defining an additional stepper in Klipper and treating it as a fourth axis (A or custom axis). Key ideas: defining rotational movement in degrees instead of distance, setting limits (e.g. −180° to +180°) so the wires don't get tangled, and mapping stepper rotation to angular displacement. This gives **3200 steps / 360° ≈ 8.89 steps per degree**. I implemented software-based rotation limits as a temporary safeguard until a slip ring system is integrated.

**Belt Differential System (Main Challenge)** — My system relies on combined motor inputs: both motors in the same direction → movement on one axis; motors in opposite directions → movement on the other axis. This is similar to CoreXY kinematics: **X = (A + B) / 2, Y = (A − B) / 2**, where A and B are motor rotations. Synchronization of both motors is essential for every movement.

**Movement Control and Stability** — Acceleration limits, jerk/square corner velocity, and input shaping (important because of the lightweight T-bot gantry, belt elasticity, and rotating toolhead inertia).

**Testing Strategy** — single-axis tests → dual-axis coordination (differential behavior) → rotational axis tests → full system movement (X/Y/Z/θ).

**Key Achievements** — fully configured 4-axis firmware (X, Y, Z, θ), precise steps/mm and movement calibration, rotational axis with safe limits, differential movement mapping, stable modular firmware base.

**Challenges** — belt differential requires precise tensioning, rotational axis limited by wiring (no slip ring), input shaping not yet fully tuned, coordinated movement increases error accumulation.

[image]

---

## Firmware Integration & θ-Axis — 3h

Main goal: move from CAD to a buildable, firmware-ready system, defining control logic for the 4-axis printer with a focus on the rotational toolhead (θ-axis).

I looked into Klipper because it has a host-based architecture and can handle hybrid motion. I paid attention to: stepper/pin mapping, kinematic definitions for mixed motion, input shaping, and macro-based customization. I made the firmware development modular: check basic X/Y/Z motion → integrate the θ-axis on its own → sync all axes in custom kinematics.

[image]

---

## Firmware Initialization & Goal Setting — 2h

My first day exploring the software side, laying out firmware goals and shifting from mechanical design to figuring out the "brain" of the printer. I compared Klipper vs Marlin and decided Klipper is best for my hybrid setup due to its flexibility, host-based computation, and input shaping.

Must-have: 4 axes (X, Y, Z, θ/A), custom kinematics or the ability to simulate them, reliable stepper control and synchronization, endstop/homing for all axes, basic safety (thermal runaway, shutdown controls). Performance: input shaping, smooth coordinated motion, high microstepping. Later: custom kinematics tuning, toolhead rotation control integration, sensor integration, emergency stop / manual override.

[image]

---

## Design Validation & Failure Analysis (Pre-Prototype Testing) — 3h

I am finished the design portion of the project and now shifting toward validating whether the system will function reliably from Onshape to the real world. While my CAD model now represents a complete and cohesive system, it is critical to identify potential points of failure now instead of halfway through the build.

Three main issues: motion accuracy, mechanical stress, and system reliability — amplified by the additional axis. The polar rotating axis is critical: any misalignment in the bearing system or pulley could introduce wobble that would affect every layer. Mitigation: secondary bearing support and tighter tolerances. The belt differential is complex and relies on precise belt tension; I added adjustable belt tensioners and refined the belt path. The rotating toolhead (θ-axis) adds wiring and inertia concerns; without a slip ring, exceeding the rotation maximum could tangle or damage wires. Plan: extensive single-subsystem testing of the rotating toolhead before full assembly, plus a control board with an emergency power-cut button.

[image]

---

## Finalizing the Full Assembly (Last Stretch) — 6h

This session transitioned from designing individual subsystems to finalizing them into one unified assembly. My first assembly had spatial conflicts and component-interfacing problems — it felt like three separate printers glued together rather than one engineered machine. After many iterations I refined the placement of key components: aligned the polar belt system with the frame, repositioned the belt differential and gantry to reduce belt-routing complexity, and kept the Z-axis integration compact. I adjusted mounting strategies, simplified interfaces, and kept motors, rails, and belts accessible for maintenance. The final layout balances compactness with functionality while leaving room for iteration.

[image]

---

## Development of a Belt Differential System — 6.5h

Initial concept came from exploring how to create a differential using belts instead of gears, so the stepper motors can stay away from the rotating extruder.

Stage 1 (conceptual belt routing): a complex belt path around multiple pulleys — overly complicated, hard to manage and assemble, more idlers increased friction, hard to keep consistent tension. Lesson: belt systems perform best when simple, symmetrical, and easy to tension.

Stage 2 (simplification and structural integration): reduced pulley count, added a central carriage block. Better, but belt routing still subpar with uneven tension risk. Lesson: structural alignment matters and minimizing unnecessary components.

Stage 3 (final belt differential): clean, efficient, symmetrical belt differential integrated with a linear rail carriage; fewer idlers, better idler positioning, improved mounting for the stepper-driven pulley, idler bearings, and carriage. Result: rigid, precise, reliable. It closely resembles CoreXY, where motion comes from the interaction of multiple belts rather than independent axes.

A belt differential combines the motion of two motors to produce movement in multiple directions: same direction → one axis; opposite directions → a different axis. Final motion is determined by the relationship between the two inputs, not a single motor per direction.

[image]

---

## Z-Axis — Perfect on the first go!?!? — 4h

Full steam ahead in CAD — I fully landed and finished the Z-axis design on the first try. The design was loosely based on the Z-axis of my Bambu A1 Mini, but I removed the unnecessary plastic coverings to keep a lighter moving assembly and improve responsiveness. I incorporated the Z-axis with the electronics case — fewer separate mounting interfaces, less hardware, better rigidity, and preserved compactness.

My favorite part was the NEMA 17 linear stepper motor: instead of a traditional leadscrew + coupler setup, the linear stepper integrates the leadscrew directly into the motor, reducing alignment issues and eliminating coupler backlash. Assuming a 2 mm lead and 1.8° step angle (200 steps/rev), that is 0.01 mm per full step and 0.000625 mm per microstep at 16× microstepping — more than enough for fine layer heights.

[image]

---

## Polar Axis Finalization — 4.5h

I finalized the polar axis, locking down the first configuration that was larger and easier to repair and adjust. I also found a clever way to custom-manufacture my own buildplate as a PCB build plate — that is the only part of the polar axis not yet complete. I briefly considered a 3D-printed gearbox to increase stepper torque, but realized it would only reduce print speeds without contributing to the design. Now I can move on to the Y-Theta axis with the belt differential.

[image]

---

## Polar Axis design stage — 6h

First session focused on CAD, combining mathematical validation with CAD exploration. I calculated that a **3:1 belt reduction** gives the right mix of torque and precision (**~0.0375° per step**) for the polar axis. I came up with two configurations: (1) modular and accessible, separating components for maintenance/tensioning/upgrades — chosen; (2) compact, with motor and belt tucked under the rotating bed. I focused on the belt path, pulley alignment, and bearing support system, since the rotating plate must stay stable and concentric.

One issue: rotation is limited by wiring (0–360° range before wires twist). To address this I considered a slip ring, which would allow continuous 360°+ rotation.

[image]

---

## Component Selection & BOM Finalization — 4h

A turning point where I locked down components. I finalized 2020 and 2040 extrusions for rigidity/modularity, MGN rails to reduce play and improve precision, a lead screw Z-axis, and GT2 belt-driven X/Y and θ (the rotating nozzle) via the belt differential. I found the BIQU H2 V2S extruder for its compact lightweight direct-drive design. For control, I was leaning toward a Klipper-compatible board for faster iteration, tuning, and input shaping. I also locked in generic hardware (screws, T-nuts, brackets, power).

[image]

---

## Concept Lock-In & Expanding the Design Scope — 6.5h

A clearer, focused vision: a polar-coordinate 3D printer combined with a T-bot style gantry system and a rotating toolhead — a bed that rotates, plus a connected system for the toolhead's side-to-side and rotational movement.

Key question: where should rotation happen to best reduce supports and improve overhang printing? I landed on a rotating toolhead, because supports are only required when a printer must print an overhang, and printing from directions other than bottom-to-top best negates that.

I settled on a **250×250×250 mm** build volume and 2020 aluminum extrusions. Rough CAD showed the belt differential moving/rotating both the A axis and the fourth axis with just two stepper motors, plus a direct-drive polar printbed idea.

[image]

---

## Design Stage Session — 6h

First day of concrete work: research to turn rough ideas into a clear design direction, motivated by a failed print's excessive supports and poor overhang handling. I compared Cartesian vs Polar, then CoreXY, T-bot, and hybrid kinematics. The T-bot gantry stood out for lightness and speed; concerns were belt stretch, vibration, and input shaping. I also researched Klipper vs Marlin for advanced motion and vibration compensation, and went down a Bambu-style sensor/automation rabbit hole before slimming down to a hybrid Cartesian system with a rotational axis.

Feature list — Must-haves: 4th axis (rotational bed or toolhead) for reduced supports; hybrid Cartesian X/Y/Z motion; rigid frame; automatic bed leveling (probe); reliable firmware (Klipper support); basic thermal/safety protections. Maybes: T-bot/lightweight gantry; input shaping; filament runout; modular design. Experimental: clog/extrusion monitoring; camera/failure detection.

[image]

---

## Attached: GitHub comment by @Bolado (May 29, 2025)

> Started 4Axis 3d Printer — this version is my CAD "Core R Theta Build - Standard" with some modifications.
>
> I shared my Onshape link in an issue; I improved the STEP with real parts and later branched to a printed base (much more solid). Most parts printed in ASA on my enclosed TV06. I didn't deviate much from the original BOM: SV06 toolhead, 15 euros PCB heated bed with slip ring, 1504S steppers from OMC, Fly E3 V2 board with 2209s. Next steps: finish the C situation, get everything running, design a cooling solution, and maybe double-shear the toolhead (the B/toolhead shaft structure is not very stable/rigid).
>
> Original Onshape project: https://cad.onshape.com/documents/145a561fa0708031fc59dce6/w/331db64840b847b58d217cbb/e/5fef6e10718c7e4dbfe557d5
> Branch (printed base): https://cad.onshape.com/documents/145a561fa0708031fc59dce6/w/6ec9eada671ba7e27e659e7b/e/5fef6e10718c7e4dbfe557d5

(This comment is from Joshua Bird's Core R-Theta repo and is included because it is the
Onshape lineage of the design.)
