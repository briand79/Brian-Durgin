# Brian-Durgin

Plane Omega Prime (whole system): Sol Lattice / The Plane, Quantum Nine Prime chip, Plane Base Omega OS, Galactus Eight Laws branch. Plus Event Horizon engine/ship and Bitcoin information.

Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok.

Honest status: software, formulas, design and simulation are done/tested where stated. Fabrication, hardware-born keys, real nodes, deployment, certification and audit are next, not done. Quantum Nine Prime is simulation-tested only; no physical qubit/chip yet. SOC 2 not compliant, not audited, not certified. Hardware and fab items remain pending.

## Directory map

Each system is split the same way: cheat sheets in `cheat-sheets/`, code in `code/`. Quantum Nine (`q9/`) stays separate from Event Horizon (`event-horizon/`).

- `plane-omega-prime/cheat-sheets/` — Plane Omega Prime papers, the 2026-12-19 whole-system overview, and the 8K video narration script.
- `plane-omega-prime/code/` — whole-system integration harness and tests. `verified-fixes-2026-12-19/` holds the verified Plane Base Omega C fixes from the negative-test and advanced-fix passes. Baseline files are unchanged.
- `lattice/cheat-sheets/` — Sol Lattice cheat sheets, plus the 2026-12-19 deep paper layer (specs, plans, assurance).
- `lattice/code/` — Sol Lattice Clean Omega code: Python, C, Verilog, shell, tests, and the Sol Lattice master. `verified-fixes-2026-12-19/` holds the verified negative-test and advanced/driver fixes. `deep-paper-layer-2026-12-19/` holds the assurance validator and tests.
- `sol-lattice/` — A125 hold-timer and space-facing ruling packages; the active Sol AI Lattice subsystem is this directory.
- `lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/` — Galactus-255 Adapter Card Rev 2 routed PCB and fab package: 4-layer 150×112 mm board, 212/212 nets connected, 0 DRC errors, 0 unconnected items. Gerbers, BOM, CPL, and renders included. Pre-fab bench checks still pending before board ordering.
- `q9/cheat-sheets/` — Quantum Nine Prime cheat sheets and master formulas.
- `q9/code/` — Quantum Nine Prime simulation code, tests, and RTL bridge (`rtl/`, `tb/`). Simulation/advisory only, no physical chip yet.
- `event-horizon/cheat-sheets/` — Event Horizon engine/ship cheat sheets, papers, the complete Event Horizon file, and the 2026-12-19 advanced runover test and fixes report.
- `event-horizon/code/` — Event Horizon simulation code and tests. `verified-fixes-2026-12-19/` holds the verified `build.py` negative-test fix plus the 18 advanced-runover fixed files, `run_advanced_test.py`, and before/after JSON logs. `verified-fixes-2026-12-19/q9-cleanup-2026-12-20/` holds the cleaned startup/shutdown files with legacy `q9_*` helpers stripped. Paper/simulation only. Quantum Nine stays in `q9/`.
- `bitcoin/cheat-sheets/` — Bitcoin project brief.
- `bitcoin/code/` — Bitcoin/Q9 cryptographic-envelope prototype, tests, and a
  loopback-only Bitcoin Core wallet adapter for Signet/Testnet. The adapter does
  not implement or install a node; its RPC tests use mocks and no Mainnet sends
  are supported.
- `reports/2026-12-19/` — verified 2026-12-19 test and fix reports:
  - `negative-test-fixes/` — failure-to-fix mapping and re-test log (314/314 held up).
  - `driver-hostile-test/` — driver vs Google Drive hostile test report and results.
  - `advanced-system-test/` — advanced non-engine system test report and results.
  - `advanced-fixes/` — Omega-clean advanced-test and driver fix mapping and re-test log.
  - `drive-cleanup/` — Google Drive cleanup execution log.

## 2026-12-19 verified deliverables

- Negative tests: 314/314 held up after fixes. Verified copies live under `lattice/code/verified-fixes-2026-12-19/negative-test/`, `plane-omega-prime/code/verified-fixes-2026-12-19/negative-test/`, and `event-horizon/code/verified-fixes-2026-12-19/`.
- Driver hostile test: local driver copies matched Google Drive clean copies; the Drive "Tight" Galactus driver copy does not import.
- Advanced non-engine system test: five areas covered (Quantum 9, Omega C-Base, Zero Barrier AI, Sol Lattice/chip/drivers, boards/FPGA/PCB). Event Horizon engine was excluded from that advanced run.
- Advanced and driver fixes: Omega-clean copies re-tested to pass. Hardware-only items remain pending: production Sol 0 FPGA anchor key, and Adapter Card Rev 2 pre-fab bench checks before board ordering.
- Galactus-255 Adapter Card Rev 2 routed PCB and fab package: `lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/`. 4-layer 150×112 mm board, 212/212 nets connected, 0 DRC errors, 0 unconnected items. Gerbers, BOM, CPL, DRC JSON, and top/bottom renders included. Pre-fab bench checks still pending before board ordering.
- Whole-system overview and 8K narration script: `plane-omega-prime/cheat-sheets/`.
- Google Drive cleanup log: `reports/2026-12-19/drive-cleanup/`.
- Event Horizon advanced runover test and fixes: **73/73 PASS**, 0 regressions, 18 fixed files. Report: `event-horizon/cheat-sheets/EVENT_HORIZON_ADVANCED_TEST_AND_FIXES_2026-12-19.md`. Code, runner, and before/after logs: `event-horizon/code/verified-fixes-2026-12-19/`. Event Horizon stays separate from Quantum Nine.
- Event Horizon Quantum 9 helper cleanup (2026-12-20): legacy `q9_*` helpers stripped from `startup_shutdown_sim.py` / `.c` (0 Q9 references, 39/39 unit tests + 73/73 advanced suite PASS). Package: `event-horizon/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/`. Baseline files unchanged.
- Closed space-facing rulings from Brian's Dec 19 Muse packages: 10% waste-heat radiator capacity (51,060 m² two-sided radiating area), 20 crystals / 40 bays at 54.033 GW, GATE_05 locked at 1.489× (above 1.39× floor). Only GATE_07 (negative-energy source) and GATE_08 (6 TBD BOM masses & fab sign-off) remain open.

The Event Horizon advanced-suite results above are historical. The runner needs
the original external source tree, which is not included here. Set
`EVENT_HORIZON_ADVANCED_TEST_ROOT` to a directory containing `source_pull/`.
The runner writes compiled test binaries under that directory's `tests/`.
It reports a nonzero exit status for missing inputs or failed checks.

The historical gateway-board manifest references
`CHEAT_SHEET_GATEWAY_BOARD_2026-12-19.png`, which is not present in the
repository. Checkout tests verify the manifest entries that are tracked; they
do not replace or verify the missing image.

Omega-clean code files keep 0 comments, 0 docstrings, and 0 `$` characters.

Keys are born only on Brian's hardware and stay `USER_SUPPLY`. No private keys are in this repository.
