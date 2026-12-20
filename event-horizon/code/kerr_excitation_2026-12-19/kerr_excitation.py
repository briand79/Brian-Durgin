import numpy as np

SPINS = (0.0, 0.3, 0.6, 0.9, 0.99)

MODES = {
    "scalar_l1m1": (0, 1, {
        0.0: 0.2929361333 - 0.0976599889j,
        0.3: 0.3201264576 - 0.0966913169j,
        0.6: 0.3602846874 - 0.0922424822j,
        0.9: 0.4372338080 - 0.0718481321j,
        0.99: 0.4934232838 - 0.0367119850j,
    }),
    "grav_l2m2": (-2, 2, {
        0.0: 0.3736716844 - 0.0889623157j,
        0.3: 0.4195266818 - 0.0877292719j,
        0.6: 0.4940447818 - 0.0837652022j,
        0.9: 0.6716142721 - 0.0648692359j,
        0.99: 0.8708926587 - 0.0293904242j,
    }),
}

_GRID_CACHE = {}


def series_add(left, right, n_terms):
    out = np.zeros(n_terms + 1, dtype=complex)
    out[:min(len(left), n_terms + 1)] += left[:n_terms + 1]
    out[:min(len(right), n_terms + 1)] += right[:n_terms + 1]
    return out


def series_mul(left, right, n_terms):
    full = np.convolve(left, right)
    out = np.zeros(n_terms + 1, dtype=complex)
    out[:min(len(full), n_terms + 1)] = full[:n_terms + 1]
    return out


def series_inv(values, n_terms):
    out = np.zeros(n_terms + 1, dtype=complex)
    out[0] = 1.0 / values[0]
    for k in range(1, n_terms + 1):
        total = 0.0j
        for j in range(1, k + 1):
            if j < len(values):
                total += values[j] * out[k - j]
        out[k] = -total / values[0]
    return out


def series_div(left, right, n_terms):
    return series_mul(left, series_inv(right, n_terms), n_terms)


def series_const(value, n_terms):
    out = np.zeros(n_terms + 1, dtype=complex)
    out[0] = value
    return out


def spheroidal_a(spin_weight, l_value, m_value, c_value, n_basis=40):
    l_min = max(abs(m_value), abs(spin_weight))
    lf = np.arange(l_min, l_min + n_basis + 1, dtype=float)
    cos_mat = np.zeros((len(lf), len(lf)), dtype=complex)
    for i, big_l in enumerate(lf):
        if big_l > 0:
            cos_mat[i, i] = -m_value * spin_weight / (big_l * (big_l + 1.0))
        lp = big_l + 1.0
        coupling = np.sqrt(
            max(0.0, (lp * lp - m_value ** 2) * (lp * lp - spin_weight ** 2))
            / (lp * lp * (2.0 * lp - 1.0) * (2.0 * lp + 1.0)))
        if i + 1 < len(lf):
            cos_mat[i, i + 1] = coupling
            cos_mat[i + 1, i] = coupling
    diag = lf * (lf + 1.0) - spin_weight * (spin_weight + 1.0)
    mat = (np.diag(diag).astype(complex)
           - c_value ** 2 * (cos_mat @ cos_mat)
           + 2.0 * c_value * spin_weight * cos_mat)
    values = np.linalg.eigvals(mat)
    target = l_value * (l_value + 1.0) - spin_weight * (spin_weight + 1.0)
    return values[np.argmin(np.abs(values - target))]


def tortoise(r_value, a_value):
    r_plus = 1.0 + np.sqrt(1.0 - a_value * a_value)
    r_minus = 1.0 - np.sqrt(1.0 - a_value * a_value)
    if a_value == 0.0:
        return r_value + 2.0 * np.log(r_value / 2.0 - 1.0)
    return (r_value
            + (2.0 * r_plus / (r_plus - r_minus))
            * np.log((r_value - r_plus) / 2.0)
            - (2.0 * r_minus / (r_plus - r_minus))
            * np.log((r_value - r_minus) / 2.0))


