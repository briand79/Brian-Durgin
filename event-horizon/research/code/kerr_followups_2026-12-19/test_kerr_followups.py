import unittest

import numpy as np

from kerr_followups import (EM_RW_A0, FREQUENCIES, GRAV_RW_A0,
                            GREYBODY_OMEGAS, RW_GREYBODY_EM, RW_GREYBODY_GRAV,
                            SPINS_GREYBODY, SPINS_OVERTONE, contour_overtone_factor,
                            greybody_mode, greybody_table, leaver_residual,
                            overtone_table, peak_table, spheroidal_a,
                            spheroidal_table)


class TestOvertoneFactors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = overtone_table()
        cls.by_key = {(r["spin_weight"], r["spin"], r["n"]): r
                      for r in cls.rows}

    def test_table_shape(self):
        self.assertEqual(len(self.rows), 20)
        for s in (-1, -2):
            for spin in SPINS_OVERTONE:
                for n in (1, 2):
                    self.assertIn((s, spin, n), self.by_key)

    def test_em_zero_spin_matches_regge_wheeler(self):
        for n in (1, 2):
            row = self.by_key[(-1, 0.0, n)]
            self.assertLess(abs(row["factor"] - EM_RW_A0[n]), 1e-5)

    def test_grav_zero_spin_matches_regge_wheeler(self):
        for n in (1, 2):
            row = self.by_key[(-2, 0.0, n)]
            self.assertLess(abs(row["factor"] - GRAV_RW_A0[n]), 5e-5)

    def test_factors_finite(self):
        for row in self.rows:
            self.assertTrue(np.isfinite(row["factor"].real))
            self.assertTrue(np.isfinite(row["factor"].imag))
            self.assertGreater(abs(row["factor"]), 0.01)

    def test_contour_end_decay(self):
        for row in self.rows:
            self.assertLess(abs(row["p_end"]), 0.05)

    def test_leaver_residuals(self):
        for (s, l), table in FREQUENCIES.items():
            for spin, omegas in table.items():
                for n in (1, 2):
                    self.assertLess(leaver_residual(s, l, spin, omegas[n], n),
                                    2e-9)

    def test_damping_ordering(self):
        for table in FREQUENCIES.values():
            for omegas in table.values():
                self.assertGreater(abs(omegas[1].imag), abs(omegas[0].imag))
                self.assertGreater(abs(omegas[2].imag), abs(omegas[1].imag))

    def test_step_convergence(self):
        base = contour_overtone_factor(-1, 1, 0.6, 1)
        fine = contour_overtone_factor(-1, 1, 0.6, 1, h=0.002)
        self.assertLess(abs(fine["factor"] - base["factor"]), 5e-5)

    def test_half_width_convergence(self):
        base = contour_overtone_factor(-2, 2, 0.0, 2)
        wide = contour_overtone_factor(-2, 2, 0.0, 2, half_width=6.0)
        self.assertLess(abs(wide["factor"] - base["factor"]), 1e-4)


class TestGreybody(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = greybody_table()
        cls.by_key = {(r["s"], r["spin"]): r for r in cls.rows}

    def test_table_shape(self):
        self.assertEqual(len(self.rows), 8)
        for row in self.rows:
            self.assertEqual(len(row["gamma"]), len(GREYBODY_OMEGAS))

    def test_zero_spin_matches_regge_wheeler(self):
        em = self.by_key[(-1, 0.0)]
        grav = self.by_key[(-2, 0.0)]
        self.assertLess(np.max(np.abs(em["gamma"] - RW_GREYBODY_EM)), 2e-5)
        self.assertLess(np.max(np.abs(grav["gamma"] - RW_GREYBODY_GRAV)), 2e-5)

    def test_superradiant_sign(self):
        for row in self.rows:
            inside = row["k_horizon"] < 0.0
            if np.any(inside):
                self.assertTrue(np.all(row["gamma"][inside] < 0.0))
            if np.any(~inside):
                self.assertTrue(np.all(row["gamma"][~inside] > 0.0))

    def test_band_edge_zero(self):
        for s, l in ((-1, 1), (-2, 2)):
            for a in SPINS_GREYBODY[1:]:
                r_plus = 1.0 + np.sqrt(1.0 - a * a)
                edge = l * a / (2.0 * r_plus)
                at_edge = greybody_mode(s, l, a, np.array([edge]))
                self.assertLess(abs(at_edge["gamma"][0]), 1e-10)

    def test_bounds_and_high_frequency(self):
        for row in self.rows:
            self.assertTrue(np.all(row["gamma"] <= 1.0 + 1e-12))
            self.assertGreater(row["gamma"][-1], 0.99999)
            self.assertTrue(np.all(np.isfinite(row["gamma"])))

    def test_gamma_min_peaks(self):
        peaks = {(p["s"], p["spin"]): p for p in peak_table()}
        self.assertLess(abs(peaks[(-1, 0.99)]["gamma"] - (-0.040652)), 5e-4)
        self.assertLess(abs(peaks[(-2, 0.99)]["gamma"] - (-0.547555)), 5e-3)
        self.assertLess(abs(peaks[(-2, 0.9)]["gamma"] - (-0.064201)), 2e-3)
        self.assertLess(abs(peaks[(-1, 0.6)]["gamma"] - (-0.001046)), 2e-4)
        for peak in peaks.values():
            self.assertLess(peak["omega"], peak["band_edge"])
            self.assertLess(peak["gamma"], 0.0)


class TestSpheroidal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = spheroidal_table()
        cls.by_key = {(r["s"], r["l"], r["spin"]): r for r in cls.rows}

    def test_table_shape(self):
        self.assertEqual(len(self.rows), 55)

    def test_zero_spin_limits(self):
        for row in self.rows:
            if row["spin"] == 0.0:
                target = row["l"] * (row["l"] + 1) - row["s"] * (row["s"] + 1)
                self.assertLess(abs(row["big_a"] - target), 1e-9)

    def test_basis_convergence_drift(self):
        self.assertLess(max(r["drift"] for r in self.rows), 1e-10)

    def test_leaver_residuals_small(self):
        self.assertLess(max(r["resid"] for r in self.rows), 1e-10)

    def test_known_eigenvalues_at_high_spin(self):
        scalar = self.by_key[(0, 1, 0.99)]
        self.assertLess(abs(scalar["big_a"] - (1.95228669 + 0.00717940j)), 1e-6)
        grav = self.by_key[(-2, 2, 0.99)]
        self.assertLess(abs(grav["big_a"] - (1.11964493 + 0.11795392j)), 1e-6)

    def test_known_frequencies(self):
        self.assertLess(abs(self.by_key[(0, 3, 0.99)]["omega"]
                            - (1.3686344933 - 0.0302444534j)), 1e-8)
        self.assertLess(abs(self.by_key[(-2, 4, 0.99)]["omega"]
                            - (1.7731362936 - 0.0294746608j)), 1e-8)
        self.assertLess(abs(self.by_key[(-1, 1, 0.0)]["omega"]
                            - (0.2482632642 - 0.0924877180j)), 1e-8)

    def test_spheroidal_zero_coupling(self):
        self.assertLess(abs(spheroidal_a(-1, 1, 1, 0.0) - 2.0), 1e-12)
        self.assertLess(abs(spheroidal_a(-2, 2, 2, 0.0) - 4.0), 1e-12)
        self.assertLess(abs(spheroidal_a(0, 4, 4, 0.0) - 20.0), 1e-12)


if __name__ == "__main__":
    unittest.main()
