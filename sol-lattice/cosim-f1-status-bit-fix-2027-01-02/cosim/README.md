# cosim — full-stack co-simulation harness (F1-fix re-run)

The PR #153 full-stack co-simulation harness, copied unchanged from
`galactus255-comega-chip-cosim-2027-01-01` for the F1-fix re-run: the
C Omega core driving the Verilated Galactus-255 wired top through the
bridge, executing `scenario.txt` end to end.

- `Makefile` — builds the C core library objects, the Verilated chip
  models and the `cosim_main` driver into `build/`. Its inputs are
  read-only: the Plane Base Omega C package, the self-contained CI
  package (RTL + vectors), the C1 ML-DSA-87 package, the PR #147 wired
  top package and the Q9 advisory package. Only the design packages
  have changed since PR #153 (the F1 fix); the harness has not.
- `scenario.txt` — the six-step scenario, unchanged from PR #153,
  including step 6's `CHECK RD STATUS BIT 4 == 1` (the F1 check).
- `src/` — the scenario driver (`cosim_main.cpp`), the chip bridge
  (`chip_bridge.h` / `chip_bridge.cpp`), the operator-token model
  (`token_model.h`) and the host-side AEAD (`aead.h`). See
  `src/README.md`.

Run the full verification from the package root with
`test_cosim_f1_fix.py`; it builds this harness, executes the scenario
and files the log and results JSON under `../results/`.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [src/](src/README.md)

## Manifest

- [Makefile](Makefile)
- [README.md](README.md)
- [scenario.txt](scenario.txt)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
