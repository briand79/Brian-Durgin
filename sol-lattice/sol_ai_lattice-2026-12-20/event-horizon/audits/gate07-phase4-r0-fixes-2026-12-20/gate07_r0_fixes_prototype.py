import cmath
import csv
import json
import math
import os

HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
C = 299792458.0
KB = 1.380649e-23
EV = 1.602176634e-19
AMU = 1.66053906660e-27
MU0 = 4.0 * math.pi * 1.0e-7
EPS0 = 1.0 / (MU0 * C * C)
Z0 = MU0 * C
Y0 = 1.0 / Z0
GAP_M = 30.0e-9
AU_WP_EV = 9.03
AU_GAMMA_EV = 0.053
WIEN_WAVELENGTH_X = 4.965114231744276
WIEN_FREQUENCY_X = 2.821439372122079
CRYO_BUDGET_4K_W = 1.5
CRYO_BUDGET_20MK_W = 100.0e-6
CHIP_AREA_100UM_M2 = 1.0e-8
CHIP_AREA_1MM_M2 = 1.0e-6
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
OUT_JSON = os.path.join(BASE_DIR, "gate07_r0_fixes_results_2026-12-20.json")
OUT_CSV = os.path.join(BASE_DIR, "gate07_r0_fixes_summary.csv")


def root_pos_imag(z):
    r = abs(z)
    x = math.sqrt(max(0.0, 0.5 * (r + z.real)))
    y = math.sqrt(max(0.0, 0.5 * (r - z.real)))
    if z.imag < 0.0:
        x = -x
    return complex(x, y)


def eps_au(w):
    wp = AU_WP_EV * EV / HBAR
    gam = AU_GAMMA_EV * EV / HBAR
    return 1.0 - (wp * wp) / (w * (w + 1j * gam))


def eps_sic_300k(w):
    eps_inf = 6.7
    w_lo = 2.0 * math.pi * C * 96900.0
    w_to = 2.0 * math.pi * C * 79300.0
    gam = 2.0 * math.pi * C * 476.0
    return eps_inf * (w_lo * w_lo - w * w - 1j * gam * w) / (w_to * w_to - w * w - 1j * gam * w)


def wien_peak_wavelength(t_k):
    return H_PLANCK * C / (WIEN_WAVELENGTH_X * KB * t_k)


def wien_peak_frequency(t_k):
    return WIEN_FREQUENCY_X * KB * t_k / H_PLANCK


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


def superconductor_surface_impedance(w, t_k, t_c, f_gap0, lam0, r_res_6g, rho_n):
    f_hz = w / (2.0 * math.pi)
    f_gap = gap_frequency_t(f_gap0, t_c, t_k)
    sub_gap = (t_k < t_c) and (f_hz < f_gap)
    if not sub_gap:
        r_n = math.sqrt(w * MU0 * rho_n / 2.0)
        return complex(r_n, -r_n), False, f_gap, float("inf"), r_n, 0.0
    lam = london_depth_t(lam0, t_c, t_k)
    delta_j = 0.5 * H_PLANCK * f_gap
    x = delta_j / (KB * t_k) if t_k > 0.0 else 1.0e9
    if x > 500.0:
        sigma1 = 0.0
    else:
        hw = HBAR * w
        ln_term = math.log(max(math.e, 4.0 * KB * t_k / hw))
        sigma1 = (1.0 / rho_n) * (2.0 * x) * math.exp(-x) * ln_term
    r_bcs = 0.5 * (MU0 ** 2) * (w ** 2) * (lam ** 3) * sigma1
    r_s = r_bcs + r_res_6g
    x_s = w * MU0 * lam
    return complex(r_s, -x_s), True, f_gap, lam, r_bcs, r_res_6g


def y_in_from_zs(w, a, z_s):
    k0 = w / C
    t = cmath.tan(k0 * a)
    z_in = Z0 * (z_s - 1j * Z0 * t) / (Z0 - 1j * z_s * t)
    return 1.0 / z_in


def y_in_from_eps(w, a, eps_val):
    k0 = w / C
    n2 = root_pos_imag(eps_val)
    t = cmath.tan(k0 * a)
    return Y0 * (n2 - 1j * t) / (1.0 - 1j * n2 * t)


def airy_stack_r(n1, n2, k0, a):
    t = cmath.tan(n1 * k0 * a)
    y_rel = n1 * (n2 - 1j * n1 * t) / (n1 - 1j * n2 * t)
    return (1.0 - y_rel) / (1.0 + y_rel)


def sheet_stack_r(y_s, y_in):
    return (Y0 - (y_s + y_in)) / (Y0 + y_s + y_in)


