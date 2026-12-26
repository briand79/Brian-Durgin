import csv
import hashlib
import json
import math
import os
import sys

sys.dont_write_bytecode = True


HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
C = 299792458.0
KB = 1.380649e-23
MU0 = 4.0 * math.pi * 1.0e-7
EPS0 = 1.0 / (MU0 * C * C)
Z0 = MU0 * C
Y0 = 1.0 / Z0
OMEGA_SR = 4.0 * math.pi
PSI0_HZ = 1000.0
GAMMA_SYNC = 0.05
TAU_SYNC_S = 20.0
ELL0_M = 1.0
GAP_NOMINAL_M = 30.0e-9
TSC_NOMINAL_M = 1000.0e-9
CASIMIR_PRESSURE_PA = 1605.0
K_CRIT_OVER_A_N_M3 = 2.14e11
TORR_PA = 101325.0 / 760.0
N2_BALLISTIC_1ATM_300K_W_M2K = 80414.0
NFRHT_AU_AU_300K_W_M2K = 734.2
NFRHT_AU_AU_4K_FLUX_W_M2 = 0.02483
CRYO_BUDGET_4K_W = 1.5
CRYO_BUDGET_4K_BRIEF_W = 1.0
CRYO_BUDGET_20MK_W = 100.0e-6
PROBE_DISSIPATION_CEILING_W = 1.0e-9
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
GATE07_STATUS = "OPEN_PHYSICAL_SOURCE_REQUIRED"
GATE07_SUBSTATUS = "HOLD_SOURCE_OPEN"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PHASE5_DIR = "/workspace/event_horizon_gate07_phase5_nbtin_cfrp_2026-12-20"
PHASE5_JSON = os.path.join(PHASE5_DIR, "gate07_nbtin_cfrp_results_2026-12-20.json")
OUT_JSON = os.path.join(BASE_DIR, "gate07_phase6_lab_budget_2026-12-20.json")
OUT_CSV = os.path.join(BASE_DIR, "gate07_phase6_acceptance_gates_2026-12-20.csv")

sys.path.insert(0, PHASE5_DIR)
import gate07_nbtin_cfrp_stack as p5

FUSED = p5.BUFFER_MATERIALS[0]
SIC = p5.BUFFER_MATERIALS[1]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def load_phase5():
    with open(PHASE5_JSON, "r", encoding="utf-8") as fh:
        return json.load(fh)


def db10(x):
    return 10.0 * math.log10(max(x, 1.0e-300))


def photon_occupation(f_hz, t_k):
    if t_k <= 0.0:
        return 0.0
    x = H_PLANCK * f_hz / (KB * t_k)
    if x > 700.0:
        return math.exp(-x)
    return 1.0 / math.expm1(x)


def back_admittance(f_hz, t_k, t_sc_m, gap_m, buf):
    p5.GAP_M = gap_m
    w = 2.0 * math.pi * f_hz
    data = p5.stack_back_admittance(w, t_k, t_sc_m, buf)
    p5.GAP_M = GAP_NOMINAL_M
    return data


def nominal_sheet(f_hz, t_k, buf):
    data = back_admittance(f_hz, t_k, TSC_NOMINAL_M, GAP_NOMINAL_M, buf)
    y_in = data["y_in"]
    y_s = Y0 - y_in
    w = 2.0 * math.pi * f_hz
    return {
        "R_sq_Ohm_sq": 1.0 / y_s.real,
        "C_sq_F": y_in.imag / w,
        "passive": data["sc"]["sub_gap"] and y_s.real > 0.0,
        "back": data,
    }


def reflectance(f_hz, t_k, r_sq, c_sq, t_sc_m, gap_m, buf):
    data = back_admittance(f_hz, t_k, t_sc_m, gap_m, buf)
    w = 2.0 * math.pi * f_hz
    y_s = complex(1.0 / r_sq, -w * c_sq)
    r = (Y0 - (y_s + data["y_in"])) / (Y0 + y_s + data["y_in"])
    return abs(r) ** 2


def find_dip(f0, t_k, r_sq, c_sq, t_sc_m, gap_m, buf, span=0.02, n=4000):
    best_v = float("inf")
    best_f = f0
    for i in range(-n, n + 1):
        f = f0 * (1.0 + span * i / n)
        v = reflectance(f, t_k, r_sq, c_sq, t_sc_m, gap_m, buf)
        if v < best_v:
            best_v = v
            best_f = f
    step = span * f0 / n
    centre = best_f
    for _ in range(4):
        lo = centre - step
        hi = centre + step
        step = step / 40.0
        m = int(round((hi - lo) / step))
        for i in range(m + 1):
            f = lo + i * step
            v = reflectance(f, t_k, r_sq, c_sq, t_sc_m, gap_m, buf)
            if v < best_v:
                best_v = v
                best_f = f
                centre = f
    return best_v, best_f


def bandwidth_below(f_dip, t_k, r_sq, c_sq, t_sc_m, gap_m, buf, r_thresh):
    edges = []
    for sign in (-1.0, 1.0):
        lo = 0.0
        hi = 1.0e-7 * f_dip
        while hi < 0.05 * f_dip and reflectance(f_dip + sign * hi, t_k, r_sq, c_sq, t_sc_m, gap_m, buf) < r_thresh:
            hi *= 2.0
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if reflectance(f_dip + sign * mid, t_k, r_sq, c_sq, t_sc_m, gap_m, buf) < r_thresh:
                lo = mid
            else:
                hi = mid
        edges.append(0.5 * (lo + hi))
    return edges[0] + edges[1]


