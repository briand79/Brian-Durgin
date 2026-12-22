import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import eh_002g_bom_mass_rollup as bom
import eh_002g_prefab_gate_audit as gate
class TestEH002GPrefab(unittest.TestCase):
    def test_bom_paper_only_no_procurement(self):
        r = bom.build_bom_report()
        self.assertEqual(r["governance"]["manufacturing_gate"], "CLOSED")
        self.assertEqual(r["governance"]["orders_placed"], 0)
        self.assertAlmostEqual(r["baseline_16"]["known_mass_t"], 2262.9, delta=0.1)
        self.assertAlmostEqual(r["fallback_20"]["known_mass_t"], 2263.4, delta=0.1)
        self.assertEqual(r["fallback_20"]["bays_per_station_per_ring"], 4.0)
    def test_hv_bus_and_propulsion_exact(self):
        try:
            import eh_002g_hv_bus_and_propulsion as hvp
        except ModuleNotFoundError as exc:
            if exc.name != "eh_002g_hv_bus_and_propulsion":
                raise
            self.skipTest("HV bus and propulsion source module is not included")
        r = hvp.run_report()
        b = r["baseline_16"]
        self.assertAlmostEqual(b["residual_gw"], 0.0, delta=1e-9)
        self.assertAlmostEqual(b["bus_ka"], 501.67, delta=0.05)
        self.assertAlmostEqual(b["thrust_n_at_001c"], 33466.4, delta=0.5)
    def test_gate_stays_closed_with_open_holds(self):
        r = gate.evaluate_gates()
        self.assertEqual(r["manufacturing_gate"], "CLOSED")
        self.assertFalse(r["ready_to_fabricate"])
        self.assertIn("GATE_07_NEGATIVE_ENERGY_WALL", r["blocked_gates"])
        self.assertIn("GATE_08_REAL_WORLD_FAB_SIGNOFF", r["blocked_gates"])
        self.assertIn("GATE_05_STRUT_WELD_KNOCKDOWN", r["held_gates"])
if __name__ == "__main__":
    unittest.main()
