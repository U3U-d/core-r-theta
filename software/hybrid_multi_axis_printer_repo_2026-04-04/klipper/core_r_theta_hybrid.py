"""
Best-effort Klipper kinematics scaffold for the hybrid Core-R-Theta machine.

This file preserves the math and config surface needed by the pipeline:

- logical axes: X, Y, Z, A, B
- differential carriage coupling:
    M1 = X + Y + k * B
    M2 = X - Y - k * B
- separate Z, A, and B step generation

Klipper's internal kinematics hooks vary slightly by branch. This module is
therefore written as an integration scaffold: the transform math is complete,
while the branch-specific stepper rail wiring may need small adjustments in the
target Klipper tree.
"""

from __future__ import annotations

import math


class CoreRThetaTransform:
    def __init__(self, belt_theta_coupling, m1_steps_per_mm, m2_steps_per_mm, z_steps_per_mm, a_steps_per_rad, b_steps_per_rad):
        self.k = belt_theta_coupling
        self.m1_steps_per_mm = m1_steps_per_mm
        self.m2_steps_per_mm = m2_steps_per_mm
        self.z_steps_per_mm = z_steps_per_mm
        self.a_steps_per_rad = a_steps_per_rad
        self.b_steps_per_rad = b_steps_per_rad

    def axes_to_motors(self, x, y, z, a, b):
        m1_mm = x + y + self.k * b
        m2_mm = x - y - self.k * b
        return {
            "m1_mm": m1_mm,
            "m2_mm": m2_mm,
            "z_mm": z,
            "a_rad": a,
            "b_rad": b,
            "m1_steps": m1_mm * self.m1_steps_per_mm,
            "m2_steps": m2_mm * self.m2_steps_per_mm,
            "z_steps": z * self.z_steps_per_mm,
            "a_steps": a * self.a_steps_per_rad,
            "b_steps": b * self.b_steps_per_rad,
        }

    def motors_to_axes(self, m1_mm, m2_mm, z_mm, a_rad, b_rad):
        x = 0.5 * (m1_mm + m2_mm)
        y = 0.5 * (m1_mm - m2_mm) - self.k * b_rad
        return (x, y, z_mm, a_rad, b_rad)


class CoreRThetaHybridKinematics:
    def __init__(self, toolhead, config):
        self.toolhead = toolhead
        self.config = config
        self.axes_min = [
            config.getfloat("min_x", -150.0),
            config.getfloat("min_y", -150.0),
            config.getfloat("min_z", 0.0),
            math.radians(config.getfloat("min_a_deg", -1_000_000.0)),
            math.radians(config.getfloat("min_b_deg", -90.0)),
        ]
        self.axes_max = [
            config.getfloat("max_x", 150.0),
            config.getfloat("max_y", 150.0),
            config.getfloat("max_z", 250.0),
            math.radians(config.getfloat("max_a_deg", 1_000_000.0)),
            math.radians(config.getfloat("max_b_deg", 90.0)),
        ]
        self.transform = CoreRThetaTransform(
            belt_theta_coupling=config.getfloat("belt_theta_coupling_mm_per_rad", 4.0),
            m1_steps_per_mm=config.getfloat("m1_steps_per_mm", 100.0),
            m2_steps_per_mm=config.getfloat("m2_steps_per_mm", 100.0),
            z_steps_per_mm=config.getfloat("z_steps_per_mm", 400.0),
            a_steps_per_rad=config.getfloat("a_steps_per_rad", 712.0),
            b_steps_per_rad=config.getfloat("b_steps_per_rad", 712.0),
        )
        self.last_position = [0.0, 0.0, 0.0, 0.0, 0.0]
        self.rails = []

    def get_steppers(self):
        return [rail.get_stepper() for rail in self.rails if hasattr(rail, "get_stepper")]

    def calc_position(self, stepper_positions):
        m1_mm = stepper_positions.get("stepper_m1", 0.0)
        m2_mm = stepper_positions.get("stepper_m2", 0.0)
        z_mm = stepper_positions.get("stepper_z", 0.0)
        a_rad = stepper_positions.get("stepper_a", 0.0)
        b_rad = stepper_positions.get("stepper_b", 0.0)
        return self.transform.motors_to_axes(m1_mm, m2_mm, z_mm, a_rad, b_rad)

    def set_position(self, newpos, homing_axes=()):
        self.last_position = list(newpos[:5])

    def clear_homing_state(self, clear_axes):
        return None

    def check_move(self, move):
        end_pos = move.end_pos[:5]
        for axis_index, (value, minimum, maximum) in enumerate(zip(end_pos, self.axes_min, self.axes_max)):
            if value < minimum or value > maximum:
                raise move.move_error(f"Axis {axis_index} out of range: {value}")

    def home(self, homing_state):
        raise RuntimeError(
            "Implement branch-specific homing here. The transform math is complete, "
            "but stepper rail setup and homing callbacks depend on the Klipper branch in use."
        )


def load_kinematics(toolhead, config):
    return CoreRThetaHybridKinematics(toolhead, config)
