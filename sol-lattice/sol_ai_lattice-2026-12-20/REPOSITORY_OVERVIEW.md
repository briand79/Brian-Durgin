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
- `lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/` — Galactus-255 Adapter Card Rev 2 PCB package. The original Gerber ZIP and its unpacked `gerbers/` files are included alongside the BOM, CPL, and renders. The reported DRC results are historical; engineering review and pre-fab checks remain necessary before ordering.
- `lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/high-resolution-views/` — new top and bottom visualizations of the existing PCB; two component models were unavailable. See its README for limitations.
- `lattice/hardware/gateway-interconnect-visualizations/` — high-resolution outline view and scalable schematic export of the existing paper-only gateway design. It is not a routed or fabrication-ready board.
- `q9/cheat-sheets/` — Quantum Nine Prime cheat sheets and master formulas.
- `q9/code/` — Quantum Nine Prime simulation code, tests, and RTL bridge (`rtl/`, `tb/`). Simulation/advisory only, no physical chip yet.
- `event-horizon/cheat-sheets/` — Event Horizon engine/ship cheat sheets, papers, the complete Event Horizon file, and the 2026-12-19 advanced runover test and fixes report.
- `event-horizon/code/` — Event Horizon simulation code and tests. `verified-fixes-2026-12-19/` holds the verified `build.py` negative-test fix plus the 18 advanced-runover fixed files, `run_advanced_test.py`, and before/after JSON logs. `verified-fixes-2026-12-19/q9-cleanup-2026-12-20/` holds the cleaned startup/shutdown files with legacy `q9_*` helpers stripped. Paper/simulation only. Quantum Nine stays in `q9/`.
- `event-horizon-concept-art/` — new reference-inspired ship, side-hangar carrier, and flight-deck carrier illustrations. These are speculative concepts, not the missing historical images or engineering drawings.
- `event-horizon/shield_layers23_2026-12-20/` — paper/simulation study and tests for shield layers 2 and 3; see its README for the files and limitations.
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

The Event Horizon advanced-suite results above are historical. The original
external source tree is not included here. A partial current-source snapshot is
available at `event-horizon/advanced-test-reconstruction/source_pull/`; it has
21 checked-in files (15 Python), not the historical 43-file Python input, and
does not reproduce the historical 73/73 run. Details are in that directory's
`README.md`. The runner writes compiled test binaries under the configured
root's `tests/` and reports a nonzero exit status for missing inputs or failed
checks.
`test_event_horizon_available_sources.py` is a new, smaller test set using
surviving source files; it is not the original suite or its source tree.

For the extracted Event Horizon download parts, the `kerr_followups` and
`kerr_hawking_totals` numerical test files passed when allowed more than the
original 60-second timeout (22 and 8 tests, respectively). In the review
environment, NumPy, SciPy, and Pillow were available, but CadQuery, Matplotlib,
and numpy-stl were not. The CAD build stopped at its CadQuery import, and the
extracted copy did not contain the `code/step`, `code/stl`, `code/drawings`,
or `code/renders` output directories expected by the CAD scripts. The
historical CAD verification report therefore has not been reproduced.

The historical gateway-board manifest references
`CHEAT_SHEET_GATEWAY_BOARD_2026-12-19.png`, which is not present in the
repository. `lattice/code/gateway-board-2026-12-19/GATEWAY_BOARD_REPLACEMENT.png`
is a clearly labeled replacement summarized from surviving documentation. It
is not the original image, does not satisfy the original manifest entry, and
is not a wiring or fabrication drawing. To regenerate it, install Pillow and
run the adjacent `make_replacement_cheat_sheet.py`. Checkout tests verify the
manifest entries that are tracked; they do not verify the missing original
image. `CHEAT_SHEET_GATEWAY_BOARD_2026-12-19_RECONSTRUCTED.png` is a second
illustrative substitute, not the original image or a wiring drawing.

`test_simulation_boundaries.py` exercises the separate Sol Lattice, Quantum
Nine, and Plane Omega simulation interfaces. The test passes outputs between
them explicitly; it does not establish a production connection. Quantum Nine
phase-correction statuses do not match Plane Omega's phase-report vocabulary,
so directly supplied statuses are treated as unknown and blocked.

Omega-clean code files keep 0 comments, 0 docstrings, and 0 `$` characters.

Keys are born only on Brian's hardware and stay `USER_SUPPLY`. No private keys are in this repository.
