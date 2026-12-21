Omega Sequence 2026-12-19

Exact 4 commands, unified bundle root OMEGA_SEQUENCE_2026-12-19
1 python3 omega_non_ship_bundle.py --out-dir ./omega_stage --archive-dir ./omega_reports --run-tests
EXIT 0 all_passed true staged 167 archive entries 167 steps verify_manifest verify_archive tests drift PASS
2 python3 omega_bundle_runner.py --out-dir ./omega_stage --verify-only --strict-manifest --compare-report ./omega_reports/report_baseline.json --require-unchanged --exit-code-on-drift 42 --json-report ./omega_reports/report_current.json
EXIT 0 all_passed true unchanged 8 changed 0 new 0 removed 0
3 nft -c -f ./omega_stage/option_a_10_99.nft
EXIT 3 sandbox blocked Unable to initialize Netlink socket Operation not permitted. Structural rules present, not loaded live, syntax not kernel-verified here.
4 make check-rulings
EXIT 0 C tests hw_trust barrier_ledger contracts PASS drift PASS

WireGuard 10.99.0.0/16 record, 10.255 retired, quorum 7-of-11, keys USER_SUPPLY, SOC2 not compliant, flash refused, paper simulation only.
