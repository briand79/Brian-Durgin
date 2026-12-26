import ast
import csv
import io
import json
import math
import os
import re
import tokenize

import gate07_phase6_lab_plan as mod

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "gate07_phase6_lab_budget_2026-12-20.json")
CSV_PATH = os.path.join(BASE_DIR, "gate07_phase6_acceptance_gates_2026-12-20.csv")
MD_PATH = os.path.join(BASE_DIR, "GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.md")
PDF_PATH = os.path.join(BASE_DIR, "GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.pdf")
README_PATH = os.path.join(BASE_DIR, "README.md")
PY_FILES = [
    os.path.join(BASE_DIR, "gate07_phase6_lab_plan.py"),
    os.path.join(BASE_DIR, "test_gate07_phase6_lab_plan.py"),
]
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
PHASE5_SHA256 = {
    "GATE07_PHASE5_NBTIN_CFRP_SPEC.md": "e83defbe43c1ad91b5bb48e6237618b886a4be47aea59edf6afeb4f2354b3a1a",
    "gate07_nbtin_cfrp_results_2026-12-20.json": "97b7cc47abb006cba918599ce4ab6d0bb9b280b2913d5eb04e94b83c92674a8a",
    "gate07_nbtin_cfrp_stack.py": "4374fcb313b2e3e8c6e605e14840ff1bbbc024336ebc2bddc8161204ad099a8c",
}
PHASE4_REPORT_SHA256 = "54add8a384372fda9f99c1930f636f0de7382518c1f32d3e4d8a6b8b28d6e842"


