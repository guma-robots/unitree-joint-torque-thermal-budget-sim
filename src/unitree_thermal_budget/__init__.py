"""Public exports for unitree_thermal_budget."""

from .profiles import ROBOT_THERMAL_PROFILES, RobotThermalProfile, TASK_PROFILES, get_thermal_profile
from .simulator import ThermalBudgetReport, format_sweep_markdown, simulate_budget

__all__ = [
    "ROBOT_THERMAL_PROFILES",
    "RobotThermalProfile",
    "TASK_PROFILES",
    "ThermalBudgetReport",
    "format_sweep_markdown",
    "get_thermal_profile",
    "simulate_budget",
]
__version__ = "1.0.0"
