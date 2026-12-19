import numpy as np

from kerr_excitation import (OMEGA, SPINS, excitation_factor,
                             excitation_table, series_coefficients,
                             spheroidal_a)

ROWS = excitation_table()
BY_KEY = {(row["l"], row["spin"]): row for row in ROWS}


def test_table_shape():
    assert len(ROWS) == 10
    assert sorted(BY_KEY) == [(l, a) for l in (1, 2) for a in SPINS]


def test_schwarzschild_l1_known():
    factor = BY_KEY[(1, 0.0)]["factor"]
    assert abs(factor - (-0.15067047 + 0.02281444j)) < 1e-5


def test_schwarzschild_l2_known():
    factor = BY_KEY[(2, 0.0)]["factor"]
    assert abs(factor - (0.11935476 + 0.01342845j)) < 1e-5


def test_a_in_vanishes_at_qnm():
    for row in ROWS:
        assert abs(row["a_in"] / row["a_out"]) < 1e-3


def test_a_in_tight_below_extremal():
    for row in ROWS:
        if row["spin"] <= 0.9:
            assert abs(row["a_in"] / row["a_out"]) < 2e-5


def test_magnitude_falls_with_spin_l1():
    values = [abs(BY_KEY[(1, a)]["factor"]) for a in SPINS]
    assert all(values[i] > values[i + 1] for i in range(len(values) - 1))


def test_magnitude_falls_with_spin_l2():
    values = [abs(BY_KEY[(2, a)]["factor"]) for a in SPINS]
    assert all(values[i] > values[i + 1] for i in range(len(values) - 1))


def test_l1_phase_rotates():
    assert BY_KEY[(1, 0.0)]["factor"].imag > 0.0
    assert BY_KEY[(1, 0.9)]["factor"].imag < -0.1
    assert BY_KEY[(1, 0.99)]["factor"].real > 0.0


def test_l2_phase_rotates():
    assert BY_KEY[(2, 0.6)]["factor"].imag > 0.1
    assert BY_KEY[(2, 0.9)]["factor"].real < 0.0
    assert abs(BY_KEY[(2, 0.9)]["factor"].imag) < 1e-3


def test_near_extremal_magnitudes():
    assert abs(abs(BY_KEY[(1, 0.99)]["factor"]) - 0.04011165) < 5e-4
    assert abs(abs(BY_KEY[(2, 0.99)]["factor"]) - 0.02852880) < 5e-4


def test_spheroidal_schwarzschild_limit():
    assert abs(spheroidal_a(1, 1, 0.0) - 2.0) < 1e-10
    assert abs(spheroidal_a(2, 2, 0.0) - 6.0) < 1e-10


def test_series_first_coefficient_known():
    w = OMEGA[1][0.0]
    coeffs = series_coefficients(0.0, 1, w, 2.0, -1j * w)
    assert abs(coeffs[0] - (1.02423660 - 3.07225010j)) < 1e-6


def test_step_halving_convergence():
    coarse = BY_KEY[(1, 0.6)]["factor"]
    fine = excitation_factor(1, 0.6, h=0.005)["factor"]
    assert abs(coarse - fine) < 1e-5


def test_extraction_radius_convergence():
    base = BY_KEY[(1, 0.9)]["factor"]
    shifted = excitation_factor(1, 0.9, x_out=45.0)["factor"]
    assert abs(base - shifted) < 5e-5
