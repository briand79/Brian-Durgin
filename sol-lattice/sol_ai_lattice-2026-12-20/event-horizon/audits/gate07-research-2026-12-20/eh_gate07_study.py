import json
import math
import os

HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
C = 299792458.0
G = 6.67430e-11
KB = 1.380649e-23
EPS0 = 8.8541878128e-12
MU0 = 4.0 * math.pi * 1e-7
EV = 1.602176634e-19
M_SUN = 1.9885e30
M_EARTH = 5.9722e24
CREDIT = "Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok."
NEED = 1.73e40
BUBBLE_DIAMETER_M = 46.0
BUBBLE_RADIUS_M = 23.0
CORE = {
    "gold_x_diameter_m": 42.86,
    "gold_y_diameter_m": 36.61,
    "phase_offset_deg": 15.0,
    "brass_spine_diameter_m": 29.91,
    "brass_spine_bays": 40,
    "copper_z_diameter_m": 25.00,
    "copper_z_cladding": "silver-clad",
    "crystals": 20,
    "bays": 40,
    "ledger_gw": 54.03375,
    "engine_bubble_m": 46.0,
    "cone_deg": 57.9,
}
GATE07_STATUS = "OPEN_PHYSICAL_SOURCE_REQUIRED"
GATE07_SUBSTATUS = "HOLD_SOURCE_OPEN"
GAP_FLOOR_NM = 30.0
AU_PLASMA_EV = 9.0
AG_PLASMA_EV = 9.0
NB_PLASMA_EV = 9.9
K_ALC = C ** 4 / (32.0 * math.pi * G)


def casimir_rho(a_m):
    return -math.pi ** 2 * HBAR * C / (720.0 * a_m ** 4)


def casimir_energy_per_area(a_m):
    return -math.pi ** 2 * HBAR * C / (720.0 * a_m ** 3)


def casimir_pressure(a_m):
    return -math.pi ** 2 * HBAR * C / (240.0 * a_m ** 4)


def orders_short(rho_magnitude):
    return math.log10(NEED / abs(rho_magnitude))


def casimir_gap_for_density(rho_magnitude):
    return (math.pi ** 2 * HBAR * C / (720.0 * rho_magnitude)) ** 0.25


def plasma_wavelength_m(plasma_ev):
    return H_PLANCK * C / (plasma_ev * EV)


def plasma_model_factor(a_m, plasma_ev):
    x = 2.0 * math.pi * a_m / plasma_wavelength_m(plasma_ev)
    return x / (1.0 + x)


def qi_scalar_bound(tau_s):
    return 3.0 * HBAR / (32.0 * math.pi ** 2 * C ** 3 * tau_s ** 4)


def qi_em_bound(tau_s):
    return 3.0 * HBAR / (16.0 * math.pi ** 2 * C ** 3 * tau_s ** 4)


def qi_duration_for_density(rho_magnitude, electromagnetic=False):
    coef = 3.0 / (16.0 if electromagnetic else 32.0)
    return (coef * HBAR / (math.pi ** 2 * C ** 3 * rho_magnitude)) ** 0.25


def alcubierre_shape(rs, radius_m, sigma_per_m):
    num = math.tanh(sigma_per_m * (rs + radius_m)) - math.tanh(sigma_per_m * (rs - radius_m))
    return num / (2.0 * math.tanh(sigma_per_m * radius_m))


def alcubierre_shape_derivative(rs, radius_m, sigma_per_m, step=None):
    h = step if step else 1e-6 / max(sigma_per_m, 1.0 / radius_m)
    return (alcubierre_shape(rs + h, radius_m, sigma_per_m) - alcubierre_shape(rs - h, radius_m, sigma_per_m)) / (2.0 * h)


