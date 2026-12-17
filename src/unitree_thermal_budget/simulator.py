"""Lumped joint torque, winding thermal rise, and battery endurance simulator."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import math
from typing import Any, Dict, List, Optional

from .profiles import RobotThermalProfile, TASK_PROFILES, get_thermal_profile


@dataclass
class ThermalBudgetReport:
    robot_profile: str
    task_mode: str
    payload_kg: float
    duty_cycle: float
    ambient_c: float
    estimated_rms_torque_nm: float
    torque_load_ratio: float
    total_draw_w: float
    effective_pack_wh: float
    estimated_runtime_min: float
    steady_coil_temp_c: float
    time_to_warn_min: Optional[float]
    status: str  # PASS | WARN | REJECT
    warnings: List[str] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_text(self) -> str:
        t_warn = f"{self.time_to_warn_min:.1f} min" if self.time_to_warn_min is not None else "never (below warn ceiling)"
        lines = [
            f"Unitree Torque & Thermal Budget [{self.status}]",
            f"  Model / Task     : {self.robot_profile} | {self.task_mode} | payload={self.payload_kg:.2f} kg | duty={self.duty_cycle:.2f}",
            f"  Ambient / Coil   : ambient={self.ambient_c:.1f} C -> steady coil={self.steady_coil_temp_c:.1f} C (time to warn: {t_warn})",
            f"  Torque / Power   : est_rms={self.estimated_rms_torque_nm:.1f} Nm ({self.torque_load_ratio * 100:.1f}% peak) | draw={self.total_draw_w:.1f} W",
            f"  Battery Budget   : {self.effective_pack_wh:.1f} Wh effective -> {self.estimated_runtime_min:.1f} min runtime",
        ]
        for w in self.warnings:
            lines.append(f"  [WARN]   {w}")
        for r in self.reject_reasons:
            lines.append(f"  [REJECT] {r}")
        return "\n".join(lines)


def _ambient_battery_factor(ambient_c: float) -> float:
    """Estimate Li-ion usable capacity derating vs 25C nominal."""
    if ambient_c < 15.0:
        # Linear cold penalty (~0.72% per degree below 15C, floored at 0.55)
        return max(0.55, 1.0 - 0.0072 * (15.0 - ambient_c))
    if ambient_c > 35.0:
        # High-ambient safety & BMS throttling penalty (~0.6% per degree above 35C)
        return max(0.75, 1.0 - 0.006 * (ambient_c - 35.0))
    return 1.0


def simulate_budget(
    profile_name: str,
    *,
    task_mode: str = "flat_walk",
    payload_kg: float = 0.0,
    duty_cycle: float = 0.80,
    ambient_c: float = 25.0,
) -> ThermalBudgetReport:
    """Run deterministic torque load, coil steady-state temperature, and runtime checks."""
    prof: RobotThermalProfile = get_thermal_profile(profile_name)
    mode_key = task_mode.strip().lower()
    if mode_key not in TASK_PROFILES:
        valid = ", ".join(sorted(TASK_PROFILES.keys()))
        raise ValueError(f"Unknown task_mode '{task_mode}'. Choose from: {valid}")
    task = TASK_PROFILES[mode_key]

    for label, val in (("payload_kg", payload_kg), ("duty_cycle", duty_cycle), ("ambient_c", ambient_c)):
        if not math.isfinite(val):
            raise ValueError(f"{label} must be finite (got {val}).")

    if payload_kg < 0.0:
        raise ValueError("payload_kg must be >= 0.")
    if duty_cycle <= 0.0 or duty_cycle > 1.0:
        raise ValueError("duty_cycle must be in (0.0, 1.0].")
    if ambient_c < -30.0 or ambient_c > 60.0:
        raise ValueError("ambient_c must be within operating envelope [-30.0, 60.0] C.")

    payload_scale = (1.0 + payload_kg / prof.body_mass_kg) ** 1.05
    est_rms_nm = prof.nominal_unloaded_rms_nm * payload_scale * task["torque_mult"]
    torque_ratio = est_rms_nm / prof.rated_peak_torque_nm

    # Relative scaling around nominal unloaded flat-walk RMS torque baseline
    baseline_rms = prof.nominal_unloaded_rms_nm * TASK_PROFILES["flat_walk"]["torque_mult"]
    mech_ratio = max(0.35, est_rms_nm / baseline_rms)
    act_draw_w = prof.actuator_copper_base_w * (mech_ratio ** 1.35) * duty_cycle * task["power_mult"]
    total_draw_w = prof.system_base_w + act_draw_w

    cap_factor = _ambient_battery_factor(ambient_c)
    effective_wh = prof.pack_wh * cap_factor
    runtime_min = (effective_wh / total_draw_w) * 60.0

    # Hot-spot actuator share (~30% of total motor losses); airflow scales cooling
    hot_joint_loss_w = act_draw_w * 0.30
    eff_r = prof.thermal_r_c_per_w * task["airflow_cooling"]
    delta_t_ss = hot_joint_loss_w * eff_r
    steady_coil_c = ambient_c + delta_t_ss

    time_to_warn: Optional[float] = None
    if steady_coil_c > prof.warn_coil_c and delta_t_ss > 0.0:
        if ambient_c >= prof.warn_coil_c:
            time_to_warn = 0.0
        else:
            frac = (prof.warn_coil_c - ambient_c) / delta_t_ss
            if 0.0 < frac < 1.0:
                time_to_warn = -prof.thermal_tau_min * math.log(1.0 - frac)

    warnings: List[str] = []
    reject_reasons: List[str] = []

    if payload_kg > prof.max_recommended_payload_kg:
        reject_reasons.append(
            f"Payload {payload_kg:.1f} kg exceeds {prof.name} recommended ceiling ({prof.max_recommended_payload_kg:.1f} kg)."
        )

    if torque_ratio >= 0.85:
        reject_reasons.append(
            f"Estimated RMS torque {est_rms_nm:.1f} Nm is {torque_ratio * 100:.1f}% of rated peak; high actuator stall/saturation risk."
        )
    elif torque_ratio >= 0.65:
        warnings.append(f"High joint load ratio ({torque_ratio * 100:.1f}% of peak); reduce slope or payload.")

    if steady_coil_c >= prof.reject_coil_c:
        reject_reasons.append(
            f"Steady-state coil {steady_coil_c:.1f} C >= {prof.reject_coil_c:.1f} C cutoff limit at {ambient_c:.1f} C ambient; schedule cool-down intervals or cut duty cycle."
        )
    elif steady_coil_c >= prof.warn_coil_c:
        warnings.append(
            f"Steady-state coil {steady_coil_c:.1f} C >= {prof.warn_coil_c:.1f} C derating zone (warn reached in ~{time_to_warn or 0.0:.1f} min)."
        )

    if ambient_c < 0.0:
        warnings.append(
            f"Sub-zero ambient {ambient_c:.1f} C reduces usable battery Wh to {cap_factor * 100:.0f}% (pre-warm packs >= 10 C indoors)."
        )
    elif ambient_c >= 40.0:
        warnings.append(
            f"High ambient {ambient_c:.1f} C reduces battery ceiling to {cap_factor * 100:.0f}% and accelerates coil thermal throttling."
        )

    status = "REJECT" if reject_reasons else ("WARN" if warnings else "PASS")

    return ThermalBudgetReport(
        robot_profile=prof.name,
        task_mode=mode_key,
        payload_kg=round(payload_kg, 2),
        duty_cycle=round(duty_cycle, 2),
        ambient_c=round(ambient_c, 1),
        estimated_rms_torque_nm=round(est_rms_nm, 2),
        torque_load_ratio=round(torque_ratio, 4),
        total_draw_w=round(total_draw_w, 2),
        effective_pack_wh=round(effective_wh, 2),
        estimated_runtime_min=round(runtime_min, 1),
        steady_coil_temp_c=round(steady_coil_c, 1),
        time_to_warn_min=round(time_to_warn, 1) if time_to_warn is not None else None,
        status=status,
        warnings=warnings,
        reject_reasons=reject_reasons,
    )


def format_sweep_markdown(
    profile_name: str,
    *,
    task_mode: str = "flat_walk",
    payload_kg: float = 0.0,
    duty_cycle: float = 0.80,
    temps_c: Optional[List[float]] = None,
) -> str:
    """Sweep ambient temperatures and render a Markdown planning comparison table."""
    temps = temps_c if temps_c is not None else [-10.0, 25.0, 45.0]
    lines = [
        f"## Ambient Sweep — `{profile_name}` (`{task_mode}`, payload `{payload_kg:.1f} kg`, duty `{duty_cycle:.2f}`)",
        "",
        "| Ambient | Steady Coil | Time to Warn | Est. Draw | Runtime | Status |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for temp in temps:
        rep = simulate_budget(
            profile_name,
            task_mode=task_mode,
            payload_kg=payload_kg,
            duty_cycle=duty_cycle,
            ambient_c=float(temp),
        )
        t_warn = f"{rep.time_to_warn_min:.1f} min" if rep.time_to_warn_min is not None else "—"
        lines.append(
            f"| `{rep.ambient_c:.1f} C` | `{rep.steady_coil_temp_c:.1f} C` | `{t_warn}` | `{rep.total_draw_w:.1f} W` | `{rep.estimated_runtime_min:.1f} min` | **{rep.status}** |"
        )
    return "\n".join(lines)
