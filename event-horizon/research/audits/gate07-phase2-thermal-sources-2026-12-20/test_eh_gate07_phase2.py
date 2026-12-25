import io
import json
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eh_gate07_phase2_study as s
import lifshitz_casimir as lifshitz

RESULTS = os.path.join(HERE, "gate07_phase2_results_2026-12-20.json")
BAD_CREDIT_NAME = "Mora" + "dib"
Q_NINE_A = "Q" + "9"
Q_NINE_B = "quantum" + " 9"
Q_NINE_C = "quantum" + "9"
SIX_WORD = "six" + "-ring"
SIX_WORD_B = "six" + " ring"
SIX_DIGIT = "6" + "-ring"
CREDIT_OK = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."


def load():
    with open(RESULTS, "r", encoding="utf-8") as fh:
        return json.load(fh)


def package_files():
    out = []
    for name in sorted(os.listdir(HERE)):
        p = os.path.join(HERE, name)
        if os.path.isfile(p) and not name.endswith(".zip"):
            out.append(p)
    return out


def read_text(p):
    with open(p, "r", encoding="utf-8", errors="ignore") as fh:
        return fh.read()


class TestBaseline(unittest.TestCase):
    def test_01_casimir_density_30nm(self):
        self.assertAlmostEqual(s.casimir_rho(30e-9), -535.0311820772649, places=9)

    def test_02_casimir_pressure_30nm(self):
        self.assertAlmostEqual(s.casimir_pressure_magnitude(30e-9), 1605.0935462317937, places=9)

    def test_03_orders_short(self):
        self.assertAlmostEqual(s.orders_short(535.0311820772649), 37.50966700931419, places=10)

    def test_04_phase1_alignment(self):
        d = load()
        self.assertTrue(d["phase2_baseline_check"]["matches_phase1"])
        self.assertEqual(d["phase1_alignment"]["experiments"], ["experiment_7A", "experiment_7B", "experiment_7C"])
        self.assertAlmostEqual(d["phase1_alignment"]["optical_15db_1064nm_j_m3"], 0.6003641869299534, places=12)

    def test_05_honest_gate_status(self):
        d = load()
        self.assertEqual(d["gate"]["status"], "OPEN_PHYSICAL_SOURCE_REQUIRED")
        self.assertEqual(d["gate"]["substatus"], "HOLD_SOURCE_OPEN")
        self.assertFalse(d["gate"]["gap_closed"])
        self.assertFalse(d["gate"]["physical_source_built"])
        self.assertIn("does NOT close", d["scope"])


class TestSqueezing(unittest.TestCase):
    def test_06_r_from_15db(self):
        self.assertAlmostEqual(s.r_from_db(15.0), 1.7269388197455342, places=12)
        self.assertAlmostEqual(s.variance_squeezed(s.r_from_db(15.0)), 10 ** -1.5, places=12)

    def test_07_loss_formula(self):
        v = s.loss_degraded_variance(10 ** -1.5, 0.95)
        self.assertAlmostEqual(v, 0.95 * 10 ** -1.5 + 0.05, places=15)
        self.assertAlmostEqual(s.loss_degraded_variance(0.2, 1.0), 0.2, places=15)

    def test_08_loss_caps(self):
        self.assertAlmostEqual(s.loss_cap_db(0.05), 13.0103, places=4)
        self.assertAlmostEqual(s.loss_cap_db(0.10), 10.0, places=12)

    def test_09_finite_15db_with_loss(self):
        d = load()
        s1 = [c for c in d["squeezed_vacuum_candidates"] if c["id"] == "S1"][0]
        rows = dict((x["loss_fraction"], x) for x in s1["loss_degraded"])
        self.assertAlmostEqual(rows[0.05]["observed_db"], 10.9668, places=3)
        self.assertAlmostEqual(rows[0.10]["observed_db"], 8.9123, places=3)
        for x in s1["loss_degraded"]:
            self.assertLessEqual(x["observed_db"], x["infinite_squeezing_loss_cap_db"] + 1e-12)
            self.assertLess(x["observed_db"], 15.0)

    def test_10_optical_density_matches_phase1(self):
        v = 10 ** -1.5
        self.assertAlmostEqual(s.squeezed_peak_density(1064e-9, v), 0.6003641869299534, places=12)

    def test_11_microwave_density_matches_phase1(self):
        lam = s.C / 5.0e9
        self.assertAlmostEqual(s.squeezed_peak_density(lam, 10 ** -1.5), 5.953584132168901e-20, places=30)

    def test_12_five_candidates_and_recommendation(self):
        d = load()
        ids = [c["id"] for c in d["squeezed_vacuum_candidates"]]
        self.assertEqual(ids, ["S1", "S2", "S3", "S4", "S5"])
        self.assertTrue(d["recommendations"]["experiment_7B_primary"]["optical"].startswith("S1"))
        self.assertTrue(d["recommendations"]["experiment_7B_primary"]["microwave"].startswith("S4"))
        for c in d["squeezed_vacuum_candidates"]:
            for key in ["squeezing_factor_r", "variance_reduction_exp_minus_2r", "single_mode_peak_negative_density_generated_j_m3", "pump_power_w_range", "cold_stage_heat_load_w_range", "trl_range", "cost_band_usd"]:
                self.assertIn(key, c)
            self.assertGreater(c["orders_short_generated"], 37.5)

    def test_13_thermal_occupancy_microwave(self):
        self.assertLess(s.thermal_photon_number(6.0e9, 0.02), 0.01)
        self.assertGreater(s.thermal_photon_number(6.0e9, 4.0), 1.0)
        self.assertAlmostEqual(s.thermal_photon_number(6.0e9, 0.02), 5.5866e-7, delta=1e-10)


