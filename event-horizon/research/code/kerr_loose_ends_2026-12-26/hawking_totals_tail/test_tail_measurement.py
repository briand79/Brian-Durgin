import numpy as np

import tail_measurement as tm
import kerr_hawking_totals as kt


def test_base_grid_reproduces_published_totals():
    published = tm.published_totals()
    for family in kt.FAMILIES:
        for a in tm.SPINS:
            base = kt.family_total(family, a, kt.OMEGAS)["total"]
            rel = abs(base - published[(family, a)]) / published[(family, a)]
            assert rel < 1e-3, (family, a, base, rel)


def test_record_next_l_fractions_at_09():
    expected = {"scalar": 0.00214, "em": 0.00108, "grav": 0.00123}
    for family, frac in expected.items():
        tail = kt.next_l_tail(family, 0.9)
        total = kt.family_total(family, 0.9, kt.OMEGAS)["total"]
        measured = tail / total
        assert abs(measured - frac) < 6e-4, (family, measured, frac)


def test_tail_converges_in_l_on_dense_grid():
    for family in kt.FAMILIES:
        l5 = tm.l_subtotal(family, 5, 0.99, tm.OMEGAS_DENSE)
        l6 = tm.l_subtotal(family, 6, 0.99, tm.OMEGAS_DENSE)
        assert 0.0 < l6 < l5, (family, l5, l6)


def test_dominant_mode_dense_grid_converged():
    dense = np.linspace(0.01, 1.6, 401)
    coarse = kt.mode_power(-2, 2, 2, 0.99, dense)["power"]
    finer = kt.mode_power(-2, 2, 2, 0.99,
                          np.linspace(0.01, 1.6, 801))["power"]
    rel = abs(finer - coarse) / finer
    assert rel < 1e-3, rel
    published_grid = kt.mode_power(-2, 2, 2, 0.99, kt.OMEGAS)["power"]
    assert published_grid < coarse


def test_correction_positive_and_grows_with_spin():
    for family in kt.FAMILIES:
        row99 = tm.tail_report(family, 0.99)
        row90 = tm.tail_report(family, 0.9)
        assert row99["corrected_total"] > row99["base_recomputed"]
        assert (row99["total_correction_fraction"]
                > row90["total_correction_fraction"]), family


if __name__ == "__main__":
    test_base_grid_reproduces_published_totals()
    test_record_next_l_fractions_at_09()
    test_tail_converges_in_l_on_dense_grid()
    test_dominant_mode_dense_grid_converged()
    test_correction_positive_and_grows_with_spin()
