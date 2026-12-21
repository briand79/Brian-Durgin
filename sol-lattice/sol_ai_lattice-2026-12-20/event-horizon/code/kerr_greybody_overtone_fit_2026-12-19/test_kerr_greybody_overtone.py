import numpy as np

from kerr_greybody_overtone import (
    MODES,
    OMEGAS,
    SPINS,
    fit_modes,
    greybody_mode,
    greybody_table,
    radius_from_tortoise,
    spheroidal_a,
    superradiant_peak,
    synthetic_waveform,
    tortoise,
    evolve_scalar_l1,
)

RW_EM = np.array([6.8023985e-05, 0.0019758463, 0.12997392, 0.82585803,
                  0.99098259, 0.99953807, 0.99999856, 1.0])
RW_GRAV = np.array([2.6874124e-08, 3.0552266e-06, 0.00086759366,
                    0.054790582, 0.68982136, 0.98451545, 0.99996846, 1.0])


def test_tortoise_roundtrip():
    for a in SPINS:
        xs = np.array([-25.0, -10.0, 0.0, 10.0, 80.0])
        rs = radius_from_tortoise(xs, a)
        assert np.max(np.abs(tortoise(rs, a) - xs)) < 1e-9


def test_spheroidal_limits():
    assert abs(spheroidal_a(-1, 1, 1, 0.0) - 2.0) < 1e-10
    assert abs(spheroidal_a(-2, 2, 2, 0.0) - 4.0) < 1e-10
    assert abs(spheroidal_a(-1, 1, 1, 0.5, n_basis=16)
               - spheroidal_a(-1, 1, 1, 0.5, n_basis=48)) < 1e-9
    assert abs(spheroidal_a(-2, 2, 2, 0.9, n_basis=16)
               - spheroidal_a(-2, 2, 2, 0.9, n_basis=48)) < 1e-9


def test_schwarzschild_em_matches_regge_wheeler():
    result = greybody_mode(-1, 1, 0.0, OMEGAS)
    assert np.max(np.abs(result["gamma"] - RW_EM)) < 2e-5
    assert np.max(np.abs(result["gamma"][2:6] - RW_EM[2:6])
                  / RW_EM[2:6]) < 5e-4


def test_schwarzschild_grav_matches_regge_wheeler():
    result = greybody_mode(-2, 2, 0.0, OMEGAS)
    assert np.max(np.abs(result["gamma"] - RW_GRAV)) < 2e-5
    assert np.max(np.abs(result["gamma"][2:6] - RW_GRAV[2:6])
                  / RW_GRAV[2:6]) < 5e-4


def test_superradiant_sign_and_band_edge():
    for s, l in MODES:
        for a in SPINS[1:]:
            result = greybody_mode(s, l, a, OMEGAS)
            inside = result["k_horizon"] < 0.0
            assert np.all(result["gamma"][inside] < 0.0)
            assert np.all(result["gamma"][~inside] > 0.0)
            r_plus = 1.0 + np.sqrt(1.0 - a * a)
            edge = l * a / (2.0 * r_plus)
            at_edge = greybody_mode(s, l, a, np.array([edge]))
            assert abs(at_edge["gamma"][0]) < 1e-12


def test_greybody_bounds_and_high_frequency():
    for row in greybody_table():
        assert np.all(row["gamma"] <= 1.0 + 1e-12)
        assert row["gamma"][-1] > 0.99999
        assert np.all(np.isfinite(row["gamma"]))


def test_reflection_crosscheck():
    for s, l in MODES:
        for a in (0.0, 0.6, 0.9):
            result = greybody_mode(s, l, a, OMEGAS)
            diff = np.abs(result["gamma"] - result["gamma_reflection"])
            assert np.max(diff[1:]) < 5e-4


def test_step_convergence():
    for s, l, a, w in ((-1, 1, 0.99, 0.4), (-2, 2, 0.99, 0.834),
                       (-2, 2, 0.0, 0.3)):
        base = greybody_mode(s, l, a, np.array([w]))
        fine = greybody_mode(s, l, a, np.array([w]), step_scale=0.5)
        assert abs(base["gamma"][0] - fine["gamma"][0]) < 5e-6


