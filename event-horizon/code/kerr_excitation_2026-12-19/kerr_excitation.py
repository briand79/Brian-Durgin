import numpy as np

SPINS = (0.0, 0.3, 0.6, 0.9, 0.99)

OMEGA = {
    1: {
        0.0: 0.2929361333 - 0.0976599889j,
        0.3: 0.3201264576 - 0.0966913169j,
        0.6: 0.3602846874 - 0.0922424822j,
        0.9: 0.4372338080 - 0.0718481321j,
        0.99: 0.4934232838 - 0.0367119850j,
    },
    2: {
        0.0: 0.4836438722 - 0.0967587760j,
        0.3: 0.5369791720 - 0.0958385370j,
        0.6: 0.6173637080 - 0.0912453958j,
        0.9: 0.7816382887 - 0.0692893119j,
        0.99: 0.9280281690 - 0.0310633689j,
    },
}


def spheroidal_a(l, m, c, target=None, n_basis=40):
    lf = np.arange(abs(m), abs(m) + n_basis + 1, dtype=float)
    cos_mat = np.zeros((len(lf), len(lf)), dtype=complex)
    for i, big_l in enumerate(lf):
        lp = big_l + 1.0
        q = np.sqrt(max(0.0, (lp * lp - m * m) * lp * lp)
                    / (lp * lp * (2.0 * lp - 1.0) * (2.0 * lp + 1.0)))
        if i + 1 < len(lf):
            cos_mat[i, i + 1] = q
            cos_mat[i + 1, i] = q
    mat = np.diag(lf * (lf + 1.0)).astype(complex) - c ** 2 * (cos_mat @ cos_mat)
    values = np.linalg.eigvals(mat)
    if target is None:
        target = l * (l + 1.0)
    return values[np.argmin(np.abs(values - target))]


def tortoise(r, a):
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    r_minus = 1.0 - np.sqrt(1.0 - a * a)
    if a == 0.0:
        return r + 2.0 * np.log(np.maximum(r / 2.0 - 1.0, 1e-300))
    return (r + (2.0 * r_plus / (r_plus - r_minus))
            * np.log(np.maximum((r - r_plus) / 2.0, 1e-300))
            - (2.0 * r_minus / (r_plus - r_minus))
            * np.log((r - r_minus) / 2.0))


def r_grid(xs, a):
    xs = np.asarray(xs, dtype=float)
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    r_minus = 1.0 - np.sqrt(1.0 - a * a)
    r = np.empty_like(xs)
    neg = xs < 0.0
    if np.any(neg):
        coef = 2.0 * r_plus / (r_plus - r_minus) if a > 0.0 else 2.0
        y = (xs[neg] - r_plus) / coef + np.log(2.0)
        coef_minus = 2.0 * r_minus / (r_plus - r_minus) if a > 0.0 else 0.0
        for _ in range(80):
            rr = r_plus + np.exp(y)
            x_val = rr + coef * (y - np.log(2.0))
            if a > 0.0:
                x_val = x_val - coef_minus * np.log((rr - r_minus) / 2.0)
            step = (x_val - xs[neg]) / ((rr * rr + a * a) / (rr - r_minus))
            y = y - step
            if np.max(np.abs(step)) < 1e-13:
                break
        r[neg] = r_plus + np.exp(y)
    if np.any(~neg):
        xx = xs[~neg]
        rr = np.maximum(r_plus + 0.1, xx - 2.0 * np.log(np.maximum(1.1, xx / 2.0)))
        for _ in range(80):
            delta = rr * rr - 2.0 * rr + a * a
            step = (tortoise(rr, a) - xx) / ((rr * rr + a * a) / delta)
            rr = rr - step
            if np.max(np.abs(step)) < 1e-13:
                break
        r[~neg] = rr
    return r


def series_coefficients(a, m, w, lam, q, n_terms=10):
    def multiply(left, right):
        out = {}
        for power_left, coeff_left in left.items():
            for power_right, coeff_right in right.items():
                if power_left + power_right >= -(n_terms + 2):
                    key = power_left + power_right
                    out[key] = out.get(key, 0.0) + coeff_left * coeff_right
        return out

    def add(left, right, scale=1.0):
        out = dict(left)
        for key, value in right.items():
            out[key] = out.get(key, 0.0) + scale * value
        return out

    def invert(series):
        out = {0: 1.0 / series[0]}
        for k in range(1, n_terms + 4):
            out[-k] = -sum(series.get(-j, 0.0) * out.get(-(k - j), 0.0)
                           for j in range(1, k + 1)) / series[0]
        return out

    def residual(b):
        delta = {2: 1.0, 1: -2.0, 0: a * a}
        big_k = {2: w, 0: a * a * w - a * m}
        u = {0: 1.0}
        for i, coeff in enumerate(b):
            u[-i - 1] = coeff
        u_prime = {-i - 2: -(i + 1) * coeff for i, coeff in enumerate(b)}
        s_over_delta = multiply({0: 1.0, -2: a * a},
                                invert({0: 1.0, -1: -2.0, -2: a * a}))
        log_deriv = add(add({-1: -1.0}, s_over_delta, q),
                        multiply(u_prime, invert(u)))
        log_deriv_prime = {power - 1: power * coeff
                           for power, coeff in log_deriv.items()}
        expr = add(multiply(delta, add(log_deriv_prime,
                                       multiply(log_deriv, log_deriv))),
                   multiply({1: 2.0, 0: -2.0}, log_deriv))
        numerator = {power - 2: coeff
                     for power, coeff in multiply(big_k, big_k).items()}
        expr = add(expr, multiply(numerator,
                                  invert({0: 1.0, -1: -2.0, -2: a * a})))
        expr = add(expr, {0: -lam})
        return np.array([expr.get(-i, 0.0) for i in range(n_terms)])

    b = np.zeros(n_terms, dtype=complex)
    for _ in range(40):
        values = residual(b)
        if np.max(np.abs(values)) < 1e-12:
            break
        jacobian = np.zeros((n_terms, n_terms), dtype=complex)
        for j in range(n_terms):
            shifted = b.copy()
            shifted[j] += 1e-7
            jacobian[:, j] = (residual(shifted) - values) / 1e-7
        b = b - np.linalg.solve(jacobian, values)
    return b


