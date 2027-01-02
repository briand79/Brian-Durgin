"""PR #163 input-hardening verification, filed package version.

Verified on main head 5682ba59 (PRs #162 and #163 merged).
Direction 1: invalid fault-correction symbols and parameters are REJECTED
(ValueError) by the current q9_phase_fault.py and q9_fault_qec.py.
Direction 2: valid inputs are NOT newly rejected and behave identically
to the pre-#163 versions (extracted from git at 9c279e0^) -- old-vs-new
outputs compared case for case on exhaustive clean words and large fault
sweeps. Also documents how many of the invalid cases the pre-#163 code
silently accepted (the integer coercion #163 removed).

Run from anywhere:  python3 bench_hardening.py
Prints the full results JSON to stdout; the recorded run on head
5682ba59 is filed beside this script as hardening_results.json.
"""
import importlib.util
import itertools
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
Q9 = REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "q9" / "code"
PHASE_NEW = Q9 / "q9_phase_fault_correction_2026-12-19" / "q9_phase_fault.py"
QEC_NEW = Q9 / "Q9_CHIP_NEXT_LAYER_2026-12-19" / "q9_fault_qec.py"
_PRE163 = {
    "q9_phase_fault_old.py":
        "sol-lattice/sol_ai_lattice-2026-12-20/q9/code/"
        "q9_phase_fault_correction_2026-12-19/q9_phase_fault.py",
    "q9_fault_qec_old.py":
        "sol-lattice/sol_ai_lattice-2026-12-20/q9/code/"
        "Q9_CHIP_NEXT_LAYER_2026-12-19/q9_fault_qec.py",
}
_OLD_DIR = Path(tempfile.mkdtemp(prefix="q9_pre163_"))
for _name, _path in _PRE163.items():
    _blob = subprocess.run(["git", "-C", str(REPO), "show", "9c279e0^:" + _path],
                           capture_output=True, check=True).stdout
    (_OLD_DIR / _name).write_bytes(_blob)
PHASE_OLD = _OLD_DIR / "q9_phase_fault_old.py"
QEC_OLD = _OLD_DIR / "q9_fault_qec_old.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ph = load("phase_new", PHASE_NEW)
ph_old = load("phase_old", PHASE_OLD)
qec = load("qec_new", QEC_NEW)
qec_old = load("qec_old", QEC_OLD)

REF = (0, 1, 2, 3)
BAD_SYMBOLS = [True, np.bool_(False), 0.5, 1.0, np.float64(2.0), "1", None,
               float("nan"), float("inf"), -1, 9]
BAD_TYPES = [True, np.bool_(True), 0.5, 1.0, np.float64(1.0), "1", None,
             float("nan"), float("inf")]


def outcome(fn):
    try:
        fn()
        return "accepted"
    except ValueError:
        return "rejected"
    except Exception as exc:  # noqa: BLE001 - record the type, do not hide it
        return "other:" + type(exc).__name__


