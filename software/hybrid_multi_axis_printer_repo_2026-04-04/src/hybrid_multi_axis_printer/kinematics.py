from __future__ import annotations

from dataclasses import dataclass

from .config import KinematicsConfig


@dataclass
class AxisState:
    x: float
    y: float
    z: float
    a: float
    b: float


@dataclass
class MotorState:
    m1_mm: float
    m2_mm: float
    z_mm: float
    a_rad: float
    b_rad: float
    m1_steps: float
    m2_steps: float
    z_steps: float
    a_steps: float
    b_steps: float


class HybridKinematics:
    def __init__(self, config: KinematicsConfig) -> None:
        self.config = config

    def inverse(self, axes: AxisState) -> MotorState:
        m1_mm = axes.x + axes.y + self.config.belt_theta_coupling_mm_per_rad * axes.b
        m2_mm = axes.x - axes.y - self.config.belt_theta_coupling_mm_per_rad * axes.b
        z_mm = axes.z
        a_rad = axes.a * self.config.a_gear_ratio
        b_rad = axes.b * self.config.b_gear_ratio

        m1_steps = m1_mm * self.config.m1_steps_per_mm
        m2_steps = m2_mm * self.config.m2_steps_per_mm
        z_steps = (z_mm / self.config.z_lead_mm_per_rev) * self.config.z_steps_per_rev * self.config.z_gear_ratio
        a_steps = a_rad * self.config.a_steps_per_rad
        b_steps = b_rad * self.config.b_steps_per_rad
        return MotorState(m1_mm, m2_mm, z_mm, a_rad, b_rad, m1_steps, m2_steps, z_steps, a_steps, b_steps)

    def forward(self, motors: MotorState) -> AxisState:
        b_axis = motors.b_rad / self.config.b_gear_ratio
        x_axis = 0.5 * (motors.m1_mm + motors.m2_mm)
        y_axis = 0.5 * (motors.m1_mm - motors.m2_mm) - self.config.belt_theta_coupling_mm_per_rad * b_axis
        z_axis = motors.z_mm
        a_axis = motors.a_rad / self.config.a_gear_ratio
        return AxisState(x=x_axis, y=y_axis, z=z_axis, a=a_axis, b=b_axis)

    def steps_to_motor_state(self, m1_steps: float, m2_steps: float, z_steps: float, a_steps: float, b_steps: float) -> MotorState:
        m1_mm = m1_steps / self.config.m1_steps_per_mm
        m2_mm = m2_steps / self.config.m2_steps_per_mm
        z_mm = (z_steps / (self.config.z_steps_per_rev * self.config.z_gear_ratio)) * self.config.z_lead_mm_per_rev
        a_rad = a_steps / self.config.a_steps_per_rad
        b_rad = b_steps / self.config.b_steps_per_rad
        return MotorState(m1_mm, m2_mm, z_mm, a_rad, b_rad, m1_steps, m2_steps, z_steps, a_steps, b_steps)