def amplitudes(l, a, w, h=0.01, x_out=55.0, x_start=None):
    if x_start is None:
        x_start = -150.0 if a >= 0.99 else -65.0
    m = l
    big_a = spheroidal_a(l, m, a * w)
    lam = big_a + a * a * w * w - 2.0 * a * m * w
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    k_horizon = w - m * a / (2.0 * r_plus)

    def integrate(y0, x0, x1):
        n_steps = int(round(abs(x1 - x0) / h))
        step = (x1 - x0) / n_steps
        xs = x0 + 0.5 * step * np.arange(2 * n_steps + 1)
        rs = r_grid(xs, a)
        delta = rs ** 2 - 2.0 * rs + a * a
        s_val = rs ** 2 + a * a
        big_k = s_val * w - a * m
        f_val = delta / s_val
        p_coef = 2.0 * rs * delta / s_val ** 2
        dp_dr = ((2.0 * delta + 2.0 * rs * (2.0 * rs - 2.0)) / s_val ** 2
                 - 8.0 * rs ** 2 * delta / s_val ** 3)
        q_coef = ((big_k ** 2 - delta * lam) / s_val ** 2
                  - 0.5 * dp_dr * f_val - p_coef ** 2 / 4.0)
        q_list = q_coef.tolist()
        p, v = y0
        for i in range(n_steps):
            k1p, k1v = v, -q_list[2 * i] * p
            k2p = v + 0.5 * step * k1v
            k2v = -q_list[2 * i + 1] * (p + 0.5 * step * k1p)
            k3p = v + 0.5 * step * k2v
            k3v = -q_list[2 * i + 1] * (p + 0.5 * step * k2p)
            k4p = v + step * k3v
            k4v = -q_list[2 * i + 2] * (p + step * k3p)
            p += step / 6.0 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            v += step / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        return np.array([p, v])

    r_start = float(r_grid(np.array([x_start]), a)[0])
    y_horizon = np.sqrt(r_start ** 2 + a * a)
    y_horizon = integrate((y_horizon, -1j * k_horizon * y_horizon),
                          x_start, 0.0)
    r_out = float(r_grid(np.array([x_out]), a)[0])
    delta_out = r_out ** 2 - 2.0 * r_out + a * a
    s_out = r_out ** 2 + a * a
    f_out = delta_out / s_out
    basis = {}
    for name, sign in (("in", -1.0), ("out", 1.0)):
        q = sign * 1j * w
        coeffs = series_coefficients(a, m, w, lam, q)
        u = 1.0 + sum(coeffs[i] / r_out ** (i + 1) for i in range(len(coeffs)))
        u_prime = sum(-(i + 1) * coeffs[i] / r_out ** (i + 2)
                      for i in range(len(coeffs)))
        g_val = np.sqrt(s_out) / r_out
        g_prime = g_val * (r_out / s_out - 1.0 / r_out)
        y_val = g_val * np.exp(q * x_out) * u
        y_deriv = y_val * (q + f_out * (g_prime / g_val + u_prime / u))
        basis[name] = integrate((y_val, y_deriv), x_out, 0.0)
    a_in, a_out = np.linalg.solve(
        np.column_stack([basis["in"], basis["out"]]), y_horizon)
    return a_in, a_out


def excitation_factor(l, a, w=None, **kwargs):
    if w is None:
        w = OMEGA[l][a]
    a_in, a_out = amplitudes(l, a, w, **kwargs)
    derivatives = []
    for dw in (2e-4, 1e-4):
        a_plus, _ = amplitudes(l, a, w + dw, **kwargs)
        a_minus, _ = amplitudes(l, a, w - dw, **kwargs)
        derivatives.append((a_plus - a_minus) / (2.0 * dw))
    d_a_in = (4.0 * derivatives[1] - derivatives[0]) / 3.0
    return {
        "l": l,
        "m": l,
        "spin": a,
        "omega": w,
        "a_in": a_in,
        "a_out": a_out,
        "d_a_in_d_omega": d_a_in,
        "factor": a_out / (2.0 * w * d_a_in),
    }


def excitation_table():
    return [excitation_factor(l, a) for l in (1, 2) for a in SPINS]
