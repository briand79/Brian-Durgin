import json
import math
import os

import lifshitz_casimir

HBAR = 1.054571817e-34
H_PLANCK = 6.62607015e-34
C = 299792458.0
KB = 1.380649e-23
EV = 1.602176634e-19
SIGMA_SB = 5.670374419e-8
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
NEED = 1.73e40
GAP_M = 30.0e-9
GAP_TOL_NM = 0.5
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
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PHASE1_JSON = os.path.join(os.path.dirname(BASE_DIR), "gate07-research-2026-12-20", "gate07_results_2026-12-20.json")
OUT_JSON = os.path.join(BASE_DIR, "gate07_phase2_results_2026-12-20.json")
TEMPS = [300.0, 77.0, 4.0, 0.02]
SI_E = 169.0e9
SI_NU = 0.28
SI_RHO = 2329.0
SI_SIGMA_ALLOW = 100.0e6
AU_WP_EV = 9.03
AU_GAMMA_EV = 0.053
SIO2_EPS_INF = 2.0
SIO2_OSC = [(0.8296, 1.3198e14, 0.0508), (0.0954, 2.3134e14, 0.0752), (0.7122, 3.3443e14, 0.0468)]
NIST_SI = [1.00500e-05, -5.99688e-06, 1.25574e-06, -1.12086e-07, 3.63225e-09, 2.67708e-02, -1.22829e-04, 1.62544e-18, 4.72374e02, -3.58796e04, -1.24191e07, 1.25972e09]
JPL_INVAR = [3.90755880e-6, -5.40993320e-7, 1.79753676e-8, -2.76096772e-10, 2.47817090e-12, -1.40437638e-14, 5.09192348e-17, -1.14492104e-19, 1.45317429e-22, -7.95272390e-26]
OKAJI_FS = [-4.22, 35.5, 0.335, 1.253, 535.0]
SPACER_LENGTHS_M = [30.0e-9, 1.0e-3, 1.0e-2]


def casimir_rho(a_m):
    return -math.pi ** 2 * HBAR * C / (720.0 * a_m ** 4)


def casimir_pressure_magnitude(a_m):
    return math.pi ** 2 * HBAR * C / (240.0 * a_m ** 4)


def orders_short(rho_magnitude):
    return math.log10(NEED / abs(rho_magnitude))


def r_from_db(db):
    return db * math.log(10.0) / 20.0


def db_from_variance(v):
    return -10.0 * math.log10(v)


def variance_squeezed(r):
    return math.exp(-2.0 * r)


def loss_degraded_variance(v_gen, eta):
    return eta * v_gen + (1.0 - eta)


def loss_cap_db(loss):
    return -10.0 * math.log10(loss)


def squeezed_peak_density(lam_m, v):
    w = 2.0 * math.pi * C / lam_m
    return 0.5 * (1.0 - v) * HBAR * w / (lam_m / 2.0) ** 3


def thermal_photon_number(freq_hz, t_k):
    x = H_PLANCK * freq_hz / (KB * t_k)
    if x > 700.0:
        return 0.0
    return 1.0 / math.expm1(x)


def thermal_wavelength(t_k):
    return HBAR * C / (KB * t_k)


def ideal_thermal_pressure_correction(a_m, t_k):
    x = 2.0 * a_m / thermal_wavelength(t_k)
    return (1.0 / 3.0) * x ** 4


def cte_silicon_nist(t):
    a, b, c, d, e, f, g, h, i, j, k, l = NIST_SI
    x = t
    erf = math.erf
    t1 = (4.8e-5 * x ** 3 + (a * x ** 5 + b * x ** 5.5 + c * x ** 6 + d * x ** 6.5 + e * x ** 7) * (1.0 + erf(x - 15.0)) / 2.0) * (1.0 - erf(0.2 * (x - 52.0))) / 2.0
    t2 = (-47.6 + f * (x - 76.0) ** 2 + g * (x - 76.0) ** 3 + h * (x - 76.0) ** 9) * (1.0 + erf(0.2 * (x - 52.0))) / 2.0 * (1.0 - erf(0.1 * (x - 200.0))) / 2.0
    t3 = (i + j / x + k / x ** 2 + l / x ** 3) * (1.0 + erf(0.1 * (x - 200.0))) / 2.0
    return (t1 + t2 + t3) * 1e-8


def cte_invar_jpl(t):
    if t >= 35.0:
        return sum(cn * t ** n for n, cn in enumerate(JPL_INVAR))
    a35 = sum(cn * 35.0 ** n for n, cn in enumerate(JPL_INVAR))
    return a35 * (t / 35.0) ** 3