def r_of_x(xs, a_value):
    xs = np.asarray(xs, dtype=float)
    r_plus = 1.0 + np.sqrt(1.0 - a_value * a_value)
    r_minus = 1.0 - np.sqrt(1.0 - a_value * a_value)
    r_value = np.empty_like(xs)
    near = xs < 2.0
    if np.any(near):
        coef = 2.0 * r_plus / (r_plus - r_minus) if a_value > 0.0 else 2.0
        coef_minus = (2.0 * r_minus / (r_plus - r_minus)
                      if a_value > 0.0 else 0.0)
        y_value = (xs[near] - r_plus) / coef + np.log(2.0)
        for _ in range(60):
            rr = r_plus + np.exp(y_value)
            x_value = rr + coef * (y_value - np.log(2.0))
            if a_value > 0.0:
                x_value = x_value - coef_minus * np.log((rr - r_minus) / 2.0)
            step = (x_value - xs[near]) / ((rr * rr + a_value ** 2)
                                           / (rr - r_minus))
            y_value = y_value - step
            if np.max(np.abs(step)) < 1e-14:
                break
        r_value[near] = r_plus + np.exp(y_value)
    if np.any(~near):
        xx = xs[~near]
        rr = np.maximum(r_plus + 0.1,
                        xx - 2.0 * np.log(np.maximum(1.1, xx / 2.0)))
        for _ in range(60):
            delta = rr * rr - 2.0 * rr + a_value ** 2
            step = ((tortoise(rr, a_value) - xx)
                    / ((rr * rr + a_value ** 2) / delta))
            rr = rr - step
            if np.max(np.abs(step)) < 1e-14:
                break
        r_value[~near] = rr
    return r_value


def potential_q(r_value, a_value, spin_weight, omega, lam, m_value):
    s_val = r_value ** 2 + a_value ** 2
    delta = r_value ** 2 - 2.0 * r_value + a_value ** 2
    big_k = s_val * omega - a_value * m_value
    p_coef = (2.0 * r_value * delta / s_val ** 2
              + 2.0 * spin_weight * (r_value - 1.0) / s_val)
    dp_dr = ((2.0 * delta + 4.0 * r_value * (r_value - 1.0)) / s_val ** 2
             - 8.0 * r_value ** 2 * delta / s_val ** 3
             + 2.0 * spin_weight
             * (a_value ** 2 + 2.0 * r_value - r_value ** 2) / s_val ** 2)
    q_coef = ((big_k ** 2
               - 2j * spin_weight * (r_value - 1.0) * big_k) / s_val ** 2
              + delta * (4j * spin_weight * omega * r_value - lam)
              / s_val ** 2)
    return q_coef - p_coef ** 2 / 4.0 - delta / (2.0 * s_val) * dp_dr