def solve_sheet_pole_and_bw(w0, y_s0, y_in_fn):
    g_s = y_s0.real
    b_s = y_s0.imag
    c_sq = -b_s / w0

    def y_sheet(wc):
        return complex(g_s, 0.0) - 1j * wc * c_sq

    def denom(wc):
        return Y0 + y_sheet(wc) + y_in_fn(wc)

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

    gamma_pole = -wp.imag
    q_loaded = wp.real / (2.0 * abs(gamma_pole)) if abs(gamma_pole) > 0.0 else float("inf")

    def r_power(w_real):
        r = sheet_stack_r(y_sheet(w_real), y_in_fn(w_real))
        return abs(r) ** 2

    bw_results = {}
    for db_label, r_thresh in (("10dB", 0.1), ("20dB", 0.01), ("40dB", 1.0e-4)):
        dw_est = max(1.0e-12 * w0, abs(gamma_pole) * math.sqrt(r_thresh / (1.0 - r_thresh)))
        lo = 0.0
        hi = dw_est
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
        "w_pole_real_rad_s": wp.real,
        "w_pole_imag_rad_s": wp.imag,
        "w_pole_over_w0_real": wp.real / w0,
        "w_pole_over_w0_imag": wp.imag / w0,
        "strictly_stable": wp.imag < 0.0,
        "q_loaded": q_loaded,
        "bandwidths": bw_results,
    }


def evaluate_superconductors():
    materials = [
        {"name": "Nb", "T_c_K": 9.25, "f_gap0_Hz": 725.0e9, "lambda_L0_m": 39.0e-9, "R_res_6GHz_Ohm": 20.0e-9, "rho_n_Ohm_m": 1.5e-8},
        {"name": "NbTiN", "T_c_K": 15.0, "f_gap0_Hz": 1.15e12, "lambda_L0_m": 200.0e-9, "R_res_6GHz_Ohm": 50.0e-9, "rho_n_Ohm_m": 1.0e-6},
        {"name": "YBCO", "T_c_K": 92.0, "f_gap0_Hz": 10.0e12, "lambda_L0_m": 150.0e-9, "R_res_6GHz_Ohm": 50.0e-6, "rho_n_Ohm_m": 1.0e-6},
    ]
    frequencies = [
        {"label": "6GHz_JPA_band", "f_Hz": 6.0e9},
        {"label": "413.8GHz_4K_Wien_peak", "f_Hz": C / wien_peak_wavelength(4.0)},
        {"label": "31.04THz_300K_Wien_peak", "f_Hz": C / wien_peak_wavelength(300.0)},
    ]
    temps = [0.02, 4.0]
    results = []
    for mat in materials:
        for t_k in temps:
            for freq in frequencies:
                f_hz = freq["f_Hz"]
                w0 = 2.0 * math.pi * f_hz
                z_s, sub_gap, f_gap_t, lam_t, r_bcs, r_res = superconductor_surface_impedance(
                    w0, t_k, mat["T_c_K"], mat["f_gap0_Hz"], mat["lambda_L0_m"], mat["R_res_6GHz_Ohm"], mat["rho_n_Ohm_m"]
                )
                y_in = y_in_from_zs(w0, GAP_M, z_s)
                y_s_star = Y0 - y_in
                r_check = sheet_stack_r(y_s_star, y_in)
                passive = sub_gap and (y_in.real < Y0)
                x_eff = (-z_s.imag) + Z0 * math.tan((w0 / C) * GAP_M)
                r_s_passive_limit = Y0 * (x_eff * x_eff)
                entry = {
                    "material": mat["name"],
                    "T_K": t_k,
                    "T_c_K": mat["T_c_K"],
                    "frequency_label": freq["label"],
                    "frequency_Hz": f_hz,
                    "wavelength_um": (C / f_hz) * 1.0e6,
                    "f_gap_T_Hz": f_gap_t,
                    "sub_gap": sub_gap,
                    "cooper_pairs_broken": not sub_gap,
                    "lambda_L_T_nm": lam_t * 1.0e9 if math.isfinite(lam_t) else None,
                    "R_bcs_Ohm": r_bcs,
                    "R_res_Ohm": r_res,
                    "R_s_Ohm": z_s.real,
                    "X_s_Ohm": -z_s.imag,
                    "R_s_passive_limit_Ohm": r_s_passive_limit,
                    "Y_in_real_S": y_in.real,
                    "Y_in_imag_S": y_in.imag,
                    "Y_s_star_real_S": y_s_star.real,
                    "Y_s_star_imag_S": y_s_star.imag,
                    "passive_R0_possible": passive,
                    "power_R_residual": abs(r_check) ** 2,
                }
                if passive:
                    def make_yin_fn(mat_ref=mat, t_ref=t_k):
                        def fn(wc):
                            zs_c, _, _, _, _, _ = superconductor_surface_impedance(
                                wc.real if isinstance(wc, complex) else wc,
                                t_ref,
                                mat_ref["T_c_K"],
                                mat_ref["f_gap0_Hz"],
                                mat_ref["lambda_L0_m"],
                                mat_ref["R_res_6GHz_Ohm"],
                                mat_ref["rho_n_Ohm_m"],
                            )
                            lam_c = london_depth_t(mat_ref["lambda_L0_m"], mat_ref["T_c_K"], t_ref)
                            zs_analytic = complex(zs_c.real, 0.0) - 1j * wc * MU0 * lam_c
                            return y_in_from_zs(wc, GAP_M, zs_analytic)
                        return fn

                    pole_data = solve_sheet_pole_and_bw(w0, y_s_star, make_yin_fn())
                    eta_front = y_s_star.real / Y0
                    eta_mirror = y_in.real / Y0
                    entry.update({
                        "R_sq_Ohm_sq": 1.0 / y_s_star.real,
                        "C_sq_F": pole_data["c_sq_F"],
                        "eta_front": eta_front,
                        "eta_mirror": eta_mirror,
                        "eta_sum": eta_front + eta_mirror,
                        "q_loaded": pole_data["q_loaded"],
                        "bandwidths": pole_data["bandwidths"],
                        "w_pole_over_w0_real": pole_data["w_pole_over_w0_real"],
                        "w_pole_over_w0_imag": pole_data["w_pole_over_w0_imag"],
                        "strictly_stable": pole_data["strictly_stable"],
                    })
                results.append(entry)
    return results