def rejection_bench(model, kind):
    """Return (cases, rejected, accepted, other) for invalid inputs."""
    cases = []
    word = model.encode(REF)
    if kind == "phase":
        for v in BAD_SYMBOLS:
            bad_word = (v,) + tuple(word[1:])
            cases.append(("validate_word symbol %r" % (v,),
                          lambda v=v, bw=bad_word: model.validate_word(bw)))
            cases.append(("encode symbol %r" % (v,),
                          lambda v=v: model.encode((v, 1, 2, 3))))
            cases.append(("correct_shift symbol %r" % (v,),
                          lambda v=v, bw=bad_word: model.correct_shift(bw)))
        for v in BAD_TYPES:
            cases.append(("validate_fault position type %r" % (v,),
                          lambda v=v: model.validate_fault(v, 1)))
            cases.append(("validate_fault exponent type %r" % (v,),
                          lambda v=v: model.validate_fault(0, v)))
            cases.append(("apply_phase_axis axis type %r" % (v,),
                          lambda v=v: model.apply_phase_axis(
                              np.zeros((9, 9, 9), dtype=np.complex128), v, 1)))
            cases.append(("three_unit_logical_state type %r" % (v,),
                          lambda v=v: model.three_unit_logical_state(v)))
        for pos in (-1, 9):
            cases.append(("validate_fault position range %d" % pos,
                          lambda pos=pos: model.validate_fault(pos, 1)))
        for exp in (0, 9, 18):
            cases.append(("validate_fault exponent mod9 %d" % exp,
                          lambda exp=exp: model.validate_fault(0, exp)))
        cases.append(("apply_phase_axis axis range 3",
                      lambda: model.apply_phase_axis(
                          np.zeros((9, 9, 9), dtype=np.complex128), 3, 1)))
        cases.append(("word too short", lambda: model.validate_word(word[:8])))
        cases.append(("word too long",
                      lambda: model.validate_word(tuple(word) + (0,))))
        cases.append(("encode too few", lambda: model.encode((1, 2, 3))))
        cases.append(("encode too many", lambda: model.encode((1, 2, 3, 4, 5))))
    else:
        for v in BAD_SYMBOLS:
            bad_word = (v,) + tuple(word[1:])
            cases.append(("validate_word symbol %r" % (v,),
                          lambda v=v, bw=bad_word: model.validate_word(bw)))
            cases.append(("encode symbol %r" % (v,),
                          lambda v=v: model.encode((v, 1, 2, 3))))
            cases.append(("correct symbol %r" % (v,),
                          lambda v=v, bw=bad_word: model.correct(bw)))
        for v in BAD_TYPES:
            cases.append(("inject_shift position type %r" % (v,),
                          lambda v=v: model.inject_shift(word, v, 1)))
            cases.append(("inject_shift magnitude type %r" % (v,),
                          lambda v=v: model.inject_shift(word, 0, v)))
            cases.append(("phase_fault position type %r" % (v,),
                          lambda v=v: model.phase_fault(word, v, 1)))
            cases.append(("phase_fault exponent type %r" % (v,),
                          lambda v=v: model.phase_fault(word, 0, v)))
            cases.append(("recover_erasures position type %r" % (v,),
                          lambda v=v: model.recover_erasures(word, (v,))))
        for pos in (-1, 9):
            cases.append(("inject_shift position range %d" % pos,
                          lambda pos=pos: model.inject_shift(word, pos, 1)))
            cases.append(("recover_erasures position range %d" % pos,
                          lambda pos=pos: model.recover_erasures(word, (pos,))))
        cases.append(("inject_shift magnitude multiple of 9",
                      lambda: model.inject_shift(word, 0, 9)))
        cases.append(("recover_erasures short word",
                      lambda: model.recover_erasures(word[:8], (0,))))
        cases.append(("recover_erasures long word",
                      lambda: model.recover_erasures(tuple(word) + (0,), (0,))))
        cases.append(("recover_erasures None in kept slot",
                      lambda: model.recover_erasures((None,) + tuple(word[1:]), ())))
        cases.append(("recover_erasures float in kept slot",
                      lambda: model.recover_erasures((0.5,) + tuple(word[1:]), (1,))))
        cases.append(("recover_erasures range in kept slot",
                      lambda: model.recover_erasures((9,) + tuple(word[1:]), (1,))))
    results = {"total": len(cases), "rejected": 0, "accepted": 0, "other": []}
    for label, fn in cases:
        res = outcome(fn)
        if res == "rejected":
            results["rejected"] += 1
        elif res == "accepted":
            results["accepted"] += 1
            results.setdefault("accepted_labels", []).append(label)
        else:
            results["other"].append((label, res))
    return results


