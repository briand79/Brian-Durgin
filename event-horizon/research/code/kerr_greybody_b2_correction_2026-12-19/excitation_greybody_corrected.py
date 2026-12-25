import numpy as np

def trapezoid(y, x=None, dx=1.0):
    integrate = getattr(np, "trapezoid", None)
    if integrate is None:
        integrate = np.trapz
    return integrate(y, x=x, dx=dx)


MODES = {
    "scalar_l1": (1, 2.0, 0.2929361333 - 0.0976599889j),
    "scalar_l2": (2, 2.0, 0.4836438722 - 0.0967587760j),
    "em_l1": (1, 0.0, 0.2482633439 - 0.0924879783j),
    "grav_l2": (2, -6.0, 0.3736716844 - 0.0889623157j),
}

POTENTIALS = {
    "scalar": 2.0,
    "em": 0.0,
    "grav": -6.0,
}


def r_of_x(x):
    x = np.asarray(x, dtype=float)
    r = np.where(x < 0.0,
                 2.0 + 2.0 * np.exp(np.minimum(0.0, (x - 2.0) / 2.0)),
                 np.maximum(2.1, x - 2.0 * np.log(np.maximum(1.1, x / 2.0))))
    for _ in range(80):
        step = (r + 2.0 * np.log(r / 2.0 - 1.0) - x) / (1.0 + 2.0 / (r - 2.0))
        r = r - step
        if np.max(np.abs(step)) < 1e-14:
            break
    return r


def x_of_r(r):
    return r + 2.0 * np.log(r / 2.0 - 1.0)


def potential(r, l, c):
    return (1.0 - 2.0 / r) * (l * (l + 1) / r ** 2 + c / r ** 3)


def series_coefficients(q, l, c, n_terms=14):
    q = np.asarray(q, dtype=complex)
    b = np.zeros((n_terms + 1,) + q.shape, dtype=complex)
    b[0] = 1.0
    big_l = l * (l + 1)
    for k in range(1, n_terms + 1):
        b_prev2 = b[k - 2] if k >= 2 else 0.0
        b[k] = (((k - 1) * k - big_l) * b[k - 1]
                + (-2.0 * k * (k - 2) - c) * b_prev2) / (2.0 * q * k)
    return b


def basis_state(x, r, w, l, c, sign):
    w = np.asarray(w, dtype=complex)
    q = sign * 1j * w
    b = series_coefficients(q, l, c)
    n = np.arange(len(b), dtype=float).reshape((-1,) + (1,) * w.ndim)
    s = np.sum(b * r ** (-n), axis=0)
    s_prime = np.sum(-n * b * r ** (-n - 1.0), axis=0)
    f = 1.0 - 2.0 / r
    phase = np.exp(q * x)
    return np.array([phase * s, phase * (q * s + f * s_prime)])


def integrate(y, w, l, c, segments):
    w = np.asarray(w, dtype=complex)
    w2 = w * w
    y = np.array(y, dtype=complex)
    for x0, x1, h_abs in segments:
        n_steps = max(1, int(round(abs(x1 - x0) / h_abs)))
        h = (x1 - x0) / n_steps
        xs = x0 + 0.5 * h * np.arange(2 * n_steps + 1)
        vs = potential(r_of_x(xs), l, c)
        if w.size == 1:
            w2s = complex(w2[0])
            p, v = complex(y[0, 0]), complex(y[1, 0])
            vs_list = vs.tolist()
            for i in range(n_steps):
                v0, vm, v1 = vs_list[2*i], vs_list[2*i+1], vs_list[2*i+2]
                k1p, k1v = v, (v0 - w2s) * p
                p2, v2 = p + 0.5*h*k1p, v + 0.5*h*k1v
                k2p, k2v = v2, (vm - w2s) * p2
                p3, v3 = p + 0.5*h*k2p, v + 0.5*h*k2v
                k3p, k3v = v3, (vm - w2s) * p3
                p4, v4 = p + h*k3p, v + h*k3v
                k4p, k4v = v4, (v1 - w2s) * p4
                p += h/6.0*(k1p + 2*k2p + 2*k3p + k4p)
                v += h/6.0*(k1v + 2*k2v + 2*k3v + k4v)
            y = np.array([[p], [v]], dtype=complex)
            continue
        for i in range(n_steps):
            v0, vm, v1 = vs[2 * i], vs[2 * i + 1], vs[2 * i + 2]
            k1 = np.array([y[1], (v0 - w2) * y[0]])
            y2 = y + 0.5 * h * k1
            k2 = np.array([y2[1], (vm - w2) * y2[0]])
            y3 = y + 0.5 * h * k2
            k3 = np.array([y3[1], (vm - w2) * y3[0]])
            y4 = y + h * k3
            k4 = np.array([y4[1], (v1 - w2) * y4[0]])
            y = y + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return y


