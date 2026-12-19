import numpy as np
from scipy.optimize import brentq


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


def tortoise(r, a, M=1.0):
    rp = M + np.sqrt(M * M - a * a)
    rm = M - np.sqrt(M * M - a * a)
    if a == 0:
        return r + 2 * M * np.log(r / (2 * M) - 1)
    return (r + (2 * M * rp / (rp - rm)) * np.log(abs(r - rp))
            - (2 * M * rm / (rp - rm)) * np.log(abs(r - rm)))


def r_of_tortoise(x, a, M=1.0):
    rp = M + np.sqrt(M * M - a * a)
    lo = rp + 1e-13
    hi = max(rp + 1.0, x + 50.0)
    while tortoise(hi, a, M) < x:
        hi *= 2
    return brentq(lambda r: tortoise(r, a, M) - x, lo, hi, xtol=1e-13)


def series_mul(p, q, n):
    out = np.zeros(n + 1, dtype=complex)
    for i, pv in enumerate(p):
        if i > n:
            break
        out[i:] += pv * q[:n + 1 - i]
    return out


def series_div(p, q, n):
    out = np.zeros(n + 1, dtype=complex)
    for i in range(n + 1):
        val = p[i] if i < len(p) else 0.0
        val -= sum(q[j] * out[i - j] for j in range(1, i + 1) if j < len(q))
        out[i] = val / q[0]
    return out


def series_poly(coeffs, n):
    out = np.zeros(n + 1, dtype=complex)
    out[:min(len(coeffs), n + 1)] = coeffs[:n + 1]
    return out


def horizon_series(a, m, w, lam, n=10):
    rp = 1 + np.sqrt(1 - a * a)
    rm = 1 - np.sqrt(1 - a * a)
    d = rp - rm
    sigma = (2 * rp * w - a * m) / d
    p = -1j * sigma

    def residual(dcoef):
        D = series_poly(dcoef, n + 2)
        Dp = np.array([(i + 1) * D[i + 1] for i in range(n + 2)], dtype=complex)
        Dpp = np.array([(i + 2) * (i + 1) * D[i + 2] for i in range(n + 1)], dtype=complex)
        y = series_poly([0, 1], n + 1)
        term1 = series_mul(series_mul(y, y, n + 1), series_poly(Dpp, n + 1), n + 1)
        term1 += 2 * p * series_mul(y, series_poly(Dp, n + 1), n + 1)
        term1 += p * (p - 1) * series_poly(D, n + 1)
        ratio = series_div(series_poly([d, 2], n + 1), series_poly([d, 1], n + 1), n + 1)
        inner = p * series_poly(D, n + 1) + series_mul(y, series_poly(Dp, n + 1), n + 1)
        term2 = series_mul(ratio, inner, n + 1)
        r_poly = series_poly([rp, 1], n + 1)
        S = series_mul(r_poly, r_poly, n + 1)
        S[0] += a * a
        K = w * S
        K[0] -= a * m
        Delta = series_poly([0, d, 1], n + 1)
        numer = series_mul(K, K, n + 1) - lam * Delta
        denom = series_mul(series_poly([d, 1], n + 1), series_poly([d, 1], n + 1), n + 1)
        term3 = series_mul(series_div(numer, denom, n + 1), series_poly(D, n + 1), n + 1)
        return term1 + term2 + term3

    base = np.zeros(n + 1, dtype=complex)
    base[0] = 1.0
    cols = []
    r0 = residual(base)
    for j in range(1, n + 1):
        e = np.zeros(n + 1, dtype=complex)
        e[j] = 1.0
        cols.append(residual(base + e) - r0)
    mat = np.array(cols).T[1:n + 1, :]
    sol = np.linalg.solve(mat, -r0[1:n + 1])
    dcoef = base.copy()
    dcoef[1:] = sol
    return dcoef, p, sigma