def alcubierre_peak_density(radius_m, sigma_per_m, v_over_c=1.0, samples=20001):
    span = radius_m + 30.0 / sigma_per_m
    best = 0.0
    best_rs = 0.0
    for i in range(samples):
        rs = span * i / (samples - 1)
        d = alcubierre_shape_derivative(rs, radius_m, sigma_per_m)
        val = K_ALC * v_over_c ** 2 * d * d
        if val > best:
            best = val
            best_rs = rs
    return best, best_rs


def alcubierre_total_energy(radius_m, sigma_per_m, v_over_c=1.0, samples=200001):
    span = radius_m + 30.0 / sigma_per_m
    dr = span / (samples - 1)
    total = 0.0
    prev = 0.0
    for i in range(samples):
        rs = span * i / (samples - 1)
        d = alcubierre_shape_derivative(rs, radius_m, sigma_per_m)
        cur = d * d * rs * rs
        if i:
            total += 0.5 * (cur + prev) * dr
        prev = cur
    return -K_ALC * v_over_c ** 2 * total * 4.0 * math.pi / 3.0


def sigma_for_record_need(radius_m):
    lo, hi = 1e-5, 10.0
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if alcubierre_peak_density(radius_m, mid)[0] > NEED:
            hi = mid
        else:
            lo = mid
    return math.sqrt(lo * hi)


def wall_thickness_10_90(radius_m, sigma_per_m):
    def find(level):
        lo, hi = 0.0, radius_m + 40.0 / sigma_per_m
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if alcubierre_shape(mid, radius_m, sigma_per_m) > level:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    return find(0.1) - find(0.9)


def ford_pfenning_minimum_energy_j(radius_m, delta_m, v_over_c):
    mass_kg = -(1.0 / 12.0) * v_over_c ** 2 * ((radius_m + delta_m) ** 2 / delta_m + delta_m / 12.0) * C ** 2 / G
    return mass_kg * C ** 2


def vdb_pocket_energy_j(outer_radius_m, delta_m, expansion, v_over_c):
    return ford_pfenning_minimum_energy_j(outer_radius_m / expansion, delta_m / expansion, v_over_c)


def vdb_interior_peak_density(delta_tilde_m, coefficient=4.9e21):
    return coefficient * C ** 4 / (G * delta_tilde_m ** 2)


def bm_shell_lapse_ratio(mass_kg, radius_m):
    return math.sqrt(1.0 - 2.0 * G * mass_kg / (C ** 2 * radius_m))


def bm_shell_clock_slowing(mass_kg, radius_m):
    return 1.0 - bm_shell_lapse_ratio(mass_kg, radius_m)


def bm_shell_mass_for_slowing(fraction, radius_m):
    return (1.0 - (1.0 - fraction) ** 2) * C ** 2 * radius_m / (2.0 * G)


def schwarzschild_mass(radius_m):
    return C ** 2 * radius_m / (2.0 * G)


def mass_energy_j(mass_kg):
    return mass_kg * C ** 2


def ledger_runtime_years(energy_j, power_gw):
    return energy_j / (power_gw * 1e9) / (365.25 * 86400.0)