def horizon_state(w, x_match=0.0, h=0.01):
    w = np.asarray(w, dtype=complex)
    x_start = -60.0
    phase = np.exp(-1j * w * x_start)
    y0 = np.array([phase, -1j * w * phase])
    return y0, x_start


def amplitudes(w, l, c, h=0.01, x_out=70.0):
    w = np.atleast_1d(np.asarray(w, dtype=complex))
    y0, x_start = horizon_state(w)
    y_horizon = integrate(y0, w, l, c, [(x_start, 0.0, h)])
    r_out = float(r_of_x(np.array([x_out]))[0])
    result = {}
    for name, sign in (("up", 1.0), ("down", -1.0)):
        y_basis = basis_state(x_out, r_out, w, l, c, sign)
        result[name] = integrate(y_basis, w, l, c, [(x_out, 0.0, h)])
    wronskian_up = y_horizon[0] * result["up"][1] - y_horizon[1] * result["up"][0]
    wronskian_down = (y_horizon[0] * result["down"][1]
                      - y_horizon[1] * result["down"][0])
    a_in = wronskian_up / (2j * w)
    a_out = -wronskian_down / (2j * w)
    return a_in, a_out


def excitation_factor(mode, h=0.01):
    l, c, w0 = MODES[mode]
    a_in0, a_out0 = amplitudes(np.array([w0]), l, c, h=h)
    derivatives = []
    for dw in (2e-4, 1e-4):
        a_plus, _ = amplitudes(np.array([w0 + dw]), l, c, h=h)
        a_minus, _ = amplitudes(np.array([w0 - dw]), l, c, h=h)
        derivatives.append((a_plus[0] - a_minus[0]) / (2.0 * dw))
    d_a_in = (4.0 * derivatives[1] - derivatives[0]) / 3.0
    factor = a_out0[0] / (2.0 * w0 * d_a_in)
    return {
        "mode": mode,
        "omega": w0,
        "a_in": a_in0[0],
        "a_out": a_out0[0],
        "d_a_in_d_omega": d_a_in,
        "factor": factor,
    }


def greybody_band(w, l, c):
    w = np.atleast_1d(np.asarray(w, dtype=float))
    r_out = max(90.0, 45.0 / float(np.min(w)))
    x_out = float(x_of_r(r_out))
    h_far = min(1.0, 0.1 / float(np.max(w)))
    segments = [(-60.0, 30.0, 0.01), (30.0, 120.0, min(0.05, h_far))]
    if x_out > 120.0:
        segments.append((120.0, min(x_out, 600.0), min(0.25, h_far)))
    if x_out > 600.0:
        segments.append((600.0, x_out, h_far))
    y0, x_start = horizon_state(w.astype(complex))
    y = integrate(y0, w.astype(complex), l, c, segments)
    down = basis_state(x_out, r_out, w.astype(complex), l, c, -1.0)
    up = basis_state(x_out, r_out, w.astype(complex), l, c, 1.0)
    determinant = down[0] * up[1] - up[0] * down[1]
    a_in = (y[0] * up[1] - up[0] * y[1]) / determinant
    a_out = (down[0] * y[1] - y[0] * down[1]) / determinant
    return 1.0 / np.abs(a_in) ** 2, a_in, a_out


