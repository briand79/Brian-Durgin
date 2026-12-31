# RTL

- `q9_qec_decoder.v` combinational syndrome decoder for the Quantum
  Nine Prime 3-unit repetition code: syndrome pair mod 9, disagreeing
  unit identification, corrected triple and value, fault code, and
  correctable and inputs_valid flags. Behaviour matches
  `correct_single_shift` in the Python code of record
  (`chip_complete.py`, package `chip_complete_2026-12-19`).
- `q9_qec_correct_stage.v` registered stage that places the decoder
  under the CORRECT state of the unmodified `q9_control_fsm`: the FSM
  `correct_enable` output latches the decoded result and pulses done.

Paper and simulation only. No hardware was built or flashed.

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

- [q9_qec_correct_stage.v](q9_qec_correct_stage.v)
- [q9_qec_decoder.v](q9_qec_decoder.v)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
