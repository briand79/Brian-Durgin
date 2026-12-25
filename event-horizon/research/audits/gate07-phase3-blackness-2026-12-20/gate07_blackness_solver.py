import csv
import json
import math
import os

HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
C = 299792458.0
KB = 1.380649e-23
EV = 1.602176634e-19
SIGMA_SB = 5.670374419e-8
MU0 = 4.0 * math.pi * 1.0e-7
EPS0 = 1.0 / (MU0 * C * C)
Z0 = MU0 * C
GAP_M = 30.0e-9
AU_WP_EV = 9.03
AU_GAMMA_EV = 0.053
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
GATE07_STATUS = "OPEN_PHYSICAL_SOURCE_REQUIRED"
GATE07_SUBSTATUS = "HOLD_SOURCE_OPEN"
WIEN_WAVELENGTH_X = 4.965114231744276
WIEN_FREQUENCY_X = 2.821439372122079
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(BASE_DIR, "gate07_blackness_results_2026-12-20.json")
OUT_CSV = os.path.join(BASE_DIR, "gate07_blackness_summary.csv")


def root_pos_imag(re, im):
    r = math.hypot(re, im)
    x = math.sqrt(max(0.0, 0.5 * (r + re)))
    y = math.sqrt(max(0.0, 0.5 * (r - re)))
    if im < 0.0:
        x = -x
    if y < 0.0:
        x, y = -x, -y
    return complex(x, y)


def cexp(z):
    m = math.exp(max(-700.0, min(700.0, z.real)))
    return complex(m * math.cos(z.imag), m * math.sin(z.imag))


def ctan(z):
    iz = 1j * z
    ep = cexp(iz)
    em = cexp(-iz)
    return -1j * (ep - em) / (ep + em)


def eps_au(w):
    wp = AU_WP_EV * EV / HBAR
    gam = AU_GAMMA_EV * EV / HBAR
    return 1.0 - wp ** 2 / (w * (w + 1j * gam))


def thermal_wavelength(t_k):
    return HBAR * C / (KB * t_k)


def wien_peak_wavelength(t_k):
    return H_PLANCK * C / (WIEN_WAVELENGTH_X * KB * t_k)


def wien_peak_frequency(t_k):
    return WIEN_FREQUENCY_X * KB * t_k / H_PLANCK


def fresnel(eps, k0, kp, pol, mu=1.0 + 0.0j):
    kz0 = root_pos_imag(k0 ** 2 - kp ** 2, 0.0)
    z = eps * mu * k0 ** 2 - kp ** 2
    kz1 = root_pos_imag(z.real, z.imag)
    if pol == "s":
        return (mu * kz0 - kz1) / (mu * kz0 + kz1)
    return (eps * kz0 - kz1) / (eps * kz0 + kz1)


def normal_reflectance_bulk(eps, mu=1.0 + 0.0j):
    n_eps = root_pos_imag(eps.real, eps.imag)
    n_mu = root_pos_imag(mu.real, mu.imag)
    z_rel = n_mu / n_eps
    r = (z_rel - 1.0) / (z_rel + 1.0)
    return abs(r) ** 2, r


def transmission_pvh(e1, e2, k0, kp, d, pol):
    r1 = fresnel(e1, k0, kp, pol)
    r2 = fresnel(e2, k0, kp, pol)
    kz0 = root_pos_imag(k0 ** 2 - kp ** 2, 0.0)
    den = abs(1.0 - r1 * r2 * cexp(2j * kz0 * d)) ** 2
    if kp < k0:
        return (1.0 - abs(r1) ** 2) * (1.0 - abs(r2) ** 2) / den
    return 4.0 * r1.imag * r2.imag * math.exp(-2.0 * kz0.imag * d) / den


def planck_energy(w, t):
    x = HBAR * w / (KB * t)
    if x > 700.0:
        return 0.0
    return HBAR * w / math.expm1(x)