def retuned_c_sq(f_hz, t_k, t_sc_m, gap_m, buf):
    data = back_admittance(f_hz, t_k, t_sc_m, gap_m, buf)
    return data["y_in"].imag / (2.0 * math.pi * f_hz)


def limit_search(func, thr_db, hi_max):
    if func(0.0) > thr_db:
        return 0.0
    if func(hi_max) <= thr_db:
        return hi_max
    lo = 0.0
    hi = hi_max
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if func(mid) <= thr_db:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def operating_points(phase5):
    f_b = C / p5.wien_peak_wavelength(4.0)
    return [
        {"id": "Bench_A", "label": "6.0 GHz at 20 mK", "f_Hz": 6.0e9, "T_K": 0.02},
        {"id": "Bench_B", "label": "413.8 GHz at 4.0 K", "f_Hz": f_b, "T_K": 4.0},
    ]


def phase5_row(phase5, label, t_sc_nm=1000.0, buf="Fused_Silica_CMP"):
    for row in phase5["em_5_layer_sweep"]:
        if row["buffer"] == buf and row["op_label"] == label and row["t_sc_nm"] == t_sc_nm:
            return row
    raise KeyError(label)


def tolerance_sensitivity(phase5):
    out = []
    labels = {"Bench_A": "6GHz_20mK_JPA", "Bench_B": "413.8GHz_4K_Wien"}
    for op in operating_points(phase5):
        f0 = op["f_Hz"]
        t_k = op["T_K"]
        nom = nominal_sheet(f0, t_k, FUSED)
        r0 = nom["R_sq_Ohm_sq"]
        c0 = nom["C_sq_F"]
        ref = phase5_row(phase5, labels[op["id"]])
        cases = []
        for pct in (-5.0, -2.0, -1.0, 1.0, 2.0, 5.0):
            cases.append(("R_sq", pct, "%", r0 * (1.0 + pct / 100.0), c0, TSC_NOMINAL_M, GAP_NOMINAL_M))
        for dd in (-1.0, -0.5, 0.5, 1.0):
            cases.append(("gap_d", dd, "nm", r0, c0, TSC_NOMINAL_M, GAP_NOMINAL_M + dd * 1.0e-9))
        for dt in (-100.0, 100.0):
            cases.append(("t_sc", dt, "nm", r0, c0, TSC_NOMINAL_M + dt * 1.0e-9, GAP_NOMINAL_M))
        rows = []
        for param, delta, unit, r_sq, c_sq, t_sc, gap in cases:
            at_f0 = reflectance(f0, t_k, r_sq, c_sq, t_sc, gap, FUSED)
            dip_v, f_dip = find_dip(f0, t_k, r_sq, c_sq, t_sc, gap, FUSED)
            q_dip = f_dip / bandwidth_below(f_dip, t_k, r_sq, c_sq, t_sc, gap, FUSED, 0.5) if dip_v < 0.5 else None
            c_ret = retuned_c_sq(f0, t_k, t_sc, gap, FUSED)
            ret_v = reflectance(f0, t_k, r_sq, c_ret, t_sc, gap, FUSED)
            rows.append({
                "parameter": param,
                "delta": delta,
                "unit": unit,
                "S11sq_at_design_f0_dB": db10(at_f0),
                "dip_depth_fixed_sheet_dB": db10(dip_v),
                "f_dip_Hz": f_dip,
                "f_dip_shift_Hz": f_dip - f0,
                "f_dip_shift_ppm": (f_dip / f0 - 1.0) * 1.0e6,
                "bw_3dB_Hz_at_dip": f_dip / q_dip if q_dip else None,
                "Q_3dB_at_dip": q_dip,
                "passes_minus20dB_at_design_f0": db10(at_f0) <= -20.0,
                "passes_minus30dB_at_design_f0": db10(at_f0) <= -30.0,
                "dip_depth_passes_minus20dB": db10(dip_v) <= -20.0,
                "dip_depth_passes_minus30dB": db10(dip_v) <= -30.0,
                "C_sq_retune_F": c_ret,
                "C_sq_retune_fractional_change": c_ret / c0 - 1.0,
                "S11sq_at_design_f0_after_C_sq_retune_dB": db10(ret_v),
            })
        limits = {}
        for thr in (-20.0, -30.0):
            key = "minus%d_dB" % int(-thr)
            lim_rp = limit_search(lambda x: db10(reflectance(f0, t_k, r0 * (1.0 + x), c0, TSC_NOMINAL_M, GAP_NOMINAL_M, FUSED)), thr, 2.0)
            lim_rm = limit_search(lambda x: db10(reflectance(f0, t_k, r0 * (1.0 - x), c0, TSC_NOMINAL_M, GAP_NOMINAL_M, FUSED)), thr, 0.95)
            lim_dp = limit_search(lambda x: db10(reflectance(f0, t_k, r0, c0, TSC_NOMINAL_M, GAP_NOMINAL_M + x, FUSED)), thr, 5.0e-9)
            lim_dm = limit_search(lambda x: db10(reflectance(f0, t_k, r0, c0, TSC_NOMINAL_M, GAP_NOMINAL_M - x, FUSED)), thr, 5.0e-9)
            lim_tp = limit_search(lambda x: db10(reflectance(f0, t_k, r0, c0, TSC_NOMINAL_M + x, GAP_NOMINAL_M, FUSED)), thr, 4.0e-6)
            lim_tm = limit_search(lambda x: db10(reflectance(f0, t_k, r0, c0, TSC_NOMINAL_M - x, GAP_NOMINAL_M, FUSED)), thr, 0.8e-6)
            limits[key] = {
                "R_sq_plus_pct": lim_rp * 100.0,
                "R_sq_minus_pct": lim_rm * 100.0,
                "gap_plus_nm": lim_dp * 1.0e9,
                "gap_minus_nm": lim_dm * 1.0e9,
                "t_sc_plus_nm": lim_tp * 1.0e9,
                "t_sc_minus_nm": lim_tm * 1.0e9,
            }
        dip_limits = {}
        for thr in (-20.0, -30.0):
            key = "minus%d_dB" % int(-thr)

            def gap_dip(x):
                v, _ = find_dip(f0, t_k, r0, c0, TSC_NOMINAL_M, GAP_NOMINAL_M + x, FUSED)
                return db10(v)

            dip_limits[key] = {
                "gap_plus_nm_for_dip_depth": limit_search(gap_dip, thr, 10.0e-9) * 1.0e9,
                "R_sq_plus_pct_for_dip_depth": limit_search(lambda x: db10(find_dip(f0, t_k, r0 * (1.0 + x), c0, TSC_NOMINAL_M, GAP_NOMINAL_M, FUSED)[0]), thr, 2.0) * 100.0,
            }
        rows_tsc = []
        for t_nm in (900.0, 1000.0, 1100.0, 1369.2, 1500.0):
            t_sc = t_nm * 1.0e-9
            data = back_admittance(f0, t_k, t_sc, GAP_NOMINAL_M, FUSED)
            y_s = Y0 - data["y_in"]
            ps = p5.compute_power_split(y_s, data, t_sc, FUSED)
            dip_v, f_dip = find_dip(f0, t_k, r0, c0, t_sc, GAP_NOMINAL_M, FUSED)
            rows_tsc.append({
                "t_sc_nm": t_nm,
                "london_shield_factor": math.exp(-2.0 * t_sc / data["sc"]["lambda_L_m"]),
                "eta_CFRP": ps["eta_CFRP"],
                "eta_front": ps["eta_front"],
                "S11sq_at_design_f0_with_nominal_sheet_dB": db10(reflectance(f0, t_k, r0, c0, t_sc, GAP_NOMINAL_M, FUSED)),
                "dip_depth_fixed_sheet_dB": db10(dip_v),
                "f_dip_shift_ppm": (f_dip / f0 - 1.0) * 1.0e6,
            })
        c_gap_limits = {}
        for thr in (-20.0, -30.0):
            key = "minus%d_dB" % int(-thr)
            c_gap_limits[key] = limits[key]["gap_plus_nm"]
        out.append({
            "bench": op["id"],
            "label": op["label"],
            "frequency_Hz": f0,
            "T_K": t_k,
            "nominal": {
                "R_sq_Ohm_sq": r0,
                "C_sq_F": c0,
                "phase5_R_sq_Ohm_sq": ref["R_sq_Ohm_sq"],
                "phase5_Q_loaded": ref["q_loaded"],
                "phase5_bw_20dB_Hz": ref["bw_20dB_Hz"],
                "phase5_eta_front": ref["eta_front"],
                "phase5_eta_CFRP": ref["eta_CFRP"],
                "S11sq_nominal_dB": db10(reflectance(f0, t_k, r0, c0, TSC_NOMINAL_M, GAP_NOMINAL_M, FUSED)),
                "bw_20dB_Hz_check": bandwidth_below(f0, t_k, r0, c0, TSC_NOMINAL_M, GAP_NOMINAL_M, FUSED, 0.01),
            },
            "sensitivity_rows": rows,
            "fixed_sheet_design_frequency_limits": limits,
            "dip_depth_limits": dip_limits,
            "t_sc_thickness_rows": rows_tsc,
        })
    return out