def horizon_series(a_value, spin_weight, m_value, omega, lam, n_terms=12):
    r_plus = 1.0 + np.sqrt(1.0 - a_value ** 2)
    r_minus = 1.0 - np.sqrt(1.0 - a_value ** 2)
    gap = r_plus - r_minus
    r_ser = np.zeros(n_terms + 1, dtype=complex)
    r_ser[0] = r_plus
    r_ser[1] = 1.0
    delta_ser = np.zeros(n_terms + 1, dtype=complex)
    delta_ser[1] = 1.0
    s_ser = series_mul(r_ser, r_ser, n_terms)
    s_ser[0] += a_value ** 2
    d_ser = series_mul(r_ser, r_ser, n_terms)
    d_ser[0] += a_value ** 2
    d_ser = series_add(d_ser, -2.0 * r_ser, n_terms)
    k_ser = omega * s_ser
    k_ser[0] -= a_value * m_value
    s_inv = series_inv(s_ser, n_terms)
    s_inv2 = series_mul(s_inv, s_inv, n_terms)
    r_minus_one = series_add(r_ser, series_const(-1.0, n_terms), n_terms)
    p_ser = series_add(
        2.0 * series_mul(series_mul(r_ser, d_ser, n_terms), s_inv2, n_terms),
        2.0 * spin_weight * series_mul(r_minus_one, s_inv, n_terms),
        n_terms)
    dp_ser = np.zeros(n_terms + 1, dtype=complex)
    for k in range(n_terms):
        dp_ser[k] = (k + 1) * p_ser[k + 1]
    q_ser = series_add(
        series_mul(
            series_add(series_mul(k_ser, k_ser, n_terms),
                       -2j * spin_weight
                       * series_mul(r_minus_one, k_ser, n_terms),
                       n_terms),
            s_inv2, n_terms),
        series_mul(
            series_mul(d_ser,
                       series_add(4j * spin_weight * omega * r_ser,
                                  series_const(-lam, n_terms), n_terms),
                       n_terms),
            s_inv2, n_terms),
        n_terms)
    qy_ser = series_add(
        series_add(q_ser,
                   -0.25 * series_mul(p_ser, p_ser, n_terms), n_terms),
        -0.5 * series_mul(series_mul(d_ser, s_inv, n_terms),
                          dp_ser, n_terms),
        n_terms)
    d_over_s = series_div(
        series_mul(delta_ser,
                   series_add(delta_ser,
                              series_const(gap, n_terms), n_terms),
                   n_terms),
        s_ser, n_terms)
    d_deriv = np.zeros(n_terms + 1, dtype=complex)
    for k in range(n_terms):
        d_deriv[k] = (k + 1) * d_over_s[k + 1]
    dd_prod = series_mul(d_over_s, d_deriv, n_terms)
    d_squared = series_mul(d_over_s, d_over_s, n_terms)
    s_plus = r_plus ** 2 + a_value ** 2
    c_coef = gap / s_plus
    k_horizon = omega - m_value * a_value / (2.0 * r_plus)
    mu = -1j * k_horizon - spin_weight * (r_plus - 1.0) / s_plus
    coeffs = np.zeros(n_terms + 1, dtype=complex)
    coeffs[0] = 1.0
    for n_value in range(1, n_terms + 1):
        f_prime = np.zeros(n_terms + 1, dtype=complex)
        f_second = np.zeros(n_terms + 1, dtype=complex)
        for k in range(n_terms):
            f_prime[k] = (k + 1) * coeffs[k + 1]
        for k in range(n_terms - 1):
            f_second[k] = (k + 2) * (k + 1) * coeffs[k + 2]
        residual = (mu * mu * coeffs
                    + 2.0 * mu * series_mul(d_over_s, f_prime, n_terms)
                    + series_mul(dd_prod, f_prime, n_terms)
                    + series_mul(d_squared, f_second, n_terms)
                    + series_mul(qy_ser, coeffs, n_terms))
        diag = n_value * c_coef * (2.0 * mu + c_coef * n_value)
        coeffs[n_value] = -residual[n_value] / diag
    return coeffs, mu, r_plus


