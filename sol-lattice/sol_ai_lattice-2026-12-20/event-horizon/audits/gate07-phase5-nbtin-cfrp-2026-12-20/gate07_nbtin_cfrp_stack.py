import cmath
import csv
import json
import math
import os

HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
C = 299792458.0
KB = 1.380649e-23
MU0 = 4.0 * math.pi * 1.0e-7
EPS0 = 1.0 / (MU0 * C * C)
Z0 = MU0 * C
Y0 = 1.0 / Z0
GAP_M = 30.0e-9
CASIMIR_PRESSURE_PA = 1605.0
K_CRIT_OVER_A_N_M3 = 2.14e11
CRYO_BUDGET_4K_W = 1.5
CRYO_BUDGET_20MK_W = 100.0e-6
WIEN_WAVELENGTH_X = 4.965114231744276

CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
GATE07_STATUS = "OPEN_PHYSICAL_SOURCE_REQUIRED"
GATE07_SUBSTATUS = "HOLD_SOURCE_OPEN"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PHASE3_JSON = os.environ.get(
    "EVENT_HORIZON_GATE07_PHASE3_JSON",
    os.path.normpath(os.path.join(
        BASE_DIR,
        "../gate07-phase3-blackness-2026-12-20/gate07_blackness_results_2026-12-20.json",
    )),
)
PHASE4_JSON = os.environ.get(
    "EVENT_HORIZON_GATE07_PHASE4_JSON",
    os.path.normpath(os.path.join(
        BASE_DIR,
        "../gate07-phase4-r0-fixes-2026-12-20/gate07_r0_fixes_results_2026-12-20.json",
    )),
)
OUT_JSON = os.path.join(BASE_DIR, "gate07_nbtin_cfrp_results_2026-12-20.json")
OUT_CSV = os.path.join(BASE_DIR, "gate07_nbtin_cfrp_summary.csv")

CFRP_PROPS = {
    "name": "M55J_CyanateEster_QI",
    "E_Pa": 180.0e9,
    "nu": 0.30,
    "rho_kg_m3": 1650.0,
    "sigma_S_m": 3.0e4,
    "eps_th_300_to_4K": -1.48e-5,
    "eps_th_300_to_20mK": -1.48e-5,
}

SI_PROPS = {
    "name": "SingleCrystal_Si_100",
    "E_Pa": 165.0e9,
    "nu": 0.22,
    "rho_kg_m3": 2329.0,
}

AU_PROPS = {
    "name": "Solid_Au_Bulk",
    "E_Pa": 79.0e9,
    "nu": 0.44,
    "rho_kg_m3": 19300.0,
}

BUFFER_MATERIALS = [
    {
        "name": "Fused_Silica_CMP",
        "thickness_m": 50.0e-6,
        "roughness_rq_nm": 0.20,
        "eps_r": 3.82,
        "tan_delta": 1.0e-4,
        "E_Pa": 73.0e9,
        "nu": 0.17,
        "rho_kg_m3": 2203.0,
        "eps_th_300_to_4K": 1.70e-5,
        "eps_th_300_to_20mK": 1.70e-5,
        "kappa_4K_W_mK": 0.10,
    },
    {
        "name": "CVD_SiC_CMP",
        "thickness_m": 50.0e-6,
        "roughness_rq_nm": 0.25,
        "eps_r": 9.70,
        "tan_delta": 1.0e-4,
        "E_Pa": 410.0e9,
        "nu": 0.17,
        "rho_kg_m3": 3210.0,
        "eps_th_300_to_4K": -3.60e-4,
        "eps_th_300_to_20mK": -3.60e-4,
        "kappa_4K_W_mK": 60.0,
    },
]

NBTIN_PROPS = {
    "name": "NbTiN",
    "T_c_K": 15.0,
    "f_gap0_Hz": 1.15e12,
    "lambda_L0_m": 200.0e-9,
    "R_res_6GHz_Ohm": 50.0e-9,
    "rho_n_Ohm_m": 1.0e-6,
    "E_Pa": 350.0e9,
    "nu": 0.25,
    "rho_kg_m3": 6800.0,
    "eps_th_300_to_4K": -1.40e-3,
    "eps_th_300_to_20mK": -1.40e-3,
}

TSC_SWEEP_NM = [200.0, 400.0, 600.0, 800.0, 1000.0]
APERTURES_MM = [0.5, 1.0, 2.0, 5.0, 10.0]
CFRP_THICKNESSES_MM = [1.0, 2.0, 5.0, 10.0]


def root_pos_real(z):
    r = abs(z)
    x = math.sqrt(max(0.0, 0.5 * (r + z.real)))
    y = math.sqrt(max(0.0, 0.5 * (r - z.real)))
    if z.imag < 0.0:
        y = -y
    return complex(x, y)


