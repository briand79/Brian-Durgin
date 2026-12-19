from teukolsky_em_leaver import continued_fraction, find_qnm, solve_table, spheroidal_A

# Computed table (this solver, depth 3000); a=0 row is the published anchor.
TABLE = {
    0.0: 0.248263264 - 0.092487718j,
    0.3: 0.271885150 - 0.090535249j,
    0.6: 0.308545397 - 0.085332257j,
    0.9: 0.387581116 - 0.065624803j,
    0.99: 0.463398771 - 0.031292413j,
}
PUBLISHED_SCHWARZSCHILD = 0.248263 - 0.092488j  # known EM l=1 value, approx


def test_angular_limits():
    assert abs(spheroidal_A(-1, 1, 1, 0j) - 2) < 1e-12
    assert abs(spheroidal_A(1, 1, 1, 0j)) < 1e-12


def test_angular_spin_difference():
    c = 0.9 * TABLE[0.9]
    diff = spheroidal_A(-1, 1, 1, c) - spheroidal_A(1, 1, 1, c)
    assert abs(diff - 2) < 1e-9


def test_angular_basis_convergence():
    c = 0.99 * TABLE[0.99]
    assert abs(spheroidal_A(-1, 1, 1, c, n_basis=20)
               - spheroidal_A(-1, 1, 1, c, n_basis=60)) < 1e-9


def test_schwarzschild_validation():
    w, A, lam, resid = find_qnm(-1, 0.0, PUBLISHED_SCHWARZSCHILD)
    assert abs(w - PUBLISHED_SCHWARZSCHILD) < 1e-6, w
    assert resid < 1e-9


def test_table_s_minus_1():
    for a, w, A, lam, resid in solve_table(s=-1):
        assert abs(w - TABLE[a]) < 2e-9, (a, w)
        assert resid < 1e-9


def test_isospectral_s_plus_1():
    for (a, w_m, A_m, lam_m, r_m), (a2, w_p, A_p, lam_p, r_p) in zip(
            solve_table(s=-1), solve_table(s=1)):
        assert a == a2
        assert abs(w_m - w_p) < 1e-9, (a, w_m, w_p)
        assert abs((A_m - A_p) - 2) < 1e-9


def test_high_spin_depth_convergence():
    for a in (0.9, 0.99):
        w1, *_ = find_qnm(-1, a, TABLE[a], depth=1000)
        w2, *_ = find_qnm(-1, a, TABLE[a], depth=6000)
        assert abs(w1 - w2) < 1e-9, (a, w1, w2)


def test_continued_fraction_residual_at_table():
    for a in (0.9, 0.99):
        w = TABLE[a]
        A = spheroidal_A(-1, 1, 1, a * w)
        assert abs(continued_fraction(-1, a, 1, w, A)) < 5e-5


if __name__ == "__main__":
    test_angular_limits()
    test_angular_spin_difference()
    test_angular_basis_convergence()
    test_schwarzschild_validation()
    test_table_s_minus_1()
    test_isospectral_s_plus_1()
    test_high_spin_depth_convergence()
    test_continued_fraction_residual_at_table()
    print("8/8 PASS")
