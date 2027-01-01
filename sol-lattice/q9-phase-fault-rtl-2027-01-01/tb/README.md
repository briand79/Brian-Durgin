# Testbenches

- `tb_q9_phase_corrector.v` directed checks (153 checks: encoder
  directed values, clean passthrough, every single phase fault on
  the reference codeword with per-fault syndrome values, position
  and correction, directed detected and aliased cases, out-of-range
  flag), an ENC dump of all 6,561 data words and a VEC dump of all
  6,561 clean codewords for the Python cross-check, the exhaustive
  single-fault proof over every codeword (472,392 cases, checked
  inside the bench), and exact double and triple fault counts over
  the reference codeword.
- `tb_q9_phase_cosim.v` file-driven co-simulation bench: reads
  nine-symbol words from `vectors.txt` in the working directory
  and prints the full corrector output per word for comparison
  against the Python code of record.
- `tb_q9_phase_correct_stage.v` the registered correct stage
  benched directly: reset state, latch of a faulty readout with a
  one-cycle done pulse, latch of a clean readout, done falling
  when enable drops.

Run everything through the pytest runner in the package root:
`test_q9_phase_fault_rtl.py`. Paper and simulation only.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [README.md](README.md)
- [tb_q9_phase_correct_stage.v](tb_q9_phase_correct_stage.v)
- [tb_q9_phase_corrector.v](tb_q9_phase_corrector.v)
- [tb_q9_phase_cosim.v](tb_q9_phase_cosim.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