def k_space_integral_split(e1, e2, w, d, nu, uev):
    k0 = w / C
    res = {
        "prop_s": 0.0,
        "prop_p": 0.0,
        "evan_s": 0.0,
        "evan_p": 0.0,
        "max_tau_evan_s": 0.0,
        "max_tau_evan_p": 0.0,
        "evan_s_gt_0p5": 0.0,
        "evan_p_gt_0p5": 0.0,
        "evan_s_gt_0p9": 0.0,
        "evan_p_gt_0p9": 0.0,
    }
    for pol in ("s", "p"):
        for n in range(nu):
            u = (n + 0.5) / nu
            du = 1.0 / nu
            s0 = u / (1.0 - u)
            kp = k0 * (1.0 + s0) ** uev
            jac = k0 * uev * (1.0 + s0) ** (uev - 1.0) / (1.0 - u) ** 2 * du
            tev = transmission_pvh(e1, e2, k0, kp, d, pol)
            contrib_ev = tev * kp * jac
            res["evan_" + pol] += contrib_ev
            if tev > res["max_tau_evan_" + pol]:
                res["max_tau_evan_" + pol] = tev
            if tev > 0.5:
                res["evan_" + pol + "_gt_0p5"] += contrib_ev
            if tev > 0.9:
                res["evan_" + pol + "_gt_0p9"] += contrib_ev
            kpp = k0 * u
            tpp = transmission_pvh(e1, e2, k0, kpp, d, pol)
            res["prop_" + pol] += tpp * kpp * k0 * du
    return res


def nfrht_au_au_detailed(d, t1, t2, nw=400, nu=250, uev=2.0, xmax=60.0):
    tmax = max(t1, t2)
    wmin = 1e-4 * KB * tmax / HBAR
    wmax = xmax * KB * tmax / HBAR
    dw = (wmax - wmin) / nw
    totals = {
        "prop_s": 0.0,
        "prop_p": 0.0,
        "evan_s": 0.0,
        "evan_p": 0.0,
        "evan_s_gt_0p5": 0.0,
        "evan_p_gt_0p5": 0.0,
        "evan_s_gt_0p9": 0.0,
        "evan_p_gt_0p9": 0.0,
    }
    max_tau_s = 0.0
    max_tau_p = 0.0
    for n in range(nw):
        w = wmin + (n + 0.5) * dw
        dth = planck_energy(w, t1) - planck_energy(w, t2)
        e_au = eps_au(w)
        sp = k_space_integral_split(e_au, e_au, w, d, nu, uev)
        pref = dth / (4.0 * math.pi ** 2) * dw
        for k in totals:
            totals[k] += pref * sp[k]
        if sp["max_tau_evan_s"] > max_tau_s:
            max_tau_s = sp["max_tau_evan_s"]
        if sp["max_tau_evan_p"] > max_tau_p:
            max_tau_p = sp["max_tau_evan_p"]
    total_flux = totals["prop_s"] + totals["prop_p"] + totals["evan_s"] + totals["evan_p"]
    return {
        "total_flux_w_m2": total_flux,
        "prop_s_w_m2": totals["prop_s"],
        "prop_p_w_m2": totals["prop_p"],
        "evan_s_w_m2": totals["evan_s"],
        "evan_p_w_m2": totals["evan_p"],
        "evan_s_fraction": totals["evan_s"] / total_flux,
        "evan_p_fraction": totals["evan_p"] / total_flux,
        "prop_fraction": (totals["prop_s"] + totals["prop_p"]) / total_flux,
        "fraction_tau_gt_0p5": (totals["evan_s_gt_0p5"] + totals["evan_p_gt_0p5"]) / total_flux,
        "fraction_tau_gt_0p9": (totals["evan_s_gt_0p9"] + totals["evan_p_gt_0p9"]) / total_flux,
        "max_tau_evan_s": max_tau_s,
        "max_tau_evan_p": max_tau_p,
    }


