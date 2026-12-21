import ast
import json
import math
import os
import re
import tokenize

import gate07_nbtin_cfrp_stack as mod

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "gate07_nbtin_cfrp_results_2026-12-20.json")
CSV_PATH = os.path.join(BASE_DIR, "gate07_nbtin_cfrp_summary.csv")
PY_FILES = [
    os.path.join(BASE_DIR, "gate07_nbtin_cfrp_stack.py"),
    os.path.join(BASE_DIR, "test_gate07_nbtin_cfrp.py"),
]


def load_results():
    if not os.path.exists(JSON_PATH):
        mod.main()
    with open(JSON_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def test_01_outputs_exist_and_credit():
    data = load_results()
    assert os.path.exists(JSON_PATH)
    assert os.path.exists(CSV_PATH)
    assert data["credit"] == "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."


def test_02_gate07_remains_honestly_open():
    data = load_results()
    assert data["gate"]["id"] == "GATE_07"
    assert data["gate"]["status"] == "OPEN_PHYSICAL_SOURCE_REQUIRED"
    assert data["gate"]["substatus"] == "HOLD_SOURCE_OPEN"


def test_03_anchors_match_phase2_constants():
    data = load_results()
    a = data["anchors"]
    assert math.isclose(a["gap_m"], 30.0e-9, rel_tol=1e-12)
    assert math.isclose(a["casimir_pressure_Pa"], 1605.0, rel_tol=1e-12)
    assert math.isclose(a["k_crit_over_A_N_m3"], 2.14e11, rel_tol=1e-12)
    assert math.isclose(a["cryo_budget_4K_W"], 1.5, rel_tol=1e-12)
    assert math.isclose(a["cryo_budget_20mK_W"], 100.0e-6, rel_tol=1e-12)


def test_04_five_layer_bom_structure():
    data = load_results()
    bom = data["baseline_5_layer_bom"]
    assert len(bom) == 5
    assert [b["layer"] for b in bom] == [1, 2, 3, 4, 5]


def test_05_all_em_residuals_below_1e24():
    data = load_results()
    assert len(data["em_5_layer_sweep"]) == 30
    for row in data["em_5_layer_sweep"]:
        assert row["power_R_residual"] < 1.0e-24


def test_06_energy_conservation_all_em_rows():
    data = load_results()
    for row in data["em_5_layer_sweep"]:
        assert math.isclose(row["eta_sum"], 1.0, abs_tol=1.0e-12)


def test_07_passive_r0_at_6ghz_20mk_thick_nbtin():
    data = load_results()
    rows = [
        r for r in data["em_5_layer_sweep"]
        if r["op_label"] == "6GHz_20mK_JPA" and r["t_sc_nm"] >= 600.0
    ]
    assert len(rows) == 6
    for r in rows:
        assert r["passive_R0_achieved"] is True
        assert r["R_sq_Ohm_sq"] > 0.0
        assert r["C_sq_F"] > 0.0
        assert r["strictly_stable"] is True


def test_08_thin_nbtin_200nm_fails_passive_r0_at_6ghz_20mk():
    data = load_results()
    rows = [
        r for r in data["em_5_layer_sweep"]
        if r["op_label"] == "6GHz_20mK_JPA" and r["t_sc_nm"] <= 400.0
    ]
    assert len(rows) == 4
    for r in rows:
        assert r["passive_R0_achieved"] is False
        assert r["eta_CFRP"] > 1.0


def test_09_6ghz_4k_overdamped_by_bcs_matches_phase4():
    data = load_results()
    rows = [r for r in data["em_5_layer_sweep"] if r["op_label"] == "6GHz_4K_JPA"]
    assert len(rows) == 10
    for r in rows:
        assert r["passive_R0_achieved"] is False


def test_10_413p8ghz_4k_wien_passive_r0_all_thicknesses():
    data = load_results()
    rows = [r for r in data["em_5_layer_sweep"] if r["op_label"] == "413.8GHz_4K_Wien"]
    assert len(rows) == 10
    for r in rows:
        assert r["passive_R0_achieved"] is True
        assert r["power_R_residual"] < 1.0e-24
        assert r["strictly_stable"] is True
        assert 150.0 < r["q_loaded"] < 300.0


def test_11_london_shielding_exact_exponential():
    data = load_results()
    for r in data["em_5_layer_sweep"]:
        expected = math.exp(-2.0 * r["t_sc_nm"] / r["lambda_L_T_nm"])
        assert math.isclose(r["london_shield_exp_minus_2t_over_lam"], expected, rel_tol=1e-12)


def test_12_cfrp_leakage_monotonically_decreases_with_t_sc():
    data = load_results()
    for buf in ["Fused_Silica_CMP", "CVD_SiC_CMP"]:
        for op in ["6GHz_20mK_JPA", "6GHz_4K_JPA", "413.8GHz_4K_Wien"]:
            sub = sorted(
                [r for r in data["em_5_layer_sweep"] if r["buffer"] == buf and r["op_label"] == op],
                key=lambda x: x["t_sc_nm"],
            )
            leaks = [x["eta_CFRP"] for x in sub]
            for i in range(len(leaks) - 1):
                assert leaks[i + 1] < leaks[i]


def test_13_cfrp_leakage_suppression_at_1000nm_and_thresholds():
    data = load_results()
    for r in data["em_5_layer_sweep"]:
        if r["t_sc_nm"] == 1000.0:
            assert r["london_shield_exp_minus_2t_over_lam"] < 1.0e-4
        if r["op_label"] == "413.8GHz_4K_Wien" and r["t_sc_nm"] == 1000.0:
            assert r["eta_CFRP"] < 1.0e-4
    for th in data["t_sc_leakage_thresholds_1e4"]:
        assert 900.0 < th["t_sc_for_london_exp_lt_1e4_nm"] < 950.0
        if th["op_label"] == "413.8GHz_4K_Wien":
            assert th["t_sc_for_eta_CFRP_lt_1e4_nm"] < 900.0


def test_14_bulk_convergence_matches_phase4_nbtin():
    data = load_results()
    r_6g = [
        r for r in data["em_5_layer_sweep"]
        if r["buffer"] == "Fused_Silica_CMP" and r["op_label"] == "6GHz_20mK_JPA" and r["t_sc_nm"] == 1000.0
    ][0]
    assert abs(r_6g["R_sq_Ohm_sq"] - 447.7733) < 3.0
    assert abs(r_6g["q_loaded"] - 17287.5) < 50.0
    r_413 = [
        r for r in data["em_5_layer_sweep"]
        if r["buffer"] == "Fused_Silica_CMP" and r["op_label"] == "413.8GHz_4K_Wien" and r["t_sc_nm"] == 1000.0
    ][0]
    assert abs(r_413["R_sq_Ohm_sq"] - 641.4469) < 1.0
    assert abs(r_413["q_loaded"] - 250.10) < 0.5


def test_15_abcd_determinant_is_unity():
    back = mod.stack_back_admittance(2.0 * math.pi * 6.0e9, 0.02, 800.0e-9, mod.BUFFER_MATERIALS[0])
    for gamma, zc, t_m in [
        (back["gamma_gap"], back["z_gap"], mod.GAP_M),
        (back["gamma_sc"], back["z_sc"], 800.0e-9),
        (back["gamma_buf"], back["z_buf"], mod.BUFFER_MATERIALS[0]["thickness_m"]),
    ]:
        a, b, c, d = mod.layer_abcd(gamma, zc, t_m)
        assert abs((a * d - b * c) - 1.0) < 1.0e-12


def test_16_cryo_bow_sweep_size_and_sub_1nm_combos():
    data = load_results()
    assert len(data["cryo_bow_sweep"]) == 80
    assert len(data["cryo_bow_sub_1nm_single_sided_20mK"]) >= 10
    for rec in data["cryo_bow_sub_1nm_single_sided_20mK"]:
        assert rec["bow_clt_nm"] < 1.0


def test_17_fused_silica_has_lower_bow_than_sic_single_sided():
    data = load_results()
    fs = [r for r in data["cryo_bow_sweep"] if r["buffer"] == "Fused_Silica_CMP" and r["cooldown"] == "300K_to_20mK" and r["h_cfrp_mm"] == 5.0 and r["aperture_L_mm"] == 2.0][0]
    sic = [r for r in data["cryo_bow_sweep"] if r["buffer"] == "CVD_SiC_CMP" and r["cooldown"] == "300K_to_20mK" and r["h_cfrp_mm"] == 5.0 and r["aperture_L_mm"] == 2.0][0]
    assert fs["bow_clt_nm"] < 1.0
    assert fs["bow_clt_nm"] < sic["bow_clt_nm"] / 10.0


def test_18_stoney_matches_clt_for_thick_cfrp():
    data = load_results()
    r = [x for x in data["cryo_bow_sweep"] if x["buffer"] == "Fused_Silica_CMP" and x["cooldown"] == "300K_to_20mK" and x["h_cfrp_mm"] == 10.0 and x["aperture_L_mm"] == 5.0][0]
    assert abs(r["bow_clt_nm"] - r["bow_stoney_nm"]) / r["bow_clt_nm"] < 0.02


def test_19_bow_scales_as_L_squared_and_inv_h_squared():
    data = load_results()
    r1 = [x for x in data["cryo_bow_sweep"] if x["buffer"] == "Fused_Silica_CMP" and x["cooldown"] == "300K_to_4K" and x["h_cfrp_mm"] == 5.0 and x["aperture_L_mm"] == 1.0][0]
    r2 = [x for x in data["cryo_bow_sweep"] if x["buffer"] == "Fused_Silica_CMP" and x["cooldown"] == "300K_to_4K" and x["h_cfrp_mm"] == 5.0 and x["aperture_L_mm"] == 2.0][0]
    assert math.isclose(r2["bow_clt_nm"] / r1["bow_clt_nm"], 4.0, rel_tol=1e-9)
    r3 = [x for x in data["cryo_bow_sweep"] if x["buffer"] == "Fused_Silica_CMP" and x["cooldown"] == "300K_to_4K" and x["h_cfrp_mm"] == 10.0 and x["aperture_L_mm"] == 1.0][0]
    assert 3.9 < (r1["bow_clt_nm"] / r3["bow_clt_nm"]) < 4.1


def test_20_cfrp_specific_stiffness_beats_au_by_over_25x():
    data = load_results()
    ratio = data["casimir_pullin_mechanics"]["cfrp_vs_au_specific_stiffness_ratio"]
    assert ratio > 26.0
    assert ratio < 27.5


def test_21_cfrp_bending_stiffness_exceeds_si_and_au_at_equal_thickness():
    data = load_results()
    comp = {c["material"]: c for c in data["casimir_pullin_mechanics"]["specific_stiffness_comparison"]}
    assert comp["M55J_CyanateEster_QI"]["D_at_1mm_N_m"] > comp["SingleCrystal_Si_100"]["D_at_1mm_N_m"]
    assert comp["M55J_CyanateEster_QI"]["D_at_1mm_N_m"] > 2.0 * comp["Solid_Au_Bulk"]["D_at_1mm_N_m"]


def test_22_h_min_gives_exact_100x_pullin_safety_factor():
    data = load_results()
    for row in data["casimir_pullin_mechanics"]["h_min_for_100x_sf"]:
        l_m = row["aperture_L_mm"] * 1.0e-3
        h_m = row["M55J_CyanateEster_QI_h_min_mm"] * 1.0e-3
        d_val = mod.plate_D(mod.CFRP_PROPS["E_Pa"], mod.CFRP_PROPS["nu"], h_m)
        k_eff = (1024.0 * d_val) / (l_m ** 4)
        sf = k_eff / mod.K_CRIT_OVER_A_N_M3
        assert math.isclose(sf, 100.0, rel_tol=1e-9)


def test_23_nominal_5mm_cfrp_exceeds_100x_sf_up_to_10mm_aperture():
    data = load_results()
    rows = [
        r for r in data["casimir_pullin_mechanics"]["plate_grid"]
        if r["material"] == "M55J_CyanateEster_QI" and r["h_mm"] == 5.0
    ]
    assert len(rows) == 5
    for r in rows:
        assert r["pullin_safety_factor"] > 900.0
        assert r["w_max_nm"] < 0.01


def test_24_cfrp_mass_savings_vs_au_at_100x_sf():
    data = load_results()
    for row in data["casimir_pullin_mechanics"]["h_min_for_100x_sf"]:
        ratio = row["Solid_Au_Bulk_mass_at_h_min_kg_m2"] / row["M55J_CyanateEster_QI_mass_at_h_min_kg_m2"]
        assert ratio > 14.0


def test_25_omega_hygiene_zero_comments_docstrings_dollars():
    for path in PY_FILES:
        with open(path, "r", encoding="utf-8") as fh:
            src = fh.read()
        assert chr(36) not in src
        with open(path, "rb") as fb:
            for tok in tokenize.tokenize(fb.readline):
                assert tok.type != tokenize.COMMENT
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                assert ast.get_docstring(node) is None


def test_26_strict_separation_no_forbidden_terms():
    forbidden = [
        re.compile(r"quantum\s*9", re.IGNORECASE),
        re.compile(r"\bq9\b", re.IGNORECASE),
        re.compile(r"six[\s-]*ring", re.IGNORECASE),
        re.compile(r"6[\s-]*ring", re.IGNORECASE),
        re.compile(r"moradib", re.IGNORECASE),
    ]
    for path in [
        os.path.join(BASE_DIR, "gate07_nbtin_cfrp_stack.py"),
        os.path.join(BASE_DIR, "gate07_nbtin_cfrp_results_2026-12-20.json"),
        os.path.join(BASE_DIR, "gate07_nbtin_cfrp_summary.csv"),
    ]:
        with open(path, "r", encoding="utf-8") as fh:
            txt = fh.read()
        for pat in forbidden:
            assert pat.search(txt) is None


def test_27_buffer_roughness_below_0p3nm():
    for buf in mod.BUFFER_MATERIALS:
        assert buf["roughness_rq_nm"] < 0.3


def test_28_markdown_docs_exist_with_credit_and_hygiene():
    forbidden = [
        re.compile(r"quantum\s*9", re.IGNORECASE),
        re.compile(r"\bq9\b", re.IGNORECASE),
        re.compile(r"six[\s-]*ring", re.IGNORECASE),
        re.compile(r"6[\s-]*ring", re.IGNORECASE),
        re.compile(r"moradib", re.IGNORECASE),
    ]
    for name in ["GATE07_PHASE5_NBTIN_CFRP_SPEC.md", "README.md"]:
        path = os.path.join(BASE_DIR, name)
        assert os.path.exists(path)
        with open(path, "r", encoding="utf-8") as fh:
            txt = fh.read()
        assert "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok." in txt
        for pat in forbidden:
            assert pat.search(txt) is None
