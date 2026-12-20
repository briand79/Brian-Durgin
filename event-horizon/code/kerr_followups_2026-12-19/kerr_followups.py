import cmath
import math

import numpy as np

SPINS_OVERTONE = (0.0, 0.3, 0.6, 0.9, 0.99)
SPINS_GREYBODY = (0.0, 0.6, 0.9, 0.99)
SPINS_SPHEROIDAL = (0.0, 0.3, 0.6, 0.9, 0.99)
GREYBODY_OMEGAS = np.array([0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 1.0])
GREYBODY_MODES = ((-1, 1), (-2, 2))

EM_FREQUENCIES = {
    0.0: (0.2482632642 - 0.0924877180j,
          0.2145154196 - 0.2936676455j,
          0.1747735676 - 0.5251875994j),
    0.3: (0.2718851496 - 0.0905352487j,
          0.2450251791 - 0.2838982344j,
          0.2112716312 - 0.5012161261j),
    0.6: (0.3085453970 - 0.0853322567j,
          0.2908188543 - 0.2636266183j,
          0.2665575910 - 0.4577568044j),
    0.9: (0.3875811159 - 0.0656248032j,
          0.3809011494 - 0.1978185132j,
          0.3705959472 - 0.3324773960j),
    0.99: (0.4633987711 - 0.0312924130j,
           0.4602335879 - 0.0914305616j,
           0.4550987330 - 0.2081015153j),
}

GRAV_FREQUENCIES = {
    0.0: (0.3736716844 - 0.0889623157j,
          0.3467109969 - 0.2739148753j,
          0.3010534546 - 0.4782769832j),
    0.3: (0.4195266818 - 0.0877292719j,
          0.3983903260 - 0.2680485704j,
          0.3619272335 - 0.4612596899j),
    0.6: (0.4940447818 - 0.0837652022j,
          0.4798066652 - 0.2538468645j,
          0.4541790892 - 0.4303152015j),
    0.9: (0.6716142721 - 0.0648692359j,
          0.6676575508 - 0.1952520671j,
          0.6598266820 - 0.3275183754j),
    0.99: (0.8708926587 - 0.0293904242j,
           0.8706451641 - 0.0881753833j,
           0.8701676747 - 0.1469655675j),
}

FREQUENCIES = {(-1, 1): EM_FREQUENCIES, (-2, 2): GRAV_FREQUENCIES}

EM_RW_A0 = {
    1: 0.0117682658 + 0.1809397582j,
    2: 0.0815709015 - 0.0721073074j,
}

GRAV_RW_A0 = {
    1: 0.04768222 - 0.22375417j,
    2: -0.19028776 + 0.01574521j,
}

RW_GREYBODY_EM = np.array([6.8023985e-05, 0.0019758463, 0.12997392,
                           0.82585803, 0.99098259, 0.99953807,
                           0.99999856, 1.0])
RW_GREYBODY_GRAV = np.array([2.6874124e-08, 3.0552266e-06, 0.00086759366,
                             0.054790582, 0.68982136, 0.98451545,
                             0.99996846, 1.0])

FUNDAMENTAL_SEEDS = {
    (0, 1): 0.2929361333 - 0.0976599889j,
    (0, 2): 0.4836438722 - 0.0967587760j,
    (0, 3): 0.6753662325 - 0.0964996277j,
    (0, 4): 0.8674156417 - 0.0963916923j,
    (-1, 1): 0.2482632642 - 0.0924877180j,
    (-1, 2): 0.4575959851 - 0.0950040552j,
    (-1, 3): 0.6568986705 - 0.0956162179j,
    (-1, 4): 0.8530951930 - 0.0958599348j,
    (-2, 2): 0.3736716844 - 0.0889623157j,
    (-2, 3): 0.5994432884 - 0.0927030479j,
    (-2, 4): 0.8091783775 - 0.0941639610j,
}

SPHEROIDAL_FAMILIES = ((0, 1), (0, 2), (0, 3), (0, 4),
                       (-1, 1), (-1, 2), (-1, 3), (-1, 4),
                       (-2, 2), (-2, 3), (-2, 4))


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