def root_pos_imag(z):
    r = abs(z)
    x = math.sqrt(max(0.0, 0.5 * (r + z.real)))
    y = math.sqrt(max(0.0, 0.5 * (r - z.real)))
    if z.imag < 0.0:
        x = -x
    return complex(x, y)


def wien_peak_wavelength(t_k):
    return H_PLANCK * C / (WIEN_WAVELENGTH_X * KB * t_k)


def gap_frequency_t(f_gap0, t_c, t_k):
    if t_k >= t_c:
        return 0.0
    if t_k <= 0.0:
        return f_gap0
    return f_gap0 * math.tanh(1.74 * math.sqrt(t_c / t_k - 1.0))


def london_depth_t(lam0, t_c, t_k):
    if t_k >= t_c:
        return float("inf")
    return lam0 / math.sqrt(max(1.0e-12, 1.0 - (t_k / t_c) ** 4))


def nbtin_em_params(w, t_k):
    f_hz = w / (2.0 * math.pi)
    t_c = NBTIN_PROPS["T_c_K"]
    f_gap0 = NBTIN_PROPS["f_gap0_Hz"]
    lam0 = NBTIN_PROPS["lambda_L0_m"]
    r_res = NBTIN_PROPS["R_res_6GHz_Ohm"]
    rho_n = NBTIN_PROPS["rho_n_Ohm_m"]
    f_gap = gap_frequency_t(f_gap0, t_c, t_k)
    sub_gap = (t_k < t_c) and (f_hz < f_gap)
    lam = london_depth_t(lam0, t_c, t_k)
    delta_j = 0.5 * H_PLANCK * f_gap
    x = delta_j / (KB * t_k) if t_k > 0.0 else 1.0e9
    if x > 500.0:
        sigma1_bcs = 0.0
    else:
        hw = HBAR * w
        ln_term = math.log(max(math.e, 4.0 * KB * t_k / hw))
        sigma1_bcs = (1.0 / rho_n) * (2.0 * x) * math.exp(-x) * ln_term
    r_bcs = 0.5 * (MU0 ** 2) * (w ** 2) * (lam ** 3) * sigma1_bcs
    sigma1_res = (2.0 * r_res) / ((MU0 ** 2) * (w ** 2) * (lam ** 3))
    sigma1_eff = sigma1_bcs + sigma1_res
    sigma2 = 1.0 / (w * MU0 * lam * lam)
    sigma_c = complex(sigma1_eff, sigma2)
    gamma_sq = -1j * w * MU0 * sigma_c - (w / C) ** 2
    gamma = root_pos_real(gamma_sq)
    z_c = (-1j * w * MU0) / gamma
    return {
        "sub_gap": sub_gap,
        "f_gap_Hz": f_gap,
        "lambda_L_m": lam,
        "sigma1_bcs_S_m": sigma1_bcs,
        "sigma1_eff_S_m": sigma1_eff,
        "sigma2_S_m": sigma2,
        "R_bcs_Ohm": r_bcs,
        "R_res_Ohm": r_res,
        "gamma": gamma,
        "Z_c": z_c,
    }


def layer_abcd(gamma, z_c, thickness_m):
    gt = gamma * thickness_m
    ch = cmath.cosh(gt)
    sh = cmath.sinh(gt)
    return (ch, z_c * sh, sh / z_c, ch)


def abcd_inv_apply(m, e_val, h_val):
    a, b, c, d = m
    return (d * e_val - b * h_val, -c * e_val + a * h_val)


def z_transform(z_load, gamma, z_c, thickness_m):
    th = cmath.tanh(gamma * thickness_m)
    return z_c * (z_load + z_c * th) / (z_c + z_load * th)


def stack_back_admittance(w, t_k, t_sc_m, buf_mat):
    k0 = w / C
    eps_cfrp = complex(1.0, CFRP_PROPS["sigma_S_m"] / (w * EPS0))
    n_cfrp = root_pos_imag(eps_cfrp)
    z_cfrp = Z0 / n_cfrp

    eps_buf = complex(buf_mat["eps_r"], buf_mat["eps_r"] * buf_mat["tan_delta"])
    n_buf = root_pos_imag(eps_buf)
    gamma_buf = -1j * k0 * n_buf
    z_buf = Z0 / n_buf

    sc = nbtin_em_params(w, t_k)
    gamma_sc = sc["gamma"]
    z_sc = sc["Z_c"]

    gamma_gap = -1j * k0
    z_gap = Z0

    z_at_buf_front = z_transform(z_cfrp, gamma_buf, z_buf, buf_mat["thickness_m"])
    z_at_sc_front = z_transform(z_at_buf_front, gamma_sc, z_sc, t_sc_m)
    z_at_gap_front = z_transform(z_at_sc_front, gamma_gap, z_gap, GAP_M)
    y_in = 1.0 / z_at_gap_front

    return {
        "y_in": y_in,
        "z_in": z_at_gap_front,
        "z_at_sc_front": z_at_sc_front,
        "z_at_buf_front": z_at_buf_front,
        "z_cfrp": z_cfrp,
        "gamma_gap": gamma_gap,
        "z_gap": z_gap,
        "gamma_sc": gamma_sc,
        "z_sc": z_sc,
        "gamma_buf": gamma_buf,
        "z_buf": z_buf,
        "sc": sc,
    }