def attenuator_chain(f_hz, stages):
    n = photon_occupation(f_hz, stages[0][0])
    trace = [{"stage": "source", "T_K": stages[0][0], "attenuation_dB": 0.0, "n_th": n}]
    for t_k, att_db in stages[1:]:
        g = 10.0 ** (-att_db / 10.0)
        n = g * n + (1.0 - g) * photon_occupation(f_hz, t_k)
        trace.append({"stage": "attenuator", "T_K": t_k, "attenuation_dB": att_db, "n_th": n})
    return n, trace


def bench_a_link_budget():
    f = 6.0e9
    stages = [(300.0, 0.0), (50.0, 0.0), (4.0, 20.0), (0.8, 10.0), (0.1, 10.0), (0.02, 20.0)]
    n_in, trace = attenuator_chain(f, stages)
    stages_less = [(300.0, 0.0), (50.0, 0.0), (4.0, 10.0), (0.8, 6.0), (0.1, 6.0), (0.02, 8.0)]
    n_less, trace_less = attenuator_chain(f, stages_less)
    t_q = H_PLANCK * f / KB
    amps = {
        "JPA_phase_preserving_quantum_limited": 0.5 * t_q,
        "cryo_HEMT_typical": 2.0,
    }
    p_probe_candidates = [1.0e-9, 1.0e-10, 1.0e-11, 1.0e-12]
    snr_rows = []
    for amp, t_n in amps.items():
        n_amp = t_n / t_q
        psd = H_PLANCK * f * (n_amp + 0.5)
        for p_inc in p_probe_candidates:
            for rl_db in (-20.0, -30.0):
                p_refl = p_inc * 10.0 ** (rl_db / 10.0)
                b_single = p_refl / (psd * 1.0e4)
                for ifbw in (1.0e3, 1.0e2, 1.0e1):
                    averages = max(1.0, ifbw / b_single)
                    t_avg = averages / ifbw
                    snr_rows.append({
                        "amplifier": amp,
                        "T_noise_K": t_n,
                        "P_incident_W": p_inc,
                        "return_loss_dB": rl_db,
                        "P_reflected_W": p_refl,
                        "noise_psd_W_per_Hz": psd,
                        "max_noise_bandwidth_for_40dB_SNR_Hz": b_single,
                        "IFBW_Hz": ifbw,
                        "coherent_averages_required": averages,
                        "averaging_time_s": t_avg,
                    })
    dissipation = []
    for p_inc in p_probe_candidates:
        dissipation.append({
            "P_incident_W": p_inc,
            "absorbed_fraction_at_match": 1.0,
            "P_dissipated_W": p_inc,
            "below_1nW": p_inc < PROBE_DISSIPATION_CEILING_W or math.isclose(p_inc, PROBE_DISSIPATION_CEILING_W),
            "fraction_of_20mK_budget": p_inc / CRYO_BUDGET_20MK_W,
        })
    self_heating = []
    for p_diss in (1.0e-9, 1.0e-10, 1.0e-11):
        for g_link in (1.0e-6, 1.0e-7):
            dt = p_diss / g_link
            self_heating.append({
                "P_dissipated_W": p_diss,
                "assumed_sample_to_MXC_thermal_conductance_W_per_K": g_link,
                "delta_T_mK": dt * 1.0e3,
                "T_sample_K": 0.02 + dt,
                "within_1mK_of_20mK": dt <= 1.0e-3,
            })
    line_loss = []
    for total_db in (60.0,):
        for p_inc in (1.0e-10,):
            line_loss.append({
                "input_attenuation_dB": total_db,
                "P_at_sample_W": p_inc,
                "P_at_300K_source_port_W": p_inc * 10.0 ** (total_db / 10.0),
                "P_at_300K_source_port_dBm": 10.0 * math.log10(p_inc * 10.0 ** (total_db / 10.0) / 1.0e-3),
            })
    n_4k = photon_occupation(f, 4.0)
    return {
        "frequency_Hz": f,
        "T_sample_K": 0.02,
        "hf_over_k_K": t_q,
        "n_th_sample_at_20mK": photon_occupation(f, 0.02),
        "n_th_at_4K": n_4k,
        "input_chain_60dB": {"stages": trace, "n_th_at_sample": n_in, "n_th_much_less_than_1": n_in < 0.01},
        "input_chain_30dB_comparison": {"stages": trace_less, "n_th_at_sample": n_less, "n_th_much_less_than_1": n_less < 0.01},
        "readout_chain": "VNA -> cold attenuator stack (20 dB @ 4 K, 10 dB @ 0.8 K, 10 dB @ 100 mK, 20 dB @ 20 mK) -> directional coupler / circulator -> sample -> circulators -> JPA at 20 mK -> cryo HEMT at 4 K -> room-temperature VNA receiver",
        "probe_power": dissipation,
        "probe_power_ceiling_rule": "P_incident <= 1 nW keeps dissipated power <= 1 nW; recommended operating probe P_incident = 100 pW (10x margin)",
        "line_drive_levels": line_loss,
        "snr_budget": snr_rows,
        "self_heating_estimate": self_heating,
        "negative_control_note": "Same stack and same 6 GHz sheet measured at 4 K must NOT reach -20 dB; Phase 5 shows 6 GHz at 4 K is over-damped.",
    }


