# rtl — the changed design files as filed in this package

Copies of the three design files changed by the F1 fix, identical to
the versions changed in place in their design-of-record packages:

- `redteam_monitor.v` — the red-team monitor with the new
  `host_zeroize_done` input; design of record in
  `galactus255-selfcontained-ci-2026-12-30/rtl/`.
- `galactus255_top.v` — the PR #147 wired top with the completion
  edge detector and the new monitor connection; design of record in
  `galactus255-top-aead-mldsa-2026-12-31/`.
- `galactus255_top_selfcontained_ci.v` — the self-contained CI
  package's plain top with the same wiring, renamed to sit beside the
  wired top (module name unchanged); design of record in
  `galactus255-selfcontained-ci-2026-12-30/rtl/`.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [galactus255_top.v](galactus255_top.v)
- [galactus255_top_selfcontained_ci.v](galactus255_top_selfcontained_ci.v)
- [README.md](README.md)
- [redteam_monitor.v](redteam_monitor.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
