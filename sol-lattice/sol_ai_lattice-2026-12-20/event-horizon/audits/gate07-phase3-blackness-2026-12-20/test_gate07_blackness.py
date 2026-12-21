import ast
import json
import math
import os
import tokenize
import unittest

import gate07_blackness_solver as mod

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "gate07_blackness_results_2026-12-20.json")
CSV_PATH = os.path.join(BASE_DIR, "gate07_blackness_summary.csv")
REPORT_PATH = os.path.join(BASE_DIR, "GATE07_PHASE3_BLACKNESS_REPORT.md")
README_PATH = os.path.join(BASE_DIR, "README.md")


def load_results():
    with open(JSON_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def check_omega_clean(py_path):
    with open(py_path, "r", encoding="utf-8") as fh:
        src = fh.read()
    if chr(36) in src:
        return False, "dollar_sign"
    with open(py_path, "rb") as fh:
        for tok in tokenize.tokenize(fh.readline):
            if tok.type == tokenize.COMMENT:
                return False, "comment_token"
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node) is not None:
                return False, "docstring"
    return True, "ok"


class TestGate07Blackness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_results()

    def test_01_credit_and_gate_status(self):
        self.assertEqual(self.data["credit"], "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.")
        self.assertEqual(self.data["gate"]["status"], "OPEN_PHYSICAL_SOURCE_REQUIRED")
        self.assertEqual(self.data["gate"]["substatus"], "HOLD_SOURCE_OPEN")

    def test_02_phase2_gap_and_lambda_t_300k(self):
        anc = self.data["phase2_baseline_anchor"]
        self.assertAlmostEqual(anc["gap_m"], 30.0e-9, places=15)
        self.assertAlmostEqual(anc["a_over_lambda_T_300K"], 0.0039303292, places=6)

    def test_03_phase2_nfrht_300k_exact_anchor(self):
        flux = self.data["phase2_baseline_anchor"]["nfrht_300K_au_au"]["total_flux_w_m2"]
        self.assertAlmostEqual(flux, 440.8180, delta=0.5)

    def test_04_phase2_nfrht_4k_exact_anchor(self):
        flux = self.data["phase2_baseline_anchor"]["nfrht_4K_au_au"]["total_flux_w_m2"]
        self.assertAlmostEqual(flux, 0.024828, delta=0.0005)

    def test_05_nfrht_s_pol_dominance_300k(self):
        nf = self.data["phase2_baseline_anchor"]["nfrht_300K_au_au"]
        self.assertGreater(nf["evan_s_fraction"], 0.99)
        self.assertLess(nf["evan_p_fraction"], 0.01)

    def test_06_nfrht_s_pol_dominance_4k(self):
        nf = self.data["phase2_baseline_anchor"]["nfrht_4K_au_au"]
        self.assertGreater(nf["evan_s_fraction"], 0.999)

    def test_07_bare_au_reflectance_high_300k_and_4k(self):
        rows = self.data["section_a_au_baseline_reflectance"]
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertGreater(row["normal_reflectance"], 0.985)
            self.assertLess(row["normal_reflectance"], 1.0)
            self.assertGreater(row["hemispherical_unpol"], 0.98)

    def test_08_bulk_impedance_matching_exact_zero(self):
        b1 = self.data["section_b1_bulk_impedance_matching"]
        self.assertLess(b1["example_power_R_residual"], 1.0e-24)

    def test_09_brewster_angle_p_zero_s_nonzero(self):
        br = self.data["section_b1_bulk_impedance_matching"]["brewster_example_eps4"]
        self.assertLess(br["R_p_at_theta_B"], 1.0e-24)
        self.assertAlmostEqual(br["R_s_at_theta_B"], (3.0 / 5.0) ** 2, places=12)

    def test_10_cpa_30nm_pec_backed_exact_zero_all_points(self):
        for row in self.data["section_b2_exact_30nm_cpa_dielectric"]:
            sol = row["pec_or_superconductor_backed"]
            self.assertTrue(sol["passive_absorber"])
            self.assertLess(sol["power_R_residual"], 1.0e-12)
            self.assertAlmostEqual(sol["n_star_imag"], 2.0 / math.pi, delta=1.0e-3)

    def test_11_cpa_30nm_au_backed_exact_zero_requires_gain(self):
        for row in self.data["section_b2_exact_30nm_cpa_dielectric"]:
            sol = row["au_drude_backed"]
            self.assertFalse(sol["passive_absorber"])
            self.assertLess(sol["eps_star_imag"], 0.0)
            self.assertLess(sol["power_R_residual"], 1.0e-12)

    def test_12_vacuum_sheet_30nm_pec_backed_passive_exact_zero(self):
        for row in self.data["section_b2_exact_30nm_vacuum_sheet"]:
            sol = row["pec_or_superconductor_backed"]
            self.assertTrue(sol["passive_sheet"])
            self.assertAlmostEqual(sol["Y_s_star_real_S"], 1.0 / mod.Z0, places=10)
            self.assertLess(sol["power_R_residual"], 1.0e-24)

    def test_13_vacuum_sheet_30nm_au_backed_active_exact_zero(self):
        for row in self.data["section_b2_exact_30nm_vacuum_sheet"]:
            sol = row["au_backed"]
            self.assertFalse(sol["passive_sheet"])
            self.assertLess(sol["Y_s_star_real_S"], 0.0)
            self.assertLess(sol["power_R_residual"], 1.0e-24)

    def test_14_optimal_salisbury_gap_au_backed_passive(self):
        for row in self.data["section_b2_optimal_salisbury_gap_au"]:
            self.assertTrue(row["passive_sheet_at_opt_gap"])
            self.assertGreater(row["ratio_optimal_gap_to_30nm"], 50.0)
            self.assertLess(row["power_R_residual_tuned"], 1.0e-24)

    def test_15_evanescent_unity_p_pol_reached_s_pol_not_reached(self):
        for row in self.data["section_b3_evanescent_unity_condition"]["au_au_30nm_scans"]:
            self.assertTrue(row["p"]["reaches_unity_ge_0p999"])
            self.assertAlmostEqual(row["p"]["r_sq_exp_minus_2ka_at_max"], 1.0, delta=0.01)
            self.assertFalse(row["s"]["reaches_unity_ge_0p999"])

    def test_16_evanescent_exact_algebraic_identity(self):
        w = 2.0 * math.pi * mod.C / 10.0e-6
        k0 = w / mod.C
        e = mod.eps_au(w)
        for mult in (1.2, 1.5, 2.0, 5.0):
            kp = mult * k0
            kappa = math.sqrt(kp * kp - k0 * k0)
            r = mod.fresnel(e, k0, kp, "p")
            e_fac = math.exp(-2.0 * kappa * mod.GAP_M)
            lhs = abs(1.0 - (r * r) * e_fac) ** 2 - 4.0 * (r.imag ** 2) * e_fac
            rhs = (1.0 - (abs(r) ** 2) * e_fac) ** 2
            self.assertAlmostEqual(lhs, rhs, places=12)

    def test_17_rozanov_30nm_integral_cap(self):
        r30 = self.data["section_b4_rozanov_causal_bound"][0]
        self.assertAlmostEqual(r30["thickness_nm"], 30.0, places=9)
        self.assertAlmostEqual(r30["power_integral_cap_um"], 4.0 * math.pi ** 2 * 0.03, places=10)

    def test_18_rozanov_30nm_300k_and_4k_bounds(self):
        r30 = self.data["section_b4_rozanov_causal_bound"][0]
        bmap = {b["band"]: b for b in r30["bands"]}
        self.assertGreater(bmap["300K_full_thermal_3_to_50um"]["R_min_avg_power"], 0.97)
        self.assertGreater(bmap["4K_full_thermal_200_to_3000um"]["R_min_avg_power"], 0.999)

    def test_19_rozanov_30nm_max_bandwidth_40db_and_60db(self):
        r30 = self.data["section_b4_rozanov_causal_bound"][0]
        bwmap = {b["target_R_dB"]: b for b in r30["max_bandwidth_by_target_R"]}
        self.assertAlmostEqual(bwmap[-40.0]["max_bandwidth_nm"], 128.5894, delta=0.1)
        self.assertAlmostEqual(bwmap[-60.0]["max_bandwidth_nm"], 85.7263, delta=0.1)

    def test_20_rozanov_monotonic_with_thickness(self):
        rows = self.data["section_b4_rozanov_causal_bound"]
        self.assertLess(rows[0]["power_integral_cap_um"], rows[1]["power_integral_cap_um"])
        self.assertLess(rows[1]["power_integral_cap_um"], rows[2]["power_integral_cap_um"])

    def test_21_squeezed_opo_15db_quadratures_and_photons(self):
        opo = self.data["section_c_squeezed_vacuum_depletion"][0]
        self.assertAlmostEqual(opo["squeezed_quadrature_variance"], 10.0 ** (-1.5), places=10)
        self.assertAlmostEqual(opo["antisqueezed_quadrature_variance"], 10.0 ** (1.5), places=10)
        self.assertAlmostEqual(opo["heisenberg_product"], 1.0, places=12)
        self.assertAlmostEqual(opo["mean_injected_photons_per_mode_sinh2_r"], 7.4136, delta=1.0e-3)

    def test_22_squeezed_jpa_10db_quadratures_and_photons(self):
        jpa = self.data["section_c_squeezed_vacuum_depletion"][1]
        self.assertAlmostEqual(jpa["squeezed_quadrature_variance"], 0.1, places=10)
        self.assertAlmostEqual(jpa["antisqueezed_quadrature_variance"], 10.0, places=10)
        self.assertAlmostEqual(jpa["heisenberg_product"], 1.0, places=12)
        self.assertAlmostEqual(jpa["mean_injected_photons_per_mode_sinh2_r"], 2.025, delta=1.0e-3)
        self.assertAlmostEqual(jpa["thermal_photon_occupancy_at_op_temp"], 5.5866e-7, delta=1.0e-8)

    def test_23_squeezed_thermal_overlap_negligible(self):
        for src in self.data["section_c_squeezed_vacuum_depletion"]:
            for ov in src["thermal_band_overlaps"]:
                self.assertLess(ov["thermal_energy_fraction"], 1.0e-4)

    def test_24_squeezed_loss_degradation_monotonic(self):
        for src in self.data["section_c_squeezed_vacuum_depletion"]:
            q = src["phase_sensitive_quadrature_vs_loss"]
            for i in range(len(q) - 1):
                self.assertGreater(q[i]["squeezed_noise_reduction_dB"], q[i + 1]["squeezed_noise_reduction_dB"])

    def test_25_verdict_flags_honest(self):
        v = self.data["verdict"]
        self.assertTrue(v["exact_R_eq_0_single_frequency_passive_pec_backed"])
        self.assertFalse(v["exact_R_eq_0_single_frequency_passive_au_backed_30nm"])
        self.assertTrue(v["exact_R_eq_0_single_frequency_active_au_backed_30nm"])
        self.assertFalse(v["exact_R_eq_0_broadband_passive_30nm"])
        self.assertFalse(v["squeezed_vacuum_broadband_thermal_depletion"])
        self.assertTrue(v["squeezed_vacuum_narrowband_single_quadrature_suppression"])

    def test_26_csv_exists_and_row_count(self):
        self.assertTrue(os.path.isfile(CSV_PATH))
        with open(CSV_PATH, "r", encoding="utf-8") as fh:
            lines = [ln for ln in fh.read().splitlines() if ln.strip()]
        self.assertEqual(len(lines), 6)

    def test_27_omega_clean_solver(self):
        ok, reason = check_omega_clean(os.path.join(BASE_DIR, "gate07_blackness_solver.py"))
        self.assertTrue(ok, reason)

    def test_28_omega_clean_tests(self):
        ok, reason = check_omega_clean(os.path.join(BASE_DIR, "test_gate07_blackness.py"))
        self.assertTrue(ok, reason)

    def test_29_hygiene_no_forbidden_terms(self):
        forbidden = ["quantum 9", "quantum-9", "q9", "six-ring", "six ring", "6-ring", "moradib"]
        for path in (
            os.path.join(BASE_DIR, "gate07_blackness_solver.py"),
            os.path.join(BASE_DIR, "test_gate07_blackness.py"),
            JSON_PATH,
            CSV_PATH,
            REPORT_PATH,
            README_PATH,
        ):
            if os.path.isfile(path):
                with open(path, "r", encoding="utf-8") as fh:
                    txt = fh.read().lower()
                if path.endswith("test_gate07_blackness.py"):
                    continue
                for term in forbidden:
                    self.assertNotIn(term, txt, f"{term} found in {path}")

    def test_30_reports_exist_and_carry_credit(self):
        for path in (REPORT_PATH, README_PATH):
            self.assertTrue(os.path.isfile(path), path)
            with open(path, "r", encoding="utf-8") as fh:
                txt = fh.read()
            self.assertIn("Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.", txt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