def baseline_section():
    rows = []
    for nm in (100.0, 50.0, 30.0, 20.0, 10.0, 5.0, 2.0, 1.0):
        a = nm * 1e-9
        rho = casimir_rho(a)
        lp_au = plasma_wavelength_m(AU_PLASMA_EV)
        regime = "ideal_conductor_reasonable" if a >= lp_au else "finite_conductivity_correction_required"
        if nm < GAP_FLOOR_NM:
            regime = "below_record_30nm_safe_floor_ideal_formula_unreliable"
        if nm <= 5.0:
            regime = "near_atomic_scale_continuum_model_breaks_down"
        rows.append({
            "gap_nm": nm,
            "ideal_rho_j_m3": rho,
            "ideal_pressure_pa": casimir_pressure(a),
            "ideal_energy_per_area_j_m2": casimir_energy_per_area(a),
            "orders_short_ideal": orders_short(rho),
            "plasma_model_factor_au": plasma_model_factor(a, AU_PLASMA_EV),
            "plasma_model_rho_au_j_m3": rho * plasma_model_factor(a, AU_PLASMA_EV),
            "orders_short_plasma_model_au": orders_short(rho * plasma_model_factor(a, AU_PLASMA_EV)),
            "regime": regime,
        })
    rho30 = casimir_rho(30e-9)
    return {
        "formula": "rho_C(a) = -pi^2 hbar c / (720 a^4); pressure P(a) = -pi^2 hbar c / (240 a^4)",
        "record_need_j_m3": NEED,
        "record_need_basis": "rho_gap = 1.73e40 (v/c)^2 - pi^2 hbar c/(720 d^4) - rho_exotic, recorded Event Horizon balance at v = c",
        "rows": rows,
        "rho_30nm_j_m3": rho30,
        "orders_short_30nm": orders_short(rho30),
        "rho_100nm_j_m3": casimir_rho(100e-9),
        "orders_short_100nm": orders_short(casimir_rho(100e-9)),
        "gap_needed_for_need_m": casimir_gap_for_density(NEED),
        "mass_equivalent_need_kg_m3": NEED / C ** 2,
        "au_plasma_wavelength_nm": plasma_wavelength_m(AU_PLASMA_EV) * 1e9,
        "ag_plasma_wavelength_nm": plasma_wavelength_m(AG_PLASMA_EV) * 1e9,
        "real_gold_record_factor_100nm": 0.44,
        "real_gold_record_note": "Holes audit 2026-12-19: real gold about 0.44x ideal at 100 nm, which makes the shortfall larger, not smaller.",
        "floor_note": "Record safe floor 30 nm. Below about the plasma wavelength (~138 nm for Au/Ag) finite conductivity lowers the magnitude; below ~10 nm roughness, patch potentials and nonlocal response dominate; at ~1 nm the gap is a few atomic spacings (Au lattice constant 0.408 nm) and the continuum ideal formula is not physical.",
        "confirmed_against_gate08": abs(rho30 + 535.031) < 0.01 and abs(orders_short(rho30) - 37.51) < 0.005,
    }


def source_entry(name, magnitude, sign, basis, status):
    return {
        "mechanism": name,
        "magnitude_j_m3": magnitude,
        "sign": sign,
        "orders_short_of_need": orders_short(magnitude) if magnitude > 0 else None,
        "basis": basis,
        "status": status,
    }