def load_results():
    if not os.path.exists(JSON_PATH) or not os.path.exists(CSV_PATH):
        mod.main()
    with open(JSON_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def forbidden_patterns():
    return [
        re.compile("quantum" + r"\s*" + "9", re.IGNORECASE),
        re.compile(r"\b" + "q" + "9" + r"\b", re.IGNORECASE),
        re.compile("six" + r"[\s-]*" + "ring", re.IGNORECASE),
        re.compile("6" + r"[\s-]*" + "ring", re.IGNORECASE),
        re.compile("mora" + "dib", re.IGNORECASE),
    ]


def sens(data, bench):
    for s in data["fabrication_tolerance_sensitivity"]:
        if s["bench"] == bench:
            return s
    raise KeyError(bench)


def row(s, param, delta):
    for r in s["sensitivity_rows"]:
        if r["parameter"] == param and math.isclose(r["delta"], delta):
            return r
    raise KeyError((param, delta))


def test_01_outputs_exist_and_credit():
    data = load_results()
    assert os.path.exists(JSON_PATH)
    assert os.path.exists(CSV_PATH)
    assert data["credit"] == CREDIT


def test_02_gate07_remains_honestly_open():
    data = load_results()
    assert data["gate"]["id"] == "GATE_07"
    assert data["gate"]["status"] == "OPEN_PHYSICAL_SOURCE_REQUIRED"
    assert data["gate"]["substatus"] == "HOLD_SOURCE_OPEN"
    g = [x for x in data["acceptance_gates"] if x["gate_id"] == "GATE-07"][0]
    assert g["status"] == "open"


def test_03_omega_constants_exact():
    o = load_results()["omega_constants"]
    assert math.isclose(o["Omega_sr"], 4.0 * math.pi, rel_tol=1e-15)
    assert o["Psi0_Hz"] == 1000.0
    assert o["gamma_sync"] == 0.05
    assert o["tau_sync_s"] == 20.0
    assert o["ell0_m"] == 1.0


def test_04_phase5_inputs_unmodified():
    for name, digest in PHASE5_SHA256.items():
        assert mod.sha256_file(os.path.join(mod.PHASE5_DIR, name)) == digest
    p4 = "/workspace/event_horizon_gate07_phase4_2026-12-20/GATE07_PHASE4_R0_FIXES_REPORT.md"
    assert mod.sha256_file(p4) == PHASE4_REPORT_SHA256
    rec = load_results()["phase5_input_sha256"]
    for name, digest in PHASE5_SHA256.items():
        assert rec[name] == digest


def test_05_five_layer_stack_parameters():
    st = load_results()["stack"]
    assert [x["layer"] for x in st] == [5, 4, 3, 2, 1]
    assert st[0]["thickness"] == "5.0 mm"
    assert st[1]["thickness"] == "50 um" and st[1]["R_q_nm"] == 0.20
    assert st[2]["thickness"] == "1000 nm" and st[2]["T_c_K"] == 15.0 and st[2]["lambda_L0_nm"] == 200.0
    assert st[3]["thickness"] == "30.0 nm"
    assert st[3]["P_C_Pa"] == 1605.0
    assert st[3]["k_crit_over_A_N_m3"] == 2.14e11


def test_06_bench_a_anchors_match_phase5():
    a = load_results()["phase5_anchors_t_sc_1000nm_fused_silica"]["6GHz_20mK_JPA"]
    assert a["passive_R0_achieved"] is True
    assert math.isclose(a["R_sq_Ohm_sq"], 449.99, abs_tol=0.01)
    assert math.isclose(a["C_sq_F"], 2.434e-9, rel_tol=2e-4)
    assert math.isclose(a["q_loaded"], 17286.0, abs_tol=1.0)
    assert math.isclose(a["bw_20dB_Hz"], 34.88e3, rel_tol=1e-3)
    assert math.isclose(a["eta_front"], 0.8372, abs_tol=1e-4)
    assert math.isclose(a["eta_CFRP"], 0.0040, abs_tol=1e-4)


def test_07_bench_b_anchors_match_phase5():
    b = load_results()["phase5_anchors_t_sc_1000nm_fused_silica"]["413.8GHz_4K_Wien"]
    assert b["passive_R0_achieved"] is True
    assert math.isclose(b["frequency_Hz"], 413.8e9, rel_tol=1e-4)
    assert math.isclose(b["R_sq_Ohm_sq"], 641.85, abs_tol=0.01)
    assert math.isclose(b["C_sq_F"], 0.5106e-12, rel_tol=2e-4)
    assert math.isclose(b["q_loaded"], 250.1, abs_tol=0.1)
    assert math.isclose(b["bw_20dB_Hz"], 166.3e6, rel_tol=1e-3)
    assert math.isclose(b["eta_front"], 0.5869, abs_tol=1e-4)
    assert math.isclose(b["eta_CFRP"], 1.7e-5, rel_tol=0.05)


def test_08_six_ghz_4k_is_negative_control_anchor():
    c = load_results()["phase5_anchors_t_sc_1000nm_fused_silica"]["6GHz_4K_JPA"]
    assert c["passive_R0_achieved"] is False
    assert c["R_sq_Ohm_sq"] is None


def test_09_leakage_thresholds_carried_forward():
    th = load_results()["phase5_leakage_thresholds"]
    fs6 = [t for t in th if t["buffer"] == "Fused_Silica_CMP" and t["op_label"] == "6GHz_20mK_JPA"][0]
    assert math.isclose(fs6["t_sc_for_eta_CFRP_lt_1e4_nm"], 1369.2, abs_tol=0.1)


def test_10_nominal_match_and_bandwidth_reproduced():
    data = load_results()
    a = sens(data, "Bench_A")["nominal"]
    b = sens(data, "Bench_B")["nominal"]
    assert a["S11sq_nominal_dB"] < -100.0
    assert b["S11sq_nominal_dB"] < -100.0
    assert math.isclose(a["bw_20dB_Hz_check"], a["phase5_bw_20dB_Hz"], rel_tol=1e-4)
    assert math.isclose(b["bw_20dB_Hz_check"], b["phase5_bw_20dB_Hz"], rel_tol=1e-4)


def test_11_rsq_tolerance_rows_pass_minus30db_both_benches():
    data = load_results()
    for bench in ("Bench_A", "Bench_B"):
        s = sens(data, bench)
        for pct in (-5.0, -2.0, -1.0, 1.0, 2.0, 5.0):
            r = row(s, "R_sq", pct)
            assert r["passes_minus30dB_at_design_f0"]
            assert abs(r["f_dip_shift_ppm"]) < 0.1


def test_12_rsq_mismatch_formula():
    data = load_results()
    for bench in ("Bench_A", "Bench_B"):
        s = sens(data, bench)
        r0 = s["nominal"]["R_sq_Ohm_sq"]
        for pct in (-5.0, 5.0, 2.0):
            rr = r0 * (1.0 + pct / 100.0)
            g0 = 1.0 / r0
            gs = 1.0 / rr
            yin_re = mod.Y0 - g0
            gamma = (g0 - gs) / (2.0 * mod.Y0 + gs - g0)
            expected = 10.0 * math.log10(gamma * gamma)
            assert math.isclose(row(s, "R_sq", pct)["S11sq_at_design_f0_dB"], expected, abs_tol=0.05)


def test_13_gap_tolerance_shifts_dip_but_preserves_depth():
    data = load_results()
    for bench in ("Bench_A", "Bench_B"):
        s = sens(data, bench)
        for dd in (-1.0, -0.5, 0.5, 1.0):
            r = row(s, "gap_d", dd)
            assert not r["passes_minus20dB_at_design_f0"]
            assert r["dip_depth_passes_minus30dB"]
            assert r["f_dip_shift_ppm"] * dd < 0.0
            assert 2000.0 < abs(r["f_dip_shift_ppm"] / dd) < 2300.0


def test_14_c_sq_retune_recovers_design_frequency_match():
    data = load_results()
    for bench in ("Bench_A", "Bench_B"):
        s = sens(data, bench)
        for dd in (-1.0, -0.5, 0.5, 1.0):
            r = row(s, "gap_d", dd)
            assert r["S11sq_at_design_f0_after_C_sq_retune_dB"] <= -30.0
            assert abs(r["C_sq_retune_fractional_change"]) < 0.01
        for dt in (-100.0, 100.0):
            r = row(s, "t_sc", dt)
            assert r["S11sq_at_design_f0_after_C_sq_retune_dB"] <= -30.0


def test_15_tsc_tolerance_effects():
    data = load_results()
    a = sens(data, "Bench_A")
    for dt in (-100.0, 100.0):
        r = row(a, "t_sc", dt)
        assert not r["passes_minus20dB_at_design_f0"]
        assert r["dip_depth_passes_minus30dB"]
    b = sens(data, "Bench_B")
    for dt in (-100.0, 100.0):
        assert row(b, "t_sc", dt)["passes_minus20dB_at_design_f0"]


def test_16_fixed_sheet_design_frequency_limits_ordered():
    data = load_results()
    for bench in ("Bench_A", "Bench_B"):
        lim = sens(data, bench)["fixed_sheet_design_frequency_limits"]
        l20 = lim["minus20_dB"]
        l30 = lim["minus30_dB"]
        for k in ("R_sq_plus_pct", "R_sq_minus_pct", "gap_plus_nm", "gap_minus_nm", "t_sc_minus_nm"):
            assert l30[k] < l20[k]
            assert l30[k] > 0.0
    a20 = sens(data, "Bench_A")["fixed_sheet_design_frequency_limits"]["minus20_dB"]
    assert a20["gap_plus_nm"] < 0.01
    assert a20["R_sq_plus_pct"] > 5.0
    b20 = sens(data, "Bench_B")["fixed_sheet_design_frequency_limits"]["minus20_dB"]
    assert 0.05 < b20["gap_plus_nm"] < 0.2


def test_17_limits_sit_on_threshold():
    f0 = 6.0e9
    s = sens(load_results(), "Bench_A")
    r0 = s["nominal"]["R_sq_Ohm_sq"]
    c0 = s["nominal"]["C_sq_F"]
    lim = s["fixed_sheet_design_frequency_limits"]["minus20_dB"]["gap_plus_nm"] * 1.0e-9
    v = mod.db10(mod.reflectance(f0, 0.02, r0, c0, 1000e-9, 30e-9 + lim, mod.FUSED))
    assert math.isclose(v, -20.0, abs_tol=0.01)
    limp = s["fixed_sheet_design_frequency_limits"]["minus30_dB"]["R_sq_plus_pct"]
    v2 = mod.db10(mod.reflectance(f0, 0.02, r0 * (1.0 + limp / 100.0), c0, 1000e-9, 30e-9, mod.FUSED))
    assert math.isclose(v2, -30.0, abs_tol=0.01)


def test_18_dip_depth_gap_limit_larger_than_design_frequency_limit():
    data = load_results()
    for bench in ("Bench_A", "Bench_B"):
        s = sens(data, bench)
        assert s["dip_depth_limits"]["minus30_dB"]["gap_plus_nm_for_dip_depth"] > 1.0
        assert s["dip_depth_limits"]["minus30_dB"]["gap_plus_nm_for_dip_depth"] > s["fixed_sheet_design_frequency_limits"]["minus30_dB"]["gap_plus_nm"]


def test_19_photon_occupation_limits():
    assert math.isclose(mod.photon_occupation(6.0e9, 300.0), 1041.2, rel_tol=1e-3)
    assert mod.photon_occupation(6.0e9, 0.02) < 1.0e-6
    assert mod.photon_occupation(1.0e12, 0.0) == 0.0


def test_20_bench_a_cold_attenuation_thermal_photons():
    ba = load_results()["bench_A_link_budget"]
    assert ba["input_chain_60dB"]["n_th_at_sample"] < 0.01
    assert ba["input_chain_60dB"]["n_th_much_less_than_1"] is True
    assert ba["input_chain_30dB_comparison"]["n_th_at_sample"] > ba["input_chain_60dB"]["n_th_at_sample"]
    total = sum(s["attenuation_dB"] for s in ba["input_chain_60dB"]["stages"])
    assert total == 60.0
    temps = [s["T_K"] for s in ba["input_chain_60dB"]["stages"]]
    assert temps == sorted(temps, reverse=True)


def test_21_bench_a_probe_power_ceiling():
    ba = load_results()["bench_A_link_budget"]
    for p in ba["probe_power"]:
        assert p["below_1nW"]
        assert p["fraction_of_20mK_budget"] < 1.0e-4
    rec = [h for h in ba["self_heating_estimate"] if h["P_dissipated_W"] == 1.0e-10 and h["assumed_sample_to_MXC_thermal_conductance_W_per_K"] == 1.0e-6][0]
    assert rec["within_1mK_of_20mK"]
    assert "100 pW" in ba["probe_power_ceiling_rule"]


def test_22_bench_a_snr_budget():
    ba = load_results()["bench_A_link_budget"]
    rows = ba["snr_budget"]
    assert len(rows) == 2 * 4 * 2 * 3
    for r in rows:
        assert r["max_noise_bandwidth_for_40dB_SNR_Hz"] > 0.0
        assert r["averaging_time_s"] > 0.0
        assert math.isclose(r["P_reflected_W"], r["P_incident_W"] * 10.0 ** (r["return_loss_dB"] / 10.0), rel_tol=1e-12)
    jpa = [r for r in rows if r["amplifier"].startswith("JPA") and r["P_incident_W"] == 1.0e-10 and r["return_loss_dB"] == -30.0][0]
    hemt = [r for r in rows if r["amplifier"].startswith("cryo_HEMT") and r["P_incident_W"] == 1.0e-10 and r["return_loss_dB"] == -30.0][0]
    assert jpa["max_noise_bandwidth_for_40dB_SNR_Hz"] > hemt["max_noise_bandwidth_for_40dB_SNR_Hz"]
    assert jpa["max_noise_bandwidth_for_40dB_SNR_Hz"] > 1.0e3


def test_23_bench_b_thermal_budget_within_4k_power():
    bb = load_results()["bench_B_link_budget"]
    assert bb["thermal_load_total_estimate_W"] < 1.0
    assert bb["thermal_margin_vs_1W"] > 10.0
    assert bb["cooling_power_4K_phase2_anchor_W"] == 1.5
    for s in bb["source_budget"]:
        assert s["fraction_of_4K_budget_1W"] < 1.0e-3


def test_24_bench_b_calibration_standards_complete():
    bb = load_results()["bench_B_link_budget"]
    names = [s["standard"] for s in bb["calibration_standards"]]
    for need in ("short", "load", "empty_cavity_reference"):
        assert need in names
    assert math.isclose(bb["wavelength_um"], 724.44, rel_tol=1e-3)
    for d in bb["detector_budget"]:
        assert d["max_ENBW_for_40dB_SNR_Hz"] > 1.0


def test_25_capacitive_gap_sensing():
    met = load_results()["casimir_gap_metrology"]
    for a in met["capacitive_sensing"]:
        assert math.isclose(a["C_gap_F"], mod.EPS0 * a["area_m2"] / 30e-9, rel_tol=1e-12)
        for s in a["sensitivity"]:
            assert math.isclose(s["fractional_dC_over_C"], s["delta_d_nm"] / 30.0, rel_tol=1e-12)
    one = [a for a in met["capacitive_sensing"] if a["area_label"] == "1 mm x 1 mm"][0]
    assert math.isclose(one["C_gap_pF"], 295.14, rel_tol=1e-4)
    assert 0.0 < met["electrostatic_limit"]["V_max_for_1pct_Pc_V"] < 0.1


def test_26_uhv_rule_and_ballistic_threshold():
    u = load_results()["casimir_gap_metrology"]["uhv"]
    assert u["phase6_cavity_threshold_Torr"] == 1.0e-9
    assert u["phase4_cavity_threshold_Torr"] == 1.0e-5
    assert "ONLY" in u["phase4_rule"]
    assert u["N2_ballistic_1atm_300K_W_m2K"] == 80414.0
    assert u["Knudsen_number_1atm_300K"] > 1.0
    for t in u["pressure_thresholds_1e-4_of_NFRHT"]:
        assert t["P_Torr_where_ballistic_equals_1e-4_of_NFRHT"] > 1.0e-9
        assert t["margin_factor_at_1e-9_Torr"] > 1000.0
    for b in u["ballistic_table"]:
        if b["P_Torr"] <= 1.0e-9:
            assert b["ratio_to_300K_Au_Au_NFRHT_conductance"] < 1.0e-4


def test_27_flatness_bow_and_pullin():
    met = load_results()["casimir_gap_metrology"]
    f = met["flatness_requirements"]
    assert f["acceptance_Rq_max_nm"] == 0.25
    assert f["cryo_bow_max_nm"] == 1.0
    bow = {b["aperture_L_mm"]: b for b in met["cryo_bow_5mm_cfrp_fused_silica"]}
    assert math.isclose(bow[1.0]["bow_clt_nm"], 0.044, abs_tol=0.001)
    assert math.isclose(bow[2.0]["bow_clt_nm"], 0.178, abs_tol=0.001)
    assert bow[5.0]["passes_bow_lt_1nm"] is False
    for p in met["pull_in"]:
        assert p["passes_SF_100x"]
    assert len(met["mechanical_interlocks"]) >= 4


def test_28_negative_control_temperature_sweep():
    neg = load_results()["negative_control_6GHz_vs_T"]
    rows = {r["T_K"]: r for r in neg["rows"]}
    assert rows[0.02]["dip_depth_dB"] <= -30.0
    assert rows[4.0]["dip_depth_dB"] > -10.0
    depths = [rows[t]["dip_depth_dB"] for t in (0.02, 0.5, 1.0, 2.0, 3.0, 4.0)]
    assert depths == sorted(depths)


def test_29_acceptance_gates_csv_matches_json():
    data = load_results()
    with open(CSV_PATH, "r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == len(data["acceptance_gates"])
    assert len(rows) >= 20
    ids = [r["gate_id"] for r in rows]
    assert len(ids) == len(set(ids))
    cats = set(r["category"] for r in rows)
    for c in ("Fabrication", "Metrology", "UHV/Cryo", "Bench A", "Bench A negative control", "Bench B", "Gate status"):
        assert c in cats
    for r, g in zip(rows, data["acceptance_gates"]):
        assert r["gate_id"] == g["gate_id"]
        assert r["pass_condition"] == g["pass_condition"]


def test_30_python_omega_hygiene():
    dollar = chr(36)
    for path in PY_FILES:
        with open(path, "r", encoding="utf-8") as fh:
            src = fh.read()
        assert dollar not in src
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            assert tok.type != tokenize.COMMENT
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                assert ast.get_docstring(node, clean=False) is None


def test_31_strict_separation_all_text_files():
    names = [
        "gate07_phase6_lab_plan.py",
        "test_gate07_phase6_lab_plan.py",
        "gate07_phase6_lab_budget_2026-12-20.json",
        "gate07_phase6_acceptance_gates_2026-12-20.csv",
        "GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.md",
        "README.md",
    ]
    load_results()
    for name in names:
        path = os.path.join(BASE_DIR, name)
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as fh:
            txt = fh.read()
        for pat in forbidden_patterns():
            assert pat.search(txt) is None, name


def test_32_documents_exist_with_credit_and_status():
    for path in (MD_PATH, README_PATH):
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as fh:
            txt = fh.read()
        assert CREDIT in txt
        assert "OPEN_PHYSICAL_SOURCE_REQUIRED" in txt
        assert "HOLD_SOURCE_OPEN" in txt
    assert os.path.exists(PDF_PATH)
    with open(PDF_PATH, "rb") as fh:
        head = fh.read(5)
    assert head == b"%PDF-"
    assert os.path.getsize(PDF_PATH) > 20000


def test_33_plan_document_covers_required_sections():
    with open(MD_PATH, "r", encoding="utf-8") as fh:
        txt = fh.read().lower()
    for key in ("traveller", "bench a", "bench b", "negative control", "failure modes", "acceptance", "purge", "uhv", "casimir"):
        assert key in txt, key


def test_34_readme_checksums_match_files():
    with open(README_PATH, "r", encoding="utf-8") as fh:
        txt = fh.read()
    found = dict((m.group(2), m.group(1)) for m in re.finditer(r"([0-9a-f]{64})\s+(\S+)", txt))
    assert len(found) >= 6
    for name, digest in found.items():
        path = os.path.join(BASE_DIR, name.strip("`"))
        assert os.path.exists(path), name
        assert mod.sha256_file(path) == digest, name
