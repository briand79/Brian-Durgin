import numpy as np
from teukolsky_grav import find_qnm, polynomial_coefficients, spheroidal_A

KNOWN_0 = 0.373671684 - 0.088962316j
KNOWN_03 = 0.419733911 - 0.087823556j
KNOWN_09 = 0.67161427 - 0.06486924j


def test_angular_limits():
    assert abs(spheroidal_A(-2, 2, 2, 0j) - 4) < 1e-12
    assert abs(spheroidal_A(2, 2, 2, 0j)) < 1e-12
    c = 0.3 * KNOWN_03
    diff = spheroidal_A(-2, 2, 2, c) - spheroidal_A(2, 2, 2, c)
    assert abs(diff - 4) < 1e-9


def test_polynomial_coefficients():
    A, B, C = polynomial_coefficients(-2, 0.6, 2, 0.495156347 - 0.084153491j, 2.066994209 + 0.319946310j)
    assert abs(A[0]) < 1e-12 and abs(A[1]) < 1e-12
    assert abs(B[0]) < 1e-12 and abs(C[0]) < 1e-12
    assert abs(C[4]) < 1e-9


def test_schwarzschild_both_signs():
    for s in (-2, 2):
        w, A, lam, resid = find_qnm(s, 0.0, KNOWN_0, n_terms=90)
        assert abs(w - KNOWN_0) < 1e-6
        assert resid < 1e-6


def test_kerr_03_both_signs():
    for s in (-2, 2):
        w, A, lam, resid = find_qnm(s, 0.3, KNOWN_03, n_terms=90)
        assert abs(w - KNOWN_03) < 1e-6


def test_kerr_09_honest_limit():
    w, A, lam, resid = find_qnm(-2, 0.9, KNOWN_09, n_terms=120)
    assert abs(w - KNOWN_09) < 5e-3


if __name__ == "__main__":
    test_angular_limits()
    test_polynomial_coefficients()
    test_schwarzschild_both_signs()
    test_kerr_03_both_signs()
    test_kerr_09_honest_limit()
    print("5/5 PASS")