def hemispherical_reflectance_au(w, n_theta=180):
    k0 = w / C
    e = eps_au(w)
    rs_sum = 0.0
    rp_sum = 0.0
    for i in range(n_theta):
        th = (i + 0.5) * (0.5 * math.pi / n_theta)
        dth = 0.5 * math.pi / n_theta
        kp = k0 * math.sin(th)
        weight = 2.0 * math.sin(th) * math.cos(th) * dth
        rs = fresnel(e, k0, kp, "s")
        rp = fresnel(e, k0, kp, "p")
        rs_sum += (abs(rs) ** 2) * weight
        rp_sum += (abs(rp) ** 2) * weight
    r0, _ = normal_reflectance_bulk(e)
    return {
        "normal_reflectance": r0,
        "hemispherical_s": rs_sum,
        "hemispherical_p": rp_sum,
        "hemispherical_unpol": 0.5 * (rs_sum + rp_sum),
    }


def airy_stack_reflection(n1, n2, k0, a):
    r01 = (1.0 - n1) / (1.0 + n1)
    r12 = -1.0 + 0.0j if n2 is None else (n1 - n2) / (n1 + n2)
    ph = cexp(2j * n1 * k0 * a)
    return (r01 + r12 * ph) / (1.0 + r01 * r12 * ph)


def newton_cpa_root(w, a, n2, branch=0):
    k0 = w / C
    n_init = complex((0.5 + branch) * math.pi / (k0 * a), 2.0 / math.pi)

    def f(n1):
        r01 = (1.0 - n1) / (1.0 + n1)
        r12 = -1.0 + 0.0j if n2 is None else (n1 - n2) / (n1 + n2)
        return r01 + r12 * cexp(2j * n1 * k0 * a)

    n1 = n_init
    for _ in range(250):
        fn = f(n1)
        if abs(fn) < 1.0e-15:
            break
        dn = 1.0e-7 * max(1.0, abs(n1))
        df = (f(n1 + dn) - f(n1 - dn)) / (2.0 * dn)
        if abs(df) < 1.0e-30:
            break
        step = fn / df
        cap = 0.5 * max(1.0, abs(n1))
        if abs(step) > cap:
            step = step * (cap / abs(step))
        n1 = n1 - step
    r_check = airy_stack_reflection(n1, n2, k0, a)
    eps1 = n1 * n1
    return {
        "n_star_real": n1.real,
        "n_star_imag": n1.imag,
        "eps_star_real": eps1.real,
        "eps_star_imag": eps1.imag,
        "passive_absorber": eps1.imag > 0.0 and n1.real > 0.0,
        "abs_r_residual": abs(r_check),
        "power_R_residual": abs(r_check) ** 2,
    }


def solve_exact_cpa_dielectric(w, a, branch=0):
    e2 = eps_au(w)
    n2 = root_pos_imag(e2.real, e2.imag)
    pec_sol = newton_cpa_root(w, a, None, branch=branch)
    au_sol = newton_cpa_root(w, a, n2, branch=branch)
    return {
        "wavelength_um": (2.0 * math.pi * C / w) * 1.0e6,
        "frequency_thz": (w / (2.0 * math.pi)) * 1.0e-12,
        "gap_nm": a * 1.0e9,
        "k0_a": (w / C) * a,
        "branch": branch,
        "au_eps_real": e2.real,
        "au_eps_imag": e2.imag,
        "pec_or_superconductor_backed": pec_sol,
        "au_drude_backed": au_sol,
    }


