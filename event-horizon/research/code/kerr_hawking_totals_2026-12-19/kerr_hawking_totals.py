import os
import sys

import numpy as np

def trapezoid(y, x=None, dx=1.0):
    integrate = getattr(np, "trapezoid", None)
    if integrate is None:
        integrate = np.trapz
    return integrate(y, x=x, dx=dx)


BASE = os.path.dirname(os.path.abspath(__file__))
for sibling in ("kerr_greybody_overtone_fit_2026-12-19",
                "excitation_greybody_2026-12-19",
                "kerr_hawking_em_grav_2026-12-19"):
    sys.path.insert(0, os.path.join(BASE, "..", sibling))

import excitation_greybody as eg
import kerr_greybody_overtone as kg

SPINS = (0.0, 0.3, 0.5, 0.7, 0.9, 0.99)
OMEGAS = np.concatenate([
    np.linspace(0.02, 0.30, 15),
    np.linspace(0.325, 0.80, 20),
    np.linspace(0.84, 1.60, 20),
])
OMEGAS_FINE = np.concatenate([
    np.linspace(0.015, 0.30, 29),
    np.linspace(0.3125, 0.80, 40),
    np.linspace(0.82, 1.80, 33),
])
GAMMA_ZERO_TOL = 64.0 * np.finfo(float).eps
FAMILIES = {
    "scalar": (0, 0, 4),
    "em": (-1, 1, 4),
    "grav": (-2, 2, 4),
}
SCALAR_RECORD_POWER = 7.4382e-5
EM_RECORD_POWER = 1.6819e-5
GRAV_RECORD_POWER = 1.9184e-6


def _zero_roundoff_gamma(gamma):
    gamma = np.asarray(gamma, dtype=float)
    return np.where(np.abs(gamma) <= GAMMA_ZERO_TOL, 0.0, gamma)


def horizon_terms(a):
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    temp = np.sqrt(1.0 - a * a) / (4.0 * np.pi * r_plus) if a < 1.0 else 0.0
    omega_h = a / (2.0 * r_plus) if a > 0.0 else 0.0
    return r_plus, temp, omega_h


def scalar_greybody_mode(l, m, a, omegas, x_start=-60.0, x_out=120.0,
                         h=0.025):
    omegas = np.atleast_1d(np.asarray(omegas, dtype=float))
    r_plus, _, omega_h = horizon_terms(a)
    r_minus = 1.0 - np.sqrt(1.0 - a * a)
    coef_plus = 2.0 * r_plus / (r_plus - r_minus) if a > 0.0 else 2.0
    coef_minus = 2.0 * r_minus / (r_plus - r_minus) if a > 0.0 else 0.0
    lams = np.array([
        eg.spheroidal_a_real(l, m, a * w) + a * a * w * w - 2.0 * a * m * w
        for w in omegas
    ])
    k_horizon = omegas - m * omega_h
    n_steps = int(round((x_out - x_start) / h))
    step_h = (x_out - x_start) / n_steps
    xs_half = x_start + 0.5 * step_h * np.arange(2 * n_steps + 1)
    rs = kg.radius_from_tortoise(xs_half, a)
    s_val = rs ** 2 + a * a
    delta = rs ** 2 - 2.0 * rs + a * a
    big_k = s_val[:, None] * omegas[None, :] - a * m
    p_coef = 2.0 * rs * delta / s_val ** 2
    q_coef = (big_k ** 2 - delta[:, None] * lams[None, :]) / s_val[:, None] ** 2
    r_val = np.exp(-1j * k_horizon * x_start)
    r_deriv = -1j * k_horizon * r_val
    for i in range(n_steps):
        p0 = p_coef[2 * i]
        q0 = q_coef[2 * i]
        p1 = p_coef[2 * i + 1]
        q1 = q_coef[2 * i + 1]
        p2 = p_coef[2 * i + 2]
        q2 = q_coef[2 * i + 2]
        k1r = r_deriv
        k1d = -p0 * r_deriv - q0 * r_val
        r2 = r_val + 0.5 * step_h * k1r
        d2 = r_deriv + 0.5 * step_h * k1d
        k2r = d2
        k2d = -p1 * d2 - q1 * r2
        r3 = r_val + 0.5 * step_h * k2r
        d3 = r_deriv + 0.5 * step_h * k2d
        k3r = d3
        k3d = -p1 * d3 - q1 * r3
        r4 = r_val + step_h * k3r
        d4 = r_deriv + step_h * k3d
        k4r = d4
        k4d = -p2 * d4 - q2 * r4
        r_val = r_val + step_h / 6.0 * (k1r + 2.0 * k2r + 2.0 * k3r + k4r)
        r_deriv = r_deriv + step_h / 6.0 * (k1d + 2.0 * k2d + 2.0 * k3d + k4d)
    r_out = float(rs[-1])
    basis = []
    for sign in (-1.0, 1.0):
        q = sign * 1j * omegas
        b2 = (-2.0 * a * m * omegas - lams) / (2.0 * q)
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
    gamma = _zero_roundoff_gamma(1.0 - np.abs(a_out / a_in) ** 2)
    return {"omega": omegas, "gamma": np.real(gamma),
            "lambda": lams, "k_horizon": k_horizon,
            "spin": a, "s": 0, "l": l, "m": m}