def bench_b_link_budget():
    f = C / p5.wien_peak_wavelength(4.0)
    t_q = H_PLANCK * f / KB
    n_4k = photon_occupation(f, 4.0)
    n_300 = photon_occupation(f, 300.0)
    sources = []
    for p_src_w, label in ((1.0e-4, "VDI WR2.2AMC-style multiplier chain, conservative 100 uW"), (1.0e-3, "VDI high-power 1 mW class")):
        for cold_loss_db in (10.0, 20.0):
            p_sample = p_src_w * 10.0 ** (-cold_loss_db / 10.0)
            sources.append({
                "source": label,
                "P_source_W": p_src_w,
                "quasi_optical_plus_window_loss_dB": cold_loss_db,
                "P_at_sample_W": p_sample,
                "P_reflected_at_minus30dB_W": p_sample * 1.0e-3,
                "fraction_of_4K_budget_1W": p_sample / CRYO_BUDGET_4K_BRIEF_W,
            })
    detectors = []
    for nep, label, tau in ((1.0e-13, "cryogenic Si bolometer at 4 K (typical NEP 1e-13 W/rtHz)", 1.0e-3), (1.0e-12, "4 K composite bolometer conservative", 1.0e-2), (3.0e-12, "room-temperature Schottky subharmonic mixer (NEP-equivalent)", 1.0e-6)):
        for p_sample in (1.0e-5, 1.0e-6):
            p_refl = p_sample * 1.0e-3
            b_single = (p_refl / (nep * 1.0e2)) ** 2
            detectors.append({
                "detector": label,
                "NEP_W_per_rtHz": nep,
                "P_at_sample_W": p_sample,
                "P_reflected_at_minus30dB_W": p_refl,
                "max_ENBW_for_40dB_SNR_Hz": b_single,
                "integration_time_for_1Hz_ENBW_s": 0.5,
                "note": "SNR power ratio = (P_refl / (NEP sqrt(ENBW)))^2; 40 dB means ratio 1e4",
            })
    sigma_sb = 5.670374419e-8
    apertures = []
    for d_mm in (10.0, 25.0):
        a = math.pi * (0.5 * d_mm * 1.0e-3) ** 2
        p_300 = sigma_sb * 300.0 ** 4 * a
        for filt_rej_db, filt in ((30.0, "single Zitex G108 + HDPE"), (60.0, "Zitex G108 + Zitex G104 + HDPE stack, cold")):
            apertures.append({
                "window_diameter_mm": d_mm,
                "window_area_m2": a,
                "unfiltered_300K_blackbody_load_W": p_300,
                "filter": filt,
                "IR_rejection_dB_assumed": filt_rej_db,
                "filtered_IR_load_W": p_300 * 10.0 ** (-filt_rej_db / 10.0),
            })
    conduction = []
    for mat, k_int, area_mm2, length_mm in (("G10_CR_thin_wall_support", 0.05, 20.0, 100.0), ("stainless_steel_coax_or_waveguide_wall", 0.3, 2.0, 150.0)):
        q = k_int * (area_mm2 * 1.0e-6) / (length_mm * 1.0e-3)
        conduction.append({
            "path": mat,
            "integrated_conductivity_4K_to_50K_W_per_m": k_int,
            "cross_section_mm2": area_mm2,
            "length_mm": length_mm,
            "heat_load_W_approx": q,
        })
    thermal_total = sum(c["heat_load_W_approx"] for c in conduction) + apertures[-1]["filtered_IR_load_W"] + 1.0e-5
    standards = [
        {"standard": "short", "implementation": "polished gold-coated flat mirror at the sample plane", "expected": "|S11| = 1 (0 dB), reference phase plane"},
        {"standard": "load", "implementation": "cryogenic absorbing wedge / Eccosorb-equivalent tilted load behind the same optics", "expected": "residual reflection floor sets dynamic-range floor, target <= -40 dB"},
        {"standard": "offset_short", "implementation": "gold mirror displaced by lambda/8 at 413.8 GHz = 90.6 um using piezo stage", "expected": "phase quadrature check of calibration"},
        {"standard": "empty_cavity_reference", "implementation": "back mirror + gap without patterned front sheet (bare NbTiN mirror)", "expected": "|S11| near 0 dB across 350-500 GHz; divides out window and filter ripple"},
        {"standard": "room_temperature_verification", "implementation": "repeat short/load at 300 K before cooldown", "expected": "drift < 0.2 dB"},
    ]
    return {
        "frequency_Hz": f,
        "wavelength_um": C / f * 1.0e6,
        "T_sample_K": 4.0,
        "hf_over_k_K": t_q,
        "n_th_at_4K": n_4k,
        "n_th_at_300K": n_300,
        "instrument": "VNA-driven VDI sub-THz extender (WR2.2, 325-500 GHz) with quasi-optical off-axis ellipsoidal or parabolic mirrors, HDPE vacuum window, cold Zitex/HDPE IR filters, and cryogenic bolometer or extender receiver",
        "source_budget": sources,
        "detector_budget": detectors,
        "ir_filter_load": apertures,
        "conduction_load": conduction,
        "thermal_load_total_estimate_W": thermal_total,
        "cooling_power_4K_brief_W": CRYO_BUDGET_4K_BRIEF_W,
        "cooling_power_4K_phase2_anchor_W": CRYO_BUDGET_4K_W,
        "thermal_margin_vs_1W": CRYO_BUDGET_4K_BRIEF_W / thermal_total,
        "calibration_standards": standards,
        "frequency_sweep": "350-500 GHz, step <= 5 MHz near 413.8 GHz (dip -20 dB bandwidth 166.3 MHz), wider step elsewhere",
    }