def cte_fused_silica_okaji(t):
    a, b, c, d, e = OKAJI_FS
    x = b / t
    y = e / t
    t1 = a * x ** c * math.exp(-x) / (1.0 + math.exp(-x)) ** 2
    t2 = d * y ** 2 * math.exp(-y) / (1.0 - math.exp(-y)) ** 2
    return (t1 + t2) * 1e-6


def cte_zerodur_bound(t):
    if t >= 223.15:
        return 0.020e-6
    return 0.10e-6


MATERIALS = {
    "Si": {"cte": cte_silicon_nist, "source": "NIST cryogenic materials fit for silicon, 0-600 K", "kind": "fit"},
    "Invar-36": {"cte": cte_invar_jpl, "source": "JPL cryo-dilatometer CTE polynomial for Invar M93 (Imphy), 35-305 K; below 35 K modelled as alpha = alpha(35 K) (T/35 K)^3 anchored to the JPL value", "kind": "fit_plus_low_t_model"},
    "Zerodur": {"cte": cte_zerodur_bound, "source": "SCHOTT ZERODUR expansion class 0 tolerance 0 +/- 0.020 ppm/K (0-50 C); ZERODUR TAILORED Cryo < 0 +/- 0.1 ppm/K down to about 90 K; below 90 K no datasheet curve, 0.1 ppm/K bound carried as a conservative assumption", "kind": "specification_bound"},
    "Fused silica": {"cte": cte_fused_silica_okaji, "source": "Okaji et al., Cryogenics 35 (1995) 889, NIST SRM 739 fused silica fit, 6-273 K; 300 K by smooth extension of the same fit", "kind": "fit"},
}


def drift_nm(alpha, length_m, dt_k):
    return abs(alpha) * length_m * dt_k * 1e9


def allowable_dt(alpha, length_m, tol_nm):
    if abs(alpha) == 0.0:
        return float("inf")
    return tol_nm * 1e-9 / (abs(alpha) * length_m)


def pull_in_stiffness_per_area(a_m):
    return 4.0 * casimir_pressure_magnitude(a_m) / a_m


def pressure_gradient(a_m):
    return -4.0 * casimir_pressure_magnitude(a_m) / a_m


def cantilever_k_over_a(t_m, length_m, e_mod=SI_E):
    return e_mod * t_m ** 3 / (4.0 * length_m ** 4)


def cantilever_max_length(t_m, a_m, e_mod=SI_E):
    return (e_mod * t_m ** 3 / (4.0 * pull_in_stiffness_per_area(a_m))) ** 0.25


def plate_flexural_rigidity(t_m, e_mod=SI_E, nu=SI_NU):
    return e_mod * t_m ** 3 / (12.0 * (1.0 - nu ** 2))


def clamped_plate_k_over_a(t_m, radius_m):
    return 16.0 * plate_flexural_rigidity(t_m) / radius_m ** 4


def clamped_plate_max_radius(t_m, a_m):
    return (16.0 * plate_flexural_rigidity(t_m) / pull_in_stiffness_per_area(a_m)) ** 0.25


def root_pos_imag(re, im):
    mod = math.hypot(re, im)
    r = math.sqrt((mod + re) / 2.0)
    i = math.sqrt(max((mod - re) / 2.0, 0.0))
    if im < 0.0:
        i = -i
    if i < 0.0:
        r, i = -r, -i
    return complex(r, i)


def eps_au(w):
    wp = AU_WP_EV * EV / HBAR
    gam = AU_GAMMA_EV * EV / HBAR
    return 1.0 - wp ** 2 / (w * (w + 1j * gam))


def eps_sio2(w):
    e = complex(SIO2_EPS_INF, 0.0)
    for s, w0, gf in SIO2_OSC:
        e = e + s * w0 ** 2 / (w0 ** 2 - w ** 2 - 1j * gf * w0 * w)
    return e


def cexp(z):
    m = math.exp(z.real)
    return complex(m * math.cos(z.imag), m * math.sin(z.imag))


def fresnel(eps, k0, kp, pol):
    kz0 = root_pos_imag(k0 ** 2 - kp ** 2, 0.0)
    z = eps * k0 ** 2 - kp ** 2
    kz1 = root_pos_imag(z.real, z.imag)
    if pol == "s":
        return (kz0 - kz1) / (kz0 + kz1)
    return (eps * kz0 - kz1) / (eps * kz0 + kz1)


def transmission(e1, e2, k0, kp, d, pol):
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


