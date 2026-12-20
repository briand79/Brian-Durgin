import numpy as np

SPINS = (0.0, 0.6, 0.9, 0.99)
OMEGAS = np.array([0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 1.0])
MODES = ((-1, 1), (-2, 2))
QNM_SCALAR_L1 = (
    0.2929361333 - 0.0976599889j,
    0.2644486506 - 0.3062573916j,
    0.2295393349 - 0.5401334250j,
)


def spheroidal_a(s, l, m, c, n_basis=32):
    l_min = max(abs(m), abs(s))
    lf = np.arange(l_min, l_min + n_basis + 1, dtype=float)
    cos_mat = np.zeros((len(lf), len(lf)), dtype=complex)
    for i, big_l in enumerate(lf):
        if big_l > 0:
            cos_mat[i, i] = -m * s / (big_l * (big_l + 1.0))
        lp = big_l + 1.0
        q = np.sqrt(max(0.0, (lp * lp - m * m) * (lp * lp - s * s))
                    / (lp * lp * (2.0 * lp - 1.0) * (2.0 * lp + 1.0)))
        if i + 1 < len(lf):
            cos_mat[i, i + 1] = q
            cos_mat[i + 1, i] = q
    diag = lf * (lf + 1.0) - s * (s + 1.0)
    mat = (np.diag(diag).astype(complex)
           - c ** 2 * (cos_mat @ cos_mat) + 2.0 * c * s * cos_mat)
    values = np.linalg.eigvals(mat)
    target = l * (l + 1.0) - s * (s + 1.0)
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


def radius_from_tortoise(xs, a):
    xs = np.asarray(xs, dtype=float)
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    r_minus = 1.0 - np.sqrt(1.0 - a * a)
    r = np.empty_like(xs)
    neg = xs < 0.0
    if np.any(neg):
        coef = 2.0 * r_plus / (r_plus - r_minus) if a > 0.0 else 2.0
        coef_minus = 2.0 * r_minus / (r_plus - r_minus) if a > 0.0 else 0.0
        y = (xs[neg] - r_plus) / coef + np.log(2.0)
        for _ in range(80):
            rr = r_plus + np.exp(y)
            x_val = rr + coef * (y - np.log(2.0))
            if a > 0.0:
                x_val = x_val - coef_minus * np.log((rr - r_minus) / 2.0)
            denom = (rr * rr + a * a) / (rr - r_minus)
            step = (x_val - xs[neg]) / denom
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


def series_multiply(left, right, n):
    out = np.zeros((left.shape[0], n + 1), dtype=complex)
    for k in range(n + 1):
        total = np.zeros(left.shape[0], dtype=complex)
        for i in range(k + 1):
            if i < left.shape[1] and k - i < right.shape[1]:
                total = total + left[:, i] * right[:, k - i]
        out[:, k] = total
    return out


def series_inverse(series, n):
    out = np.zeros((series.shape[0], n + 1), dtype=complex)
    out[:, 0] = 1.0 / series[:, 0]
    for k in range(1, n + 1):
        total = np.zeros(series.shape[0], dtype=complex)
        for i in range(1, k + 1):
            if i < series.shape[1]:
                total = total + series[:, i] * out[:, k - i]
        out[:, k] = -total / series[:, 0]
    return out