class TestThermal(unittest.TestCase):
    def test_14_thermal_wavelength(self):
        self.assertAlmostEqual(s.thermal_wavelength(300.0) * 1e6, 7.633, places=3)
        self.assertAlmostEqual(s.thermal_wavelength(77.0) * 1e6, 29.74, places=2)
        self.assertAlmostEqual(s.thermal_wavelength(4.0) * 1e6, 572.5, places=1)
        self.assertAlmostEqual(s.thermal_wavelength(0.02), 0.1145, places=4)

    def test_15_thermal_wavelength_scaling(self):
        self.assertAlmostEqual(s.thermal_wavelength(4.0) / s.thermal_wavelength(300.0), 75.0, places=9)

    def test_16_quantum_regime_and_small_correction(self):
        d = load()
        for r in d["thermal_casimir_correction"]["rows"]:
            self.assertLess(r["a_over_lambda_t"], 0.01)
        r300 = d["thermal_casimir_correction"]["rows"][0]
        self.assertLess(r300["ideal_metal_relative_pressure_thermal_correction"], 1e-8)
        self.assertAlmostEqual(s.ideal_thermal_pressure_correction(30e-9, 300.0), (1.0 / 3.0) * (2 * 30e-9 / s.thermal_wavelength(300.0)) ** 4, places=20)

    def test_17_nfrht_enhancement_au(self):
        d = load()
        rows = [r for r in d["near_field_radiative_heat_transfer"]["rows"] if r["material_pair"] == "Au/Au" and r["temperature_k"] == 300.0][0]
        self.assertGreater(rows["near_field_over_blackbody"], 50.0)
        self.assertGreater(rows["near_field_enhancement_over_far_field"], 1000.0)
        self.assertGreater(rows["near_field_30nm_w_m2"], rows["blackbody_stefan_boltzmann_w_m2"])

    def test_18_nfrht_sio2_and_far_field_limit(self):
        d = load()
        rows = dict(((r["material_pair"]), r) for r in d["near_field_radiative_heat_transfer"]["rows"] if r["temperature_k"] == 300.0)
        self.assertGreater(rows["SiO2/SiO2"]["near_field_over_blackbody"], 100.0)
        self.assertLess(rows["SiO2/SiO2"]["far_field_over_blackbody"], 1.0)
        self.assertLess(rows["Au/Au"]["far_field_over_blackbody"], 0.05)
        q = s.nfrht_flux(s.eps_au, s.eps_au, 1.0e-3, 300.6, 299.4, nw=200, nu=150)
        self.assertLess(q / s.blackbody_flux(300.6, 299.4), 0.05)

    def test_19_nfrht_decreases_with_temperature(self):
        d = load()
        au = [r["near_field_30nm_w_m2"] for r in d["near_field_radiative_heat_transfer"]["rows"] if r["material_pair"] == "Au/Au"]
        self.assertEqual(au, sorted(au, reverse=True))

    def test_20_root_branch(self):
        z = s.root_pos_imag(-4.0, 0.0)
        self.assertGreaterEqual(z.imag, 0.0)
        self.assertAlmostEqual(abs(z), 2.0, places=12)


