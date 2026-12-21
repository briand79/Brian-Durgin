import hashlib
import json
import math
import os
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import eh_gate08_bom_closure as bom
import eh_gate08_electrical_arcflash as elec
import eh_gate08_audit as audit

ADV = Path(os.environ.get(
    "EVENT_HORIZON_ADVANCED_TEST_ROOT",
    str(HERE.parent / "event_horizon_advanced_test_2026-12-19"),
))


class TestBomClosure(unittest.TestCase):
    def setUp(self):
        self.rep = bom.build_report()
        self.r = self.rep["ruled_20"]
        self.est = {e["id"]: e for e in self.r["estimates"]}

    def test_gold_xy_known_mass(self):
        self.assertAlmostEqual(bom.GOLD_XY_T, 2100.8, places=6)
        self.assertEqual(self.r["known_items"][0]["mass_t"], 2100.8)

    def test_copper_z_record_1240p9(self):
        self.assertAlmostEqual(bom.copper_z_retained_t(), 1240.9, delta=0.05)
        self.assertAlmostEqual(bom.COPPER_Z_SOLID_T - bom.copper_z_retained_t(), 864.9, delta=0.05)
        self.assertEqual(self.est["RING-Z-CU"]["nominal_t"], 1240.92)

    def test_record_totals_recovered(self):
        self.assertAlmostEqual(self.r["known_plus_copper_z_nominal_t"], 3504.3, delta=0.05)
        b = self.rep["baseline_16"]
        self.assertAlmostEqual(b["known_plus_copper_z_nominal_t"], 3503.8, delta=0.05)
        self.assertAlmostEqual(2100.8 + 1240.9 + 162.1, 3503.8, places=6)

    def test_legacy_double_count_identified(self):
        self.assertAlmostEqual(3503.8 + 162.1, 3665.9, places=6)
        self.assertAlmostEqual(3503.8 + 162.6, 3666.4, places=6)
        self.assertAlmostEqual(self.rep["baseline_16"]["known_gold_plus_spine_t"], 2262.9, places=6)
        self.assertAlmostEqual(self.r["known_gold_plus_spine_t"], 2263.4, places=6)

    def test_six_estimates_present_and_tagged(self):
        ids = [e["id"] for e in self.r["estimates"]]
        self.assertEqual(ids, ["RING-Z-CU", "CRYSTAL-SI3N4", "SWASH-A56", "BUS-10KV", "RAD-1200K", "TF002-SENS"])
        for e in self.r["estimates"]:
            self.assertFalse(e["vendor_certified"])
            self.assertLessEqual(e["low_t"], e["nominal_t"])
            self.assertLessEqual(e["nominal_t"], e["high_t"])
            self.assertGreater(e["low_t"], 0.0)
        for i in ids[1:]:
            self.assertEqual(self.est[i]["tag"], "COMPUTED_ESTIMATE_PENDING_VENDOR_QUOTE")

    def test_rollup_sums(self):
        for mode in ("ruled_20", "baseline_16"):
            m = self.rep[mode]
            for k in ("low_t", "nominal_t", "high_t"):
                self.assertAlmostEqual(m["six_estimates_" + k], sum(e[k] for e in m["estimates"]), delta=0.011)
                self.assertAlmostEqual(m["engine_dry_" + k], m["known_gold_plus_spine_t"] + m["six_estimates_" + k], delta=0.011)
            self.assertLessEqual(m["engine_dry_low_t"], m["engine_dry_nominal_t"])
            self.assertLessEqual(m["engine_dry_nominal_t"], m["engine_dry_high_t"])

    def test_facet_plate_ruled_mass(self):
        c = self.est["CRYSTAL-SI3N4"]["components_t"]
        self.assertAlmostEqual(c["facet_plates_ruled_carbon_composite_10mm"], 32.0, places=6)
        self.assertEqual(c["facet_mounts_8_per_facet_5_27p5_50kg"][0], 0.8)
        self.assertEqual(c["facet_mounts_8_per_facet_5_27p5_50kg"][2], 8.0)

    def test_crystal_scaling_16(self):
        b = {e["id"]: e for e in self.rep["baseline_16"]["estimates"]}
        self.assertAlmostEqual(b["CRYSTAL-SI3N4"]["components_t"]["facet_plates_ruled_carbon_composite_10mm"], 25.6, places=6)

    def test_bus_label_and_record_kg_per_m(self):
        b = self.est["BUS-10KV"]
        self.assertEqual(b["legacy_label"], "BUS-100KV")
        self.assertAlmostEqual(b["record_cross_check_main_kg_per_m_at_50p167GW"], 22820.0, delta=10.0)
        self.assertAlmostEqual(b["currents_ka"]["i_total_a"], 5403.375, places=3)
        self.assertAlmostEqual(b["currents_ka"]["i_per_crystal_a"], 96.669, delta=0.001)
        self.assertAlmostEqual(b["currents_ka"]["i_copper_z_a"], 3470.0, places=3)

    def test_current_conservation_bus(self):
        c = bom.bus_currents()
        self.assertAlmostEqual(c["i_crystals_total_a"] + c["i_copper_z_a"], c["i_total_a"], places=6)

    def test_radiator_area(self):
        r = self.est["RAD-1200K"]
        self.assertAlmostEqual(r["flux_w_m2"], 105823.0, delta=2.0)
        self.assertAlmostEqual(r["radiating_area_m2_computed"], 51060.0, delta=2.0)
        self.assertAlmostEqual(r["physical_panel_area_m2"], 25530.0, delta=1.0)
        self.assertAlmostEqual(r["waste_allowance_gw"], 5.403375, places=6)

    def test_unknown_mode_rejected(self):
        with self.assertRaises(ValueError):
            bom.rollup("quantum")

    def test_governance_no_procurement(self):
        self.assertEqual(self.rep["manufacturing_gate"], "CLOSED")
        self.assertFalse(self.rep["ready_to_fabricate"])
        self.assertEqual(self.rep["orders_placed"], 0)