def teukolsky_amplitudes_m(s, l, m, a, omegas, step_scale=1.0, x_out=160.0,
                           n_terms=10, n_basis=32):
    omegas = np.atleast_1d(np.asarray(omegas, dtype=float))
    lams = np.array([
        (kg.spheroidal_a(s, l, m, a * w, n_basis=n_basis)
         + a * a * w * w - 2.0 * a * m * w).real
        for w in omegas
    ])
    r_plus = 1.0 + np.sqrt(1.0 - a * a)
    k_horizon = omegas - m * a / (2.0 * r_plus)
    x_start = -50.0
    x_match = 20.0
    phase = np.exp(-1j * k_horizon * x_start)
    y_horizon = kg.integrate_segments(
        np.array([phase, -1j * k_horizon * phase]),
        [(x_start, -10.0, 0.04), (-10.0, x_match, 0.02)],
        s, a, m, omegas, lams, step_scale=step_scale)
    r_out = float(kg.radius_from_tortoise(np.array([x_out]), a)[0])
    f_out = (r_out ** 2 - 2.0 * r_out + a * a) / (r_out ** 2 + a * a)
    basis = {}
    for name, sign, power in (("in", -1.0, 2.0 * s - 1.0),
                              ("out", 1.0, -1.0)):
        q_values = sign * 1j * omegas
        coeffs = kg.series_coefficients(
            s, a, m, omegas, lams, q_values, power, n_terms=n_terms)
        powers = np.arange(1, coeffs.shape[1] + 1, dtype=float)
        u_values = 1.0 + np.sum(coeffs / r_out ** powers[None, :], axis=1)
        u_prime_values = np.sum(
            -powers[None, :] * coeffs / r_out ** (powers[None, :] + 1.0),
            axis=1)
        y_val = r_out ** power * np.exp(q_values * x_out) * u_values
        y_deriv = y_val * (q_values + f_out * (power / r_out
                                               + u_prime_values / u_values))
        basis[name] = kg.integrate_segments(
            np.array([y_val, y_deriv]),
            [(x_out, 80.0, 0.08), (80.0, x_match, 0.02)],
            s, a, m, omegas, lams, step_scale=step_scale)
    determinant = (basis["in"][0] * basis["out"][1]
                   - basis["out"][0] * basis["in"][1])
    z_in = (y_horizon[0] * basis["out"][1]
            - basis["out"][0] * y_horizon[1]) / determinant
    z_out = (basis["in"][0] * y_horizon[1]
             - y_horizon[0] * basis["in"][1]) / determinant
    return {"omega": omegas, "lambda": lams, "k_horizon": k_horizon,
            "z_in": z_in, "z_out": z_out}


def teukolsky_flux_factors_m(s, l, m, a, omegas, lams, k_horizon):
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


def teukolsky_greybody_mode_m(s, l, m, a, omegas, **kwargs):
    result = teukolsky_amplitudes_m(s, l, m, a, omegas, **kwargs)
    alpha, beta_sq, reflection_factor = teukolsky_flux_factors_m(
        s, l, m, a, result["omega"], result["lambda"], result["k_horizon"])
    flux_ratio = alpha / np.abs(result["z_out"]) ** 2
    result["alpha"] = alpha
    result["beta_sq"] = beta_sq
    result["flux_ratio"] = flux_ratio
    result["gamma"] = _zero_roundoff_gamma(flux_ratio / (1.0 + flux_ratio))
    result["gamma_reflection"] = (
        1.0 - reflection_factor
        * np.abs(result["z_out"] / result["z_in"]) ** 2)
    result["spin"] = a
    result["s"] = s
    result["l"] = l
    result["m"] = m
    return result


def greybody_mode(s, l, m, a, omegas):
    if s == 0:
        return scalar_greybody_mode(l, m, a, omegas)
    return teukolsky_greybody_mode_m(s, l, m, a, omegas)


def mode_power(s, l, m, a, omegas=OMEGAS):
    result = greybody_mode(s, l, m, a, omegas)
    gamma = np.asarray(result["gamma"], dtype=float)
    if s != 0:
        gamma = np.clip(gamma, -2.0, 1.0)
    _, temp, omega_h = horizon_terms(a)
    if temp <= 0.0:
        return {"spin": a, "s": s, "l": l, "m": m, "power": 0.0}
    arg = (omegas - m * omega_h) / temp
    occupation = np.where(
        arg > 40.0, 0.0,
        1.0 / np.expm1(np.clip(arg, -40.0, 40.0)))
    spectrum = gamma * omegas * occupation / (2.0 * np.pi)
    return {"spin": a, "s": s, "l": l, "m": m,
            "power": float(trapezoid(spectrum, omegas)),
            "gamma_min": float(np.min(gamma)),
            "gamma_max": float(np.max(gamma))}


def family_total(family, a, omegas=OMEGAS, l_max=None):
    s, l_min, l_cap = FAMILIES[family]
    if l_max is None:
        l_max = l_cap
    modes = []
    by_l = {}
    for l in range(l_min, l_max + 1):
        subtotal = 0.0
        for m in range(-l, l + 1):
            row = mode_power(s, l, m, a, omegas)
            modes.append(row)
            subtotal += row["power"]
        by_l[l] = subtotal
    total = float(sum(by_l.values()))
    dominant = max(modes, key=lambda row: abs(row["power"]))
    return {"family": family, "spin": a, "s": s, "l_max": l_max,
            "total": total, "by_l": by_l, "modes": modes,
            "dominant": {"l": dominant["l"], "m": dominant["m"],
                         "power": dominant["power"],
                         "share": dominant["power"] / total
                         if total != 0.0 else 0.0}}


def totals_table(spins=SPINS, omegas=OMEGAS):
    return {family: [family_total(family, a, omegas) for a in spins]
            for family in FAMILIES}


def next_l_tail(family, a, omegas=OMEGAS):
    s, l_min, l_cap = FAMILIES[family]
    l = l_cap + 1
    subtotal = 0.0
    for m in range(-l, l + 1):
        subtotal += mode_power(s, l, m, a, omegas)["power"]
    return subtotal
