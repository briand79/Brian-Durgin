# Co-sim F1 status-bit fix (2027-01-02)

Design by Brian Durgin.

Paper and simulation only. No hardware was built, flashed, or ordered.

## What this package is

The design fix for finding **F1** of the full-stack co-simulation
(`galactus255-comega-chip-cosim-2027-01-01`, PR #153), made on the
2027-01-02 ruling of Brian Durgin: **"Change the design"** — a
host-commanded zeroize must set the zeroized latch that STATUS bit 4
reports.

F1, as filed: after a host-commanded crypto zeroize (CR_CMD 8) the
zeroize completed and verified inside the crypto engine (CR_STATUS
bit 18 zeroize-done and bit 17 zeroize-verified set, AEAD key-valid
clear, `sealed_o` dropped), but top-level STATUS bit 4 (ZEROIZED) read
0, because bit 4 is `rt_zeroized` — the red-team monitor's own latch,
which only its severe-tamper path set. The register map expects bit 4
to mean "this chip has been zeroized"; the host path never set it.

## The change

Three design files change; the same change is filed here under `rtl/`
and in place in the design-of-record packages.

- `galactus255-selfcontained-ci-2026-12-30/rtl/redteam_monitor.v` —
  new input `host_zeroize_done` (one-cycle pulse: a host-commanded
  crypto zeroize completed, done + verified). When it pulses, the
  monitor sets the same sticky `zeroized` latch its severe-tamper path
  sets. Nothing else in the monitor changes: the severe path, the
  freeze paths, the alert machinery and the clear semantics (the latch
  clears only when all-stop clears — operator chip + PIN + 7-of-11
  quorum, sensors quiet) are exactly as before. A host zeroize does
  **not** raise all-stop, does not freeze, and does not emit a zeroize
  pulse; it only records that a zeroize happened.
- `galactus255-top-aead-mldsa-2026-12-31/galactus255_top.v` (the
  PR #147 wired top) and
  `galactus255-selfcontained-ci-2026-12-30/rtl/galactus255_top.v` (the
  CI package's plain top) — both tops wire the new input from the
  crypto engine's completion outputs: `cr_zd & cr_zv` are levels that
  stay set until the next crypto command starts, so completion is
  edge-detected in the top into the one-cycle `host_zeroize_done`
  pulse. A zeroize that does not complete verified (`cr_zv` low)
  never pulses, so an incomplete or failed-verification zeroize
  cannot set the latch.
- `galactus255-selfcontained-ci-2026-12-30/REGISTER_MAP.md` — the
  STATUS section now states that bit 4 is set by either zeroize path
  and clears when all-stop clears.

The CI package testbench `tb/tb_redteam_monitor.v` connects the new
input (held 0) so the existing core regression is unchanged
(31 checks, as before).

No other STATUS bit or register changes meaning. No other design file
changes.

## Verification

Runner: `test_cosim_f1_fix.py` (this package). It re-runs the baselines
that must not move, a directed unit bench for the new input, and the
PR #153 co-simulation scenario unchanged against the fixed design.

Results of the 2027-01-02 verification run (logs and JSON in
`results/`):

- C runner: `PASS test_sol_runner checks=315` — 315/315, unchanged.
- Plane Base C tests: `PASS test_plane_base_omega checks=38` —
  38/38, unchanged.
- Board-top bench (PR #147 suite): 61/61 PASS
  (`test_top_aead_mldsa.py -k top_bench`, pytest exit 0;
  `results/board_top_bench_log_2027-01-02.txt`).
- Directed unit bench `tb_redteam_monitor_f1`: 16/16 PASS — the host
  pulse sets the latch with no all-stop, no freeze and no zeroize
  pulse; the latch is sticky; the all-stop clear clears a host-set
  latch; the severe-tamper and freeze paths behave as before.
- Full-stack co-simulation, PR #153 scenario unchanged: **steps 1–6
  PASS, 66/66 checks, driver exit 0.** Step 6's F1 check now reads
  `RD STATUS BIT 4 == 1` with STATUS raw `0x0000181c` (filed F1
  actual was raw `0x0000100c`, bit 4 = 0). A check-by-check diff of
  the run log against the filed PR #153 log shows exactly one verdict
  change — the F1 check, FAIL → PASS; the other 24 register/pin
  checks are verdict-identical, and the composed broadcast packet is
  byte-identical to the one filed in PR #153.
- CI package regression spot checks on the changed source set:
  `tb_redteam_monitor` 31/31 PASS (count unchanged, as filed) and
  `tb_galactus255_top` (CI package plain top) 53/53 PASS, with
  check lines identical to a pristine-tree run.

Note on the run: this host was shared with a parallel task, and the
board-top bench's wall-clock time exceeded the 3600 s subprocess cap
the runner inherits from PR #153, so the stages were executed
directly (same commands, same order) and the logs filed in
`results/`. The runner remains the canonical reproducer.

## Layout

- `rtl/` — the changed design files as filed here:
  `redteam_monitor.v`, `galactus255_top.v` (the wired top, from
  `galactus255-top-aead-mldsa-2026-12-31`),
  `galactus255_top_selfcontained_ci.v` (the CI package's plain top,
  renamed to sit beside the wired top) — each also changed in place in
  its design-of-record package.
- `REGISTER_MAP.md` — the updated register map (also updated in place
  in `galactus255-selfcontained-ci-2026-12-30`).
- `tb_redteam_monitor_f1.v` — directed unit bench for the new latch
  behaviour.
- `test_cosim_f1_fix.py` — the verification runner.
- `cosim/` — the PR #153 co-simulation harness (driver, bridge,
  scenario) copied unchanged; only the design packages it reads have
  changed.
- `results/` — run logs and the results JSON from the verification run.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 6 tracked files and 3 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [cosim/](cosim/README.md)
- [results/](results/README.md)
- [rtl/](rtl/README.md)

## Manifest

- [pkt_cosim_bcast.hex](pkt_cosim_bcast.hex)
- [README.md](README.md)
- [REGISTER_MAP.md](REGISTER_MAP.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_redteam_monitor_f1.v](tb_redteam_monitor_f1.v)
- [test_cosim_f1_fix.py](test_cosim_f1_fix.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