def solve_sheet_pole_and_bw(w0, y_s0, t_k, t_sc_m, buf_mat, sc_fixed):
    g_s = y_s0.real
    b_s = y_s0.imag
    c_sq = -b_s / w0
    lam = sc_fixed["lambda_L_m"]
    r_bcs_0 = sc_fixed["R_bcs_Ohm"]
    r_res_0 = sc_fixed["R_res_Ohm"]
    eps_buf = complex(buf_mat["eps_r"], buf_mat["eps_r"] * buf_mat["tan_delta"])
    n_buf = root_pos_imag(eps_buf)
    z_buf = Z0 / n_buf

    def y_in_analytic(wc):
        kc = wc / C
        eps_cfrp = 1.0 + 1j * CFRP_PROPS["sigma_S_m"] / (wc * EPS0)
        n_cfrp = cmath.sqrt(eps_cfrp)
        if n_cfrp.imag < 0.0:
            n_cfrp = -n_cfrp
        z_cfrp = Z0 / n_cfrp
        gamma_buf = -1j * kc * n_buf
        sigma1_c = (2.0 * (r_bcs_0 + r_res_0)) / ((MU0 ** 2) * (w0 ** 2) * (lam ** 3))
        sigma2_c = 1.0 / (wc * MU0 * lam * lam)
        gamma_sc = cmath.sqrt(-1j * wc * MU0 * (sigma1_c + 1j * sigma2_c) - kc * kc)
        if gamma_sc.real < 0.0:
            gamma_sc = -gamma_sc
        z_sc = (-1j * wc * MU0) / gamma_sc
        z_bf = z_transform(z_cfrp, gamma_buf, z_buf, buf_mat["thickness_m"])
        z_sf = z_transform(z_bf, gamma_sc, z_sc, t_sc_m)
        z_gf = z_transform(z_sf, -1j * kc, Z0, GAP_M)
        return 1.0 / z_gf

    def y_sheet(wc):
        return complex(g_s, 0.0) - 1j * wc * c_sq

    def denom(wc):
        return Y0 + y_sheet(wc) + y_in_analytic(wc)

    wp = complex(w0, -Y0 / max(1.0e-30, abs(c_sq)))
    for _ in range(120):
        fv = denom(wp)
        if abs(fv) < 1.0e-16:
            break
        dw = 1.0e-7 * abs(wp)
        df = (denom(wp + dw) - denom(wp - dw)) / (2.0 * dw)
        if abs(df) < 1.0e-30:
            break
        step = fv / df
        cap = 0.25 * abs(wp)
        if abs(step) > cap:
            step = step * (cap / abs(step))
        wp = wp - step

    q_loaded = wp.real / max(1.0e-30, -2.0 * wp.imag)

    def r_power(wr):
        ys = y_sheet(wr)
        yi = y_in_analytic(wr)
        rv = (Y0 - (ys + yi)) / (Y0 + ys + yi)
        return abs(rv) ** 2

    bw_results = {}
    for db_label, r_thresh in [("bw_10dB", 0.1), ("bw_20dB", 0.01), ("bw_40dB", 1.0e-4)]:
        lo = 0.0
        hi = min(0.5 * w0, max(1.0e-12 * w0, w0 / max(1.0, q_loaded)))
        while hi < 0.5 * w0 and r_power(w0 + hi) < r_thresh:
            hi *= 2.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if r_power(w0 + mid) < r_thresh:
                lo = mid
            else:
                hi = mid
        dw_plus = 0.5 * (lo + hi)

        lo = 0.0
        hi = min(0.5 * w0, dw_plus * 2.0)
        while hi < 0.5 * w0 and r_power(w0 - hi) < r_thresh:
            hi *= 2.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if r_power(w0 - mid) < r_thresh:
                lo = mid
            else:
                hi = mid
        dw_minus = 0.5 * (lo + hi)
        frac_bw = (dw_plus + dw_minus) / w0
        bw_results[db_label] = {
            "fractional_bw": frac_bw,
            "abs_bw_hz": frac_bw * (w0 / (2.0 * math.pi)),
        }

    return {
        "c_sq_F": c_sq,
        "w_pole_over_w0_real": wp.real / w0,
        "w_pole_over_w0_imag": wp.imag / w0,
        "strictly_stable": wp.imag < 0.0,
        "q_loaded": q_loaded,
        "bandwidths": bw_results,
    }


