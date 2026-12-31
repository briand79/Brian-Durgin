import ast
import io
import re
import subprocess
import sys
import tempfile
import tokenize
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
GATEWAY = REPO / "sol-lattice" / "galactus255-eth-udp-gateway-2026-12-30"
SELFCI = REPO / "sol-lattice" / "galactus255-selfcontained-ci-2026-12-30"
CHIP = REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "q9" / "code" / "chip_complete_2026-12-19"
BUILD = Path(tempfile.mkdtemp(prefix="per-block-fuzz-"))
SEEDS = (20261231, 777001, 424242)
LMS_SEEDS = (20261231,)
COUNTS = {}


def run_cmd(args, cwd=None, timeout=3600):
    proc = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return proc.stdout + proc.stderr


def compile_bench(name, sources, include=None):
    out = BUILD / name
    args = ["iverilog", "-g2005", "-o", str(out)]
    if include is not None:
        args += ["-I", str(include)]
    args += [str(item) for item in sources]
    run_cmd(args)
    assert out.is_file()
    return out


def parse_result(text, bench):
    total_checks = 0
    total_fails = 0
    found = 0
    for line in text.splitlines():
        if line.startswith("RESULT " + bench):
            found += 1
            total_checks += int(re.search(r"checks=(\d+)", line).group(1))
            total_fails += int(re.search(r"fails=(\d+)", line).group(1))
    return found, total_checks, total_fails


def test_omega_clean_python():
    for path in sorted(HERE.glob("*.py")):
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        docs = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if ast.get_docstring(node, clean=False) is not None:
                    docs += 1
        comments = sum(1 for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type == tokenize.COMMENT)
        assert src.count(chr(35)) == 0
        assert comments == 0
        assert docs == 0
        assert src.count(chr(36)) == 0
        assert ("pri" + "nt(") not in src


def test_existing_benches_still_pass():
    fsm = compile_bench("tb_fsm.vvp", [CHIP / "tb" / "tb_q9_control_fsm.v", CHIP / "rtl" / "q9_control_fsm.v"])
    out = run_cmd(["vvp", str(fsm)], timeout=300)
    assert "Q9_CONTROL_FSM_PASS" in out
    COUNTS["existing_fsm"] = 1
    seq = compile_bench("tb_seq.vvp", [SELFCI / "tb" / "tb_qubit_pulse_sequencer.v", GATEWAY / "rtl_support" / "qubit_pulse_sequencer.v"], include=SELFCI / "tb")
    out = run_cmd(["vvp", str(seq)], timeout=600)
    match = re.search(r"RESULT tb_qubit_pulse_sequencer pass=(\d+) fail=(\d+)", out)
    assert match is not None
    assert int(match.group(2)) == 0
    COUNTS["existing_sequencer_pass"] = int(match.group(1))
    lms = compile_bench("tb_lms.vvp", [SELFCI / "tb" / "tb_lms_verify.v", GATEWAY / "rtl_support" / "lms_verify.v", GATEWAY / "rtl_support" / "sha256_stream.v", GATEWAY / "rtl_support" / "sha256_core.v"], include=SELFCI / "tb")
    out = run_cmd(["vvp", str(lms)], cwd=SELFCI, timeout=3600)
    match = re.search(r"RESULT tb_lms_verify pass=(\d+) fail=(\d+)", out)
    assert match is not None
    assert int(match.group(2)) == 0
    COUNTS["existing_lms_pass"] = int(match.group(1))


def test_q9_control_fsm_fuzz():
    bench = compile_bench("fsm_fuzz.vvp", [HERE / "tb_q9_control_fsm_fuzz.v", CHIP / "rtl" / "q9_control_fsm.v"])
    total = 0
    for seed in SEEDS:
        out = run_cmd(["vvp", str(bench), "+seed=" + str(seed), "+cycles=20000"], timeout=600)
        found, checks, fails = parse_result(out, "tb_q9_control_fsm_fuzz")
        assert found == 1
        assert fails == 0
        assert "FAIL" not in out
        total += checks
    COUNTS["fsm_fuzz"] = total
    assert total > 300000


def test_qubit_pulse_sequencer_fuzz():
    bench = compile_bench("seq_fuzz.vvp", [HERE / "tb_qubit_pulse_sequencer_fuzz.v", GATEWAY / "rtl_support" / "qubit_pulse_sequencer.v"])
    total = 0
    for seed in SEEDS:
        out = run_cmd(["vvp", str(bench), "+seed=" + str(seed), "+nprog=60"], timeout=1200)
        found, checks, fails = parse_result(out, "tb_qubit_pulse_sequencer_fuzz")
        assert found == 1
        assert fails == 0
        assert "FAIL" not in out
        assert int(re.search(r"unk=(\d+)", out).group(1)) > 0
        assert int(re.search(r"undecl=(\d+)", out).group(1)) > 0
        total += checks
    COUNTS["sequencer_fuzz"] = total
    assert total > 10000


def test_lms_verify_fuzz():
    bench = compile_bench("lms_fuzz.vvp", [HERE / "tb_lms_verify_fuzz.v", GATEWAY / "rtl_support" / "lms_verify.v", GATEWAY / "rtl_support" / "sha256_stream.v", GATEWAY / "rtl_support" / "sha256_core.v"])
    vec = SELFCI / "tb" / "vec" / "lms_00.hex"
    total = 0
    for seed in LMS_SEEDS:
        out = run_cmd(["vvp", str(bench), "+seed=" + str(seed), "+vec=" + str(vec)], timeout=3600)
        found, checks, fails = parse_result(out, "tb_lms_verify_fuzz")
        assert found == 1
        assert fails == 0
        assert "FAIL" not in out
        assert int(re.search(r"valid=(\d+)", out).group(1)) == 1
        assert int(re.search(r"rejected=(\d+)", out).group(1)) >= 19
        assert int(re.search(r"hangs=(\d+)", out).group(1)) == 0
        total += checks
    COUNTS["lms_fuzz"] = total
    assert total > 1000


def test_counts_recorded():
    assert COUNTS.get("fsm_fuzz", 0) > 300000
    assert COUNTS.get("sequencer_fuzz", 0) > 10000
    assert COUNTS.get("lms_fuzz", 0) > 1000
    assert COUNTS.get("existing_sequencer_pass", 0) > 0
    assert COUNTS.get("existing_lms_pass", 0) > 0
    sys.stdout.write("PER_BLOCK_FUZZ_COUNTS " + repr(sorted(COUNTS.items())) + chr(10))
