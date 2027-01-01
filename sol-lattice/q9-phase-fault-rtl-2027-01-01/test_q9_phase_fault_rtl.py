import importlib.util
import itertools
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
Q9_DIR = REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "q9" / "code"
PHASE_DIR = Q9_DIR / "q9_phase_fault_correction_2026-12-19"
CHIP_DIR = Q9_DIR / "chip_complete_2026-12-19"
SYNDROME = HERE / "rtl" / "q9_phase_syndrome.v"
CORRECTOR = HERE / "rtl" / "q9_phase_corrector.v"
ENCODER = HERE / "rtl" / "q9_phase_encode.v"
STAGE = HERE / "rtl" / "q9_phase_correct_stage.v"
TB_CORRECTOR = HERE / "tb" / "tb_q9_phase_corrector.v"
TB_COSIM = HERE / "tb" / "tb_q9_phase_cosim.v"
TB_STAGE = HERE / "tb" / "tb_q9_phase_correct_stage.v"
FSM_RTL = CHIP_DIR / "rtl" / "q9_control_fsm.v"
FSM_TB = CHIP_DIR / "tb" / "tb_q9_control_fsm.v"
BRIDGE_RTL = Q9_DIR / "rtl" / "u9_bridge.v"
BRIDGE_TB = Q9_DIR / "tb" / "tb_u9_bridge.v"
STATUS_TO_CODE = {"CLEAN": 0, "CORRECTED_SINGLE": 1, "DETECTED_UNCORRECTABLE": 2}
REFERENCE_DATA = (0, 1, 2, 3)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


model = load_module("q9_phase_fault_record", PHASE_DIR / "q9_phase_fault.py")


def run_bench(build_dir, out_name, sources, cwd=None):
    out_path = Path(build_dir) / out_name
    compile_cmd = ["iverilog", "-g2005", "-o", str(out_path)] + [str(s) for s in sources]
    compiled = subprocess.run(compile_cmd, capture_output=True, text=True)
    assert compiled.returncode == 0, compiled.stderr
    run = subprocess.run(["vvp", str(out_path)], capture_output=True, text=True,
                         cwd=cwd or build_dir)
    assert run.returncode == 0, run.stderr
    return run.stdout


def expected_outputs(word):
    row_sums, col_sums = model.syndrome(word)
    corrected, status = model.correct_shift(word)
    position = 0
    correction = 0
    if status == "CORRECTED_SINGLE":
        for i in range(9):
            if corrected[i] != word[i]:
                position = i
                correction = (corrected[i] - word[i]) % 9
    return [row_sums[0], row_sums[1], row_sums[2],
            col_sums[0], col_sums[1], col_sums[2],
            STATUS_TO_CODE[status]] + list(corrected) + [position, correction]


def classify(codeword, faulty):
    corrected, status = model.correct_shift(faulty)
    if status == "DETECTED_UNCORRECTABLE":
        return "detected"
    if status == "CLEAN":
        return "clean"
    return "returned" if corrected == codeword else "miscorrected"


def fault_counts(codeword, arity):
    counts = {"total": 0, "detected": 0, "miscorrected": 0,
              "returned": 0, "clean": 0}
    for positions in itertools.combinations(range(9), arity):
        for exponents in itertools.product(range(1, 9), repeat=arity):
            word = list(codeword)
            for position, exponent in zip(positions, exponents):
                word[position] = (word[position] + exponent) % 9
            counts["total"] += 1
            counts[classify(codeword, tuple(word))] += 1
    return counts


_CORRECTOR_RUN = None


def corrector_run():
    global _CORRECTOR_RUN
    if _CORRECTOR_RUN is not None:
        return _CORRECTOR_RUN
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        text = run_bench(build_dir, "tb_corrector.vvp",
                         [TB_CORRECTOR, CORRECTOR, SYNDROME, ENCODER])
    enc = {}
    vec = {}
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "ENC":
            nums = [int(p) for p in parts[1:]]
            enc[tuple(nums[0:4])] = tuple(nums[4:13])
        elif parts[0] == "VEC":
            nums = [int(p) for p in parts[1:]]
            vec[tuple(nums[0:9])] = nums[9:]
    _CORRECTOR_RUN = (text, enc, vec)
    return _CORRECTOR_RUN


def run_cosim(words):
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        vector_path = Path(build_dir) / "vectors.txt"
        vector_path.write_text(
            "".join(" ".join(str(v) for v in word) + "\n" for word in words))
        text = run_bench(build_dir, "tb_cosim.vvp",
                         [TB_COSIM, CORRECTOR, SYNDROME], cwd=build_dir)
    outputs = []
    for line in text.splitlines():
        parts = line.split()
        if parts and parts[0] == "VEC":
            nums = [int(p) for p in parts[1:]]
            outputs.append((tuple(nums[0:9]), nums[9:]))
    assert f"COSIM_DONE count={len(words)}" in text
    assert len(outputs) == len(words)
    return outputs