def compute_power_split(y_s_star, back_data, t_sc_m, buf_mat):
    s_inc = 0.5 * Y0
    e0 = complex(1.0, 0.0)
    h0_plus = back_data["y_in"] * e0

    m_gap = layer_abcd(back_data["gamma_gap"], back_data["z_gap"], GAP_M)
    e1, h1 = abcd_inv_apply(m_gap, e0, h0_plus)
    s1 = 0.5 * (e1 * h1.conjugate()).real

    m_sc = layer_abcd(back_data["gamma_sc"], back_data["z_sc"], t_sc_m)
    e2, h2 = abcd_inv_apply(m_sc, e1, h1)
    s2 = 0.5 * (e2 * h2.conjugate()).real

    m_buf = layer_abcd(back_data["gamma_buf"], back_data["z_buf"], buf_mat["thickness_m"])
    e3, h3 = abcd_inv_apply(m_buf, e2, h2)
    s3 = 0.5 * (e3 * h3.conjugate()).real

    eta_front = (0.5 * y_s_star.real * abs(e0) ** 2) / s_inc
    eta_nbtin = (s1 - s2) / s_inc
    eta_buf = (s2 - s3) / s_inc
    eta_cfrp = s3 / s_inc
    cfrp_leakage_vs_mirror = s3 / max(1.0e-300, s1)
    london_shield_factor = math.exp(-2.0 * t_sc_m / back_data["sc"]["lambda_L_m"])
    e_attenuation_sc = abs(e2) / max(1.0e-300, abs(e1))

    return {
        "eta_front": eta_front,
        "eta_NbTiN": eta_nbtin,
        "eta_buffer": eta_buf,
        "eta_CFRP": eta_cfrp,
        "eta_sum": eta_front + eta_nbtin + eta_buf + eta_cfrp,
        "cfrp_leakage_vs_mirror_flux": cfrp_leakage_vs_mirror,
        "london_shield_exp_minus_2t_over_lam": london_shield_factor,
        "e_field_ratio_back_to_front_sc": e_attenuation_sc,
    }


def evaluate_em_stack():
    f_4k_wien = C / wien_peak_wavelength(4.0)
    operating_points = [
        {"label": "6GHz_20mK_JPA", "f_Hz": 6.0e9, "T_K": 0.02},
        {"label": "6GHz_4K_JPA", "f_Hz": 6.0e9, "T_K": 4.0},
        {"label": "413.8GHz_4K_Wien", "f_Hz": f_4k_wien, "T_K": 4.0},
    ]
    rows = []
    for buf in BUFFER_MATERIALS:
        for op in operating_points:
            f_hz = op["f_Hz"]
            w0 = 2.0 * math.pi * f_hz
            t_k = op["T_K"]
            for t_sc_nm in TSC_SWEEP_NM:
                t_sc_m = t_sc_nm * 1.0e-9
                back = stack_back_admittance(w0, t_k, t_sc_m, buf)
                y_in = back["y_in"]
                y_s_star = Y0 - y_in
                r_stack = (Y0 - (y_s_star + y_in)) / (Y0 + y_s_star + y_in)
                r_power_res = abs(r_stack) ** 2
                passive = back["sc"]["sub_gap"] and (y_s_star.real > 0.0)
                psplit = compute_power_split(y_s_star, back, t_sc_m, buf)
                pole = solve_sheet_pole_and_bw(w0, y_s_star, t_k, t_sc_m, buf, back["sc"])
                rows.append({
                    "buffer": buf["name"],
                    "op_label": op["label"],
                    "frequency_Hz": f_hz,
                    "wavelength_um": (C / f_hz) * 1.0e6,
                    "T_K": t_k,
                    "t_sc_nm": t_sc_nm,
                    "lambda_L_T_nm": back["sc"]["lambda_L_m"] * 1.0e9,
                    "t_sc_over_lambda_L": t_sc_m / back["sc"]["lambda_L_m"],
                    "sub_gap": back["sc"]["sub_gap"],
                    "passive_R0_achieved": passive,
                    "power_R_residual": r_power_res,
                    "Y_in_real_S": y_in.real,
                    "Y_in_imag_S": y_in.imag,
                    "Y_s_star_real_S": y_s_star.real,
                    "Y_s_star_imag_S": y_s_star.imag,
                    "R_sq_Ohm_sq": 1.0 / y_s_star.real if y_s_star.real > 0.0 else None,
                    "C_sq_F": pole["c_sq_F"],
                    "q_loaded": pole["q_loaded"],
                    "bw_10dB_frac": pole["bandwidths"]["bw_10dB"]["fractional_bw"],
                    "bw_10dB_Hz": pole["bandwidths"]["bw_10dB"]["abs_bw_hz"],
                    "bw_20dB_frac": pole["bandwidths"]["bw_20dB"]["fractional_bw"],
                    "bw_20dB_Hz": pole["bandwidths"]["bw_20dB"]["abs_bw_hz"],
                    "bw_40dB_frac": pole["bandwidths"]["bw_40dB"]["fractional_bw"],
                    "bw_40dB_Hz": pole["bandwidths"]["bw_40dB"]["abs_bw_hz"],
                    "strictly_stable": pole["strictly_stable"],
                    "w_pole_over_w0_imag": pole["w_pole_over_w0_imag"],
                    "eta_front": psplit["eta_front"],
                    "eta_NbTiN": psplit["eta_NbTiN"],
                    "eta_buffer": psplit["eta_buffer"],
                    "eta_CFRP": psplit["eta_CFRP"],
                    "eta_sum": psplit["eta_sum"],
                    "cfrp_leakage_vs_mirror_flux": psplit["cfrp_leakage_vs_mirror_flux"],
                    "london_shield_exp_minus_2t_over_lam": psplit["london_shield_exp_minus_2t_over_lam"],
                    "e_field_ratio_back_to_front_sc": psplit["e_field_ratio_back_to_front_sc"],
                })
    return rows