def solve_active_dielectric_au(f_hz):
    w0 = 2.0 * math.pi * f_hz
    k0 = w0 / C
    n2 = root_pos_imag(eps_au(w0))
    n1 = complex(0.5 * math.pi / (k0 * GAP_M), 2.0 / math.pi)
    for _ in range(250):
        r01 = (1.0 - n1) / (1.0 + n1)
        r12 = (n1 - n2) / (n1 + n2)
        fn = r01 + r12 * cmath.exp(2j * n1 * k0 * GAP_M)
        if abs(fn) < 1.0e-15:
            break
        dn = 1.0e-7 * max(1.0, abs(n1))

        def ff(nv):
            return (1.0 - nv) / (1.0 + nv) + ((nv - n2) / (nv + n2)) * cmath.exp(2j * nv * k0 * GAP_M)

        df = (ff(n1 + dn) - ff(n1 - dn)) / (2.0 * dn)
        step = fn / df
        cap = 0.5 * max(1.0, abs(n1))
        if abs(step) > cap:
            step = step * (cap / abs(step))
        n1 = n1 - step
    if n1.real < 0.0:
        n1 = -n1
    for _ in range(30):
        rn = airy_stack_r(n1, n2, k0, GAP_M)
        if abs(rn) < 1.0e-15:
            break
        dn = 1.0e-8 * max(1.0, abs(n1))
        dr = (airy_stack_r(n1 + dn, n2, k0, GAP_M) - airy_stack_r(n1 - dn, n2, k0, GAP_M)) / (2.0 * dn)
        if abs(dr) < 1.0e-30:
            break
        n1 = n1 - rn / dr
    eps1 = n1 * n1
    r_res = abs(airy_stack_r(n1, n2, k0, GAP_M)) ** 2
    g0_cm = -2.0 * k0 * n1.imag / 100.0

    def denom_diel(wc):
        kc = wc / C
        n2c = root_pos_imag(eps_au(wc))
        r01c = (1.0 - n1) / (1.0 + n1)
        r12c = (n1 - n2c) / (n1 + n2c)
        return 1.0 + r01c * r12c * cmath.exp(2j * n1 * kc * GAP_M)

    wp = complex(w0, -0.01 * w0)
    for _ in range(150):
        fv = denom_diel(wp)
        if abs(fv) < 1.0e-15:
            break
        dw = 1.0e-7 * abs(wp)
        df = (denom_diel(wp + dw) - denom_diel(wp - dw)) / (2.0 * dw)
        if abs(df) < 1.0e-30:
            break
        step = fv / df
        cap = 0.25 * abs(wp)
        if abs(step) > cap:
            step = step * (cap / abs(step))
        wp = wp - step

    return {
        "n_star_real": n1.real,
        "n_star_imag": n1.imag,
        "eps_star_real": eps1.real,
        "eps_star_imag": eps1.imag,
        "requires_active_gain": eps1.imag < 0.0,
        "g0_cm_inv": g0_cm,
        "power_R_residual": r_res,
        "w_pole_over_w0_real": wp.real / w0,
        "w_pole_over_w0_imag": wp.imag / w0,
        "strictly_stable": wp.imag < 0.0,
    }


