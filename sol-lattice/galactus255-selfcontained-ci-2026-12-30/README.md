# Sol Lattice AI Omega Prime — Galactus-255 Hardened v2 Self-Contained RTL and CI Simulations

Date: December 30, 2026 (America/Chicago)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package is a 100% self-contained copy of the Galactus-255 Hardened v2 RTL tree, its testbenches, and the test-only provisioning vectors, so that a fresh clone of the repository can compile and run the chip and virtual board simulations with only Icarus Verilog installed. Nothing in this folder depends on any other directory.

## Contents

- `rtl/` — all 19 Hardened v2 RTL files, including the seven core files that earlier packages on GitHub did not carry (`aead_chacha20_poly1305.v`, `chacha20_core.v`, `g255_anchor_pk.vh`, `lms_verify.v`, `poly1305_core.v`, `sha256_stream.v`, `sol_lattice_aead_rx.v`) and the Hardened v2 `uart_bus_bridge.v` (inter-byte frame timeout) and `galactus_crypto.v` (continuous mid-session `tok_present` abort).
- `tb/` — `tb_hardening_v2.v` (Hardened v2 chip simulation), `tb_virtual_board_trace.v` (virtual board simulation), the 15 core regression testbenches, `token_model.vh`, and the supporting `.vh` files.
- `tb/vec/` — LMS known-answer vectors and `tb/vec/op/` test-only provisioning vectors (`keystore.hex`, `prov_sig.hex`, operator, vote, rogue, and packet fixtures).
- `REGISTER_MAP.md` — Galactus-255 register map.
- `logs/` — verified local simulation logs for the chip and virtual board.
- `SHA256SUMS.txt` — SHA-256 checksums for every other file in this package; verify from this folder with `sha256sum -c SHA256SUMS.txt`.
- `run_ci_sims.sh` — compiles and runs the simulations and exits non-zero on any compile error, simulation error, missed PASS count, or failure.

## Test-only provisioning vectors

Every file under `tb/vec/` is a non-secret, deterministic, test-only vector generated for simulation. The trust-anchor public key in `rtl/g255_anchor_pk.vh` is a test key. None of these files is a real key, PIN, or credential, and none may be used for deployment. Real keys belong only in physical hardware and offline encrypted storage, never in this repository.

## Running the simulations

Requires Icarus Verilog (`iverilog` and `vvp`). From this folder:

    bash run_ci_sims.sh --chip
    bash run_ci_sims.sh --board
    bash run_ci_sims.sh --all
    bash run_ci_sims.sh

- `--chip` compiles and runs `tb/tb_hardening_v2.v` and requires `RESULT tb_hardening_v2 pass=147 fail=0`.
- `--board` compiles and runs `tb/tb_virtual_board_trace.v` and requires `RESULT tb_virtual_board_trace pass=113 fail=0` (the result line also reports the simulated cycle count).
- `--all`, or no argument, runs the chip simulation followed by the virtual board simulation.
- `--core` optionally runs the 15 additional core regression testbenches (929 checks in total, 0 failures, red-team campaign defended 56/56). The GitHub Actions workflow does not run this optional mode.

Active simulation output is written to `build_sim/`. The saved verification logs remain in `logs/`.

Verified results for Sol Lattice AI Omega Prime:

- `logs/tb_hardening_v2.log`: 147 passed, 0 failed.
- `logs/tb_virtual_board_trace.log`: compiled with 0 errors in an isolated clean copy of this package; 113 passed, 0 failed.

## Change to the virtual board testbench copy

`tb/tb_virtual_board_trace.v` is identical to the virtual board package copy except for one line: the default provisioning root changed from `../galactus_fpga_option_c_2026-12-30` to `.`, so the testbench reads `tb/vec/op/keystore.hex` and `tb/vec/op/prov_sig.hex` from this folder. It runs here against the Hardened v2 RTL.

## GitHub Actions

The workflow `.github/workflows/galactus255-sim.yml` ("Galactus-255 Chip & Board Simulations") runs on pushes to `main`, on pull requests, and on manual dispatch. It starts two independent jobs in parallel, each on its own `ubuntu-latest` runner with a 45-minute timeout. Each job installs `iverilog`.

- `galactus255-chip-sim` runs `bash sol-lattice/galactus255-selfcontained-ci-2026-12-30/run_ci_sims.sh --chip`.
- `galactus255-board-sim` runs `bash sol-lattice/galactus255-selfcontained-ci-2026-12-30/run_ci_sims.sh --board`.

Place this package at `sol-lattice/galactus255-selfcontained-ci-2026-12-30/` in the repository.

Simulation only. No physical FPGA board has been flashed.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 3 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [logs/](logs/README.md)
- [rtl/](rtl/README.md)
- [tb/](tb/README.md)

## Manifest

- [README.md](README.md)
- [REGISTER_MAP.md](REGISTER_MAP.md)
- [run_ci_sims.sh](run_ci_sims.sh)
- [SHA256SUMS.txt](SHA256SUMS.txt)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