def series_residual(b, s, a, m, omegas, lams, q_values, power):
    n = b.shape[1] + 3
    count = len(omegas)
    u_series = np.zeros((count, n + 1), dtype=complex)
    u_series[:, 0] = 1.0
    u_series[:, 1:b.shape[1] + 1] = b
    u_prime = np.zeros((count, n + 1), dtype=complex)
    for i in range(1, b.shape[1] + 1):
        u_prime[:, i - 1] = i * b[:, i - 1]
    ratio = series_multiply(u_prime, series_inverse(u_series, n), n)
    u_log = np.zeros((count, n + 1), dtype=complex)
    u_log[:, 2:] = -ratio[:, :n - 1]
    delta_poly = np.tile(np.array([1.0, -2.0, a * a], dtype=complex), (count, 1))
    s_poly = np.tile(np.array([1.0, 0.0, a * a], dtype=complex), (count, 1))
    s_over_delta = series_multiply(s_poly, series_inverse(delta_poly, n), n)
    log_deriv = q_values[:, None] * s_over_delta + u_log
    log_deriv[:, 1] += power
    log_deriv_r = np.zeros((count, n + 1), dtype=complex)
    for i in range(1, n):
        log_deriv_r[:, i + 1] = -i * log_deriv[:, i]
    total = series_multiply(
        series_multiply(delta_poly, delta_poly, n),
        log_deriv_r + series_multiply(log_deriv, log_deriv, n), n)
    one_minus = np.tile(np.array([1.0, -1.0], dtype=complex), (count, 1))
    term = series_multiply(
        series_multiply(one_minus, delta_poly, n), log_deriv, n)
    shifted = np.zeros((count, n + 1), dtype=complex)
    shifted[:, 1:] = 2.0 * (1.0 - s) * term[:, :n]
    total = total + shifted
    k_poly = np.zeros((count, 3), dtype=complex)
    k_poly[:, 0] = omegas
    k_poly[:, 2] = a * a * omegas - a * m
    total = total + series_multiply(k_poly, k_poly, n)
    term = series_multiply(one_minus, k_poly, n)
    shifted = np.zeros((count, n + 1), dtype=complex)
    shifted[:, 1:] = -2j * s * term[:, :n]
    total = total + shifted
    last_poly = np.zeros((count, 2), dtype=complex)
    last_poly[:, 0] = 4j * s * omegas
    last_poly[:, 1] = -(lams + 2.0 * s)
    term = series_multiply(delta_poly, last_poly, n)
    shifted = np.zeros((count, n + 1), dtype=complex)
    shifted[:, 1:] = term[:, :n]
    total = total + shifted
    return total[:, 2:2 + b.shape[1]]


def series_coefficients(s, a, m, omegas, lams, q_values, power, n_terms=10):
    b = np.zeros((len(omegas), n_terms), dtype=complex)
    for j in range(1, n_terms + 1):
        for _ in range(4):
            residual = series_residual(
                b, s, a, m, omegas, lams, q_values, power)
            delta = residual[:, j - 1] / (-2.0 * j * q_values)
            b[:, j - 1] -= delta
            if np.max(np.abs(delta)) < 1e-13:
                break
    return b


def radial_coefficients(rs, s, a, m, omegas, lams):
    s_val = rs ** 2 + a * a
    delta = rs ** 2 - 2.0 * rs + a * a
    f_r = (2.0 * (rs - 1.0) * s_val - 2.0 * rs * delta) / s_val ** 2
    p_coef = -f_r + 2.0 * (1.0 - s) * (rs - 1.0) / s_val
    big_k = s_val[:, None] * omegas[None, :] - a * m
    q_coef = (big_k ** 2
              - 2j * s * (rs - 1.0)[:, None] * big_k
              + delta[:, None] * (4j * s * omegas[None, :] * rs[:, None]
                                  - lams[None, :] - 2.0 * s)) / s_val[:, None] ** 2
    return np.repeat(p_coef[:, None], len(omegas), axis=1), q_coef


def integrate_segments(y, segments, s, a, m, omegas, lams, step_scale=1.0):
    y = np.array(y, dtype=complex)
    for x0, x1, h_abs in segments:
        h_abs = h_abs * step_scale
        n_steps = max(1, int(round(abs(x1 - x0) / h_abs)))
        h = (x1 - x0) / n_steps
        xs = x0 + 0.5 * h * np.arange(2 * n_steps + 1)
        rs = radius_from_tortoise(xs, a)
        p_coef, q_coef = radial_coefficients(rs, s, a, m, omegas, lams)
        p_val, v_val = y[0].copy(), y[1].copy()
        for i in range(n_steps):
            k1p = v_val
            k1v = -p_coef[2 * i] * v_val - q_coef[2 * i] * p_val
            p2 = p_val + 0.5 * h * k1p
            v2 = v_val + 0.5 * h * k1v
            k2p = v2
            k2v = -p_coef[2 * i + 1] * v2 - q_coef[2 * i + 1] * p2
            p3 = p_val + 0.5 * h * k2p
            v3 = v_val + 0.5 * h * k2v
            k3p = v3
            k3v = -p_coef[2 * i + 1] * v3 - q_coef[2 * i + 1] * p3
            p4 = p_val + h * k3p
            v4 = v_val + h * k3v
            k4p = v4
            k4v = -p_coef[2 * i + 2] * v4 - q_coef[2 * i + 2] * p4
            p_val = p_val + h / 6.0 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            v_val = v_val + h / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        y = np.array([p_val, v_val])
    return y


