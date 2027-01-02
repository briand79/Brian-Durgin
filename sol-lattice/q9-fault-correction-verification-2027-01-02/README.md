# Q9 fault-correction verification (2027-01-02)

Design by Brian Durgin.

Paper and simulation only. Quantum simulation only. No hardware was
built, flashed, or ordered, and no physical qubit is claimed.

## What this package is

A verification pass over the Q9 fault-correction line exactly as it
stands on main head `5682ba59b20b1cc6832479a022f19cfed48495e0`,
after PR #162 (six Q9 model and tooling improvements) and PR #163
(harden Q9 shift and phase fault-correction inputs) were merged on
2027-01-01. Nothing in this package modifies any design RTL or any
Python model: it re-runs the benches on the current tree, verifies the
#163 input hardening in both directions, and characterizes the
triple-fault aliases exactly. This package is prepared for filing; it
changes no existing file.

## What PR #162 and PR #163 changed (baseline inventory)

PR #163 (`9c279e0`, the fault-correction hardening) touched both
Python models of the fault-correction layers and no RTL:

- A strict `_integer()` helper in
  `q9_phase_fault_correction_2026-12-19/q9_phase_fault.py` and in
  `Q9_CHIP_NEXT_LAYER_2026-12-19/q9_fault_qec.py`. Where the code
  previously coerced inputs with `int(v)` -- silently accepting
  `True`, `1.0`, `"1"` and truncating `0.5` -- it now raises
  `ValueError` for booleans, floats, strings, `None`, NaN and
  infinity, and for out-of-range integers.
- `q9_phase_fault.py`: strict typing in `validate_word`, `encode`,
  `validate_fault`; `apply_phase_axis` also validates the axis
  (integer, 0-2); `three_unit_logical_state` validates its value.
- `q9_fault_qec.py`: strict typing in `validate_word`, `encode`,
  `inject_shift` (position and magnitude) and `phase_fault`;
  `recover_erasures` was rewritten to validate the word length,
  every erased position (type and range) and every kept symbol
  (type and range) -- previously a malformed kept symbol passed
  through unchecked.
- Regression tests added to both model test files, and CI
  (`.github/workflows/lattice-linux.yml`) gained the selectors for
  `test_q9_fault_qec.py`, `test_q9_phase_fault.py` and
  `test_q9_phase_fault_rtl.py`.

PR #162 (`de975e4`) made no change to the fault-correction files
themselves: it hardened numerical inputs and dense allocations in
the nine-unit model, added the reproducible JSON-report CLI
(`q9_cli.py`), and updated documentation.

## What was verified on this head

1. **Exhaustive single faults (RTL)**: the corrector testbench on
   the current tree reports
   `SINGLE total=472392 corrected=472392 errors=0` -- all 472,392
   single faults (6,561 codewords x 9 positions x 8 exponents)
   still corrected. The Python model of record, run exhaustively
   the same way, also gives 472,392 of 472,392 corrected, 0 errors.

2. **Double faults**: `DOUBLE total=2304 detected=2304
   miscorrected=0 returned=0 clean=0` -- every double fault on the
   reference word is detected, none is miscorrected.

