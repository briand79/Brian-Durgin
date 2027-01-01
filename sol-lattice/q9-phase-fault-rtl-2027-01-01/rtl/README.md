# RTL

- `q9_phase_syndrome.v` combinational syndrome for the Quantum
  Nine Prime nine-unit product code: the three row sums and three
  column sums mod 9 of a nine-symbol word, plus `syndrome_zero` and
  `inputs_valid`. The same sums are the shift syndrome in the
  computational basis and the dual syndrome in the Fourier-decoded
  basis. Behaviour matches `syndrome` in the Python code of record
  (`q9_phase_fault.py`, package
  `q9_phase_fault_correction_2026-12-19`).
- `q9_phase_corrector.v` combinational single phase-fault
  corrector: corrected word, status code (0 clean, 1 corrected,
  2 detected uncorrectable), fault position, correction value, and
  correctable and inputs_valid flags. Behaviour matches the
  word-level core of `correct_phase_state` in the Python code of
  record.
- `q9_phase_encode.v` combinational product-code encoder: four
  data symbols to the nine-symbol codeword, matching `encode` in
  the Python code of record.
- `q9_phase_correct_stage.v` registered stage wrapping the
  corrector: `correct_enable` latches the decoded result and
  pulses done, and the combinational `syndrome_nonzero` signal is
  exposed for any control layer that consumes it at readout.

Paper and simulation only. No hardware was built or flashed.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 5 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [q9_phase_correct_stage.v](q9_phase_correct_stage.v)
- [q9_phase_corrector.v](q9_phase_corrector.v)
- [q9_phase_encode.v](q9_phase_encode.v)
- [q9_phase_syndrome.v](q9_phase_syndrome.v)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