def source_side_section():
    rho30 = abs(casimir_rho(30e-9))
    rho100 = abs(casimir_rho(100e-9))
    entries = []
    entries.append(source_entry("Static Casimir Au/Au ideal, 30 nm (record safe floor)", rho30, "negative", "ideal conductor formula", "MODEL_IDEAL"))
    f100 = 0.44
    entries.append(source_entry("Static Casimir Au/Au real gold, 100 nm (record factor 0.44)", rho100 * f100, "negative", "holes audit record factor 0.44 x ideal", "RECORD_ESTIMATE"))
    f30 = plasma_model_factor(30e-9, AU_PLASMA_EV)
    entries.append(source_entry("Static Casimir Au/Au, 30 nm, plasma-model finite conductivity", rho30 * f30, "negative", "illustrative interpolation factor x/(1+x), x = 2 pi a / lambda_p; not a Lifshitz computation", "ILLUSTRATIVE_MODEL"))
    fnb = plasma_model_factor(30e-9, NB_PLASMA_EV)
    entries.append(source_entry("Static Casimir Nb/Nb superconducting, 30 nm, plasma-model", rho30 * fnb, "negative", "Nb plasma energy ~9.9 eV; superconductivity removes dissipation but not the plasma cutoff", "ILLUSTRATIVE_MODEL"))
    entries.append(source_entry("Static Casimir ideal formula extrapolated to 1 nm (not physical)", abs(casimir_rho(1e-9)), "negative", "ideal formula only; continuum model invalid at atomic scale", "EXTRAPOLATION_NOT_PHYSICAL"))
    entries.append(source_entry("Static Casimir ideal formula extrapolated to 10 nm", abs(casimir_rho(10e-9)), "negative", "below record 30 nm safe floor", "EXTRAPOLATION_BELOW_FLOOR"))
    omega_dce = 2.0 * math.pi * 10.0e9
    lam_dce = C / 10.0e9
    vol_mode = (lam_dce / 2.0) ** 3
    rho_dce = HBAR * omega_dce / vol_mode
    entries.append(source_entry("Dynamical Casimir effect, SQUID coplanar waveguide (Wilson et al. 2011 regime, ~10 GHz)", rho_dce, "net positive radiated photon pairs; negative excursions only within quantum-inequality limits", "one quantum hbar omega per (lambda/2)^3 mode volume; optimistic upper scale, not a measurement", "THEORETICAL_SCALE"))
    r15 = 15.0 / (20.0 * math.log10(math.e))
    frac = math.sinh(r15) * math.exp(-r15)
    omega_mw = 2.0 * math.pi * 5.0e9
    lam_mw = C / 5.0e9
    rho_mw = frac * HBAR * omega_mw / (lam_mw / 2.0) ** 3
    entries.append(source_entry("Microwave squeezed vacuum, 15 dB, 5 GHz", rho_mw, "negative during part of each cycle", "peak magnitude ~ sinh(r) e^-r hbar omega / V_mode, V_mode = (lambda/2)^3; squeezing record class ~15 dB", "THEORETICAL_SCALE"))
    lam_opt = 1064e-9
    omega_opt = 2.0 * math.pi * C / lam_opt
    rho_opt = frac * HBAR * omega_opt / (lam_opt / 2.0) ** 3
    entries.append(source_entry("Optical squeezed vacuum, 15 dB, 1064 nm", rho_opt, "negative during part of each cycle", "same single-mode scale, V_mode = (lambda/2)^3", "THEORETICAL_SCALE"))
    entries.append(source_entry("Hyperbolic / metamaterial Casimir cavity (x100 generous enhancement of 10 nm ideal)", 100.0 * abs(casimir_rho(10e-9)), "negative", "existing exotic-term-hunt record check: x100 variant still 33.60 orders short; realistic enhancements are order-unity", "HYPOTHETICAL_ENHANCEMENT"))
    entries.append(source_entry("Ford-Roman QI ceiling for 1 fs sampling (massless scalar)", qi_scalar_bound(1e-15), "negative magnitude ceiling", "|rho| <= 3 hbar / (32 pi^2 c^3 tau^4) averaged over sampling time tau", "BOUND"))
    entries.append(source_entry("Ford-Roman QI ceiling for 1 s sampling (massless scalar)", qi_scalar_bound(1.0), "negative magnitude ceiling", "longer negative pulses must be weaker", "BOUND"))
    negative_lab = [e for e in entries if e["sign"].startswith("negative") and e["status"] in ("MODEL_IDEAL", "RECORD_ESTIMATE", "ILLUSTRATIVE_MODEL", "THEORETICAL_SCALE")]
    best = max(negative_lab, key=lambda e: e["magnitude_j_m3"])
    physical_gaps = [e for e in entries if e["status"] in ("MODEL_IDEAL", "RECORD_ESTIMATE", "ILLUSTRATIVE_MODEL")]
    best_gap = max(physical_gaps, key=lambda e: e["magnitude_j_m3"])
    return {
        "entries": entries,
        "best_lab_scale_negative_entry": best["mechanism"],
        "best_lab_scale_negative_j_m3": best["magnitude_j_m3"],
        "best_lab_scale_orders_short": best["orders_short_of_need"],
        "best_physically_valid_gap_entry": best_gap["mechanism"],
        "best_physically_valid_gap_j_m3": best_gap["magnitude_j_m3"],
        "best_physically_valid_gap_orders_short": best_gap["orders_short_of_need"],
        "qi_scalar_duration_at_need_s": qi_duration_for_density(NEED, False),
        "qi_em_duration_at_need_s": qi_duration_for_density(NEED, True),
        "qi_length_scalar_at_need_m": C * qi_duration_for_density(NEED, False),
        "squeezing_15db_r": r15,
        "conclusion": "No real laboratory mechanism produces sustained macroscopic negative energy density anywhere near 1.73e40 J/m3. Quantum inequalities force any deeper negative excursion to be shorter-lived, with payback by neighbouring positive energy.",
    }


