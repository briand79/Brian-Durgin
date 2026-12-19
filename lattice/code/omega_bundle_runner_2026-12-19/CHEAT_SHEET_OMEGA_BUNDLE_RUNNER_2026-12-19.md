# Omega Bundle Runner Cheat Sheet

Run: `python3 omega_bundle_runner.py --out-dir ./omega_stage` — EXIT 0
Verify only: `python3 omega_bundle_runner.py --out-dir ./omega_stage --verify-only --strict-manifest --json-report ./omega_stage/report.json` — EXIT 0, extra/missing fail
`python3 omega_bundle_runner.py --out-dir ./omega_stage --verify-only --strict-manifest --json-report ./omega_stage/report.json` — EXIT 0, verify_manifest only, extra/missing files fail, report.json written
WireGuard 10.99.0.0/16 record · 10.255 retired · UDP 51820 · envelope UDP 50255
verify_manifest first, fail-closed, tamper test PASS · Drift PASS · nft structural PASS (nft -c sandbox-blocked, not loaded)
FPGA dry-run: lint/sim/synth/PnR 25 MHz PASS · fmax 152.39 MHz · violations 0
Flash REFUSED · MB1364 gate · keys USER_SUPPLY · quorum 7-of-11
Pin holes M15 H15 K15 L15 F15 P15 J15 G15 N15 — fix before bitstream/flash
Paper/simulation only · SOC 2 not compliant

Compare: `python3 omega_bundle_runner.py compare-report ./omega_stage/report.json ./omega_stage/report_baseline.json` — EXIT 0; drift in all_passed/steps/manifest/record fails.

Allow new: `--allow-new-artifacts` — extra files/entries allowed, missing/tamper still fail. Exact verify/compare runs EXIT 0.

Allow removed: `python3 omega_bundle_runner.py --out-dir ./omega_stage --verify-only --compare-report ./omega_stage/report.json --allow-removed-artifacts --json-report ./omega_stage/report_next.json` — EXIT 0, removed [] · changed/new still fail · tests 13/13 PASS

Require unchanged: `--allow-new-artifacts --require-unchanged` EXIT 0 · changed [] · unchanged 8
Drift exit: `--exit-code-on-drift 42` clean 0 · drift 42 · `python3 test_omega_bundle_runner.py` EXIT 0, 15 OK