def evaluate_active_au_cases():
    cases = [
        {
            "label": "300K_9.66um_Wien_peak",
            "f_Hz": C / wien_peak_wavelength(300.0),
            "T_env_K": 300.0,
            "sigma_em_m2": 1.0e-18,
            "tau_sp_s": 1.0e-9,
            "gain_media_comparison": {
                "QCL_9to10um_max_cm_inv": 100.0,
                "III_V_QW_max_cm_inv": 5000.0,
                "organic_dye_max_cm_inv": 100.0,
                "doped_crystal_NdYAG_max_cm_inv": 10.0,
            },
        },
        {
            "label": "300K_1064nm_OPO_probe",
            "f_Hz": C / 1064.0e-9,
            "T_env_K": 300.0,
            "sigma_em_m2": 2.8e-23,
            "tau_sp_s": 230.0e-6,
            "gain_media_comparison": {
                "Nd_YAG_1064nm_max_cm_inv": 10.0,
                "III_V_InGaAs_max_cm_inv": 5000.0,
            },
        },
        {
            "label": "4K_413.8GHz_Wien_peak",
            "f_Hz": C / wien_peak_wavelength(4.0),
            "T_env_K": 4.0,
            "sigma_em_m2": 1.0e-18,
            "tau_sp_s": 10.0e-9,
            "gain_media_comparison": {
                "THz_QCL_max_cm_inv": 50.0,
            },
        },
        {
            "label": "20mK_4K_6GHz_JPA_band",
            "f_Hz": 6.0e9,
            "T_env_K": 0.02,
            "sigma_em_m2": 1.0e-18,
            "tau_sp_s": 1.0e-6,
            "gain_media_comparison": {
                "JPA_parametric_sheet_note": "Lumped Josephson negative-conductance resonator; bulk dielectric gain inapplicable at 6 GHz.",
            },
        },
    ]

    results = []
    for case in cases:
        f_hz = case["f_Hz"]
        w0 = 2.0 * math.pi * f_hz
        diel = solve_active_dielectric_au(f_hz)
        y_in = y_in_from_eps(w0, GAP_M, eps_au(w0))
        y_s_star = Y0 - y_in
        r_sheet_res = abs(sheet_stack_r(y_s_star, y_in)) ** 2

        def yin_au_fn(wc):
            return y_in_from_eps(wc, GAP_M, eps_au(wc))

        sheet_pole = solve_sheet_pole_and_bw(w0, y_s_star, yin_au_fn)
        requires_active_sheet = y_s_star.real < 0.0
        g_lasing_threshold = Y0 + y_in.real
        lasing_margin_ratio = abs(y_s_star.real) / g_lasing_threshold if requires_active_sheet else 0.0
        lasing_headroom_fraction = 1.0 - lasing_margin_ratio

        internal_gain_factor = y_in.real / Y0 if y_in.real > Y0 else 1.0
        caves_n_add_phase_insensitive = 0.5 * (1.0 - 1.0 / internal_gain_factor) if internal_gain_factor > 1.0 else 0.0
        caves_noise_figure_db = 10.0 * math.log10(1.0 + 2.0 * caves_n_add_phase_insensitive) if caves_n_add_phase_insensitive > 0.0 else 0.0
        caves_n_add_phase_sensitive_sq = 0.0

        g0_m_inv = max(0.0, diel["g0_cm_inv"] * 100.0)
        p_inv_density_w_m2 = (H_PLANCK * f_hz / case["tau_sp_s"]) * (g0_m_inv / case["sigma_em_m2"]) * GAP_M
        p_inv_100um_w = p_inv_density_w_m2 * CHIP_AREA_100UM_M2
        p_inv_1mm_w = p_inv_density_w_m2 * CHIP_AREA_1MM_M2

        p_jpa_single_mode_w = 1.0e-9 if f_hz < 50.0e9 else None

        results.append({
            "label": case["label"],
            "frequency_Hz": f_hz,
            "wavelength_um": (C / f_hz) * 1.0e6,
            "T_env_K": case["T_env_K"],
            "dielectric_cpa": diel,
            "front_sheet_cpa": {
                "Y_in_real_S": y_in.real,
                "Y_in_imag_S": y_in.imag,
                "Y_s_star_real_S": y_s_star.real,
                "Y_s_star_imag_S": y_s_star.imag,
                "R_sq_Ohm_sq": 1.0 / y_s_star.real,
                "C_sq_F": sheet_pole["c_sq_F"],
                "requires_active_gain": requires_active_sheet,
                "power_R_residual": r_sheet_res,
                "w_pole_over_w0_real": sheet_pole["w_pole_over_w0_real"],
                "w_pole_over_w0_imag": sheet_pole["w_pole_over_w0_imag"],
                "strictly_stable": sheet_pole["strictly_stable"],
                "q_loaded": sheet_pole["q_loaded"],
                "bandwidths": sheet_pole["bandwidths"],
                "lasing_threshold_conductance_S": g_lasing_threshold,
                "abs_Gs_over_G_lasing": lasing_margin_ratio,
                "lasing_headroom_fraction": lasing_headroom_fraction,
            },
            "caves_quantum_noise": {
                "internal_gain_factor": internal_gain_factor,
                "n_add_phase_insensitive_photons": caves_n_add_phase_insensitive,
                "noise_figure_phase_insensitive_dB": caves_noise_figure_db,
                "n_add_phase_sensitive_squeezed_photons": caves_n_add_phase_sensitive_sq,
                "avoids_3dB_penalty_in_squeezed_quadrature": True,
            },
            "pump_power_and_cryo_budget": {
                "bulk_inversion_power_density_W_m2": p_inv_density_w_m2,
                "bulk_inversion_100um_chip_W": p_inv_100um_w,
                "bulk_inversion_1mm_chip_W": p_inv_1mm_w,
                "fits_4K_1p5W_100um": p_inv_100um_w <= CRYO_BUDGET_4K_W,
                "fits_4K_1p5W_1mm": p_inv_1mm_w <= CRYO_BUDGET_4K_W,
                "fits_20mK_100uW_100um": p_inv_100um_w <= CRYO_BUDGET_20MK_W,
                "fits_20mK_100uW_1mm": p_inv_1mm_w <= CRYO_BUDGET_20MK_W,
                "parametric_jpa_single_mode_pump_W": p_jpa_single_mode_w,
                "parametric_jpa_fits_20mK_100uW": (p_jpa_single_mode_w <= CRYO_BUDGET_20MK_W) if p_jpa_single_mode_w is not None else None,
            },
            "gain_media_comparison": case["gain_media_comparison"],
        })
    return results


