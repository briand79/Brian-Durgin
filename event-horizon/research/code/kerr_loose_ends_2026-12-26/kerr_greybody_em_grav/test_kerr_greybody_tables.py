import numpy as np

import kerr_greybody_tables as kg
import excitation_greybody as eg


def test_zero_spin_matches_regge_wheeler_record():
    for mode in kg.MODES:
        row = kg.greybody_row(mode, 0.0)
        ref = kg.rw_reference(mode)
        err = float(np.max(np.abs(row["gamma"] - ref)))
        assert err < 2e-3, (mode, err)


def test_zero_spin_matches_published_table_values():
    for mode in ("em_l1m1", "grav_l2m2"):
        row = kg.greybody_row(mode, 0.0, kg.RECORD_W)
        err = float(np.max(np.abs(row["gamma"] - kg.RECORD_A0[mode])))
        assert err < 2e-3, (mode, err)


def test_flux_and_reflection_forms_agree():
    for mode in kg.MODES:
        for a in kg.SPINS:
            row = kg.greybody_row(mode, a)
            err = float(np.max(np.abs(
                row["gamma"] - row["gamma_reflection"])))
            tol = 3e-3 if a > 0.95 else 5e-4
            assert err < tol, (mode, a, err)


def test_superradiance_signs():
    for mode, m in (("em_l1m1", 1), ("grav_l2m2", 2)):
        for a in (0.9, 0.99):
            row = kg.greybody_row(mode, a)
            band = m * kg.omega_h(a)
            inside = row["omega"] < band
            outside = row["omega"] > band
            assert np.all(row["gamma"][inside] < 0.0), (mode, a)
            assert np.all(row["gamma"][outside] > 0.0), (mode, a)


def test_counter_rotating_free_and_monotone_recovery():
    row = kg.greybody_row("grav_l2m2", 0.99)
    assert row["gamma"][-1] < 0.0
    row = kg.greybody_row("em_l1m1", 0.0)
    assert np.all(np.diff(row["gamma"]) > 0.0)
    assert abs(row["gamma"][-1] - 1.0) < 0.05


def test_schwarzschild_absorption_limits():
    sigma_low = eg.absorption_cross_section(0.005, eg.POTENTIALS["scalar"])
    assert abs(sigma_low - 51.96) < 1.5, sigma_low
    sigma_high = eg.absorption_cross_section(1.5, eg.POTENTIALS["scalar"])
    assert abs(sigma_high - 86.59) < 2.0, sigma_high
    gamma_l0, _, _ = eg.greybody(np.array([0.0025]), 0,
                                  eg.POTENTIALS["scalar"])
    ratio = float(gamma_l0[0] / 0.0025 ** 2)
    assert abs(ratio - 16.26) < 0.6, ratio
    assert kg.sigma_abs_family("em", 0.005) < 0.05 * sigma_low
    assert kg.sigma_abs_family("grav", 0.005) < 0.05 * sigma_low


if __name__ == "__main__":
    test_zero_spin_matches_regge_wheeler_record()
    test_zero_spin_matches_published_table_values()
    test_flux_and_reflection_forms_agree()
    test_superradiance_signs()
    test_counter_rotating_free_and_monotone_recovery()
    test_schwarzschild_absorption_limits()
