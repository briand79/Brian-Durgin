# Event Horizon GATE_07 Phase 6: Lab Fabrication and Cryostat Measurement Plan

**Credit:** Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.  
**Date:** 2026-12-20  
**Gate Status:** `GATE_07` remains `OPEN_PHYSICAL_SOURCE_REQUIRED` (`HOLD_SOURCE_OPEN`). No hardware has been fabricated or measured; all laboratory gates are planned.

## Package Manifest (7 Files)

1. `gate07_phase6_lab_plan.py` - Omega-clean quantitative solver: fabrication tolerance sensitivity and hard limits, Bench A and Bench B RF/thermal link budgets, Casimir gap metrology, UHV ballistic check, negative-control temperature sweep, and acceptance gates. Imports the Phase 5 solver read-only.
2. `test_gate07_phase6_lab_plan.py` - Omega-clean pytest suite covering anchors, tolerances, link budgets, metrology, acceptance gates, credit, separation and hygiene.
3. `gate07_phase6_lab_budget_2026-12-20.json` - Full machine-readable budget and sensitivity output.
4. `gate07_phase6_acceptance_gates_2026-12-20.csv` - Hard GATE_07 acceptance gates (Pass/Fail table, all lab gates planned).
5. `GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.md` - Complete lab run-sheet: fabrication traveller, cooldown, purge, calibration and measurement procedures, expected results, failure modes, acceptance criteria.
6. `GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.pdf` - PDF rendering of the lab run-sheet.
7. `README.md` - Package overview, verification instructions and checksums.

## Anchors

Phase 5 NbTiN-on-CFRP stack (read-only): 5.0 mm M55J/cyanate-ester CFRP, 50 um CMP fused-silica buffer (R_q 0.20 nm), 1000 nm NbTiN mirror, 30.0 nm UHV Casimir gap, passive patterned front sheet. Bench A 6.0 GHz / 20 mK: R_sq 449.99 Ohm/sq, C_sq 2.434 nF, Q 17,286. Bench B 413.8 GHz / 4 K: R_sq 641.85 Ohm/sq, C_sq 0.5106 pF, Q 250.1. 6 GHz at 4 K is the negative control. Phase 4 rule: dry N2 purge only in the outer transfer/load-lock chamber; the 30 nm cavity stays under UHV.

## Test Summary

pytest result: 34 passed in 0.07s. Omega hygiene: 0 comments, 0 docstrings, 0 $ characters in both .py files. Strict separation: 0 forbidden references.

## Run and Verify

```bash
python3 gate07_phase6_lab_plan.py
pytest -v test_gate07_phase6_lab_plan.py
```

The solver reads the Phase 5 directory `/workspace/event_horizon_gate07_phase5_nbtin_cfrp_2026-12-20` without writing to it.

## SHA-256 Checksums

```
c446a9dce33c93b718be47f16c4c11e61eec143b2e36359fe026c4bd3c7b42ad  gate07_phase6_lab_plan.py
5531fd0257eb34191b4dad115fcfce01710198f5318086fae1ec0349d0f8fdd2  test_gate07_phase6_lab_plan.py
642fed4a7d4c1873a407a71d3f76cfcb2ccad3adefd3ce6969318deaf90fd3ba  gate07_phase6_lab_budget_2026-12-20.json
9ccd9813ec44cc834c709fe4255c1933cd9b1e1af71c54db51dea12a7b633c32  gate07_phase6_acceptance_gates_2026-12-20.csv
5d14121215cc1cfe2e31b4edf96787acf95bde29e8a014d8065e4e9b75e5a65b  GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.md
63d35a37b9c6a133648f3dc8ddc28f6dd6d235ee03b93f89b7ac7bbc3079b5d9  GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.pdf
```

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [gate07_phase6_acceptance_gates_2026-12-20.csv](gate07_phase6_acceptance_gates_2026-12-20.csv)
- [gate07_phase6_lab_budget_2026-12-20.json](gate07_phase6_lab_budget_2026-12-20.json)
- [GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.md](GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.md)
- [GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.pdf](GATE07_PHASE6_LAB_FABRICATION_AND_CRYOSTAT_PLAN.pdf)
- [gate07_phase6_lab_plan.py](gate07_phase6_lab_plan.py)
- [README.md](README.md)
- [test_gate07_phase6_lab_plan.py](test_gate07_phase6_lab_plan.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