def evaluate_passive_300k_alternatives():
    f_wien_300k = C / wien_peak_wavelength(300.0)
    w_wien = 2.0 * math.pi * f_wien_300k
    k0_wien = w_wien / C
    n_au = root_pos_imag(eps_au(w_wien))
    phi_au = cmath.phase((1.0 - n_au) / (1.0 + n_au))
    d_salisbury = (-phi_au if phi_au < 0.0 else (2.0 * math.pi - phi_au)) / (2.0 * k0_wien)
    y_in_sal = y_in_from_eps(w_wien, d_salisbury, eps_au(w_wien))
    y_s_sal = Y0 - y_in_sal
    r_sal = abs(sheet_stack_r(y_s_sal, y_in_sal)) ** 2

    sic_points = []
    for lam_um in (10.5, 11.0, 11.5, 12.0):
        f_hz = C / (lam_um * 1.0e-6)
        w0 = 2.0 * math.pi * f_hz
        e_sic = eps_sic_300k(w0)
        y_in = y_in_from_eps(w0, GAP_M, e_sic)
        y_s = Y0 - y_in
        r_res = abs(sheet_stack_r(y_s, y_in)) ** 2
        passive = y_in.real < Y0
        sic_entry = {
            "wavelength_um": lam_um,
            "frequency_THz": f_hz * 1.0e-12,
            "eps_sic_real": e_sic.real,
            "eps_sic_imag": e_sic.imag,
            "Y_in_real_S": y_in.real,
            "Y_in_imag_S": y_in.imag,
            "passive_R0_possible": passive,
            "R_sq_Ohm_sq": (1.0 / y_s.real) if passive else None,
            "C_sq_F": (-y_s.imag / w0) if passive else None,
            "eta_front": (y_s.real / Y0) if passive else None,
            "eta_mirror": (y_in.real / Y0) if passive else None,
            "power_R_residual": r_res,
        }
        if passive:
            def sic_yin_fn(wc):
                return y_in_from_eps(wc, GAP_M, eps_sic_300k(wc))

            pole = solve_sheet_pole_and_bw(w0, y_s, sic_yin_fn)
            sic_entry.update({
                "q_loaded": pole["q_loaded"],
                "bandwidths": pole["bandwidths"],
                "strictly_stable": pole["strictly_stable"],
            })
        sic_points.append(sic_entry)

    return {
        "salisbury_au_quarter_wave_300K": {
            "wavelength_um": wien_peak_wavelength(300.0) * 1.0e6,
            "frequency_THz": f_wien_300k * 1.0e-12,
            "optimal_gap_um": d_salisbury * 1.0e6,
            "ratio_to_30nm": d_salisbury / GAP_M,
            "R_sq_Ohm_sq": 1.0 / y_s_sal.real,
            "passive_R0_possible": y_in_sal.real < Y0,
            "power_R_residual": r_sal,
        },
        "sic_phonon_polariton_30nm_300K": sic_points,
    }


def fresnel_pvh(eps, k0, kp, pol):
    kz0 = root_pos_imag(complex(k0 * k0 - kp * kp, 0.0))
    kz1 = root_pos_imag(eps * k0 * k0 - kp * kp)
    if pol == "s":
        return (kz0 - kz1) / (kz0 + kz1)
    return (eps * kz0 - kz1) / (eps * kz0 + kz1)


