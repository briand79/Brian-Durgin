import math
import sys
import unittest
from pathlib import Path

FIXES = (
    Path(__file__).resolve().parents[2]
    / "event-horizon" / "research" / "code" / "verified-fixes-2026-12-19"
)
sys.path.insert(0, str(FIXES / "11_Master_Computer_Code"))
sys.path.insert(0, str(FIXES / "12_Formulas_Studies"))
sys.path.insert(0, str(FIXES / "05_GATE05_Structure"))

import eh_002g_prefab_gate_audit
import event_horizon_002
import master_computer_solver
import tesla_motor_event_horizon


class AvailableSourceTests(unittest.TestCase):
    def test_negative_energy_models_agree_and_source_remains_open(self):
        gap = 30e-9
        balance = event_horizon_002.balance(gap)
        solved = master_computer_solver.solve(master_computer_solver.Sense(gap_m=gap))
        self.assertAlmostEqual(
            event_horizon_002.casimir_density(gap),
            master_computer_solver.casimir_rho(gap),
        )
        self.assertGreater(balance["need_j_m3"], balance["supply_j_m3"])
        self.assertTrue(balance["source_open"])
        self.assertEqual(solved["state"], "HOLD_SOURCE_OPEN")
        self.assertFalse(solved["bubble_claim"])
        self.assertGreater(solved["rho_gap_j_m3"], 0)

    def test_invalid_gap_and_motor_inputs_are_rejected(self):
        for value in (0, -1, float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    event_horizon_002.casimir_density(value)
                with self.assertRaises(ValueError):
                    master_computer_solver.casimir_rho(value)
        with self.assertRaises(ValueError):
            tesla_motor_event_horizon.torque_from_power(1000, 0)
        with self.assertRaises(ValueError):
            tesla_motor_event_horizon.synchronous_rpm(math.nan, 4)

    def test_motor_power_round_trip(self):
        torque = tesla_motor_event_horizon.torque_from_power(1000000, 0.5)
        self.assertAlmostEqual(
            tesla_motor_event_horizon.power_from_torque(torque, 0.5), 1000000
        )

    def test_manufacturing_gate_remains_closed(self):
        gates = eh_002g_prefab_gate_audit.evaluate_gates()
        self.assertEqual(gates["manufacturing_gate"], "CLOSED")
        self.assertFalse(gates["ready_to_fabricate"])
        self.assertIn("GATE_07_NEGATIVE_ENERGY_WALL", gates["blocked_gates"])
        self.assertIn("GATE_08_REAL_WORLD_FAB_SIGNOFF", gates["blocked_gates"])


if __name__ == "__main__":
    unittest.main()