def clt_multilayer_curvature(layers):
    a_mat = 0.0
    b_mat = 0.0
    d_mat = 0.0
    n_th = 0.0
    m_th = 0.0
    z_bot = 0.0
    for lay in layers:
        z_top = z_bot + lay["t_m"]
        m_bi = lay["E_Pa"] / (1.0 - lay["nu"])
        dz = z_top - z_bot
        dz2 = 0.5 * (z_top * z_top - z_bot * z_bot)
        dz3 = (z_top ** 3 - z_bot ** 3) / 3.0
        a_mat += m_bi * dz
        b_mat += m_bi * dz2
        d_mat += m_bi * dz3
        n_th += m_bi * lay["eps_th"] * dz
        m_th += m_bi * lay["eps_th"] * dz2
        z_bot = z_top
    det = a_mat * d_mat - b_mat * b_mat
    eps0 = (d_mat * n_th - b_mat * m_th) / det
    kappa = (-b_mat * n_th + a_mat * m_th) / det
    return eps0, kappa


def stoney_curvature(h_sub_m, m_sub, eps_sub, films):
    k_tot = 0.0
    for f in films:
        m_f = f["E_Pa"] / (1.0 - f["nu"])
        d_eps = f["eps_th"] - eps_sub
        k_tot += 6.0 * m_f * f["t_m"] * d_eps / (m_sub * h_sub_m * h_sub_m)
    return k_tot


