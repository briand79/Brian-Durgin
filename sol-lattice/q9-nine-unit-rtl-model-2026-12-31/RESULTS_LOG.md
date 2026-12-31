# Results log — Q9 nine-unit RTL simulation model (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Environment for the recorded run: Icarus Verilog 12.0, Python 3.12.3,
NumPy 1.26.4, pytest 9.2.0, Linux. Branch
`cursor/q9-nine-unit-rtl-model-2026-12-31` from `origin/main` at
`3c61d9f`. Paper and simulation only.

## Pytest run

Command:

```sh
python3 -m pytest -v sol-lattice/q9-nine-unit-rtl-model-2026-12-31/test_q9_nine_unit_rtl_model.py
```

Result: 6 passed, 0 failed in 3.59 s.

- test_python_models_of_record_sanity — passed
- test_rtl_self_checking_benches — passed
- test_crosscheck_coin_and_probabilities — passed
- test_crosscheck_sum_gate_exhaustive — passed
- test_crosscheck_readout_sampling — passed
- test_crosscheck_nine_unit_top — passed

## Self-checking bench counts

- TB_Q9_UNITS RESULT checks=132 passed=132 failed=0 — TB_Q9_UNITS PASS
- TB_Q9_TOP RESULT checks=174 passed=174 failed=0 — TB_Q9_TOP PASS

## Python-versus-RTL comparison counts

Compared cases and agreements (disagreements are the remainder, zero in
every category of this run):

- Coin, single unit (`q9_coin_vec` vs `coin_c9` / `apply_coin_unit`):
  28 cases; amplitude elements compared 504, agreed 504 within 2e-6;
  measurement probabilities compared 252, agreed 252 within 2e-6.
- SUM gate (`q9_sum_gate` vs the Python `sum_gate` matrix applied to
  basis pairs): 81 cases; agreed 81 exactly.
- Readout sampler, random uniforms (`q9_readout_sampler` vs inverse CDF
  of the Python `readout_confusion` probabilities): 900 cases
  (9 true states × 100 uniforms, seed 19); agreed 900 exactly.
- Readout sampler, threshold boundaries (uniforms at each quantised
  Q0.32 cumulative threshold −1, threshold, threshold +1, vs the Python
  probabilities quantised to Q0.32 the same way): 196 cases; agreed 196
  exactly.
- Nine-unit top (`q9_nine_unit_top` vs `apply_coin_all_units`):
  9 units; amplitude elements compared 162, agreed 162 within 2e-6;
  probabilities compared 81, agreed 81 within 2e-6.

Totals: 1,214 compared cases in the cross-check categories
(28 coin states, 81 SUM pairs, 900 + 196 readout shots, 9 top-level
units, the top-level units also counted per element above), and 306
self-checking bench checks. Agreements equal comparisons in every
category; disagreements 0.

## Notes on method

- Fixed point: amplitudes signed Q8.24, probabilities unsigned Q2.30,
  readout cumulative thresholds unsigned Q0.32. Agreement for
  amplitudes and probabilities is judged within 2e-6 because the RTL is
  a quantised representation of the floating-point Python; SUM and
  readout outcomes are integers and are judged exactly.
- During bench bring-up, two bench-side faults were found and fixed
  before this run: a directed readout expectation in `tb_q9_units.v`
  (uniform 0xf0000000 lies below the first cumulative threshold of true
  state 0, so the correct sample is 0) and a testbench drive race in
  `tb_q9_top.v` (SUM pulses are now driven on the negative clock edge).
  One RTL fault was found and fixed: the SUM gate inputs in
  `q9_nine_unit_top.v` are now muxed through `always @*` registers
  because the simulator misread the second memory-word select used
  directly as a module port input.
- Not checked: see the README section "What was not checked". In
  particular the numpy PCG64 choice stream is not replicated, the full
  9^9 tensor state is not modelled, and no synthesis or hardware result
  is claimed.