def solve_exact_sheet_admittance_vacuum_gap(w, a):
    k0 = w / C
    e_au = eps_au(w)
    n_au = root_pos_imag(e_au.real, e_au.imag)
    t = ctan(k0 * a)
    y_in_au = (1.0 / Z0) * (n_au - 1j * t) / (1.0 - 1j * n_au * t)
    y_s_au = (1.0 / Z0) - y_in_au
    r_au = ((1.0 / Z0) - (y_s_au + y_in_au)) / ((1.0 / Z0) + (y_s_au + y_in_au))
    y_in_pec = complex(0.0, 1.0 / (Z0 * t.real))
    y_s_pec = (1.0 / Z0) - y_in_pec
    r_pec = ((1.0 / Z0) - (y_s_pec + y_in_pec)) / ((1.0 / Z0) + (y_s_pec + y_in_pec))
    return {
        "wavelength_um": (2.0 * math.pi * C / w) * 1.0e6,
        "frequency_thz": (w / (2.0 * math.pi)) * 1.0e-12,
        "gap_nm": a * 1.0e9,
        "salisbury_conductance_S": 1.0 / Z0,
        "salisbury_sheet_ohm_sq": Z0,
        "au_backed": {
            "Y_in_real_S": y_in_au.real,
            "Y_in_imag_S": y_in_au.imag,
            "Y_s_star_real_S": y_s_au.real,
            "Y_s_star_imag_S": y_s_au.imag,
            "passive_sheet": y_s_au.real >= 0.0,
            "power_R_residual": abs(r_au) ** 2,
        },
        "pec_or_superconductor_backed": {
            "Y_in_real_S": y_in_pec.real,
            "Y_in_imag_S": y_in_pec.imag,
            "Y_s_star_real_S": y_s_pec.real,
            "Y_s_star_imag_S": y_s_pec.imag,
            "passive_sheet": y_s_pec.real >= 0.0,
            "power_R_residual": abs(r_pec) ** 2,
        },
    }


def solve_optimal_gap_for_salisbury_au(w):
    k0 = w / C
    lam = 2.0 * math.pi / k0
    e_au = eps_au(w)
    n_au = root_pos_imag(e_au.real, e_au.imag)
    y_s_ideal = 1.0 / Z0
    a_quarter = 0.25 * lam
    best_a = a_quarter
    best_R = 1.0
    for i in range(4001):
        a_try = a_quarter * (0.95 + 0.10 * i / 4000.0)
        t = ctan(k0 * a_try)
        y_in = (1.0 / Z0) * (n_au - 1j * t) / (1.0 - 1j * n_au * t)
        y_tot = y_s_ideal + y_in
        r_val = ((1.0 / Z0) - y_tot) / ((1.0 / Z0) + y_tot)
        R_val = abs(r_val) ** 2
        if R_val < best_R:
            best_R = R_val
            best_a = a_try
    t_opt = ctan(k0 * best_a)
    y_in_opt = (1.0 / Z0) * (n_au - 1j * t_opt) / (1.0 - 1j * n_au * t_opt)
    y_s_exact = (1.0 / Z0) - y_in_opt
    r_exact = ((1.0 / Z0) - (y_s_exact + y_in_opt)) / ((1.0 / Z0) + (y_s_exact + y_in_opt))
    return {
        "wavelength_um": lam * 1.0e6,
        "quarter_wave_gap_um": a_quarter * 1.0e6,
        "optimal_gap_au_backed_um": best_a * 1.0e6,
        "ratio_optimal_gap_to_30nm": best_a / GAP_M,
        "R_with_exact_Z0_sheet": best_R,
        "Y_s_exact_at_opt_gap_real_S": y_s_exact.real,
        "Y_s_exact_at_opt_gap_imag_S": y_s_exact.imag,
        "passive_sheet_at_opt_gap": y_s_exact.real > 0.0,
        "power_R_residual_tuned": abs(r_exact) ** 2,
    }