def infinity_series(a_value, spin_weight, m_value, omega, lam, sign,
                    n_terms=14):
    t_ser = np.zeros(n_terms + 1, dtype=complex)
    t_ser[1] = 1.0
    one = series_const(1.0, n_terms)
    t_squared = series_mul(t_ser, t_ser, n_terms)
    denom = series_add(one, a_value ** 2 * t_squared, n_terms)
    denom_inv = series_inv(denom, n_terms)
    denom_inv2 = series_mul(denom_inv, denom_inv, n_terms)
    delta_num = series_add(
        series_add(one, -2.0 * t_ser, n_terms),
        a_value ** 2 * t_squared, n_terms)
    one_minus_t = series_add(one, -t_ser, n_terms)
    p_ser = series_add(
        2.0 * series_mul(series_mul(t_ser, delta_num, n_terms),
                         denom_inv2, n_terms),
        2.0 * spin_weight
        * series_mul(series_mul(t_ser, one_minus_t, n_terms),
                     denom_inv, n_terms),
        n_terms)
    dp_dt = np.zeros(n_terms + 1, dtype=complex)
    for k in range(n_terms):
        dp_dt[k] = (k + 1) * p_ser[k + 1]
    dp_dr = np.zeros(n_terms + 1, dtype=complex)
    dp_dr[2:] = -dp_dt[:n_terms - 1]
    k_over_s = series_mul(
        series_add(omega * one,
                   (a_value ** 2 * omega - a_value * m_value) * t_squared,
                   n_terms),
        denom_inv, n_terms)
    r_minus_one_over_s = series_mul(
        series_mul(t_ser, one_minus_t, n_terms), denom_inv, n_terms)
    q_ser = series_add(
        series_add(series_mul(k_over_s, k_over_s, n_terms),
                   -2j * spin_weight
                   * series_mul(r_minus_one_over_s, k_over_s, n_terms),
                   n_terms),
        series_mul(
            series_mul(series_mul(t_ser, delta_num, n_terms),
                       denom_inv2, n_terms),
            series_add(series_const(4j * spin_weight * omega, n_terms),
                       -lam * t_ser, n_terms),
            n_terms),
        n_terms)
    delta_over_s = series_mul(delta_num, denom_inv, n_terms)
    qy_ser = series_add(
        series_add(q_ser,
                   -0.25 * series_mul(p_ser, p_ser, n_terms), n_terms),
        -0.5 * series_mul(delta_over_s, dp_dr, n_terms),
        n_terms)
    q_value = sign * 1j * omega
    power = -sign * spin_weight
    u_ser = np.zeros(n_terms + 1, dtype=complex)
    u_ser[0] = q_value
    for n_value in range(1, n_terms + 1):
        du_dr = np.zeros(n_terms + 1, dtype=complex)
        for k in range(1, n_terms):
            du_dr[k + 1] = -k * u_ser[k]
        ux_ser = series_mul(delta_over_s, du_dr, n_terms)
        conv = 0.0j
        for j in range(1, n_value):
            conv += u_ser[j] * u_ser[n_value - j]
        u_ser[n_value] = -(conv + ux_ser[n_value]
                           + qy_ser[n_value]) / (2.0 * q_value)
    s_over_delta = series_inv(delta_over_s, n_terms)
    inner = series_mul(
        s_over_delta,
        series_add(u_ser, series_const(-q_value, n_terms), n_terms),
        n_terms)
    inner[1] -= power
    log_deriv = np.zeros(n_terms + 1, dtype=complex)
    for k in range(n_terms - 1):
        log_deriv[k] = -inner[k + 2]
    u_coeffs = np.zeros(n_terms + 1, dtype=complex)
    u_coeffs[0] = 1.0
    for n_value in range(1, n_terms + 1):
        total = 0.0j
        for j in range(n_value):
            total += log_deriv[j] * u_coeffs[n_value - 1 - j]
        u_coeffs[n_value] = total / n_value
    return u_coeffs, u_ser, q_value, power


def integrate_riccati(u_value, log_value, x_start, x_end, a_value,
                      spin_weight, omega, lam, m_value, h_step):
    n_steps = int(round(abs(x_end - x_start) / h_step))
    step = (x_end - x_start) / n_steps
    key = (a_value, x_start, x_end, h_step)
    if key not in _GRID_CACHE:
        xs = x_start + 0.5 * step * np.arange(2 * n_steps + 1)
        _GRID_CACHE[key] = r_of_x(xs, a_value)
    rs = _GRID_CACHE[key]
    qs = potential_q(rs, a_value, spin_weight, omega, lam, m_value).tolist()
    for i in range(n_steps):
        q0 = qs[2 * i]
        q_mid = qs[2 * i + 1]
        q1 = qs[2 * i + 2]
        k1u = -q0 - u_value * u_value
        k1l = u_value
        u2 = u_value + 0.5 * step * k1u
        k2u = -q_mid - u2 * u2
        k2l = u2
        u3 = u_value + 0.5 * step * k2u
        k3u = -q_mid - u3 * u3
        k3l = u3
        u4 = u_value + step * k3u
        k4u = -q1 - u4 * u4
        k4l = u4
        u_value += step / 6.0 * (k1u + 2.0 * k2u + 2.0 * k3u + k4u)
        log_value += step / 6.0 * (k1l + 2.0 * k2l + 2.0 * k3l + k4l)
    return u_value, log_value


