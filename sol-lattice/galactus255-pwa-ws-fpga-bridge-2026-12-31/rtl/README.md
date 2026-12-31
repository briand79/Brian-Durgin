# rtl

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This folder holds the Hardened v2 + A101 Galactus-255 board RTL, with the P1 Law 1 plant-life bit 6 update in `eight_laws_gate.v` and `sol_lattice_envelope.v`. The live WebSocket-to-FPGA bridge compiles these files with `tb_galactus255_cosim_bridge.v` so the Phone Simulator PWA can talk to a live Icarus Verilog `vvp` chip.

Read the parent [README.md](../README.md) for startup, the WebSocket and HTTP API, and the file list.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 20 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [aead_chacha20_poly1305.v](aead_chacha20_poly1305.v)
- [cdc_sync.v](cdc_sync.v)
- [chacha20_core.v](chacha20_core.v)
- [eight_laws_gate.v](eight_laws_gate.v)
- [g255_anchor_pk.vh](g255_anchor_pk.vh)
- [galactus255_board.v](galactus255_board.v)
- [galactus255_top.v](galactus255_top.v)
- [galactus_crypto.v](galactus_crypto.v)
- [ledger_hash_chain.v](ledger_hash_chain.v)
- [lms_verify.v](lms_verify.v)
- [poly1305_core.v](poly1305_core.v)
- [qubit_pulse_sequencer.v](qubit_pulse_sequencer.v)
- [README.md](README.md)
- [redteam_monitor.v](redteam_monitor.v)
- [sha256_core.v](sha256_core.v)
- [sha256_stream.v](sha256_stream.v)
- [sol_lattice_aead_rx.v](sol_lattice_aead_rx.v)
- [sol_lattice_envelope.v](sol_lattice_envelope.v)
- [sync_fifo.v](sync_fifo.v)
- [uart_bus_bridge.v](uart_bus_bridge.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