def k_space_integral(e1, e2, w, d, nu, uev):
    k0 = w / C
    total = 0.0
    for pol in ("s", "p"):
        for n in range(nu):
            u = (n + 0.5) / nu
            du = 1.0 / nu
            s0 = u / (1.0 - u)
            kp = k0 * (1.0 + s0) ** uev
            jac = k0 * uev * (1.0 + s0) ** (uev - 1.0) / (1.0 - u) ** 2 * du
            total += transmission(e1, e2, k0, kp, d, pol) * kp * jac
            kpp = k0 * u
            total += transmission(e1, e2, k0, kpp, d, pol) * kpp * k0 * du
    return total


def nfrht_flux(mat1, mat2, d, t1, t2, nw=400, nu=250, uev=2.0, xmax=60.0):
    tmax = max(t1, t2)
    wmin = 1e-4 * KB * tmax / HBAR
    wmax = xmax * KB * tmax / HBAR
    dw = (wmax - wmin) / nw
    flux = 0.0
    for n in range(nw):
        w = wmin + (n + 0.5) * dw
        dth = planck_energy(w, t1) - planck_energy(w, t2)
        flux += dth * k_space_integral(mat1(w), mat2(w), w, d, nu, uev) / (4.0 * math.pi ** 2) * dw
    return flux


def blackbody_flux(t1, t2):
    return SIGMA_SB * (t1 ** 4 - t2 ** 4)


def phase1_baseline():
    with open(PHASE1_JSON, "r", encoding="utf-8") as fh:
        p1 = json.load(fh)
    b = p1["baseline"]
    opt = [e for e in p1["source_side"]["entries"] if e["mechanism"].startswith("Optical squeezed vacuum")][0]
    mw = [e for e in p1["source_side"]["entries"] if e["mechanism"].startswith("Microwave squeezed vacuum")][0]
    return {
        "phase1_file": PHASE1_JSON,
        "rho_30nm_j_m3": b["rho_30nm_j_m3"],
        "orders_short_30nm": b["orders_short_30nm"],
        "pressure_30nm_pa": [r for r in b["rows"] if r["gap_nm"] == 30.0][0]["ideal_pressure_pa"],
        "optical_15db_1064nm_j_m3": opt["magnitude_j_m3"],
        "optical_15db_orders_short": opt["orders_short_of_need"],
        "microwave_15db_5ghz_j_m3": mw["magnitude_j_m3"],
        "microwave_15db_orders_short": mw["orders_short_of_need"],
        "squeezing_15db_r": p1["source_side"]["squeezing_15db_r"],
        "gate_status": p1["gate"]["status"],
        "gate_substatus": p1["gate"]["substatus"],
        "experiments": sorted(k for k in p1["lab_plan_phase1"].keys() if k.startswith("experiment")),
    }
