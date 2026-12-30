import json
from pathlib import Path

import pytest

import galactus255_cosim_soak_v2_p1 as soak

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "cosim_soak_v2_p1_results_2026-12-30.json"


@pytest.fixture(scope="session")
def results():
    assert soak.main() == 0
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def phase_checks(results, phase):
    return [c for c in results["checks"] if c["phase"] == phase]


def test_phase_a_cold_boot_reset_release_pll_lock(results):
    checks = phase_checks(results, "a")
    assert len(checks) >= 6
    assert all(c["pass"] for c in checks)


def test_phase_b_randomized_register_soak(results):
    checks = phase_checks(results, "b")
    assert len(checks) == 3
    assert all(c["pass"] for c in checks)
    assert results["phases"]["b"]["writes"] >= 100
    assert results["phases"]["b"]["readback_matches"] == results["phases"]["b"]["writes"]


def test_phase_c_token_insertion_and_spi_authentication(results):
    checks = phase_checks(results, "c")
    assert len(checks) >= 6
    assert all(c["pass"] for c in checks)
    assert results["phases"]["c"]["auth_result"] == "0"


def test_phase_d_datagrams_and_eight_laws(results):
    checks = phase_checks(results, "d")
    assert len(checks) >= 12
    assert all(c["pass"] for c in checks)
    dg = results["phases"]["d"]["datagrams"]
    assert dg["accepted"]["code"] == 0
    assert dg["sol0_source"]["code"] == 0x15
    assert dg["sol0_destination"]["code"] == 0x16
    assert results["phases"]["d"]["node_after_act256"] == 250


def test_phase_e_fault_injection_and_reset_recovery(results):
    checks = phase_checks(results, "e")
    assert len(checks) >= 12
    assert all(c["pass"] for c in checks)


def test_all_checks_pass_and_live_counts(results):
    assert results["checks_failed"] == 0
    assert results["checks_passed"] == results["checks_total"]
    assert results["rtl_core_cycles"] > 0
    assert results["uart_transactions"] >= 200
    assert results["uart_tx_bytes_from_board"] > 0


def test_omega_clean_python():
    report = soak.omega_report([HERE / "galactus255_cosim_soak_v2_p1.py", HERE / "test_galactus255_cosim_soak_v2_p1.py"])
    for name, counts in report.items():
        assert counts["hash_chars"] == 0, name
        assert counts["comment_tokens"] == 0, name
        assert counts["docstrings"] == 0, name
        assert counts["dollar_chars"] == 0, name


def test_credit_line_and_no_obsolete_names():
    text = (HERE / "README.md").read_text(encoding="utf-8")
    assert "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok." in text
    for path in HERE.glob("*"):
        if path.is_file() and path.suffix in (".md", ".py", ".v", ".txt", ".json"):
            body = path.read_text(encoding="utf-8", errors="ignore")
            for banned in ("Morad" + "ib", "Quantum" + " 9", "six" + "-ring"):
                assert banned not in body, path.name


def test_phase_f_p1_timeout_hot_pull_node255_plant_all_stop(results):
    checks = phase_checks(results, "f")
    assert len(checks) >= 12
    assert all(c["pass"] for c in checks)
    names = " | ".join(c["name"] for c in checks)
    for key in ("timeout", "hot-pull", "Node 255", "plant", "All-Stop"):
        assert key in names
