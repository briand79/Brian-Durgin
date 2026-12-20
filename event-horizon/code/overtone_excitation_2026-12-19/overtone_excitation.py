import cmath
import math

import numpy as np

SCHWARZSCHILD = {
    "scalar_l1": (1, 2.0, [
        0.2929361333 - 0.0976599889j,
        0.2644486506 - 0.3062573916j,
        0.2295393349 - 0.5401334250j,
    ]),
    "scalar_l2": (2, 2.0, [
        0.4836438722 - 0.0967587760j,
        0.4638505790 - 0.2956039370j,
        0.4305440544 - 0.5085584022j,
    ]),
    "grav_l2": (2, -6.0, [
        0.3736716844 - 0.0889623157j,
        0.3467109969 - 0.2739148753j,
        0.3010534546 - 0.4782769832j,
    ]),
}

KERR_SCALAR = {
    0.0: [
        0.2644486506 - 0.3062573916j,
        0.2295393349 - 0.5401334250j,
    ],
    0.6: [
        0.3425971072 - 0.2829813128j,
        0.3168452955 - 0.4867114659j,
    ],
    0.9: [
        0.4270069244 - 0.2149606894j,
        0.4114358417 - 0.3569690314j,
    ],
}

PRIOR_FUNDAMENTAL = {
    "scalar_l1": -0.15067047 + 0.02281444j,
    "scalar_l2": 0.11935476 + 0.01342845j,
    "grav_l2": 0.12690236 + 0.02031510j,
}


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


def spheroidal_a(s, l, m, c, target=None, n_basis=40):
    lmin = max(abs(m), abs(s))
    lf, cos_mat = cos_matrix(s, m, lmin + n_basis)
    diag = lf * (lf + 1) - s * (s + 1)
    mat = (np.diag(diag).astype(complex)
           - c ** 2 * (cos_mat @ cos_mat) + 2 * c * s * cos_mat)
    vals = np.linalg.eigvals(mat)
    if target is None:
        target = l * (l + 1) - s * (s + 1)
    return vals[np.argmin(abs(vals - target))]


def series_mul(a, b, n_max):
    out = [0j] * (n_max + 1)
    for i, val in enumerate(a):
        if val == 0:
            continue
        for j in range(n_max + 1 - i):
            out[i + j] += val * b[j]
    return out


def series_div(a, b, n_max):
    out = [0j] * (n_max + 1)
    for n in range(n_max + 1):
        val = a[n] - sum(b[k] * out[n - k] for k in range(1, n + 1))
        out[n] = val / b[0]
    return out


def kerr_series(w, a, m, lam, n_terms=14):
    q = 1j * w
    n_max = n_terms + 6
    den = [0j] * (n_max + 1)
    den[0] = 1.0
    den[2] = a * a
    den2 = series_mul(den, den, n_max)
    f_num = [0j] * (n_max + 1)
    f_num[0] = 1.0
    f_num[1] = -2.0
    f_num[2] = a * a
    f_ser = series_div(f_num, den, n_max)
    p_num = [0j] * (n_max + 1)
    p_num[1] = 2.0
    p_num[2] = -4.0
    p_num[3] = 2.0 * a * a
    p_ser = series_div(p_num, den2, n_max)
    q_num = [0j] * (n_max + 1)
    q_num[0] = w * w
    q_num[2] = 2.0 * w * (a * a * w - a * m) - lam
    q_num[3] = 2.0 * lam
    q_num[4] = (a * a * w - a * m) ** 2 - lam * a * a
    q_ser = series_div(q_num, den2, n_max)

    def deriv_r(t_ser):
        out = [0j] * (n_max + 1)
        for n in range(n_max):
            out[n + 1] = -n * t_ser[n]
        return out

    def operator(b):
        s_ser = [0j] * (n_max + 1)
        for k in range(1, n_terms + 1):
            s_ser[k] = b[k]
        sr = deriv_r(s_ser)
        f_sr = series_mul(f_ser, sr, n_max)
        inner = [q * s_ser[i] + f_sr[i] for i in range(n_max + 1)]
        terms = [
            [q * q * x for x in s_ser],
            [2.0 * q * x for x in f_sr],
            series_mul(f_ser, deriv_r(f_sr), n_max),
            series_mul(p_ser, inner, n_max),
            series_mul(q_ser, s_ser, n_max),
        ]
        return [sum(term[i] for term in terms) for i in range(n_max + 1)]

    b = [0j] * (n_terms + 1)
    b[1] = 1.0 + 0j
    for k in range(2, n_terms + 1):
        b[k] = 0j
        e0 = operator(b)[k + 1]
        b[k] = 1.0 + 0j
        e1 = operator(b)[k + 1]
        b[k] = -e0 / (e1 - e0)
    return b