def test_extraction_convergence():
    for s, l, a, w in ((-1, 1, 0.99, 0.4), (-2, 2, 0.99, 0.7)):
        base = greybody_mode(s, l, a, np.array([w]))
        moved = greybody_mode(s, l, a, np.array([w]), x_out=220.0)
        terms = greybody_mode(s, l, a, np.array([w]), n_terms=14)
        assert abs(base["gamma"][0] - moved["gamma"][0]) < 5e-6
        assert abs(base["gamma"][0] - terms["gamma"][0]) < 2e-9


def test_superradiant_peaks():
    em_peak = superradiant_peak(-1, 1, 0.99)
    grav_peak = superradiant_peak(-2, 2, 0.99)
    assert -0.045 < em_peak["gamma"] < -0.035
    assert 0.35 < em_peak["omega"] < em_peak["band_edge"]
    assert -0.65 < grav_peak["gamma"] < -0.45
    assert 0.75 < grav_peak["omega"] < grav_peak["band_edge"]


def test_low_frequency_scaling():
    em = greybody_mode(-1, 1, 0.0, np.array([0.025, 0.05]))
    grav = greybody_mode(-2, 2, 0.0, np.array([0.05, 0.1]))
    assert 15.0 < em["gamma"][1] / em["gamma"][0] < 25.0
    assert 90.0 < grav["gamma"][1] / grav["gamma"][0] < 140.0


def test_synthetic_overtone_recovery():
    t, y, true_amplitudes = synthetic_waveform()
    one = fit_modes(t, y, 0.0, 60.0, 1, reference=0.0)
    three = fit_modes(t, y, 0.0, 60.0, 3, reference=0.0)
    assert three["relative_rms"] < one["relative_rms"] / 10.0
    assert np.max(np.abs(three["amplitudes_reference"]
                         - true_amplitudes)) < 0.01


def test_fdtd_overtone_improvement():
    t, y = evolve_scalar_l1()
    for start in (30.0, 35.0, 40.0):
        one = fit_modes(t, y, start, 90.0, 1)
        two = fit_modes(t, y, start, 90.0, 2)
        three_tail = fit_modes(t, y, start, 90.0, 3, tail=True)
        assert two["relative_rms"] < one["relative_rms"] / 4.0
        assert three_tail["relative_rms"] < one["relative_rms"] / 50.0
        assert 0.30 < three_tail["magnitudes_reference"][0] < 0.33
        assert 0.30 < three_tail["magnitudes_reference"][1] < 0.37


def test_fdtd_amplitude_stability():
    t, y = evolve_scalar_l1()
    rows = [fit_modes(t, y, start, 90.0, 3, tail=True)
            for start in (30.0, 35.0, 40.0)]
    mags = np.array([row["magnitudes_reference"] for row in rows])
    assert np.max(mags[:, 0]) - np.min(mags[:, 0]) < 0.01
    assert np.max(mags[:, 1]) - np.min(mags[:, 1]) < 0.03
    assert np.all((mags[:, 2] > 0.12) & (mags[:, 2] < 0.32))


def test_fdtd_resolution():
    t_coarse, y_coarse = evolve_scalar_l1(dx=0.1)
    t_fine, y_fine = evolve_scalar_l1(dx=0.05)
    coarse = fit_modes(t_coarse, y_coarse, 35.0, 90.0, 3, tail=True)
    fine = fit_modes(t_fine, y_fine, 35.0, 90.0, 3, tail=True)
    assert np.max(np.abs(coarse["magnitudes_reference"]
                         - fine["magnitudes_reference"])) < 0.03


if __name__ == "__main__":
    test_tortoise_roundtrip()
    test_spheroidal_limits()
    test_schwarzschild_em_matches_regge_wheeler()
    test_schwarzschild_grav_matches_regge_wheeler()
    test_superradiant_sign_and_band_edge()
    test_greybody_bounds_and_high_frequency()
    test_reflection_crosscheck()
    test_step_convergence()
    test_extraction_convergence()
    test_superradiant_peaks()
    test_low_frequency_scaling()
    test_synthetic_overtone_recovery()
    test_fdtd_overtone_improvement()
    test_fdtd_amplitude_stability()
    test_fdtd_resolution()