3. **RTL-vs-Python co-simulation**: 117,674 comparisons, agreement
   on every one -- the same total as the original 2027-01-01 run.
   Per set: encoder 6,561/6,561; clean codewords 6,561/6,561;
   dual syndrome table 72/72; double-fault audit set 36,864/36,864
   (all detected); triple-fault reference set 43,008/43,008;
   sampled singles plus random words 24,608/24,608.
   (`bench_cosim_counts.py` reproduces these counts; the RTL
   package's own suite passes 10/10 on this head.)

4. **PR #163 hardening, both directions** (`bench_hardening.py`,
   recorded output in `hardening_results.json`):
   - Invalid inputs rejected: 79 of 79 invalid cases against
     `q9_phase_fault.py` and 88 of 88 against `q9_fault_qec.py`
     raise `ValueError`; none is accepted, none fails with any
     other exception. The cases cover bad symbols (bool, float,
     string, None, NaN, infinity, out-of-range) in words and data,
     bad fault parameters (position, magnitude, exponent, axis),
     malformed erasure words (wrong length, bad erased positions,
     bad kept symbols), and wrong word/data lengths.
   - Valid inputs not newly rejected: pre-#163 and current code
     agree case for case on all 6,561 clean codewords (both
     models), 4,608 sampled single faults (both models), all 2,304
     double and all 43,008 triple faults on the reference word,
     and 849 erasure recoveries; zero false rejections anywhere.
     NumPy integer inputs (np.int64/np.int32) remain accepted, and
     the phase-domain numerics agree with the pre-#163 code on
     every sampled case.
   - For the record: of the same invalid cases, the pre-#163 code
     silently accepted 35 (phase model) and 39 (QEC model) through
     `int()` coercion, and failed most of the rest with TypeError
     or OverflowError rather than a clean ValueError. The hardening
     changed only the treatment of invalid inputs.

5. **Triple-fault characterization** (`bench_triples.py`; data in
   `triples_all.csv`, `triples_aliases.csv`, `triples_summary.json`):
   of the 43,008 triple faults on the reference word, 42,720 are
   detected and 288 are miscorrected -- the standing counts,
   unchanged on this head. The 288 have an exact structure:
   - Every one occupies three corners of a rectangle in the 3x3
     grid (positions spanning exactly 2 distinct rows and 2
     distinct columns); no other position geometry aliases.
   - Writing the missing fourth corner as the believed fault: the
     exponents on the two corners sharing the believed corner's
     row and column are equal (some x in 1..8), and the exponent
     on the opposite corner is -x mod 9. Then every row and column
     sum cancels except the believed corner's row and column,
     which both read x, so the syndrome is exactly that of the
     single fault of exponent x at the fourth corner.
   - The 288 triples land on exactly 72 distinct syndromes -- the
     entire dual syndrome table, each single-fault syndrome hit by
     exactly 4 triples (one per rectangle through that corner,
     36 position sets x 8 exponent choices = 288) -- and the
     decoder's believed fault matches the dual-table entry on
     every alias. The decoder's returned word is wrong in exactly
     4 digits in all 288 cases: the three true faults plus the
     fourth corner it wrongly "corrects".
   - No triple returns a clean verdict (0 clean, 0 returned): an
     undetected triple always at least trips the corrector.

## Files

- `bench_hardening.py` -- hardening verification, both directions,
  with pre-#163 equivalence (extracts the old models from git).
- `bench_cosim_counts.py` -- the six RTL-vs-Python comparison sets
  with per-set agreement counts (needs iverilog/vvp).
- `bench_triples.py` -- the triple-fault enumeration and alias
  characterization.
- `hardening_results.json` -- recorded output of `bench_hardening.py`
  on head `5682ba59`.
- `triples_summary.json` -- triple class counts and the full alias
  table (72 syndromes).
- `triples_aliases.csv` -- one row per miscorrected triple (288).
- `triples_all.csv` -- one row per triple fault (43,008).
- `RESULTS_LOG.md` -- the recorded runs.
- `SHA256SUMS.txt` -- checksums of this package's files.

Re-running the three bench scripts on head `5682ba59` reproduces
every filed number and data file exactly.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 10 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [bench_cosim_counts.py](bench_cosim_counts.py)
- [bench_hardening.py](bench_hardening.py)
- [bench_triples.py](bench_triples.py)
- [hardening_results.json](hardening_results.json)
- [README.md](README.md)
- [RESULTS_LOG.md](RESULTS_LOG.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [triples_aliases.csv](triples_aliases.csv)
- [triples_all.csv](triples_all.csv)
- [triples_summary.json](triples_summary.json)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