CANDIDATES = [
    {
        "id": "S1",
        "name": "1064 nm CW PPKTP bow-tie / hemilithic OPO (AEI Hannover / LIGO-class)",
        "band": "optical",
        "wavelength_m": 1064e-9,
        "frequency_hz": C / 1064e-9,
        "generated_db_range": [15.0, 15.0],
        "generated_db_nominal": 15.0,
        "loss_cases": [0.01, 0.03, 0.05, 0.10],
        "operating_temperature_k": 300.0,
        "pump": "532 nm SHG pump, pump power 0.05-0.3 W class",
        "pump_power_w_range": [0.05, 0.3],
        "cold_stage_heat_load_w_range": [0.0, 0.0],
        "cryogenics_required": False,
        "trl_range": [6, 8],
        "cost_band_usd": [150000, 500000],
        "notes": "Highest measured squeezing (15 dB detected, Vahlbruch et al., PRL 117, 110801, 2016). Room temperature. Total optical loss budget (escape efficiency, propagation, homodyne visibility, photodiode quantum efficiency) sets the observed squeezing.",
    },
    {
        "id": "S2",
        "name": "1550 nm telecom fiber-coupled PPLN / PPKTP OPO squeezer",
        "band": "optical",
        "wavelength_m": 1550e-9,
        "frequency_hz": C / 1550e-9,
        "generated_db_range": [10.0, 12.0],
        "generated_db_nominal": 12.0,
        "loss_cases": [0.03, 0.05, 0.10, 0.15],
        "operating_temperature_k": 300.0,
        "pump": "775 nm pump, pump power 0.05-0.3 W class",
        "pump_power_w_range": [0.05, 0.3],
        "cold_stage_heat_load_w_range": [0.0, 0.0],
        "cryogenics_required": False,
        "trl_range": [6, 8],
        "cost_band_usd": [80000, 300000],
        "notes": "Compact, commercial-off-the-shelf telecom components and fiber delivery; lower thermal lensing and easier fiber coupling, but fiber coupling and connector loss raise the loss budget.",
    },
    {
        "id": "S3",
        "name": "Integrated silicon-nitride (Si3N4) photonic-chip Kerr microresonator squeezer",
        "band": "optical",
        "wavelength_m": 1550e-9,
        "frequency_hz": C / 1550e-9,
        "generated_db_range": [1.0, 4.0],
        "generated_db_nominal": 3.0,
        "loss_cases": [0.10, 0.30, 0.50],
        "operating_temperature_k": 300.0,
        "pump": "CW laser pump, pump power 0.01-0.2 W class on chip",
        "pump_power_w_range": [0.01, 0.2],
        "cold_stage_heat_load_w_range": [0.0, 0.0],
        "cryogenics_required": False,
        "trl_range": [3, 5],
        "cost_band_usd": [50000, 250000],
        "notes": "Wafer-scale, lowest size, weight and power. Off-chip detected squeezing is typically 1-4 dB today because chip-to-fiber coupling loss dominates; on-chip squeezing can be higher.",
    },
    {
        "id": "S4",
        "name": "Cryogenic 4-8 GHz Josephson parametric amplifier (JPA) squeezer at 10-20 mK",
        "band": "microwave",
        "wavelength_m": C / 6.0e9,
        "frequency_hz": 6.0e9,
        "generated_db_range": [8.0, 10.0],
        "generated_db_nominal": 10.0,
        "loss_cases": [0.02, 0.05, 0.10],
        "operating_temperature_k": 0.02,
        "pump": "microwave pump tone near 1 nW or below at the device",
        "pump_power_w_range": [1.0e-10, 1.0e-9],
        "cold_stage_heat_load_w_range": [1.0e-10, 1.0e-9],
        "cryogenics_required": True,
        "trl_range": [5, 7],
        "cost_band_usd": [750000, 2500000],
        "notes": "Narrowband (MHz to tens of MHz). Ultra-low thermal photon occupancy at 20 mK. Cost band is the dilution-refrigerator-based Experiment 7B band from Phase 1.",
    },
    {
        "id": "S5",
        "name": "Cryogenic 4-8 GHz Josephson traveling-wave parametric amplifier (JTWPA) squeezer at 10-20 mK",
        "band": "microwave",
        "wavelength_m": C / 6.0e9,
        "frequency_hz": 6.0e9,
        "generated_db_range": [6.0, 8.0],
        "generated_db_nominal": 8.0,
        "loss_cases": [0.05, 0.10, 0.20],
        "operating_temperature_k": 0.02,
        "pump": "microwave pump, about 10-100 nW at the device; most pump power leaves on the output line and is dissipated in attenuators / terminations",
        "pump_power_w_range": [1.0e-8, 1.0e-7],
        "cold_stage_heat_load_w_range": [1.0e-9, 2.0e-8],
        "cryogenics_required": True,
        "trl_range": [4, 6],
        "cost_band_usd": [750000, 2500000],
        "notes": "Broadband (GHz) squeezing. Higher insertion loss and pump power than a JPA. Device dissipation assumed 10-20 percent of pump power at the mixing-chamber stage; planning estimate, not a measurement.",
    },
]


def candidate_matrix():
    rows = []
    for cnd in CANDIDATES:
        db = cnd["generated_db_nominal"]
        r = r_from_db(db)
        v_gen = variance_squeezed(r)
        lam = cnd["wavelength_m"]
        rho_gen = squeezed_peak_density(lam, v_gen)
        loss_rows = []
        for loss in cnd["loss_cases"]:
            eta = 1.0 - loss
            v_out = loss_degraded_variance(v_gen, eta)
            rho_out = squeezed_peak_density(lam, v_out)
            loss_rows.append({
                "loss_fraction": loss,
                "eta": eta,
                "v_out": v_out,
                "observed_db": db_from_variance(v_out),
                "infinite_squeezing_loss_cap_db": loss_cap_db(loss),
                "loss_degraded_peak_negative_density_j_m3": rho_out,
                "orders_short_of_need": orders_short(rho_out),
            })
        nth = dict((str(t), thermal_photon_number(cnd["frequency_hz"], t)) for t in TEMPS)
        row = dict((k, v) for k, v in cnd.items() if k != "loss_cases")
        row.update({
            "squeezing_factor_r": r,
            "variance_reduction_exp_minus_2r": v_gen,
            "single_mode_peak_negative_density_generated_j_m3": rho_gen,
            "orders_short_generated": orders_short(rho_gen),
            "loss_degraded": loss_rows,
            "thermal_photon_occupancy": nth,
        })
        rows.append(row)
    return rows


