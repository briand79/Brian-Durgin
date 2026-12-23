# Event Horizon GATE_07 Phase 5 — NbTiN-on-Carbon-Fiber 30 nm Casimir Stack

**Credit:** Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.  
**Date:** 2026-12-20  
**Gate Status:** `GATE_07` remains `OPEN_PHYSICAL_SOURCE_REQUIRED` (`HOLD_SOURCE_OPEN`).

## Package Manifest (6 Files)

1. `gate07_nbtin_cfrp_stack.py` — Omega-clean Python solver for the 5-layer EM transfer-matrix stack, cryo thermo-mechanical bowing (`300 K -> 4 K -> 20 mK`), and Casimir pull-in plate stiffness (`P_C = 1,605 Pa`, `k_crit/A = 2.14e11 N/m^3`).
2. `test_gate07_nbtin_cfrp.py` — Omega-clean pytest verification suite (28 tests covering EM residuals `< 1e-24`, energy conservation, London shielding, CFRP leakage, Phase 4 bulk convergence, cryo bow, Casimir pull-in safety factors, and hygiene rules).
3. `gate07_nbtin_cfrp_results_2026-12-20.json` — Full machine-readable sweep results (30 EM rows, 80 cryo-bow rows, 60 pull-in rows, leakage thresholds, and 5-layer BOM).
4. `gate07_nbtin_cfrp_summary.csv` — Compact tabular summary across EM, cryo-bow, and pull-in sections.
5. `GATE07_PHASE5_NBTIN_CFRP_SPEC.md` — Complete buildable hardware engineering specification.
6. `README.md` — Package overview and verification instructions.

## Run & Verify

```bash
python3 gate07_nbtin_cfrp_stack.py
pytest -v test_gate07_nbtin_cfrp.py
```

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

- [gate07_nbtin_cfrp_results_2026-12-20.json](gate07_nbtin_cfrp_results_2026-12-20.json)
- [gate07_nbtin_cfrp_stack.py](gate07_nbtin_cfrp_stack.py)
- [gate07_nbtin_cfrp_summary.csv](gate07_nbtin_cfrp_summary.csv)
- [GATE07_PHASE5_NBTIN_CFRP_SPEC.md](GATE07_PHASE5_NBTIN_CFRP_SPEC.md)
- [README.md](README.md)
- [test_gate07_nbtin_cfrp.py](test_gate07_nbtin_cfrp.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