def schwarzschild_series(w, l, c, n_terms=14):
    q = 1j * w
    b = [1.0 + 0j]
    big_l = l * (l + 1)
    for k in range(1, n_terms + 1):
        b_prev2 = b[k - 2] if k >= 2 else 0j
        b.append((((k - 1) * k - big_l) * b[k - 1]
                  + (-2.0 * k * (k - 2) - c) * b_prev2) / (2.0 * q * k))
    return b


def x_of_r(r, a):
    if a == 0.0:
        return r + 2.0 * math.log(r / 2.0 - 1.0)
    r_plus = 1.0 + math.sqrt(1.0 - a * a)
    r_minus = 1.0 - math.sqrt(1.0 - a * a)
    coef_plus = 2.0 * r_plus / (r_plus - r_minus)
    coef_minus = 2.0 * r_minus / (r_plus - r_minus)
    return (r + coef_plus * math.log((r - r_plus) / 2.0)
            - coef_minus * math.log((r - r_minus) / 2.0))


def r_of_x(x, a):
    r_plus = 1.0 + math.sqrt(1.0 - a * a)
    if x < 0.0:
        r = r_plus + 0.5
    else:
        r = max(r_plus + 0.1, x - 2.0 * math.log(max(1.1, x / 2.0)))
    for _ in range(80):
        step = (x_of_r(r, a) - x) / ((r * r + a * a)
                                     / (r * r - 2.0 * r + a * a))
        r -= step
        if abs(step) < 1e-15:
            break
    return r


class RadialProblem:
    def __init__(self, w, a=0.0, l=1, m=1, c=None):
        self.w = w
        self.a = a
        self.l = l
        self.m = m
        self.c = c
        if c is None:
            r_plus = 1.0 + math.sqrt(1.0 - a * a)
            self.k_horizon = w - m * a / (2.0 * r_plus)
            self.a_lm = spheroidal_a(0, l, m, a * w)
            self.lam = self.a_lm + a * a * w * w - 2.0 * a * m * w
            if a > 0.0:
                delta = 1e-5
                a_plus = spheroidal_a(0, l, m, a * w + delta,
                                      target=self.a_lm)
                a_minus = spheroidal_a(0, l, m, a * w - delta,
                                       target=self.a_lm)
                a_c = (a_plus - a_minus) / (2.0 * delta)
            else:
                a_c = 0j
            self.lam_w = a * a_c + 2.0 * a * a * w - 2.0 * a * m
        else:
            self.k_horizon = w
            self.a_lm = None
            self.lam = None
            self.lam_w = None

    def coefficients(self, r):
        w = self.w
        if self.c is not None:
            potential = (1.0 - 2.0 / r) * (self.l * (self.l + 1) / r ** 2
                                           + self.c / r ** 3)
            return 0j, w * w - potential, 2.0 * w
        a = self.a
        mu = r * r + a * a
        delta_r = r * r - 2.0 * r + a * a
        big_k = mu * w - a * self.m
        p_coef = 2.0 * r * delta_r / (mu * mu)
        q_coef = (big_k * big_k - delta_r * self.lam) / (mu * mu)
        g_coef = 2.0 * big_k - delta_r * self.lam_w / mu
        return p_coef, q_coef, g_coef

    def dr_dx(self, r):
        a = self.a if self.c is None else 0.0
        return (r * r - 2.0 * r + a * a) / (r * r + a * a)

    def a_out_series(self, r_out):
        if self.c is not None:
            b = schwarzschild_series(self.w, self.l, self.c)
            return sum(b[k] * r_out ** (-k) for k in range(len(b)))
        b = kerr_series(self.w, self.a, self.m, self.lam)
        return sum(b[k] * r_out ** (-k) for k in range(1, len(b)))