def main():
    report = {}

    # ---- Direction 1: invalid inputs rejected by the NEW code ----
    report["phase_invalid"] = rejection_bench(ph, "phase")
    report["qec_invalid"] = rejection_bench(qec, "qec")

    # For the record: how many of the same invalid cases did the OLD code
    # silently accept (coerce) instead of rejecting?
    report["phase_invalid_old"] = rejection_bench(ph_old, "phase")
    report["qec_invalid_old"] = rejection_bench(qec_old, "qec")

    # ---- Direction 2a: exhaustive clean words, old == new, none rejected ----
    clean = {"total": 0, "phase_agree": 0, "qec_agree": 0, "false_rejections": 0}
    for data in itertools.product(range(9), repeat=4):
        clean["total"] += 1
        try:
            w_new = ph.encode(data)
            c_new = ph.correct_shift(w_new)
            w_old = ph_old.encode(data)
            c_old = ph_old.correct_shift(w_old)
            if w_new == w_old and c_new == c_old and c_new[1] == "CLEAN":
                clean["phase_agree"] += 1
            w_new = qec.encode(data)
            c_new = qec.correct(w_new)
            w_old = qec_old.encode(data)
            c_old = qec_old.correct(w_old)
            if w_new == w_old and c_new == c_old and c_new[1] == "CLEAN":
                clean["qec_agree"] += 1
        except ValueError:
            clean["false_rejections"] += 1
    report["clean_words"] = clean

    # ---- Direction 2b: exhaustive single faults, NEW phase model (Python
    # mirror of the RTL exhaustive count) ----
    singles = {"total": 0, "corrected": 0, "errors": 0}
    for data in itertools.product(range(9), repeat=4):
        codeword = ph.encode(data)
        for pos in range(9):
            for exp in range(1, 9):
                word = list(codeword)
                word[pos] = (word[pos] + exp) % 9
                singles["total"] += 1
                corrected, status = ph.correct_shift(tuple(word))
                if status == "CORRECTED_SINGLE" and corrected == codeword:
                    singles["corrected"] += 1
                else:
                    singles["errors"] += 1
    report["phase_singles_exhaustive_new"] = singles

    # ---- Direction 2c: old == new on sampled singles, all doubles and all
    # triples on the reference word, both models where applicable ----
    agree = {"sampled_singles": [0, 0], "doubles_ref": [0, 0],
             "triples_ref": [0, 0], "qec_singles": [0, 0],
             "qec_erasures": [0, 0], "false_rejections": 0}
    rng = random.Random(20270102)
    ref_ph = ph.encode(REF)
    sampled = []
    for _ in range(64):
        data = tuple(rng.randrange(9) for _ in range(4))
        cw = ph.encode(data)
        for pos in range(9):
            for exp in range(1, 9):
                w = list(cw)
                w[pos] = (w[pos] + exp) % 9
                sampled.append(tuple(w))
    for w in sampled:
        agree["sampled_singles"][1] += 1
        try:
            if ph.correct_shift(w) == ph_old.correct_shift(w):
                agree["sampled_singles"][0] += 1
        except ValueError:
            agree["false_rejections"] += 1
    for arity, key in ((2, "doubles_ref"), (3, "triples_ref")):
        for positions in itertools.combinations(range(9), arity):
            for exps in itertools.product(range(1, 9), repeat=arity):
                w = list(ref_ph)
                for p, e in zip(positions, exps):
                    w[p] = (w[p] + e) % 9
                w = tuple(w)
                agree[key][1] += 1
                try:
                    if ph.correct_shift(w) == ph_old.correct_shift(w):
                        agree[key][0] += 1
                except ValueError:
                    agree["false_rejections"] += 1
    # QEC model: sampled singles via inject_shift + correct, old == new.
    for _ in range(64):
        data = tuple(rng.randrange(9) for _ in range(4))
        cw = qec.encode(data)
        for pos in range(9):
            for mag in range(1, 9):
                agree["qec_singles"][1] += 1
                try:
                    faulty = qec.inject_shift(cw, pos, mag)
                    res_new = qec.correct(faulty)
                    res_old = qec_old.correct(qec_old.inject_shift(cw, pos, mag))
                    if res_new == res_old and res_new == (cw, "CORRECTED_SINGLE"):
                        agree["qec_singles"][0] += 1
                except ValueError:
                    agree["false_rejections"] += 1
    # QEC erasures: all 1- and 2-subsets on reference + samples, 3-subsets on
    # reference; old == new outputs, no valid input rejected.
    cw_ref = qec.encode(REF)
    erasure_words = [cw_ref] + [qec.encode(tuple(rng.randrange(9) for _ in range(4)))
                                for _ in range(16)]
    for idx, cw in enumerate(erasure_words):
        sizes = (1, 2, 3) if idx == 0 else (1, 2)
        for size in sizes:
            for subset in itertools.combinations(range(9), size):
                agree["qec_erasures"][1] += 1
                try:
                    res_new = qec.recover_erasures(cw, subset)
                    res_old = qec_old.recover_erasures(cw, subset)
                    if res_new == res_old:
                        agree["qec_erasures"][0] += 1
                except ValueError:
                    agree["false_rejections"] += 1
    report["old_new_agreement"] = agree

    # ---- Direction 2d: numpy integer inputs remain accepted (Integral) ----
    np_cases = {"total": 0, "accepted": 0}
    np_word = tuple(np.int64(v) for v in ref_ph)
    np_fns = [
        lambda: ph.encode(tuple(np.int64(v) for v in REF)),
        lambda: ph.validate_word(np_word),
        lambda: ph.correct_shift(np_word),
        lambda: ph.validate_fault(np.int64(3), np.int32(2)),
        lambda: qec.encode(tuple(np.int64(v) for v in REF)),
        lambda: qec.validate_word(np_word),
        lambda: qec.correct(np_word),
        lambda: qec.inject_shift(np_word, np.int64(0), np.int64(1)),
        lambda: qec.recover_erasures(np_word, (np.int64(4),)),
        lambda: ph.three_unit_logical_state(np.int64(5)),
    ]
    for fn in np_fns:
        np_cases["total"] += 1
        if outcome(fn) == "accepted":
            np_cases["accepted"] += 1
    report["numpy_integer_inputs"] = np_cases

    # ---- Direction 2e: phase-domain numerics unchanged old vs new ----
    num = {"phase_fault_cases": 0, "phase_fault_agree": 0,
           "three_unit_cases": 0, "three_unit_agree": 0}
    rng = random.Random(20261219)
    for _ in range(32):
        data = tuple(rng.randrange(9) for _ in range(4))
        units_new, _ = ph.logical_phase_state(data)
        units_old, _ = ph_old.logical_phase_state(data)
        pos = rng.randrange(9)
        exp = rng.randrange(1, 9)
        num["phase_fault_cases"] += 1
        a = ph.apply_phase_fault(units_new, pos, exp)
        b = ph_old.apply_phase_fault(units_old, pos, exp)
        if len(a) == len(b) and all(np.allclose(x, y, atol=1e-12)
                                    for x, y in zip(a, b)):
            num["phase_fault_agree"] += 1
    for value in range(9):
        num["three_unit_cases"] += 1
        if np.allclose(ph.three_unit_logical_state(value),
                       ph_old.three_unit_logical_state(value), atol=1e-12):
            num["three_unit_agree"] += 1
    report["phase_numerics"] = num

    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
