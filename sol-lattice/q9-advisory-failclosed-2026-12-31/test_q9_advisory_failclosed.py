import ast
import io
import subprocess
import tempfile
import tokenize
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
Q9 = ROOT / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "q9" / "code"
LOG_PATH = HERE / "RESULTS.log"
NEW_LABELS = [
    "clean_proceed",
    "clean_out_valid",
    "clean_data_matches",
    "clean_no_drop",
    "error_proceed_without_advisory",
    "error_input_dropped",
    "error_drop_flag",
    "error_reason_code",
    "timeout_proceed_without_advisory",
    "timeout_input_dropped",
    "timeout_drop_flag",
    "timeout_reason_code",
    "malformed_proceed_without_advisory",
    "malformed_input_dropped",
    "malformed_drop_flag",
    "malformed_reason_code",
    "error_precedence_proceed",
    "error_precedence_over_malformed",
    "recovery_proceed",
    "recovery_clean_passes_after_drops",
    "recovery_data_matches",
    "downstream_proceeded_all_six_decisions",
    "downstream_with_advisory_twice",
    "downstream_without_advisory_four_drops",
]


def run_sim(workdir, name, sources):
    out = Path(workdir) / (name + ".vvp")
    cmd = ["iverilog", "-g2012", "-o", str(out)]
    cmd.extend(str(item) for item in sources)
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    proc = subprocess.run(["vvp", str(out)], capture_output=True, text=True, timeout=600)
    return proc.stdout


def omega_counts(path):
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    docs = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node, clean=False) is not None:
                docs += 1
    comments = sum(1 for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type == tokenize.COMMENT)
    return {"hash_chars": src.count(chr(35)), "comment_tokens": comments, "docstrings": docs, "dollar_chars": src.count(chr(36))}


@pytest.fixture(scope="session")
def sims():
    with tempfile.TemporaryDirectory(dir=str(HERE)) as workdir:
        new_out = run_sim(workdir, "tb_q9_advisory_failclosed", [HERE / "rtl" / "q9_advisory_failclosed.v", HERE / "tb" / "tb_q9_advisory_failclosed.v"])
        fsm_out = run_sim(workdir, "tb_q9_control_fsm", [Q9 / "chip_complete_2026-12-19" / "rtl" / "q9_control_fsm.v", Q9 / "chip_complete_2026-12-19" / "tb" / "tb_q9_control_fsm.v"])
        u9_out = run_sim(workdir, "tb_u9_bridge", [Q9 / "rtl" / "u9_bridge.v", Q9 / "tb" / "tb_u9_bridge.v"])
    lines = [
        "Q9 advisory fail-closed RTL wrapper, REQ-Q9-005, 2026-12-31",
        "new_tb_marker: " + ("Q9_ADVISORY_FAILCLOSED_PASS" if "Q9_ADVISORY_FAILCLOSED_PASS" in new_out else "MISSING"),
        "new_tb_checks_passed: " + str(new_out.count("CHECK_PASS")),
        "existing_fsm_marker: " + ("Q9_CONTROL_FSM_PASS" if "Q9_CONTROL_FSM_PASS" in fsm_out else "MISSING"),
        "existing_u9_marker: " + ("PASS tb_u9_bridge" if "PASS tb_u9_bridge" in u9_out else "MISSING"),
    ]
    LOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"new": new_out, "fsm": fsm_out, "u9": u9_out}


def test_clean_advisory_passes(sims):
    for label in NEW_LABELS[0:4]:
        assert ("CHECK_PASS " + label) in sims["new"]


def test_error_flag_drops_input_and_downstream_proceeds(sims):
    for label in NEW_LABELS[4:8]:
        assert ("CHECK_PASS " + label) in sims["new"]


def test_timeout_drops_input_and_downstream_proceeds(sims):
    for label in NEW_LABELS[8:12]:
        assert ("CHECK_PASS " + label) in sims["new"]


def test_malformed_drops_input_and_downstream_proceeds(sims):
    for label in NEW_LABELS[12:16]:
        assert ("CHECK_PASS " + label) in sims["new"]


def test_error_precedence_and_recovery(sims):
    for label in NEW_LABELS[16:21]:
        assert ("CHECK_PASS " + label) in sims["new"]


def test_downstream_proceeds_in_every_case(sims):
    for label in NEW_LABELS[21:24]:
        assert ("CHECK_PASS " + label) in sims["new"]
    assert "Q9_ADVISORY_FAILCLOSED_PASS" in sims["new"]
    assert "CHECKS 24 FAILURES 0" in sims["new"]


def test_existing_q9_control_fsm_still_passes(sims):
    assert "Q9_CONTROL_FSM_PASS" in sims["fsm"]


def test_existing_u9_bridge_still_passes(sims):
    assert "PASS tb_u9_bridge" in sims["u9"]


def test_omega_clean_python():
    counts = omega_counts(Path(__file__).resolve())
    assert counts["hash_chars"] == 0
    assert counts["comment_tokens"] == 0
    assert counts["docstrings"] == 0
    assert counts["dollar_chars"] == 0
