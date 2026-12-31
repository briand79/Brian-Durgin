# A149 CDC Synchronizer Ruling — Options Package (2026-12-20)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Decision document for Brian Joseph Durgin's open ruling on clock-domain-crossing (CDC) synchronizers on built hardware, tied to the A149 AI OS Task D package (`D_OS_AI_HIL`) and the Galactus-255 / Sol Lattice FPGA prototype.

Status: signed off — Option C approved as final by Brian Durgin, 2026-12-31. No RTL or A149 code was changed.

## Files

- `CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.md` — the decision document: verified clock domains and crossings, Options A / B / C, comparison table, recommendation (Option C, hybrid tiered), sign-off checklist.
- `CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.pdf` — the same document rendered to PDF (5 pages).
- `README.md` — this overview.

## Verified sources

- `D_OS_AI_HIL/hil_rig.py` SHA-256 `e0652c286239991ca1b7da65ffb896cbcfc6f39809653ce9d591dc1ee6a2494c`: `cdc_regression()` re-run gives 66 checks, passed. A149 unittest suite: 40/40 passed.
- `/workspace/galactus_fpga/`: one internal clock domain, 12 MHz `clk12` through the PLL to a 48 MHz core. Asynchronous pin crossings are listed in the document.

## SHA-256

- CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.md `51d572d3e7f33fb8bd38779faa7f5812ec35c7c0ac4918bcc00e1d8417ed97a8`
- CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.pdf `fd61d0fc3f0cb54db3cf9801b29ca846cc5413aed1a50b7c532a7216acc4389c`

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

- [CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.md](CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.md)
- [CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.pdf](CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.pdf)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