def infinity_series(a, m, w, lam, n=10):
    N = n + 3

    def residual(bcoef):
        B = series_poly(bcoef, N)
        Bp = np.array([(i + 1) * B[i + 1] for i in range(N)], dtype=complex)
        z = series_poly([0, 1], N)
        G = series_mul(z, B, N)
        Gz = series_poly(B, N) + series_mul(z, series_poly(Bp, N), N)
        Gzz = 2 * series_poly(Bp, N)
        Bpp = np.array([(i + 2) * (i + 1) * B[i + 2] for i in range(N - 1)], dtype=complex)
        Gzz = Gzz + series_mul(z, series_poly(Bpp, N), N)
        Gp = -series_mul(series_mul(z, z, N), Gz, N)
        Gpp = 2 * series_mul(series_mul(z, series_mul(z, z, N), N), Gz, N)
        Gpp = Gpp + series_mul(series_mul(z, z, N), series_mul(series_mul(z, z, N), Gzz, N), N)
        denom = series_poly([1, -2, a * a], N)
        h = series_div(series_poly([1, 0, a * a], N), denom, N)
        hz = np.array([(i + 1) * h[i + 1] for i in range(N)], dtype=complex)
        rstar_pp = -series_mul(series_mul(z, z, N), series_poly(hz, N), N)
        term = Gpp + 2j * w * series_mul(h, Gp, N)
        term = term + series_mul(1j * w * rstar_pp - w * w * series_mul(h, h, N), G, N)
        dlog = series_div(series_poly([0, 2, -2], N), denom, N)
        term = term + series_mul(dlog, Gp + 1j * w * series_mul(h, G, N), N)
        numer = series_poly([w * w, 0, 2 * w * (a * a * w - a * m) - lam,
                             2 * lam, (a * a * w - a * m) ** 2 - a * a * lam], N)
        C = series_div(numer, series_mul(denom, denom, N), N)
        term = term + series_mul(C, G, N)
        return term

    base = np.zeros(n + 1, dtype=complex)
    base[0] = 1.0
    r0 = residual(base)
    cols = []
    for j in range(1, n + 1):
        e = np.zeros(n + 1, dtype=complex)
        e[j] = 1.0
        cols.append(residual(base + e) - r0)
    mat = np.array(cols).T[3:n + 3, :]
    sol = np.linalg.solve(mat, -r0[3:n + 3])
    bcoef = base.copy()
    bcoef[1:] = sol
    return bcoef


def eval_series(coef, x):
    return sum(c * x ** i for i, c in enumerate(coef))


def eval_series_deriv(coef, x):
    return sum(i * c * x ** (i - 1) for i, c in enumerate(coef) if i > 0)