def evaluate_cryo_bow():
    m_cfrp = CFRP_PROPS["E_Pa"] / (1.0 - CFRP_PROPS["nu"])
    t_sc_nom = 800.0e-9
    results = []
    sub_nm_combos = []
    for buf in BUFFER_MATERIALS:
        for t_label, eps_key in [("300K_to_4K", "eps_th_300_to_4K"), ("300K_to_20mK", "eps_th_300_to_20mK")]:
            for h_mm in CFRP_THICKNESSES_MM:
                h_m = h_mm * 1.0e-3
                layers_single = [
                    {"t_m": h_m, "E_Pa": CFRP_PROPS["E_Pa"], "nu": CFRP_PROPS["nu"], "eps_th": CFRP_PROPS[eps_key]},
                    {"t_m": buf["thickness_m"], "E_Pa": buf["E_Pa"], "nu": buf["nu"], "eps_th": buf[eps_key]},
                    {"t_m": t_sc_nom, "E_Pa": NBTIN_PROPS["E_Pa"], "nu": NBTIN_PROPS["nu"], "eps_th": NBTIN_PROPS[eps_key]},
                ]
                _, kappa_clt = clt_multilayer_curvature(layers_single)
                kappa_stoney = stoney_curvature(
                    h_m,
                    m_cfrp,
                    CFRP_PROPS[eps_key],
                    [
                        {"t_m": buf["thickness_m"], "E_Pa": buf["E_Pa"], "nu": buf["nu"], "eps_th": buf[eps_key]},
                        {"t_m": t_sc_nom, "E_Pa": NBTIN_PROPS["E_Pa"], "nu": NBTIN_PROPS["nu"], "eps_th": NBTIN_PROPS[eps_key]},
                    ],
                )
                layers_balanced = [
                    {"t_m": buf["thickness_m"], "E_Pa": buf["E_Pa"], "nu": buf["nu"], "eps_th": buf[eps_key]},
                    {"t_m": h_m, "E_Pa": CFRP_PROPS["E_Pa"], "nu": CFRP_PROPS["nu"], "eps_th": CFRP_PROPS[eps_key]},
                    {"t_m": buf["thickness_m"], "E_Pa": buf["E_Pa"], "nu": buf["nu"], "eps_th": buf[eps_key]},
                    {"t_m": t_sc_nom, "E_Pa": NBTIN_PROPS["E_Pa"], "nu": NBTIN_PROPS["nu"], "eps_th": NBTIN_PROPS[eps_key]},
                ]
                _, kappa_bal = clt_multilayer_curvature(layers_balanced)

                for l_mm in APERTURES_MM:
                    l_m = l_mm * 1.0e-3
                    bow_clt_nm = (abs(kappa_clt) * l_m * l_m / 8.0) * 1.0e9
                    bow_stoney_nm = (abs(kappa_stoney) * l_m * l_m / 8.0) * 1.0e9
                    bow_bal_nm = (abs(kappa_bal) * l_m * l_m / 8.0) * 1.0e9
                    rec = {
                        "buffer": buf["name"],
                        "cooldown": t_label,
                        "h_cfrp_mm": h_mm,
                        "aperture_L_mm": l_mm,
                        "kappa_stoney_m_inv": kappa_stoney,
                        "kappa_clt_m_inv": kappa_clt,
                        "kappa_balanced_m_inv": kappa_bal,
                        "bow_stoney_nm": bow_stoney_nm,
                        "bow_clt_nm": bow_clt_nm,
                        "bow_balanced_nm": bow_bal_nm,
                        "single_sided_sub_1nm": bow_clt_nm < 1.0,
                        "balanced_sub_1nm": bow_bal_nm < 1.0,
                    }
                    results.append(rec)
                    if t_label == "300K_to_20mK" and bow_clt_nm < 1.0:
                        sub_nm_combos.append({
                            "buffer": buf["name"],
                            "h_cfrp_mm": h_mm,
                            "aperture_L_mm": l_mm,
                            "bow_clt_nm": bow_clt_nm,
                            "bow_stoney_nm": bow_stoney_nm,
                        })
    return results, sub_nm_combos


def plate_D(e_pa, nu, h_m):
    return (e_pa * (h_m ** 3)) / (12.0 * (1.0 - nu * nu))


def evaluate_pullin_stiffness():
    materials = [CFRP_PROPS, SI_PROPS, AU_PROPS]
    spec_comparison = []
    cfrp_spec = CFRP_PROPS["E_Pa"] / CFRP_PROPS["rho_kg_m3"]
    au_spec = AU_PROPS["E_Pa"] / AU_PROPS["rho_kg_m3"]
    for mat in materials:
        e_over_rho = mat["E_Pa"] / mat["rho_kg_m3"]
        e_over_rho3 = mat["E_Pa"] / (mat["rho_kg_m3"] ** 3)
        d_at_1mm = plate_D(mat["E_Pa"], mat["nu"], 1.0e-3)
        spec_comparison.append({
            "material": mat["name"],
            "E_GPa": mat["E_Pa"] * 1.0e-9,
            "nu": mat["nu"],
            "rho_kg_m3": mat["rho_kg_m3"],
            "specific_stiffness_E_over_rho_MJ_kg": e_over_rho * 1.0e-6,
            "ratio_vs_Au_E_over_rho": e_over_rho / au_spec,
            "flexural_specific_E_over_rho3": e_over_rho3,
            "D_at_1mm_N_m": d_at_1mm,
            "mass_per_area_at_1mm_kg_m2": mat["rho_kg_m3"] * 1.0e-3,
        })

    h_min_table = []
    for l_mm in [1.0, 5.0, 10.0]:
        l_m = l_mm * 1.0e-3
        target_k_over_a = 100.0 * K_CRIT_OVER_A_N_M3
        row = {"aperture_L_mm": l_mm, "target_safety_factor": 100.0, "target_k_over_A_N_m3": target_k_over_a}
        for mat in materials:
            h_min_m = ((target_k_over_a * 12.0 * (1.0 - mat["nu"] ** 2) * (l_m ** 4)) / (1024.0 * mat["E_Pa"])) ** (1.0 / 3.0)
            row[mat["name"] + "_h_min_mm"] = h_min_m * 1.0e3
            row[mat["name"] + "_mass_at_h_min_kg_m2"] = mat["rho_kg_m3"] * h_min_m
        h_min_table.append(row)

    grid = []
    for mat in materials:
        for h_mm in CFRP_THICKNESSES_MM:
            h_m = h_mm * 1.0e-3
            d_val = plate_D(mat["E_Pa"], mat["nu"], h_m)
            for l_mm in APERTURES_MM:
                l_m = l_mm * 1.0e-3
                w_max_m = CASIMIR_PRESSURE_PA * (l_m ** 4) / (1024.0 * d_val)
                k_eff_over_a = (1024.0 * d_val) / (l_m ** 4)
                sf = k_eff_over_a / K_CRIT_OVER_A_N_M3
                grid.append({
                    "material": mat["name"],
                    "h_mm": h_mm,
                    "aperture_L_mm": l_mm,
                    "D_N_m": d_val,
                    "w_max_nm": w_max_m * 1.0e9,
                    "k_eff_over_A_N_m3": k_eff_over_a,
                    "pullin_safety_factor": sf,
                    "exceeds_100x_sf": sf > 100.0,
                })

    return {
        "casimir_pressure_Pa": CASIMIR_PRESSURE_PA,
        "k_crit_over_A_N_m3": K_CRIT_OVER_A_N_M3,
        "cfrp_vs_au_specific_stiffness_ratio": cfrp_spec / au_spec,
        "specific_stiffness_comparison": spec_comparison,
        "h_min_for_100x_sf": h_min_table,
        "plate_grid": grid,
    }