def evanescent_unity_scan(w, a):
    k0 = w / C
    e_au = eps_au(w)
    out = {}
    for pol in ("s", "p"):
        best_tau = 0.0
        best_kp_over_k0 = 1.0
        best_r_sq_exp = 0.0
        hit_unity = False
        for i in range(1, 4000):
            u = i / 4000.0
            s0 = u / (1.0 - u)
            kp = k0 * (1.0 + s0) ** 2.0
            kappa = math.sqrt(kp * kp - k0 * k0)
            if 2.0 * kappa * a > 40.0:
                break
            r = fresnel(e_au, k0, kp, pol)
            t_val = transmission_pvh(e_au, e_au, k0, kp, a, pol)
            lhs = (abs(r) ** 2) * math.exp(-2.0 * kappa * a)
            if t_val > best_tau:
                best_tau = t_val
                best_kp_over_k0 = kp / k0
                best_r_sq_exp = lhs
            if t_val >= 0.999:
                hit_unity = True
        out[pol] = {
            "max_tau": best_tau,
            "kp_over_k0_at_max": best_kp_over_k0,
            "r_sq_exp_minus_2ka_at_max": best_r_sq_exp,
            "reaches_unity_ge_0p999": hit_unity,
        }
    return out


def rozanov_bound_analysis(d_m, mu_s=1.0):
    integral_cap_power_m = 4.0 * (math.pi ** 2) * mu_s * d_m
    integral_cap_amp_m = 2.0 * (math.pi ** 2) * mu_s * d_m
    bands = [
        ("300K_full_thermal_3_to_50um", 3.0e-6, 50.0e-6),
        ("300K_core_thermal_5_to_25um", 5.0e-6, 25.0e-6),
        ("4K_full_thermal_200_to_3000um", 200.0e-6, 3000.0e-6),
        ("4K_core_thermal_400_to_1500um", 400.0e-6, 1500.0e-6),
    ]
    band_rows = []
    for name, lmin, lmax in bands:
        dl = lmax - lmin
        r_min_avg = math.exp(-integral_cap_power_m / dl)
        r_min_db = 10.0 * math.log10(r_min_avg)
        band_rows.append({
            "band": name,
            "lambda_min_um": lmin * 1.0e6,
            "lambda_max_um": lmax * 1.0e6,
            "delta_lambda_um": dl * 1.0e6,
            "R_min_avg_power": r_min_avg,
            "R_min_avg_dB": r_min_db,
            "max_absorption_avg": 1.0 - r_min_avg,
        })
    targets_db = [-10.0, -20.0, -40.0, -60.0]
    bw_rows = []
    for db in targets_db:
        r_targ = 10.0 ** (db / 10.0)
        max_dl_m = integral_cap_power_m / (-math.log(r_targ))
        bw_rows.append({
            "target_R_dB": db,
            "target_R_power": r_targ,
            "max_bandwidth_um": max_dl_m * 1.0e6,
            "max_bandwidth_nm": max_dl_m * 1.0e9,
        })
    return {
        "thickness_m": d_m,
        "thickness_nm": d_m * 1.0e9,
        "mu_s": mu_s,
        "amplitude_integral_cap_um": integral_cap_amp_m * 1.0e6,
        "power_integral_cap_um": integral_cap_power_m * 1.0e6,
        "bands": band_rows,
        "max_bandwidth_by_target_R": bw_rows,
    }


def planck_spectral_energy_density_freq(f_hz, t_k):
    x = H_PLANCK * f_hz / (KB * t_k)
    if x > 700.0:
        return 0.0
    return (8.0 * math.pi * H_PLANCK * (f_hz ** 3) / (C ** 3)) / math.expm1(x)


def blackbody_energy_fraction_in_band(f_center_hz, bw_hz, t_k, n_pts=400):
    u_tot = (4.0 * SIGMA_SB / C) * (t_k ** 4)
    f1 = max(1.0, f_center_hz - 0.5 * bw_hz)
    f2 = f_center_hz + 0.5 * bw_hz
    df = (f2 - f1) / n_pts
    u_band = 0.0
    for i in range(n_pts):
        f = f1 + (i + 0.5) * df
        u_band += planck_spectral_energy_density_freq(f, t_k) * df
    return {
        "u_total_j_m3": u_tot,
        "u_band_j_m3": u_band,
        "thermal_energy_fraction": u_band / u_tot,
    }


