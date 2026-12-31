# Testbenches

- `tb_q9_qec_decoder.v` directed checks (451 checks: no-fault
  passthrough, every single-unit fault with per-position syndrome
  values, out-of-range flag), an exhaustive dump of all 729 readout
  triples for the Python cross-check, and exact double and triple
  fault counts.
- `tb_q9_qec_fsm_integration.v` the unmodified `q9_control_fsm`
  driving `q9_qec_correct_stage` end to end on a faulty readout and a
  clean readout.

Run everything through the pytest runner in the package root:
`test_q9_qec_rtl.py`. Paper and simulation only.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [README.md](README.md)
- [tb_q9_qec_decoder.v](tb_q9_qec_decoder.v)
- [tb_q9_qec_fsm_integration.v](tb_q9_qec_fsm_integration.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
