import ast
import io
import json
import math
import os
import tokenize

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "gate07_r0_fixes_results_2026-12-20.json")
CSV_PATH = os.path.join(BASE_DIR, "gate07_r0_fixes_summary.csv")
SOLVER_PATH = os.path.join(BASE_DIR, "gate07_r0_fixes_prototype.py")
TEST_PATH = os.path.join(BASE_DIR, "test_gate07_r0_fixes.py")
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."


def load_data():
    with open(JSON_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def find_sc(data, material, t_k, freq_label):
    for row in data["fix1_superconducting_mirror_prototypes"]:
        if row["material"] == material and abs(row["T_K"] - t_k) < 1.0e-9 and row["frequency_label"] == freq_label:
            return row
    raise AssertionError(f"Missing superconductor entry: {material} {t_k} {freq_label}")


def find_active(data, label):
    for row in data["fix2_active_gain_300K_and_cryo_au"]:
        if row["label"] == label:
            return row
    raise AssertionError(f"Missing active entry: {label}")


def test_01_outputs_exist():
    assert os.path.isfile(JSON_PATH)
    assert os.path.isfile(CSV_PATH)


def test_02_credit_and_gate_honesty():
    d = load_data()
    assert d["credit"] == CREDIT
    assert d["gate"]["id"] == "GATE_07"
    assert d["gate"]["status"] == "OPEN_PHYSICAL_SOURCE_REQUIRED"
    assert d["gate"]["substatus"] == "HOLD_SOURCE_OPEN"


def test_03_phase2_phase3_anchors():
    d = load_data()
    anc = d["phase2_and_phase3_anchors"]
    assert abs(anc["gap_m"] - 30.0e-9) < 1.0e-18
    assert abs(anc["nfrht_300K_au_au_W_m2"] - 440.81800629429847) < 1.0e-6
    assert abs(anc["nfrht_4K_au_au_W_m2"] - 0.02482778992091441) < 1.0e-9
    assert abs(anc["cryo_budget_4K_W"] - 1.5) < 1.0e-12
    assert abs(anc["cryo_budget_20mK_W"] - 100.0e-6) < 1.0e-12


def test_04_exact_r0_all_superconductor_roots():
    d = load_data()
    for row in d["fix1_superconducting_mirror_prototypes"]:
        assert row["power_R_residual"] < 1.0e-24


def test_05_exact_r0_all_active_roots():
    d = load_data()
    for row in d["fix2_active_gain_300K_and_cryo_au"]:
        assert row["dielectric_cpa"]["power_R_residual"] < 1.0e-24
        assert row["front_sheet_cpa"]["power_R_residual"] < 1.0e-24


def test_06_nb_6ghz_20mk_passive_and_stable():
    d = load_data()
    row = find_sc(d, "Nb", 0.02, "6GHz_JPA_band")
    assert row["sub_gap"] is True
    assert row["passive_R0_possible"] is True
    assert row["strictly_stable"] is True
    assert row["w_pole_over_w0_imag"] < 0.0
    assert abs(row["eta_sum"] - 1.0) < 1.0e-12


def test_07_nbtin_6ghz_20mk_passive_and_stable():
    d = load_data()
    row = find_sc(d, "NbTiN", 0.02, "6GHz_JPA_band")
    assert row["sub_gap"] is True
    assert row["passive_R0_possible"] is True
    assert row["strictly_stable"] is True
    assert row["eta_front"] > 0.84
    assert row["R_sq_Ohm_sq"] > 376.0


def test_08_ybco_6ghz_subgap_but_overdamped_by_rres():
    d = load_data()
    row = find_sc(d, "YBCO", 0.02, "6GHz_JPA_band")
    assert row["sub_gap"] is True
    assert row["R_res_Ohm"] > row["R_s_passive_limit_Ohm"]
    assert row["passive_R0_possible"] is False


def test_09_nbtin_413ghz_20mk_and_4k_passive():
    d = load_data()
    r20 = find_sc(d, "NbTiN", 0.02, "413.8GHz_4K_Wien_peak")
    r4 = find_sc(d, "NbTiN", 4.0, "413.8GHz_4K_Wien_peak")
    assert r20["passive_R0_possible"] is True
    assert r20["eta_front"] > 0.9999
    assert r4["passive_R0_possible"] is True
    assert r4["strictly_stable"] is True


def test_10_ybco_413ghz_20mk_and_4k_passive():
    d = load_data()
    r20 = find_sc(d, "YBCO", 0.02, "413.8GHz_4K_Wien_peak")
    r4 = find_sc(d, "YBCO", 4.0, "413.8GHz_4K_Wien_peak")
    assert r20["passive_R0_possible"] is True
    assert r4["passive_R0_possible"] is True
    assert r20["eta_front"] > 0.94


def test_11_nb_413ghz_20mk_passive_but_4k_overdamped():
    d = load_data()
    r20 = find_sc(d, "Nb", 0.02, "413.8GHz_4K_Wien_peak")
    r4 = find_sc(d, "Nb", 4.0, "413.8GHz_4K_Wien_peak")
    assert r20["passive_R0_possible"] is True
    assert r20["eta_front"] > 0.9998
    assert r4["passive_R0_possible"] is False


def test_12_31thz_breaks_cooper_pairs_for_all_superconductors():
    d = load_data()
    for mat in ("Nb", "NbTiN", "YBCO"):
        for t_k in (0.02, 4.0):
            row = find_sc(d, mat, t_k, "31.04THz_300K_Wien_peak")
            assert row["sub_gap"] is False
            assert row["cooper_pairs_broken"] is True
            assert row["passive_R0_possible"] is False


def test_13_bandwidth_hierarchy_on_passive_sc():
    d = load_data()
    row = find_sc(d, "NbTiN", 0.02, "6GHz_JPA_band")
    bw = row["bandwidths"]
    assert bw["10dB"]["fractional_bw"] > bw["20dB"]["fractional_bw"] > bw["40dB"]["fractional_bw"] > 0.0


def test_14_300k_9p66um_au_matches_phase3_and_exceeds_qcl_gain():
    d = load_data()
    row = find_active(d, "300K_9.66um_Wien_peak")
    dc = row["dielectric_cpa"]
    anc = d["phase2_and_phase3_anchors"]
    assert abs(dc["eps_star_real"] - anc["phase3_300K_wien_au_eps_star_real"]) < 1.0e-6
    assert abs(dc["eps_star_imag"] - anc["phase3_300K_wien_au_eps_star_imag"]) < 1.0e-6
    assert dc["requires_active_gain"] is True
    assert dc["g0_cm_inv"] > 30000.0
    assert dc["g0_cm_inv"] > 300.0 * row["gain_media_comparison"]["QCL_9to10um_max_cm_inv"]


def test_15_300k_1064nm_opo_probe_is_passive_on_30nm_au():
    d = load_data()
    row = find_active(d, "300K_1064nm_OPO_probe")
    assert row["dielectric_cpa"]["requires_active_gain"] is False
    assert row["front_sheet_cpa"]["requires_active_gain"] is False
    assert row["front_sheet_cpa"]["R_sq_Ohm_sq"] > 380.0
    assert row["caves_quantum_noise"]["n_add_phase_insensitive_photons"] == 0.0


def test_16_active_poles_strictly_stable_below_lasing_threshold():
    d = load_data()
    for row in d["fix2_active_gain_300K_and_cryo_au"]:
        assert row["dielectric_cpa"]["strictly_stable"] is True
        assert row["dielectric_cpa"]["w_pole_over_w0_imag"] < 0.0
        assert row["front_sheet_cpa"]["strictly_stable"] is True
        assert row["front_sheet_cpa"]["w_pole_over_w0_imag"] < 0.0
        assert row["front_sheet_cpa"]["abs_Gs_over_G_lasing"] < 1.0


def test_17_6ghz_active_au_lasing_margin_extremely_tight():
    d = load_data()
    row = find_active(d, "20mK_4K_6GHz_JPA_band")
    assert row["front_sheet_cpa"]["abs_Gs_over_G_lasing"] > 0.999
    assert row["front_sheet_cpa"]["lasing_headroom_fraction"] < 0.001


def test_18_caves_quantum_noise_bounds():
    d = load_data()
    r300 = find_active(d, "300K_9.66um_Wien_peak")
    r4 = find_active(d, "4K_413.8GHz_Wien_peak")
    r6 = find_active(d, "20mK_4K_6GHz_JPA_band")
    assert 0.25 < r300["caves_quantum_noise"]["n_add_phase_insensitive_photons"] < 0.35
    assert 0.49 < r4["caves_quantum_noise"]["n_add_phase_insensitive_photons"] < 0.50
    assert 0.499 < r6["caves_quantum_noise"]["n_add_phase_insensitive_photons"] < 0.50
    assert r6["caves_quantum_noise"]["n_add_phase_sensitive_squeezed_photons"] == 0.0


def test_19_cryo_thermal_budget_checks():
    d = load_data()
    r300 = find_active(d, "300K_9.66um_Wien_peak")
    r6 = find_active(d, "20mK_4K_6GHz_JPA_band")
    assert r300["pump_power_and_cryo_budget"]["fits_4K_1p5W_1mm"] is False
    assert r300["pump_power_and_cryo_budget"]["fits_20mK_100uW_100um"] is False
    assert r6["pump_power_and_cryo_budget"]["parametric_jpa_fits_20mK_100uW"] is True


def test_20_salisbury_300k_au_gap_matches_phase3():
    d = load_data()
    sal = d["passive_300K_alternatives"]["salisbury_au_quarter_wave_300K"]
    assert abs(sal["optimal_gap_um"] - 2.3925) < 0.001
    assert sal["passive_R0_possible"] is True
    assert sal["power_R_residual"] < 1.0e-24


def test_21_sic_phonon_polariton_300k_passive_in_30nm_gap():
    d = load_data()
    sic = d["passive_300K_alternatives"]["sic_phonon_polariton_30nm_300K"]
    assert len(sic) == 4
    for pt in sic:
        assert pt["passive_R0_possible"] is True
        assert pt["power_R_residual"] < 1.0e-24
        assert pt["strictly_stable"] is True


def test_22_ln2_77k_ybco_gap_and_nfrht():
    d = load_data()
    ln2 = d["nitrogen_engineering_analysis"]["ln2_77K_stage"]
    assert 6.0 < ln2["YBCO_f_gap_77K_THz"] < 7.0
    assert ln2["Wien_wave_peak_77K_THz"] > ln2["YBCO_f_gap_77K_THz"]
    assert ln2["Wien_freq_peak_77K_THz"] < ln2["YBCO_f_gap_77K_THz"]
    assert 200.0 < ln2["au_au_30nm_nfrht_77K_to_76K_W_m2_K"] < 350.0
    for ev in ln2["ybco_evaluations"]:
        assert ev["power_R_residual"] < 1.0e-24


def test_23_dry_n2_300k_ballistic_conductance_and_optical_invariance():
    d = load_data()
    n2 = d["nitrogen_engineering_analysis"]["dry_N2_purge_300K_1atm"]
    assert n2["knudsen_number_30nm"] > 2.0
    assert n2["relative_Y_in_shift_at_9p66um"] < 1.0e-5
    assert n2["ballistic_conductance_alpha_0p8_W_m2_K"] > 50000.0
    assert n2["ratio_ballistic_to_300K_nfrht_alpha0p8"] > 100.0
    assert n2["cavities_require_high_vacuum"] is True


def test_24_ranking_winner_is_nbtin():
    d = load_data()
    ranking = d["fix3_engineering_ranking"]
    assert ranking[0]["rank"] == 1
    assert "NbTiN" in ranking[0]["name"]


def test_25_omega_clean_python_zero_comments_docstrings_dollars():
    for path in (SOLVER_PATH, TEST_PATH):
        with open(path, "r", encoding="utf-8") as fh:
            src = fh.read()
        assert chr(36) not in src
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            assert tok.type != tokenize.COMMENT
        tree = ast.parse(src)
        assert ast.get_docstring(tree) is None
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                assert ast.get_docstring(node) is None


def test_26_strict_separation_no_forbidden_terms():
    forbidden = ("quant" + "um 9", "quant" + "um9", "q" + "9", "six-" + "ring", "six " + "ring", "mora" + "dib")
    report_path = os.path.join(BASE_DIR, "GATE07_PHASE4_R0_FIXES_REPORT.md")
    readme_path = os.path.join(BASE_DIR, "README.md")
    for path in (SOLVER_PATH, TEST_PATH, JSON_PATH, CSV_PATH, report_path, readme_path):
        with open(path, "r", encoding="utf-8") as fh:
            txt = fh.read().lower()
        for word in forbidden:
            assert word not in txt


def test_27_markdown_deliverables_credit_and_presence():
    report_path = os.path.join(BASE_DIR, "GATE07_PHASE4_R0_FIXES_REPORT.md")
    readme_path = os.path.join(BASE_DIR, "README.md")
    for path in (report_path, readme_path):
        assert os.path.isfile(path)
        with open(path, "r", encoding="utf-8") as fh:
            txt = fh.read()
        assert CREDIT in txt


def run_all():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED")


if __name__ == "__main__":
    run_all()
