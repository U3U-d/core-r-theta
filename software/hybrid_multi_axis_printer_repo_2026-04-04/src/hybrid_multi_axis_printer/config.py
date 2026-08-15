from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class VolumeConfig:
    voxel_pitch_mm: float = 2.0
    max_tetrahedra: int = 30000
    prefer_delaunay: bool = False
    bottom_tolerance_mm: float = 1.2
    search_candidates: int = 20


@dataclass
class DeformationConfig:
    layer_height_mm: float = 0.3
    phi_scale: float | None = None
    smoothness_weight: float = 12.0
    xy_anchor_weight: float = 18.0
    z_anchor_weight: float = 24.0
    identity_weight: float = 2.0
    lateral_warp_strength: float = 0.35
    fixed_weight: float = 1_000_000.0
    min_volume_ratio: float = 0.05


@dataclass
class SlicerConfig:
    engine: str = "synthetic"
    executable: str | None = None
    profile_path: str | None = None
    extra_args: list[str] = field(default_factory=list)
    layer_height_mm: float = 0.3
    extrusion_width_mm: float = 0.45
    filament_diameter_mm: float = 1.75
    flow_multiplier: float = 1.0
    print_speed_mm_min: float = 1500.0
    travel_speed_mm_min: float = 4500.0
    nozzle_temp_c: int = 215
    bed_temp_c: int = 60
    retract_length_mm: float = 0.8
    retract_speed_mm_min: float = 1800.0


@dataclass
class OrientationConfig:
    mode: str = "surface_normal"
    max_tilt_deg: float = 70.0
    min_tilt_deg: float = -70.0
    smoothing_alpha: float = 0.35
    nozzle_offset_mm: float = 42.0
    tangent_blend: float = 0.35
    radial_fallback_x: float = 1.0


@dataclass
class MotionConfig:
    segment_length_mm: float = 0.8
    max_translational_speed_mm_s: float = 120.0
    max_translational_accel_mm_s2: float = 1200.0
    max_a_speed_deg_s: float = 180.0
    max_b_speed_deg_s: float = 90.0
    jerk_limit_mm_s: float = 12.0
    rotation_weight_mm_per_deg: float = 0.25
    rotary_smoothing_alpha: float = 0.35
    min_feed_mm_min: float = 300.0
    retract_feed_mm_min: float = 1800.0


@dataclass
class CollisionConfig:
    enabled: bool = True
    nozzle_length_mm: float = 42.0
    nozzle_radius_mm: float = 0.8
    cone_half_angle_deg: float = 12.0
    clearance_mm: float = 0.8
    bed_z_mm: float = 0.0
    axial_samples: int = 6
    angular_samples: int = 8
    tip_exclusion_mm: float = 1.5
    max_reorientation_deg: float = 25.0
    candidate_count: int = 11


@dataclass
class KinematicsConfig:
    belt_theta_coupling_mm_per_rad: float = 4.0
    m1_steps_per_mm: float = 100.0
    m2_steps_per_mm: float = 100.0
    z_lead_mm_per_rev: float = 8.0
    z_steps_per_rev: float = 3200.0
    a_steps_per_rad: float = 712.0
    b_steps_per_rad: float = 712.0
    a_gear_ratio: float = 1.0
    b_gear_ratio: float = 1.0
    z_gear_ratio: float = 1.0
    backlash_xy_mm: float = 0.0
    backlash_a_rad: float = 0.0
    backlash_b_rad: float = 0.0


@dataclass
class PipelineConfig:
    volume: VolumeConfig = field(default_factory=VolumeConfig)
    deformation: DeformationConfig = field(default_factory=DeformationConfig)
    slicer: SlicerConfig = field(default_factory=SlicerConfig)
    orientation: OrientationConfig = field(default_factory=OrientationConfig)
    motion: MotionConfig = field(default_factory=MotionConfig)
    collision: CollisionConfig = field(default_factory=CollisionConfig)
    kinematics: KinematicsConfig = field(default_factory=KinematicsConfig)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "PipelineConfig":
        return cls(
            volume=VolumeConfig(**payload.get("volume", {})),
            deformation=DeformationConfig(**payload.get("deformation", {})),
            slicer=SlicerConfig(**payload.get("slicer", {})),
            orientation=OrientationConfig(**payload.get("orientation", {})),
            motion=MotionConfig(**payload.get("motion", {})),
            collision=CollisionConfig(**payload.get("collision", {})),
            kinematics=KinematicsConfig(**payload.get("kinematics", {})),
        )

    @classmethod
    def from_json(cls, path: str | Path) -> "PipelineConfig":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(payload)