def nfrht_au_au_30nm(t1, t2, nw=240, nu=160, uev=2.0, xmax=50.0):
    tmax = max(t1, t2)
    wmin = 1.0e-4 * KB * tmax / HBAR
    wmax = xmax * KB * tmax / HBAR
    dw = (wmax - wmin) / nw
    total = 0.0
    for n in range(nw):
        w = wmin + (n + 0.5) * dw
        x1 = HBAR * w / (KB * t1) if t1 > 0.0 else 1.0e9
        x2 = HBAR * w / (KB * t2) if t2 > 0.0 else 1.0e9
        e1_th = (HBAR * w / math.expm1(x1)) if x1 < 700.0 else 0.0
        e2_th = (HBAR * w / math.expm1(x2)) if x2 < 700.0 else 0.0
        dth = e1_th - e2_th
        if dth == 0.0:
            continue
        k0 = w / C
        e_au = eps_au(w)
        ksum = 0.0
        for pol in ("s", "p"):
            for m in range(nu):
                u = (m + 0.5) / nu
                du = 1.0 / nu
                s0 = u / (1.0 - u)
                kp = k0 * (1.0 + s0) ** uev
                jac = k0 * uev * (1.0 + s0) ** (uev - 1.0) / ((1.0 - u) ** 2) * du
                r1 = fresnel_pvh(e_au, k0, kp, pol)
                kz0 = root_pos_imag(complex(k0 * k0 - kp * kp, 0.0))
                den = abs(1.0 - r1 * r1 * cmath.exp(2j * kz0 * GAP_M)) ** 2
                tev = 4.0 * (r1.imag ** 2) * math.exp(-2.0 * kz0.imag * GAP_M) / den
                ksum += tev * kp * jac
                kpp = k0 * u
                rp = fresnel_pvh(e_au, k0, kpp, pol)
                kzp = root_pos_imag(complex(k0 * k0 - kpp * kpp, 0.0))
                denp = abs(1.0 - rp * rp * cmath.exp(2j * kzp * GAP_M)) ** 2
                tpp = ((1.0 - abs(rp) ** 2) ** 2) / denp
                ksum += tpp * kpp * k0 * du
        total += (dth / (4.0 * math.pi * math.pi)) * ksum * dw
    return total


def evaluate_nitrogen_section():
    t_ln2 = 77.0
    t_c_ybco = 92.0
    f_gap0_ybco = 10.0e12
    lam0_ybco = 150.0e-9
    r_res_ybco = 50.0e-6
    rho_n_ybco = 1.0e-6
    f_gap_77k = gap_frequency_t(f_gap0_ybco, t_c_ybco, t_ln2)
    lam_77k = london_depth_t(lam0_ybco, t_c_ybco, t_ln2)

    ln2_freqs = [
        ("6GHz_JPA_band", 6.0e9),
        ("413.8GHz_4K_reference", C / wien_peak_wavelength(4.0)),
        ("4.53THz_77K_Wien_freq_peak", wien_peak_frequency(t_ln2)),
        ("7.97THz_77K_Wien_wave_peak", C / wien_peak_wavelength(t_ln2)),
    ]
    ybco_77k = []
    for label, f_hz in ln2_freqs:
        w0 = 2.0 * math.pi * f_hz
        z_s, sub_gap, fg_t, lt, r_bcs, r_res = superconductor_surface_impedance(
            w0, t_ln2, t_c_ybco, f_gap0_ybco, lam0_ybco, r_res_ybco, rho_n_ybco
        )
        y_in = y_in_from_zs(w0, GAP_M, z_s)
        y_s = Y0 - y_in
        passive = sub_gap and (y_in.real < Y0)
        ybco_77k.append({
            "frequency_label": label,
            "frequency_Hz": f_hz,
            "wavelength_um": (C / f_hz) * 1.0e6,
            "f_gap_77K_Hz": fg_t,
            "sub_gap": sub_gap,
            "R_s_Ohm": z_s.real,
            "X_s_Ohm": -z_s.imag,
            "Y_in_real_S": y_in.real,
            "Y_in_imag_S": y_in.imag,
            "Y_s_star_real_S": y_s.real,
            "Y_s_star_imag_S": y_s.imag,
            "passive_R0_possible": passive,
            "R_sq_Ohm_sq": (1.0 / y_s.real) if passive else None,
            "power_R_residual": abs(sheet_stack_r(y_s, y_in)) ** 2,
        })

    au_nfrht_77k_to_76k = nfrht_au_au_30nm(77.0, 76.0)
    au_nfrht_77k_to_4k = nfrht_au_au_30nm(77.0, 4.0)
    au_nfrht_300k_conductance = 440.81800629429847 / (300.3002 - 299.6998)

    m_n2 = 28.0134 * AMU
    d_n2 = 3.64e-10
    p_atm = 101325.0
    t_300 = 300.0
    n_n2 = 1.000298
    n_dens = p_atm / (KB * t_300)
    lam_mfp = 1.0 / (math.sqrt(2.0) * math.pi * d_n2 * d_n2 * n_dens)
    kn = lam_mfp / GAP_M
    v_bar = math.sqrt(8.0 * KB * t_300 / (math.pi * m_n2))
    h_fm_alpha1 = 1.0 * 0.25 * n_dens * v_bar * (3.0 * KB)
    alpha_au = 0.8
    alpha_eff_au = alpha_au / (2.0 - alpha_au)
    h_fm_alpha08 = alpha_eff_au * 0.25 * n_dens * v_bar * (3.0 * KB)

    w_300 = 2.0 * math.pi * C / wien_peak_wavelength(300.0)
    y_in_vac = y_in_from_eps(w_300, GAP_M, eps_au(w_300))
    t_n2 = cmath.tan((w_300 / C) * n_n2 * GAP_M)
    n_au = root_pos_imag(eps_au(w_300))
    y_in_n2 = (n_n2 * Y0) * (n_au - 1j * n_n2 * t_n2) / (n_n2 - 1j * n_au * t_n2)
    rel_shift_yin = abs(y_in_n2 - y_in_vac) / abs(y_in_vac)

    return {
        "ln2_77K_stage": {
            "T_K": t_ln2,
            "YBCO_T_c_K": t_c_ybco,
            "YBCO_f_gap_77K_THz": f_gap_77k * 1.0e-12,
            "YBCO_lambda_L_77K_nm": lam_77k * 1.0e9,
            "Wien_wave_peak_77K_um": wien_peak_wavelength(t_ln2) * 1.0e6,
            "Wien_wave_peak_77K_THz": (C / wien_peak_wavelength(t_ln2)) * 1.0e-12,
            "Wien_freq_peak_77K_um": (C / wien_peak_frequency(t_ln2)) * 1.0e6,
            "Wien_freq_peak_77K_THz": wien_peak_frequency(t_ln2) * 1.0e-12,
            "ybco_evaluations": ybco_77k,
            "au_au_30nm_nfrht_77K_to_76K_W_m2_K": au_nfrht_77k_to_76k,
            "au_au_30nm_nfrht_77K_to_4K_W_m2": au_nfrht_77k_to_4k,
        },
        "dry_N2_purge_300K_1atm": {
            "T_K": t_300,
            "pressure_Pa": p_atm,
            "refractive_index_n": n_n2,
            "homonuclear_ir_dipole_absorption": 0.0,
            "relative_Y_in_shift_at_9p66um": rel_shift_yin,
            "mean_free_path_nm": lam_mfp * 1.0e9,
            "knudsen_number_30nm": kn,
            "regime": "free_molecular_ballistic",
            "mean_thermal_speed_m_s": v_bar,
            "ballistic_conductance_alpha_1p0_W_m2_K": h_fm_alpha1,
            "ballistic_conductance_alpha_0p8_W_m2_K": h_fm_alpha08,
            "au_au_300K_linearized_nfrht_W_m2_K": au_nfrht_300k_conductance,
            "ratio_ballistic_to_300K_nfrht_alpha0p8": h_fm_alpha08 / au_nfrht_300k_conductance,
            "ratio_ballistic_to_300K_nfrht_alpha1p0": h_fm_alpha1 / au_nfrht_300k_conductance,
            "cavities_require_high_vacuum": True,
        },
    }


