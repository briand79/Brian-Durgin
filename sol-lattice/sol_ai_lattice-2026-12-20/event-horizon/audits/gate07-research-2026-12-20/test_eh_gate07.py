import json
import math
import os
import re
import unittest

import eh_gate07_study as g

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "gate07_results_2026-12-20.json")
REPORT = os.path.join(HERE, "EVENT_HORIZON_GATE07_RESEARCH_PACKAGE_2026-12-20.md")
CREDIT = "Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok."


def load():
    with open(RESULTS, encoding="utf-8") as fh:
        return json.load(fh)


def assert_results_close(test, expected, actual, path="$"):
    if isinstance(expected, dict) and isinstance(actual, dict):
        test.assertEqual(expected.keys(), actual.keys(), path)
        for key in expected:
            assert_results_close(test, expected[key], actual[key], path + "." + key)
    elif isinstance(expected, list) and isinstance(actual, list):
        test.assertEqual(len(expected), len(actual), path)
        for index, (left, right) in enumerate(zip(expected, actual)):
            assert_results_close(test, left, right, "{}[{}]".format(path, index))
    elif isinstance(expected, float) and isinstance(actual, (int, float)):
        test.assertTrue(
            math.isclose(expected, actual, rel_tol=2e-5, abs_tol=1e-12),
            "{}: {} != {}".format(path, expected, actual),
        )
    else:
        test.assertEqual(expected, actual, path)


class TestBaseline(unittest.TestCase):
    def test_casimir_formula_30nm(self):
        self.assertAlmostEqual(g.casimir_rho(30e-9), -535.031182, places=5)

    def test_casimir_formula_100nm(self):
        self.assertAlmostEqual(g.casimir_rho(100e-9), -4.3337526, places=6)

    def test_casimir_inverse_fourth_power(self):
        self.assertAlmostEqual(g.casimir_rho(10e-9) / g.casimir_rho(100e-9), 1e4, places=6)

    def test_pressure_relation(self):
        self.assertAlmostEqual(g.casimir_pressure(30e-9), 3.0 * g.casimir_rho(30e-9), places=6)

    def test_results_file_baseline(self):
        b = load()["baseline"]
        self.assertAlmostEqual(b["rho_30nm_j_m3"], -535.031182, places=5)
        self.assertAlmostEqual(b["orders_short_30nm"], 37.509667, places=5)
        self.assertTrue(b["confirmed_against_gate08"])

    def test_baseline_rows_span_100_to_1_nm(self):
        gaps = [r["gap_nm"] for r in load()["baseline"]["rows"]]
        self.assertEqual(max(gaps), 100.0)
        self.assertEqual(min(gaps), 1.0)

    def test_gap_needed_for_need(self):
        d = g.casimir_gap_for_density(g.NEED)
        self.assertAlmostEqual(d / 1.2581e-17, 1.0, places=3)

    def test_plasma_model_factor_bounds(self):
        for nm in (1.0, 30.0, 100.0):
            f = g.plasma_model_factor(nm * 1e-9, 9.0)
            self.assertTrue(0.0 < f < 1.0)


class TestSourceSide(unittest.TestCase):
    def test_ford_roman_scalar_bound_scaling(self):
        self.assertAlmostEqual(g.qi_scalar_bound(1e-15) / g.qi_scalar_bound(2e-15), 16.0, places=9)

    def test_ford_roman_em_twice_scalar(self):
        self.assertAlmostEqual(g.qi_em_bound(1e-12) / g.qi_scalar_bound(1e-12), 2.0, places=12)

    def test_qi_duration_at_need(self):
        self.assertAlmostEqual(g.qi_duration_for_density(g.NEED) / 3.829e-26, 1.0, places=3)

    def test_every_source_entry_far_from_need(self):
        for e in load()["source_side"]["entries"]:
            self.assertGreater(e["orders_short_of_need"], 30.0, e["mechanism"])

    def test_best_gap_is_30nm_ideal(self):
        s = load()["source_side"]
        self.assertIn("30 nm", s["best_physically_valid_gap_entry"])
        self.assertAlmostEqual(s["best_physically_valid_gap_j_m3"], 535.031182, places=5)