def amplitudes(s, l, a, omegas, step_scale=1.0, x_out=160.0,
               n_terms=10, n_basis=32):
    omegas = np.atleast_1d(np.asarray(omegas, dtype=float))
    m = l
    lams = np.array([
        (spheroidal_a(s, l, m, a * w, n_basis=n_basis)
         + a * a * w * w - 2.0 * a * m * w).real
        for w in omegas
    ])
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    k_horizon = omegas - m * a / (2.0 * r_plus)
    x_start = -50.0
    x_match = 20.0
    phase = np.exp(-1j * k_horizon * x_start)
    y_horizon = integrate_segments(
        np.array([phase, -1j * k_horizon * phase]),
        [(x_start, -10.0, 0.04), (-10.0, x_match, 0.02)],
        s, a, m, omegas, lams, step_scale=step_scale)
    r_out = float(radius_from_tortoise(np.array([x_out]), a)[0])
    f_out = (r_out ** 2 - 2.0 * r_out + a * a) / (r_out ** 2 + a * a)
    basis = {}
    for name, sign, power in (("in", -1.0, 2.0 * s - 1.0), ("out", 1.0, -1.0)):
        q_values = sign * 1j * omegas
        coeffs = series_coefficients(
            s, a, m, omegas, lams, q_values, power, n_terms=n_terms)
        powers = np.arange(1, coeffs.shape[1] + 1, dtype=float)
        u_values = 1.0 + np.sum(coeffs / r_out ** powers[None, :], axis=1)
        u_prime_values = np.sum(
            -powers[None, :] * coeffs / r_out ** (powers[None, :] + 1.0), axis=1)
        y_val = r_out ** power * np.exp(q_values * x_out) * u_values
        y_deriv = y_val * (q_values + f_out * (power / r_out
                                               + u_prime_values / u_values))
        basis[name] = integrate_segments(
            np.array([y_val, y_deriv]),
            [(x_out, 80.0, 0.08), (80.0, x_match, 0.02)],
            s, a, m, omegas, lams, step_scale=step_scale)
    determinant = (basis["in"][0] * basis["out"][1]
                   - basis["out"][0] * basis["in"][1])
    z_in = (y_horizon[0] * basis["out"][1]
            - basis["out"][0] * y_horizon[1]) / determinant
    z_out = (basis["in"][0] * y_horizon[1]
             - y_horizon[0] * basis["in"][1]) / determinant
    return {
        "omega": omegas,
        "lambda": lams,
        "k_horizon": k_horizon,
        "z_in": z_in,
        "z_out": z_out,
    }


def flux_factors(s, l, a, omegas, lams, k_horizon):
    m = l
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    epsilon = np.sqrt(1.0 - a * a) / (4.0 * r_plus)
    if s == -1:
        beta_sq = lams ** 2 + 4.0 * m * a * omegas - 4.0 * a * a * omegas ** 2
        alpha = (128.0 * omegas * k_horizon * r_plus ** 3
                 * (k_horizon ** 2 + 4.0 * epsilon ** 2) / beta_sq)
        reflection_factor = beta_sq / (16.0 * omegas ** 4)
    else:
        beta_sq = ((lams + 2.0) ** 2 + 4.0 * m * a * omegas
                   - 4.0 * a * a * omegas ** 2) * (
                       lams ** 2 + 36.0 * m * a * omegas
                       - 36.0 * a * a * omegas ** 2) + (
                           2.0 * lams + 3.0) * (
                               96.0 * a * a * omegas ** 2
                               - 48.0 * m * a * omegas) + (
                                   144.0 * omegas ** 2 * (1.0 - a * a))
        alpha = (256.0 * (2.0 * r_plus) ** 5 * k_horizon
                 * (k_horizon ** 2 + 4.0 * epsilon ** 2)
                 * (k_horizon ** 2 + 16.0 * epsilon ** 2)
                 * omegas ** 3 / beta_sq)
        reflection_factor = beta_sq / (256.0 * omegas ** 8)
    return alpha, beta_sq, reflection_factor


def greybody_mode(s, l, a, omegas, **kwargs):
    result = amplitudes(s, l, a, omegas, **kwargs)
    alpha, beta_sq, reflection_factor = flux_factors(
        s, l, a, result["omega"], result["lambda"], result["k_horizon"])
    flux_ratio = alpha / np.abs(result["z_out"]) ** 2
    result["alpha"] = alpha
    result["beta_sq"] = beta_sq
    result["flux_ratio"] = flux_ratio
    result["gamma"] = flux_ratio / (1.0 + flux_ratio)
    result["gamma_reflection"] = (
        1.0 - reflection_factor * np.abs(result["z_out"] / result["z_in"]) ** 2)
    result["spin"] = a
    result["s"] = s
    result["l"] = l
    return result


def greybody_table(omegas=OMEGAS, spins=SPINS):
    return [greybody_mode(s, l, a, omegas) for s, l in MODES for a in spins]


