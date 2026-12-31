# Q9 QEC RTL syndrome decoder (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Item C9 of Brian Durgin's chip coding inventory. Filed under Brian's
2026-12-31 ruling R3: Q9 goes into RTL alongside the Python simulation;
the Python stays untouched as code of record. Paper and simulation
only. No hardware was built, flashed, or ordered.

## What was missing

The Quantum Nine Prime 3-unit repetition error-correction code existed
only in Python, in `chip_complete.py` (package
`sol-lattice/sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/`):
`encode_repetition`, `syndrome`, and `correct_single_shift`. The RTL
control FSM in the same package, `q9_control_fsm.v`, has a CORRECT
state (state 4) that raises `correct_enable`, but no decoder sat under
it. This package supplies that decoder. No existing file is modified:
the Python Q9 code, `q9_control_fsm.v`, and `u9_bridge.v` are read and
compiled exactly as they stand on main.

Note on sources: `q9_fault_qec.py` in `Q9_CHIP_NEXT_LAYER_2026-12-19`
is a different, larger code (a 9-unit 3x3 product code over mod-9
symbols) and is not the repetition code the FSM serves. The repetition
decoder of record is the one in `chip_complete.py`, and that is the
decoder this RTL matches, function for function.

## The code

Each of the three units holds a nine-state value 0-8 (4 bits). The
repetition encoding of a value k is the triple (k, k, k). The syndrome
is the pair of adjacent differences mod 9:

- syndrome1 = (unit1 - unit0) mod 9
- syndrome2 = (unit2 - unit1) mod 9

Decision tree, identical to the Python `correct_single_shift`:

| syndrome1 | syndrome2 | verdict | corrected value |
|---|---|---|---|
| 0 | 0 | no fault (fault_code 0) | unit0, triple passes through |
| nonzero | 0 | unit0 disagrees (fault_code 1) | unit1 |
| 0 | nonzero | unit2 disagrees (fault_code 3) | unit0 |
| s1 + s2 = 0 mod 9, both nonzero | | unit1 disagrees (fault_code 2) | unit0 |
| anything else | | uncorrectable (fault_code 4) | readouts pass through unchanged |

`corrected_value` equals the first element of the corrected triple in
every case; it is only a decoded value when `correctable` is high.
Readouts above 8 are outside the code: `inputs_valid` goes low (the
Python raises on them); the mod-9 arithmetic result for such inputs is
not part of the code's behaviour.

## What the code can and cannot correct

A 3-unit repetition code corrects exactly one fault, and this decoder
claims nothing more:

- No fault: all 9 clean triples pass through unchanged.
- One fault: all 216 injected single faults (9 values x 3 units x 8
  nonzero shifts) are corrected to the original triple.
- Two faults (1,728 injected trials over all 9 codewords): 1,512 are
  detected and reported uncorrectable; 216 alias onto a single-fault
  syndrome and are miscorrected to a wrong triple; 0 are silently
  returned as the original.
- Three faults (4,608 injected trials): 3,024 detected uncorrectable;
  1,584 aliased or clean-looking wrong triples; 0 returned as the
  original.

Multi-unit faults are therefore not corrected by this code. The
uncorrectable output exists so the layers above the decoder (the FSM
HOLD path, the Eight Laws gate) decide what happens next; the decoder
never guesses a value for a syndrome it cannot attribute to one unit,
except where a multi-fault pattern is indistinguishable from a single
fault, which no decoder for this code can avoid.

## Files

- `rtl/q9_qec_decoder.v` combinational syndrome decoder described above
- `rtl/q9_qec_correct_stage.v` registered stage that sits under the
  FSM CORRECT state: the FSM's `correct_enable` latches the decoded
  result and pulses `done`; the stage also exposes the
  `syndrome_nonzero` signal the FSM consumes at READOUT
- `tb/tb_q9_qec_decoder.v` directed checks plus an exhaustive dump of
  all 729 readout triples and exact double and triple fault counts
- `tb/tb_q9_qec_fsm_integration.v` the unmodified `q9_control_fsm`
  driving the correct stage end to end, faulty and clean readouts
- `test_q9_qec_rtl.py` pytest runner: drives iverilog and vvp, and
  cross-checks every RTL output against the Python decoder of record
  on the same inputs
- `RESULTS_LOG.md` exact counts from the recorded run
- `SHA256SUMS.txt` hashes of the tracked files in this folder

## Cross-check

The runner loads `chip_complete.py` from its original location and
compares, for all 729 possible readout triples, the RTL syndrome pair,
fault code, corrected triple, and corrected value against the Python
`syndrome` and `correct_single_shift`. Agreement: 729 of 729. The
injected-fault subsets agree 9 of 9 (no fault) and 216 of 216 (single
fault). The existing Q9 RTL benches still pass: `tb_q9_control_fsm`
prints Q9_CONTROL_FSM_PASS and `tb_u9_bridge` prints PASS tb_u9_bridge.

## Quickstart

```sh
python3 -m pytest -v sol-lattice/q9-qec-rtl-decoder-2026-12-31/test_q9_qec_rtl.py
```

Requires iverilog and vvp on the path, and numpy for the Python code
of record.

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
- [test_q9_qec_rtl.py](test_q9_qec_rtl.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