class TestMetricSide(unittest.TestCase):
    def test_alcubierre_profile_and_derivative_match_analytic_form(self):
        radius, sigma = 2.0, 0.4
        denominator = 2.0 * math.tanh(sigma * radius)
        for r in (0.0, 1.3, 2.0, 6.0):
            left = sigma * (r + radius)
            right = sigma * (r - radius)
            expected = (math.tanh(left) - math.tanh(right)) / denominator
            derivative = sigma * (
                1.0 / math.cosh(left) ** 2 - 1.0 / math.cosh(right) ** 2
            ) / denominator
            with self.subTest(r=r):
                self.assertAlmostEqual(g.alcubierre_shape(r, radius, sigma), expected)
                self.assertAlmostEqual(
                    g.alcubierre_shape_derivative(r, radius, sigma), derivative,
                    delta=1e-9,
                )

    def test_alcubierre_peak_scales_with_speed_squared(self):
        full = g.alcubierre_peak_density(2.0, 0.4, v_over_c=1.0, samples=1001)[0]
        half = g.alcubierre_peak_density(2.0, 0.4, v_over_c=0.5, samples=1001)[0]
        self.assertAlmostEqual(half / full, 0.25, places=12)

    def test_alcubierre_energy_matches_spatial_density_integral(self):
        radius, sigma, speed = 2.0, 0.4, 0.5
        count = 10000
        step = (radius + 30.0 / sigma) / count
        denominator = 2.0 * math.tanh(sigma * radius)
        radial = 0.0
        for i in range(count):
            r = (i + 0.5) * step
            left = sigma * (r + radius)
            right = sigma * (r - radius)
            derivative = sigma * (
                1.0 / math.cosh(left) ** 2 - 1.0 / math.cosh(right) ** 2
            ) / denominator
            radial += r ** 2 * derivative ** 2 * step
        angle_step = math.pi / 2000
        angular = sum(
            math.sin((i + 0.5) * angle_step) ** 3 * angle_step
            for i in range(2000)
        ) * 2.0 * math.pi
        expected = -g.K_ALC * speed ** 2 * radial * angular
        actual = g.alcubierre_total_energy(radius, sigma, speed, samples=10001)
        self.assertAlmostEqual(actual / expected, 1.0, places=6)

    def test_reference_wall_density_from_hamiltonian_constraint(self):
        radius, sigma, speed = 23.0, 0.24, 0.1
        point = (0.0, radius, 0.0)
        step = 1e-3

        def shift(coords):
            r = math.sqrt(sum(x * x for x in coords))
            return -speed * g.alcubierre_shape(r, radius, sigma)

        gradient = []
        for axis in range(3):
            high, low = list(point), list(point)
            high[axis] += step
            low[axis] -= step
            gradient.append((shift(high) - shift(low)) / (2 * step))

        extrinsic = [
            [
                0.5 * ((gradient[i] if j == 0 else 0.0) +
                       (gradient[j] if i == 0 else 0.0))
                for j in range(3)
            ]
            for i in range(3)
        ]
        trace = sum(extrinsic[i][i] for i in range(3))
        norm_squared = sum(value * value for row in extrinsic for value in row)
        rho = g.C ** 4 / (16 * math.pi * g.G) * (trace ** 2 - norm_squared)

        derivative = sigma * (
            1.0 / math.cosh(2 * sigma * radius) ** 2 - 1.0
        ) / (2 * math.tanh(sigma * radius))
        expected = -g.K_ALC * speed ** 2 * derivative ** 2
        self.assertLess(rho, 0.0)
        self.assertAlmostEqual(rho / expected, 1.0, places=7)

    def test_sigma_matches_record_need(self):
        s = g.sigma_for_record_need(23.0)
        self.assertAlmostEqual(g.alcubierre_peak_density(23.0, s)[0] / g.NEED, 1.0, places=6)

    def test_peak_density_scales_with_sigma_squared(self):
        a = g.alcubierre_peak_density(23.0, 1.0)[0]
        b = g.alcubierre_peak_density(23.0, 2.0)[0]
        self.assertAlmostEqual(b / a, 4.0, places=3)

    def test_wall_widening_does_not_close_gap(self):
        m = load()["metric_side"]
        self.assertGreater(m["wall_widening_factor_to_reach_casimir_30nm"], 1e18)

    def test_speed_to_reach_casimir(self):
        m = load()["metric_side"]
        self.assertLess(m["speed_to_reach_casimir_30nm_v_over_c"], 1e-18)

    def test_bobrick_martire_zero_exotic(self):
        bm = load()["metric_side"]["bobrick_martire"]
        self.assertEqual(bm["exotic_negative_energy_required_j_m3"], 0.0)
        self.assertEqual(bm["exotic_gap_orders"], 0.0)

    def test_bobrick_martire_paper_scale_check(self):
        self.assertAlmostEqual(g.bm_shell_clock_slowing(g.M_EARTH, 10.0), 4.4e-4, delta=1e-5)

    def test_van_den_broeck_rows_present(self):
        rows = load()["metric_side"]["van_den_broeck"]["rows"]
        self.assertGreaterEqual(len(rows), 4)

    def test_lentz_contested(self):
        self.assertEqual(load()["metric_side"]["lentz"]["status"], "CONTESTED_NOT_USABLE_AS_POSITIVE_ENERGY_SOURCE")