def gap_metrology():
    areas = []
    for label, a_m2 in (("1 mm x 1 mm", 1.0e-6), ("2 mm x 2 mm", 4.0e-6), ("5 mm diameter circle", math.pi * (2.5e-3) ** 2)):
        c = EPS0 * a_m2 / GAP_NOMINAL_M
        rows = {"area_label": label, "area_m2": a_m2, "C_gap_F": c, "C_gap_pF": c * 1.0e12}
        sens = []
        for dd_nm in (0.001, 0.01, 0.1, 0.5, 1.0):
            dc_over_c = dd_nm * 1.0e-9 / GAP_NOMINAL_M
            sens.append({
                "delta_d_nm": dd_nm,
                "fractional_dC_over_C": dc_over_c,
                "delta_C_fF": c * dc_over_c * 1.0e15,
            })
        rows["sensitivity"] = sens
        rows["stray_note"] = "absolute gap needs fringe-field and pad-stray calibration against interferometric reference; differential tracking resolves sub-pm changes"
        areas.append(rows)
    ballistic = []
    for t_gas in (300.0, 77.0, 4.0):
        g_1atm = N2_BALLISTIC_1ATM_300K_W_M2K * math.sqrt(300.0 / t_gas)
        for p_torr in (760.0, 1.0e-5, 1.0e-7, 1.0e-9, 1.0e-10):
            g = g_1atm * p_torr / 760.0
            ballistic.append({
                "T_gas_K": t_gas,
                "P_Torr": p_torr,
                "ballistic_conductance_W_m2K": g,
                "ratio_to_300K_Au_Au_NFRHT_conductance": g / NFRHT_AU_AU_300K_W_M2K,
            })
    thresholds = []
    for t_gas in (300.0, 77.0, 4.0):
        g_1atm = N2_BALLISTIC_1ATM_300K_W_M2K * math.sqrt(300.0 / t_gas)
        p = 760.0 * (1.0e-4 * NFRHT_AU_AU_300K_W_M2K) / g_1atm
        thresholds.append({
            "T_gas_K": t_gas,
            "P_Torr_where_ballistic_equals_1e-4_of_NFRHT": p,
            "margin_factor_at_1e-9_Torr": p / 1.0e-9,
        })
    mfp_nm = 69.44
    kn = mfp_nm / 30.0
    pullin = []
    p5data = load_phase5()
    for row in p5data["casimir_pullin_mechanics"]["plate_grid"]:
        if row["material"].startswith("M55J") and row["h_mm"] == 5.0:
            pullin.append({
                "aperture_L_mm": row["aperture_L_mm"],
                "h_cfrp_mm": row["h_mm"],
                "k_eff_over_A_N_m3": row["k_eff_over_A_N_m3"],
                "phase5_pullin_safety_factor": row["pullin_safety_factor"],
                "phase5_w_max_nm": row["w_max_nm"],
                "passes_SF_100x": row["pullin_safety_factor"] >= 100.0,
            })
    bow = []
    for row in p5data["cryo_bow_sweep"]:
        if row["buffer"] == "Fused_Silica_CMP" and row["h_cfrp_mm"] == 5.0 and row["cooldown"] == "300K_to_20mK":
            bow.append({
                "aperture_L_mm": row["aperture_L_mm"],
                "bow_clt_nm": row["bow_clt_nm"],
                "passes_bow_lt_1nm": abs(row["bow_clt_nm"]) < 1.0,
            })
    gap_uniformity = []
    for b in bow:
        gap_uniformity.append({
            "aperture_L_mm": b["aperture_L_mm"],
            "cryo_bow_nm": b["bow_clt_nm"],
            "bow_over_gap_fraction": b["bow_clt_nm"] / 30.0,
        })
    spacer = {
        "electrostatic_note": "capacitive sensing uses a small AC excitation; keep sensing voltage low so electrostatic pressure eps0 V^2 / (2 d^2) stays below 1 percent of Casimir pressure",
        "V_max_for_1pct_Pc_V": math.sqrt(2.0 * 0.01 * CASIMIR_PRESSURE_PA * GAP_NOMINAL_M ** 2 / EPS0),
    }
    return {
        "formula": "C_gap = eps0 * A / d",
        "gap_nominal_nm": 30.0,
        "capacitive_sensing": areas,
        "electrostatic_limit": spacer,
        "flatness_requirements": {
            "buffer_Rq_primary_nm": 0.20,
            "buffer_Rq_alt_SiC_nm": 0.25,
            "acceptance_Rq_max_nm": 0.25,
            "cryo_bow_max_nm": 1.0,
            "method": "AFM (1 um and 10 um scans) plus white-light / phase-shifting interferometry over the full aperture, before and after cooldown witness",
        },
        "cryo_bow_5mm_cfrp_fused_silica": bow,
        "gap_uniformity": gap_uniformity,
        "uhv": {
            "phase4_rule": "purge ONLY the outer transfer/load-lock chamber with dry N2; keep the 30 nm Casimir cavity under vacuum",
            "phase4_cavity_threshold_Torr": 1.0e-5,
            "phase6_cavity_threshold_Torr": 1.0e-9,
            "N2_ballistic_1atm_300K_W_m2K": N2_BALLISTIC_1ATM_300K_W_M2K,
            "Knudsen_number_1atm_300K": kn,
            "ballistic_table": ballistic,
            "pressure_thresholds_1e-4_of_NFRHT": thresholds,
        },
        "pull_in": pullin,
        "mechanical_interlocks": [
            "three-point piezo or differential-screw gap actuators with capacitive feedback on three pads",
            "hard mechanical stop set at 20 nm minimum gap during approach",
            "approach rate <= 0.1 nm/s inside 100 nm, stop if any pad gap < 25 nm or tilt-induced gap difference > 1 nm",
            "passive spacer posts or bonded SU-8/SiO2 pillars outside the optical aperture sized to 30 nm after cryo contraction witness",
            "cryo contraction compensation: re-trim gap at base temperature using capacitive readout",
        ],
    }


