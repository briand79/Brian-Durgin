# Flash-Fix Package

This dated package contains the corrected LPF, RTL sources, bitstream build
script, flash gate, package verifiers, tests, checksum manifest, and the
historical results in `FLASH_FIX_REPORT_2026-12-19.md`.

## Checks and build

- `make verify` checks LPF pins, package hashes, and the test suite. It expects
  the required FPGA build artifacts to exist.
- `make bit` rebuilds the bitstream and updates `SHA256SUMS`; it requires
  Yosys, nextpnr-ecp5, and ecppack.
- `make flash-dry-run` exercises the gated dry-run path and is documented to
  touch no hardware.
- `python3 -m unittest -v test_flash_fix` confirms the dry-run refuses safely
  when no bitstream has been built. Build artifacts are optional for the pin
  and gate tests; bitstream-specific checks skip until `make bit` is run.

## Hardware status

The report records that nothing was flashed or deployed. A real flash requires
both `MB1364_VERIFIED=1` after bench sign-off and `BRIAN_FLASH_ORDER=1` from
Brian, plus a verified bitstream and `FLASH_DRY_RUN=0`. Do not use the real
flash path without those approvals. See the report for the full gate sequence
and test history.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 3 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [constraints/](constraints/README.md)
- [rtl/](rtl/README.md)
- [scripts/](scripts/README.md)

## Manifest

- [FLASH_FIX_REPORT_2026-12-19.md](FLASH_FIX_REPORT_2026-12-19.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [SHA256SUMS](SHA256SUMS)
- [test_flash_fix.py](test_flash_fix.py)
- [verify_flash_package.py](verify_flash_package.py)
- [verify_lpf_pins.py](verify_lpf_pins.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
