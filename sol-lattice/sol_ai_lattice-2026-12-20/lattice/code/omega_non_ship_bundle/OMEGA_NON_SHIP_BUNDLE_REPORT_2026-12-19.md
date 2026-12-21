# Omega Non-Ship Bundle — 2026-12-19

Brian Durgin design and rulings. Muse wrote code under Brian orders, open source under Brian name.

Run exact: `python3 omega_non_ship_bundle.py --out-dir ./omega_stage --archive-dir ./omega_reports --run-tests` — EXIT 0, all_passed true.

Contents: 167 files from 15 non-ship source systems — VLAN, networking, crypto, Q9 nine units, Q9 chip, Plane Base Omega OS/ops, SOC 2 integration, gateway board audit/fixes, WireGuard 10.99, deep paper layer, HW contracts, fix stack, Omega Next, bundle runner. Ship/engine/Event Horizon material excluded by token filter; oversize and build/cache dirs excluded.

Archive: `omega_reports/omega_non_ship_bundle_2026-12-19.zip`, 2,263,088 bytes, 167 entries, SHA256 e760537d54e77fe6e9f23969e493365e59a3064185239b5f817db8275d18833b. Reports: `omega_reports/omega_non_ship_bundle_report.json` and `.md`. Manifest `omega_stage/SHA256SUMS`.

Steps PASS: verify_manifest, verify_archive, test_omega_non_ship_bundle (3 tests), test_omega_bundle_runner (15 tests), drift_check. WireGuard 10.99.0.0/16 record, 10.255 retired, UDP 51820, envelope UDP 50255, quorum 7-of-11, keys USER_SUPPLY, Q9 9^9 = 387,420,489.

Honest: paper/simulation only, flash refused MB1364 gate, SOC 2 not compliant, pin holes remain from bundle runner. Fabrication, hardware-born keys, real nodes, deployment, audit next. Deletions 0, nothing posted/ordered/flashed.

Makefile: `make check-rulings` EXIT 0 (exact bundle run + 3 tests OK); `make distclean` removes generated omega_stage/omega_reports only, not run on filed outputs.
Distclean/realclean tested in copy only: distclean removes omega_stage/omega_reports, realclean also __pycache__; filed deliverables preserved.
Clean-all tested in copy only: removes omega_stage, omega_reports, __pycache__; filed deliverables preserved.
