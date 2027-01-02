"""Exact triple-fault characterization, filed package version.

Verified on main head 5682ba59. Enumerates all C(9,3) x 8^3 = 43,008
triple shift faults on the reference word encode((0,1,2,3)) of the Q9
phase-fault model of record (q9_phase_fault.py, as hardened by PR #163),
classifies each outcome, and records the aliasing structure of the 288
miscorrected triples.

Usage:  python3 bench_triples.py [output_dir]
Writes triples_all.csv, triples_aliases.csv and triples_summary.json
to the output directory (default: ./rerun_output). The recorded run on
head 5682ba59 is filed beside this script.
"""
import csv
import importlib.util
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PHASE = (REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "q9" / "code"
         / "q9_phase_fault_correction_2026-12-19" / "q9_phase_fault.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


model = load("q9_phase_fault_current", PHASE)
REF_DATA = (0, 1, 2, 3)
CODEWORD = model.encode(REF_DATA)
TABLE = model.dual_syndrome_table()


def geometry(positions):
    rows = [p // 3 for p in positions]
    cols = [p % 3 for p in positions]
    return (len(set(rows)), len(set(cols)))


def main():
    results_dir = Path(sys.argv[1]) if len(sys.argv) > 1 \
        else HERE / "rerun_output"
    results_dir.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    alias_by_syndrome = {}
    alias_rows = []
    geometry_counts = Counter()
    believed_counts = Counter()
    distance_counts = Counter()

    with open(results_dir / "triples_all.csv", "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["positions", "exponents", "syndrome",
                         "status", "class", "believed_position",
                         "believed_correction", "result_word",
                         "digits_wrong_vs_true"])
        for positions in itertools.combinations(range(9), 3):
            for exps in itertools.product(range(1, 9), repeat=3):
                word = list(CODEWORD)
                for p, e in zip(positions, exps):
                    word[p] = (word[p] + e) % 9
                word = tuple(word)
                syndrome = model.syndrome(word)
                corrected, status = model.correct_shift(word)
                believed_pos = ""
                believed_corr = ""
                if status == "DETECTED_UNCORRECTABLE":
                    cls = "detected"
                elif status == "CLEAN":
                    cls = "clean_verdict_on_faulty_word"
                elif corrected == CODEWORD:
                    cls = "returned"
                else:
                    cls = "miscorrected"
                    for i in range(9):
                        if corrected[i] != word[i]:
                            believed_pos = i
                            believed_corr = (corrected[i] - word[i]) % 9
                counts["total"] += 1
                counts[cls] += 1
                digits_wrong = sum(1 for a, b in zip(corrected, CODEWORD)
                                   if a != b)
                writer.writerow([
                    "".join(str(p) for p in positions),
                    "".join(str(e) for e in exps),
                    "".join(str(v) for v in syndrome[0] + syndrome[1]),
                    status, cls, believed_pos, believed_corr,
                    "".join(str(v) for v in corrected), digits_wrong])
                if cls == "miscorrected":
                    distance_counts[digits_wrong] += 1
                    geometry_counts[geometry(positions)] += 1
                    believed_counts[(believed_pos, believed_corr)] += 1
                    key = syndrome
                    entry = alias_by_syndrome.setdefault(key, {
                        "syndrome": "".join(str(v) for v in syndrome[0] + syndrome[1]),
                        "in_dual_table": syndrome in TABLE,
                        "table_position": TABLE.get(syndrome, (None, None))[0],
                        "table_correction": TABLE.get(syndrome, (None, None))[1],
                        "believed_position": believed_pos,
                        "believed_correction": believed_corr,
                        "triple_count": 0})
                    entry["triple_count"] += 1
                    alias_rows.append({
                        "positions": "".join(str(p) for p in positions),
                        "exponents": "".join(str(e) for e in exps),
                        "syndrome": entry["syndrome"],
                        "believed_position": believed_pos,
                        "believed_correction": believed_corr,
                        "result_word": "".join(str(v) for v in corrected),
                        "digits_wrong_vs_true": digits_wrong})

    with open(results_dir / "triples_aliases.csv", "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=[
            "positions", "exponents", "syndrome", "believed_position",
            "believed_correction", "result_word", "digits_wrong_vs_true"])
        writer.writeheader()
        writer.writerows(alias_rows)

    syndromes = sorted(alias_by_syndrome.values(),
                       key=lambda e: e["syndrome"])
    summary = {
        "reference_data": list(REF_DATA),
        "reference_codeword": "".join(str(v) for v in CODEWORD),
        "counts": dict(counts),
        "miscorrected_by_position_geometry_distinct_rows_cols": {
            "%d rows x %d cols" % k: v
            for k, v in sorted(geometry_counts.items())},
        "miscorrected_digits_wrong_distribution": {
            str(k): v for k, v in sorted(distance_counts.items())},
        "distinct_aliasing_syndromes": len(syndromes),
        "all_aliasing_syndromes_in_dual_syndrome_table":
            all(e["in_dual_table"] for e in syndromes),
        "believed_fault_matches_dual_table_on_every_alias":
            all(e["table_position"] == e["believed_position"]
                and e["table_correction"] == e["believed_correction"]
                for e in syndromes),
        "alias_table": syndromes,
    }
    (results_dir / "triples_summary.json").write_text(
        json.dumps(summary, indent=2))
    print(json.dumps({k: v for k, v in summary.items() if k != "alias_table"},
                     indent=2))
    print("alias syndromes:", len(syndromes),
          "| triples across them:", sum(e["triple_count"] for e in syndromes))


if __name__ == "__main__":
    main()