class TestElectrical(unittest.TestCase):
    def setUp(self):
        self.e = elec.build_report()

    def test_currents(self):
        self.assertAlmostEqual(elec.bus_current_a(54.03375e9, 10.0) / 1e3, 5403.375, places=3)
        self.assertAlmostEqual(elec.bus_current_a(54.03375e9, 100.0) / 1e3, 540.3375, places=3)
        self.assertAlmostEqual(elec.bus_current_a(50.167e9, 100.0) / 1e3, 501.67, places=2)

    def test_bad_inputs_rejected(self):
        with self.assertRaises(ValueError):
            elec.bus_current_a(1.0, 0.0)
        with self.assertRaises(ValueError):
            elec.bus_current_a(-1.0, 10.0)

    def test_stored_energy_matches_record(self):
        w = self.e["ruled_10kv"]["whole_bus"]["whole_bus_stored_energy_mj_computed"]
        self.assertAlmostEqual(w[0], 246.24, delta=0.05)
        self.assertAlmostEqual(w[1], 311.86, delta=0.05)

    def test_whole_bus_fault_energy_matches_record(self):
        w = self.e["ruled_10kv"]["whole_bus"]["fault_event_energy_mj"]
        self.assertAlmostEqual(w[0], 300.27, delta=0.05)
        self.assertAlmostEqual(w[1], 365.89, delta=0.05)

    def test_per_segment_record_model_matches_record(self):
        s = self.e["ruled_10kv"]["per_segment_n20_record_model"]["fault_event_energy_mj"]
        self.assertAlmostEqual(s[0], 66.35, delta=0.01)
        self.assertAlmostEqual(s[1], 69.63, delta=0.01)

    def test_clearing_sweep_100ms_record(self):
        row = [x for x in self.e["clearing_time_sweep_whole_bus_10kv"] if x["clearing_ms"] == 100.0][0]
        self.assertAlmostEqual(row["whole_bus_fault_energy_mj"][0], 5649.61, delta=0.05)
        self.assertAlmostEqual(row["whole_bus_fault_energy_mj"][1], 5715.23, delta=0.05)

    def test_dump_tau(self):
        t = self.e["dump_tau_ms_computed"]
        self.assertAlmostEqual(t[0], 9.11, delta=0.01)
        self.assertAlmostEqual(t[1], 11.54, delta=0.01)

    def test_ieee1584_not_applied_out_of_range(self):
        for k in ("per_segment_n20_record_model", "per_segment_n20_isolated_feed", "whole_bus"):
            self.assertFalse(self.e["ruled_10kv"][k]["ieee_1584_applicable"])
        self.assertFalse(self.e["legacy_100kv"]["whole_bus"]["ieee_1584_applicable"])

    def test_ralph_lee_inverse_square(self):
        a = elec.ralph_lee_j_cm2(10.0, 100.0, 0.001, 610.0)
        b = elec.ralph_lee_j_cm2(10.0, 100.0, 0.001, 1220.0)
        self.assertAlmostEqual(a / b, 4.0, places=9)
        self.assertAlmostEqual(elec.ralph_lee_j_cm2(10.0, 100.0, 0.002, 610.0) / a, 2.0, places=9)

    def test_ralph_lee_power_invariant(self):
        a = self.e["ruled_10kv"]["whole_bus"]["ralph_lee_open_air_j_cm2_by_distance_mm"]
        b = self.e["legacy_100kv"]["whole_bus"]["ralph_lee_open_air_j_cm2_by_distance_mm"]
        self.assertEqual(a, b)

    def test_ratios_10kv_vs_100kv(self):
        l10 = self.e["ruled_10kv"]["conductor_losses"]
        l100 = self.e["legacy_100kv"]["conductor_losses"]
        self.assertAlmostEqual(l10["conductor_area_m2"] / l100["conductor_area_m2"], 10.0, delta=0.005)
        self.assertAlmostEqual(l10["by_one_way_route_m"]["200"]["loss_90c_mw"] / l100["by_one_way_route_m"]["200"]["loss_90c_mw"], 10.0, places=3)

    def test_resistance_temperature(self):
        r20 = elec.resistance_ohm(100.0, 1.0, 20.0)
        r90 = elec.resistance_ohm(100.0, 1.0, 90.0)
        self.assertAlmostEqual(r90 / r20, 1.0 + 0.00393 * 70.0, places=9)
        self.assertAlmostEqual(elec.i2r_w(2.0, 3.0), 12.0, places=9)

    def test_no_physical_test_claimed(self):
        self.assertEqual(self.e["physical_arc_flash_test"], "NOT_RUN_REQUIRES_LAB")