def load_anchors():
    anchors = {
        "gap_m": GAP_M,
        "casimir_pressure_Pa": CASIMIR_PRESSURE_PA,
        "k_crit_over_A_N_m3": K_CRIT_OVER_A_N_M3,
        "cryo_budget_4K_W": CRYO_BUDGET_4K_W,
        "cryo_budget_20mK_W": CRYO_BUDGET_20MK_W,
    }
    if os.path.exists(PHASE3_JSON):
        with open(PHASE3_JSON, "r", encoding="utf-8") as fh:
            p3 = json.load(fh)
        anchors["phase3_gate_status"] = p3["gate"]["status"]
    if os.path.exists(PHASE4_JSON):
        with open(PHASE4_JSON, "r", encoding="utf-8") as fh:
            p4 = json.load(fh)
        anchors["phase4_gate_status"] = p4["gate"]["status"]
    return anchors


def write_summary_csv(em_rows, bow_rows, pullin_data):
    fieldnames = [
        "section",
        "material_or_buffer",
        "case",
        "t_sc_or_h_mm",
        "aperture_mm",
        "metric_1",
        "metric_2",
        "metric_3",
        "metric_4",
        "pass_flag",
    ]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        for r in em_rows:
            w.writerow({
                "section": "EM_5LAYER",
                "material_or_buffer": r["buffer"],
                "case": r["op_label"],
                "t_sc_or_h_mm": f"{r['t_sc_nm']:.1f}nm",
                "aperture_mm": "N/A",
                "metric_1": f"R_res={r['power_R_residual']:.3e}",
                "metric_2": f"Rsq={r['R_sq_Ohm_sq']:.3f}Ohm" if r["R_sq_Ohm_sq"] is not None else "Rsq=ACTIVE_GAIN_REQ",
                "metric_3": f"Q={r['q_loaded']:.3e}",
                "metric_4": f"eta_CFRP={r['eta_CFRP']:.3e}",
                "pass_flag": str(r["passive_R0_achieved"] and r["power_R_residual"] < 1.0e-24),
            })
        for r in bow_rows:
            if r["cooldown"] == "300K_to_20mK":
                w.writerow({
                    "section": "CRYO_BOW",
                    "material_or_buffer": r["buffer"],
                    "case": r["cooldown"],
                    "t_sc_or_h_mm": f"{r['h_cfrp_mm']:.1f}mm",
                    "aperture_mm": f"{r['aperture_L_mm']:.1f}",
                    "metric_1": f"bow_CLT={r['bow_clt_nm']:.4f}nm",
                    "metric_2": f"bow_Stoney={r['bow_stoney_nm']:.4f}nm",
                    "metric_3": f"bow_bal={r['bow_balanced_nm']:.4f}nm",
                    "metric_4": f"kappa={r['kappa_clt_m_inv']:.3e}/m",
                    "pass_flag": str(r["single_sided_sub_1nm"]),
                })
        for r in pullin_data["plate_grid"]:
            if r["aperture_L_mm"] in (1.0, 5.0, 10.0):
                w.writerow({
                    "section": "PULLIN_STIFFNESS",
                    "material_or_buffer": r["material"],
                    "case": "Clamped_Circular",
                    "t_sc_or_h_mm": f"{r['h_mm']:.1f}mm",
                    "aperture_mm": f"{r['aperture_L_mm']:.1f}",
                    "metric_1": f"D={r['D_N_m']:.3e}Nm",
                    "metric_2": f"w_max={r['w_max_nm']:.4e}nm",
                    "metric_3": f"k_eff/A={r['k_eff_over_A_N_m3']:.3e}",
                    "metric_4": f"SF={r['pullin_safety_factor']:.2f}x",
                    "pass_flag": str(r["exceeds_100x_sf"]),
                })