def negative_control():
    phase5 = load_phase5()
    f0 = 6.0e9
    nom = nominal_sheet(f0, 0.02, FUSED)
    rows = []
    for t_k in (0.02, 0.5, 1.0, 2.0, 3.0, 4.0):
        dip_v, f_dip = find_dip(f0, t_k, nom["R_sq_Ohm_sq"], nom["C_sq_F"], TSC_NOMINAL_M, GAP_NOMINAL_M, FUSED)
        data = back_admittance(f0, t_k, TSC_NOMINAL_M, GAP_NOMINAL_M, FUSED)
        rows.append({
            "T_K": t_k,
            "dip_depth_dB": db10(dip_v),
            "f_dip_shift_ppm": (f_dip / f0 - 1.0) * 1.0e6,
            "Re_Y_in_S": data["y_in"].real,
            "R_bcs_Ohm": data["sc"]["R_bcs_Ohm"],
            "lambda_L_nm": data["sc"]["lambda_L_m"] * 1.0e9,
        })
    return {
        "description": "6.0 GHz sweep versus temperature with the 20 mK sheet held fixed; passive R = 0 must disappear as BCS quasiparticle loss grows toward 4 K",
        "rows": rows,
        "pass_rule": "dip at 4 K shallower than -10 dB and at least 10 dB shallower than the 20 mK dip",
    }


