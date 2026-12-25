"""Kerr QNM overtones n=0,1,2 by Leaver continued fraction with inversion.

Brian Durgin design record; code written under Brian's orders, open source
under his name. Paper/simulation only. Units G=c=M=1.

Builds on EVENT_HORIZON_LEAVER_QNM_2026-12-19 (scalar l=m=1) and
EVENT_HORIZON_WB5_HIGH_SPIN_FIX_2026-12-19 (gravitational s=-2, l=m=2):
same full-basis spin-weighted spheroidal angular solver and same Leaver
three-term radial recurrence. New here: the n-th overtone is the root of
the continued fraction inverted at level n (Leaver/Nollert inversion),
which is numerically stable for overtones where the plain n=0 fraction
loses the root. Spin continuation in steps of <=0.01 from Schwarzschild.
"""
import numpy as np


def cos_matrix(s, m, lmax):
    lmin = max(abs(m), abs(s))
    lf = np.arange(lmin, lmax + 1, dtype=float)
    mat = np.zeros((len(lf), len(lf)), dtype=complex)
    for i, l in enumerate(lf):
        if l > 0:
            mat[i, i] = -m * s / (l * (l + 1))
        lp = l + 1
        q = np.sqrt(max(0.0, (lp * lp - m * m) * (lp * lp - s * s))
                    / (lp * lp * (2 * lp - 1) * (2 * lp + 1)))
        if i + 1 < len(lf):
            mat[i, i + 1] = q
            mat[i + 1, i] = q
    return lf, mat


def spheroidal_A(s, l, m, c, target=None, n_basis=40):
    lmin = max(abs(m), abs(s))
    lf, cos_mat = cos_matrix(s, m, lmin + n_basis)
    diag = lf * (lf + 1) - s * (s + 1)
    mat = (np.diag(diag).astype(complex)
           - c ** 2 * (cos_mat @ cos_mat) + 2 * c * s * cos_mat)
    vals = np.linalg.eigvals(mat)
    if target is None:
        target = l * (l + 1) - s * (s + 1)
    return vals[np.argmin(abs(vals - target))]


def leaver_coefficients(s, a, m, w, A, depth):
    ah = a / 2
    wh = 2 * w
    b = np.sqrt(1 - a * a)
    q = 0.5 * wh - ah * m
    c0 = 1 - s - 1j * wh - 2j * q / b
    c1 = -4 + 2j * wh * (2 + b) + 4j * q / b
    c2 = s + 3 - 3j * wh - 2j * q / b
    c3 = (wh * wh * (4 + 2 * b - ah * ah) - 2 * ah * m * wh - s - 1
          + (2 + b) * 1j * wh - A + (4 * wh + 2j) * q / b)
    c4 = (s + 1 - 2 * wh * wh - (2 * s + 3) * 1j * wh
          - (4 * wh + 2j) * q / b)
    n = np.arange(depth + 1, dtype=float)
    alpha = n * n + (c0 + 1) * n + c0
    beta = -2 * n * n + (c1 + 2) * n + c3
    gamma = n * n + (c2 - 3) * n + c4 - c2 + 2
    return alpha, beta, gamma


def inverted_fraction(s, a, m, w, A, n_over, depth=3000):
    """QNM condition inverted at level n_over; zero at the n_over-th mode.

    beta_n - T_n + D_n = 0, where T_n is the upward tail
    alpha_n*gamma_{n+1}/(beta_{n+1} - T_{n+1}) evaluated backward from
    depth, and D_n = gamma_n * a_{n-1}/a_n is built downward from
    D_1 = -alpha_0*gamma_1/beta_0, D_k = -alpha_{k-1}*gamma_k/(beta_{k-1}+D_{k-1}).
    For n_over=0 this reduces to the plain Leaver fraction beta_0 - T_0.
    """
    alpha, beta, gamma = leaver_coefficients(s, a, m, w, A, depth)
    tail = 0j
    for k in range(depth, n_over, -1):
        tail = alpha[k - 1] * gamma[k] / (beta[k] - tail)
    if n_over == 0:
        return beta[0] - tail
    down = -alpha[0] * gamma[1] / beta[0]
    for k in range(2, n_over + 1):
        down = -alpha[k - 1] * gamma[k] / (beta[k - 1] + down)
    return beta[n_over] - tail + down


def find_qnm(s, a, w_guess, l, m, n_over, depth=3000):
    w = w_guess
    A_prev = l * (l + 1) - s * (s + 1) + 0j
    for _ in range(80):
        A = spheroidal_A(s, l, m, a * w, target=A_prev)
        A_prev = A
        f = inverted_fraction(s, a, m, w, A, n_over, depth)
        w2 = w + 1e-6 - 1e-6j
        A2 = spheroidal_A(s, l, m, a * w2, target=A_prev)
        f2 = inverted_fraction(s, a, m, w2, A2, n_over, depth)
        dw = -f * (w2 - w) / (f2 - f)
        w = w + dw
        if abs(dw) < 1e-13:
            break
    A = spheroidal_A(s, l, m, a * w, target=A_prev)
    resid = abs(inverted_fraction(s, a, m, w, A, n_over, depth))
    return w, A, resid


# Schwarzschild seeds (published rounded values; refined by the solver).
SEEDS = {
    (0, 1, 1): [0.292936 - 0.097660j, 0.264449 - 0.306257j,
                0.229540 - 0.540133j],
    (-2, 2, 2): [0.373672 - 0.088962j, 0.346711 - 0.273915j,
                 0.301053 - 0.478277j],
}

SPINS = (0.0, 0.3, 0.6, 0.9, 0.99)


def solve_family(s, l, m, spins=SPINS, depth=3000):
    """Return {(n_over, a): (omega, A, resid)} by spin continuation."""
    out = {}
    for n_over in range(3):
        w = SEEDS[(s, l, m)][n_over]
        a_prev = 0.0
        for a in spins:
            # Fine continuation: overtone branches bend sharply near
            # a/M=0.99; coarse steps jump branches (seen 2026-12-19).
            while a_prev < a - 1e-12:
                a_step = min(a, a_prev + 0.01)
                w_new, A, resid = find_qnm(s, a_step, w, l, m,
                                           n_over, depth=800)
                if abs(w_new - w) > 0.03 and a_step - a_prev > 0.001:
                    a_step = a_prev + (a_step - a_prev) / 2
                    w_new, A, resid = find_qnm(s, a_step, w, l, m,
                                               n_over, depth=800)
                w, a_prev = w_new, a_step
            w, A, resid = find_qnm(s, a, w, l, m, n_over, depth=depth)
            out[(n_over, a)] = (w, A, resid)
            a_prev = a
    return out


if __name__ == "__main__":
    for (s, l, m) in [(0, 1, 1), (-2, 2, 2)]:
        rows = solve_family(s, l, m)
        print(f"s={s:+d} l=m={l}")
        for n_over in range(3):
            for a in SPINS:
                w, A, resid = rows[(n_over, a)]
                print(f"  n={n_over} a={a:.2f} omega={w.real:.10f}"
                      f"{w.imag:+.10f}j A={A:.8f} resid={resid:.2e}")