def leaver_coefficients(s, a, m, w, big_a, depth):
    ah = a / 2
    wh = 2 * w
    b = np.sqrt(1 - a * a)
    q = 0.5 * wh - ah * m
    c0 = 1 - s - 1j * wh - 2j * q / b
    c1 = -4 + 2j * wh * (2 + b) + 4j * q / b
    c2 = s + 3 - 3j * wh - 2j * q / b
    c3 = (wh * wh * (4 + 2 * b - ah * ah) - 2 * ah * m * wh - s - 1
          + (2 + b) * 1j * wh - big_a + (4 * wh + 2j) * q / b)
    c4 = (s + 1 - 2 * wh * wh - (2 * s + 3) * 1j * wh
          - (4 * wh + 2j) * q / b)
    n = np.arange(depth + 1, dtype=float)
    alpha = n * n + (c0 + 1) * n + c0
    beta = -2 * n * n + (c1 + 2) * n + c3
    gamma = n * n + (c2 - 3) * n + c4 - c2 + 2
    return alpha, beta, gamma


def inverted_fraction(s, a, m, w, big_a, n_over, depth=3000):
    alpha, beta, gamma = leaver_coefficients(s, a, m, w, big_a, depth)
    tail = 0j
    for k in range(depth, n_over, -1):
        tail = alpha[k - 1] * gamma[k] / (beta[k] - tail)
    if n_over == 0:
        return beta[0] - tail
    down = -alpha[0] * gamma[1] / beta[0]
    for k in range(2, n_over + 1):
        down = -alpha[k - 1] * gamma[k] / (beta[k - 1] + down)
    return beta[n_over] - tail + down


def find_qnm(s, a, w_guess, l, m, n_over, depth=3000):
    w = w_guess
    a_prev = l * (l + 1) - s * (s + 1) + 0j
    for _ in range(80):
        big_a = spheroidal_a(s, l, m, a * w, target=a_prev)
        a_prev = big_a
        f = inverted_fraction(s, a, m, w, big_a, n_over, depth)
        w2 = w + 1e-6 - 1e-6j
        big_a2 = spheroidal_a(s, l, m, a * w2, target=a_prev)
        f2 = inverted_fraction(s, a, m, w2, big_a2, n_over, depth)
        dw = -f * (w2 - w) / (f2 - f)
        w = w + dw
        if abs(dw) < 1e-13:
            break
    big_a = spheroidal_a(s, l, m, a * w, target=a_prev)
    resid = abs(inverted_fraction(s, a, m, w, big_a, n_over, depth))
    return w, big_a, resid


def leaver_residual(s, l, a, w, n_over):
    big_a = spheroidal_a(s, l, l, a * w)
    return abs(inverted_fraction(s, a, l, w, big_a, n_over, depth=2000))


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


def tortoise_kerr(r_value, a_value):
    r_plus = 1.0 + math.sqrt(1.0 - a_value * a_value)
    r_minus = 1.0 - math.sqrt(1.0 - a_value * a_value)
    if a_value == 0.0:
        return r_value + 2.0 * math.log(r_value / 2.0 - 1.0)
    return (r_value
            + (2.0 * r_plus / (r_plus - r_minus))
            * math.log((r_value - r_plus) / 2.0)
            - (2.0 * r_minus / (r_plus - r_minus))
            * math.log((r_value - r_minus) / 2.0))


def r_of_x_scalar(x, a):
    r_plus = 1.0 + math.sqrt(1.0 - a * a)
    if x < 0.0:
        r = r_plus + 0.5
    else:
        r = max(r_plus + 0.1, x - 2.0 * math.log(max(1.1, x / 2.0)))
    for _ in range(80):
        step = (tortoise_kerr(r, a) - x) / ((r * r + a * a)
                                            / (r * r - 2.0 * r + a * a))
        r -= step
        if abs(step) < 1e-14:
            break
    return r


def lam_of(s, l, m, a, w):
    big_a = spheroidal_a(s, l, m, a * w)
    return big_a, big_a + a * a * w * w - 2.0 * a * m * w


