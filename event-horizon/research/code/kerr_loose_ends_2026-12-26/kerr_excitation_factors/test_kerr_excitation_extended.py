import numpy as np

import kerr_excitation_extended as kx
import kerr_excitation as ke


def test_zero_spin_frequencies_match_record():
    for mode in kx.MODES:
        roots = kx.frequency_path(mode)
        err = abs(roots[0.0] - kx.RECORD_OMEGA_A0[mode])
        assert err < 1e-5, (mode, roots[0.0], err)


def test_zero_spin_factors_match_record():
    for mode in kx.MODES:
        roots = kx.frequency_path(mode)
        row = kx.excitation_row(mode, 0.0, roots[0.0])
        tol = 3e-5 if mode == "em_l1m1" else 1e-5
        err = abs(row["factor"] - kx.RECORD_A0[mode])
        assert err < tol, (mode, row["factor"], err)


def test_tabulated_modes_match_prior_kerr_package():
    for mode, name in (("scalar_l1m1", "scalar_l1m1"),
                       ("grav_l2m2", "grav_l2m2")):
        roots = kx.frequency_path(mode)
        for a in kx.SPINS:
            tabulated = ke.MODES[name][2][a]
            assert abs(roots[a] - tabulated) < 1e-6, (mode, a, roots[a])
            mine = kx.excitation_row(mode, a, roots[a])
            ref = ke.excitation_factor(name, a)
            err = abs(mine["factor"] - ref["factor"])
            assert err < 1e-4, (mode, a, mine["factor"], ref["factor"])


def test_abs_factor_falls_with_spin_for_record_modes():
    for mode in ("scalar_l1m1", "grav_l2m2"):
        roots = kx.frequency_path(mode)
        mags = [abs(kx.excitation_row(mode, a, roots[a])["factor"])
                for a in kx.SPINS]
        assert all(mags[i] > mags[i + 1] for i in range(len(mags) - 1)), (
            mode, mags)


def test_step_convergence_at_high_spin():
    roots = kx.frequency_path("grav_l2m2")
    coarse = kx.excitation_row("grav_l2m2", 0.9, roots[0.9])
    fine = kx.excitation_row("grav_l2m2", 0.9, roots[0.9], h_step=0.0025)
    err = abs(coarse["factor"] - fine["factor"])
    assert err < 2e-5, err


if __name__ == "__main__":
    test_zero_spin_frequencies_match_record()
    test_zero_spin_factors_match_record()
    test_tabulated_modes_match_prior_kerr_package()
    test_abs_factor_falls_with_spin_for_record_modes()
    test_step_convergence_at_high_spin()