def contour_grid(problem, half_width, tail_left, tail_right, theta, h):
    m_out = cmath.exp(1j * theta)
    n_half_width = 2 * int(round(half_width / h))
    ds = half_width / n_half_width
    n_tail_left = 4 * int(round(tail_left / (4.0 * ds)))
    n_tail_right = 4 * int(round(tail_right / (4.0 * ds)))
    tail_left = n_tail_left * ds
    tail_right = n_tail_right * ds
    n_left = n_half_width + n_tail_left
    n_right = n_half_width + n_tail_right
    s_left = half_width + tail_left
    rs = [0j] * (n_left + n_right + 1)
    rs[n_left] = complex(r_of_x(0.0, problem.a if problem.c is None else 0.0))
    for direction, count in ((1, n_right), (-1, n_left)):
        r = rs[n_left]
        for i in range(count):
            idx = n_left + direction * i
            s = -s_left + ds * idx
            step = direction * ds
            mm = m_out if abs(s + step / 2.0) > half_width else 1.0 + 0j

            def deriv(rr, mm=mm):
                return mm * problem.dr_dx(rr)

            k1 = deriv(r)
            k2 = deriv(r + step / 2.0 * k1)
            k3 = deriv(r + step / 2.0 * k2)
            k4 = deriv(r + step * k3)
            r = r + step / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            rs[idx + direction] = r
    coeffs = [problem.coefficients(r) for r in rs]
    return ds, s_left, tail_left, tail_right, rs, coeffs, m_out


