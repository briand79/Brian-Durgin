# Galactus-255 hardening follow-through (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package implements all six recommendations from the PR 107 `SECURITY_AUDIT_AND_HARDENING_REPORT.md` (package `galactus255-security-fuzz-hardening-2026-12-31`). Affected components are copied into this package and patched here, following the repository pattern; the original source folders on `main` and on the PR 105 branch are unchanged. Simulation and host-side tests only. No physical board was used. No real keys, secrets, or keystores are included.

## Recommendations

1. Live WebSocket bridge: exact Origin allowlist, missing Origin rejected, masked frames required, payload cap, per-peer rate limit — `bridge/`
2. UDP gateway: ChaCha20-Poly1305 tag verification, nonce replay protection, and source IP binding before forwarding — `gateway/`
3. Phone simulator Eight Laws bit 6 aligned with the P1 `E_PLANT_LIFE` verdict `0x02` — `phone-sim/`
4. LMS cryptographic verification stays on the operator chip; structural 2,512-byte checks added before SPI reply assembly — `iso7816/`
5. IPv4 options: strict default applied — the Ethernet parser requires IHL = 5 and rejects IPv4 options — `gateway/` (Brian's to reverse)
6. Ethernet-gateway envelope RTL aligned with the P1 bit-6 Law 1 refusal — `gateway/rtl_support/`

## Deliverables

- `FOLLOWTHROUGH_REPORT.md` per-item account, design decisions, and exact test counts
- `test_hardening_followthrough.py` new pytest suite for the six recommendations
- `tb_hardening_followthrough.v` new Icarus Verilog bench for recommendations 5 and 6
- `hardened_ws_udp_guards.py`, `test_full_stack_security_fuzz.py`, `tb_full_stack_fuzz.v` the PR 107 suite, carried unchanged so it runs from this package root
- `bridge/`, `gateway/`, `phone-sim/`, `iso7816/` patched component copies, each with its own test suite
- `SHA256SUMS.txt` hashes of the tracked files in this folder

## Quickstart

```sh
python3 -m pytest -v sol-lattice/galactus255-hardening-followthrough-2026-12-31/test_hardening_followthrough.py
python3 -m pytest -v sol-lattice/galactus255-hardening-followthrough-2026-12-31/test_full_stack_security_fuzz.py
iverilog -g2005 -o /tmp/tb_ft.vvp \
  sol-lattice/galactus255-hardening-followthrough-2026-12-31/tb_hardening_followthrough.v \
  sol-lattice/galactus255-hardening-followthrough-2026-12-31/gateway/sol_lattice_eth_udp_rx.v \
  sol-lattice/galactus255-hardening-followthrough-2026-12-31/gateway/rtl_support/sol_lattice_envelope.v
vvp /tmp/tb_ft.vvp
```

Status: staged for a GitHub pull request; not merged.

## Record alignment

- Command nodes 1–15: 1 Ecology 1, 2 Ecology 2, 3 Ecology 3, 4 Engineering 1, 5 Engineering 2, 6 Indigenous Steward 1, 7 Indigenous Steward 2, 8 Agriculture 1, 9 Agriculture 2, 10 Ethics, 11 At-Large — these 11 vote; quorum is 7-of-11 and no bloc holds over 3 seats. Posts 12–15 hold no quorum vote: 12 All-Stop Authority, 13 Ledger Anchor, 14 Cage Watch, 15 Succession Watch.
- Bands: Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration 166–215, Protection 216–245, Science 246–255. Act 0 is Sol and is never routable; Act 256 is loopback.
- Admission (board-top ruling, 2026-12-31): a datagram is admitted only when BOTH the AEAD verdict AND the ML-DSA-87 verdict pass. Modeled verdicts in this package are simulation only — no real ML-DSA cryptography runs here.
- Naming: SOL Lattice, Plane, Quantum Nine Prime, Plane Base Omega, Plane Omega Prime are the current names for these systems.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 8 tracked files and 4 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [bridge/](bridge/README.md)
- [gateway/](gateway/README.md)
- [iso7816/](iso7816/README.md)
- [phone-sim/](phone-sim/README.md)

## Manifest

- [FOLLOWTHROUGH_REPORT.md](FOLLOWTHROUGH_REPORT.md)
- [hardened_ws_udp_guards.py](hardened_ws_udp_guards.py)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_full_stack_fuzz.v](tb_full_stack_fuzz.v)
- [tb_hardening_followthrough.v](tb_hardening_followthrough.v)
- [test_full_stack_security_fuzz.py](test_full_stack_security_fuzz.py)
- [test_hardening_followthrough.py](test_hardening_followthrough.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