def greybody(w, l, c):
    w = np.atleast_1d(np.asarray(w, dtype=float))
    gamma = np.empty_like(w)
    a_in = np.empty_like(w, dtype=complex)
    a_out = np.empty_like(w, dtype=complex)
    edges = [(0.0, 0.05), (0.05, 0.2), (0.2, np.inf)]
    for lo, hi in edges:
        mask = (w >= lo) & (w < hi)
        if np.any(mask):
            g, ai, ao = greybody_band(w[mask], l, c)
            gamma[mask], a_in[mask], a_out[mask] = g, ai, ao
    return gamma, a_in, a_out


def absorption_cross_section(w, c, l_max=14):
    total = 0.0
    for l in range(l_max + 1):
        gamma, _, _ = greybody(np.array([w]), l, c)
        total += (2 * l + 1) * gamma[0]
    return np.pi / w ** 2 * total


def hawking_scalar_spectrum(w, l_max=4):
    w = np.asarray(w, dtype=float)
    total_gamma = np.zeros_like(w)
    for l in range(l_max + 1):
        gamma, _, _ = greybody(w, l, POTENTIALS["scalar"])
        total_gamma += (2 * l + 1) * gamma
    occupation = 1.0 / np.expm1(8.0 * np.pi * w)
    return total_gamma * w * occupation / (2.0 * np.pi)


def hawking_scalar_power():
    w = np.concatenate([
        np.linspace(0.002, 0.05, 49),
        np.linspace(0.052, 0.6, 180),
        np.linspace(0.61, 1.5, 90),
    ])
    spectrum = hawking_scalar_spectrum(w)
    power = trapezoid(spectrum, w)
    peak = w[int(np.argmax(spectrum))]
    return power, peak


def excitation_table():
    return [excitation_factor(mode) for mode in MODES]


def greybody_table():
    w = np.array([0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0])
    rows = []
    for name, l in (("scalar_l0", 0), ("scalar_l1", 1), ("scalar_l2", 2),
                    ("em_l1", 1), ("grav_l2", 2)):
        c = POTENTIALS[name.split("_")[0]]
        gamma, _, _ = greybody(w, l, c)
        rows.append((name, w, gamma))
    return rows


def spheroidal_a_real(l, m, c, n_basis=24):
    lf = np.arange(abs(m), abs(m) + 2 * n_basis + 2, dtype=float)
    a_cos = np.sqrt(((lf + 1) ** 2 - m ** 2) / ((2 * lf + 1) * (2 * lf + 3)))
    cos_mat = np.zeros((len(lf), len(lf)))
    for i in range(len(lf) - 1):
        cos_mat[i, i + 1] = a_cos[i]
        cos_mat[i + 1, i] = a_cos[i]
    idx = [i for i, big_l in enumerate(lf)
           if int(big_l) % 2 == l % 2 and big_l <= abs(m) + 2 * (n_basis - 1)]
    mat = (np.diag(lf[idx] * (lf[idx] + 1))
           - c ** 2 * (cos_mat @ cos_mat)[np.ix_(idx, idx)])
    values = np.linalg.eigvals(mat)
    return float(values[np.argmin(np.abs(values - l * (l + 1)))].real)