def shifted(codeword, faults):
    word = list(codeword)
    for position, exponent in faults:
        word[position] = (word[position] + exponent) % 9
    return tuple(word)


def test_corrector_tb_directed_checks_and_exhaustive_counts():
    text, enc, vec = corrector_run()
    assert "TB_Q9_PHASE_CORRECTOR_PASS" in text
    assert "SINGLE total=472392 corrected=472392 errors=0" in text
    reference = model.encode(REFERENCE_DATA)
    doubles = fault_counts(reference, 2)
    assert doubles["total"] == 2304
    assert ("DOUBLE total=2304 detected={detected} miscorrected={miscorrected} "
            "returned={returned} clean={clean}").format(**doubles) in text
    triples = fault_counts(reference, 3)
    assert triples["total"] == 43008
    assert ("TRIPLE total=43008 detected={detected} miscorrected={miscorrected} "
            "returned={returned} clean={clean}").format(**triples) in text


def test_encoder_matches_python_on_all_data_words():
    text, enc, vec = corrector_run()
    assert len(enc) == 6561
    agreements = 0
    for data in itertools.product(range(9), repeat=4):
        if enc[data] == model.encode(data):
            agreements += 1
    assert agreements == 6561


def test_rtl_matches_python_on_all_clean_codewords():
    text, enc, vec = corrector_run()
    assert len(vec) == 6561
    agreements = 0
    for word, rtl in vec.items():
        if rtl == expected_outputs(word):
            agreements += 1
    assert agreements == 6561


def test_rtl_matches_python_dual_syndrome_table():
    table = model.dual_syndrome_table()
    assert len(table) == 72
    reference = model.encode(REFERENCE_DATA)
    words = []
    for position in range(9):
        for exponent in range(1, 9):
            words.append(shifted(reference, [(position, exponent)]))
    outputs = run_cosim(words)
    agreements = 0
    for word, rtl in outputs:
        expected_position, expected_correction = table[model.syndrome(word)]
        if rtl == expected_outputs(word) and rtl[16] == expected_position \
                and rtl[17] == expected_correction:
            agreements += 1
    assert agreements == 72


def test_rtl_matches_python_on_double_fault_audit_set():
    rng = random.Random(20261219)
    words = []
    for _ in range(16):
        data = tuple(rng.randrange(9) for _ in range(4))
        codeword = model.encode(data)
        for pair in itertools.combinations(range(9), 2):
            for exponents in itertools.product(range(1, 9), repeat=2):
                words.append(shifted(codeword, list(zip(pair, exponents))))
    assert len(words) == 36864
    outputs = run_cosim(words)
    agreements = 0
    detected = 0
    for word, rtl in outputs:
        if rtl == expected_outputs(word):
            agreements += 1
        if rtl[6] == STATUS_TO_CODE["DETECTED_UNCORRECTABLE"]:
            detected += 1
    assert agreements == 36864
    assert detected == 36864


def test_rtl_matches_python_on_triple_fault_reference_set():
    reference = model.encode(REFERENCE_DATA)
    words = []
    for triple in itertools.combinations(range(9), 3):
        for exponents in itertools.product(range(1, 9), repeat=3):
            words.append(shifted(reference, list(zip(triple, exponents))))
    assert len(words) == 43008
    outputs = run_cosim(words)
    agreements = sum(1 for word, rtl in outputs
                     if rtl == expected_outputs(word))
    assert agreements == 43008


def test_rtl_matches_python_on_sampled_singles_and_random_words():
    rng = random.Random(20270101)
    words = []
    for _ in range(64):
        data = tuple(rng.randrange(9) for _ in range(4))
        codeword = model.encode(data)
        for position in range(9):
            for exponent in range(1, 9):
                words.append(shifted(codeword, [(position, exponent)]))
    assert len(words) == 4608
    rng = random.Random(20270102)
    words += [tuple(rng.randrange(9) for _ in range(9))
              for _ in range(20000)]
    outputs = run_cosim(words)
    agreements = sum(1 for word, rtl in outputs
                     if rtl == expected_outputs(word))
    assert agreements == len(words)


def test_correct_stage_tb_passes():
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        text = run_bench(build_dir, "tb_stage.vvp",
                         [TB_STAGE, STAGE, CORRECTOR, SYNDROME])
    assert "TB_Q9_PHASE_CORRECT_STAGE_PASS" in text


def test_existing_q9_rtl_testbenches_still_pass():
    with tempfile.TemporaryDirectory(dir=HERE) as build_dir:
        fsm_text = run_bench(build_dir, "tb_fsm_existing.vvp", [FSM_TB, FSM_RTL])
        bridge_text = run_bench(build_dir, "tb_bridge_existing.vvp",
                                [BRIDGE_TB, BRIDGE_RTL])
    assert "Q9_CONTROL_FSM_PASS" in fsm_text
    assert "PASS tb_u9_bridge" in bridge_text


def test_python_and_existing_rtl_sources_unmodified():
    result = subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain", "--",
         "sol-lattice/sol_ai_lattice-2026-12-20/q9"],
        capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == ""
