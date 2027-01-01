# q9_phase_fault_correction_2026-12-19

This directory index lists tracked files and subfolders. Consult the linked files and project documentation for their purpose and status.

## Current input contract

Data and word symbols must be integers in `0..8`, including NumPy integers.
Booleans, strings, floating-point values (even `1.0`), nonfinite values and
out-of-range symbols are rejected rather than converted to different symbols.
The three-unit logical-state builder follows the same rule.

Phase-fault positions must be integers in `0..8` and exponents must be integers
that are nonzero modulo nine. Negative exponents retain their modulo-nine meaning.
The three-axis phase operator accepts only integer axes in `0..2`; it continues
to permit exponent zero as the identity, unlike explicit fault injection.
These guards do not change valid encoded-state or word-level correction arithmetic.

Focused regressions live in `test_q9_phase_fault.py` and run with pytest. The
historical `main()` script remains available for its full dated audit and result
file. See the [Q9 code guide](../README.md) for the combined test command.
Historical reports are not new validation results, and no physical chip is claimed.

## Contents

- [make_cheat_sheet.py](make_cheat_sheet.py)
- [MASTER_NOTE_Q9_PHASE_FAULT_2026-12-19.md](MASTER_NOTE_Q9_PHASE_FAULT_2026-12-19.md)
- [q9_phase_fault.py](q9_phase_fault.py)
- [Q9_PHASE_FAULT_CORRECTION_2026-12-19.md](Q9_PHASE_FAULT_CORRECTION_2026-12-19.md)
- [q9_phase_fault_report.json](q9_phase_fault_report.json)
- [test_q9_phase_fault.py](test_q9_phase_fault.py)
- [test_q9_phase_fault_results.json](test_q9_phase_fault_results.json)

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 8 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [make_cheat_sheet.py](make_cheat_sheet.py)
- [MASTER_NOTE_Q9_PHASE_FAULT_2026-12-19.md](MASTER_NOTE_Q9_PHASE_FAULT_2026-12-19.md)
- [q9_phase_fault.py](q9_phase_fault.py)
- [Q9_PHASE_FAULT_CORRECTION_2026-12-19.md](Q9_PHASE_FAULT_CORRECTION_2026-12-19.md)
- [q9_phase_fault_report.json](q9_phase_fault_report.json)
- [README.md](README.md)
- [test_q9_phase_fault.py](test_q9_phase_fault.py)
- [test_q9_phase_fault_results.json](test_q9_phase_fault_results.json)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