def kerr_greybody(w, a, l=1, m=1, x_out=120.0, h=0.01):
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    r_minus = 1.0 - np.sqrt(1.0 - a * a)
    coef_plus = 2.0 * r_plus / (r_plus - r_minus) if a > 0 else 2.0
    coef_minus = 2.0 * r_minus / (r_plus - r_minus) if a > 0 else 0.0

    def x_of_r_kerr(r):
        value = r + coef_plus * np.log((r - r_plus) / 2.0)
        if a > 0:
            value = value - coef_minus * np.log((r - r_minus) / 2.0)
        return value

    def r_of_x_kerr(x):
        x = np.asarray(x, dtype=float)
        r = np.where(x < 0.0,
                     r_plus + 2.0 * np.exp(np.minimum(0.0, (x - r_plus) / coef_plus)),
                     np.maximum(r_plus + 0.1,
                                x - 2.0 * np.log(np.maximum(1.1, x / 2.0))))
        for _ in range(80):
            s_val = r * r + a * a
            delta = r * r - 2.0 * r + a * a
            step = (x_of_r_kerr(r) - x) / (s_val / delta)
            r = r - step
            if np.max(np.abs(step)) < 1e-13:
                break
        return r

    lam = spheroidal_a_real(l, m, a * w) + a * a * w * w - 2.0 * a * m * w
    omega_h = a / (2.0 * r_plus)
    k_horizon = w - m * omega_h
    x_start = -60.0
    n_steps = int(round((x_out - x_start) / h))
    step_h = (x_out - x_start) / n_steps
    xs_half = x_start + 0.5 * step_h * np.arange(2 * n_steps + 1)
    rs = r_of_x_kerr(xs_half)
    s_val = rs ** 2 + a * a
    delta = rs ** 2 - 2.0 * rs + a * a
    big_k = s_val * w - a * m
    p_coef = (2.0 * rs * delta / s_val ** 2).tolist()
    q_coef = ((big_k ** 2 - delta * lam) / s_val ** 2).tolist()
    r_val = np.exp(-1j * k_horizon * x_start)
    r_deriv = -1j * k_horizon * r_val
    for i in range(n_steps):
        def deriv(rv, dv, idx):
            return dv, -p_coef[idx] * dv - q_coef[idx] * rv
        k1 = deriv(r_val, r_deriv, 2 * i)
        k2 = deriv(r_val + 0.5 * step_h * k1[0],
                   r_deriv + 0.5 * step_h * k1[1], 2 * i + 1)
        k3 = deriv(r_val + 0.5 * step_h * k2[0],
                   r_deriv + 0.5 * step_h * k2[1], 2 * i + 1)
        k4 = deriv(r_val + step_h * k3[0],
                   r_deriv + step_h * k3[1], 2 * i + 2)
        r_val += step_h / 6.0 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        r_deriv += step_h / 6.0 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    r_out = float(rs[-1])
    basis = []
    for sign in (-1.0, 1.0):
        q = sign * 1j * w
        b2 = (-2.0 * a * m * w - lam) / (2.0 * q)  # corrected: prior had +a^2
        s_series = 1.0 / r_out + b2 / r_out ** 2
        s_prime = -1.0 / r_out ** 2 - 2.0 * b2 / r_out ** 3
        phase = np.exp(q * x_out)
        dr_dx = (r_out ** 2 - 2.0 * r_out + a * a) / (r_out ** 2 + a * a)
        basis.append((phase * s_series,
                      phase * (q * s_series + dr_dx * s_prime)))
    (d0, d1), (u0, u1) = basis
    determinant = d0 * u1 - u0 * d1
    a_in = (r_val * u1 - u0 * r_deriv) / determinant
    a_out = (d0 * r_deriv - r_val * d1) / determinant
    gamma = 1.0 - abs(a_out / a_in) ** 2
    return {
        "omega": w,
        "spin": a,
        "gamma": float(gamma),
        "a_in": a_in,
        "a_out": a_out,
        "k_horizon": k_horizon,
        "omega_h": omega_h,
        "lambda": lam,
    }


def kerr_greybody_table(spins=(0.0, 0.5, 0.9),
                        omegas=(0.05, 0.1, 0.2, 0.3, 0.5)):
    return [(a, [kerr_greybody(w, a) for w in omegas]) for a in spins]
