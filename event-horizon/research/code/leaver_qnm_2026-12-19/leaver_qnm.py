import numpy as np


def spheroidal_eigenvalues(l, m, c, n_basis=20):
    lf = np.arange(abs(m), abs(m) + 2 * n_basis + 2, dtype=float)
    a_cos = np.sqrt(((lf + 1) ** 2 - m ** 2) / ((2 * lf + 1) * (2 * lf + 3)))
    cos_mat = np.zeros((len(lf), len(lf)), dtype=complex)
    for i in range(len(lf) - 1):
        cos_mat[i, i + 1] = a_cos[i]
        cos_mat[i + 1, i] = a_cos[i]
    cos2 = cos_mat @ cos_mat
    idx = [i for i, L in enumerate(lf) if int(L) % 2 == l % 2 and L <= abs(m) + 2 * (n_basis - 1)]
    mat = np.diag(lf[idx] * (lf[idx] + 1)).astype(complex) - c ** 2 * cos2[np.ix_(idx, idx)]
    return np.linalg.eigvals(mat)


def spheroidal_A(l, m, c, target=None, n_basis=20):
    vals = spheroidal_eigenvalues(l, m, c, n_basis)
    if target is None:
        target = l * (l + 1)
    return vals[np.argmin(abs(vals - target))]


def trim(p):
    p = np.array(p, dtype=complex)
    while len(p) > 1 and abs(p[-1]) < 1e-13:
        p = p[:-1]
    return p


def padd(p, q):
    n = max(len(p), len(q))
    out = np.zeros(n, dtype=complex)
    out[:len(p)] += p
    out[:len(q)] += q
    return trim(out)


def pmul(p, q):
    return trim(np.convolve(p, q))


def pscale(p, c):
    return trim(np.array(p, dtype=complex) * c)


def radd(x, y):
    return padd(pmul(x[0], y[1]), pmul(y[0], x[1])), pmul(x[1], y[1])


def rmul(x, y):
    return pmul(x[0], y[0]), pmul(x[1], y[1])


def rscale(x, c):
    return pscale(x[0], c), x[1]


def rconst(c):
    return np.array([c], dtype=complex), np.array([1], dtype=complex)


def div_z(p):
    if len(p) < 2 or abs(p[0]) > 1e-10:
        return None
    return p[1:]


def div_1mz(p):
    if len(p) < 2 or abs(np.sum(p)) > 1e-8 * max(1.0, np.max(np.abs(p))):
        return None
    q = np.zeros(len(p) - 1, dtype=complex)
    s = 0j
    for i in range(len(p) - 1):
        s += p[i]
        q[i] = s
    return q


def simplify(C):
    num, den = trim(C[0].copy()), trim(C[1].copy())
    for div in (div_z, div_1mz):
        while True:
            n2, d2 = div(num), div(den)
            if n2 is None or d2 is None:
                break
            num, den = trim(n2), trim(d2)
    return num, den


