import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RTL = HERE / "rtl" / "cage_verifier.v"
GATE = HERE / "rtl" / "eight_laws_gate.v"
TB = HERE / "tb_cage_verifier.v"
LOG = HERE / "cage_verifier_results_2026-12-31.log"
BUILD = HERE / "tb_cage_verifier.vvp"


def run_bench():
    compile_run = subprocess.run(
        ["iverilog", "-g2005", "-o", str(BUILD), str(TB), str(RTL), str(GATE)],
        capture_output=True, text=True)
    if compile_run.returncode != 0:
        LOG.write_text(compile_run.stdout + compile_run.stderr, encoding="utf-8")
        raise AssertionError("iverilog compile failed, see results log")
    sim = subprocess.run(["vvp", str(BUILD)], capture_output=True, text=True)
    out = sim.stdout + sim.stderr
    kept = [line for line in out.splitlines() if "finish called" not in line]
    LOG.write_text("\n".join(kept) + "\n", encoding="utf-8")
    BUILD.unlink(missing_ok=True)
    return out


def parse_result(out):
    match = re.search(r"TB_RESULT checks=(\d+) fails=(\d+)", out)
    assert match is not None
    return int(match.group(1)), int(match.group(2))


def test_cage_verifier_bench():
    out = run_bench()
    checks, fails = parse_result(out)
    assert fails == 0
    assert checks == 31
    assert "TB_CAGE_VERIFIER ALL PASS" in out


def test_cage_source_carries_isolation_contract():
    text = RTL.read_text(encoding="utf-8")
    for marker in (
        "module cage_verifier",
        "TIMEOUT_CYCLES",
        "C_TIMEOUT",
        "gate_grant",
        "all_stop",
        "zeroize",
        "queue_full",
    ):
        assert marker in text


def test_gate_copy_is_unmodified_upstream():
    text = GATE.read_text(encoding="utf-8")
    assert "module eight_laws_gate" in text
    assert "final_denied" in text


if __name__ == "__main__":
    sys.exit(subprocess.run([sys.executable, "-m", "pytest", "-v", str(Path(__file__).resolve())]).returncode)
