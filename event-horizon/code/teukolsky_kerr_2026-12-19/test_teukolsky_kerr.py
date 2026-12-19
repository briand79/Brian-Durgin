import numpy as np
from teukolsky_kerr import find_qnm, solve_table, spheroidal_A, tortoise, r_of_tortoise

KNOWN_L1 = 0.292936 - 0.097660j
KNOWN_L2 = 0.483644 - 0.096759j

def test_spheroidal_zero_c():
    assert abs(spheroidal_A(1, 1, 0.0) - 2.0) < 1e-12
    assert abs(spheroidal_A(2, 2, 0.0) - 6.0) < 1e-12

def test_spheroidal_small_c():
    c = 0.05
    assert abs(spheroidal_A(1, 1, c) - (2 - 0.2 * c * c)) < 1e-5

def test_spheroidal_basis_convergence():
    c = 0.9 * (0.437 - 0.072j)
    vals = [spheroidal_A(1, 1, c, n_basis=n) for n in (8, 12, 20)]
    assert abs(vals[0] - vals[2]) < 1e-9
    assert abs(vals[1] - vals[2]) < 1e-12

def test_tortoise_roundtrip():
    for a in (0.0, 0.6, 0.9):
        for r in (2.5, 3.0, 10.0):
            if r > 1 + np.sqrt(1 - a * a):
                assert abs(r_of_tortoise(tortoise(r, a), a) - r) < 1e-9

def test_qnm_schwarzschild_l1():
    w, A, lam, resid = find_qnm(0.0, KNOWN_L1)
    assert abs(w - KNOWN_L1) < 1e-4
    assert abs(A - 2) < 1e-12 and abs(lam - 2) < 1e-12

def test_qnm_schwarzschild_l2():
    w, A, lam, resid = find_qnm(0.0, KNOWN_L2, l=2, m=2)
    assert abs(w - KNOWN_L2) < 1e-4

def test_qnm_kerr_trend():
    rows = solve_table((0.0, 0.3, 0.6, 0.9))
    omegas = [row[1] for row in rows]
    assert all(omegas[i].real < omegas[i + 1].real for i in range(3))
    assert all(abs(omegas[i].imag) > abs(omegas[i + 1].imag) for i in range(3))
    assert abs(omegas[3] - (0.4372 - 0.0719j)) < 2e-3

def test_step_convergence():
    w1, *_ = find_qnm(0.6, 0.3603 - 0.0923j, step=0.02)
    w2, *_ = find_qnm(0.6, 0.3603 - 0.0923j, step=0.01)
    assert abs(w1 - w2) < 5e-4

if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)}/{len(tests)} PASS")