def metric_side_section():
    R = BUBBLE_RADIUS_M
    sigma_rec = sigma_for_record_need(R)
    peak1 = alcubierre_peak_density(R, 1.0)[0]
    delta_rec = wall_thickness_10_90(R, sigma_rec)
    rho30 = abs(casimir_rho(30e-9))
    wall_rows = []
    for s in (10.0, 1.0, sigma_rec, 0.1, 0.01, 1e-3, 1e-4):
        pk = alcubierre_peak_density(R, s)[0]
        et = alcubierre_total_energy(R, s)
        wall_rows.append({
            "sigma_per_m": s,
            "wall_thickness_10_90_m": wall_thickness_10_90(R, s),
            "peak_density_magnitude_j_m3_v_c": pk,
            "orders_short_vs_casimir_30nm": math.log10(pk / rho30),
            "total_negative_energy_j_v_c": et,
            "total_negative_mass_equivalent_kg": et / C ** 2,
            "total_negative_mass_solar": et / C ** 2 / M_SUN,
        })
    speed_rows = []
    for v in (1.0, 0.1, 0.01, 1e-3, 1e-10, math.sqrt(rho30 / NEED)):
        speed_rows.append({"v_over_c": v, "required_density_j_m3": NEED * v * v, "orders_short_vs_casimir_30nm": math.log10(NEED * v * v / rho30)})
    widen_factor_needed = math.sqrt(NEED / rho30)
    vdb_rows = []
    base_E = ford_pfenning_minimum_energy_j(R, delta_rec, 1.0)
    for alpha in (1.0, 1e3, 1e6, 1e17):
        e = vdb_pocket_energy_j(R, delta_rec, alpha, 1.0)
        vdb_rows.append({"expansion_alpha": alpha, "outer_shell_energy_scale_j": e, "outer_shell_mass_scale_kg": e / C ** 2, "reduction_factor_vs_alpha_1": base_E / e})
    vdb_example = {
        "alpha": 1e17,
        "delta_tilde_m": 1e-15,
        "interior_peak_density_j_m3": vdb_interior_peak_density(1e-15),
        "interior_peak_orders_short_of_need": orders_short(vdb_interior_peak_density(1e-15)),
        "published_E_II_minus_kg": -1.4e30,
        "published_E_II_plus_kg": 4.9e30,
        "published_pocket_inner_diameter_m": 200.0,
        "note": "Van Den Broeck (1999) reduces TOTAL negative energy to a few solar masses by shrinking the outer surface, but the local negative energy density inside the transition region stays enormous (published peak -4.9e21 c^4/(G Delta_tilde^2)); negative energy is still required.",
    }
    bm_rows = []
    for label, m in (("Earth mass", M_EARTH), ("clock slowing 4e-4 (paper scale)", bm_shell_mass_for_slowing(4e-4, R)), ("clock slowing 1%", bm_shell_mass_for_slowing(0.01, R)), ("clock slowing 10%", bm_shell_mass_for_slowing(0.10, R)), ("clock slowing 50%", bm_shell_mass_for_slowing(0.50, R))):
        bm_rows.append({
            "case": label,
            "shell_mass_kg": m,
            "shell_mass_earth": m / M_EARTH,
            "shell_mass_solar": m / M_SUN,
            "interior_clock_slowing_fraction": bm_shell_clock_slowing(m, R),
            "mass_energy_j": mass_energy_j(m),
            "years_of_54_03375_GW_output": ledger_runtime_years(mass_energy_j(m), 54.03375),
        })
    bm = {
        "classification": "Bobrick-Martire (2021) Class I: subluminal, spherically symmetric, positive-energy warp shell",
        "exotic_negative_energy_required_j_m3": 0.0,
        "exotic_gap_orders": 0.0,
        "paper_check_earth_mass_10m_clock_slowing": bm_shell_clock_slowing(M_EARTH, 10.0),
        "paper_stated_value": 4e-4,
        "schwarzschild_limit_mass_kg_R23": schwarzschild_mass(R),
        "schwarzschild_limit_mass_solar_R23": schwarzschild_mass(R) / M_SUN,
        "rows_R23": bm_rows,
        "limitations": [
            "Always subluminal: no faster-than-light travel.",
            "Inside the shell clocks run slower than outside for positive-energy shells; the interior stays flat.",
            "The shell moves inertially; Bobrick-Martire state any warp drive requires external propulsion to accelerate.",
            "Spherically symmetric shells cannot enclose objects larger than the shell as seen from outside, so the 343 m ship-class bubble question stays separate.",
            "Energy budget is positive but still planetary-to-stellar mass scale for appreciable interior effects.",
        ],
    }
    lentz = {
        "claim": "Lentz (2021, Class. Quantum Grav. 38 075015) proposed hyper-fast solitons sourced by purely positive energy density.",
        "critique": "Celmaster & Rubin, arXiv:2511.18251, report regions of negative Eulerian energy density in the Lentz geometry, identify derivation errors, and find a modified geometry still violates the weak energy condition. Superluminal drives are also subject to horizon and averaged-null-energy-condition no-go results.",
        "status": "CONTESTED_NOT_USABLE_AS_POSITIVE_ENERGY_SOURCE",
    }
    return {
        "alcubierre_constant_K_j_m3": K_ALC,
        "bubble_radius_m": R,
        "sigma_matching_record_need_per_m": sigma_rec,
        "wall_thickness_10_90_matching_record_m": delta_rec,
        "peak_density_sigma1_R23_j_m3": peak1,
        "record_need_over_sigma1_peak_note": "The recorded 1.73e40 J/m3 equals the Alcubierre equatorial peak for R = 23 m at sigma about 0.24 /m (wall 10-90 thickness about %.2f m); at sigma = 1 /m the peak would be %.3e J/m3." % (delta_rec, peak1),
        "scaling": "peak |rho| ~ (c^4 / (32 pi G)) (v_s/c)^2 (df/dr_s)^2, with df/dr_s ~ sigma ~ 1/Delta; so |rho| scales as (v/c)^2 / Delta^2",
        "wall_rows": wall_rows,
        "speed_rows": speed_rows,
        "wall_widening_factor_to_reach_casimir_30nm": widen_factor_needed,
        "speed_to_reach_casimir_30nm_v_over_c": math.sqrt(rho30 / NEED),
        "van_den_broeck": {"rows": vdb_rows, "published_example": vdb_example, "scaling": "outer-shell energy scale E_IV = -(1/12) v_s^2 [ (R+Delta)^2/Delta + Delta/12 ] c^2/G shrinks linearly with 1/alpha when R and Delta are divided by alpha"},
        "bobrick_martire": bm,
        "lentz": lentz,
    }