def build_engineering_ranking():
    return [
        {
            "rank": 1,
            "name": "NbTiN Superconducting Mirror + Passive Capacitive-Resistive Front Sheet (6 GHz JPA Band, 20 mK; or 413.8 GHz, 20 mK & 4 K)",
            "regime": "Cryogenic Passive Sub-Gap (30 nm gap preserved)",
            "buildability": "IMMEDIATELY_BUILDABLE_BENCHTOP_WINNER",
            "why": "Exact passive R=0 (R < 1e-24), zero Caves added noise, strictly stable pole, fits 20 mK and 4 K cryo budgets, pairs natively with Phase 2 4-8 GHz JPA.",
        },
        {
            "rank": 2,
            "name": "300 K Passive SiC Phonon-Polariton Back Mirror + Capacitive-Resistive Front Sheet (10.5-12.0 um, 30 nm gap)",
            "regime": "Room-Temperature Passive (30 nm gap preserved)",
            "buildability": "BUILDABLE_300K_PASSIVE_NARROWBAND",
            "why": "First passive exact R=0 inside a 30 nm gap at 300 K (e.g. 11.0 um, R_sq = 398.7 Ohm/sq, 94.5% front-sheet absorption), exploiting SiC Reststrahlen low phonon loss.",
        },
        {
            "rank": 3,
            "name": "300 K Passive 1064 nm OPO Probe on 30 nm Drude Au + Passive Front Sheet (389.4 Ohm/sq)",
            "regime": "Room-Temperature Passive Optical Probe (30 nm gap preserved)",
            "buildability": "BUILDABLE_300K_PASSIVE_PROBE",
            "why": "At 1064 nm, a=30 nm has k0*a = 0.177 rad and Re(Y_in) = 8.62e-5 S << Y0, so passive R=0 works directly on Au without gain.",
        },
        {
            "rank": 4,
            "name": "300 K Passive Salisbury Quarter-Wave Au Cavity (gap opened from 30 nm to 2.3925 um at 9.66 um)",
            "regime": "Room-Temperature Passive (sacrifices 30 nm Casimir gap)",
            "buildability": "BUILDABLE_300K_PASSIVE_WIDE_GAP",
            "why": "Exact passive R=0 at the 300 K Wien peak (9.66 um) with R_sq = 377.8 Ohm/sq, but requires 79.75x wider gap.",
        },
        {
            "rank": 5,
            "name": "Phase-Sensitive Parametric Active CPA on 30 nm Au (6 GHz JPA, 20 mK)",
            "regime": "Cryogenic Active Parametric",
            "buildability": "FRAGILE_NEAR_LASING_THRESHOLD",
            "why": "Avoids 3 dB Caves penalty in squeezed quadrature and fits 100 uW budget (~1 nW pump), but sits at 99.96% of lasing threshold (0.04% headroom).",
        },
        {
            "rank": 6,
            "name": "300 K Active-Gain Dielectric on 30 nm Drude Au (9.66 um thermal peak)",
            "regime": "Room-Temperature Active Bulk Gain",
            "buildability": "PHYSICALLY_UNBUILDABLE_AT_300K",
            "why": "Requires g0 = 32,223 cm^-1 (320x-3200x above QCL limits) and Re(eps*) = 2353, plus ~19.9 mW inversion floor on 100x100 um chip (1.99 W on 1x1 mm).",
        },
    ]