def loss_cap_table():
    out = []
    for loss in [0.01, 0.02, 0.03, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50]:
        row = {"loss_fraction": loss, "infinite_squeezing_loss_cap_db": loss_cap_db(loss)}
        for db in [15.0, 12.0, 10.0, 8.0, 4.0]:
            v_out = loss_degraded_variance(10 ** (-db / 10.0), 1.0 - loss)
            row["observed_db_from_" + str(int(db)) + "db_generated"] = db_from_variance(v_out)
        out.append(row)
    return out


def nfrht_budget():
    pairs = [("Au/Au", eps_au, eps_au), ("SiO2/SiO2", eps_sio2, eps_sio2), ("SiO2/Au", eps_sio2, eps_au)]
    rows = []
    for t in TEMPS:
        t1 = t * 1.001 + 0.0002
        t2 = t * 0.999 - 0.0002
        bb = blackbody_flux(t1, t2)
        for name, m1, m2 in pairs:
            qn = nfrht_flux(m1, m2, GAP_M, t1, t2)
            qf = nfrht_flux(m1, m2, 1.0e-3, t1, t2)
            rows.append({
                "material_pair": name,
                "temperature_k": t,
                "t_hot_k": t1,
                "t_cold_k": t2,
                "delta_t_k": t1 - t2,
                "blackbody_stefan_boltzmann_w_m2": bb,
                "near_field_30nm_w_m2": qn,
                "far_field_1mm_same_materials_w_m2": qf,
                "near_field_over_blackbody": qn / bb,
                "far_field_over_blackbody": qf / bb,
                "near_field_enhancement_over_far_field": qn / qf,
                "near_field_conductance_w_m2_k": qn / (t1 - t2),
            })
    area_rows = []
    for a_um2 in [100.0, 10000.0]:
        area = a_um2 * 1e-12
        for r in rows:
            if r["material_pair"] == "Au/Au":
                area_rows.append({"plate_area_um2": a_um2, "temperature_k": r["temperature_k"], "delta_t_k": r["delta_t_k"], "near_field_power_w": r["near_field_30nm_w_m2"] * area})
    return {
        "model": "Fluctuational electrodynamics (Polder-van Hove) for two parallel half-spaces, propagating plus evanescent channels, s and p polarizations. Gold: local Drude, hbar omega_p = 9.03 eV, hbar gamma = 0.053 eV, room-temperature parameters held fixed at all temperatures (local model, no nonlocal correction). SiO2: three-oscillator Lorentz model after Palik data (eps_inf 2.0). Far-field reference computed with the same model at 1 mm separation. Small temperature difference of about 0.2 percent of T around each operating temperature.",
        "rows": rows,
        "plate_power_examples_au_au": area_rows,
    }


def thermal_casimir_table():
    rows = []
    for t in TEMPS:
        lt = thermal_wavelength(t)
        rows.append({
            "temperature_k": t,
            "lambda_t_m": lt,
            "a_over_lambda_t": GAP_M / lt,
            "two_a_over_lambda_t": 2.0 * GAP_M / lt,
            "ideal_metal_relative_pressure_thermal_correction": ideal_thermal_pressure_correction(GAP_M, t),
            "microwave_6ghz_thermal_photon_occupancy": thermal_photon_number(6.0e9, t),
            "regime": "quantum regime a << lambda_T",
        })
    return {
        "formula": "lambda_T = hbar c / (k_B T); ideal-metal low-T pressure correction P(T)/P(0) = 1 + (1/3) (2 a k_B T / (hbar c))^4 for a k_B T / (hbar c) << 1",
        "rows": rows,
        "interpretation": "At 30 nm, a / lambda_T is 0.0039 even at 300 K, so the ideal-metal thermal correction to the Casimir pressure is about 1.3e-9 relative. Cryogenic operation is required for thermal-drift stability of the gap and for microwave squeezed-vacuum noise suppression (thermal photon occupancy), not because thermal photons erase the 30 nm Casimir pressure. Real-metal finite-conductivity corrections are reported separately by the zero-temperature Lifshitz calculation.",
    }