def decision_matrix():
    return [
        {
            "path": "Path A",
            "name": "Stay on superluminal exotic-wall track",
            "negative_energy_requirement": "1.73e40 J/m3 at v = c (record)",
            "status": GATE07_STATUS + " / " + GATE07_SUBSTATUS,
            "gap": "37.51 orders at 30 nm ideal Casimir",
            "needs": "new physics beyond Standard Model quantum field theory; no known mechanism",
            "what_lab_can_do": "measure Casimir / squeezed-vacuum negative energy at lab scale and verify quantum-inequality limits",
        },
        {
            "path": "Path B",
            "name": "Adopt subluminal positive-energy Bobrick-Martire-type shell around the two-ring core",
            "negative_energy_requirement": "none (0 J/m3 exotic)",
            "status": "CONCEPT_STUDY_ONLY_NOT_A_GATE_CLOSURE",
            "gap": "0 orders of exotic gap; replaced by positive mass-energy budget of planetary scale",
            "needs": "Brian ruling to change the propulsion concept; subluminal only; external propulsion still required",
            "what_lab_can_do": "scaled two-ring electromagnetic / gyroscopic precession and field-coupling telemetry (Experiment 7C)",
        },
    ]


def lab_plan():
    rho_100 = casimir_rho(100e-9)
    p_100 = casimir_pressure(100e-9)
    p_500 = casimir_pressure(500e-9)
    area_100um = math.pi * (50e-6) ** 2
    return {
        "note": "Planning estimates only. No experiment has been built, commissioned or measured. Cost ranges are order-of-magnitude planning bands, not vendor quotes.",
        "experiment_7A": {
            "title": "Precision MEMS / piezo-actuated Au-coated Casimir cavity force and gap-stability bench",
            "gap_range_nm": [50.0, 500.0],
            "vacuum": "< 1e-6 Torr",
            "readout": "fibre or free-space optical interferometer for gap; capacitive or optical-lever force readout",
            "actuation": "closed-loop piezoelectric stage plus MEMS cantilever/sphere-plate geometry",
            "predicted_pressure_pa": {"100nm": p_100, "500nm": p_500},
            "predicted_force_magnitude_100um_radius_plate_100nm_N": abs(p_100) * area_100um,
            "predicted_energy_density_100nm_j_m3": rho_100,
            "observables": ["force vs gap exponent (ideal -4, reduced by finite conductivity)", "gap stability over 1 hour", "residual electrostatic patch potential"],
            "pass_fail": "PASS if measured force matches Lifshitz finite-conductivity prediction within stated uncertainty across 50-500 nm and gap drift stays below 0.1 nm/hour; this validates the negative-energy baseline only and does not close Gate 7.",
            "equipment": ["vacuum chamber with turbopump", "piezo nanopositioner with controller", "interferometric displacement sensor", "low-noise force readout", "Au-coated sphere/plate samples", "vibration isolation"],
            "cost_band_usd": [150000, 600000],
        },
        "experiment_7B": {
            "title": "Cryogenic microwave squeezed-vacuum and SQUID dynamical-Casimir cavity test (in-house or university/national-lab partner)",
            "temperature": "dilution refrigerator, ~10-20 mK",
            "frequency_band_ghz": [4.0, 8.0],
            "instrumentation": ["dilution refrigerator", "Josephson parametric amplifier / squeezer", "SQUID-terminated coplanar waveguide", "vector network analyser", "microwave signal generators and IQ mixers", "cryogenic HEMT amplifier chain", "homodyne tomography readout"],
            "observables": ["squeezing level in dB below vacuum noise", "two-mode photon correlations of dynamical Casimir radiation", "time-resolved quadrature variance"],
            "pass_fail": "PASS if squeezing >= 10 dB below vacuum and dynamical-Casimir two-mode correlations are reproduced; confirms quantum negative-energy physics at the single-quantum scale only.",
            "cost_band_usd": [750000, 2500000],
            "partner_option": "collaborative run at a university superconducting-circuit lab reduces capital cost to access/fees",
        },
        "experiment_7C": {
            "title": "Two-ring core scaled electromagnetic / gyroscopic precession and field-coupling verification rig",
            "scaled_geometry": "Gold X 42.86 : Gold Y 36.61 : brass spine 29.91 : Copper Z 25.00 at a fixed scale factor, 15 degree offset",
            "bus_reference": "54.03375 GW full-scale ledger; 10 kV ruled bus; lab rig uses low-voltage scaled drive",
            "instrumentation": ["precision rotary encoders", "3-axis fluxgate / Hall magnetometer array", "torque and load cells", "high-speed DAQ", "laser alignment"],
            "observables": ["precession rate vs spin rate", "torque coupling between X and Y rings at 15 degree offset", "field map vs predicted geometry"],
            "pass_fail": "PASS if measured precession and coupling match the analytical two-ring model within uncertainty; this characterises field shaping only. The rings shape and sense; they do not create negative energy.",
            "cost_band_usd": [50000, 250000],
        },
    }