class TeukolskySolver:
    def __init__(self, a, l=1, m=1, r_horizon=0.005, r_infinity=20.0, step=0.01,
                 x_match=1.6, n_series=10):
        self.a = a
        self.l = l
        self.m = m
        self.rp = 1 + np.sqrt(1 - a * a)
        self.r_horizon = r_horizon
        self.r_infinity = r_infinity
        self.n_series = n_series
        x_lo = tortoise(self.rp + r_horizon, a)
        x_hi = tortoise(r_infinity, a)
        self.x = np.arange(x_lo, x_hi + 1e-9, step)
        self.r = np.array([r_of_tortoise(xx, a) for xx in self.x])
        self.imatch = int(np.argmin(abs(self.x - x_match)))
        self.A_prev = l * (l + 1) + 0j

    def mismatch(self, w):
        a, l, m = self.a, self.l, self.m
        A = spheroidal_A(l, m, a * w, target=self.A_prev)
        self.A_prev = A
        lam = A + a * a * w * w - 2 * a * m * w
        r = self.r
        Delta = r * r - 2 * r + a * a
        S = r * r + a * a
        K = S * w - a * m
        P = 2 * r * Delta / S ** 2
        Q = (K ** 2 - Delta * lam) / S ** 2
        Px = np.gradient(P, self.x)
        W = Q - Px / 2 - P ** 2 / 4
        h = self.x[1] - self.x[0]

        def rk(u, v, Wseg, hh):
            for i in range(len(Wseg) - 1):
                W0, W1 = Wseg[i], Wseg[i + 1]
                Wm = 0.5 * (W0 + W1)
                k1u, k1v = v, -W0 * u
                k2u, k2v = v + hh / 2 * k1v, -Wm * (u + hh / 2 * k1u)
                k3u, k3v = v + hh / 2 * k2v, -Wm * (u + hh / 2 * k2u)
                k4u, k4v = v + hh * k3v, -W1 * (u + hh * k3u)
                u += hh / 6 * (k1u + 2 * k2u + 2 * k3u + k4u)
                v += hh / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
                s = abs(u) + abs(v)
                if s > 1e100 or (0 < s < 1e-100):
                    u /= s
                    v /= s
            return u, v

        dcoef, p, sigma = horizon_series(a, m, w, lam, self.n_series)
        y = self.r_horizon
        D = eval_series(dcoef, y)
        Dp = eval_series_deriv(dcoef, y)
        R_h = y ** p * D
        Rp_h = R_h * (p / y + Dp / D)
        r0 = self.r[0]
        S0 = r0 * r0 + a * a
        Delta0 = r0 * r0 - 2 * r0 + a * a
        u_h = np.sqrt(S0) * R_h
        v_h = (r0 * Delta0 / S0 ** 1.5) * R_h + np.sqrt(S0) * Rp_h * Delta0 / S0
        scale = abs(u_h) + abs(v_h)
        u_h, v_h = u_h / scale, v_h / scale

        bcoef = infinity_series(a, m, w, lam, self.n_series)
        rend = self.r_infinity
        z = 1.0 / rend
        B = eval_series(bcoef, z)
        Bp = eval_series_deriv(bcoef, z)
        h_inf = (1 + a * a * z * z) / (1 - 2 * z + a * a * z * z)
        G = z * B
        Gp_over_G = -z * (1 + z * Bp / B)
        R_i = G
        Rp_i = R_i * (1j * w * h_inf + Gp_over_G)
        Send = rend * rend + a * a
        Delta_end = rend * rend - 2 * rend + a * a
        u_i = np.sqrt(Send) * R_i
        v_i = (rend * Delta_end / Send ** 1.5) * R_i + np.sqrt(Send) * Rp_i * Delta_end / Send
        scale = abs(u_i) + abs(v_i)
        u_i, v_i = u_i / scale, v_i / scale

        im = self.imatch
        uh, vh = rk(u_h, v_h, W[:im + 1], h)
        ui, vi = rk(u_i, v_i, W[im:][::-1], -h)
        return vh / uh - vi / ui, A, lam


def find_qnm(a, w_guess, l=1, m=1, **kwargs):
    solver = TeukolskySolver(a, l=l, m=m, **kwargs)
    w = w_guess
    F, A, lam = solver.mismatch(w)
    w2 = w + 0.005 - 0.002j
    F2, A, lam = solver.mismatch(w2)
    for _ in range(40):
        if F2 == F:
            break
        dw = -F2 * (w2 - w) / (F2 - F)
        w, F = w2, F2
        w2 = w + dw
        F2, A, lam = solver.mismatch(w2)
        if abs(dw) < 1e-11:
            break
    return w2, A, lam, abs(F2)


def solve_table(spins=(0.0, 0.3, 0.6, 0.9, 0.99), l=1, m=1):
    rows = []
    w = 0.292936 - 0.097660j if (l, m) == (1, 1) else 0.483644 - 0.096759j
    a_prev = 0.0
    for a in spins:
        step_a = 0.01 if a > 0.9 else 0.05
        steps = max(1, int(np.ceil(abs(a - a_prev) / step_a)))
        for a_step in np.linspace(a_prev, a, steps + 1)[1:]:
            w, A, lam, resid = find_qnm(float(a_step), w, l=l, m=m)
        rows.append((a, w, A, lam, resid))
        a_prev = a
    return rows


if __name__ == "__main__":
    for a, w, A, lam, resid in solve_table():
        print(f"a={a:.2f} omega={w.real:.8f}{w.imag:+.8f}j A={A:.8f} lambda={lam:.8f} resid={resid:.2e}")
