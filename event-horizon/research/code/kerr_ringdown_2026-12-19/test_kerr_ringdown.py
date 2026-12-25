import numpy as np

from kerr_ringdown import (
    CENTER,
    FIT_END,
    LEAVER,
    OBSERVER,
    SPINS,
    X_MAX,
    X_MIN,
    coefficients,
    extract,
    fit_two_mode,
    horizons,
    radius_from_tortoise,
    tortoise,
)

_cache = {}


def get(spin, dx=0.05, courant=0.9):
    key = (spin, dx, courant)
    if key not in _cache:
        _cache[key] = extract(spin, dx=dx, courant=courant)
    return _cache[key]


def test_tortoise_roundtrip():
    x = np.array([-20.0, -10.0, 0.0, 10.0, 40.0])
    for spin in SPINS:
        r = radius_from_tortoise(x, spin)
        assert np.max(np.abs(tortoise(r, spin) - x)) < 1e-8


def test_schwarzschild_coefficient_limit():
    r = np.array([2.5, 3.0, 6.0, 20.0])
    c2, drag, c0 = coefficients(r, 0.0)
    assert np.allclose(c2, 1.0)
    assert np.allclose(drag, 0.0)
    assert np.allclose(c0, -2.0 * (1.0 - 2.0 / r) / r**2)


def test_horizon_coefficients():
    for spin in (0.3, 0.6, 0.9):
        r_plus, _ = horizons(spin)
        omega_h = spin / (2.0 * r_plus)
        c2, drag, c0 = coefficients(np.array([r_plus]), spin)
        assert abs(c2[0] - 1.0) < 1e-12
        assert abs(drag[0] - 2.0 * omega_h) < 1e-12
        assert abs(c0[0] - omega_h**2) < 1e-12


def test_waveform_finite_and_decays():
    t, y, *_ = get(0.9)
    assert np.all(np.isfinite(y))
    early = np.max(np.abs(y[(t > 15.0) & (t < 35.0)]))
    late = np.max(np.abs(y[(t > 90.0) & (t < 110.0)]))
    assert late < early / 10.0


def test_spin_zero_matches_leaver():
    *_, fit = get(0.0)
    assert fit["err_re_pct"] < 0.5
    assert fit["err_im_pct"] < 0.5


def test_mid_spins_match_leaver():
    for spin in (0.3, 0.6):
        *_, fit = get(spin)
        assert fit["err_re_pct"] < 0.5
        assert fit["err_im_pct"] < 1.0


def test_high_spin_honest_bound():
    *_, fit = get(0.9)
    assert fit["err_re_pct"] < 0.5
    assert fit["err_im_pct"] < 2.0


def test_spin_trend():
    fits = [get(spin)[4] for spin in SPINS]
    real = [fit["omega"].real for fit in fits]
    imag = [abs(fit["omega"].imag) for fit in fits]
    assert all(real[i] < real[i + 1] for i in range(3))
    assert all(imag[i] > imag[i + 1] for i in range(3))


def test_prony_agrees_with_fit():
    for spin in SPINS:
        *_, fit = get(spin)
        prony_omega = fit["prony"]["omega"]
        assert abs(prony_omega.real - fit["omega"].real) / fit["omega"].real < 0.01
        assert abs(prony_omega.imag - fit["omega"].imag) / abs(fit["omega"].imag) < 0.01


def test_fit_residuals_small():
    for spin in SPINS:
        *_, fit = get(spin)
        assert fit["rel_residual"] < 0.01
        assert fit["prony"]["rel_residual"] < 0.01


def test_retrograde_branch():
    retro_real = []
    for spin in SPINS:
        *_, fit = get(spin)
        assert fit["omega_retro"].real < 0.0
        assert fit["omega_retro"].imag < 0.0
        retro_real.append(abs(fit["omega_retro"].real))
        if spin > 0.0:
            assert abs(fit["amplitude"]) > abs(fit["amplitude_retro"])
    assert all(retro_real[i] > retro_real[i + 1] for i in range(3))


def test_window_stability():
    t, y, *_ = get(0.6)
    omegas = [
        fit_two_mode(t, y, start, start + 50.0)["omega"]
        for start in (50.0, 60.0, 70.0)
    ]
    real = np.array([w.real for w in omegas])
    imag = np.array([abs(w.imag) for w in omegas])
    assert (real.max() - real.min()) / real.mean() < 0.01
    assert (imag.max() - imag.min()) / imag.mean() < 0.02


def test_dx_convergence():
    fits = [get(0.9, dx=dx)[4] for dx in (0.1, 0.05, 0.025)]
    real = np.array([fit["omega"].real for fit in fits])
    imag = np.array([abs(fit["omega"].imag) for fit in fits])
    assert (real.max() - real.min()) / real.mean() < 0.001
    assert (imag.max() - imag.min()) / imag.mean() < 0.001
    assert abs(fits[2]["err_im_pct"] - fits[0]["err_im_pct"]) < 0.1


def test_dt_convergence():
    *_, base = get(0.9, dx=0.05, courant=0.9)
    *_, half = get(0.9, dx=0.05, courant=0.45)
    assert abs(half["omega"].real - base["omega"].real) / base["omega"].real < 0.001
    assert abs(half["omega"].imag - base["omega"].imag) / abs(base["omega"].imag) < 0.001


def test_boundary_reflections_causally_excluded():
    left_return = (CENTER - X_MIN) + (OBSERVER - X_MIN)
    right_return = (X_MAX - CENTER) + (X_MAX - OBSERVER)
    assert FIT_END < left_return
    assert FIT_END < right_return


def test_quality_factor_and_tau():
    *_, fit = get(0.9)
    assert 2.8 < fit["Q"] < 3.2
    assert 12.5 < fit["tau"] < 15.0
    assert abs(LEAVER[0.99].real - 0.493423) < 1e-12