def audit_existing():
    return [
        {"file": "10_Casimir_Negative/verify_002_casimir_squeezed_vacuum.py", "result": "rho(100 nm) = -4.33375 J/m3, 39.6012 orders short", "exit": 0},
        {"file": "10_Casimir_Negative/verify_002_exotic_term_hunt.py", "result": "18/18 PASS; 37.51 orders at 30 nm; gap needed 1.26e-17 m; QI duration at need 3.83e-26 s", "exit": 0},
        {"file": "10_Casimir_Negative/verify_002_negative_energy_survey.py", "result": "14/14 PASS; 1 nm ideal 31.6 short; QI 1 fs 41.7 short; QI 1 s 101.7 short", "exit": 0},
        {"file": "09_Tests_Verification/verify_002_casimir_engine_core_room.py", "result": "12/12 PASS; historical 16-crystal ledger line 34.7+15.467=50.167 GW", "exit": 0},
        {"file": "09_Tests_Verification/verify_002_casimir_plates_nitrogen.py", "result": "16/16 PASS on a copy (script writes its own result files); shell R=25 m total -0.126 J at 30 nm; pressure 1605 Pa", "exit": 0},
        {"file": "09_Tests_Verification/verify_002_measured_exotic_source_outside_planet.py", "result": "14/14 PASS; every listed off-planet measured density positive and far below need", "exit": 0},
        {"file": "09_Tests_Verification/verify_002_vacuum.py", "result": "ALL PASS when run with mpmath (module absent from system python; run via uv --with mpmath)", "exit": 0},
        {"file": "negzero_search/TESLA_RINGS_NEGATIVE_ENERGY_CHECK.py", "result": "5/5 PASS; uses requirement 1.656e40 so 30 nm shortfall prints 37.49; classical EM densities positive", "exit": 0},
        {"file": "12_Formulas_Studies/verify_002_smaller_engine_scaling.py", "result": "10/10 PASS; speed match Casimir 1.58e-20 c; wall factor 6.32e19", "exit": 0},
        {"file": "event_horizon_gate08_2026-12-20/gate08_results_2026-12-20.json", "result": "GATE_07_NEGATIVE_ENERGY_WALL = OPEN_PHYSICAL_SOURCE_REQUIRED; HOLD_SOURCE_OPEN; 37.51 orders short at 30 nm (-535.03 J/m3 vs 1.73e40 J/m3)", "exit": None},
    ]


def build_results():
    return {
        "title": "Event Horizon GATE_07 Negative-Energy Wall Engineering & Experimental Research Package",
        "date": "2026-12-20",
        "credit": CREDIT,
        "scope": "Paper/analytical research and lab planning only. No physical exotic source is built or claimed.",
        "gate": {
            "id": "GATE_07_NEGATIVE_ENERGY_WALL",
            "status": GATE07_STATUS,
            "substatus": GATE07_SUBSTATUS,
            "physical_source_built": False,
            "gap_closed": False,
        },
        "two_ring_core": CORE,
        "existing_source_audit": audit_existing(),
        "baseline": baseline_section(),
        "source_side": source_side_section(),
        "metric_side": metric_side_section(),
        "decision_matrix": decision_matrix(),
        "lab_plan_phase1": lab_plan(),
    }


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "gate07_results_2026-12-20.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(build_results(), fh, indent=2, sort_keys=False)
        fh.write("\n")
    print(out)


if __name__ == "__main__":
    main()