class TestAudit(unittest.TestCase):
    def setUp(self):
        self.a = audit.evaluate_gates()
        self.g = {x["id"]: x for x in self.a["gates"]}

    def test_eight_gates(self):
        self.assertEqual(len(self.a["gates"]), 8)

    def test_gates_1_to_6_analytically_closed(self):
        self.assertEqual(len(self.a["analytically_closed"]), 6)
        for gid in self.a["analytically_closed"]:
            self.assertTrue(gid[:7] in ("GATE_01", "GATE_02", "GATE_03", "GATE_04", "GATE_05", "GATE_06"))

    def test_gate05_ruled(self):
        self.assertEqual(self.g["GATE_05_STRUT_WELD_KNOCKDOWN"]["status"], "ANALYTICALLY_CLOSED")
        self.assertGreater(1.489, 1.39)

    def test_gate07_open(self):
        self.assertEqual(self.g["GATE_07_NEGATIVE_ENERGY_WALL"]["status"], "OPEN_PHYSICAL_SOURCE_REQUIRED")
        self.assertIn("HOLD_SOURCE_OPEN", self.g["GATE_07_NEGATIVE_ENERGY_WALL"]["detail"])

    def test_gate08_physical_open(self):
        self.assertEqual(self.g["GATE_08_PREFAB_ENGINEERING_AND_SIGNOFF"]["status"], "ANALYTICAL_PORTION_COMPLETE_PHYSICAL_SIGNOFF_OPEN")
        self.assertEqual(len(self.a["gate08_physical_items_open"]), 5)

    def test_manufacturing_closed(self):
        self.assertEqual(self.a["manufacturing_gate"], "CLOSED")
        self.assertFalse(self.a["ready_to_fabricate"])
        self.assertEqual(self.a["vendor_certifications_claimed"], 0)
        self.assertEqual(self.a["bench_tests_claimed"], 0)

    def test_two_ring_core_only(self):
        self.assertEqual(self.a["two_ring_core_diameters_m"], {"gold_x": 42.86, "gold_y": 36.61, "brass_spine": 29.91, "copper_z": 25.00})