def gap_drift_budget():
    rows = []
    for name, m in MATERIALS.items():
        for t in TEMPS:
            alpha = m["cte"](t)
            row = {"material": name, "temperature_k": t, "cte_per_k": alpha, "abs_cte_per_k": abs(alpha), "data_kind": m["kind"], "spacers": []}
            for L in SPACER_LENGTHS_M:
                row["spacers"].append({
                    "spacer_length_m": L,
                    "drift_nm_per_k": drift_nm(alpha, L, 1.0),
                    "allowable_delta_t_k_for_0p5nm": allowable_dt(alpha, L, GAP_TOL_NM),
                    "drift_nm_for_10mk": drift_nm(alpha, L, 0.010),
                })
            rows.append(row)
    ratio = {}
    for name, m in MATERIALS.items():
        a300 = abs(m["cte"](300.0))
        a4 = abs(m["cte"](4.0))
        ratio[name] = {"abs_cte_300k": a300, "abs_cte_4k": a4, "ratio_300k_over_4k": a300 / a4 if a4 > 0 else None}
    return {
        "formula": "delta_a = alpha(T) L_spacer delta_T; allowable delta_T = 0.5 nm / (|alpha| L_spacer)",
        "gap_tolerance": "30 nm +/- 0.5 nm = +/- 1.667 percent gap; pressure scales as a^-4 so +/- 1.667 percent gap is about -/+ 6.4 percent pressure",
        "pressure_change_percent_for_plus_0p5nm": ((30.0 / 30.5) ** 4 - 1.0) * 100.0,
        "pressure_change_percent_for_minus_0p5nm": ((30.0 / 29.5) ** 4 - 1.0) * 100.0,
        "thermal_loop_note": "The spacer length is the length of the mechanical loop that sets the gap, not the 30 nm gap itself. Three loop lengths are shown: 30 nm (gap-scale spacer, best case), 1 mm and 10 mm (realistic holder / stack loop).",
        "materials": dict((k, {"source": v["source"], "kind": v["kind"]}) for k, v in MATERIALS.items()),
        "rows": rows,
        "cte_ratio_300k_vs_4k": ratio,
    }


def heat_load_rollup():
    loads_4k = [
        {"item": "Piezo / MEMS actuator dissipation at 4 K (dielectric loss, closed-loop dither)", "low_w": 1.0e-6, "high_w": 1.0e-4, "basis": "planning estimate"},
        {"item": "Laser interferometer readout absorption at 4 K stage", "low_w": 1.0e-5, "high_w": 1.0e-3, "basis": "10 uW - 1 mW readout band from Phase 2 scope"},
        {"item": "Electrostatic patch-potential / contact-resistance heating", "low_w": 1.0e-9, "high_w": 1.0e-6, "basis": "planning estimate"},
        {"item": "Radiation from 50 K shield to 4 K stage, 0.05-0.10 m2, emissivity 0.05-0.10", "low_w": 0.05 * 0.05 * SIGMA_SB * (50.0 ** 4 - 4.0 ** 4), "high_w": 0.1 * 0.1 * SIGMA_SB * (50.0 ** 4 - 4.0 ** 4), "basis": "Stefan-Boltzmann, planning emissivity band"},
        {"item": "Harness conduction (instrumentation wiring from 50 K to 4 K)", "low_w": 1.0e-3, "high_w": 2.0e-2, "basis": "planning estimate for low-thermal-conductivity loomed wiring"},
        {"item": "Mechanical support conduction (carbon-fibre / Vespel standoffs)", "low_w": 1.0e-3, "high_w": 1.0e-2, "basis": "planning estimate"},
    ]
    loads_20mk = [
        {"item": "Piezo / MEMS actuator dissipation at mixing chamber", "low_w": 1.0e-9, "high_w": 1.0e-6, "basis": "planning estimate, low-voltage scanning"},
        {"item": "Readout absorption at mixing chamber (low-power readout)", "low_w": 1.0e-7, "high_w": 1.0e-6, "basis": "low-power readout, at or below 1 uW"},
        {"item": "Electrostatic patch-potential / contact-resistance heating", "low_w": 1.0e-12, "high_w": 1.0e-9, "basis": "planning estimate"},
        {"item": "JPA pump dissipation (S4)", "low_w": 1.0e-10, "high_w": 1.0e-9, "basis": "candidate matrix"},
        {"item": "JTWPA pump dissipation (S5)", "low_w": 1.0e-9, "high_w": 2.0e-8, "basis": "candidate matrix"},
        {"item": "Radiation through shield apertures from 1 K stage", "low_w": 1.0e-9, "high_w": 1.0e-7, "basis": "planning estimate"},
        {"item": "Harness conduction (thermalized coax / loom from still to mixing chamber)", "low_w": 0.5e-6, "high_w": 5.0e-6, "basis": "planning estimate"},
        {"item": "Mechanical support conduction", "low_w": 0.5e-6, "high_w": 3.0e-6, "basis": "planning estimate"},
    ]
    def roll(loads, caps):
        lo = sum(x["low_w"] for x in loads)
        hi = sum(x["high_w"] for x in loads)
        return {"loads": loads, "total_low_w": lo, "total_high_w": hi, "cooling_capacity_w_range": caps, "margin_capacity_high_over_load_high": caps[1] / hi, "margin_capacity_low_over_load_high": caps[0] / hi, "fits_worst_case": caps[0] >= hi}
    r4 = roll(loads_4k, [0.5, 1.5])
    r20 = roll(loads_20mk, [10e-6, 100e-6])
    loads_20mk_bad = [dict(x) for x in loads_20mk]
    for x in loads_20mk_bad:
        if x["item"].startswith("Readout absorption"):
            x["item"] = "Laser interferometer readout absorption at mixing chamber (10 uW - 1 mW band)"
            x["low_w"] = 1.0e-5
            x["high_w"] = 1.0e-3
    r20_bad = roll(loads_20mk_bad, [10e-6, 100e-6])
    return {
        "note": "Planning estimates only; no cryostat has been loaded or measured. Margins are cooling capacity divided by the high-end total load. Near-field radiative exchange across the 30 nm gap is an internal plate-to-plate exchange and is counted in the plate temperature budget, not as a cryostat load.",
        "stage_4k_pulse_tube": r4,
        "stage_20mk_dilution_low_power_readout": r20,
        "stage_20mk_dilution_full_readout_band": r20_bad,
        "design_rule": "Keep optical readout absorption at the mixing-chamber stage at or below about 1 uW, or read out the gap with a low-power cryogenic capacitive / microwave cavity sensor; dump interferometer heat at 4 K where possible.",
    }


