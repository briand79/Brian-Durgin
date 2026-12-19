from teukolsky_grav_leaver import continued_fraction, find_qnm, solve_table, spheroidal_A

PUBLISHED = {
    0.0: 0.373672 - 0.088962j,
    0.3: 0.419527 - 0.087729j,
    0.6: 0.494045 - 0.083765j,
    0.9: 0.671614 - 0.064869j,
    0.99: 0.870893 - 0.029390j,
}


def test_angular_limits():
    assert abs(spheroidal_A(-2, 2, 2, 0j) - 4) < 1e-12
    assert abs(spheroidal_A(2, 2, 2, 0j)) < 1e-12


def test_angular_spin_difference():
    c = 0.9 * PUBLISHED[0.9]
    diff = spheroidal_A(-2, 2, 2, c) - spheroidal_A(2, 2, 2, c)
    assert abs(diff - 4) < 1e-9


def test_angular_basis_convergence():
    c = 0.99 * PUBLISHED[0.99]
    a20 = spheroidal_A(-2, 2, 2, c, n_basis=20)
    a60 = spheroidal_A(-2, 2, 2, c, n_basis=60)
    assert abs(a20 - a60) < 1e-9


def test_published_table_s_minus_2():
    for a, w, A, lam, resid in solve_table(s=-2):
        assert abs(w - PUBLISHED[a]) < 2e-6, (a, w)
        assert resid < 1e-9


def test_isospectral_s_plus_2():
    rows_m = solve_table(s=-2)
    rows_p = solve_table(s=2)
    for (a, w_m, A_m, lam_m, r_m), (a2, w_p, A_p, lam_p, r_p) in zip(rows_m, rows_p):
        assert a == a2
        assert abs(w_m - w_p) < 1e-9, (a, w_m, w_p)
        assert abs((A_m - A_p) - 4) < 1e-9


def test_high_spin_depth_convergence():
    for a in (0.9, 0.99):
        w1, A1, lam1, r1 = find_qnm(-2, a, PUBLISHED[a], depth=1000)
        w2, A2, lam2, r2 = find_qnm(-2, a, PUBLISHED[a], depth=6000)
        assert abs(w1 - w2) < 1e-9, (a, w1, w2)


def test_continued_fraction_residual_at_published():
    for a in (0.9, 0.99):
        w = PUBLISHED[a]
        A = spheroidal_A(-2, 2, 2, a * w)
        assert abs(continued_fraction(-2, a, 2, w, A)) < 5e-5


if __name__ == "__main__":
    test_angular_limits()
    test_angular_spin_difference()
    test_angular_basis_convergence()
    test_published_table_s_minus_2()
    test_isospectral_s_plus_2()
    test_high_spin_depth_convergence()
    test_continued_fraction_residual_at_published()
    print("7/7 PASS")