class TestHonestyAndStatus(unittest.TestCase):
    def test_gate_status_open(self):
        gate = load()["gate"]
        self.assertEqual(gate["status"], "OPEN_PHYSICAL_SOURCE_REQUIRED")
        self.assertEqual(gate["substatus"], "HOLD_SOURCE_OPEN")
        self.assertFalse(gate["physical_source_built"])
        self.assertFalse(gate["gap_closed"])

    def test_credit_exact(self):
        self.assertEqual(load()["credit"], CREDIT)
        self.assertEqual(g.CREDIT, CREDIT)

    def test_two_ring_core_values(self):
        c = load()["two_ring_core"]
        self.assertEqual(c["gold_x_diameter_m"], 42.86)
        self.assertEqual(c["gold_y_diameter_m"], 36.61)
        self.assertEqual(c["brass_spine_diameter_m"], 29.91)
        self.assertEqual(c["copper_z_diameter_m"], 25.0)
        self.assertEqual(c["ledger_gw"], 54.03375)
        self.assertEqual(c["engine_bubble_m"], 46.0)

    def test_lab_plan_three_experiments(self):
        lp = load()["lab_plan_phase1"]
        for k in ("experiment_7A", "experiment_7B", "experiment_7C"):
            self.assertIn(k, lp)

    def test_decision_matrix_two_paths(self):
        dm = load()["decision_matrix"]
        self.assertEqual([d["path"] for d in dm], ["Path A", "Path B"])
        self.assertIn("HOLD_SOURCE_OPEN", dm[0]["status"])


class TestPackageSeparation(unittest.TestCase):
    def package_texts(self):
        out = {}
        for name in sorted(os.listdir(HERE)):
            p = os.path.join(HERE, name)
            if os.path.isfile(p) and name.endswith((".py", ".json", ".md", ".txt")):
                with open(p, encoding="utf-8") as fh:
                    out[name] = fh.read()
        return out

    def test_zero_excluded_project_references(self):
        pat = re.compile("q" + "9|quantum[\\s_-]*" + "9", re.IGNORECASE)
        for name, text in self.package_texts().items():
            self.assertIsNone(pat.search(text), name)

    def test_zero_multi_ring_study_references(self):
        pat = re.compile("si" + "x[\\s_-]*ring|" + "6[\\s_-]*ring", re.IGNORECASE)
        for name, text in self.package_texts().items():
            self.assertIsNone(pat.search(text), name)

    def test_report_exists_and_honest(self):
        self.assertTrue(os.path.exists(REPORT))
        with open(REPORT, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("HOLD_SOURCE_OPEN", text)
        self.assertIn("OPEN_PHYSICAL_SOURCE_REQUIRED", text)
        self.assertIn(CREDIT, text)
        self.assertIn("Path A", text)
        self.assertIn("Path B", text)

    def test_results_deterministic(self):
        with open(RESULTS, encoding="utf-8") as fh:
            expected = json.load(fh)
        rebuilt = g.build_results()
        self.assertEqual(rebuilt, g.build_results())
        assert_results_close(self, expected, rebuilt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