def acceptance_gates(sens, ba, bb, met, neg):
    a = sens[0]
    b = sens[1]
    la20 = a["fixed_sheet_design_frequency_limits"]["minus20_dB"]
    la30 = a["fixed_sheet_design_frequency_limits"]["minus30_dB"]
    lb20 = b["fixed_sheet_design_frequency_limits"]["minus20_dB"]
    lb30 = b["fixed_sheet_design_frequency_limits"]["minus30_dB"]
    neg4 = [r for r in neg["rows"] if r["T_K"] == 4.0][0]
    gates = [
        ("FAB-01", "Fabrication", "M55J/cyanate-ester CFRP backing thickness", "5.0 mm +/- 0.1 mm, quasi-isotropic layup, void content < 1%", "planned"),
        ("FAB-02", "Fabrication", "Fused-silica buffer thickness and polish", "50 um +/- 5 um, AFM R_q <= 0.20 nm RMS (alt CVD SiC <= 0.25 nm)", "planned"),
        ("FAB-03", "Fabrication", "NbTiN mirror thickness", "t_sc = 1000 nm -%.1f/+%.1f nm if the sheet is fixed and tuned for 1000 nm at 6.000 GHz (-20 dB); otherwise 1000 nm +/- 100 nm with C_sq re-trim to the measured thickness; 1369 nm option for eta_CFRP < 1e-4 requires its own sheet tune" % (la20["t_sc_minus_nm"], la20["t_sc_plus_nm"]), "planned"),
        ("FAB-04", "Fabrication", "NbTiN witness T_c", "T_c >= 14.0 K (design 15.0 K) on co-sputtered witness coupon", "planned"),
        ("FAB-05", "Fabrication", "Front sheet R_sq, Bench A", "449.99 Ohm/sq within -%.2f%% / +%.2f%% for -30 dB, within -%.2f%% / +%.2f%% for -20 dB" % (la30["R_sq_minus_pct"], la30["R_sq_plus_pct"], la20["R_sq_minus_pct"], la20["R_sq_plus_pct"]), "planned"),
        ("FAB-06", "Fabrication", "Front sheet R_sq, Bench B", "641.85 Ohm/sq within -%.2f%% / +%.2f%% for -30 dB, within -%.2f%% / +%.2f%% for -20 dB" % (lb30["R_sq_minus_pct"], lb30["R_sq_plus_pct"], lb20["R_sq_minus_pct"], lb20["R_sq_plus_pct"]), "planned"),
        ("FAB-07", "Fabrication", "30 nm gap as assembled, fixed sheet, at design frequency", "Bench A |d - 30 nm| <= %.4f nm for -20 dB (%.4f nm for -30 dB); Bench B <= %.3f nm for -20 dB (%.3f nm for -30 dB); otherwise re-trim C_sq or record dip at shifted frequency" % (la20["gap_plus_nm"], la30["gap_plus_nm"], lb20["gap_plus_nm"], lb30["gap_plus_nm"]), "planned"),
        ("MET-01", "Metrology", "Pre-assembly flatness", "AFM/WLI R_q <= 0.25 nm RMS on buffer and mirror surfaces", "planned"),
        ("MET-02", "Metrology", "Cryogenic bow", "bow < 1.0 nm over the aperture at base temperature (Phase 5: 0.044 nm at L = 1 mm, 0.178 nm at L = 2 mm)", "planned"),
        ("MET-03", "Metrology", "Capacitive gap readout", "three-pad C_gap = eps0 A / d resolves <= 0.01 nm differential gap change; tilt <= 0.1 nm across aperture", "planned"),
        ("MET-04", "Metrology", "Pull-in safety margin", "SF >= 100x for every aperture (Phase 5: 9.86e6x at L = 1 mm, 6.16e5x at L = 2 mm)", "planned"),
        ("UHV-01", "UHV/Cryo", "Casimir cavity pressure", "P < 1e-9 Torr at cold gauge or inferred from cryopump; residual ballistic conduction < 1e-4 of near-field reference", "planned"),
        ("UHV-02", "UHV/Cryo", "Dry N2 purge scope", "dry N2 only in outer transfer / load-lock chamber; cavity never backfilled with N2", "planned"),
        ("UHV-03", "UHV/Cryo", "Bench A base temperature", "mixing-chamber T <= 20 mK stable within +/- 1 mK during sweep", "planned"),
        ("UHV-04", "UHV/Cryo", "Bench B base temperature", "4 K stage T = 4.0 K +/- 0.1 K, stage load <= 1.0 W", "planned"),
        ("BA-01", "Bench A", "6.0 GHz at 20 mK return loss", "dip |S11|^2 <= -20 dB (target <= -30 dB) with dip centre within the recorded tolerance window", "planned"),
        ("BA-02", "Bench A", "Loaded Q and -20 dB bandwidth", "Q = 17,286 +/- 10%; -20 dB BW = 34.88 kHz +/- 10%", "planned"),
        ("BA-03", "Bench A", "Probe power and SNR", "dissipated power < 1 nW; SNR >= 40 dB at -30 dB return loss", "planned"),
        ("BA-04", "Bench A", "Input thermal photon occupation", "n_th at sample << 1 with 60 dB cold attenuation (computed %.2e)" % ba["input_chain_60dB"]["n_th_at_sample"], "planned"),
        ("BA-05", "Bench A negative control", "6.0 GHz at 4 K", "dip shallower than -10 dB (computed %.2f dB), confirming over-damped BCS regime" % neg4["dip_depth_dB"], "planned"),
        ("BB-01", "Bench B", "413.8 GHz at 4 K return loss", "dip |S11|^2 <= -20 dB (target <= -30 dB)", "planned"),
        ("BB-02", "Bench B", "Loaded Q and -20 dB bandwidth", "Q = 250.1 +/- 10%; -20 dB BW = 166.3 MHz +/- 10%", "planned"),
        ("BB-03", "Bench B", "Calibration dynamic range", "load standard floor <= -40 dB; short repeatability <= 0.2 dB", "planned"),
        ("BB-04", "Bench B", "Thermal load", "total 4 K stage load <= 1.0 W (computed estimate %.3g W)" % bb["thermal_load_total_estimate_W"], "planned"),
        ("GATE-07", "Gate status", "GATE_07 transition", "GATE_07 stays OPEN_PHYSICAL_SOURCE_REQUIRED (HOLD_SOURCE_OPEN); a lab pass verifies the passive R = 0 mirror only and does not supply the physical negative-energy source", "open"),
    ]
    return [{"gate_id": g[0], "category": g[1], "criterion": g[2], "pass_condition": g[3], "status": g[4]} for g in gates]


