# Q9_CHIP_NEXT_LAYER_2026-12-19

This directory index lists tracked files and subfolders. Consult the linked files and project documentation for their purpose and status.

## Current input contract

The shift-fault model accepts integer data and word symbols in `0..8`,
including NumPy integers. It rejects booleans, strings, floating-point values
(even `1.0`), nonfinite values and out-of-range symbols instead of coercing them.
Fault positions must be integers in `0..8`; shift magnitudes and phase exponents
must be integers. Shifts retain modulo-nine semantics and must be nonzero mod
nine; the phase-only helper still permits a zero exponent as the identity.

Erasure recovery requires exactly nine cells and integer erased positions in
`0..8`. Declared erased cells may contain `None` because their values are ignored;
all other cells must be valid integer symbols. An undeclared `None` is an input
error, not an implicitly added erasure.

Focused regressions live in `test_q9_fault_qec.py` and run with pytest. The
historical `main()` script remains available for its full dated audit.
See the [Q9 code guide](../README.md) for the combined test command.
The dated report and master note remain historical records, not regenerated
results or physical-hardware claims.

## Contents

- [BOARD_BRINGUP_PAPER_CHECKLIST_2026-12-19.md](BOARD_BRINGUP_PAPER_CHECKLIST_2026-12-19.md)
- [MASTER_NOTE_2026-12-19.md](MASTER_NOTE_2026-12-19.md)
- [q9_fault_qec.py](q9_fault_qec.py)
- [Q9_FAULT_QEC_PAPER_2026-12-19.md](Q9_FAULT_QEC_PAPER_2026-12-19.md)
- [q9_fault_qec_report.json](q9_fault_qec_report.json)
- [test_q9_fault_qec.py](test_q9_fault_qec.py)

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [BOARD_BRINGUP_PAPER_CHECKLIST_2026-12-19.md](BOARD_BRINGUP_PAPER_CHECKLIST_2026-12-19.md)
- [MASTER_NOTE_2026-12-19.md](MASTER_NOTE_2026-12-19.md)
- [q9_fault_qec.py](q9_fault_qec.py)
- [Q9_FAULT_QEC_PAPER_2026-12-19.md](Q9_FAULT_QEC_PAPER_2026-12-19.md)
- [q9_fault_qec_report.json](q9_fault_qec_report.json)
- [README.md](README.md)
- [test_q9_fault_qec.py](test_q9_fault_qec.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
