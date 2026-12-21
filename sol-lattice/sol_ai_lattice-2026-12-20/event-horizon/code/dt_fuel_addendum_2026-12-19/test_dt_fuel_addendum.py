import unittest
from dt_fuel_addendum import compute, bus_current_ka, wall_loading_mw_per_m2


class TestRecordBasis(unittest.TestCase):
    def test_ledger_split(self):
        r = compute()
        self.assertAlmostEqual(r["fusion_gw_record"] + r["crystal_gw"], r["ledger_gw_exact"], places=5)
        self.assertEqual(r["crystals"], 20)

    def test_reaction_rate(self):
        r = compute()
        self.assertAlmostEqual(r["reactions_per_second"], 1.2306e22, delta=1e19)

    def test_power_split(self):
        r = compute()
        self.assertAlmostEqual(r["neutron_power_gw"] + r["alpha_power_gw"], 34.7, places=6)
        self.assertAlmostEqual(r["neutron_power_gw"], 27.799, places=3)
        self.assertAlmostEqual(r["alpha_power_gw"], 6.901, places=3)

    def test_burn_rates(self):
        r = compute()
        self.assertAlmostEqual(r["kg_per_day"]["tritium"], 5.325, places=3)
        self.assertAlmostEqual(r["kg_per_day"]["deuterium"], 3.556, places=3)
        self.assertAlmostEqual(r["kg_per_day"]["helium4"], 7.067, places=2)
        self.assertAlmostEqual(r["kg_per_day"]["neutron"], 1.781, places=2)

    def test_deuterium_per_year(self):
        r = compute()
        self.assertAlmostEqual(r["kg_per_year_365d"]["deuterium"], 1297.9, delta=0.5)
        self.assertAlmostEqual(r["kg_per_year_365d"]["tritium"], 1943.6, delta=0.5)


class TestWallLoading(unittest.TestCase):
    def test_flux_at_bubble(self):
        r = compute()
        self.assertAlmostEqual(r["neutron_flux_at_23m_per_m2_s"], 1.851e18, delta=0.01e18)

    def test_wall_loading_values(self):
        r = compute()
        self.assertAlmostEqual(r["wall_loading_mw_per_m2"]["23"], 4.18, places=2)
        self.assertAlmostEqual(r["wall_loading_mw_per_m2"]["5"], 88.5, delta=0.2)
        self.assertAlmostEqual(r["wall_loading_mw_per_m2"]["2"], 553.1, delta=0.5)

    def test_wall_loading_matches_flux(self):
        r = compute()
        flux_energy = r["neutron_flux_at_23m_per_m2_s"] * 14.1e6 * 1.602176634e-19 / 1e6
        self.assertAlmostEqual(r["wall_loading_mw_per_m2"]["23"], flux_energy, places=2)

    def test_radius_for_1_mw(self):
        r = compute()
        self.assertAlmostEqual(r["radius_for_1_mw_per_m2_m"], 47.04, delta=0.05)
        self.assertAlmostEqual(wall_loading_mw_per_m2(r["neutron_power_gw"], r["radius_for_1_mw_per_m2_m"]), 1.0, places=6)


class TestOriginalPremiseReconciliation(unittest.TestCase):
    def test_original_headline_reproduced(self):
        r = compute()
        self.assertAlmostEqual(r["original_addendum_premise"]["tritium_kg_day"], 8.29, delta=0.01)
        self.assertAlmostEqual(r["original_addendum_premise"]["neutron_power_gw"], 43.28, delta=0.01)
        self.assertAlmostEqual(r["original_addendum_premise"]["radius_for_1_mw_per_m2_m"], 58.69, delta=0.05)

    def test_scale_factor(self):
        r = compute()
        f = r["original_addendum_premise"]["scale_factor_to_record"]
        self.assertAlmostEqual(r["original_addendum_premise"]["tritium_kg_day"] * f, r["kg_per_day"]["tritium"], places=2)
        self.assertAlmostEqual(r["original_addendum_premise"]["neutron_power_gw"] * f, r["neutron_power_gw"], places=2)


class TestBlanketBalance(unittest.TestCase):
    def test_startup_inventory(self):
        r = compute()
        self.assertAlmostEqual(r["startup_inventory_kg"], 479.2, delta=0.2)
        self.assertAlmostEqual(r["startup_inventory_kg"], 90 * r["kg_per_day"]["tritium"], places=6)

    def test_bred_rate(self):
        r = compute()
        self.assertAlmostEqual(r["blanket_design_case"]["bred_kg_day"], 5.679, places=3)

    def test_breakeven_tbr(self):
        r = compute()
        self.assertAlmostEqual(r["breakeven_tbr"], 1.024, places=3)
        at_be = r["blanket_design_case"]
        self.assertGreater(at_be["net_kg_day"], 0)

    def test_net_surplus_design(self):
        r = compute()
        self.assertAlmostEqual(r["blanket_design_case"]["net_kg_day"], 0.225, places=3)

    def test_doubling_and_endurance(self):
        r = compute()
        self.assertAlmostEqual(r["doubling_time_years_design"], 5.82, delta=0.05)
        self.assertAlmostEqual(r["endurance_years_low_case"], 0.72, delta=0.02)
        self.assertAlmostEqual(r["endurance_years_unity_case"], 10.50, delta=0.05)


class TestDecay(unittest.TestCase):
    def test_decay_fraction(self):
        r = compute()
        self.assertAlmostEqual(r["decay_fraction_per_year"], 0.0547, places=4)

    def test_decay_on_startup(self):
        r = compute()
        self.assertAlmostEqual(r["startup_decay_kg_per_day"], 0.0718, places=4)
        self.assertAlmostEqual(r["stored_inventory_kg_after_years"]["10"], r["startup_inventory_kg"] * 2 ** (-10 / 12.32), places=6)

    def test_decay_heat(self):
        r = compute()
        self.assertAlmostEqual(r["decay_heat_w_per_kg"], 325, delta=3)
        self.assertAlmostEqual(r["startup_decay_heat_kw"], 155.8, delta=1.0)


class TestBusCheck(unittest.TestCase):
    def test_bus_currents(self):
        r = compute()
        self.assertAlmostEqual(r["bus_total_ka"], 5403.3, places=1)
        self.assertAlmostEqual(r["bus_core_ka"], 3470.0, places=1)
        self.assertAlmostEqual(r["bus_per_crystal_ka"], 96.67, places=2)

    def test_buggy_formula_regression(self):
        buggy = 54.033 * 1e6 / 10.0
        self.assertAlmostEqual(buggy / bus_current_ka(54.033, 10.0), 1000.0, places=6)


class TestStatus(unittest.TestCase):
    def test_status_flags(self):
        r = compute()
        self.assertTrue(r["source_open"])
        self.assertTrue(r["manufacturing_closed"])


if __name__ == "__main__":
    unittest.main()
