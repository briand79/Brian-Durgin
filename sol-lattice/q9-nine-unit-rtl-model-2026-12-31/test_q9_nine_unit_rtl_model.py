import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
Q9_DIR = REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "q9" / "code"
CHIP_DIR = Q9_DIR / "chip_complete_2026-12-19"
RTL_FILES = [
    HERE / "rtl" / "q9_coin_vec.v",
    HERE / "rtl" / "q9_sum_gate.v",
    HERE / "rtl" / "q9_readout_sampler.v",
    HERE / "rtl" / "q9_nine_unit_top.v",
]
SCALE = 2 ** 24
PROB_SCALE = 2 ** 30
AMP_TOL = 2e-6
PROB_TOL = 2e-6
UINT32 = 2 ** 32


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


units_mod = load_module("q9_nine_units_model", Q9_DIR / "quantum_nine_nine_units.py")
prime_mod = load_module("q9_prime_model", Q9_DIR / "quantum_nine_prime.py")
chip_mod = load_module("q9_chip_model", CHIP_DIR / "chip_complete.py")


def encode(value):
    raw = int(round(float(value) * SCALE))
    return max(-(2 ** 31), min(2 ** 31 - 1, raw))


def write_mem(path, words):
    lines = []
    for word in words:
        lines.append(format(int(word) & 0xFFFFFFFF, "08x"))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_bench(tmp_path, bench_name, bench_file, extra_rtl):
    iverilog = shutil.which("iverilog")
    vvp = shutil.which("vvp")
    if iverilog is None or vvp is None:
        pytest.fail("iverilog and vvp are required for the Q9 RTL benches")
    out = tmp_path / bench_name
    cmd = [iverilog, "-g2005", "-o", str(out), str(bench_file)] + [str(p) for p in extra_rtl]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    assert proc.returncode == 0, proc.stderr
    return vvp, out


def run_bench(vvp, out, cwd, plusargs):
    proc = subprocess.run([vvp, str(out)] + plusargs, capture_output=True, text=True, timeout=600, cwd=str(cwd))
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def parse_result(stdout, tag):
    match = re.search(tag + r" RESULT checks=(\d+) passed=(\d+) failed=(\d+)", stdout)
    assert match is not None, stdout
    assert tag + " PASS" in stdout
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def test_python_models_of_record_sanity():
    coin = units_mod.coin_c9()
    ident = np.eye(9)
    assert np.max(np.abs(coin.conj().T @ coin - ident)) < 1e-12
    gate = chip_mod.sum_gate()
    assert gate.shape == (81, 81)
    assert np.max(np.abs(gate.conj().T @ gate - np.eye(81))) < 1e-12
    matrix = chip_mod.readout_confusion()
    assert np.max(np.abs(np.sum(matrix, axis=0) - 1.0)) < 1e-12
    assert chip_mod.assignment_fidelity(matrix) > 0.90
    rng = np.random.default_rng(4242)
    for _ in range(25):
        vec = rng.normal(size=9)
        via_prime = np.array(prime_mod.h9(list(vec)))
        via_coin = units_mod.coin_c9() @ vec
        assert np.max(np.abs(via_prime - via_coin)) < 1e-12
    assert units_mod.basis_outcome_count() == 387420489


def test_rtl_self_checking_benches(tmp_path):
    vvp, out = build_bench(tmp_path, "tb_units.vvp", HERE / "tb" / "tb_q9_units.v", RTL_FILES[:3])
    stdout = run_bench(vvp, out, tmp_path, [])
    checks, passed, failed = parse_result(stdout, "TB_Q9_UNITS")
    assert checks == 132 and passed == 132 and failed == 0
    vvp, out = build_bench(tmp_path, "tb_top.vvp", HERE / "tb" / "tb_q9_top.v", [RTL_FILES[0], RTL_FILES[1], RTL_FILES[3]])
    stdout = run_bench(vvp, out, tmp_path, [])
    checks, passed, failed = parse_result(stdout, "TB_Q9_TOP")
    assert checks == 174 and passed == 174 and failed == 0


