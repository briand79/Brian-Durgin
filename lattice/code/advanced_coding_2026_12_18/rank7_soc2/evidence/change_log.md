# Change Log Mapped To SOC 2 Criteria

Source: git history of the Brian-Durgin repository, read only. Every change maps to CC8.1 change management. Extra criteria are mapped by the deterministic rules in soc2_evidence.py from subject and file paths.

| Commit | Date | Author | Subject | Files changed | Criteria |
| --- | --- | --- | --- | --- | --- |
| 1d494aaa90f2 | 2026-12-17T07:29:02-06:00 | Brian Durgin | first commit | 1 | CC8.1, CC3.4, CC2.1, CC2.2 |
| 6f69a3800b68 | 2026-12-17T07:39:11-06:00 | Brian Durgin | Add Bitcoin, lattice and Q9 information | 27 | CC8.1, CC3.4, CC6.7, CC5.2, CC2.1, CC2.2 |
| 6908a8af8fef | 2026-12-17T07:42:00-06:00 | Brian Durgin | Add Bitcoin lattice Q9 code | 2 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2 |
| d7621d508477 | 2026-12-17T07:43:32-06:00 | Brian Durgin | Add full lattice Clean Omega code | 242 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2 |
| 2e19bbb4258d | 2026-12-17T07:45:08-06:00 | Brian Durgin | Move lattice master into code | 2 | CC8.1, CC3.4, CC6.7, CC5.2, CC5.3 |
| aeb825b8162e | 2026-12-17T07:46:43-06:00 | Brian Durgin | Move lattice sheets into cheat-sheets folder | 36 | CC8.1, CC3.4, CC6.7, CC5.2, CC2.1, CC2.2, CC5.3 |
| 9a48bbfa0341 | 2026-12-17T08:00:40-06:00 | Brian Durgin | Add Q9 code and all-in-one cheat sheet | 6 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2 |
| 162e7d73a2d3 | 2026-12-17T08:00:42-06:00 | Brian Durgin | Remove pycache | 1 | CC8.1, CC3.4, CC6.7, CC5.2, CC5.3 |
| be6cde9879ca | 2026-12-17T08:02:14-06:00 | Brian Durgin | Q9 sheets folder and code folder | 13 | CC8.1, CC3.4, CC6.7, CC5.2, CC2.1, CC2.2, CC5.3 |
| 5e02c3864da5 | 2026-12-17T08:14:58-06:00 | Brian | Bitcoin cheat-sheets and code folders | 6 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2, CC5.3 |
| 22f93fc28163 | 2026-12-17T08:16:13-06:00 | Brian | Update README folder layout | 1 | CC8.1, CC3.4, CC2.1, CC2.2, CC5.3 |
| 29cbeb2a52eb | 2026-12-18T12:36:45+00:00 | Brian Durgin | Fix negative test fails: Q9 advisory, Bitcoin band, I16, IP overlay | 3 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2 |
| db2fcddffbf2 | 2026-12-18T12:45:08+00:00 | Brian Durgin | Fix Grok audit fails, Gyroscope Balance rename | 8 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2, CC5.3 |
| f740aec44d32 | 2026-12-18T16:05:32+00:00 | Brian Durgin | Advanced coding: integrated simulator, C ML-DSA-87 verify, proofs and 120k fuzz | 21 | CC8.1, CC3.4, CC7.1, CC4.1, CC6.7, CC5.2, CC2.1, CC2.2 |

## Files changed per commit

### 1d494aaa90f2 first commit
- README.md

