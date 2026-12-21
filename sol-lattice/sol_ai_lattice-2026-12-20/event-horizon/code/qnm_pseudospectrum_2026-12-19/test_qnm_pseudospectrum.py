import numpy as np

import qnm_pseudospectrum as qp


def test_unperturbed_poles_recover_known():
    for l in (1, 2):
        w, resid = qp.find_fundamental(l)
        assert abs(w - qp.KNOWN[(l, 0)]) < 2e-5, (l, w)
        assert abs(resid) < 1e-8, (l, resid)


def test_fundamental_shifts_linear_and_small():
    rows = qp.pole_shift_table(eps_levels=(0.002, 0.01))
    assert len(rows) == 12
    for row in rows:
        assert row["kappa"] < 0.35, row
        assert row["shift"] < 0.004, row
    for l in (1, 2):
        small = [r for r in rows if r["l"] == l and r["kind"] == "peak"
                 and r["eps"] == 0.002][0]
        big = [r for r in rows if r["l"] == l and r["kind"] == "peak"
               and r["eps"] == 0.01][0]
        ratio = big["shift"] / small["shift"]
        assert 3.5 < ratio < 6.5, ratio


def test_overtone_amplitudes_fragile_fundamental_stable():
    rows = qp.overtone_amplitude_table(eps_levels=(0.0, 0.05))
    base, moved = rows
    assert base["relative_rms"] < 0.005, base["relative_rms"]
    fund_drift = abs(moved["magnitudes"][0] - base["magnitudes"][0]) / base["magnitudes"][0]
    over_drift = abs(moved["magnitudes"][1] - base["magnitudes"][1]) / base["magnitudes"][1]
    over2_drift = abs(moved["magnitudes"][2] - base["magnitudes"][2]) / base["magnitudes"][2]
    assert fund_drift < 0.01, fund_drift
    assert over_drift > 0.15, over_drift
    assert over2_drift > 0.3, over2_drift
    assert moved["relative_rms"] > 3.0 * base["relative_rms"]


def test_overtone_profile_shallow():
    t, y = qp.evolve(1, None, 0.0)
    _, profile = qp.overtone_profile(t, y)
    assert profile["true"] == 1.0
    assert min(profile.values()) < 0.6
    assert max(profile.values()) > 1.5


def test_modes_improve_fit():
    t, y = qp.evolve(1, None, 0.0)
    f1 = qp.fit_fixed_modes(t, y, 30.0, 90.0, 1, tail=True)
    f3 = qp.fit_fixed_modes(t, y, 30.0, 90.0, 3, tail=True)
    assert f3["relative_rms"] < 0.1 * f1["relative_rms"]


if __name__ == "__main__":
    test_unperturbed_poles_recover_known()
    test_fundamental_shifts_linear_and_small()
    test_overtone_amplitudes_fragile_fundamental_stable()
    test_overtone_profile_shallow()
    test_modes_improve_fit()
