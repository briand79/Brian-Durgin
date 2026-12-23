# Gateway board fixes — 2026-12-19

Brian Joseph Durgin — design, laws, architecture and rulings.
Implementation under his orders, open source under his name.
Hardware CERN-OHL-S v2 · Documents CC BY 4.0 · Code MIT.

Paper/simulation only. No movie. Nothing ordered, manufactured,
flashed, wired, measured or deployed. Keys USER_SUPPLY, hardware-born only.

## Holes fixed on paper, actual code

- Ethernet/LwIP path: Ethernet II, ARP, IPv4, UDP checksums,
  DHCP client state machine, RMII descriptor-ring model
  (`board_fixes.py`, `firmware/board_fixes.c`). This is the
  packet/netif layer LwIP sits on; no live PHY/MAC proven.
- WireGuard data plane: X25519, ChaCha20-Poly1305 AEAD
  (RFC 8439 vector verified), transport header, cryptokey
  routing by AllowedIPs, 2048-packet replay window, Noise
  IKpsk2 prologue hash. Session keys USER_SUPPLY; handshake
  against a real peer not proven.
- USB/Nitrokey: USB descriptor parser, CCID bulk framing,
  OpenPGP select/get-data APDUs, CTAPHID packetisation.
  Transport is a callback; no real key spoken to.
- SE050: T=1-style I2C framing with checksum, select,
  write/read/delete binary object, get-random APDU builders.
  Applet behaviour on real silicon not proven.
- KiCad ERC/DRC paper check: `kicad_check()` run on the
  2026-12-19 interconnect package — 77 schematic labels,
  77 PCB nets, 0 errors. Warnings remain: no symbols, so ERC
  cannot prove pin electrical types; no footprints, so DRC
  cannot prove pad clearance. KiCad itself is not installed
  here, so real ERC/DRC still has not run. Not fabrication-ready.

## Tests

On a sanitizer-capable toolchain, `./run_tests.sh` runs 8 Python tests
and the C host test (-Wall -Wextra -Werror, ASan/UBSan).

On toolchains without sanitizer runtimes, run `SANITIZERS= ./run_tests.sh`
for the same C checks without ASan/UBSan instrumentation.

Windows/MSYS2 validation on 2026-12-21 passed all 8 Python tests and the C
host checks with that sanitizer-free fallback. The instrumented C build was
not run because the installed toolchain lacks `-lasan` and `-lubsan`.

## Still next, cannot be papered

Boards in hand, wiring, flashing, hardware-born keys, real
nodes, live Ethernet/WireGuard/USB/SE050 proof, KiCad ERC/DRC
in KiCad, fabrication, deployment, independent audit.
WireGuard subnet of record: 10.99.0.0/16. The retired 10.255.0.0/16
range is no longer of record.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 3 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [firmware/](firmware/README.md)
- [kicad/](kicad/README.md)
- [tests/](tests/README.md)

## Manifest

- [board_fixes.py](board_fixes.py)
- [README.md](README.md)
- [run_tests.sh](run_tests.sh)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