def polynomial_coefficients(a, m, w, lam):
    rp = 1 + np.sqrt(1 - a * a)
    rm = 1 - np.sqrt(1 - a * a)
    d = rp - rm
    sigma = (2 * rp * w - a * m) / d
    eta = -1 + 2j * w + 1j * sigma
    r = np.array([rp, -rm], dtype=complex), np.array([1, -1], dtype=complex)
    Delta = np.array([0, d * d], dtype=complex), np.array([1, -2, 1], dtype=complex)
    Deltap = radd(rscale(r, 2), rconst(-2))
    q = radd(rconst(1j * w),
             radd(rscale((np.array([1, -1], dtype=complex), np.array([0, d], dtype=complex)), -1j * sigma),
                  rscale((np.array([1, -1], dtype=complex), np.array([d], dtype=complex)), eta)))
    qp = radd(rscale((np.array([1, -2, 1], dtype=complex), np.array([0, 0, d * d], dtype=complex)), 1j * sigma),
              rscale((np.array([1, -2, 1], dtype=complex), np.array([d * d], dtype=complex)), -eta))
    K = radd(rscale(radd(rmul(r, r), rconst(a * a)), w), rconst(-a * m))
    zp = np.array([1, -2, 1], dtype=complex), np.array([d], dtype=complex)
    zpp = np.array([-2, 6, -6, 2], dtype=complex), np.array([d * d], dtype=complex)
    C2 = rmul(rmul(Delta, Delta), rmul(zp, zp))
    C1 = radd(rmul(rmul(Delta, Delta), zpp),
              rmul(Delta, rmul(radd(rscale(rmul(Delta, q), 2), Deltap), zp)))
    C0 = radd(rmul(Delta, radd(rmul(Delta, radd(qp, rmul(q, q))), rmul(Deltap, q))),
              radd(rmul(K, K), rscale(Delta, -lam)))
    C1s, C0s = simplify(C1), simplify(C0)
    P2 = np.array([0, d * d, -2 * d * d, d * d], dtype=complex)
    P1 = np.zeros(3, dtype=complex)
    quad = C1s[0][1:] / C1s[1][0]
    P1[:len(quad)] = quad
    P0 = np.zeros(2, dtype=complex)
    lin = C0s[0][1:] / C0s[1][0]
    P0[:len(lin)] = lin
    return P2, P1, P0, sigma, eta


def recurrence_coefficients(a, m, w, lam, depth):
    P2, P1, P0, sigma, eta = polynomial_coefficients(a, m, w, lam)
    n = np.arange(depth + 1, dtype=float)
    alpha = P2[1] * n * (n + 1) + P1[0] * (n + 1)
    beta = P2[2] * n * (n - 1) + P1[1] * n + P0[0]
    gamma = P2[3] * (n - 1) * (n - 2) + P1[2] * (n - 1) + P0[1]
    return alpha, beta, gamma


def continued_fraction(a, l, m, w, depth=500, A_prev=None):
    A = spheroidal_A(l, m, a * w, target=A_prev)
    lam = A + a * a * w * w - 2 * a * m * w
    alpha, beta, gamma = recurrence_coefficients(a, m, w, lam, depth)
    tail = 0j
    for k in range(depth, 0, -1):
        tail = alpha[k - 1] * gamma[k] / (beta[k] - tail)
    return beta[0] - tail, A, lam


def find_qnm(a, w_guess, l=1, m=1, depth=500):
    A_prev = l * (l + 1) + 0j
    w = w_guess
    F, A, lam = continued_fraction(a, l, m, w, depth, A_prev)
    A_prev = A
    w2 = w + 0.001 - 0.0005j
    F2, A, lam = continued_fraction(a, l, m, w2, depth, A_prev)
    A_prev = A
    for _ in range(60):
        dw = -F2 * (w2 - w) / (F2 - F)
        w, F = w2, F2
        w2 = w + dw
        F2, A, lam = continued_fraction(a, l, m, w2, depth, A_prev)
        A_prev = A
        if abs(dw) < 1e-13:
            break
    return w2, A, lam, abs(F2)


WB4_TABLE = {
    0.0: 0.292918 - 0.097652j,
    0.3: 0.320075 - 0.096717j,
    0.6: 0.360325 - 0.092266j,
    0.9: 0.437227 - 0.071856j,
    0.99: 0.493423 - 0.036711j,
}


def solve_table(spins=(0.0, 0.3, 0.6, 0.9, 0.99), l=1, m=1, depth=500):
    rows = []
    for a in spins:
        guess = WB4_TABLE[a] if (l, m) == (1, 1) and a in WB4_TABLE else 0.483617 - 0.096734j
        w, A, lam, resid = find_qnm(a, guess, l=l, m=m, depth=depth)
        rows.append((a, w, A, lam, resid))
    return rows


if __name__ == "__main__":
    for a, w, A, lam, resid in solve_table():
        print(f"a={a:.2f} omega={w.real:.10f}{w.imag:+.10f}j A={A:.8f} resid={resid:.2e}")