### 6f69a3800b68 Add Bitcoin, lattice and Q9 information
- README.md
- bitcoin/BITCOIN_PROJECT_BRIEF.md
- lattice/255_LATTICE_MASTER_2026-12-13.py
- lattice/IP_MAPPING_REPLACED_2026-12-15.md
- lattice/LATTICE_255_COMPLETION_PASS_2026-12-10.md
- lattice/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md
- lattice/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT_RevB_2026-12-10.md
- lattice/LATTICE_255_CRYPTO_AGILITY_ANNEX_2026-12-11.md
- lattice/LATTICE_255_SHIELD_COMPLETE_2026-12-12.md
- lattice/LATTICE_255_TWO_MINUTE_EXPLANATION_2026-12-11.md
- lattice/LATTICE_ADVISORY_AI_BUILD_2026-12-11.md
- lattice/LATTICE_COMMANDS_SHEET.md
- lattice/LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md
- lattice/LATTICE_CRYPTOGRAPHY_255_CHECKED_NOTE_2026-12-11.md
- lattice/LATTICE_ENERGY_MATH_NOTE_2026-12-10.md
- lattice/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md
- lattice/LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md
- lattice/LATTICE_QUANTUM_AMENDMENT.md
- lattice/LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md
- lattice/LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md
- lattice/LATTICE_STORYBOARD_PITCH_CHECKED_NOTE_2026-12-11.md
- q9/00_MASTER_FORMULAS_ALL_FILES_2026-12-15.md
- q9/QUANTUM_NINE_BUILD_README.md
- q9/QUANTUM_NINE_PRIME_CHIP_FILM_POSTKIT_2026-12-13.md
- q9/QUANTUM_NINE_PRIME_CHIP_TIDY_A109_2026-12-13.md
- q9/QUANTUM_NINE_PRIME_MASTER_BUILD_FILM_A89UPDATE_POSTKIT_2026-12-13.md
- q9/QUANTUM_NINE_PRIME_MASTER_BUILD_FILM_POSTKIT_2026-12-13.md

### 6908a8af8fef Add Bitcoin lattice Q9 code
- bitcoin/bitcoin_lattice_q9.py
- bitcoin/test_bitcoin_lattice_q9.py

