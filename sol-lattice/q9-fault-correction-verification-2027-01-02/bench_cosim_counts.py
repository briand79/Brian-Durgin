"""RTL-vs-Python co-simulation comparison counts on main head 5682ba59.

Re-runs the six comparison sets of the Q9 phase-fault RTL package
(sol-lattice/q9-phase-fault-rtl-2027-01-01/test_q9_phase_fault_rtl.py)
and prints the agreement count of each set instead of only asserting
it, so the total is reproduced as data. Requires iverilog and vvp.

Usage:  python3 bench_cosim_counts.py
"""
import importlib.util
import itertools
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RTL_PKG = REPO / "sol-lattice" / "q9-phase-fault-rtl-2027-01-01"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


t = load("q9_phase_fault_rtl_tests", RTL_PKG / "test_q9_phase_fault_rtl.py")
model = t.model


def shifted(codeword, faults):
    return t.shifted(codeword, faults)


def main():
    total = 0
    text, enc, vec = t.corrector_run()

    agree = sum(1 for data in itertools.product(range(9), repeat=4)
                if enc[data] == model.encode(data))
    print("encoder vs Python, all data words: %d/%d" % (agree, len(enc)))
    total += agree

    agree = sum(1 for word, rtl in vec.items()
                if rtl == t.expected_outputs(word))
    print("RTL vs Python, all clean codewords: %d/%d" % (agree, len(vec)))
    total += agree

    table = model.dual_syndrome_table()
    reference = model.encode(t.REFERENCE_DATA)
    words = [shifted(reference, [(p, e)])
             for p in range(9) for e in range(1, 9)]
    outputs = t.run_cosim(words)
    agree = 0
    for word, rtl in outputs:
        ep, ec = table[model.syndrome(word)]
        if rtl == t.expected_outputs(word) and rtl[16] == ep and rtl[17] == ec:
            agree += 1
    print("dual syndrome table set: %d/%d" % (agree, len(words)))
    total += agree

    rng = random.Random(20261219)
    words = []
    for _ in range(16):
        data = tuple(rng.randrange(9) for _ in range(4))
        cw = model.encode(data)
        for pair in itertools.combinations(range(9), 2):
            for exps in itertools.product(range(1, 9), repeat=2):
                words.append(shifted(cw, list(zip(pair, exps))))
    outputs = t.run_cosim(words)
    agree = sum(1 for word, rtl in outputs if rtl == t.expected_outputs(word))
    detected = sum(1 for word, rtl in outputs
                   if rtl[6] == t.STATUS_TO_CODE["DETECTED_UNCORRECTABLE"])
    print("double-fault audit set: %d/%d agree, %d detected"
          % (agree, len(words), detected))
    total += agree

    words = []
    for triple in itertools.combinations(range(9), 3):
        for exps in itertools.product(range(1, 9), repeat=3):
            words.append(shifted(reference, list(zip(triple, exps))))
    outputs = t.run_cosim(words)
    agree = sum(1 for word, rtl in outputs if rtl == t.expected_outputs(word))
    print("triple-fault reference set: %d/%d" % (agree, len(words)))
    total += agree

    rng = random.Random(20270101)
    words = []
    for _ in range(64):
        data = tuple(rng.randrange(9) for _ in range(4))
        cw = model.encode(data)
        for p in range(9):
            for e in range(1, 9):
                words.append(shifted(cw, [(p, e)]))
    rng = random.Random(20270102)
    words += [tuple(rng.randrange(9) for _ in range(9)) for _ in range(20000)]
    outputs = t.run_cosim(words)
    agree = sum(1 for word, rtl in outputs if rtl == t.expected_outputs(word))
    print("sampled singles + random words: %d/%d" % (agree, len(words)))
    total += agree

    print("TOTAL comparisons agreeing: %d" % total)


if __name__ == "__main__":
    main()
