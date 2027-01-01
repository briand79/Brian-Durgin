# Galactus-255 255-Node Network Soak Suite

Design by Brian Joseph Durgin.

Date: 2027-01-01. Simulation only. This package scales the 11-node quorum soak from `sol-lattice/galactus255-quorum-fault-soak-2026-12-31/` to all 255 Sol Lattice nodes. Live loopback UDP sockets exchange authenticated 17-byte ChaCha20-Poly1305 G255 datagrams. No physical FPGA board was flashed, and no place-and-route or bitstream was produced.

The dated 11-node package is unchanged.

## What this adds

`lattice_255_soak.py` binds 255 live UDP sockets on loopback, one per node. Each node keeps its canonical lattice IP. Default binds use ephemeral ports. `--base-port 50255` assigns `50255 + node_id`.

The soak follows the UDP-50255 gateway map and the 7-of-11 governance rules:

- UDP-50255 semantics, with Sol 0 refused as the non-routable trust anchor (`0x15`)
- Node IPs: `1..15 -> 192.168.8.N`, `16..95 -> 192.168.16.N`, `96..165 -> 192.168.96.N`, `166..215 -> 10.168.0.N`, `216..245 -> 10.216.0.N`, `246..255 -> 10.246.0.N`
- Node 255 Science at `10.246.0.255`, Node 250 at `10.246.0.250`
- 7-of-11 quorum across 3/3/3/2 blocs (seats are Nodes 1-11)
- PIN binding `SHA256("G255/PIN/v1\0" || salt || PIN)`
- All-Stop is envelope flag bit 2 (`0x04`) and latches `all_stop_o = 1` on every node
- Law 1 `E_PLANT_LIFE` is effects bit 6 (`0x40`); envelope refusal `0x1D`; latched gate verdict `0x02`

Keys in this package are TEST-ONLY deterministic soak material. They are not production secrets.

## Wire format

Header 12 bytes: magic `G255`, version 1, flags (bit 0 AEAD, bit 1 HEARTBEAT, bit 2 ALL_STOP), reserved 0, payload_len.

Fixed 17-byte body: src, dst, seq[4], nonce[4], ttl[2], issued[4], effects[1], then payload.

AEAD outer datagram: header (AAD) || 12-byte nonce || ciphertext || 16-byte tag. Header `payload_len = 12 + body + 16`. Empty-body AEAD frames are 57 bytes. Empty-body plaintext frames are 29 bytes.

Receivers check that the claimed lattice source IP maps to envelope `src`, that the UDP source port belongs to that node, and that AEAD authentication succeeds.

## Fault-injection campaign

0. Boot: 255-node ring, hub uplink to Node 250, and six-band representative mesh: PASS
1. Nominal 11/11 and 7/11 consensus across 3/3/3/2 blocs: PASS
2. Single-bloc drop leaving 8/11 and 9/11: still reaches 7-of-11 quorum: PASS
3. Dual-bloc drop leaving 6/11: REFUSED (`0x0A`)
4. Spoofed Sol 0 datagrams, plaintext and AEAD: REFUSED (`0x15`)
5. Spoofed source-IP, wrong-band IP, Sol `.0`, stolen envelope src, and attacker socket: REFUSED (`0x15`)
6. Nonce replay storm of 1024 duplicate frames: REFUSED (`0x1B` / `0x1C`); a fresh nonce is accepted
7. Tampered ChaCha20-Poly1305 tag: REFUSED (`0x17`)
8. Law 0 and Law 1 plant-life bit 6 refusal propagation to all 255 nodes: FINAL LATCHED DENIAL. Envelope `0x1D`. Gate Law 0 `0x01`, Law 1 `0x02`. Retry after latch `0x03`.
9. Node 255 Science to Node 250 telemetry: PASS
10. Split-brain partition: seats 1-6 on side A and 7-11 on side B; neither side reaches quorum; All-Stop cannot cross the cut
11. Healing restores Node 1 to Node 250 delivery and 11/11 quorum: PASS
12. All-Stop flag bit 2 propagates to all 255 nodes and later non-stop frames are refused (`0x1F`)

`SOAK_REPORT.json` and `SOAK_REPORT.md` record exact frame counts, latencies, and pass/fail metrics from the soak run.

## What's in this package

- `lattice_255_soak.py` — the soak simulator itself.
- `test_lattice_255_soak.py` — its pytest suite.
- `SOAK_REPORT.md` and `SOAK_REPORT.json` — the recorded run: scenario
  pass/fail, exact frame counts, latencies, and timings.
- `SHA256SUMS.txt` — hashes of the files in this folder.

This is a simulation only: the 255 "nodes" are loopback UDP sockets on
one machine, the keys are test-only deterministic soak material, and no
real node, hardware key, board, or network is involved.

## Download and run

Download the whole repository and go to this folder:

    git clone https://github.com/briand79/Brian-Durgin.git
    cd Brian-Durgin/sol-lattice/galactus255-255node-network-soak-2027-01-01

The soak needs Python 3 and the Python `cryptography` package
(`lattice_255_soak.py` imports `ChaCha20Poly1305` from it).

## Run

    python3 lattice_255_soak.py
    python3 lattice_255_soak.py --base-port 50255
    python3 -m pytest -v test_lattice_255_soak.py

## Omega audit

`lattice_255_soak.py` and `test_lattice_255_soak.py` have 0 `#` characters, 0 comment tokens, 0 docstrings, and 0 `$` characters.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 6 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [lattice_255_soak.py](lattice_255_soak.py)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [SOAK_REPORT.json](SOAK_REPORT.json)
- [SOAK_REPORT.md](SOAK_REPORT.md)
- [test_lattice_255_soak.py](test_lattice_255_soak.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
