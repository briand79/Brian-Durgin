# Omega Bundle Runner — 2026-12-19

Brian Durgin design and rulings. Muse wrote code under Brian orders, open source under Brian name.

## Run
`python3 omega_bundle_runner.py --out-dir ./omega_stage` — EXIT 0
`python3 omega_bundle_runner.py --out-dir ./omega_stage --verify-only --strict-manifest --json-report ./omega_stage/report.json` — EXIT 0, verify_manifest only, extra/missing files fail, report.json written, all_passed true, staged 8 files, tests 11/11 PASS.

## Steps
- verify_manifest FIRST, fail-closed before drift/nft/FPGA — SHA256+size, tamper test PASS
- drift_check PASS — WireGuard 10.99.0.0/16 record, 10.255 retired
- nft_check — `nft -c` sandbox-blocked (netlink operation not permitted); structural check PASS 9/9: default drop input/forward/output, 10.99, UDP 51820, envelope UDP 50255, retired 10.255 dropped. Not loaded live.
- FPGA dry-run only: verilator lint PASS, iverilog/vvp sim PASS, yosys synth PASS, nextpnr-ecp5 25 MHz PnR PASS, timing report min fmax 152.39 MHz, violations 0
- flash REFUSED — dry-run only, MB1364 gate, nothing flashed

## Honest holes
- LPF pin holes: M15 H15 K15 L15 F15 P15 J15 G15 N15 do not exist on CABGA381. Dry-run PnR left those IO unconstrained; real pinout must be ruled/fixed before any bitstream use or flash.
- Lint waivers: UNUSEDPARAM (CLK_HZ) and UNUSEDSIGNAL (shift_reg bit 23) waived in runner flags, named here.
- Keys USER_SUPPLY, quorum 7-of-11, Option A host-only ethernet, SOC 2 not compliant.
- Paper/simulation only. Fabrication, hardware-born keys, real nodes, deployment, audit next.

Compare: `python3 omega_bundle_runner.py compare-report ./omega_stage/report.json ./omega_stage/report_baseline.json` — EXIT 0; drift in all_passed/steps/manifest/record fails.

Allow new: `--allow-new-artifacts` — extra files/entries allowed, missing/tamper still fail. Exact verify/compare runs EXIT 0.

Allow removed: `python3 omega_bundle_runner.py --out-dir ./omega_stage --verify-only --compare-report ./omega_stage/report.json --allow-removed-artifacts --json-report ./omega_stage/report_next.json` — EXIT 0, all_passed true, removed_artifacts [], new_artifacts [], report_next.json written. Baseline manifest entries absent in current are allowed only with `--allow-removed-artifacts`; changed SHA256 still fails, new artifacts still fail unless `--allow-new-artifacts`, tamper still fails. Tests 13/13 PASS.

Require unchanged + allow new: `python3 omega_bundle_runner.py --out-dir ./omega_stage --verify-only --compare-report ./omega_stage/report.json --allow-new-artifacts --require-unchanged --json-report ./omega_stage/report_next.json` — EXIT 0, changed [], unchanged 8. Additions allowed, existing artifact/record change fails with unchanged_violation.

Exit code on drift: `--exit-code-on-drift 42` — clean EXIT 0, drift test EXIT 42. `python3 test_omega_bundle_runner.py` — EXIT 0, 15 tests OK.