def integrate_contour(problem, half_width=5.0, h=0.004, theta_deg=None,
                      tail_scale=1.0):
    w = problem.w
    k_horizon = problem.k_horizon
    phi_w = math.degrees(math.atan2(-w.imag, w.real))
    phi_k = math.degrees(math.atan2(-k_horizon.imag, k_horizon.real))
    if theta_deg is None:
        theta_deg = min(87.0, max(58.0, max(phi_w, phi_k) + 22.0))
    theta = math.radians(theta_deg)
    rate_right = abs(w) * math.sin(theta - math.radians(phi_w))
    rate_left = abs(k_horizon) * math.sin(theta - math.radians(phi_k))
    tail_left = tail_scale * 11.0 / rate_left
    tail_right = tail_scale * 11.0 / rate_right
    ds, s_left, tail_left, tail_right, rs, coeffs, m_out = contour_grid(
        problem, half_width, tail_left, tail_right, theta, h)
    n_tot = len(rs) - 1
    x_start = -half_width - m_out * tail_left

    def run(stride):
        phase = cmath.exp(-1j * k_horizon * x_start)
        p = phase
        v = -1j * k_horizon * phase
        integral = 0j
        p_at_l = None
        v_at_l = None
        step = 2.0 * ds * stride
        for i in range(n_tot // (2 * stride)):
            s = -s_left + step * i
            mm = m_out if abs(s + step / 2.0) > half_width else 1.0 + 0j
            i0 = 2 * stride * i
            im = i0 + stride
            i1 = i0 + 2 * stride

            def deriv(pp, vv, idx, mm=mm):
                p_coef, q_coef, g_coef = coeffs[idx]
                return mm * vv, mm * (-p_coef * vv - q_coef * pp)

            k1p, k1v = deriv(p, v, i0)
            k2p, k2v = deriv(p + step / 2.0 * k1p,
                             v + step / 2.0 * k1v, im)
            k3p, k3v = deriv(p + step / 2.0 * k2p,
                             v + step / 2.0 * k2v, im)
            k4p, k4v = deriv(p + step * k3p, v + step * k3v, i1)
            p_new = p + step / 6.0 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            v_new = v + step / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
            p_mid = (p + p_new) / 2.0
            integral += step / 6.0 * mm * (
                coeffs[i0][2] * p * p
                + 4.0 * coeffs[im][2] * p_mid * p_mid
                + coeffs[i1][2] * p_new * p_new)
            p, v = p_new, v_new
            if abs(s + step - half_width) < 1e-9:
                p_at_l, v_at_l = p, v
        return p_at_l, v_at_l, integral, p

    coarse = run(2)
    fine = run(1)
    rich = [((16.0 * fine[i] - coarse[i]) / 15.0) for i in range(4)]
    p_at_l, v_at_l, integral, p_end = rich
    x_out = 32.0
    n_out = int(round((x_out - half_width) / h))
    h_out = (x_out - half_width) / n_out
    a_val = problem.a if problem.c is None else 0.0
    coeffs_out = [problem.coefficients(
        complex(r_of_x(half_width + h_out * i / 2.0, a_val)))
        for i in range(2 * n_out + 1)]

    def run_out(stride):
        p, v = p_at_l, v_at_l
        step = h_out * stride
        for i in range(n_out // stride):
            i0 = 2 * stride * i
            im = i0 + stride
            i1 = i0 + 2 * stride

            def deriv(pp, vv, idx):
                p_coef, q_coef, g_coef = coeffs_out[idx]
                return vv, -p_coef * vv - q_coef * pp

            k1p, k1v = deriv(p, v, i0)
            k2p, k2v = deriv(p + step / 2.0 * k1p,
                             v + step / 2.0 * k1v, im)
            k3p, k3v = deriv(p + step / 2.0 * k2p,
                             v + step / 2.0 * k2v, im)
            k4p, k4v = deriv(p + step * k3p, v + step * k3v, i1)
            p = p + step / 6.0 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            v = v + step / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        return p

    p_out = (16.0 * run_out(1) - run_out(2)) / 15.0
    r_out = r_of_x(x_out, a_val)
    a_out = p_out / (cmath.exp(1j * w * x_out)
                     * problem.a_out_series(r_out))
    factor = 1j * a_out * a_out / integral
    return {
        "omega": w,
        "factor": factor,
        "a_out": a_out,
        "integral": integral,
        "p_end": p_end,
        "theta_deg": theta_deg,
        "tail_left": tail_left,
        "tail_right": tail_right,
        "a_lm": problem.a_lm,
        "lam": problem.lam,
    }


def schwarzschild_factor(family, n_over, **kwargs):
    l, c, omegas = SCHWARZSCHILD[family]
    problem = RadialProblem(omegas[n_over], l=l, c=c)
    result = integrate_contour(problem, **kwargs)
    result["family"] = family
    result["n"] = n_over
    return result


def kerr_scalar_factor(spin, n_over, **kwargs):
    w = KERR_SCALAR[spin][n_over - 1]
    problem = RadialProblem(w, a=spin, l=1, m=1)
    result = integrate_contour(problem, **kwargs)
    result["family"] = "kerr_scalar_l1m1"
    result["spin"] = spin
    result["n"] = n_over
    return result


_CACHE = {}


def schwarzschild_table():
    if "schwarzschild" not in _CACHE:
        _CACHE["schwarzschild"] = [
            schwarzschild_factor(family, n_over)
            for family in SCHWARZSCHILD for n_over in range(3)
        ]
    return _CACHE["schwarzschild"]


def kerr_table():
    if "kerr" not in _CACHE:
        _CACHE["kerr"] = [
            kerr_scalar_factor(spin, n_over)
            for spin in KERR_SCALAR for n_over in (1, 2)
        ]
    return _CACHE["kerr"]