class TestLifshitzCasimir(unittest.TestCase):
    def test_perfect_conductor_control_matches_ideal_pressure(self):
        for gap_m in (30e-9, 100e-9, 1e-6):
            with self.subTest(gap_m=gap_m):
                pressure = lifshitz.lifshitz_pressure(gap_m, "perfect")
                ideal = lifshitz.ideal_pressure_magnitude(gap_m)
                self.assertAlmostEqual(abs(pressure) / ideal, 1.0, places=8)

    def test_drude_and_plasma_match_recorded_project_factors(self):
        expected = {
            30.0: (0.196, 0.197),
            100.0: (0.437, 0.443),
            300.0: (0.699, 0.711),
            1000.0: (0.878, 0.894),
        }
        for gap_nm, (drude_expected, plasma_expected) in expected.items():
            with self.subTest(gap_nm=gap_nm):
                gap_m = gap_nm * 1e-9
                self.assertAlmostEqual(
                    lifshitz.reduction_factor(gap_m, "drude"),
                    drude_expected,
                    delta=0.001,
                )
                self.assertAlmostEqual(
                    lifshitz.reduction_factor(gap_m, "plasma"),
                    plasma_expected,
                    delta=0.001,
                )

    def test_quadrature_converges_and_gap_tolerance_is_monotone(self):
        coarse = lifshitz.reduction_factor(100e-9, order=48)
        fine = lifshitz.reduction_factor(100e-9, order=96)
        self.assertLess(abs(fine - coarse), 1e-6)
        pressures = lifshitz.gap_tolerance_sensitivity()
        low_gap, nominal_gap, high_gap = (
            pressures["29.5"],
            pressures["30.0"],
            pressures["30.5"],
        )
        self.assertGreater(low_gap, nominal_gap)
        self.assertGreater(nominal_gap, high_gap)

    def test_report_labels_model_envelope_as_non_statistical(self):
        result = lifshitz.benchmark_table()
        row = next(item for item in result["rows"] if item["gap_nm"] == 30.0)
        self.assertGreater(row["model_sensitivity_max"], row["model_sensitivity_min"])
        self.assertIn("not a statistical", row["uncertainty_note"])
        self.assertIn("no fit", result["experimental_validation"]["status"])
        self.assertIn("point-by-point", result["experimental_validation"]["status"])


class TestMechanics(unittest.TestCase):
    def test_21_cte_values(self):
        self.assertAlmostEqual(s.cte_silicon_nist(300.0), 2.6144e-6, delta=1e-9)
        self.assertAlmostEqual(s.cte_silicon_nist(4.0), 3.072e-11, delta=1e-14)
        self.assertAlmostEqual(s.cte_invar_jpl(300.0), 1.2590e-6, delta=1e-9)
        self.assertAlmostEqual(s.cte_fused_silica_okaji(20.0), -0.634e-6, delta=2e-9)
        self.assertAlmostEqual(s.cte_fused_silica_okaji(100.0), -0.551e-6, delta=2e-9)
        self.assertLess(s.cte_silicon_nist(77.0), 0.0)

    def test_22_cte_drop_300k_to_4k(self):
        d = load()
        ratio = d["gap_stability_thermal_expansion"]["cte_ratio_300k_vs_4k"]
        self.assertGreater(ratio["Si"]["ratio_300k_over_4k"], 1000.0)
        self.assertGreater(ratio["Fused silica"]["ratio_300k_over_4k"], 100.0)

    def test_23_drift_and_allowable_dt(self):
        a = s.cte_silicon_nist(300.0)
        self.assertAlmostEqual(s.drift_nm(a, 1e-3, 1.0), abs(a) * 1e6, places=12)
        dt = s.allowable_dt(a, 1e-3, 0.5)
        self.assertAlmostEqual(s.drift_nm(a, 1e-3, dt), 0.5, places=12)
        dt4 = s.allowable_dt(s.cte_silicon_nist(4.0), 1e-3, 0.5)
        self.assertGreater(dt4, 1000.0 * dt)

    def test_24_pull_in_stiffness(self):
        pc = s.casimir_pressure_magnitude(30e-9)
        self.assertAlmostEqual(s.pull_in_stiffness_per_area(30e-9), 4.0 * pc / 30e-9, places=3)
        self.assertAlmostEqual(s.pull_in_stiffness_per_area(30e-9), 2.1401e11, delta=1e7)
        self.assertAlmostEqual(s.pressure_gradient(30e-9), -s.pull_in_stiffness_per_area(30e-9), places=3)

    def test_25_cantilever_limit(self):
        L = s.cantilever_max_length(10e-6, 30e-9)
        self.assertAlmostEqual(s.cantilever_k_over_a(10e-6, L), s.pull_in_stiffness_per_area(30e-9), delta=1.0)
        self.assertAlmostEqual(L * 1e6, 118.5, delta=0.2)
        R = s.clamped_plate_max_radius(10e-6, 30e-9)
        self.assertAlmostEqual(s.clamped_plate_k_over_a(10e-6, R), s.pull_in_stiffness_per_area(30e-9), delta=1.0)

    def test_26_heat_load_rollup(self):
        d = load()
        h = d["heat_load_rollup"]
        self.assertTrue(h["stage_4k_pulse_tube"]["fits_worst_case"])
        self.assertGreater(h["stage_4k_pulse_tube"]["margin_capacity_low_over_load_high"], 5.0)
        self.assertFalse(h["stage_20mk_dilution_full_readout_band"]["fits_worst_case"])
        for k in ["stage_4k_pulse_tube", "stage_20mk_dilution_low_power_readout"]:
            x = h[k]
            self.assertAlmostEqual(x["total_high_w"], sum(l["high_w"] for l in x["loads"]), places=15)


