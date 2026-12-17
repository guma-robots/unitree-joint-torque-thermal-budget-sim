"""Reference actuator thermal and power profiles for Unitree platforms.

Values represent lumped planning baselines for joint load margin, steady-state
winding temperature rise, and single-battery endurance estimation.
"""

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class RobotThermalProfile:
    name: str
    body_mass_kg: float
    max_recommended_payload_kg: float
    rated_peak_torque_nm: float
    nominal_unloaded_rms_nm: float
    pack_wh: float
    system_base_w: float
    actuator_copper_base_w: float
    thermal_r_c_per_w: float
    thermal_tau_min: float
    warn_coil_c: float
    reject_coil_c: float
    notes: str


ROBOT_THERMAL_PROFILES: Dict[str, RobotThermalProfile] = {
    "g1-edu": RobotThermalProfile(
        name="g1-edu",
        body_mass_kg=35.0,
        max_recommended_payload_kg=3.0,
        rated_peak_torque_nm=120.0,
        nominal_unloaded_rms_nm=42.0,
        pack_wh=421.2,
        system_base_w=65.0,
        actuator_copper_base_w=260.0,
        thermal_r_c_per_w=0.50,
        thermal_tau_min=14.0,
        warn_coil_c=75.0,
        reject_coil_c=95.0,
        notes="Unitree G1 EDU humanoid: ~2h light indoor walk; high-duty 50Hz choreography or >40C raises knee/ankle coil temp.",
    ),
    "go2-edu": RobotThermalProfile(
        name="go2-edu",
        body_mass_kg=15.0,
        max_recommended_payload_kg=8.0,
        rated_peak_torque_nm=45.0,
        nominal_unloaded_rms_nm=16.5,
        pack_wh=432.0,
        system_base_w=42.0,
        actuator_copper_base_w=175.0,
        thermal_r_c_per_w=0.46,
        thermal_tau_min=12.0,
        warn_coil_c=75.0,
        reject_coil_c=95.0,
        notes="Unitree Go2 EDU quadruped with 15,000 mAh long-endurance pack.",
    ),
    "b2-industrial": RobotThermalProfile(
        name="b2-industrial",
        body_mass_kg=60.0,
        max_recommended_payload_kg=40.0,
        rated_peak_torque_nm=360.0,
        nominal_unloaded_rms_nm=115.0,
        pack_wh=2268.0,
        system_base_w=95.0,
        actuator_copper_base_w=230.0,
        thermal_r_c_per_w=0.22,
        thermal_tau_min=22.0,
        warn_coil_c=78.0,
        reject_coil_c=98.0,
        notes="Unitree B2 heavy industrial quadruped built for high payload and >4h patrol missions.",
    ),
    "r1-a7": RobotThermalProfile(
        name="r1-a7",
        body_mass_kg=25.0,
        max_recommended_payload_kg=2.0,
        rated_peak_torque_nm=85.0,
        nominal_unloaded_rms_nm=30.0,
        pack_wh=144.4,
        system_base_w=45.0,
        actuator_copper_base_w=160.0,
        thermal_r_c_per_w=0.44,
        thermal_tau_min=11.0,
        warn_coil_c=72.0,
        reject_coil_c=92.0,
        notes="Unitree R1 compact humanoid (~1h nominal runtime per pack).",
    ),
}


TASK_PROFILES: Dict[str, Dict[str, float]] = {
    "idle_stand": {"torque_mult": 0.42, "power_mult": 0.45, "airflow_cooling": 1.15},
    "flat_walk": {"torque_mult": 0.72, "power_mult": 0.85, "airflow_cooling": 0.92},
    "show_50hz": {"torque_mult": 0.86, "power_mult": 1.05, "airflow_cooling": 0.88},
    "stairs_slope": {"torque_mult": 1.05, "power_mult": 1.25, "airflow_cooling": 0.85},
    "heavy_patrol": {"torque_mult": 1.12, "power_mult": 1.35, "airflow_cooling": 0.84},
}


def get_thermal_profile(name: str) -> RobotThermalProfile:
    key = name.strip().lower()
    if key not in ROBOT_THERMAL_PROFILES:
        valid = ", ".join(sorted(ROBOT_THERMAL_PROFILES.keys()))
        raise ValueError(f"Unknown robot profile '{name}'. Choose from: {valid}")
    return ROBOT_THERMAL_PROFILES[key]