def superradiant_peak(s, l, a):
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    band_edge = l * a / (2.0 * r_plus)
    if band_edge <= 0.02:
        return None
    coarse = np.arange(0.02, band_edge, 0.01)
    coarse_result = greybody_mode(s, l, a, coarse)
    idx = int(np.argmin(coarse_result["gamma"]))
    center = coarse[idx]
    fine = np.linspace(max(0.01, center - 0.012),
                       min(band_edge - 0.001, center + 0.012), 25)
    fine_result = greybody_mode(s, l, a, fine)
    fine_idx = int(np.argmin(fine_result["gamma"]))
    return {
        "omega": float(fine[fine_idx]),
        "gamma": float(fine_result["gamma"][fine_idx]),
        "band_edge": float(band_edge),
    }


def evolve_scalar_l1(dx=0.05, duration=120.0):
    courant = 0.9
    dt = courant * dx
    x = np.arange(-80.0, 160.0 + dx, dx)
    r = radius_from_tortoise(x, 0.0)
    potential = (1.0 - 2.0 / r) * (2.0 / r ** 2 + 2.0 / r ** 3)
    psi = np.exp(-((x - 5.0) ** 2) / (2.0 * 1.5 ** 2))
    psi_prev = psi.copy()
    observer = int(np.argmin(np.abs(x - 25.0)))
    steps = int(round(duration / dt))
    t = np.empty(steps)
    y = np.empty(steps)
    mur = (dt - dx) / (dt + dx)
    for i in range(steps):
        lap = np.zeros_like(psi)
        lap[1:-1] = (psi[2:] - 2.0 * psi[1:-1] + psi[:-2]) / dx ** 2
        nxt = 2.0 * psi - psi_prev + dt ** 2 * (lap - potential * psi)
        nxt[0] = psi[1] + mur * (nxt[1] - psi[0])
        nxt[-1] = psi[-2] + mur * (nxt[-2] - psi[-1])
        psi_prev, psi = psi, nxt
        t[i] = (i + 1) * dt
        y[i] = psi[observer]
    return t, y


def fit_modes(t, y, start, end, n_modes, tail=False, reference=30.0):
    mask = (t >= start) & (t <= end)
    tt = t[mask]
    yy = y[mask]
    tau = tt - start
    columns = []
    for omega in QNM_SCALAR_L1[:n_modes]:
        envelope = np.exp(omega.imag * tau)
        columns.append(envelope * np.cos(omega.real * tau))
        columns.append(envelope * np.sin(omega.real * tau))
    if tail:
        columns.append((tt / 50.0) ** -5.0)
    design = np.column_stack(columns)
    coef, _, _, singular = np.linalg.lstsq(design, yy, rcond=None)
    residual = yy - design @ coef
    amplitudes_at_start = np.array([
        coef[2 * i] + 1j * coef[2 * i + 1] for i in range(n_modes)
    ])
    amplitudes_at_reference = np.array([
        amplitudes_at_start[i]
        * np.exp(-1j * QNM_SCALAR_L1[i] * (reference - start))
        for i in range(n_modes)
    ])
    return {
        "start": float(start),
        "end": float(end),
        "n_modes": int(n_modes),
        "tail": bool(tail),
        "rms": float(np.sqrt(np.mean(residual ** 2))),
        "relative_rms": float(np.sqrt(np.mean(residual ** 2))
                              / np.sqrt(np.mean(yy ** 2))),
        "amplitudes": amplitudes_at_start,
        "amplitudes_reference": amplitudes_at_reference,
        "magnitudes_reference": np.abs(amplitudes_at_reference),
        "tail_coefficient": float(coef[-1]) if tail else 0.0,
        "condition": float(singular[0] / singular[-1]),
    }


def synthetic_waveform():
    t = np.arange(0.0, 90.0, 0.05)
    true_amplitudes = np.array([0.32 + 0.05j, -0.20 + 0.27j, 0.18 - 0.19j])
    y = np.zeros_like(t)
    for amplitude, omega in zip(true_amplitudes, QNM_SCALAR_L1):
        y = y + np.real(amplitude * np.exp(-1j * omega * t))
    rng = np.random.default_rng(20261219)
    y = y + rng.normal(0.0, 2.0e-4, len(t))
    return t, y, true_amplitudes


def fit_table():
    t, y = evolve_scalar_l1()
    rows = []
    for start in (30.0, 35.0, 40.0):
        for n_modes, tail in ((1, False), (2, False), (3, False), (3, True)):
            rows.append(fit_modes(t, y, start, 90.0, n_modes, tail=tail))
    return rows