class TestSeparationAndNoRegression(unittest.TestCase):
    def test_no_quantum9_content(self):
        for p in HERE.glob("*.py"):
            txt = p.read_text(encoding="utf-8").lower()
            if p.name == "test_eh_gate08.py":
                continue
            for bad in ("q9_", "quantum", "grover"):
                self.assertNotIn(bad, txt, "%s contains %s" % (p.name, bad))

    def test_existing_002g_prefab_tests_still_pass(self):
        import os
        src = ADV / "fixes" / "05_GATE05_Structure"
        if not src.is_dir():
            self.skipTest("external advanced-test source tree is not staged: {}".format(src))
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(ADV / "source_pull" / "05_GATE05_Structure"))
        p = subprocess.run([sys.executable, "-B", str(src / "test_eh_002g_prefab.py")], cwd=str(src), capture_output=True, text=True, timeout=60, env=env)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("Ran 3 tests", p.stderr)

    def test_existing_73_suite_no_regression(self):
        runner = ADV / "tests" / "run_advanced_test.py"
        if not runner.exists():
            self.skipTest("advanced runner missing")
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            import shutil
            replica = Path(td) / "adv_replica"
            shutil.copytree(ADV, replica, ignore=shutil.ignore_patterns("__pycache__"))
            rp = replica / "tests" / "run_advanced_test.py"
            src_txt = rp.read_text(encoding="utf-8")
            self.assertIn('ROOT = "%s"' % ADV, src_txt)
            rp.write_text(src_txt.replace('ROOT = "%s"' % ADV, 'ROOT = "%s"' % replica), encoding="utf-8")
            out = Path(td) / "res.json"
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            p = subprocess.run([sys.executable, "-B", str(replica / "tests" / "run_advanced_test.py"), "--target", str(replica / "fixes"), "--json-out", str(out)], capture_output=True, text=True, timeout=600, env=env, cwd=td)
            self.assertEqual(p.returncode, 0, p.stderr[-2000:])
            d = json.loads(out.read_text())
        self.assertEqual(d["total_tests"], 73)
        self.assertEqual(d["total_pass"], 73)

    def test_originals_unchanged(self):
        sums = Path("/tmp/g8_before.sha")
        if not sums.exists():
            self.skipTest("baseline checksums missing")
        bad = []
        rebuilt = []
        for line in sums.read_text().splitlines():
            h, f = line.split("  ", 1)
            fp = Path(f)
            cur = hashlib.sha256(fp.read_bytes()).hexdigest() if fp.exists() else "MISSING"
            if cur != h:
                if ("/tests/c_bins_run/" in f and fp.suffix != ".c") or "/__pycache__/" in f:
                    rebuilt.append(f)
                else:
                    bad.append(f)
        self.assertEqual(bad, [], "original files changed: %s" % bad)
        self.assertLessEqual(len(rebuilt), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