def pull_in_budget():
    pc = casimir_pressure_magnitude(GAP_M)
    kmin = pull_in_stiffness_per_area(GAP_M)
    cant = []
    for t_um in [1.0, 5.0, 10.0, 20.0, 50.0, 100.0]:
        t = t_um * 1e-6
        L = cantilever_max_length(t, GAP_M)
        inertia = t ** 3 / 12.0
        defl = pc * L ** 4 / (8.0 * SI_E * inertia)
        sigma = 6.0 * pc * L ** 2 / t ** 2
        cant.append({"thickness_um": t_um, "max_stable_length_um": L * 1e6, "max_length_over_thickness": L / t, "tip_deflection_under_casimir_load_at_limit_nm": defl * 1e9, "root_bending_stress_at_limit_mpa": sigma / 1e6, "stress_within_100mpa_allowable": sigma <= SI_SIGMA_ALLOW})
    plates = []
    for t_um in [1.0, 5.0, 10.0, 20.0, 50.0, 100.0]:
        t = t_um * 1e-6
        R = clamped_plate_max_radius(t, GAP_M)
        plates.append({"thickness_um": t_um, "max_stable_radius_um": R * 1e6, "max_stable_area_um2": math.pi * R ** 2 * 1e12})
    gaps = []
    for a_nm in [30.0, 50.0, 100.0, 200.0, 500.0]:
        a = a_nm * 1e-9
        gaps.append({"gap_nm": a_nm, "pressure_pa": casimir_pressure_magnitude(a), "k_min_per_area_n_m3": pull_in_stiffness_per_area(a), "cantilever_max_length_um_t10um": cantilever_max_length(10e-6, a) * 1e6})
    ref_area = math.pi * (100e-6) ** 2
    w_grav = SI_RHO * 10e-6 * 9.80665
    e_adh = 0.1
    t = 10e-6
    peel = math.sqrt(2.0 * e_adh * t ** 3 / (3.0 * SI_E))
    return {
        "pressure_formula": "P_C = pi^2 hbar c / (240 a^4)",
        "pressure_30nm_pa": pc,
        "pressure_gradient_pa_per_m": pressure_gradient(GAP_M),
        "stability_criterion": "k / A > |dP_C / da| = 4 P_C / a (parallel-plate spring stability against snap-in)",
        "k_min_per_area_n_m3": kmin,
        "reference_100um_radius_plate_force_n": pc * ref_area,
        "reference_100um_radius_plate_min_stiffness_n_m": kmin * ref_area,
        "silicon_cantilever_model": "Rectangular silicon cantilever, end stiffness k = E w t^3 / (4 L^3), area w L, so k / A = E t^3 / (4 L^4); E = 169 GPa. Treat as the stability bound for a plate whose compliance is set by the cantilever.",
        "silicon_cantilevers": cant,
        "clamped_circular_plate_model": "Clamped circular silicon plate, centre stiffness k = 16 pi D / R^2, D = E t^3 / (12 (1 - nu^2)), nu = 0.28; uniform-load stiffening not credited, so this is a conservative centre-stiffness bound",
        "clamped_circular_plates": plates,
        "gap_scan": gaps,
        "gravity_sag_pressure_pa_10um_si": w_grav,
        "gravity_over_casimir_ratio_10um_si": w_grav / pc,
        "stiction_note": "Casimir attraction (about 1605 Pa at 30 nm) plus van der Waals adhesion on contact and capillary forces make release after contact difficult; use hard stops / anti-stiction bumps and never let the servo lose the gap.",
        "adhesion_peel_length_m_example": peel,
        "adhesion_peel_length_assumption": "Peel length sqrt(2 gamma_adh t^3 / (3 E)) for 10 um silicon with assumed adhesion energy 0.1 J/m2 (illustrative)",
    }


