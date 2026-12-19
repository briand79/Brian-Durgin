import numpy as np
from ringdown import LEAVER, evolve, extract, potential, radius_from_tortoise, tortoise

_cache = {}


def get(ell, dx=0.05):
    if (ell, dx) not in _cache:
        _cache[(ell, dx)] = extract(ell, dx=dx)
    return _cache[(ell, dx)]


def test_tortoise_roundtrip():
    r = np.array([2.5, 3.0, 6.0, 20.0, 100.0])
    assert np.max(np.abs(radius_from_tortoise(tortoise(r)) - r)) < 1e-8


def test_potential_peak_photon_sphere():
    r = np.linspace(2.1, 20.0, 40000)
    assert 2.7 < r[np.argmax(potential(r, 1.0, 2))] < 3.3


def test_waveform_finite_and_decays():
    t, y, *_ = get(2)
    assert np.all(np.isfinite(y))
    early = np.max(np.abs(y[(t > 15) & (t < 35)]))
    late = np.max(np.abs(y[(t > 90) & (t < 110)]))
    assert late < early / 20.0


def test_l2_matches_leaver():
    *_, f = get(2)
    assert f["err_re_pct"] < 0.5, f
    assert f["err_im_pct"] < 0.5, f


def test_l1_matches_leaver():
    *_, f = get(1)
    assert f["err_re_pct"] < 0.5, f
    assert f["err_im_pct"] < 0.5, f


def test_fit_residual_small():
    for ell in (1, 2):
        *_, f = get(ell)
        assert f["rel_residual"] < 0.01, (ell, f["rel_residual"])


def test_prony_agrees_with_fit():
    for ell in (1, 2):
        *_, f = get(ell)
        assert abs(f["prony_omega"].real - f["omega"].real) / f["omega"].real < 0.02
        assert abs(f["prony_omega"].imag - f["omega"].imag) / abs(f["omega"].imag) < 0.05


def test_window_stability():
    # Shifting the fit window later must not move omega much (pure QNM regime).
    from ringdown import fit_damped_sinusoid
    t, y, *_ = get(2)
    a = fit_damped_sinusoid(t, y, 50.0, 100.0, LEAVER[2].real)["omega"]
    b = fit_damped_sinusoid(t, y, 60.0, 110.0, LEAVER[2].real)["omega"]
    assert abs(a.real - b.real) / a.real < 0.01
    assert abs(a.imag - b.imag) / abs(a.imag) < 0.02


def test_resolution_convergence():
    *_, coarse = get(2, dx=0.1)
    *_, fine = get(2, dx=0.05)
    assert fine["err_re_pct"] <= coarse["err_re_pct"] + 0.05
    assert abs(fine["omega"].real - coarse["omega"].real) / fine["omega"].real < 0.01


def test_quality_factor_and_tau():
    *_, f = get(2)
    assert 2.3 < f["Q"] < 2.7          # Leaver Q = 2.50
    assert 9.5 < f["tau"] < 11.2       # tau = M/|w_I| ~ 10.34 M