def coin_cases():
    cases = []
    for index in range(9):
        cases.append(units_mod.basis_state(index))
    cases.append(np.ones(9, dtype=np.complex128) / 3.0)
    rng = np.random.default_rng(20261231)
    for _ in range(18):
        cases.append(units_mod.random_unit_state(rng))
    return cases


def run_coin_crosscheck(tmp_path):
    cases = coin_cases()
    re_words = []
    im_words = []
    for state in cases:
        for value in state:
            re_words.append(encode(value.real))
            im_words.append(encode(value.imag))
    write_mem(tmp_path / "coin_in_re.mem", re_words)
    write_mem(tmp_path / "coin_in_im.mem", im_words)
    vvp, out = build_bench(tmp_path, "tb_x.vvp", HERE / "tb" / "tb_q9_crosscheck.v", RTL_FILES)
    stdout = run_bench(vvp, out, tmp_path, ["+MODE=1", "+N=" + str(len(cases))])
    got = {}
    for line in stdout.splitlines():
        parts = line.split()
        if len(parts) == 6 and parts[0] == "COIN":
            got[(int(parts[1]), int(parts[2]))] = (int(parts[3]), int(parts[4]), int(parts[5]))
    assert len(got) == len(cases) * 9
    amp_agree = 0
    amp_total = 0
    prob_agree = 0
    prob_total = 0
    for idx, state in enumerate(cases):
        expected = units_mod.apply_coin_unit(state)
        probs = units_mod.measurement_probabilities(expected)
        for j in range(9):
            raw_re, raw_im, raw_prob = got[(idx, j)]
            amp_total += 2
            if abs(raw_re / SCALE - float(expected[j].real)) <= AMP_TOL:
                amp_agree += 1
            if abs(raw_im / SCALE - float(expected[j].imag)) <= AMP_TOL:
                amp_agree += 1
            prob_total += 1
            if abs(raw_prob / PROB_SCALE - float(probs[j])) <= PROB_TOL:
                prob_agree += 1
    return amp_agree, amp_total, prob_agree, prob_total


def test_crosscheck_coin_and_probabilities(tmp_path):
    amp_agree, amp_total, prob_agree, prob_total = run_coin_crosscheck(tmp_path)
    assert amp_total == 504
    assert amp_agree == amp_total
    assert prob_total == 252
    assert prob_agree == prob_total


def test_crosscheck_sum_gate_exhaustive(tmp_path):
    vvp, out = build_bench(tmp_path, "tb_x.vvp", HERE / "tb" / "tb_q9_crosscheck.v", RTL_FILES)
    stdout = run_bench(vvp, out, tmp_path, ["+MODE=2", "+N=81"])
    gate = chip_mod.sum_gate()
    seen = 0
    agree = 0
    for line in stdout.splitlines():
        parts = line.split()
        if len(parts) == 5 and parts[0] == "SUM":
            a_val, b_val, out_a, out_b = (int(x) for x in parts[1:])
            joint = chip_mod.apply_two_unit(gate, np.eye(9)[a_val], np.eye(9)[b_val])
            index = int(np.argmax(np.abs(joint)))
            seen += 1
            if out_a == index // 9 and out_b == index % 9:
                agree += 1
    assert seen == 81
    assert agree == 81


def readout_cases():
    rng = np.random.default_rng(19)
    random_cases = []
    for true_state in range(9):
        for uniform in rng.integers(0, UINT32, size=100, dtype=np.uint64):
            random_cases.append((true_state, int(uniform)))
    matrix = chip_mod.readout_confusion()
    cum = np.cumsum(matrix, axis=0)
    qcum = np.minimum(np.round(cum * UINT32), UINT32 - 1)
    qcum[8, :] = UINT32 - 1
    boundary_cases = []
    for true_state in range(9):
        for meas in range(8):
            centre = int(qcum[meas, true_state])
            for uniform in (centre - 1, centre, centre + 1):
                if 0 <= uniform < UINT32:
                    boundary_cases.append((true_state, uniform))
    return random_cases, boundary_cases, cum, qcum