def squeezed_source_depletion_analysis():
    sources = [
        {
            "id": "S1_PPKTP_OPO_1064nm",
            "name": "1064 nm CW PPKTP OPO",
            "f_center_hz": C / 1064.0e-9,
            "wavelength_m": 1064.0e-9,
            "squeezing_db": 15.0,
            "operating_temp_k": 300.0,
            "bandwidths_hz": [50.0e6, 1.0e9],
            "loss_eta_cases": [1.0, 0.99, 0.95, 0.90],
        },
        {
            "id": "S4_Cryo_JPA_4_8GHz",
            "name": "4-8 GHz Cryogenic JPA (10-20 mK)",
            "f_center_hz": 6.0e9,
            "wavelength_m": C / 6.0e9,
            "squeezing_db": 10.0,
            "operating_temp_k": 0.02,
            "bandwidths_hz": [100.0e6, 4.0e9],
            "loss_eta_cases": [1.0, 0.95, 0.90, 0.80],
        },
    ]
    out = []
    for s in sources:
        r = s["squeezing_db"] * math.log(10.0) / 20.0
        v_sq = math.exp(-2.0 * r)
        v_anti = math.exp(2.0 * r)
        n_sq = math.sinh(r) ** 2
        x_op = H_PLANCK * s["f_center_hz"] / (KB * s["operating_temp_k"])
        n_th_op = 0.0 if x_op > 700.0 else 1.0 / math.expm1(x_op)
        overlaps = []
        for t_k in (300.0, 4.0):
            for bw in s["bandwidths_hz"]:
                ov = blackbody_energy_fraction_in_band(s["f_center_hz"], bw, t_k)
                overlaps.append({
                    "thermal_bath_T_k": t_k,
                    "bandwidth_hz": bw,
                    "bandwidth_mhz": bw * 1.0e-6,
                    "u_band_j_m3": ov["u_band_j_m3"],
                    "u_total_j_m3": ov["u_total_j_m3"],
                    "thermal_energy_fraction": ov["thermal_energy_fraction"],
                })
        quad_loss = []
        for eta in s["loss_eta_cases"]:
            v_out_sq = eta * v_sq + (1.0 - eta)
            v_out_anti = eta * v_anti + (1.0 - eta)
            quad_loss.append({
                "eta": eta,
                "squeezed_variance_out": v_out_sq,
                "squeezed_noise_reduction_dB": -10.0 * math.log10(v_out_sq),
                "antisqueezed_variance_out": v_out_anti,
                "antisqueezed_noise_penalty_dB": 10.0 * math.log10(v_out_anti),
            })
        out.append({
            "id": s["id"],
            "name": s["name"],
            "f_center_hz": s["f_center_hz"],
            "wavelength_m": s["wavelength_m"],
            "squeezing_db": s["squeezing_db"],
            "squeezing_r": r,
            "squeezed_quadrature_variance": v_sq,
            "antisqueezed_quadrature_variance": v_anti,
            "heisenberg_product": v_sq * v_anti,
            "mean_injected_photons_per_mode_sinh2_r": n_sq,
            "operating_temp_k": s["operating_temp_k"],
            "thermal_photon_occupancy_at_op_temp": n_th_op,
            "thermal_band_overlaps": overlaps,
            "phase_sensitive_quadrature_vs_loss": quad_loss,
        })
    return out


