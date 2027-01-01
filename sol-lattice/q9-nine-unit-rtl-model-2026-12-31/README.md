# Q9 nine-unit RTL simulation model (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Ruling of record (Brian, 2026-12-31, R3): Q9 goes into RTL alongside the
Python simulation; the Python stays untouched as code of record. This
package is that RTL. The Python models of record are unchanged:

- `sol-lattice/sol_ai_lattice-2026-12-20/q9/code/quantum_nine_prime.py`
- `sol-lattice/sol_ai_lattice-2026-12-20/q9/code/quantum_nine_nine_units.py`
- `sol-lattice/sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/chip_complete.py`

The existing Q9 RTL in the repository (the `q9_control_fsm` control
module and the rank-4 `q9_parity_core`) is also unchanged; this package
is a separate, new model.

The statements above describe the original dated package. The current Python
models now include input validation, stable normalization and dense-allocation
guards under the [Q9 guide](../sol_ai_lattice-2026-12-20/q9/README.md).
Their valid normalized-state mathematics and this package's RTL remain the
reference for the existing cross-checks; the dated result counts below are
historical, not a new validation claim.

## What this is, plainly

This is a classical RTL simulation model of the Quantum Nine Prime
mathematics. It is a register-and-fixed-point model that a simulator
such as Icarus Verilog can run. It is not a physical nine-state device,
it does not implement a quantum chip, and it does not change the status
of the physical device: the physical nine-state device is a design
task, not a coding task, and fabrication is next. Paper and simulation
only.

## Model contents

- Nine nine-state units. Each unit holds a nine-amplitude complex vector
  in signed 32-bit Q8.24 fixed point, plus one 4-bit symbol register
  (0..8) for the gate path: `rtl/q9_nine_unit_top.v`.
- The C9 coin, C9 = (2/9)J9 − I9, applied per unit as
  out[j] = (2/9) · sum_i(x[i]) − x[j] on the real and imaginary parts
  separately: `rtl/q9_coin_vec.v`. On real vectors this is the same map
  as `h9` in `quantum_nine_prime.py`. The top level applies the coin to
  all nine units through one shared datapath, one unit per clock, the
  counterpart of `apply_coin_all_units` in
  `quantum_nine_nine_units.py`. Measurement probabilities
  p[j] = |x[j]|² are produced in unsigned Q2.30 by the `q9_prob_vec`
  module in the same file.
- The entangling SUM gate modulo 9 from `chip_complete.py`:
  |a, b> → |a, (a + b) mod 9>, exact integer arithmetic:
  `rtl/q9_sum_gate.v`.
- The 9×9 readout confusion model from `chip_complete.py`
  (`readout_confusion`, sigma = 0.35, circular distance on the
  nine-state ring, Python assignment fidelity 0.9673425815154972). The
  sampler is an inverse-CDF lookup over the Python cumulative
  probabilities stored as Q0.32 thresholds; the caller supplies the
  32-bit uniform, so the RTL and the Python model can be driven with
  identical seeds and uniforms: `rtl/q9_readout_sampler.v`.

## Cross-check against the Python (exact counts)

`test_q9_nine_unit_rtl_model.py` runs the Python models of record and
the RTL on the same inputs and compares outcomes. Full detail in
`RESULTS_LOG.md`. Summary of the run recorded there:

- Self-checking benches: `tb_q9_units` 132 of 132 checks passed;
  `tb_q9_top` 174 of 174 checks passed.
- Coin cross-check: 28 input states (9 basis states, the uniform state,
  18 seeded random states); 504 of 504 amplitude elements agreed with
  the Python coin within 2e-6, and 252 of 252 measurement
  probabilities agreed within 2e-6.
- SUM gate: all 81 (a, b) pairs compared against the Python `sum_gate`
  matrix; 81 of 81 exact agreements.
- Readout sampling: 900 seeded cases (9 true states × 100 uniforms)
  compared against the Python confusion probabilities by inverse CDF;
  900 of 900 exact agreements. A further 196 boundary cases at the
  quantised Q0.32 cumulative thresholds (threshold −1, threshold,
  threshold +1) agreed 196 of 196 against the Python probabilities
  quantised the same way.
- Nine-unit top: 9 seeded random unit states loaded and coined through
  the top level; 162 of 162 amplitude elements and 81 of 81
  probabilities agreed with `apply_coin_all_units` within 2e-6.
- Pytest suite: 6 passed, 0 failed.

## What was not checked

- The full 9^9 = 387,420,489-dimensional tensor state is not modelled;
  the model keeps the same per-unit product representation the Python
  coin path uses. Entanglement is exercised only through the SUM gate
  truth table, not through a joint two-unit amplitude state.
- `chip_complete.py` items outside the task scope were not modelled:
  controlled-phase gate, repetition-code shift correction, Gaussian
  pulses, crosstalk matrix, calibration fits, pinout and budgets.
- Readout sampling equivalence is shown for inverse-CDF sampling driven
  by identical uniform variates. The numpy PCG64 stream behind
  `readout_shots` / `rng.choice` in the Python is not replicated in
  RTL, so shot-for-shot identity with a numpy `choice` call is not
  claimed.
- No synthesis, place-and-route, timing or hardware run is claimed;
  this is a simulation model checked with Icarus Verilog only.

## Quickstart

```sh
python3 -m pytest -v sol-lattice/q9-nine-unit-rtl-model-2026-12-31/test_q9_nine_unit_rtl_model.py
iverilog -g2005 -o /tmp/tb_q9_units.vvp \
  sol-lattice/q9-nine-unit-rtl-model-2026-12-31/tb/tb_q9_units.v \
  sol-lattice/q9-nine-unit-rtl-model-2026-12-31/rtl/q9_coin_vec.v \
  sol-lattice/q9-nine-unit-rtl-model-2026-12-31/rtl/q9_sum_gate.v \
  sol-lattice/q9-nine-unit-rtl-model-2026-12-31/rtl/q9_readout_sampler.v
vvp /tmp/tb_q9_units.vvp
```

Status: staged for a GitHub pull request; not merged.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [rtl/](rtl/README.md)
- [tb/](tb/README.md)

## Manifest

- [README.md](README.md)
- [RESULTS_LOG.md](RESULTS_LOG.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_q9_nine_unit_rtl_model.py](test_q9_nine_unit_rtl_model.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
