import numpy as np

import kerr_hawking_totals as kt
import excitation_greybody as eg

W = np.array([0.05, 0.1, 0.2, 0.3, 0.5])


def test_scalar_zero_spin_matches_regge_wheeler():
    for l in (0, 1, 2, 3):
        row = kt.scalar_greybody_mode(l, 0, 0.0, W)
        ref, _, _ = eg.greybody(W, l, eg.POTENTIALS["scalar"])
        err = float(np.max(np.abs(row["gamma"] - ref)))
        assert err < 2e-3, (l, err)


def test_roundoff_does_not_make_zero_transmission_negative():
    row = kt.scalar_greybody_mode(4, 0, 0.0, kt.OMEGAS)
    assert float(np.min(row["gamma"])) == 0.0
    assert np.all(row["gamma"] >= 0.0)


def test_scalar_kerr_matches_corrected_anchors():
    row = kt.scalar_greybody_mode(1, 1, 0.9, W)
    anchors = np.array([-3.87490e-5, -2.49573e-4, -1.34412e-3,
                        -1.34137e-3, 0.932811])
    rel = np.abs(row["gamma"] - anchors) / np.maximum(np.abs(anchors), 1e-3)
    assert float(np.max(rel)) < 0.02, rel


def test_teukolsky_zero_spin_m_degeneracy():
    for s, l, family in ((-1, 1, "em"), (-1, 2, "em"), (-2, 2, "grav"),
                         (-2, 3, "grav")):
        ref, _, _ = eg.greybody(W, l, eg.POTENTIALS[family])
        for m in range(-l, l + 1):
            row = kt.teukolsky_greybody_mode_m(s, l, m, 0.0, W)
            err = float(np.max(np.abs(row["gamma"] - ref)))
            assert err < 2e-3, (s, l, m, err)


def test_zero_spin_totals_reproduce_record():
    scalar = kt.family_total("scalar", 0.0)
    em = kt.family_total("em", 0.0)
    grav = kt.family_total("grav", 0.0)
    for total, record in ((scalar["total"], kt.SCALAR_RECORD_POWER),
                          (em["total"], kt.EM_RECORD_POWER),
                          (grav["total"], kt.GRAV_RECORD_POWER)):
        rel = abs(total - record) / record
        assert rel < 0.03, (total, record, rel)
    assert scalar["total"] > em["total"] > grav["total"]


def test_superradiance_signs():
    row = kt.scalar_greybody_mode(1, 1, 0.9, W)
    _, _, omega_h = kt.horizon_terms(0.9)
    inside = W < omega_h
    assert np.all(row["gamma"][inside] < 0.0)
    assert np.all(row["gamma"][~inside] > 0.0)
    neg = kt.teukolsky_greybody_mode_m(-2, 2, 2, 0.99, kt.OMEGAS)
    pos = kt.teukolsky_greybody_mode_m(-2, 2, -2, 0.99, kt.OMEGAS)
    assert float(np.min(neg["gamma"])) < 0.0
    assert float(np.min(pos["gamma"])) >= -1e-9


def test_dominant_mode_matches_base_package():
    import kerr_hawking_em_grav as kh
    for s, l in ((-1, 1), (-2, 2)):
        mine = kt.mode_power(s, l, l, 0.99)
        base = kh.kerr_mode_power(s, l, 0.99)
        rel = abs(mine["power"] - base["power"]) / base["power"]
        assert rel < 0.05, (s, mine["power"], base["power"], rel)


def test_temperature_falls_and_totals_positive():
    temps = [kt.horizon_terms(a)[1] for a in kt.SPINS]
    assert all(temps[i] > temps[i + 1] for i in range(len(temps) - 1))
    for family in kt.FAMILIES:
        for a in (0.3, 0.7):
            row = kt.family_total(family, a)
            assert row["total"] > 0.0
            assert 0.0 < row["dominant"]["share"] <= 1.0


if __name__ == "__main__":
    test_scalar_zero_spin_matches_regge_wheeler()
    test_scalar_kerr_matches_corrected_anchors()
    test_teukolsky_zero_spin_m_degeneracy()
    test_zero_spin_totals_reproduce_record()
    test_superradiance_signs()
    test_dominant_mode_matches_base_package()
    test_temperature_falls_and_totals_positive()
