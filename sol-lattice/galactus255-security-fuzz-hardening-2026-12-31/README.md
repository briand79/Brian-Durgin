# Galactus-255 six-surface red-team fuzzing and green-team hardening (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package audits, fuzzes, and hardens six Sol Lattice AI Omega Prime / Galactus-255 surfaces. Original folders on `main` and the read-only reference branches for the WebSocket bridge and ISO 7816 chaining package are unchanged. Simulation and host-side tests only. No physical board was used. No real keys, secrets, or keystores are included.

## Surfaces

1. WebSocket bridge Origin/CORS, frames, JSON, flood limits, and error handling
2. UDP-50255 gateway envelopes, AEAD tags, replay, rate limits, node IDs, and spoofed IPs
3. ECP5-5G RMII Ethernet / IPv4 / UDP RTL parser
4. ISO 7816-4 response chaining and 2,512-byte HSS/LMS signature blobs
5. 17-byte binary wire codec and Eight Laws RTL gate
6. Phone simulator PWA and Android WebView

## Deliverables

- `hardened_ws_udp_guards.py` green-team defensive guards
- `test_full_stack_security_fuzz.py` master pytest fuzz suite
- `tb_full_stack_fuzz.v` Icarus Verilog fuzz testbench
- `SECURITY_AUDIT_AND_HARDENING_REPORT.md` findings, counts, and reproduce commands
- `SHA256SUMS.txt` hashes of the tracked files in this folder

## Quickstart

```sh
python3 -m pytest -v sol-lattice/galactus255-security-fuzz-hardening-2026-12-31/test_full_stack_security_fuzz.py
iverilog -g2005 -o /tmp/tb_full_stack_fuzz.vvp \
  sol-lattice/galactus255-security-fuzz-hardening-2026-12-31/tb_full_stack_fuzz.v \
  sol-lattice/galactus255-eth-udp-gateway-2026-12-30/sol_lattice_eth_udp_rx.v \
  sol-lattice/galactus255-p1-cleanup-2026-12-30/eight_laws_gate.v \
  sol-lattice/galactus255-p1-cleanup-2026-12-30/sol_lattice_envelope.v
vvp /tmp/tb_full_stack_fuzz.vvp
cd sol-lattice/galactus255-security-fuzz-hardening-2026-12-31
sha256sum -c SHA256SUMS.txt
```

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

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

- [hardened_ws_udp_guards.py](hardened_ws_udp_guards.py)
- [README.md](README.md)
- [SECURITY_AUDIT_AND_HARDENING_REPORT.md](SECURITY_AUDIT_AND_HARDENING_REPORT.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_full_stack_fuzz.v](tb_full_stack_fuzz.v)
- [test_full_stack_security_fuzz.py](test_full_stack_security_fuzz.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
