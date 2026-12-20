import unittest

from overtone_excitation import (KERR_SCALAR, PRIOR_FUNDAMENTAL,
                                 SCHWARZSCHILD, kerr_scalar_factor,
                                 kerr_series, kerr_table,
                                 schwarzschild_factor, schwarzschild_table,
                                 spheroidal_a)


class TestOvertoneExcitation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schw = schwarzschild_table()
        cls.kerr = kerr_table()

    def test_schwarzschild_table_shape(self):
        self.assertEqual(len(self.schw), 9)
        self.assertEqual([r["n"] for r in self.schw],
                         [0, 1, 2, 0, 1, 2, 0, 1, 2])

    def test_kerr_table_shape(self):
        self.assertEqual(len(self.kerr), 6)
        self.assertEqual([r["spin"] for r in self.kerr],
                         [0.0, 0.0, 0.6, 0.6, 0.9, 0.9])
        self.assertEqual([r["n"] for r in self.kerr], [1, 2, 1, 2, 1, 2])

    def test_fundamental_matches_prior_package(self):
        for row in self.schw:
            if row["n"] == 0:
                prior = PRIOR_FUNDAMENTAL[row["family"]]
                self.assertLess(abs(row["factor"] - prior), 2e-6)

    def test_kerr_zero_spin_matches_schwarzschild_scalar_l1(self):
        schw = {r["n"]: r["factor"] for r in self.schw
                if r["family"] == "scalar_l1"}
        for row in self.kerr:
            if row["spin"] == 0.0:
                self.assertLess(abs(row["factor"] - schw[row["n"]]), 2e-6)

    def test_overtone_damping_ordering(self):
        for family, (l_val, c_val, omegas) in SCHWARZSCHILD.items():
            self.assertGreater(abs(omegas[1].imag), abs(omegas[0].imag))
            self.assertGreater(abs(omegas[2].imag), abs(omegas[1].imag))
            self.assertLess(omegas[1].real, omegas[0].real)
            self.assertLess(omegas[2].real, omegas[1].real)
        for spin, omegas in KERR_SCALAR.items():
            self.assertGreater(abs(omegas[1].imag), abs(omegas[0].imag))

    def test_tail_decay_at_contour_end(self):
        for row in self.schw + self.kerr:
            self.assertLess(abs(row["p_end"]), 2e-3)

    def test_magnitude_growth_first_overtone(self):
        by_family = {}
        for row in self.schw:
            by_family.setdefault(row["family"], {})[row["n"]] = abs(
                row["factor"])
        for family, values in by_family.items():
            self.assertGreater(values[1], values[0])

    def test_kerr_magnitude_grows_with_spin(self):
        by_n = {}
        for row in self.kerr:
            by_n.setdefault(row["n"], {})[row["spin"]] = abs(row["factor"])
        for n_over, values in by_n.items():
            self.assertGreater(values[0.6], values[0.0])
            self.assertGreater(values[0.9], values[0.6])

    def test_spheroidal_zero_spin(self):
        val = spheroidal_a(0, 1, 1, 0.0)
        self.assertLess(abs(val - 2.0), 1e-10)

    def test_kerr_series_second_coefficient(self):
        w = KERR_SCALAR[0.9][0]
        a = 0.9
        m = 1
        a_lm = spheroidal_a(0, 1, 1, a * w)
        lam = a_lm + a * a * w * w - 2.0 * a * m * w
        b = kerr_series(w, a, m, lam)
        q = 1j * w
        expected = (-2.0 * a * m * w - lam) / (2.0 * q)
        self.assertLess(abs(b[2] - expected), 1e-10)
        self.assertEqual(b[1], 1.0 + 0j)

    def test_step_halving_convergence(self):
        base = schwarzschild_factor("scalar_l1", 2)
        fine = schwarzschild_factor("scalar_l1", 2, h=0.002)
        self.assertLess(abs(fine["factor"] - base["factor"]), 5e-6)

    def test_half_width_convergence(self):
        base = kerr_scalar_factor(0.9, 2)
        wider = kerr_scalar_factor(0.9, 2, half_width=6.0)
        self.assertLess(abs(wider["factor"] - base["factor"]), 2e-5)

    def test_tail_length_convergence(self):
        base = schwarzschild_factor("grav_l2", 1)
        longer = schwarzschild_factor("grav_l2", 1, tail_scale=1.15)
        self.assertLess(abs(longer["factor"] - base["factor"]), 1e-6)

    def test_theta_convergence(self):
        base = kerr_scalar_factor(0.6, 1)
        shifted = kerr_scalar_factor(
            0.6, 1, theta_deg=base["theta_deg"] - 5.0)
        self.assertLess(abs(shifted["factor"] - base["factor"]), 1e-6)

    def test_known_overtone_values(self):
        schw = {(r["family"], r["n"]): r["factor"] for r in self.schw}
        self.assertLess(abs(schw[("scalar_l1", 1)]
                            - (0.02896600 + 0.18882132j)), 2e-5)
        self.assertLess(abs(schw[("grav_l2", 2)]
                            - (-0.19028776 + 0.01574521j)), 2e-5)
        kerr = {(r["spin"], r["n"]): r["factor"] for r in self.kerr}
        self.assertLess(abs(kerr[(0.9, 2)]
                            - (-0.03492190 + 0.43284719j)), 2e-5)


if __name__ == "__main__":
    unittest.main()
