"""Unit tests for unitree-thermal-sim."""

import json
import math
from pathlib import Path
import tempfile
import unittest

from unitree_thermal_budget.cli import main as cli_main
from unitree_thermal_budget.simulator import format_sweep_markdown, simulate_budget


class TestUnitreeThermalBudget(unittest.TestCase):
    def test_g1_indoor_flat_walk_passes(self) -> None:
        rep = simulate_budget("g1-edu", task_mode="flat_walk", payload_kg=0.0, duty_cycle=0.80, ambient_c=25.0)
        self.assertEqual(rep.status, "PASS")
        self.assertLess(rep.steady_coil_temp_c, 75.0)
        self.assertGreater(rep.estimated_runtime_min, 80.0)
        self.assertIsNone(rep.time_to_warn_min)

    def test_dubai_45c_show_50hz_triggers_thermal_warning(self) -> None:
        rep = simulate_budget("g1-edu", task_mode="show_50hz", payload_kg=1.0, duty_cycle=0.90, ambient_c=45.0)
        self.assertEqual(rep.status, "WARN")
        self.assertGreaterEqual(rep.steady_coil_temp_c, 75.0)
        self.assertIsNotNone(rep.time_to_warn_min)

    def test_excess_payload_and_hot_heavy_patrol_rejected(self) -> None:
        rep = simulate_budget("g1-edu", task_mode="heavy_patrol", payload_kg=5.5, duty_cycle=1.0, ambient_c=45.0)
        self.assertEqual(rep.status, "REJECT")
        self.assertTrue(any("Payload" in r for r in rep.reject_reasons))
        self.assertTrue(any("coil" in r.lower() for r in rep.reject_reasons))

    def test_nordic_subzero_reduces_battery_runtime(self) -> None:
        warm = simulate_budget("go2-edu", task_mode="flat_walk", ambient_c=25.0)
        cold = simulate_budget("go2-edu", task_mode="flat_walk", ambient_c=-10.0)
        self.assertEqual(cold.status, "WARN")
        self.assertLess(cold.effective_pack_wh, warm.effective_pack_wh)
        self.assertLess(cold.estimated_runtime_min, warm.estimated_runtime_min)

    def test_b2_heavy_patrol_20kg_within_limits(self) -> None:
        rep = simulate_budget("b2-industrial", task_mode="heavy_patrol", payload_kg=20.0, duty_cycle=0.80, ambient_c=25.0)
        self.assertNotEqual(rep.status, "REJECT")
        self.assertGreater(rep.estimated_runtime_min, 150.0)

    def test_r1_runtime_baseline(self) -> None:
        rep = simulate_budget("r1-a7", task_mode="flat_walk", payload_kg=0.0, duty_cycle=0.75, ambient_c=25.0)
        self.assertEqual(rep.status, "PASS")
        self.assertGreater(rep.estimated_runtime_min, 40.0)

    def test_invalid_inputs_fail_closed(self) -> None:
        with self.assertRaises(ValueError):
            simulate_budget("g1-edu", ambient_c=math.nan)
        with self.assertRaises(ValueError):
            simulate_budget("g1-edu", payload_kg=-1.0)
        with self.assertRaises(ValueError):
            simulate_budget("g1-edu", duty_cycle=1.2)
        with self.assertRaises(ValueError):
            simulate_budget("g1-edu", ambient_c=70.0)
        with self.assertRaises(ValueError):
            simulate_budget("g1-edu", task_mode="backflip")

    def test_unknown_profile_raises(self) -> None:
        with self.assertRaises(ValueError):
            simulate_budget("unknown-bot")

    def test_sweep_markdown_contains_all_temps(self) -> None:
        md = format_sweep_markdown("g1-edu", task_mode="show_50hz", temps_c=[-10.0, 25.0, 45.0])
        self.assertIn("-10.0 C", md)
        self.assertIn("25.0 C", md)
        self.assertIn("45.0 C", md)

    def test_cli_sim_json_and_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_p = Path(tmp) / "sim.json"
            rc = cli_main(["sim", "--profile", "g1-edu", "--ambient-c", "25", "--format", "json", "--out", str(out_p)])
            self.assertEqual(rc, 0)
            payload = json.loads(out_p.read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "PASS")

        self.assertEqual(cli_main(["sim", "--profile", "g1-edu", "--ambient-c", "45", "--task", "show_50hz"]), 0)
        self.assertEqual(cli_main(["sim", "--profile", "g1-edu", "--ambient-c", "45", "--task", "show_50hz", "--strict"]), 2)
        self.assertEqual(cli_main(["sim", "--profile", "g1-edu", "--payload-kg", "6.0", "--ambient-c", "45"]), 1)

    def test_cli_sweep_and_demo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            md_p = Path(tmp) / "sweep.md"
            rc = cli_main(["sweep", "--profile", "go2-edu", "--temps", "-10,25,45", "--out", str(md_p)])
            self.assertEqual(rc, 0)
            self.assertIn("45.0 C", md_p.read_text(encoding="utf-8"))

        self.assertEqual(cli_main(["demo", "--profile", "r1-a7"]), 0)

    def test_idle_stand_always_cooler_than_heavy_patrol(self) -> None:
        idle = simulate_budget("go2-edu", task_mode="idle_stand", ambient_c=25.0)
        patrol = simulate_budget("go2-edu", task_mode="heavy_patrol", ambient_c=25.0)
        self.assertLess(idle.steady_coil_temp_c, patrol.steady_coil_temp_c)
        self.assertGreater(idle.estimated_runtime_min, patrol.estimated_runtime_min)


if __name__ == "__main__":
    unittest.main()
