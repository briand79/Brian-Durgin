# Results log (2027-01-02)

Recorded runs on a fresh clone of main head
`5682ba59b20b1cc6832479a022f19cfed48495e0` (merge of PR #163),
Python 3.12.3, pytest 9.2.0, NumPy 1.26.4, Icarus Verilog
(iverilog/vvp). No repository file was modified by any run.

## RTL package suite (existing, re-run on this head)

`sol-lattice/q9-phase-fault-rtl-2027-01-01/test_q9_phase_fault_rtl.py`:
10 tests, 10 passed, 0 failed (33.6 s).

## Corrector testbench, standalone (tb_q9_phase_corrector)

```
SINGLE total=472392 corrected=472392 errors=0
DOUBLE total=2304 detected=2304 miscorrected=0 returned=0 clean=0
TRIPLE total=43008 detected=42720 miscorrected=288 returned=0 clean=0
TB_Q9_PHASE_CORRECTOR_PASS checks=153 errors=0
```

## Model test suites (include the PR #163 regression tests)

`test_q9_phase_fault.py` and `test_q9_fault_qec.py` together:
40 passed, 0 failed.

## bench_cosim_counts.py (this package)

```
encoder vs Python, all data words: 6561/6561
RTL vs Python, all clean codewords: 6561/6561
dual syndrome table set: 72/72
double-fault audit set: 36864/36864 agree, 36864 detected
triple-fault reference set: 43008/43008
sampled singles + random words: 24608/24608
TOTAL comparisons agreeing: 117674
```

## bench_hardening.py (this package; full output in hardening_results.json)

- Invalid cases rejected by current code: phase model 79/79,
  QEC model 88/88; 0 accepted, 0 other exceptions.
- Same cases against pre-#163 code (9c279e0^): phase model 20
  rejected / 35 silently accepted / 24 other exceptions; QEC model
  19 rejected / 39 silently accepted / 30 other exceptions.
- Clean codewords, old vs new: 6,561/6,561 agreement in both
  models, 0 false rejections.
- Exhaustive single faults, current phase model (Python):
  472,392 total, 472,392 corrected, 0 errors.
- Old vs new agreement: sampled singles 4,608/4,608 (both models),
  doubles on reference word 2,304/2,304, triples on reference word
  43,008/43,008, erasure recoveries 849/849, 0 false rejections.
- NumPy integer inputs: 10/10 accepted.
- Phase-domain numerics, old vs new: 32/32 phase-fault cases and
  9/9 three-unit logical states agree.

## bench_triples.py (this package)

- Total triples 43,008: detected 42,720, miscorrected 288,
  returned 0, clean verdicts 0 -- identical to the testbench line
  above and to the standing counts.
- All 288 miscorrected triples: position geometry 2 distinct rows
  x 2 distinct columns (36 position sets x 8 exponent choices);
  returned word wrong in exactly 4 digits in all 288.
- 72 distinct aliasing syndromes (the full dual syndrome table),
  each hit by exactly 4 triples; decoder's believed fault matches
  the dual-table entry on every alias.
- Re-running the script reproduces triples_all.csv,
  triples_aliases.csv and triples_summary.json byte-identically,
  and re-running bench_hardening.py reproduces
  hardening_results.json exactly.
