# Galactus-255 11-Node Quorum and Fault-Injection Network Soak Suite

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Date: 2026-12-31. Simulation only. This package runs a local UDP soak of the Galactus-255 quorum seats. No physical FPGA board was flashed, and no place-and-route or bitstream was produced.

## What this adds

`quorum_fault_soak.py` binds thirteen live UDP sockets on loopback: quorum Nodes 1-11, Node 250, and Node 255 Science. Each socket exchanges the canonical 17-byte G255 body inside ChaCha20-Poly1305 datagrams. Default binds use ephemeral ports. `--base-port 50255` assigns `50255 + node_id` so the lattice UDP-50255 numbering stays configurable.

The soak follows the PR 90 gateway map and the PR 98 P1 rules:

- UDP-50255 semantics, with Sol 0 refused as the non-routable trust anchor
- Node IPs: `1..15 -> 192.168.8.N`, `16..95 -> 192.168.16.N`, `96..165 -> 192.168.96.N`, `166..215 -> 10.168.0.N`, `216..245 -> 10.216.0.N`, `246..255 -> 10.246.0.N`
- Node 255 Science at `10.246.0.255`, Node 250 at `10.246.0.250`
- 7-of-11 quorum across 3/3/3/2 blocs (seats are Nodes 1-11)
- PIN binding `SHA256("G255/PIN/v1\0" || salt || PIN)`
- All-Stop is envelope flag bit 2 (`0x04`) and latches `all_stop_o = 1`

## Wire format

Header 12 bytes: magic `G255`, version 1, flags (bit 0 AEAD, bit 1 HEARTBEAT, bit 2 ALL_STOP), reserved 0, payload_len.

Fixed 17-byte body: src, dst, seq[4], nonce[4], ttl[2], issued[4], effects[1], then payload.

AEAD outer datagram: header (AAD) || 12-byte nonce || ciphertext || 16-byte tag. Header `payload_len = 12 + body + 16`. Empty-body AEAD frames are 57 bytes. Empty-body plaintext frames are 29 bytes.

## Fault-injection campaign

1. Nominal 11/11 and 7/11 consensus across 3/3/3/2 blocs: PASS
2. Single-bloc drop leaving 8/11 and 9/11: still reaches 7-of-11 quorum: PASS
3. Dual-bloc drop leaving 6/11: REFUSED (`0x0A`)
4. Spoofed Sol 0 datagrams, plaintext and AEAD: REFUSED (`0x15`)
5. Replay of a duplicate nonce/counter: REFUSED (`0x1B` / `0x1C`)
6. Tampered ChaCha20-Poly1305 tag: REFUSED (`0x17`)
7. Law 0 denial and Law 1 plant-life bit 6 (`E_PLANT_LIFE`): FINAL LATCHED DENIAL. Envelope code `0x1D`. Gate codes Law 0 `0x01`, Law 1 plant-life `0x02`. An 11/11 quorum cannot override the latch.
8. Mid-SPI smart-card pull (`tok_present = 0`): IMMEDIATE ABORT, result 6
9. Node 255 Science to Node 250 telemetry accepted; All-Stop flag bit 2 propagates across all active nodes and latches `all_stop_o = 1`

A boot mesh of authenticated frames among the thirteen nodes runs first so the campaign records more than 200 live UDP AEAD frames.

## What's in this package

- `quorum_fault_soak.py` — the soak simulator itself.
- `test_quorum_fault_soak.py` — its pytest suite.
- `SOAK_REPORT.json` — the machine-readable result of the recorded run:
  scenario pass/fail, frame counts, node bind ports, and timings.
- `SHA256SUMS.txt` — hashes of the files in this folder.

This is a simulation only: the nodes are loopback UDP sockets on one
machine, and no real node, hardware key, board, or network is involved.

## Download and run

Download the whole repository and go to this folder:

    git clone https://github.com/briand79/Brian-Durgin.git
    cd Brian-Durgin/sol-lattice/galactus255-quorum-fault-soak-2026-12-31

The soak needs Python 3 and the Python `cryptography` package
(`quorum_fault_soak.py` imports `ChaCha20Poly1305` from it).

## Run

    python3 quorum_fault_soak.py
    python3 quorum_fault_soak.py --base-port 50255
    python3 -m pytest -v test_quorum_fault_soak.py

`SOAK_REPORT.json` is the machine-readable result: scenario pass/fail, frame counts, node bind ports, and timings.

## Omega audit

`quorum_fault_soak.py` and `test_quorum_fault_soak.py` have 0 `#` characters, 0 comment tokens, 0 docstrings, and 0 `$` characters.

Status: staged for a GitHub pull request; not merged.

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

- [quorum_fault_soak.py](quorum_fault_soak.py)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [SOAK_REPORT.json](SOAK_REPORT.json)
- [test_quorum_fault_soak.py](test_quorum_fault_soak.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