def contour_overtone_factor(s, l, spin, n_over, h=0.004, half_width=5.0,
                            tail_scale=1.0, theta_deg=None):
    m = l
    a = spin
    w = FREQUENCIES[(s, l)][spin][n_over]
    big_a, lam = lam_of(s, l, m, a, w)
    r_plus = 1.0 + math.sqrt(1.0 - a * a)
    b_sqrt = math.sqrt(1.0 - a * a)
    k_horizon = w - m * a / (2.0 * r_plus)
    mu = -1j * k_horizon - s * b_sqrt / (2.0 * r_plus)
    k_eff = k_horizon - 1j * s * b_sqrt / (2.0 * r_plus)
    phi_w = math.degrees(math.atan2(-w.imag, w.real))
    phi_k = math.degrees(math.atan2(-k_eff.imag, k_eff.real))
    if theta_deg is None:
        theta_deg = min(87.0, max(58.0, max(phi_w, phi_k) + 22.0))
    theta = math.radians(theta_deg)
    rate_left = abs(k_eff) * math.sin(theta - math.radians(phi_k))
    rate_right = abs(w) * math.sin(theta - math.radians(phi_w))
    tail_left = tail_scale * 13.0 / rate_left
    tail_right = tail_scale * 13.0 / rate_right
    eith = cmath.exp(1j * theta)
    dg = h / 4.0
    n_half = int(round(half_width / dg))
    n_half += n_half % 2
    dg = half_width / n_half
    n_left = 8 * int(round(tail_left / (8.0 * dg)))
    n_right = 8 * int(round(tail_right / (8.0 * dg)))
    tail_left = n_left * dg
    tail_right = n_right * dg
    n_tot = n_left + 2 * n_half + n_right
    center = n_left + n_half
    rs = [0j] * (n_tot + 1)
    rs[center] = complex(r_of_x_scalar(0.0, a))
    for direction, count in ((1, n_half + n_right), (-1, n_left + n_half)):
        r = rs[center]
        for i in range(count):
            idx = center + direction * i
            s_pos = -(half_width + tail_left) + dg * idx
            step = direction * dg
            mm = eith if abs(s_pos + step / 2.0) > half_width else 1.0 + 0j

            def deriv(rr, mm=mm):
                return mm * (rr * rr - 2.0 * rr + a * a) / (rr * rr + a * a)

            k1 = deriv(r)
            k2 = deriv(r + step / 2.0 * k1)
            k3 = deriv(r + step / 2.0 * k2)
            k4 = deriv(r + step * k3)
            r = r + step / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            rs[idx + direction] = r
    rs_arr = np.array(rs)
    q_vals = potential_q(rs_arr, a, s, w, lam, m)
    d_q = 1e-4
    _, lam_plus = lam_of(s, l, m, a, w + d_q)
    _, lam_minus = lam_of(s, l, m, a, w - d_q)
    q_plus = potential_q(rs_arr, a, s, w + d_q, lam_plus, m)
    q_minus = potential_q(rs_arr, a, s, w - d_q, lam_minus, m)
    qw_vals = (q_plus - q_minus) / (2.0 * d_q)
    q_list = q_vals.tolist()
    qw_list = qw_vals.tolist()

    def rk4(p, v, i0, stride, mm):
        step = 4.0 * dg * stride

        def deriv(pp, vv, ii):
            return mm * vv, mm * (-q_list[ii] * pp)

        k1p, k1v = deriv(p, v, i0)
        k2p, k2v = deriv(p + step / 2.0 * k1p, v + step / 2.0 * k1v,
                         i0 + 2 * stride)
        k3p, k3v = deriv(p + step / 2.0 * k2p, v + step / 2.0 * k2v,
                         i0 + 2 * stride)
        k4p, k4v = deriv(p + step * k3p, v + step * k3v, i0 + 4 * stride)
        p_new = p + step / 6.0 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
        v_new = v + step / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        return p_new, v_new

    def run(stride):
        step = 4.0 * dg * stride
        x_start = -half_width - eith * tail_left
        p = cmath.exp(mu * x_start)
        v = mu * p
        integral = 0j
        p_at = None
        v_at = None
        for i in range(n_tot // (4 * stride)):
            i0 = 4 * stride * i
            s_pos = -(half_width + tail_left) + dg * i0
            mm = eith if abs(s_pos + step / 2.0) > half_width else 1.0 + 0j
            p_half, _ = half_step(p, v, i0, stride, mm)
            p_new, v_new = rk4(p, v, i0, stride, mm)
            integral += step / 6.0 * mm * (
                qw_list[i0] * p * p
                + 4.0 * qw_list[i0 + 2 * stride] * p_half * p_half
                + qw_list[i0 + 4 * stride] * p_new * p_new)
            p, v = p_new, v_new
            if abs(s_pos + step - half_width) < 1e-9:
                p_at, v_at = p, v
        return p_at, v_at, integral, p

    def half_step(p, v, i0, stride, mm):
        step = 2.0 * dg * stride

        def deriv(pp, vv, ii):
            return mm * vv, mm * (-q_list[ii] * pp)

        k1p, k1v = deriv(p, v, i0)
        k2p, k2v = deriv(p + step / 2.0 * k1p, v + step / 2.0 * k1v,
                         i0 + stride)
        k3p, k3v = deriv(p + step / 2.0 * k2p, v + step / 2.0 * k2v,
                         i0 + stride)
        k4p, k4v = deriv(p + step * k3p, v + step * k3v, i0 + 2 * stride)
        return (p + step / 6.0 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p),
                v + step / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v))

    coarse = run(2)
    fine = run(1)
    rich = [(16.0 * fine[i] - coarse[i]) / 15.0 for i in range(4)]
    p_at, v_at, integral, p_end = rich
    x_out = 32.0
    n_out = int(round((x_out - half_width) / h))
    h_out = (x_out - half_width) / n_out
    xs_out = [half_width + h_out * i / 2.0 for i in range(2 * n_out + 1)]
    rr_out = np.array([complex(r_of_x_scalar(x, a)) for x in xs_out])
    q_out_vals = potential_q(rr_out, a, s, w, lam, m).tolist()

    def run_out(stride):
        p, v = p_at, v_at
        step = h_out * stride
        for i in range(n_out // stride):
            i0 = 2 * stride * i
            im = i0 + stride
            i1 = i0 + 2 * stride

            def deriv(pp, vv, idx):
                return vv, -q_out_vals[idx] * pp

            k1p, k1v = deriv(p, v, i0)
            k2p, k2v = deriv(p + step / 2.0 * k1p, v + step / 2.0 * k1v, im)
            k3p, k3v = deriv(p + step / 2.0 * k2p, v + step / 2.0 * k2v, im)
            k4p, k4v = deriv(p + step * k3p, v + step * k3v, i1)
            p = p + step / 6.0 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            v = v + step / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        return p

    p_out = (16.0 * run_out(1) - run_out(2)) / 15.0
    r_out = r_of_x_scalar(x_out, a)
    u_coeffs, _, _, power = infinity_series(a, s, m, w, lam, 1.0)
    u_val = sum(u_coeffs[kk] * r_out ** (-kk) for kk in range(len(u_coeffs)))
    a_out = p_out / (r_out ** power * cmath.exp(1j * w * x_out) * u_val)
    factor_teukolsky = 1j * a_out * a_out / integral
    if s == -2:
        conversion = (lam * (lam + 2.0) - 12j * w
                      - 12.0 * a * w * (a * w - m))
        factor = factor_teukolsky * conversion / (16.0 * w ** 4)
    elif s == -1:
        disc = cmath.sqrt(lam * lam + 4.0 * m * a * w - 4.0 * a * a * w * w)
        if abs(disc - lam) > abs(disc + lam):
            disc = -disc
        conversion = disc
        factor = factor_teukolsky * conversion / (4.0 * w * w)
    else:
        conversion = 1.0 + 0j
        factor = factor_teukolsky
    return {
        "spin_weight": s,
        "l": l,
        "m": m,
        "spin": spin,
        "n": n_over,
        "omega": w,
        "big_a": big_a,
        "lam": lam,
        "a_out": a_out,
        "p_end": p_end,
        "theta_deg": theta_deg,
        "conversion": conversion,
        "factor_teukolsky": factor_teukolsky,
        "factor": factor,
    }


_OVERTONE_CACHE = {}


def overtone_table():
    if "rows" not in _OVERTONE_CACHE:
        rows = []
        for s, l in ((-1, 1), (-2, 2)):
            for spin in SPINS_OVERTONE:
                for n_over in (1, 2):
                    rows.append(contour_overtone_factor(s, l, spin, n_over))
        _OVERTONE_CACHE["rows"] = rows
    return _OVERTONE_CACHE["rows"]


def gb_tortoise(r, a):
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    r_minus = 1.0 - np.sqrt(1.0 - a * a)
    if a == 0.0:
        return r + 2.0 * np.log(np.maximum(r / 2.0 - 1.0, 1e-300))
    return (r + (2.0 * r_plus / (r_plus - r_minus))
            * np.log(np.maximum((r - r_plus) / 2.0, 1e-300))
            - (2.0 * r_minus / (r_plus - r_minus))
            * np.log((r - r_minus) / 2.0))


def gb_radius_from_tortoise(xs, a):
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
            step = (gb_tortoise(rr, a) - xx) / ((rr * rr + a * a) / delta)
            rr = rr - step
            if np.max(np.abs(step)) < 1e-13:
                break
        r[~neg] = rr
    return r


def gb_series_multiply(left, right, n):
    out = np.zeros((left.shape[0], n + 1), dtype=complex)
    for k in range(n + 1):
        total = np.zeros(left.shape[0], dtype=complex)
        for i in range(k + 1):
            if i < left.shape[1] and k - i < right.shape[1]:
                total = total + left[:, i] * right[:, k - i]
        out[:, k] = total
    return out


def gb_series_inverse(series, n):
    out = np.zeros((series.shape[0], n + 1), dtype=complex)
    out[:, 0] = 1.0 / series[:, 0]
    for k in range(1, n + 1):
        total = np.zeros(series.shape[0], dtype=complex)
        for i in range(1, k + 1):
            if i < series.shape[1]:
                total = total + series[:, i] * out[:, k - i]
        out[:, k] = -total / series[:, 0]
    return out


def gb_series_residual(b, s, a, m, omegas, lams, q_values, power):
    n = b.shape[1] + 3
    count = len(omegas)
    u_series = np.zeros((count, n + 1), dtype=complex)
    u_series[:, 0] = 1.0
    u_series[:, 1:b.shape[1] + 1] = b
    u_prime = np.zeros((count, n + 1), dtype=complex)
    for i in range(1, b.shape[1] + 1):
        u_prime[:, i - 1] = i * b[:, i - 1]
    ratio = gb_series_multiply(u_prime, gb_series_inverse(u_series, n), n)
    u_log = np.zeros((count, n + 1), dtype=complex)
    u_log[:, 2:] = -ratio[:, :n - 1]
    delta_poly = np.tile(np.array([1.0, -2.0, a * a], dtype=complex), (count, 1))
    s_poly = np.tile(np.array([1.0, 0.0, a * a], dtype=complex), (count, 1))
    s_over_delta = gb_series_multiply(s_poly, gb_series_inverse(delta_poly, n), n)
    log_deriv = q_values[:, None] * s_over_delta + u_log
    log_deriv[:, 1] += power
    log_deriv_r = np.zeros((count, n + 1), dtype=complex)
    for i in range(1, n):
        log_deriv_r[:, i + 1] = -i * log_deriv[:, i]
    total = gb_series_multiply(
        gb_series_multiply(delta_poly, delta_poly, n),
        log_deriv_r + gb_series_multiply(log_deriv, log_deriv, n), n)
    one_minus = np.tile(np.array([1.0, -1.0], dtype=complex), (count, 1))
    term = gb_series_multiply(
        gb_series_multiply(one_minus, delta_poly, n), log_deriv, n)
    shifted = np.zeros((count, n + 1), dtype=complex)
    shifted[:, 1:] = 2.0 * (1.0 - s) * term[:, :n]
    total = total + shifted
    k_poly = np.zeros((count, 3), dtype=complex)
    k_poly[:, 0] = omegas
    k_poly[:, 2] = a * a * omegas - a * m
    total = total + gb_series_multiply(k_poly, k_poly, n)
    term = gb_series_multiply(one_minus, k_poly, n)
    shifted = np.zeros((count, n + 1), dtype=complex)
    shifted[:, 1:] = -2j * s * term[:, :n]
    total = total + shifted
    last_poly = np.zeros((count, 2), dtype=complex)
    last_poly[:, 0] = 4j * s * omegas
    last_poly[:, 1] = -(lams + 2.0 * s)
    term = gb_series_multiply(delta_poly, last_poly, n)
    shifted = np.zeros((count, n + 1), dtype=complex)
    shifted[:, 1:] = term[:, :n]
    total = total + shifted
    return total[:, 2:2 + b.shape[1]]


def gb_series_coefficients(s, a, m, omegas, lams, q_values, power, n_terms=10):
    b = np.zeros((len(omegas), n_terms), dtype=complex)
    for j in range(1, n_terms + 1):
        for _ in range(4):
            residual = gb_series_residual(
                b, s, a, m, omegas, lams, q_values, power)
            delta = residual[:, j - 1] / (-2.0 * j * q_values)
            b[:, j - 1] -= delta
            if np.max(np.abs(delta)) < 1e-13:
                break
    return b


def gb_radial_coefficients(rs, s, a, m, omegas, lams):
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


def gb_integrate_segments(y, segments, s, a, m, omegas, lams, step_scale=1.0):
    y = np.array(y, dtype=complex)
    for x0, x1, h_abs in segments:
        h_abs = h_abs * step_scale
        n_steps = max(1, int(round(abs(x1 - x0) / h_abs)))
        h = (x1 - x0) / n_steps
        xs = x0 + 0.5 * h * np.arange(2 * n_steps + 1)
        rs = gb_radius_from_tortoise(xs, a)
        p_coef, q_coef = gb_radial_coefficients(rs, s, a, m, omegas, lams)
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


def gb_amplitudes(s, l, a, omegas, step_scale=1.0, x_out=160.0,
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
    y_horizon = gb_integrate_segments(
        np.array([phase, -1j * k_horizon * phase]),
        [(x_start, -10.0, 0.04), (-10.0, x_match, 0.02)],
        s, a, m, omegas, lams, step_scale=step_scale)
    r_out = float(gb_radius_from_tortoise(np.array([x_out]), a)[0])
    f_out = (r_out ** 2 - 2.0 * r_out + a * a) / (r_out ** 2 + a * a)
    basis = {}
    for name, sign, power in (("in", -1.0, 2.0 * s - 1.0), ("out", 1.0, -1.0)):
        q_values = sign * 1j * omegas
        coeffs = gb_series_coefficients(
            s, a, m, omegas, lams, q_values, power, n_terms=n_terms)
        powers = np.arange(1, coeffs.shape[1] + 1, dtype=float)
        u_values = 1.0 + np.sum(coeffs / r_out ** powers[None, :], axis=1)
        u_prime_values = np.sum(
            -powers[None, :] * coeffs / r_out ** (powers[None, :] + 1.0), axis=1)
        y_val = r_out ** power * np.exp(q_values * x_out) * u_values
        y_deriv = y_val * (q_values + f_out * (power / r_out
                                               + u_prime_values / u_values))
        basis[name] = gb_integrate_segments(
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


def gb_flux_factors(s, l, a, omegas, lams, k_horizon):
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
    result = gb_amplitudes(s, l, a, omegas, **kwargs)
    alpha, beta_sq, reflection_factor = gb_flux_factors(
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


_GREYBODY_CACHE = {}


def greybody_table():
    if "rows" not in _GREYBODY_CACHE:
        _GREYBODY_CACHE["rows"] = [
            greybody_mode(s, l, a, GREYBODY_OMEGAS)
            for s, l in GREYBODY_MODES for a in SPINS_GREYBODY
        ]
    return _GREYBODY_CACHE["rows"]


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


_PEAK_CACHE = {}


def peak_table():
    if "rows" not in _PEAK_CACHE:
        rows = []
        for s, l in GREYBODY_MODES:
            for a in SPINS_GREYBODY[1:]:
                peak = superradiant_peak(s, l, a)
                peak["s"] = s
                peak["l"] = l
                peak["spin"] = a
                rows.append(peak)
        _PEAK_CACHE["rows"] = rows
    return _PEAK_CACHE["rows"]


def solve_fundamental_family(s, l, spins=SPINS_SPHEROIDAL):
    out = {}
    w = FUNDAMENTAL_SEEDS[(s, l)]
    a_prev = 0.0
    for a in spins:
        while a_prev < a - 1e-12:
            step = 0.01 if a_prev < 0.99 else 0.0005
            a_step = min(a, a_prev + step)
            w_new, _, _ = find_qnm(s, a_step, w, l, l, 0, depth=800)
            if abs(w_new - w) > 0.03 and a_step - a_prev > 0.0002:
                a_step = a_prev + (a_step - a_prev) / 2
                w_new, _, _ = find_qnm(s, a_step, w, l, l, 0, depth=800)
            w, a_prev = w_new, a_step
        w, big_a, resid = find_qnm(s, a, w, l, l, 0, depth=2000)
        out[a] = (w, big_a, resid)
        a_prev = a
    return out


_SPHEROIDAL_CACHE = {}


def spheroidal_table():
    if "rows" not in _SPHEROIDAL_CACHE:
        rows = []
        for s, l in SPHEROIDAL_FAMILIES:
            family = solve_fundamental_family(s, l)
            for a in SPINS_SPHEROIDAL:
                w, big_a, resid = family[a]
                a30 = spheroidal_a(s, l, l, a * w, target=big_a, n_basis=30)
                a50 = spheroidal_a(s, l, l, a * w, target=big_a, n_basis=50)
                drift = max(abs(a30 - big_a), abs(a50 - big_a))
                rows.append({
                    "s": s,
                    "l": l,
                    "m": l,
                    "spin": a,
                    "omega": w,
                    "big_a": big_a,
                    "big_a_30": a30,
                    "big_a_50": a50,
                    "drift": drift,
                    "resid": resid,
                })
        _SPHEROIDAL_CACHE["rows"] = rows
    return _SPHEROIDAL_CACHE["rows"]
