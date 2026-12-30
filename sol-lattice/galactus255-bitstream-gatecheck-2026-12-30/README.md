# Galactus-255 Option C: ECP5-5G bitstream and post-synthesis gate check

Date: December 30, 2026 (America/Chicago)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Target: Lattice ECP5-5G LFE5UM5G-85F-8BG381C on the ECP5-5G Evaluation Board. The packed bitstream header carries the part string `LFE5UM5G-85F-8CABGA381` and device ID `0x81113043`.

Status: simulation, synthesis, place-and-route and bitstream packing only. No physical board was flashed or tested.

## Bitstream

| File | Bytes | SHA-256 |
|---|---:|---|
| galactus255_option_c_ecp5_85f.bit | 1,033,527 | 93c7d47a93b1639e92b5ea50d2c5a793f59552d4b4f2b8ed05b33d1d9ab9f5c4 |
| galactus255_option_c_ecp5_85f.svf | 2,185,886 | 9c87ad0cbf2586d5a56e3d33c59a8900d7c34c6957a0fbaed1b2df047dbd856a |

Packed with `ecppack --compress` (Project Trellis 1.4-94-g8e1feb3) from the Option C placed-and-routed text config (SHA-256 4213c529c5dfcd00507363ff43f2349960538350ef0564a6acdf5cc63ad7f186). The uncompressed bitstream would be 2,013,494 bytes.

Round trip: `ecpunpack` decoded the `.bit` (compressed bitstream, device ID 0x81113043, 13294 config frames) and `ecppack --compress` repacked that output to a `.bit` with the same SHA-256, byte-identical to the original.

## Timing and utilization (nextpnr-ecp5, seed 1, speed grade 8)

| Metric | Value |
|---|---|
| Core Fmax | 60.96 MHz (constraint 48 MHz, PASS) |
| TRELLIS_COMB | 41,223 / 83,640 |
| TRELLIS_FF | 25,701 / 83,640 |
| Yosys LUT4 | 32,643 |
| DP16KD | 37 / 208 |
| MULT18X18D | 2 / 156 |
| EHXPLLL | 1 / 4 |
| TRELLIS_IO | 83 / 205 |

## Post-synthesis netlist audit

`audit_post_synth_netlist.py` reads `synth/galactus255_ecp5.json` (SHA-256 b0908f8045e72bd0d993cabbbf0aca280d16f5a76a7e913207c4f7615e451553) and checks each Option C synchronizer structurally: stage count, distinct TRELLIS_FF per stage, series connection from the input pin, clock, reset connection, reset/set polarity, and the ASYNC_REG and syn_keep attributes.

Result: `SUMMARY sync FF 29/29, safety 36/36, overall PASS`

- cdc_sync_2ff: 2 of 2 instances intact (UART RX, 2 FF; ADC strobe capture, 2 FF)
- cdc_sync_3ff: 7 of 7 instances intact (glitch voltage, clock, temperature, tamper mesh, token MISO, token present, Sol strobe capture; 3 FF each)
- cdc_reset_sync: 4 of 4 async-set stages in series; the async clear is asserted exactly when rst_n is low or PLL lock is low; the last stage drives the core reset net (8,980 loads)
- cdc_strobe_capture: 2 of 2 intact (ADC: 20 data registers; Sol: 9 data registers, kept under consumer names; strobe_prev and valid_out present, edge detect fed by the synchronizer)
- 29 of 29 synchronizer flip-flops present, none merged away
- 36 of 36 safety, tamper and Eight Laws interlock checks intact, including red-team frozen, all-stop, zeroize, zeroized, alert status, Eight Laws frozen, grant, the 256-bit final-denied latch, deny/final/pass counters, cfg_refused, cfg_unlock, approval registers, sealed, and node_addr (8 FF, reset value 250)
- The red-team monitor has no synchronizers of its own in the board build because the board instantiates it with SENSORS_SYNCED=1 and feeds it the board-level 3FF outputs.

Run: `python3 audit_post_synth_netlist.py <galactus255_ecp5.json> <report.json>`

## Gate-level simulation

Yosys exported the synthesized JSON to gate-level Verilog. Yosys `share/yosys/ecp5/cells_sim.v` models LUT4, PFUMX, L6MUX21, CCU2C, TRELLIS_FF and TRELLIS_DPR16X4, but DP16KD is a black box there and EHXPLLL and MULT18X18D have no model, so `gate_sim/ecp5_gate_sim_models.v` adds behavioral models for those three.

Short-cycle check (`gate_sim/tb_gate_short_cycle.v`, 140 core cycles, no UART traffic): reset hold, reset release, ADC strobe, tamper mesh break, mesh restored.

- Gate-level netlist: `RESULT tb_gate_short_cycle pass=7 fail=0` (about 18 seconds)
- RTL reference: `RESULT tb_gate_short_cycle pass=7 fail=0`
- Sampled outputs match at every sample point. The only trace difference is led_n[7] (activity) and led_n[0] (heartbeat bit), which are X in RTL simulation and have defined power-up values in the gate netlist.

UART vectors (`gate_sim/tb_gate_board_vectors.v`: reset release, UART ID and VERSION reads, NOW_S write and readback, Sol 0 refusal with cfg_refused, tamper latch): RTL `RESULT tb_gate_board_vectors pass=15 fail=0`. The same testbench on the flattened gate netlist ran for about 30 minutes of CPU without finishing and was stopped. Full-chip flattened gate-level simulation at 115200 baud exceeds practical vvp runtime, so UART register R/W and Sol 0 refusal were not verified at gate level.

## Flashing (when a board is available and approved)

- Load to SRAM (volatile): `openFPGALoader -b ecp5_evn galactus255_option_c_ecp5_85f.bit`
- Write SPI flash (persistent): `openFPGALoader -b ecp5_evn -f galactus255_option_c_ecp5_85f.bit`
- ecpprog SRAM: `ecpprog -S galactus255_option_c_ecp5_85f.bit`
- ecpprog flash: `ecpprog galactus255_option_c_ecp5_85f.bit`
- SVF: play `galactus255_option_c_ecp5_85f.svf` over JTAG with an SVF player.

Verify the file SHA-256 against the table above before flashing.

## Files

- galactus255_option_c_ecp5_85f.bit, galactus255_option_c_ecp5_85f.svf
- bitstream_manifest_2026-12-30.json
- audit_post_synth_netlist.py, post_synth_netlist_audit_2026-12-30.json, post_synth_netlist_audit_2026-12-30.log
- ecpunpack_roundtrip.log
- gate_sim/: testbenches, ECP5 simulation models, short-cycle gate and RTL logs and traces, trace diff, RTL UART vector log

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 9 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [gate_sim/](gate_sim/README.md)

## Manifest

- [audit_post_synth_netlist.py](audit_post_synth_netlist.py)
- [bitstream_manifest_2026-12-30.json](bitstream_manifest_2026-12-30.json)
- [ecpunpack_roundtrip.log](ecpunpack_roundtrip.log)
- [galactus255_option_c_ecp5_85f.bit](galactus255_option_c_ecp5_85f.bit)
- [galactus255_option_c_ecp5_85f.svf](galactus255_option_c_ecp5_85f.svf)
- [post_synth_netlist_audit_2026-12-30.json](post_synth_netlist_audit_2026-12-30.json)
- [post_synth_netlist_audit_2026-12-30.log](post_synth_netlist_audit_2026-12-30.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