def main():
    phase5 = load_phase5()
    sens = tolerance_sensitivity(phase5)
    ba = bench_a_link_budget()
    bb = bench_b_link_budget()
    met = gap_metrology()
    neg = negative_control()
    gates = acceptance_gates(sens, ba, bb, met, neg)
    anchors = {}
    for label in ("6GHz_20mK_JPA", "6GHz_4K_JPA", "413.8GHz_4K_Wien"):
        row = phase5_row(phase5, label)
        anchors[label] = {k: row[k] for k in ("frequency_Hz", "T_K", "t_sc_nm", "passive_R0_achieved", "R_sq_Ohm_sq", "q_loaded", "bw_20dB_Hz", "eta_front", "eta_CFRP", "lambda_L_T_nm")}
        anchors[label]["C_sq_F"] = nominal_sheet(row["frequency_Hz"], row["T_K"], FUSED)["C_sq_F"] if row["R_sq_Ohm_sq"] else None
    output = {
        "title": "Event Horizon GATE_07 Phase 6: Lab Fabrication and Cryostat Measurement Plan",
        "date": "2026-12-20",
        "credit": CREDIT,
        "gate": {"id": "GATE_07", "status": GATE07_STATUS, "substatus": GATE07_SUBSTATUS},
        "omega_constants": {"Omega_sr": OMEGA_SR, "Psi0_Hz": PSI0_HZ, "gamma_sync": GAMMA_SYNC, "tau_sync_s": TAU_SYNC_S, "ell0_m": ELL0_M},
        "phase5_input_sha256": {
            "gate07_nbtin_cfrp_results_2026-12-20.json": sha256_file(PHASE5_JSON),
            "gate07_nbtin_cfrp_stack.py": sha256_file(os.path.join(PHASE5_DIR, "gate07_nbtin_cfrp_stack.py")),
            "GATE07_PHASE5_NBTIN_CFRP_SPEC.md": sha256_file(os.path.join(PHASE5_DIR, "GATE07_PHASE5_NBTIN_CFRP_SPEC.md")),
        },
        "phase5_anchors_t_sc_1000nm_fused_silica": anchors,
        "phase5_leakage_thresholds": phase5["t_sc_leakage_thresholds_1e4"],
        "stack": [
            {"layer": 5, "material": "M55J/cyanate-ester CFRP", "thickness": "5.0 mm"},
            {"layer": 4, "material": "CMP fused-silica buffer (alt CVD SiC)", "thickness": "50 um", "R_q_nm": 0.20},
            {"layer": 3, "material": "sputtered NbTiN mirror", "thickness": "1000 nm", "T_c_K": 15.0, "lambda_L0_nm": 200.0},
            {"layer": 2, "material": "UHV Casimir gap", "thickness": "30.0 nm", "P_C_Pa": CASIMIR_PRESSURE_PA, "k_crit_over_A_N_m3": K_CRIT_OVER_A_N_M3},
            {"layer": 1, "material": "passive patterned front resonator sheet (Al/TiN or NbTiN)", "thickness": "patterned sheet"},
        ],
        "fabrication_tolerance_sensitivity": sens,
        "bench_A_link_budget": ba,
        "bench_B_link_budget": bb,
        "casimir_gap_metrology": met,
        "negative_control_6GHz_vs_T": neg,
        "acceptance_gates": gates,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(output, fh, indent=2)
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["gate_id", "category", "criterion", "pass_condition", "status"])
        w.writeheader()
        for g in gates:
            w.writerow(g)
    return output


if __name__ == "__main__":
    data = main()
    print("GATE_07 Phase 6 budget complete:", len(data["acceptance_gates"]), "gates")