### d7621d508477 Add full lattice Clean Omega code
- lattice/code/A149_REMAINING_CODING_ADDENDUM_2026-12-15.md
- lattice/code/A150_NEXT_SOFTWARE_ADDENDUM_2026-12-16.md
- lattice/code/A151_EVERYTHING_PREP_ADDENDUM_2026-12-16.md
- lattice/code/A152_ALL_PAPERWORK_ADDENDUM_2026-12-16.md
- lattice/code/ALL_PAPERWORK_A152_2026-12-16/01_GAP_AUDIT_A149_A151.md
- lattice/code/ALL_PAPERWORK_A152_2026-12-16/02_TRACEABILITY_MATRIX.md
- lattice/code/ALL_PAPERWORK_A152_2026-12-16/03_THREAT_MODEL_FMEA.md
- lattice/code/ALL_PAPERWORK_A152_2026-12-16/04_BRINGUP_ACCEPTANCE_DRYRUN.md
- lattice/code/ALL_PAPERWORK_A152_2026-12-16/05_OPERATOR_MANUAL_DRYRUN.md
- lattice/code/ALL_PAPERWORK_A152_2026-12-16/06_SBOM_LICENSE_REPRODUCIBILITY.md
- lattice/code/ALL_PAPERWORK_A152_2026-12-16/a152_sim.py
- lattice/code/ALL_PAPERWORK_A152_2026-12-16/test_a152.py
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/01_FABRICATION_READINESS.md
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/02_FLASHING_PROCEDURE.md
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/03_KEY_CEREMONY.md
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/04_NODE_DEPLOYMENT_PLAN.md
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/05_AUDIT_PACKAGE.md
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/A151_EVERYTHING_PREP_ADDENDUM_2026-12-16.md
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/readiness_check.py
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/readiness_report.txt
- lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/test_readiness_check.py
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/A150_NEXT_SOFTWARE_ADDENDUM_2026-12-16.md
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/README.md
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/build/timing_report.json
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/constraints/ulx3s_v20.lpf
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/hil/hil_sim.py
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/ml_dsa/ml_dsa87_provider.py
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/act_band_decode.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/cdc_sync.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/eight_laws_gate.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/quorum_7of11.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/security_state.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/sol_lattice_255_top.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/sol_lattice_255_ulx3s_top.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/token_spi_slave.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/u9_bridge.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_act_band_laws.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_cdc.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_security_quorum.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_top.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_u9_bridge.v
- lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tests/test_a150.py
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/Makefile
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/PLANE_BASE_OMEGA_C_REST_ADDENDUM_2026-12-15.md
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/constraints/ulx3s_v20.lpf
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/rtl/sol_lattice_255_top.v
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/rtl/u9_bridge.v
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/scripts/build_ulx3s.sh
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/scripts/run_tests.sh
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_bottom_layers.c
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_bottom_layers.h
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_hw_trust.c
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_hw_trust.h
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_lattice.h
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_os_net_zero_barrier.c
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_os_net_zero_barrier.h
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_plane_base_omega.c
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_plane_base_omega.h
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/tb/tb_u9_bridge.v
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/test_plane_base_omega.c
- lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/test_sol_runner.c
- lattice/code/README_RUN.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A149_REMAINING_CODING_ADDENDUM_2026-12-15.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/A_RTL_ADDENDUM_2026-12-15.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/Makefile
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/constraints/ulx3s_v20.lpf
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/act_band_decode.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/cdc_sync.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/eight_laws_gate.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/quorum_7of11.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/security_state.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/sol_lattice_255_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/sol_lattice_255_ulx3s_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/token_spi_slave.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/u9_bridge.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/build_bitstream.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/golden_model_check.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/run_tests.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/static_check.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_act_band_laws.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_cdc.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_security_quorum.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_u9_bridge.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL_ADDENDUM_2026-12-15.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/Makefile
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/constraints/ulx3s_v20.lpf
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/act_band_decode.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/cdc_sync.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/eight_laws_gate.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/quorum_7of11.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/security_state.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/sol_lattice_255_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/sol_lattice_255_ulx3s_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/token_spi_slave.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/u9_bridge.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/build_bitstream.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/golden_model_check.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/run_tests.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/static_check.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_act_band_laws.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_cdc.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_security_quorum.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_u9_bridge.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/A_RTL_ADDENDUM_2026-12-15.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/Makefile
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/constraints/ulx3s_v20.lpf
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/act_band_decode.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/cdc_sync.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/eight_laws_gate.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/quorum_7of11.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/security_state.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/sol_lattice_255_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/sol_lattice_255_ulx3s_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/token_spi_slave.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/u9_bridge.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/build_bitstream.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/golden_model_check.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/run_tests.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/static_check.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_act_band_laws.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_cdc.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_security_quorum.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_top.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_u9_bridge.v
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/ADDENDUM_B_NETWORK_CRYPTO_2026-12-15.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/crypto_layer.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/daemon.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/envelope.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/fuzz_parser.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/key_ceremony.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/ledger.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/mtls.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/persist.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/replay_store.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/run_tests.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/sol_core.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/sol_frame.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/sol_frame.h
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/test_b_network_crypto.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/test_sol_frame.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/time_sync.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/wireguard.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/ADDENDUM_B_NETWORK_CRYPTO_2026-12-15.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/crypto_layer.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/daemon.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/envelope.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/fuzz_parser.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/key_ceremony.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/ledger.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/mtls.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/persist.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/replay_store.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/run_tests.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/sol_core.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/sol_frame.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/sol_frame.h
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/test_b_network_crypto.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/test_sol_frame.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/time_sync.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/wireguard.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/ADDENDUM_C_STORAGE_FIRMWARE_2026-12-15.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/config/storage.toml.example
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/Makefile
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/bootloader.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/bootloader.h
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/include/bsp.h
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/linker/stm32h753zi.ld
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/bsp.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/startup_stm32h753.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/_guard.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/ab_update.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/backup_restore_drill.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/luks_setup.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/readonly_system.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/secure_erase_allstop.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/smart_health.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/storage/sol_storage.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/tests/run_firmware_host.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/tests/test_firmware_host.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/tests/test_storage.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/ADDENDUM_C_STORAGE_FIRMWARE_2026-12-15.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/config/storage.toml.example
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/Makefile
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/bootloader.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/bootloader.h
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/include/bsp.h
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/linker/stm32h753zi.ld
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/bsp.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/startup_stm32h753.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/_guard.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/ab_update.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/backup_restore_drill.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/luks_setup.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/readonly_system.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/secure_erase_allstop.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/smart_health.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/storage/sol_storage.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/tests/run_firmware_host.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/tests/test_firmware_host.c
- lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/tests/test_storage.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/ADDENDUM.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/ai_adapters.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/core.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/hil_rig.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/linux/install.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/linux/plane-omega-prime.service
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/macos/com.planeomegaprime.node.plist
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/macos/install.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/windows/install-service.ps1
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/windows/uninstall-service.ps1
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/operator_ai.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/service_installers.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/signed_updates.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/sol_logging.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/tests/test_d_os_ai_hil.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/ADDENDUM.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/README.md
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/ai_adapters.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/core.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/hil_rig.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/linux/install.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/linux/plane-omega-prime.service
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/macos/com.planeomegaprime.node.plist
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/macos/install.sh
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/windows/install-service.ps1
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/windows/uninstall-service.ps1
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/operator_ai.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/service_installers.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/signed_updates.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/sol_logging.py
- lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/tests/test_d_os_ai_hil.py
- lattice/code/run_all_tests.sh