def expected_random(cum, true_state, uniform):
    frac = uniform / UINT32
    return min(int(np.searchsorted(cum[:, true_state], frac, side="right")), 8)


def expected_boundary(qcum, true_state, uniform):
    for meas in range(9):
        if uniform < int(qcum[meas, true_state]):
            return meas
    return 8


def run_readout(tmp_path, cases, name):
    words = []
    for true_state, uniform in cases:
        words.append(true_state)
        words.append(uniform)
    write_mem(tmp_path / "readout_in.mem", words)
    vvp, out = build_bench(tmp_path, name, HERE / "tb" / "tb_q9_crosscheck.v", RTL_FILES)
    stdout = run_bench(vvp, out, tmp_path, ["+MODE=3", "+N=" + str(len(cases))])
    got = {}
    for line in stdout.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0] == "RO":
            got[int(parts[1])] = int(parts[2])
    assert len(got) == len(cases)
    return got


def test_crosscheck_readout_sampling(tmp_path):
    random_cases, boundary_cases, cum, qcum = readout_cases()
    got = run_readout(tmp_path, random_cases, "tb_ro_rand.vvp")
    agree = 0
    for idx, (true_state, uniform) in enumerate(random_cases):
        if got[idx] == expected_random(cum, true_state, uniform):
            agree += 1
    assert len(random_cases) == 900
    assert agree == len(random_cases)
    got = run_readout(tmp_path, boundary_cases, "tb_ro_bound.vvp")
    agree = 0
    for idx, (true_state, uniform) in enumerate(boundary_cases):
        if got[idx] == expected_boundary(qcum, true_state, uniform):
            agree += 1
    assert agree == len(boundary_cases)


def test_crosscheck_nine_unit_top(tmp_path):
    rng = np.random.default_rng(777)
    states = [units_mod.random_unit_state(rng) for _ in range(9)]
    re_words = []
    im_words = []
    for state in states:
        for value in state:
            re_words.append(encode(value.real))
            im_words.append(encode(value.imag))
    write_mem(tmp_path / "units_in_re.mem", re_words)
    write_mem(tmp_path / "units_in_im.mem", im_words)
    vvp, out = build_bench(tmp_path, "tb_x.vvp", HERE / "tb" / "tb_q9_crosscheck.v", RTL_FILES)
    stdout = run_bench(vvp, out, tmp_path, ["+MODE=4", "+N=9"])
    got = {}
    for line in stdout.splitlines():
        parts = line.split()
        if len(parts) == 6 and parts[0] == "TOP":
            got[(int(parts[1]), int(parts[2]))] = (int(parts[3]), int(parts[4]), int(parts[5]))
    assert len(got) == 81
    expected = units_mod.apply_coin_all_units(states)
    amp_agree = 0
    amp_total = 0
    prob_agree = 0
    prob_total = 0
    for u_idx, state in enumerate(expected):
        probs = units_mod.measurement_probabilities(state)
        for j in range(9):
            raw_re, raw_im, raw_prob = got[(u_idx, j)]
            amp_total += 2
            if abs(raw_re / SCALE - float(state[j].real)) <= AMP_TOL:
                amp_agree += 1
            if abs(raw_im / SCALE - float(state[j].imag)) <= AMP_TOL:
                amp_agree += 1
            prob_total += 1
            if abs(raw_prob / PROB_SCALE - float(probs[j])) <= PROB_TOL:
                prob_agree += 1
    assert amp_total == 162 and amp_agree == amp_total
    assert prob_total == 81 and prob_agree == prob_total
