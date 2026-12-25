"""Electromagnetic Teukolsky Kerr QNM, s=+/-1, l=m=1 fundamental (n=0).

Brian Durgin, 2026-12-19. Paper/simulation only.
Method (reused from WB5 high-spin fix): spin-weighted spheroidal angular
 eigenvalue A from a FULL angular basis (no same-parity cut -- cos(theta)
 couples l to l+/-1, so cos^2 must be formed before any truncation),
 coupled to Leaver continued fraction for radial equation. Units M=1,
 omega reported as omega*M. Ingoing at horizon, outgoing at infinity.
Isospectrality: s=+1 and s=-1 share omega; A(-1)-A(+1)=2 exactly.
Honest limits: vacuum Kerr test-field Maxwell, no plasma/back-reaction,
 no Event Horizon design change. Negative-energy source open;
 manufacturing closed.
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


def continued_fraction(s, a, m, w, A, depth=3000):
    alpha, beta, gamma = leaver_coefficients(s, a, m, w, A, depth)
    tail = 0j
    for k in range(depth, 0, -1):
        tail = alpha[k - 1] * gamma[k] / (beta[k] - tail)
    return beta[0] - tail


def find_qnm(s, a, w_guess, l=1, m=1, depth=3000):
    w = w_guess
    A_prev = l * (l + 1) - s * (s + 1) + 0j
    for _ in range(60):
        A = spheroidal_A(s, l, m, a * w, target=A_prev)
        A_prev = A
        f = continued_fraction(s, a, m, w, A, depth)
        w2 = w + 1e-6 - 1e-6j
        A2 = spheroidal_A(s, l, m, a * w2, target=A_prev)
        f2 = continued_fraction(s, a, m, w2, A2, depth)
        dw = -f * (w2 - w) / (f2 - f)
        w = w + dw
        if abs(dw) < 1e-13:
            break
    A = spheroidal_A(s, l, m, a * w, target=A_prev)
    lam = A + a * a * w * w - 2 * a * m * w
    resid = abs(continued_fraction(s, a, m, w, A, depth))
    return w, A, lam, resid


def solve_table(s=-1, spins=(0.0, 0.3, 0.6, 0.9, 0.99), l=1, m=1, depth=3000):
    rows = []
    w = 0.248263264 - 0.092487718j  # Schwarzschild EM l=1 seed
    a_prev = 0.0
    for a in spins:
        if a > a_prev:
            steps = max(1, int(np.ceil((a - a_prev) / 0.05)))
            for a_step in np.linspace(a_prev, a, steps + 1)[1:-1]:
                w, A, lam, resid = find_qnm(s, float(a_step), w, l=l, m=m, depth=800)
        w, A, lam, resid = find_qnm(s, a, w, l=l, m=m, depth=depth)
        rows.append((a, w, A, lam, resid))
        a_prev = a
    return rows


if __name__ == "__main__":
    for s in (-1, 1):
        for a, w, A, lam, resid in solve_table(s=s):
            print(f"s={s:+d} a={a:.2f} omega={w.real:.10f}{w.imag:+.10f}j "
                  f"A={A:.10f} lambda={lam:.10f} resid={resid:.2e}")