### 2e19bbb4258d Move lattice master into code
- lattice/255_LATTICE_MASTER_2026-12-13.py
- lattice/code/255_LATTICE_MASTER_2026-12-13.py

### aeb825b8162e Move lattice sheets into cheat-sheets folder
- lattice/IP_MAPPING_REPLACED_2026-12-15.md
- lattice/LATTICE_255_COMPLETION_PASS_2026-12-10.md
- lattice/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md
- lattice/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT_RevB_2026-12-10.md
- lattice/LATTICE_255_CRYPTO_AGILITY_ANNEX_2026-12-11.md
- lattice/LATTICE_255_SHIELD_COMPLETE_2026-12-12.md
- lattice/LATTICE_255_TWO_MINUTE_EXPLANATION_2026-12-11.md
- lattice/LATTICE_ADVISORY_AI_BUILD_2026-12-11.md
- lattice/LATTICE_COMMANDS_SHEET.md
- lattice/LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md
- lattice/LATTICE_CRYPTOGRAPHY_255_CHECKED_NOTE_2026-12-11.md
- lattice/LATTICE_ENERGY_MATH_NOTE_2026-12-10.md
- lattice/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md
- lattice/LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md
- lattice/LATTICE_QUANTUM_AMENDMENT.md
- lattice/LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md
- lattice/LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md
- lattice/LATTICE_STORYBOARD_PITCH_CHECKED_NOTE_2026-12-11.md
- lattice/cheat-sheets/IP_MAPPING_REPLACED_2026-12-15.md
- lattice/cheat-sheets/LATTICE_255_COMPLETION_PASS_2026-12-10.md
- lattice/cheat-sheets/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md
- lattice/cheat-sheets/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT_RevB_2026-12-10.md
- lattice/cheat-sheets/LATTICE_255_CRYPTO_AGILITY_ANNEX_2026-12-11.md
- lattice/cheat-sheets/LATTICE_255_SHIELD_COMPLETE_2026-12-12.md
- lattice/cheat-sheets/LATTICE_255_TWO_MINUTE_EXPLANATION_2026-12-11.md
- lattice/cheat-sheets/LATTICE_ADVISORY_AI_BUILD_2026-12-11.md
- lattice/cheat-sheets/LATTICE_COMMANDS_SHEET.md
- lattice/cheat-sheets/LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md
- lattice/cheat-sheets/LATTICE_CRYPTOGRAPHY_255_CHECKED_NOTE_2026-12-11.md
- lattice/cheat-sheets/LATTICE_ENERGY_MATH_NOTE_2026-12-10.md
- lattice/cheat-sheets/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md
- lattice/cheat-sheets/LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md
- lattice/cheat-sheets/LATTICE_QUANTUM_AMENDMENT.md
- lattice/cheat-sheets/LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md
- lattice/cheat-sheets/LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md
- lattice/cheat-sheets/LATTICE_STORYBOARD_PITCH_CHECKED_NOTE_2026-12-11.md

### 9a48bbfa0341 Add Q9 code and all-in-one cheat sheet
- q9/cheat-sheets/QUANTUM_NINE_PRIME_ALL_IN_ONE.md
- q9/code/__pycache__/quantum_nine_prime.cpython-312.pyc
- q9/code/quantum_nine_prime.py
- q9/code/rtl/u9_bridge.v
- q9/code/tb/tb_u9_bridge.v
- q9/code/test_quantum_nine_prime.py

### 162e7d73a2d3 Remove pycache
- q9/code/__pycache__/quantum_nine_prime.cpython-312.pyc

