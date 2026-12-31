import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
Q9_DIR = REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "q9" / "code"
CHIP_DIR = Q9_DIR / "chip_complete_2026-12-19"
DECODER = HERE / "rtl" / "q9_qec_decoder.v"
STAGE = HERE / "rtl" / "q9_qec_correct_stage.v"
TB_DECODER = HERE / "tb" / "tb_q9_qec_decoder.v"
TB_INTEGRATION = HERE / "tb" / "tb_q9_qec_fsm_integration.v"
FSM_RTL = CHIP_DIR / "rtl" / "q9_control_fsm.v"
FSM_TB = CHIP_DIR / "tb" / "tb_q9_control_fsm.v"
BRIDGE_RTL = Q9_DIR / "rtl" / "u9_bridge.v"
BRIDGE_TB = Q9_DIR / "tb" / "tb_u9_bridge.v"
STATUS_TO_CODE = {"none": 0, "unit0": 1, "unit1": 2, "unit2": 3, "uncorrectable": 4}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


chip = load_module("chip_complete_record", CHIP_DIR / "chip_complete.py")


def run_bench(build_dir, out_name, sources):
    out_path = Path(build_dir) / out_name
    compile_cmd = ["iverilog", "-g2005", "-o", str(out_path)] + [str(s) for s in sources]
    compiled = subprocess.run(compile_cmd, capture_output=True, text=True)
    assert compiled.returncode == 0, compiled.stderr
    run = subprocess.run(["vvp", str(out_path)], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    return run.stdout


def decoder_vectors(build_dir):
    text = run_bench(build_dir, "tb_decoder.vvp", [TB_DECODER, DECODER])
    vectors = {}
    for line in text.splitlines():
        parts = line.split()
        if parts and parts[0] == "VEC":
            nums = [int(p) for p in parts[1:]]
            vectors[tuple(nums[0:3])] = nums[3:]
    return text, vectors


def test_decoder_tb_directed_checks_and_fault_counts():
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        text, vectors = decoder_vectors(build_dir)
    assert "TB_Q9_QEC_DECODER_PASS checks=451 errors=0" in text
    assert "DOUBLE total=1728 detected=1512 aliased=216 returned=0" in text
    assert "TRIPLE total=4608 detected=3024 aliased=1584 returned=0" in text
    assert len(vectors) == 729


def test_rtl_matches_python_decoder_on_all_triples():
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        text, vectors = decoder_vectors(build_dir)
    agreements = 0
    for triple, rtl in vectors.items():
        expected_syndrome = chip.syndrome(triple)
        expected_corrected, expected_status = chip.correct_single_shift(triple)
        expected = [expected_syndrome[0], expected_syndrome[1],
                    STATUS_TO_CODE[expected_status],
                    expected_corrected[0], expected_corrected[1],
                    expected_corrected[2], expected_corrected[0]]
        if rtl == expected:
            agreements += 1
    assert agreements == 729


def test_rtl_matches_python_on_injected_fault_sets():
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        text, vectors = decoder_vectors(build_dir)
    clean_agreements = 0
    for value in range(9):
        triple = (value, value, value)
        corrected, status = chip.correct_single_shift(triple)
        rtl = vectors[triple]
        if status == "none" and tuple(rtl[3:6]) == corrected and rtl[2] == 0:
            clean_agreements += 1
    assert clean_agreements == 9
    single_agreements = 0
    single_total = 0
    for value in range(9):
        for unit in range(3):
            for shift in range(1, 9):
                faulty = list((value, value, value))
                faulty[unit] = (faulty[unit] + shift) % 9
                faulty = tuple(faulty)
                corrected, status = chip.correct_single_shift(faulty)
                rtl = vectors[faulty]
                single_total += 1
                if tuple(rtl[3:6]) == corrected and rtl[2] == STATUS_TO_CODE[status]:
                    single_agreements += 1
    assert single_total == 216
    assert single_agreements == 216


def test_fsm_integration_tb_passes():
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        text = run_bench(build_dir, "tb_integration.vvp",
                         [TB_INTEGRATION, FSM_RTL, STAGE, DECODER])
    assert "TB_Q9_QEC_FSM_INTEGRATION_PASS" in text


def test_existing_q9_rtl_testbenches_still_pass():
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        fsm_text = run_bench(build_dir, "tb_fsm_existing.vvp", [FSM_TB, FSM_RTL])
        bridge_text = run_bench(build_dir, "tb_bridge_existing.vvp", [BRIDGE_TB, BRIDGE_RTL])
    assert "Q9_CONTROL_FSM_PASS" in fsm_text
    assert "PASS tb_u9_bridge" in bridge_text


def test_python_and_existing_rtl_sources_unmodified():
    result = subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain", "--",
         "sol-lattice/sol_ai_lattice-2026-12-20/q9"],
        capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == ""