def recommendations(cands):
    by_id = dict((c["id"], c) for c in cands)
    s1 = dict((x["loss_fraction"], x) for x in by_id["S1"]["loss_degraded"])
    return {
        "experiment_7B_primary": {
            "optical": "S1: 1064 nm PPKTP OPO, highest optical negative-energy density (about 0.60 J/m3 at 15 dB generated)",
            "microwave": "S4: 4-8 GHz JPA at 10-20 mK, narrowband, lowest pump power and lowest added thermal noise, cleanest cryogenic low-noise microwave verification",
        },
        "experiment_7B_secondary": "S2 1550 nm fiber-coupled squeezer as compact telecom alternative; S5 JTWPA for broadband microwave checks",
        "experiment_7B_not_primary": "S3 Si3N4 chip: valuable for SWaP demonstrators but 1-4 dB off-chip squeezing gives far lower negative-energy density",
        "experiment_7A_thermal": "Use a silicon or fused-silica gap-setting loop with cryogenic operation (4 K) for drift stability; Zerodur class 0 is acceptable at room temperature for short loops; keep the metrology loop short; closed-loop gap servo with interferometric or capacitive readout",
        "s1_loss_5pct_observed_db": s1[0.05]["observed_db"],
        "s1_loss_10pct_observed_db": s1[0.10]["observed_db"],
        "s1_loss_5pct_density_j_m3": s1[0.05]["loss_degraded_peak_negative_density_j_m3"],
        "s1_loss_10pct_density_j_m3": s1[0.10]["loss_degraded_peak_negative_density_j_m3"],
    }


def main():
    p1 = phase1_baseline()
    cands = candidate_matrix()
    rho30 = casimir_rho(GAP_M)
    result = {
        "title": "Event Horizon GATE_07 Phase 2: Squeezed-Vacuum Source Selection and 30 nm Casimir Stack Thermal Budget",
        "date": "2026-12-20",
        "credit": CREDIT,
        "scope": "Analytical design of a real, thermally stable laboratory testbed for Phase 1 Experiments 7A and 7B. Nothing has been built or measured. Phase 2 does NOT close the 37.51-order exotic-energy gap (-535.03 J/m3 at 30 nm vs 1.73e40 J/m3).",
        "gate": {"id": "GATE_07_NEGATIVE_ENERGY_WALL", "status": GATE07_STATUS, "substatus": GATE07_SUBSTATUS, "physical_source_built": False, "gap_closed": False},
        "two_ring_core": CORE,
        "phase1_alignment": p1,
        "phase2_baseline_check": {"rho_30nm_j_m3": rho30, "orders_short_30nm": orders_short(rho30), "matches_phase1": abs(rho30 - p1["rho_30nm_j_m3"]) < 1e-9},
        "squeezed_vacuum_candidates": cands,
        "loss_degradation_table": loss_cap_table(),
        "recommendations": recommendations(cands),
        "near_field_radiative_heat_transfer": nfrht_budget(),
        "thermal_casimir_correction": thermal_casimir_table(),
        "zero_temperature_lifshitz_casimir": lifshitz_casimir.benchmark_table(),
        "lifshitz_gap_tolerance_sensitivity": lifshitz_casimir.gap_tolerance_sensitivity(),
        "gap_stability_thermal_expansion": gap_drift_budget(),
        "heat_load_rollup": heat_load_rollup(),
        "pull_in_stiction": pull_in_budget(),
    }
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, sort_keys=False)
    print("wrote", OUT_JSON)


if __name__ == "__main__":
    main()