def solve_t_sc_leakage_thresholds():
    f_4k_wien = C / wien_peak_wavelength(4.0)
    cases = [
        {"label": "6GHz_20mK_JPA", "f_Hz": 6.0e9, "T_K": 0.02},
        {"label": "413.8GHz_4K_Wien", "f_Hz": f_4k_wien, "T_K": 4.0},
    ]
    out = []
    for buf in BUFFER_MATERIALS:
        for c in cases:
            w0 = 2.0 * math.pi * c["f_Hz"]
            t_k = c["T_K"]
            lam = london_depth_t(NBTIN_PROPS["lambda_L0_m"], NBTIN_PROPS["T_c_K"], t_k)
            t_london_1e4_nm = (0.5 * lam * math.log(1.0e4)) * 1.0e9
            lo = 200.0e-9
            hi = 3000.0e-9
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                back = stack_back_admittance(w0, t_k, mid, buf)
                y_s = Y0 - back["y_in"]
                ps = compute_power_split(y_s, back, mid, buf)
                if ps["eta_CFRP"] > 1.0e-4:
                    lo = mid
                else:
                    hi = mid
            t_eta_1e4_nm = 0.5 * (lo + hi) * 1.0e9
            out.append({
                "buffer": buf["name"],
                "op_label": c["label"],
                "lambda_L_T_nm": lam * 1.0e9,
                "t_sc_for_london_exp_lt_1e4_nm": t_london_1e4_nm,
                "t_sc_for_eta_CFRP_lt_1e4_nm": t_eta_1e4_nm,
            })
    return out


def main():
    anchors = load_anchors()
    em_rows = evaluate_em_stack()
    t_sc_thresholds = solve_t_sc_leakage_thresholds()
    bow_rows, sub_nm_combos = evaluate_cryo_bow()
    pullin_data = evaluate_pullin_stiffness()

    baseline_bom = [
        {"layer": 1, "role": "Front patterned resonator sheet", "material": "Al/TiN or NbTiN impedance-matched capacitive metasurface", "thickness": "Ultra-thin sheet (t << lambda)", "target": "R_sq ~ 376.73 Ohm/sq, C_sq tuned to 6 GHz or 413.8 GHz"},
        {"layer": 2, "role": "Casimir vacuum cavity", "material": "UHV Vacuum Gap", "thickness": "30 nm", "target": "P_C = 1605 Pa, k_crit/A = 2.14e11 N/m^3"},
        {"layer": 3, "role": "Superconducting back mirror", "material": "NbTiN (T_c=15.0 K, 2Delta0/h=1.15 THz, lambda_L0=200 nm)", "thickness": "800 nm nominal (swept 200-1000 nm)", "target": "Sub-gap passive R=0, CFRP leakage < 1e-4"},
        {"layer": 4, "role": "Optically flat planarization buffer", "material": "CMP-polished Fused Silica (primary) vs CVD SiC (alt)", "thickness": "50 um", "target": "R_q < 0.3 nm RMS, low cryo CTE mismatch"},
        {"layer": 5, "role": "Cryo-stiff structural backing", "material": "Quasi-isotropic M55J / Cyanate-Ester CFRP", "thickness": "5.0 mm nominal (swept 1-10 mm)", "target": "E=180 GPa, rho=1650 kg/m^3, near-zero cryo CTE, SF > 100x"},
    ]

    output = {
        "title": "Event Horizon GATE_07 Phase 5: Advanced NbTiN-on-Carbon-Fiber 30 nm Casimir Stack",
        "date": "2026-12-20",
        "credit": CREDIT,
        "gate": {
            "id": "GATE_07",
            "status": GATE07_STATUS,
            "substatus": GATE07_SUBSTATUS,
        },
        "anchors": anchors,
        "baseline_5_layer_bom": baseline_bom,
        "em_5_layer_sweep": em_rows,
        "t_sc_leakage_thresholds_1e4": t_sc_thresholds,
        "cryo_bow_sweep": bow_rows,
        "cryo_bow_sub_1nm_single_sided_20mK": sub_nm_combos,
        "casimir_pullin_mechanics": pullin_data,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(output, fh, indent=2)
    write_summary_csv(em_rows, bow_rows, pullin_data)
    return output


if __name__ == "__main__":
    data = main()
    print("GATE_07 Phase 5 complete:", len(data["em_5_layer_sweep"]), "EM rows,", len(data["cryo_bow_sweep"]), "bow rows,", len(data["casimir_pullin_mechanics"]["plate_grid"]), "pull-in rows")