class TestCompliance(unittest.TestCase):
    def test_27_credit_line(self):
        d = load()
        self.assertEqual(d["credit"], CREDIT_OK)
        self.assertEqual(s.CREDIT, CREDIT_OK)
        for p in package_files():
            if p.endswith((".md", ".json", ".py")):
                self.assertIn("Code by Muse", read_text(p), p)

    def test_28_no_old_credit_name(self):
        for p in package_files():
            self.assertNotIn(BAD_CREDIT_NAME.lower(), read_text(p).lower(), p)

    def test_29_no_q_nine(self):
        for p in package_files():
            t = read_text(p).lower()
            self.assertNotIn(Q_NINE_A.lower(), t, p)
            self.assertNotIn(Q_NINE_B, t, p)
            self.assertNotIn(Q_NINE_C, t, p)

    def test_30_ring_count_separation(self):
        for p in package_files():
            t = read_text(p).lower()
            self.assertNotIn(SIX_WORD, t, p)
            self.assertNotIn(SIX_WORD_B, t, p)
            self.assertNotIn(SIX_DIGIT, t, p)

    def test_31_omega_clean_python(self):
        for p in package_files():
            if p.endswith(".py"):
                t = read_text(p)
                self.assertNotIn(chr(35), t, p)
                self.assertNotIn(chr(36), t, p)
                self.assertNotIn(chr(34) * 3, t, p)
                self.assertNotIn(chr(39) * 3, t, p)

    def test_32_two_ring_core(self):
        d = load()
        c = d["two_ring_core"]
        self.assertEqual(c["gold_x_diameter_m"], 42.86)
        self.assertEqual(c["gold_y_diameter_m"], 36.61)
        self.assertEqual(c["copper_z_diameter_m"], 25.0)
        self.assertEqual(c["brass_spine_bays"], 40)
        self.assertEqual(c["ledger_gw"], 54.03375)

    def test_33_phase1_untouched_readable(self):
        self.assertTrue(os.path.exists(s.PHASE1_JSON))
        with open(s.PHASE1_JSON, "r", encoding="utf-8") as fh:
            p1 = json.load(fh)
        self.assertEqual(p1["gate"]["substatus"], "HOLD_SOURCE_OPEN")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    stream = io.StringIO()
    res = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    text = stream.getvalue()
    summary = "Ran " + str(res.testsRun) + " tests: " + str(res.testsRun - len(res.failures) - len(res.errors)) + " PASS, " + str(len(res.failures)) + " FAIL, " + str(len(res.errors)) + " ERROR\n"
    print(text)
    print(summary)
    with open(os.path.join(HERE, "test_output.txt"), "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.write(summary)
    sys.exit(0 if res.wasSuccessful() else 1)
