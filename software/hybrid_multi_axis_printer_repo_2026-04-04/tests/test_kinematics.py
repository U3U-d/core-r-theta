from hybrid_multi_axis_printer.config import KinematicsConfig
from hybrid_multi_axis_printer.kinematics import AxisState, HybridKinematics


def test_kinematics_round_trip():
    config = KinematicsConfig(belt_theta_coupling_mm_per_rad=5.0)
    kinematics = HybridKinematics(config)
    axes = AxisState(x=42.0, y=-6.5, z=15.2, a=1.3, b=-0.4)
    motors = kinematics.inverse(axes)
    recovered = kinematics.forward(motors)

    assert recovered.x == axes.x
    assert abs(recovered.y - axes.y) < 1e-9
    assert recovered.z == axes.z
    assert recovered.a == axes.a
    assert recovered.b == axes.b