def amplitudes(spin_weight, l_value, a_value, omega, h_step=0.005,
               x_out=45.0, delta_start=0.02, x_match=0.0):
    m_value = l_value
    big_a = spheroidal_a(spin_weight, l_value, m_value, a_value * omega)
    lam = big_a + a_value ** 2 * omega ** 2 - 2.0 * a_value * m_value * omega
    coeffs, mu, r_plus = horizon_series(a_value, spin_weight, m_value,
                                        omega, lam)
    r_start = r_plus + delta_start
    x_start = float(tortoise(r_start, a_value))
    f_value = 0.0j
    f_prime = 0.0j
    for n_value in range(len(coeffs)):
        f_value += coeffs[n_value] * delta_start ** n_value
        if n_value >= 1:
            f_prime += (n_value * coeffs[n_value]
                        * delta_start ** (n_value - 1))
    s_start = r_start ** 2 + a_value ** 2
    delta_start_val = r_start ** 2 - 2.0 * r_start + a_value ** 2
    u_horizon = mu + delta_start_val / s_start * f_prime / f_value
    log_horizon = mu * x_start + np.log(f_value)
    u_horizon, log_horizon = integrate_riccati(
        u_horizon, log_horizon, x_start, x_match, a_value,
        spin_weight, omega, lam, m_value, h_step)
    r_out = float(r_of_x(np.array([x_out]), a_value)[0])
    t_out = 1.0 / r_out
    basis = {}
    for name, sign in (("in", -1.0), ("out", 1.0)):
        u_coeffs, u_ser, q_value, power = infinity_series(
            a_value, spin_weight, m_value, omega, lam, sign)
        u_value = 0.0j
        log_deriv_value = 0.0j
        for n_value in range(len(u_coeffs)):
            u_value += u_coeffs[n_value] * t_out ** n_value
            log_deriv_value += u_ser[n_value] * t_out ** n_value
        log_basis = (power * np.log(r_out) + q_value * x_out
                     + np.log(u_value))
        basis[name] = integrate_riccati(
            log_deriv_value, log_basis, x_out, x_match, a_value,
            spin_weight, omega, lam, m_value, h_step)
    a_in = (np.exp(log_horizon + basis["out"][1])
            * (basis["out"][0] - u_horizon) / (2j * omega))
    a_out = (-np.exp(log_horizon + basis["in"][1])
             * (basis["in"][0] - u_horizon) / (2j * omega))
    return a_in, a_out, big_a, lam


def excitation_factor(mode, a_value, omega=None, **kwargs):
    spin_weight, l_value, table = MODES[mode]
    if omega is None:
        omega = table[a_value]
    a_in, a_out, big_a, lam = amplitudes(spin_weight, l_value, a_value,
                                         omega, **kwargs)
    derivatives = []
    for d_omega in (1e-3, 5e-4):
        a_plus, _, _, _ = amplitudes(spin_weight, l_value, a_value,
                                     omega + d_omega, **kwargs)
        a_minus, _, _, _ = amplitudes(spin_weight, l_value, a_value,
                                      omega - d_omega, **kwargs)
        derivatives.append((a_plus - a_minus) / (2.0 * d_omega))
    d_a_in = (4.0 * derivatives[1] - derivatives[0]) / 3.0
    factor_teukolsky = a_out / (2.0 * omega * d_a_in)
    c0_value = None
    factor = factor_teukolsky
    if spin_weight == -2:
        c0_value = (lam * (lam + 2.0) - 12j * omega
                    - 12.0 * a_value * omega * (a_value * omega - l_value))
        factor = factor_teukolsky * c0_value / (16.0 * omega ** 4)
    return {
        "mode": mode,
        "spin_weight": spin_weight,
        "l": l_value,
        "m": l_value,
        "spin": a_value,
        "omega": omega,
        "big_a": big_a,
        "lambda": lam,
        "a_in": a_in,
        "a_out": a_out,
        "d_a_in_d_omega": d_a_in,
        "factor_teukolsky": factor_teukolsky,
        "c0": c0_value,
        "factor": factor,
    }


def excitation_table():
    rows = []
    for mode in MODES:
        for a_value in SPINS:
            rows.append(excitation_factor(mode, a_value))
    return rows
