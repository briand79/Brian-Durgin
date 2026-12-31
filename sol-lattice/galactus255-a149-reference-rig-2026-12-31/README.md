# Galactus-255 A149 reference rig, vendored — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

In `galactus255-option-c-cdc-2026-12-30`, the HIL test
`test_a149_reference_when_available` compares the in-test A149 CDC model
against the original A149 reference rig — but the rig file, `hil_rig.py`,
was never in the repository (it lived in Brian's local `D_OS_AI_HIL`
folder), so the test skipped on every run here. This package vendors the
reference rig so the test actually runs.

## What is here

- `hil_rig.py` — the A149 reference rig: `gray_encode`, `gray_decode`,
  `hamming_distance`, `TwoFlopSynchronizer` and `cdc_regression`, the five
  definitions the test extracts and executes. `cdc_regression()` runs the
  same 66 checks as the test's own model: 32 Gray-code round trips and 31
  unit-Hamming steps at depth 16, the two-flop synchronizer output sequence
  `[0, 1, 1, 0, 0, 1]` for inputs `(1, 1, 0, 0, 1, 1)`, the latency bound,
  and the Gray endpoint check. Invalid FIFO depths raise `Refused`.
- The Option C HIL test and its support files, copied unchanged from
  `galactus255-option-c-cdc-2026-12-30` (same flat layout), so the suite
  runs in place: `test_cdc_option_c_hil.py`, `cdc_sync.v`,
  `galactus255_board.v`, `galactus255_top.v`, `redteam_monitor.v`,
  `uart_bus_bridge.v`, `tb_cdc_option_c.v`, `tb_redteam_monitor.v`,
  `ecp5_evn.lpf`, `README_OPTION_C_2026-12-30.md`.

## Result

- Baseline, option-c package as filed: **24 passed, 3 skipped** — the A149
  reference test was one of the skips.
- This package: **25 passed, 2 skipped**, and
  `test_a149_reference_when_available` runs and passes: the vendored rig's
  `cdc_regression()` reports 66 checks, all passed, with synchronizer
  outputs `[0, 1, 1, 0, 0, 1]`, matching the in-test model exactly.
- The 2 remaining skips are layout-dependent in both packages (the
  full-project protected-logic hash check and the full-project RTL
  simulation, which need the complete project tree).

Evidence: `a149_reference_results_2026-12-31.log`,
`a149_reference_summary_2026-12-31.json`.

## Scope

Vendoring the rig is a paper/software step. The A149 CDC synchronizer
sign-off wording itself is unchanged and remains Brian's ruling, as does
everything about build mode: nothing here flashes hardware or changes the
Option C design files, which are byte-identical copies.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 15 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [a149_reference_results_2026-12-31.log](a149_reference_results_2026-12-31.log)
- [a149_reference_summary_2026-12-31.json](a149_reference_summary_2026-12-31.json)
- [cdc_sync.v](cdc_sync.v)
- [ecp5_evn.lpf](ecp5_evn.lpf)
- [galactus255_board.v](galactus255_board.v)
- [galactus255_top.v](galactus255_top.v)
- [hil_rig.py](hil_rig.py)
- [README.md](README.md)
- [README_OPTION_C_2026-12-30.md](README_OPTION_C_2026-12-30.md)
- [redteam_monitor.v](redteam_monitor.v)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_cdc_option_c.v](tb_cdc_option_c.v)
- [tb_redteam_monitor.v](tb_redteam_monitor.v)
- [test_cdc_option_c_hil.py](test_cdc_option_c_hil.py)
- [uart_bus_bridge.v](uart_bus_bridge.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
