import numpy as np
from scipy.optimize import brentq


def cos_matrix(s, m, lmax):
    lmin = max(abs(m), abs(s))
    lf = np.arange(lmin, lmax + 1, dtype=float)
    mat = np.zeros((len(lf), len(lf)), dtype=complex)
    for i, l in enumerate(lf):
        if l > 0:
            mat[i, i] = -m * s / (l * (l + 1))
        lp = l + 1
        q = np.sqrt(max(0.0, (lp * lp - m * m) * (lp * lp - s * s)) / (lp * lp * (2 * lp - 1) * (2 * lp + 1)))
        if i + 1 < len(lf):
            mat[i, i + 1] = q
            mat[i + 1, i] = q
    return lf, mat


def spheroidal_A(s, l, m, c, target=None, n_basis=24):
    lmin = max(abs(m), abs(s))
    lf, cos_mat = cos_matrix(s, m, lmin + n_basis + 4)
    idx = [i for i, L in enumerate(lf) if int(L) % 2 == l % 2 and L <= lmin + 2 * (n_basis - 1) + (l - lmin) % 2]
    if l not in lf[idx]:
        idx = [i for i, L in enumerate(lf) if L <= l + 2 * n_basis]
    cos_sub = cos_mat[np.ix_(idx, idx)]
    diag = lf[idx] * (lf[idx] + 1) - s * (s + 1)
    mat = np.diag(diag).astype(complex) - c ** 2 * (cos_sub @ cos_sub) + 2 * c * s * cos_sub
    vals = np.linalg.eigvals(mat)
    if target is None:
        target = l * (l + 1) - s * (s + 1)
    return vals[np.argmin(abs(vals - target))]


def polynomial_coefficients(s, a, m, w, lam):
    rp = 1 + np.sqrt(1 - a * a)
    rm = 1 - np.sqrt(1 - a * a)
    d = rp - rm
    sigma = (2 * rp * w - a * m) / d
    pp = -s - 1j * sigma
    pm = -s - 1 + 2j * w + 1j * sigma
    xs = 0.5 + 0.45 * np.cos((np.arange(12) + 0.5) * np.pi / 12)
    vals = []
    for x in xs:
        r = (rp - rm * x) / (1 - x)
        dxdr = (1 - x) ** 2 / d
        d2xdr2 = -2 * (1 - x) ** 3 / d ** 2
        lp = 1j * w + pp / (r - rp) + pm / (r - rm)
        lpp = -pp / (r - rp) ** 2 - pm / (r - rm) ** 2
        Delta = r * r - 2 * r + a * a
        K = (r * r + a * a) * w - a * m
        P = (s + 1) * (2 * r - 2) / Delta
        Q = (K ** 2 / Delta - 2j * s * (r - 1) * K / Delta + 4j * s * w * r - lam) / Delta
        A = dxdr ** 2
        B = d2xdr2 + 2 * lp * dxdr + P * dxdr
        C = lpp + lp ** 2 + P * lp + Q
        mu = x ** 2 / (1 - x)
        vals.append([mu * A, mu * B, mu * C])
    vand = np.vander(xs, 6, increasing=True)
    sol = np.linalg.lstsq(vand, np.array(vals), rcond=None)[0]
    return sol[:, 0], sol[:, 1], sol[:, 2]


def recurrence_matrix(s, a, m, w, lam, n_terms=90):
    A, B, C = polynomial_coefficients(s, a, m, w, lam)
    rows = n_terms + 3
    mat = np.zeros((rows, n_terms + 1), dtype=complex)
    for offset in range(4):
        p = np.arange(max(1, offset), rows + 1)
        k = p - offset
        valid = k <= n_terms
        p, k = p[valid], k[valid]
        vals = np.zeros(len(p), dtype=complex)
        i = p - k + 2
        vals += A[i] * k * (k - 1)
        i = p - k + 1
        vals += B[i] * k
        i = p - k
        vals += C[i]
        mat[p - 1, k] = vals
    scale = np.maximum(1.0, np.max(np.abs(mat), axis=1, keepdims=True))
    return mat / scale


def smallest_singular(s, a, m, w, lam, n_terms=90):
    mat = recurrence_matrix(s, a, m, w, lam, n_terms)
    return np.linalg.svd(mat, compute_uv=False)[-1]


def find_qnm(s, a, w_guess, l=2, m=2, n_terms=90):
    from scipy.optimize import minimize
    w = w_guess
    A_prev = l * (l + 1) - s * (s + 1) + 0j
    for _ in range(4):
        A = spheroidal_A(s, l, m, a * w, target=A_prev)
        A_prev = A
        lam = A + a * a * w * w - 2 * a * m * w
        center = w
        def objective(v):
            penalty = 0.0
            penalty += max(0.0, abs(v[0] - center.real) - 0.04)
            penalty += max(0.0, -0.005 - v[1]) + max(0.0, v[1] + 0.12)
            return smallest_singular(s, a, m, v[0] + 1j * v[1], lam, n_terms) + penalty
        result = minimize(objective, [w.real, w.imag], method="Nelder-Mead",
                          options={"xatol": 1e-10, "fatol": 1e-13, "maxiter": 300,
                                   "initial_simplex": np.array([[w.real, w.imag],
                                                                [w.real + 0.005, w.imag],
                                                                [w.real, w.imag - 0.005]])})
        w_new = result.x[0] + 1j * result.x[1]
        if abs(w_new - w) < 1e-9:
            w = w_new
            break
        w = w_new
    A = spheroidal_A(s, l, m, a * w, target=A_prev)
    lam = A + a * a * w * w - 2 * a * m * w
    resid = smallest_singular(s, a, m, w, lam, n_terms)
    return w, A, lam, resid


def solve_table(s=-2, spins=(0.0, 0.3, 0.6, 0.9, 0.99), l=2, m=2, n_terms=160):
    rows = []
    w = 0.373671684 - 0.088962316j
    a_prev = 0.0
    for a in spins:
        if a == 0.0:
            w, A, lam, resid = find_qnm(s, 0.0, w, l=l, m=m, n_terms=n_terms)
        else:
            step_a = 0.01 if a > 0.9 else 0.02
            steps = max(1, int(np.ceil(abs(a - a_prev) / step_a)))
            for a_step in np.linspace(a_prev, a, steps + 1)[1:]:
                w, A, lam, resid = find_qnm(s, float(a_step), w, l=l, m=m, n_terms=50)
        w, A, lam, resid = find_qnm(s, a, w, l=l, m=m, n_terms=n_terms)
        rows.append((a, w, A, lam, resid))
        a_prev = a
    return rows


if __name__ == "__main__":
    for s in (-2, 2):
        for a, w, A, lam, resid in solve_table(s=s):
            print(f"s={s:+d} a={a:.2f} omega={w.real:.8f}{w.imag:+.8f}j A={A:.8f} lambda={lam:.8f} resid={resid:.2e}")
