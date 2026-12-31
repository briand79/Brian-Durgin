# ISO 7816-4 Response Chaining Smart-Card-to-SPI Bridge (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package adds ISO 7816-4 response chaining on top of the P1 SLCR-1 smart-card-to-SPI bridge in `sol-lattice/galactus255-p1-cleanup-2026-12-30/`. The P1 originals are unchanged. Simulation and mock cards are the CI path. A physical PC/SC USB reader is used when `pyscard` and an ID chip are attached.

## Why chaining is required

One SLCR-1 frame carries at most 512 payload bytes. A full HSS/LMS signature is 2,512 bytes. After the 8-byte PIN is prepended, the card APDU body is 2,520 bytes, which cannot fit in a single frame. The P1 bridge still covers the 400-byte single-frame case. This bridge reassembles the rest.

## Frame and APDU rules

- SLCR-1 host frames start with `0xA5`. Reader frames start with `0x5A`. CRC-16/CCITT-FALSE, check value `0x29B1`.
- Each XFER payload is the APDU response: data bytes followed by SW1 SW2. Payload length stays at or below 512, so each chained data chunk is at most 510 bytes.
- A 2,520-byte PIN-plus-signature body therefore arrives as five frames: 512 + 512 + 512 + 512 + 482 payload bytes, carrying 510 + 510 + 510 + 510 + 480 data bytes. The signature itself is 2,512 bytes. Intermediate frames end with `SW1 = 0x61`. The last frame ends with `SW = 0x9000`.
- `SW2` is the remaining byte count, or `0x00` when more than 255 bytes remain.
- Continuation uses GET RESPONSE `00 C0 00 00 Le`.
- Reassembled APDU data is capped at 4,096 bytes. A maximum of 16 frames stops an infinite `0x61` loop.
- SPI mode-0 reply remains `0x5A`, PIN[8], siglen[2] big-endian, signature.
- PIN binding remains SHA256(`G255/PIN/v1\0` || salt || PIN). A wrong PIN is refused.

## Card presence

`tok_present` is checked before every frame. If the operator card is pulled on frame 1, 2, 3, 4, or 5, the bridge aborts the SPI transaction, zeroes the partial signature buffer, sets `tok_present = 0`, and returns a card-pull abort error.

## Reader adapters

`MockSmartCard` is the CI and launcher path. `PcscReaderAdapter` wraps a `pyscard` connection. `select_reader` uses a live PC/SC reader when one is present and otherwise keeps the mock.

## Run

```sh
python3 slcr1_iso7816_chained_bridge.py
python3 -m pytest -v test_iso7816_chaining.py
sha256sum -c SHA256SUMS.txt
```

The unified launcher entry `iso7816-bridge` runs the mock 2,512-byte demonstration.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

## Hardening follow-through (2026-12-31)

This copy carries recommendation 4 of the PR 107 audit report. LMS cryptographic verification stays on the operator chip; nothing here verifies LMS signatures. `ChainedCardSpiBridge` accepts `require_lms_structure=True`: on that path the host runs the structural 2,512-byte HSS/LMS checks (level count, per-level q range, OTS and LMS type IDs, exact total length) after the PIN and binding gates and before any SPI reply is assembled, and a structurally invalid signature raises with zero sessions recorded. The default keeps the legacy behavior so the existing suites are unchanged. See the package `FOLLOWTHROUGH_REPORT.md` for test counts.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [README.md](README.md)
- [slcr1_iso7816_chained_bridge.py](slcr1_iso7816_chained_bridge.py)
- [test_iso7816_chaining.py](test_iso7816_chaining.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
