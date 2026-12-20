import math
import unittest

from wave_master import barrier_peak, calculate, mass_for_frequency, potential_r, qnm, radius_from_tortoise, run_wave, tortoise


class WaveMasterTests(unittest.TestCase):
    def test_barrier_peak_value(self):
        self.assertAlmostEqual(barrier_peak()["v0"], 0.247117, places=6)

    def test_barrier_peak_radius(self):
        self.assertAlmostEqual(barrier_peak()["r0"], 2.9517, places=4)

    def test_barrier_peak_tortoise(self):
        self.assertAlmostEqual(barrier_peak()["r_star0"], 1.4664, delta=0.0001)

    def test_tortoise_round_trip(self):
        self.assertAlmostEqual(radius_from_tortoise(tortoise(3.5)), 3.5, places=9)

    def test_potential_positive_outside_horizon(self):
        self.assertGreater(potential_r(3.0), 0.0)

    def test_potential_rejects_horizon(self):
        with self.assertRaises(ValueError):
            potential_r(2.0)

    def test_flat_split_even(self):
        result = run_wave(steps=500, barrier=False)
        self.assertAlmostEqual(result["left_fraction"], 0.5, places=6)
        self.assertAlmostEqual(result["right_fraction"], 0.5, places=6)

    def test_barrier_reflects_more_left(self):
        result = run_wave(steps=2000, barrier=True)
        self.assertGreater(result["left_fraction"], 0.70)
        self.assertLess(result["right_fraction"], 0.30)

    def test_fractions_sum_one(self):
        result = run_wave(steps=200, barrier=True)
        total = result["left_fraction"] + result["trapped_fraction"] + result["right_fraction"]
        self.assertAlmostEqual(total, 1.0, places=12)

    def test_cfl_rejected(self):
        with self.assertRaises(ValueError):
            run_wave(dx=0.1, dt=0.2)

    def test_design_mass_440(self):
        self.assertAlmostEqual(mass_for_frequency(440.0), 35.48, places=2)

    def test_qnm_frequency_round_trip(self):
        self.assertAlmostEqual(qnm(mass_for_frequency(440.0))["frequency_hz"], 440.0, places=9)

    def test_qnm_gamma(self):
        self.assertAlmostEqual(qnm(mass_for_frequency(440.0))["gamma_hz"], 88.1, places=1)

    def test_qnm_tau(self):
        self.assertAlmostEqual(qnm(mass_for_frequency(440.0))["tau_seconds"], 0.00181, places=5)

    def test_master_holds_source_open(self):
        self.assertEqual(calculate()["state"], "HOLD_SOURCE_OPEN")

    def test_master_ledger(self):
        self.assertAlmostEqual(calculate()["master_computer"]["ledger_gw"], 34.7 + 16.0 * 23.2 / 24.0, places=9)

    def test_wave_supplies_no_negative_rho(self):
        self.assertEqual(calculate()["wave_negative_rho_j_m3"], 0.0)

    def test_no_bubble_claim(self):
        self.assertFalse(calculate()["bubble_claim"])


if __name__ == "__main__":
    unittest.main()
