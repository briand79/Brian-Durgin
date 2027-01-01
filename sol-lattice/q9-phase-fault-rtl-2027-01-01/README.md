# Q9 phase-fault RTL corrector (2027-01-01)

Design by Brian Durgin.

Filed under Brian's 2026-12-31 ruling R3: Q9 goes into RTL alongside
the Python simulation; the Python stays untouched as code of record.
Paper and simulation only. Quantum simulation only. No hardware was
built, flashed, or ordered, and no physical qubit is claimed.

## What was missing

The Quantum Nine Prime phase-fault correction layer existed only in
Python, in `q9_phase_fault.py` (package
`sol-lattice/sol_ai_lattice-2026-12-20/q9/code/q9_phase_fault_correction_2026-12-19/`).
That layer corrects phase faults on the nine-unit 3 by 3 product
code over Z9 by Fourier-dual decoding. Its sibling construction, the
3-unit repetition code in `chip_complete.py`, got its RTL in
`q9-qec-rtl-decoder-2026-12-31` (PR #124); the phase-fault layer had
no RTL counterpart. This package supplies it. No existing file is
modified: the Python model and all existing Q9 RTL are read and
compiled exactly as they stand on main.

Note on sources: `q9_fault_qec.py` in `Q9_CHIP_NEXT_LAYER_2026-12-19`
is the shift-fault layer for this same product code, a different
layer from the phase-fault layer of record here. The phase-fault
model of record is `q9_phase_fault.py`, and that is the model this
RTL matches, function for function at the word level.

## The construction

Nine units, each a nine-state value 0-8 (4 bits), forming a 3 by 3
grid over Z9. `encode` places four data symbols in the top-left
2 by 2 and five check symbols so every row sum and every column sum
is 0 mod 9. The syndrome of a word is its six row and column sums
mod 9.

A phase fault of exponent e at one unit multiplies that unit's
computational-basis amplitudes by omega^(e times value), with
omega = exp(2 pi i / 9). The Python model verifies numerically that
the inverse Fourier transform conjugates such a fault into a pure
shift of the same amount e on that unit's Fourier-domain digit
(largest deviation from a pure shift 6.66e-16). So in the decoded
word a phase fault is one wrong digit, the digit is high by exactly
e, and the row and column sums of the decoded word — the dual
syndrome — name the fault. The model's dual syndrome table, built
from the reference data (0, 1, 2, 3), holds 72 entries with 0
collisions, and every entry is of the single-error form below; the
RTL therefore decodes the syndrome arithmetically and needs no
stored table. The cross-check compares the RTL against the model's
own table on all 72 entries.

Decision, identical to the Python decoder:

| syndrome | verdict | corrected word |
|---|---|---|
| all six sums 0 | CLEAN (status_code 0) | word passes through |
| exactly one nonzero row sum and one nonzero column sum, and they are equal to delta | CORRECTED (status_code 1) | the digit at (row, column) is reduced by delta mod 9; fault_position is 3 times row plus column, correction_value is minus delta mod 9 |
| anything else | DETECTED_UNCORRECTABLE (status_code 2) | word passes through unchanged |

The Python word-level status names are CLEAN / CORRECTED_SINGLE /
DETECTED_UNCORRECTABLE in `correct_shift` and CLEAN /
CORRECTED_SINGLE_PHASE / DETECTED_UNCORRECTABLE in the phase path;
at the word level the two decoders are the same function, and
status_code 1 covers both correction labels. Readouts above 8 are
outside the code: `inputs_valid` goes low (the Python raises on
them); the mod-9 arithmetic result for such inputs is not part of
the code's behaviour.

## What the code can and cannot correct

- No fault: all 6,561 codewords pass through unchanged.
- One phase fault: all 472,392 cases (6,561 codewords x 9 units x 8
  exponents) are corrected to the original codeword, proved by
  exhaustion inside the RTL bench and cross-checked against the
  Python model on sampled codewords and on the model's own dual
  syndrome table.
- Two phase faults: never corrected and never passed as clean. A
  two-digit error cannot take the single-error syndrome form (its
  errors share neither the one bad row nor the one bad column the
  form requires), so every double fault lands on
  DETECTED_UNCORRECTABLE: 2,304 of 2,304 over the reference
  codeword, and 36,864 of 36,864 over the model's own double-fault
  audit set (16 seeded data states, every position pair, every
  exponent pair), matching the Python audit exactly.
- Three phase faults (outside the model's claims, counted here for
  completeness): over the reference codeword, 43,008 cases give
  42,720 detected, 288 aliased onto a single-error syndrome and
  miscorrected to a wrong word, 0 returned as the original, 0
  passed as clean. The counts are identical in RTL and Python. No
  decoder reading only this syndrome can avoid the aliased cases.

The DETECTED output exists so the layers above the corrector decide
what happens next; the corrector never guesses a value for a
syndrome it cannot attribute to one unit, except where a
multi-fault pattern is indistinguishable from a single fault.

## What has no RTL counterpart here

The Fourier-domain half of the Python model has no direct RTL
counterpart and none is claimed: the complex amplitudes, the
Fourier matrices, the per-unit amplitude decoding
(`decode_unit_digit` takes an argmax over nine complex amplitudes),
the correction applied as a roll of decoded amplitudes
(`np.roll` in `correct_phase_state`), the product-fidelity
measurements, and the three-unit full state-vector block
(`three_unit_correct`, a 729-dimensional complex vector) are
floating-point quantum simulation, not digital logic. What the RTL
implements is the discrete core those steps reduce to, on the
model's own showing: the encoder, the six syndrome sums, and the
syndrome-to-correction decision, over the decoded digits. The
three-unit sub-block's digit-level step, majority correction of
three decoded digits, is the same function the repetition decoder
in `q9-qec-rtl-decoder-2026-12-31` already carries in RTL; it is
not duplicated here.

## Files

- `rtl/q9_phase_syndrome.v` combinational syndrome: the six row and
  column sums mod 9 of a nine-symbol word
- `rtl/q9_phase_corrector.v` combinational single phase-fault
  corrector described above
- `rtl/q9_phase_encode.v` combinational product-code encoder
- `rtl/q9_phase_correct_stage.v` registered stage wrapping the
  corrector: `correct_enable` latches the decoded result and pulses
  `done`; also exposes the `syndrome_nonzero` signal
- `tb/tb_q9_phase_corrector.v` directed checks, ENC and VEC dumps
  of all 6,561 data words and codewords, the exhaustive
  single-fault proof, and exact double and triple fault counts
- `tb/tb_q9_phase_cosim.v` file-driven co-simulation bench: reads
  words from `vectors.txt` and prints the full corrector output
  per word
- `tb/tb_q9_phase_correct_stage.v` bench for the registered stage
- `test_q9_phase_fault_rtl.py` pytest runner: drives iverilog and
  vvp, and cross-checks every RTL output against the Python model
  of record on the same inputs
- `RESULTS_LOG.md` exact counts from the recorded run
- `SHA256SUMS.txt` hashes of the tracked files in this folder

## Cross-check

The runner loads `q9_phase_fault.py` from its original location and
compares, field by field (syndrome sums, status code, corrected
word, fault position, correction value): the encoder on all 6,561
data words, the corrector on all 6,561 clean codewords, all 72 dual
syndrome table entries, the model's double-fault audit set of
36,864 cases, all 43,008 triple faults over the reference codeword,
4,608 sampled single faults over seeded codewords, and 20,000
seeded random words — 117,674 comparisons, agreement on every one.
The existing Q9 RTL benches still pass: `tb_q9_control_fsm` prints
Q9_CONTROL_FSM_PASS and `tb_u9_bridge` prints PASS tb_u9_bridge.

## Quickstart

```sh
python3 -m pytest -v sol-lattice/q9-phase-fault-rtl-2027-01-01/test_q9_phase_fault_rtl.py
```

Requires iverilog and vvp on the path, and numpy for the Python
code of record.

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
- [test_q9_phase_fault_rtl.py](test_q9_phase_fault_rtl.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