### be6cde9879ca Q9 sheets folder and code folder
- q9/00_MASTER_FORMULAS_ALL_FILES_2026-12-15.md
- q9/QUANTUM_NINE_BUILD_README.md
- q9/QUANTUM_NINE_PRIME_CHIP_FILM_POSTKIT_2026-12-13.md
- q9/QUANTUM_NINE_PRIME_CHIP_TIDY_A109_2026-12-13.md
- q9/QUANTUM_NINE_PRIME_MASTER_BUILD_FILM_A89UPDATE_POSTKIT_2026-12-13.md
- q9/QUANTUM_NINE_PRIME_MASTER_BUILD_FILM_POSTKIT_2026-12-13.md
- q9/cheat-sheets/00_MASTER_FORMULAS_ALL_FILES_2026-12-15.md
- q9/cheat-sheets/QUANTUM_NINE_BUILD_README.md
- q9/cheat-sheets/QUANTUM_NINE_PRIME_ALL_IN_ONE.md
- q9/cheat-sheets/QUANTUM_NINE_PRIME_CHIP_FILM_POSTKIT_2026-12-13.md
- q9/cheat-sheets/QUANTUM_NINE_PRIME_CHIP_TIDY_A109_2026-12-13.md
- q9/cheat-sheets/QUANTUM_NINE_PRIME_MASTER_BUILD_FILM_A89UPDATE_POSTKIT_2026-12-13.md
- q9/cheat-sheets/QUANTUM_NINE_PRIME_MASTER_BUILD_FILM_POSTKIT_2026-12-13.md

### 5e02c3864da5 Bitcoin cheat-sheets and code folders
- bitcoin/BITCOIN_PROJECT_BRIEF.md
- bitcoin/bitcoin_lattice_q9.py
- bitcoin/cheat-sheets/BITCOIN_PROJECT_BRIEF.md
- bitcoin/code/bitcoin_lattice_q9.py
- bitcoin/code/test_bitcoin_lattice_q9.py
- bitcoin/test_bitcoin_lattice_q9.py

### 22f93fc28163 Update README folder layout
- README.md

### 29cbeb2a52eb Fix negative test fails: Q9 advisory, Bitcoin band, I16, IP overlay
- bitcoin/code/bitcoin_lattice_q9.py
- lattice/code/ip_overlay.py
- q9/code/quantum_nine_prime.py

### db2fcddffbf2 Fix Grok audit fails, Gyroscope Balance rename
- lattice/code/grok_audit_fixes_2026_12_18/GROK_AUDIT_FIXES_2026-12-18.md
- lattice/code/grok_audit_fixes_2026_12_18/grok_audit_fixes.py
- lattice/code/grok_audit_fixes_2026_12_18/rtl/eight_laws_gate_fixed.v
- lattice/code/grok_audit_fixes_2026_12_18/rtl/ledger_guard.v
- lattice/code/grok_audit_fixes_2026_12_18/rtl/quorum_anticapture.v
- lattice/code/grok_audit_fixes_2026_12_18/tb/tb_grok_audit_fixes.v
- lattice/code/grok_audit_fixes_2026_12_18/test_grok_audit_fixes.py
- q9/code/quantum_nine_prime.py

### f740aec44d32 Advanced coding: integrated simulator, C ML-DSA-87 verify, proofs and 120k fuzz
- lattice/code/advanced_coding_2026_12_18/AI_SYSTEM_ADVANCED_CODING_2026-12-18.md
- lattice/code/advanced_coding_2026_12_18/c_crypto/Makefile
- lattice/code/advanced_coding_2026_12_18/c_crypto/README.md
- lattice/code/advanced_coding_2026_12_18/c_crypto/aes_gcm.c
- lattice/code/advanced_coding_2026_12_18/c_crypto/crypto_verify.h
- lattice/code/advanced_coding_2026_12_18/c_crypto/keccak.c
- lattice/code/advanced_coding_2026_12_18/c_crypto/keccak.h
- lattice/code/advanced_coding_2026_12_18/c_crypto/mldsa87_verify.c
- lattice/code/advanced_coding_2026_12_18/c_crypto/test_main.c
- lattice/code/advanced_coding_2026_12_18/c_crypto/test_vectors.h
- lattice/code/advanced_coding_2026_12_18/proofs/fuzz.py
- lattice/code/advanced_coding_2026_12_18/proofs/proofs.py
- lattice/code/advanced_coding_2026_12_18/proofs/results.json
- lattice/code/advanced_coding_2026_12_18/proofs/run_proofs.py
- lattice/code/advanced_coding_2026_12_18/proofs/test_proofs.py
- lattice/code/advanced_coding_2026_12_18/run_all.sh
- lattice/code/advanced_coding_2026_12_18/simulator/README.txt
- lattice/code/advanced_coding_2026_12_18/simulator/plane_omega_sim.py
- lattice/code/advanced_coding_2026_12_18/simulator/results.json
- lattice/code/advanced_coding_2026_12_18/simulator/run_simulator.py
- lattice/code/advanced_coding_2026_12_18/simulator/test_simulator.py