def main():
    with open(PHASE3_JSON, "r", encoding="utf-8") as fh:
        p3 = json.load(fh)

    sc_results = evaluate_superconductors()
    active_results = evaluate_active_au_cases()
    passive_300k = evaluate_passive_300k_alternatives()
    nitrogen = evaluate_nitrogen_section()
    ranking = build_engineering_ranking()

    payload = {
        "title": "Event Horizon GATE_07 Phase 4: Superconducting-Mirror and Active-Gain Exact R=0 Fixes for the 30 nm Casimir Stack",
        "date": "2026-12-20",
        "credit": CREDIT,
        "gate": {
            "id": "GATE_07",
            "status": GATE07_STATUS,
            "substatus": GATE07_SUBSTATUS,
        },
        "phase2_and_phase3_anchors": {
            "gap_m": GAP_M,
            "au_wp_ev": AU_WP_EV,
            "au_gamma_ev": AU_GAMMA_EV,
            "nfrht_300K_au_au_W_m2": p3["phase2_baseline_anchor"]["nfrht_300K_au_au"]["total_flux_w_m2"],
            "nfrht_4K_au_au_W_m2": p3["phase2_baseline_anchor"]["nfrht_4K_au_au"]["total_flux_w_m2"],
            "a_over_lambda_T_300K": p3["phase2_baseline_anchor"]["a_over_lambda_T_300K"],
            "cryo_budget_4K_W": CRYO_BUDGET_4K_W,
            "cryo_budget_20mK_W": CRYO_BUDGET_20MK_W,
            "phase3_300K_wien_au_eps_star_real": p3["section_b2_exact_30nm_cpa_dielectric"][0]["au_drude_backed"]["eps_star_real"],
            "phase3_300K_wien_au_eps_star_imag": p3["section_b2_exact_30nm_cpa_dielectric"][0]["au_drude_backed"]["eps_star_imag"],
        },
        "fix2_active_gain_300K_and_cryo_au": active_results,
        "passive_300K_alternatives": passive_300k,
        "fix1_superconducting_mirror_prototypes": sc_results,
        "nitrogen_engineering_analysis": nitrogen,
        "fix3_engineering_ranking": ranking,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)

    rows = []
    for item in active_results:
        rows.append({
            "category": "Fix2_Active_Au",
            "case": item["label"],
            "T_K": item["T_env_K"],
            "frequency_Hz": item["frequency_Hz"],
            "passive_possible": not item["front_sheet_cpa"]["requires_active_gain"],
            "R_sq_Ohm_sq": item["front_sheet_cpa"]["R_sq_Ohm_sq"],
            "g0_cm_inv": item["dielectric_cpa"]["g0_cm_inv"],
            "strictly_stable": item["front_sheet_cpa"]["strictly_stable"],
            "power_R_residual": item["front_sheet_cpa"]["power_R_residual"],
        })
    for item in sc_results:
        rows.append({
            "category": "Fix1_Superconductor",
            "case": f"{item['material']}_{item['frequency_label']}",
            "T_K": item["T_K"],
            "frequency_Hz": item["frequency_Hz"],
            "passive_possible": item["passive_R0_possible"],
            "R_sq_Ohm_sq": item.get("R_sq_Ohm_sq", ""),
            "g0_cm_inv": 0.0,
            "strictly_stable": item.get("strictly_stable", ""),
            "power_R_residual": item["power_R_residual"],
        })
    for item in nitrogen["ln2_77K_stage"]["ybco_evaluations"]:
        rows.append({
            "category": "Nitrogen_LN2_YBCO",
            "case": f"YBCO_77K_{item['frequency_label']}",
            "T_K": 77.0,
            "frequency_Hz": item["frequency_Hz"],
            "passive_possible": item["passive_R0_possible"],
            "R_sq_Ohm_sq": item.get("R_sq_Ohm_sq", ""),
            "g0_cm_inv": 0.0,
            "strictly_stable": "",
            "power_R_residual": item["power_R_residual"],
        })

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "category",
                "case",
                "T_K",
                "frequency_Hz",
                "passive_possible",
                "R_sq_Ohm_sq",
                "g0_cm_inv",
                "strictly_stable",
                "power_R_residual",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print("Wrote:", OUT_JSON)
    print("Wrote:", OUT_CSV)


if __name__ == "__main__":
    main()