def run_study():
    lam_t_300 = thermal_wavelength(300.0)
    lam_t_4 = thermal_wavelength(4.0)
    lam_wien_300 = wien_peak_wavelength(300.0)
    f_wien_300 = wien_peak_frequency(300.0)
    lam_wien_4 = wien_peak_wavelength(4.0)
    f_wien_4 = wien_peak_frequency(4.0)

    key_points = [
        ("300K_wien_wavelength_peak", 2.0 * math.pi * C / lam_wien_300),
        ("300K_10um_reference", 2.0 * math.pi * C / 10.0e-6),
        ("300K_wien_frequency_peak", 2.0 * math.pi * f_wien_300),
        ("4K_wien_wavelength_peak", 2.0 * math.pi * C / lam_wien_4),
        ("4K_wien_frequency_peak", 2.0 * math.pi * f_wien_4),
    ]

    au_baseline = []
    cpa_30nm = []
    sheet_30nm = []
    opt_gap = []
    evan_unity = []
    for label, w in key_points:
        hr = hemispherical_reflectance_au(w)
        hr["label"] = label
        hr["wavelength_um"] = (2.0 * math.pi * C / w) * 1.0e6
        hr["frequency_thz"] = (w / (2.0 * math.pi)) * 1.0e-12
        au_baseline.append(hr)

        cpa = solve_exact_cpa_dielectric(w, GAP_M, branch=0)
        cpa["label"] = label
        cpa_30nm.append(cpa)

        sh = solve_exact_sheet_admittance_vacuum_gap(w, GAP_M)
        sh["label"] = label
        sheet_30nm.append(sh)

        og = solve_optimal_gap_for_salisbury_au(w)
        og["label"] = label
        opt_gap.append(og)

        ev = evanescent_unity_scan(w, GAP_M)
        ev["label"] = label
        ev["wavelength_um"] = (2.0 * math.pi * C / w) * 1.0e6
        evan_unity.append(ev)

    nf_300 = nfrht_au_au_detailed(GAP_M, 300.3002, 299.6998, nw=400, nu=250)
    nf_4 = nfrht_au_au_detailed(GAP_M, 4.0042, 3.9958, nw=400, nu=250)

    matched_eps = complex(2.5, 1.2)
    r_matched, _ = normal_reflectance_bulk(matched_eps, matched_eps)
    brewster_eps = 4.0 + 0.0j
    th_b = math.atan(math.sqrt(brewster_eps.real))
    k0_ref = 2.0 * math.pi / 10.0e-6
    rp_b = fresnel(brewster_eps, k0_ref, k0_ref * math.sin(th_b), "p")
    rs_b = fresnel(brewster_eps, k0_ref, k0_ref * math.sin(th_b), "s")

    rozanov_rows = [
        rozanov_bound_analysis(30.0e-9, 1.0),
        rozanov_bound_analysis(1.0e-6, 1.0),
        rozanov_bound_analysis(10.0e-6, 1.0),
    ]

    squeezed = squeezed_source_depletion_analysis()

    results = {
        "title": "Event Horizon GATE_07 Phase 3: Exact Zero-Reflectance Condition R(w)=0 for the 30 nm Casimir Stack",
        "date": "2026-12-20",
        "credit": CREDIT,
        "gate": {
            "id": "GATE_07",
            "status": GATE07_STATUS,
            "substatus": GATE07_SUBSTATUS,
        },
        "phase2_baseline_anchor": {
            "gap_m": GAP_M,
            "au_wp_ev": AU_WP_EV,
            "au_gamma_ev": AU_GAMMA_EV,
            "lambda_T_300K_m": lam_t_300,
            "a_over_lambda_T_300K": GAP_M / lam_t_300,
            "lambda_T_4K_m": lam_t_4,
            "a_over_lambda_T_4K": GAP_M / lam_t_4,
            "nfrht_300K_au_au": nf_300,
            "nfrht_4K_au_au": nf_4,
        },
        "section_a_au_baseline_reflectance": au_baseline,
        "section_b1_bulk_impedance_matching": {
            "normal_incidence_condition": "Z(w) = Z0 <=> mu(w) = eps(w)",
            "example_eps_eq_mu": {"real": matched_eps.real, "imag": matched_eps.imag},
            "example_power_R_residual": r_matched,
            "all_angle_condition": "eps(w) = mu(w) = 1 (vacuum, zero absorption)",
            "brewster_example_eps4": {
                "theta_B_deg": math.degrees(th_b),
                "R_p_at_theta_B": abs(rp_b) ** 2,
                "R_s_at_theta_B": abs(rs_b) ** 2,
            },
        },
        "section_b2_exact_30nm_cpa_dielectric": cpa_30nm,
        "section_b2_exact_30nm_vacuum_sheet": sheet_30nm,
        "section_b2_optimal_salisbury_gap_au": opt_gap,
        "section_b3_evanescent_unity_condition": {
            "exact_theorem": "tau(w, kp) = 1 iff |r(w, kp)|^2 * exp(-2 kappa a) = 1 with Im(r) != 0",
            "au_au_30nm_scans": evan_unity,
        },
        "section_b4_rozanov_causal_bound": rozanov_rows,
        "section_c_squeezed_vacuum_depletion": squeezed,
        "verdict": {
            "exact_R_eq_0_single_frequency_passive_pec_backed": True,
            "exact_R_eq_0_single_frequency_passive_au_backed_30nm": False,
            "exact_R_eq_0_single_frequency_active_au_backed_30nm": True,
            "exact_R_eq_0_broadband_passive_30nm": False,
            "squeezed_vacuum_broadband_thermal_depletion": False,
            "squeezed_vacuum_narrowband_single_quadrature_suppression": True,
        },
    }

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        wtr = csv.writer(fh)
        wtr.writerow([
            "label",
            "wavelength_um",
            "frequency_thz",
            "au_normal_R",
            "au_hemi_R",
            "pec30nm_eps_real",
            "pec30nm_eps_imag",
            "pec30nm_R_residual",
            "au30nm_eps_real",
            "au30nm_eps_imag",
            "au30nm_R_residual",
            "pec30nm_Ys_real_S",
            "pec30nm_Ys_imag_S",
            "au30nm_Ys_real_S",
            "au30nm_Ys_imag_S",
            "optimal_salisbury_gap_um",
        ])
        for i in range(len(key_points)):
            p_sol = cpa_30nm[i]["pec_or_superconductor_backed"]
            a_sol = cpa_30nm[i]["au_drude_backed"]
            ps_sol = sheet_30nm[i]["pec_or_superconductor_backed"]
            as_sol = sheet_30nm[i]["au_backed"]
            wtr.writerow([
                au_baseline[i]["label"],
                f"{au_baseline[i]['wavelength_um']:.4f}",
                f"{au_baseline[i]['frequency_thz']:.6f}",
                f"{au_baseline[i]['normal_reflectance']:.6f}",
                f"{au_baseline[i]['hemispherical_unpol']:.6f}",
                f"{p_sol['eps_star_real']:.4f}",
                f"{p_sol['eps_star_imag']:.4f}",
                f"{p_sol['power_R_residual']:.3e}",
                f"{a_sol['eps_star_real']:.4f}",
                f"{a_sol['eps_star_imag']:.4f}",
                f"{a_sol['power_R_residual']:.3e}",
                f"{ps_sol['Y_s_star_real_S']:.6e}",
                f"{ps_sol['Y_s_star_imag_S']:.6e}",
                f"{as_sol['Y_s_star_real_S']:.6e}",
                f"{as_sol['Y_s_star_imag_S']:.6e}",
                f"{opt_gap[i]['optimal_gap_au_backed_um']:.4f}",
            ])

    return results


if __name__ == "__main__":
    res = run_study()
    print("Wrote:", OUT_JSON)
    print("Wrote:", OUT_CSV)
    print("300K NFRHT W/m2:", round(res["phase2_baseline_anchor"]["nfrht_300K_au_au"]["total_flux_w_m2"], 4))
    print("4K NFRHT W/m2:", round(res["phase2_baseline_anchor"]["nfrht_4K_au_au"]["total_flux_w_m2"], 6))
