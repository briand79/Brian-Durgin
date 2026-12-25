import numpy as np

import kerr_hawking_em_grav as kh


def test_gamma_anchor_schwarzschild():
    for family, w, g_kerr, g_ref in kh.gamma_anchor_check():
        err = float(np.max(np.abs(g_kerr - g_ref)))
        assert err < 2e-3, (family, err)


def test_scalar_total_reproduces_record():
    totals = kh.schwarzschild_totals()
    rel = abs(totals["scalar"] - kh.SCALAR_RECORD_POWER) / kh.SCALAR_RECORD_POWER
    assert rel < 0.01, rel
    assert 1.2e-5 < totals["em"] < 2.2e-5, totals["em"]
    assert 1.2e-6 < totals["grav"] < 2.8e-6, totals["grav"]
    assert totals["scalar"] > totals["em"] > totals["grav"]


def test_kerr_zero_spin_mode_share():
    em0 = kh.kerr_mode_power(-1, 1, 0.0)
    totals = kh.schwarzschild_totals()
    share = em0["power"] / totals["em"]
    assert 0.2 < share < 0.45, share
    grav0 = kh.kerr_mode_power(-2, 2, 0.0)
    share_g = grav0["power"] / totals["grav"]
    assert 0.1 < share_g < 0.35, share_g


def test_temperature_falls_with_spin():
    temps = [kh.horizon_terms(a)[1] for a in kh.SPINS]
    assert all(temps[i] > temps[i + 1] for i in range(len(temps) - 1))


def test_spin_enhancement():
    em = {a: kh.kerr_mode_power(-1, 1, a)["power"] for a in (0.0, 0.99)}
    grav = {a: kh.kerr_mode_power(-2, 2, a)["power"] for a in (0.0, 0.99)}
    assert em[0.99] > 20.0 * em[0.0], em
    assert grav[0.99] > 100.0 * grav[0.0], grav


def test_superradiant_gamma_negative():
    row = kh.kerr_mode_power(-2, 2, 0.99)
    assert float(np.min(row["gamma"])) < 0.0
    row0 = kh.kerr_mode_power(-2, 2, 0.0)
    assert float(np.min(row0["gamma"])) >= 0.0


if __name__ == "__main__":
    test_gamma_anchor_schwarzschild()
    test_scalar_total_reproduces_record()
    test_kerr_zero_spin_mode_share()
    test_temperature_falls_with_spin()
    test_spin_enhancement()
    test_superradiant_gamma_negative()
