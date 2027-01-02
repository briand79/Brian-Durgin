# results — F1-fix verification run (2027-01-02)

Outputs of the verification run for this package, produced by
`test_cosim_f1_fix.py` (stages executed directly; see the package
README's note on the run).

- `cosim_f1_fix_log_2027-01-02.txt` — the full-stack co-simulation run
  log: steps 1–6 PASS, `@@RESULT pass=66 fail=0`, with step 6's
  `CHECK RD STATUS BIT 4 == 1` passing at STATUS raw `0x0000181c`.
- `cosim_f1_fix_results_2027-01-02.json` — the run's results summary:
  baselines (C runner 315/315, Plane Base C tests 38/38, board-top
  bench 61/61), the directed unit bench (16/16) and the co-sim totals
  (66/66).
- `tb_redteam_monitor_f1_log_2027-01-02.txt` — the directed unit
  bench for the new `host_zeroize_done` input: 16/16 PASS.
- `board_top_bench_log_2027-01-02.txt` — the PR #147 board-top bench
  (`test_top_aead_mldsa.py -k top_bench`): 1 passed, exit 0 (61/61
  checks inside the bench).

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

- [board_top_bench_log_2027-01-02.txt](board_top_bench_log_2027-01-02.txt)
- [cosim_f1_fix_log_2027-01-02.txt](cosim_f1_fix_log_2027-01-02.txt)
- [cosim_f1_fix_results_2027-01-02.json](cosim_f1_fix_results_2027-01-02.json)
- [README.md](README.md)
- [tb_redteam_monitor_f1_log_2027-01-02.txt](tb_redteam_monitor_f1_log_2027-01-02.txt)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
