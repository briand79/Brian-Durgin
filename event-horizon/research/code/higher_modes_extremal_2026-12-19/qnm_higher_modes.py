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


def find_qnm(s, a, w_guess, l, m, depth=3000):
    w = w_guess
    A_prev = l * (l + 1) - s * (s + 1) + 0j
    for _ in range(80):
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
    resid = abs(continued_fraction(s, a, m, w, A, depth))
    return w, A, resid


SEEDS = {
    (0, 1): 0.292936 - 0.097660j,
    (0, 3): 0.675366 - 0.096500j,
    (0, 4): 0.867416 - 0.096392j,
    (-1, 3): 0.656899 - 0.095616j,
    (-1, 4): 0.853095 - 0.095860j,
    (-2, 2): 0.373672 - 0.088962j,
    (-2, 3): 0.599443 - 0.092703j,
    (-2, 4): 0.809178 - 0.094164j,
}

SPINS = (0.0, 0.3, 0.6, 0.9, 0.99)
EXTREMAL_SPINS = (0.99, 0.995, 0.999)
FAMILIES = ((0, 3), (0, 4), (-1, 3), (-1, 4), (-2, 3), (-2, 4))


def horizon_omega(a):
    return a / (2 * (1 + np.sqrt(1 - a * a)))


def solve_family(s, l, spins=SPINS, depth=3000):
    out = {}
    w = SEEDS[(s, l)]
    a_prev = 0.0
    for a in spins:
        while a_prev < a - 1e-12:
            step = 0.01 if a_prev < 0.99 else 0.0005
            a_step = min(a, a_prev + step)
            w_new, A, resid = find_qnm(s, a_step, w, l, l, depth=800)
            if abs(w_new - w) > 0.03 and a_step - a_prev > 0.0002:
                a_step = a_prev + (a_step - a_prev) / 2
                w_new, A, resid = find_qnm(s, a_step, w, l, l, depth=800)
            w, a_prev = w_new, a_step
        w, A, resid = find_qnm(s, a, w, l, l, depth=depth)
        out[a] = (w, A, resid)
        a_prev = a
    return out
