# Galactus-255 Hardened v2 (December 30, 2026)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Simulation, synthesis, place-and-route, post-synthesis audit and bitstream packing only. No physical board has been flashed.

## What changed

1. UART inter-byte frame timeout (`uart_bus_bridge.v`). The fuzz suite found that a truncated UART write or a lone `R` left the bridge waiting for the rest of the frame until a full board reset (12/12 trials). v2 adds `parameter integer FRAME_TIMEOUT_BITS = 32`. While the parser waits for the next byte of a frame (waiting for the address, or waiting for write data) and no byte completes, it counts core clocks. After `CLKS_PER_BIT * FRAME_TIMEOUT_BITS` clocks the partial frame is dropped and the parser returns to IDLE, so the next clean read or write succeeds without a reset. The timeout scales with `CLKS_PER_BIT`, so it is 32 bit periods at both 115,200 baud and 4 Mbaud. States that transmit a reply are not timed, so normal replies are never cut off.

2. Continuous operator-token presence monitoring (`galactus_crypto.v`). The fuzz suite found that dropping `tok_present` mid-SPI did not abort an OP_AUTH session that had already started, because presence was checked only at the start. v2 checks the Option C 3-FF synchronized `tok_present` on every cycle while an OP_AUTH session is active: challenge build, SPI exchange, PIN hash and signature check. If it is low, the session aborts in that cycle: `spi_cs_n` goes high, `spi_sclk` and `spi_mosi` go idle low, the received PIN is cleared, result code 6 (aborted) is recorded, and `auth_pulse` is suppressed, so `cfg_unlock` is not granted. Re-inserting the token before the session would have ended does not rescue it. `galactus255_top.v` did not need a change.

## Verification (live runs)

- Existing 15 Option C testbenches: 929/929 checks passed, 0 failures (red-team campaign defended 56/56).
- `tb_hardening_v2.v`: 147/147 checks passed, 0 failures.
  - Truncated writes and lone `R` frames at 4 Mbaud: 12/12 recovered after the timeout without a reset; the next ID read and NOW_S write/read succeeded.
  - Same at 115,200 baud: 12/12 recovered without a reset.
  - Mid-session operator token hot-pulls: 10/10 aborted with result 6 and 0/10 `cfg_unlock` grants. Pull points were SCLK edges 2, 40, 150, 296, 600, 2000, 8000, 16000 and 20000, plus one pull after SPI ended while verification was still active. After each re-insertion a fresh OP_AUTH succeeded and granted `cfg_unlock` (10/10).
  - Regression: back-to-back UART reads/writes at both baud rates passed, writes with 20-bit inter-byte gaps (below the 32-bit timeout) passed at both baud rates, and a normal uninterrupted token session granted `cfg_unlock`.
- `test_cdc_option_c_hil.py`: 26 passed, 1 skipped, 0 failed. The skip is `test_a149_reference_when_available`, because the original A149 `hil_rig.py` is not present; the Option C baseline skips the same test. The protected-hash entry for `galactus_crypto.v` in this test was updated to the hardened v2 hash, since that file is intentionally changed (see `hil_test_hash_update.diff`).

## ECP5-5G synthesis and bitstream

- Device: LFE5UM5G-85F-8BG381C, constraints `constraints/ecp5_evn.lpf`, nextpnr-ecp5 seed 1, speed 8, 48 MHz constraint.
- TRELLIS_COMB 41,138 / 83,640; TRELLIS_FF 25,733 / 83,640.
- Core Fmax 62.67 MHz (PASS at 48 MHz).
- Post-synthesis netlist audit: 29/29 Option C CDC synchronizer flip-flops and 36/36 safety interlocks intact, overall PASS.
- `galactus255_hardened_v2_ecp5_85f.bit`: 1,039,508 bytes, SHA-256 `2b8cb2b1f1105ad80770d590807400f9917db6f920273f776bd16396ea228f35`.
- `galactus255_hardened_v2_ecp5_85f.svf`: 2,198,528 bytes, SHA-256 `8a7bc0b29661867e063e170059980abc89f28918bafc8ed022b469ae9ebc91a8`.
- `ecpunpack` then `ecppack --compress` round trip is byte-identical to the packed `.bit`.

## Files

- `uart_bus_bridge.v`, `galactus_crypto.v`: hardened RTL.
- `rtl_hardening_v2.diff`: diff against Option C.
- `tb_hardening_v2.v`: dedicated hardening testbench (run from the project root).
- `tb_hardening_v2.log`, `regression_15_testbenches_v2.log`, `regression_15_testbenches_summary.txt`, `test_cdc_option_c_hil_v2.log`: verification logs.
- `hardening_v2_summary_2026-12-30.json`: machine-readable summary.
- `nextpnr_ecp5_v2.log`, `nextpnr_ecp5_v2_report.json`, `synth_ecp5_stat.txt`, `galactus255_ecp5_v2.json`: synthesis and place-and-route outputs.
- `post_synth_netlist_audit_v2_2026-12-30.json` and `.log`: post-synthesis audit.
- `galactus255_hardened_v2_ecp5_85f.bit`, `.svf`, `bitstream_v2_manifest_2026-12-30.json`, `ecpunpack.log`.
- `SHA256SUMS.txt`: checksums of every file in this folder.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 22 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [bitstream_v2_manifest_2026-12-30.json](bitstream_v2_manifest_2026-12-30.json)
- [ecpunpack.log](ecpunpack.log)
- [galactus255_ecp5_v2.json](galactus255_ecp5_v2.json)
- [galactus255_hardened_v2_ecp5_85f.bit](galactus255_hardened_v2_ecp5_85f.bit)
- [galactus255_hardened_v2_ecp5_85f.svf](galactus255_hardened_v2_ecp5_85f.svf)
- [galactus_crypto.v](galactus_crypto.v)
- [hardening_v2_summary_2026-12-30.json](hardening_v2_summary_2026-12-30.json)
- [hil_test_hash_update.diff](hil_test_hash_update.diff)
- [nextpnr_ecp5_v2.log](nextpnr_ecp5_v2.log)
- [nextpnr_ecp5_v2_report.json](nextpnr_ecp5_v2_report.json)
- [post_synth_netlist_audit_v2_2026-12-30.json](post_synth_netlist_audit_v2_2026-12-30.json)
- [post_synth_netlist_audit_v2_2026-12-30.log](post_synth_netlist_audit_v2_2026-12-30.log)
- [README.md](README.md)
- [regression_15_testbenches_summary.txt](regression_15_testbenches_summary.txt)
- [regression_15_testbenches_v2.log](regression_15_testbenches_v2.log)
- [rtl_hardening_v2.diff](rtl_hardening_v2.diff)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [synth_ecp5_stat.txt](synth_ecp5_stat.txt)
- [tb_hardening_v2.log](tb_hardening_v2.log)
- [tb_hardening_v2.v](tb_hardening_v2.v)
- [test_cdc_option_c_hil_v2.log](test_cdc_option_c_hil_v2.log)
- [uart_bus_bridge.v](uart_bus_bridge.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
