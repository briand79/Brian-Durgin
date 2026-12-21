# Repo dedupe / single source of truth audit — Rank 6

Read-only audit. Nothing in the repo was deleted, moved or modified. Reclaimable bytes are arithmetic only, for if Brian later orders removal item by item.

## Exact totals

- Repo root scanned: `/home/hatch/workspace/Brian-Durgin`
- Files hashed (excluding .git internals): 304
- Bytes hashed: 4577129
- Distinct sha256 hashes: 182
- Unique-hash sole-master files: 101 (3698102 bytes) — never delete, no second copy exists in the repo
- Exact-duplicate groups: 81
- Files inside duplicate groups: 203
- Redundant copies beyond one canonical per group: 122
- Reclaimable bytes if Brian later orders every redundant copy removed: 546349
- Empty files: 0
- Excluded .git internals: 332 files, 3990594 bytes
- Near-duplicate basename groups (same name, different content): 7
- Near-duplicate normalized-name groups (date, copy or nested suffix stripped, different content): 0
- Maximal identical directory-tree groups: 4
- Nested candidate directories: 22
- Never-delete paths (sole masters plus canonical copies plus MASTER-named plus root README): 182

## Split by system and area

| area | files | bytes |
|---|---:|---:|
| (root) | 1 | 1259 |
| bitcoin | 3 | 68915 |
| lattice | 290 | 4461063 |
| q9 | 10 | 45892 |
| cheat-sheets | 25 | 527780 |
| code | 278 | 4048090 |
| (other) | 1 | 1259 |

## Largest files

| bytes | path |
|---:|---|
| 2474388 | `lattice/code/advanced_coding_2026_12_18/simulator/results.json` |
| 242132 | `lattice/code/255_LATTICE_MASTER_2026-12-13.py` |
| 178147 | `lattice/cheat-sheets/LATTICE_255_COMPLETION_PASS_2026-12-10.md` |
| 91255 | `lattice/code/advanced_coding_2026_12_18/c_crypto/test_vectors.h` |
| 66502 | `lattice/code/advanced_coding_2026_12_18/simulator/run_simulator.py` |
| 64756 | `bitcoin/cheat-sheets/BITCOIN_PROJECT_BRIEF.md` |
| 42162 | `lattice/cheat-sheets/LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md` |
| 34620 | `lattice/cheat-sheets/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT_RevB_2026-12-10.md` |
| 34263 | `lattice/code/advanced_coding_2026_12_18/simulator/plane_omega_sim.py` |
| 28237 | `lattice/cheat-sheets/LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md` |
| 26152 | `lattice/cheat-sheets/LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md` |
| 24257 | `lattice/cheat-sheets/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md` |
| 23720 | `lattice/cheat-sheets/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md` |
| 23621 | `lattice/code/advanced_coding_2026_12_18/simulator/test_simulator.py` |
| 22604 | `lattice/code/advanced_coding_2026_12_18/proofs/proofs.py` |
| 21636 | `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/build/timing_report.json` |
| 16401 | `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/test_b_network_crypto.py` |
| 16401 | `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/test_b_network_crypto.py` |
| 15794 | `lattice/cheat-sheets/LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md` |
| 15113 | `lattice/cheat-sheets/LATTICE_COMMANDS_SHEET.md` |

## Nested duplicate trees

Identical tree means the same relative paths with the same sha256 under each directory. Only maximal groups are listed; identical subdirectories inside them are not repeated.

- 22 files, 95986 bytes each, tree sha256 `f71fbeabb73e62d1`:
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested`
- 21 files, 54519 bytes each, tree sha256 `a5db4984f512c671`:
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE`
- 19 files, 86500 bytes each, tree sha256 `58e08f19f6fd5daa`:
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO`
- 16 files, 86969 bytes each, tree sha256 `5022c95be668ba30`:
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL`

### Nested candidate directories

Flagged by repeated path component, nested wrapper, or dated wrapper around a same-name child. Fully duplicated outside means every file inside also has a copy outside that directory; unique-hash files inside are sole masters and block wholesale removal.

| files | bytes | unique inside | fully duplicated outside | flags | path |
|---:|---:|---:|---|---|---|
| 22 | 95986 | 0 | true | repeated component A_RTL | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL` |
| 22 | 95986 | 0 | true | repeated component A_RTL | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL` |
| 22 | 95986 | 0 | true | nested wrapper A_RTL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested` |
| 22 | 95986 | 0 | true | nested wrapper A_RTL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL` |
| 16 | 86969 | 0 | true | nested wrapper D_OS_AI_HIL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested` |
| 16 | 86969 | 0 | true | nested wrapper D_OS_AI_HIL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL` |
| 19 | 86500 | 0 | true | dated wrapper B_NETWORK_CRYPTO_2026-12-15 around B_NETWORK_CRYPTO | `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO` |
| 21 | 54519 | 0 | true | dated wrapper C_STORAGE_FIRMWARE_2026-12-15 around C_STORAGE_FIRMWARE | `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE` |
| 9 | 38621 | 0 | true | repeated component A_RTL | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl` |
| 9 | 38621 | 0 | true | nested wrapper A_RTL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl` |
| 5 | 30420 | 0 | true | repeated component A_RTL | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb` |
| 5 | 30420 | 0 | true | nested wrapper A_RTL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb` |
| 9 | 15766 | 8 | false | repeated component EVERYTHING_PREP_A151_2026-12-16 | `lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16` |
| 1 | 14669 | 0 | true | nested wrapper D_OS_AI_HIL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/tests` |
| 4 | 10710 | 0 | true | repeated component A_RTL | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts` |
| 4 | 10710 | 0 | true | nested wrapper A_RTL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts` |
| 6 | 7832 | 0 | true | nested wrapper D_OS_AI_HIL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers` |
| 1 | 3912 | 0 | true | repeated component A_RTL | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/constraints` |
| 1 | 3912 | 0 | true | nested wrapper A_RTL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/constraints` |
| 2 | 2827 | 0 | true | nested wrapper D_OS_AI_HIL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/windows` |
| 2 | 2631 | 0 | true | nested wrapper D_OS_AI_HIL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/macos` |
| 2 | 2374 | 0 | true | nested wrapper D_OS_AI_HIL_nested | `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/linux` |

## Exact-duplicate groups and canonical map

canonical copy is the lowest-penalty path: shallow, no repeated component, no nested wrapper, no dated bundle, no build or logs dir, markdown prefers cheat-sheets, code prefers code; ties break by path order; every other copy in the group is a redundant copy only if Brian later orders removal.

- `q9/code/rtl/u9_bridge.v` — canonical, 6 copies of 12387 bytes, reclaimable 61935 bytes, sha256 `ca1a7a664d83087d`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/u9_bridge.v`
  - redundant copy: `lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/rtl/u9_bridge.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/u9_bridge.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/u9_bridge.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/u9_bridge.v`
- `q9/code/tb/tb_u9_bridge.v` — canonical, 6 copies of 9979 bytes, reclaimable 49895 bytes, sha256 `d75ad36874f6a5b4`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_u9_bridge.v`
  - redundant copy: `lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/tb/tb_u9_bridge.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_u9_bridge.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_u9_bridge.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_u9_bridge.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/sol_lattice_255_top.v` — canonical, 4 copies of 10115 bytes, reclaimable 30345 bytes, sha256 `64acacff3d77182a`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/sol_lattice_255_top.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/sol_lattice_255_top.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/sol_lattice_255_top.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_top.v` — canonical, 4 copies of 8281 bytes, reclaimable 24843 bytes, sha256 `54c9dd039e49184c`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_top.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_top.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_top.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/test_b_network_crypto.py` — canonical, 2 copies of 16401 bytes, reclaimable 16401 bytes, sha256 `f060183d96d6d25c`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/test_b_network_crypto.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_security_quorum.v` — canonical, 4 copies of 5285 bytes, reclaimable 15855 bytes, sha256 `49d67767580a6854`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_security_quorum.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_security_quorum.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_security_quorum.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/tests/test_d_os_ai_hil.py` — canonical, 2 copies of 14669 bytes, reclaimable 14669 bytes, sha256 `ccf7610462f71d02`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/tests/test_d_os_ai_hil.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/storage/sol_storage.py` — canonical, 2 copies of 14180 bytes, reclaimable 14180 bytes, sha256 `7ed08a1f100bef09`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/storage/sol_storage.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/README.md` — canonical, 3 copies of 6885 bytes, reclaimable 13770 bytes, sha256 `1a49f65ee3aec867`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/README.md`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/README.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_act_band_laws.v` — canonical, 4 copies of 4486 bytes, reclaimable 13458 bytes, sha256 `e4979360e38858da`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_act_band_laws.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_act_band_laws.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_act_band_laws.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/service_installers.py` — canonical, 2 copies of 12663 bytes, reclaimable 12663 bytes, sha256 `7388b1224a73f869`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/service_installers.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/constraints/ulx3s_v20.lpf` — canonical, 4 copies of 3912 bytes, reclaimable 11736 bytes, sha256 `f43ad80610e5a6a1`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/constraints/ulx3s_v20.lpf`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/constraints/ulx3s_v20.lpf`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/constraints/ulx3s_v20.lpf`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/ai_adapters.py` — canonical, 2 copies of 11553 bytes, reclaimable 11553 bytes, sha256 `b70366ad972933b1`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/ai_adapters.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/sol_lattice_255_ulx3s_top.v` — canonical, 4 copies of 3470 bytes, reclaimable 10410 bytes, sha256 `d63e7e5d1067656f`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/sol_lattice_255_ulx3s_top.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/sol_lattice_255_ulx3s_top.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/sol_lattice_255_ulx3s_top.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/security_state.v` — canonical, 4 copies of 3391 bytes, reclaimable 10173 bytes, sha256 `3b0188a0e69ebf4f`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/security_state.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/security_state.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/security_state.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/hil_rig.py` — canonical, 2 copies of 10046 bytes, reclaimable 10046 bytes, sha256 `e0652c286239991c`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/hil_rig.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/daemon.py` — canonical, 2 copies of 9775 bytes, reclaimable 9775 bytes, sha256 `7f99de1b3c3f0358`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/daemon.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/token_spi_slave.v` — canonical, 4 copies of 3102 bytes, reclaimable 9306 bytes, sha256 `3e5f042b9cfdf7bb`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/token_spi_slave.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/token_spi_slave.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/token_spi_slave.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/tests/test_storage.py` — canonical, 2 copies of 8703 bytes, reclaimable 8703 bytes, sha256 `fd32eba40882b78f`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/tests/test_storage.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL_ADDENDUM_2026-12-15.md` — canonical, 3 copies of 4170 bytes, reclaimable 8340 bytes, sha256 `afcdc2f6fcfeec10`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/A_RTL_ADDENDUM_2026-12-15.md`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/A_RTL_ADDENDUM_2026-12-15.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/eight_laws_gate.v` — canonical, 4 copies of 2625 bytes, reclaimable 7875 bytes, sha256 `bb7e5d87e9cfed8e`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/eight_laws_gate.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/eight_laws_gate.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/eight_laws_gate.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/crypto_layer.py` — canonical, 2 copies of 7435 bytes, reclaimable 7435 bytes, sha256 `4ee023827682f431`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/crypto_layer.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/operator_ai.py` — canonical, 2 copies of 7309 bytes, reclaimable 7309 bytes, sha256 `c45416532cf7ce8c`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/operator_ai.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_cdc.v` — canonical, 4 copies of 2389 bytes, reclaimable 7167 bytes, sha256 `aec4c1fd79054eef`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_cdc.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_cdc.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_cdc.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/run_tests.sh` — canonical, 3 copies of 3485 bytes, reclaimable 6970 bytes, sha256 `fb59f5c929f4436f`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/run_tests.sh`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/run_tests.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/mtls.py` — canonical, 2 copies of 6789 bytes, reclaimable 6789 bytes, sha256 `b76e12fc716b953f`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/mtls.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/README.md` — canonical, 2 copies of 6436 bytes, reclaimable 6436 bytes, sha256 `0f93b07238d3598f`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/README.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/signed_updates.py` — canonical, 2 copies of 6328 bytes, reclaimable 6328 bytes, sha256 `032e08d81995ff16`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/signed_updates.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/golden_model_check.py` — canonical, 3 copies of 3131 bytes, reclaimable 6262 bytes, sha256 `96b4a5f6eced1b11`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/golden_model_check.py`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/golden_model_check.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/README.md` — canonical, 2 copies of 6201 bytes, reclaimable 6201 bytes, sha256 `49ea4542366177cd`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/README.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/README.md` — canonical, 2 copies of 6166 bytes, reclaimable 6166 bytes, sha256 `7f7eff5b19aed05e`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/README.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/static_check.py` — canonical, 3 copies of 3053 bytes, reclaimable 6106 bytes, sha256 `38347740cb5c7df7`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/static_check.py`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/static_check.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/envelope.py` — canonical, 2 copies of 5690 bytes, reclaimable 5690 bytes, sha256 `50891309291cec0a`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/envelope.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/ledger.py` — canonical, 2 copies of 5643 bytes, reclaimable 5643 bytes, sha256 `d306499d5d6e868f`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/ledger.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/key_ceremony.py` — canonical, 2 copies of 4886 bytes, reclaimable 4886 bytes, sha256 `1d6968090ae76051`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/key_ceremony.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/bsp.c` — canonical, 2 copies of 4795 bytes, reclaimable 4795 bytes, sha256 `50a87fa4fc36396d`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/bsp.c`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/cdc_sync.v` — canonical, 4 copies of 1547 bytes, reclaimable 4641 bytes, sha256 `4b0ae75c53dfac1c`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/cdc_sync.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/cdc_sync.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/cdc_sync.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/tests/test_firmware_host.c` — canonical, 2 copies of 4594 bytes, reclaimable 4594 bytes, sha256 `f764e62ab64eaba7`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/tests/test_firmware_host.c`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/core.py` — canonical, 2 copies of 4056 bytes, reclaimable 4056 bytes, sha256 `4cfceb8927a632c5`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/core.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/act_band_decode.v` — canonical, 4 copies of 1285 bytes, reclaimable 3855 bytes, sha256 `1ce338b8e287a283`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/act_band_decode.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/act_band_decode.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/act_band_decode.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/ADDENDUM.md` — canonical, 2 copies of 3780 bytes, reclaimable 3780 bytes, sha256 `ecb27ec972b0930a`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/ADDENDUM.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/sol_core.py` — canonical, 2 copies of 3654 bytes, reclaimable 3654 bytes, sha256 `fac7451326d32e9a`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/sol_core.py`
- `lattice/code/A150_NEXT_SOFTWARE_ADDENDUM_2026-12-16.md` — canonical, 2 copies of 3361 bytes, reclaimable 3361 bytes, sha256 `1b869f4731acfa56`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/A150_NEXT_SOFTWARE_ADDENDUM_2026-12-16.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/wireguard.py` — canonical, 2 copies of 3250 bytes, reclaimable 3250 bytes, sha256 `e31cc0e4b5963129`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/wireguard.py`
- `lattice/code/A149_REMAINING_CODING_ADDENDUM_2026-12-15.md` — canonical, 2 copies of 3186 bytes, reclaimable 3186 bytes, sha256 `83bb29a439c514f0`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A149_REMAINING_CODING_ADDENDUM_2026-12-15.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/bootloader.c` — canonical, 2 copies of 3167 bytes, reclaimable 3167 bytes, sha256 `7dcf8fbe7eb98c3c`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/bootloader.c`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/sol_frame.c` — canonical, 2 copies of 3065 bytes, reclaimable 3065 bytes, sha256 `842b50a0f2c2d23a`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/sol_frame.c`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/include/bsp.h` — canonical, 2 copies of 2915 bytes, reclaimable 2915 bytes, sha256 `cc93e69e6dbd18bc`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/include/bsp.h`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/replay_store.py` — canonical, 2 copies of 2679 bytes, reclaimable 2679 bytes, sha256 `5545af7d4912a966`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/replay_store.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/sol_logging.py` — canonical, 2 copies of 2567 bytes, reclaimable 2567 bytes, sha256 `3c947cfb424bec2e`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/sol_logging.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/Makefile` — canonical, 3 copies of 1268 bytes, reclaimable 2536 bytes, sha256 `7034d2d85671ee27`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/Makefile`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/Makefile`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/time_sync.py` — canonical, 2 copies of 2482 bytes, reclaimable 2482 bytes, sha256 `54d1b1b94cb36a9c`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/time_sync.py`
- `lattice/code/A151_EVERYTHING_PREP_ADDENDUM_2026-12-16.md` — canonical, 2 copies of 2157 bytes, reclaimable 2157 bytes, sha256 `e9c4c705729c4bae`
  - redundant copy: `lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/A151_EVERYTHING_PREP_ADDENDUM_2026-12-16.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/windows/install-service.ps1` — canonical, 2 copies of 2146 bytes, reclaimable 2146 bytes, sha256 `1ad4e898ec9a46bc`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/windows/install-service.ps1`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/quorum_7of11.v` — canonical, 4 copies of 699 bytes, reclaimable 2097 bytes, sha256 `bb1403635a2316bb`
  - redundant copy: `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/quorum_7of11.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/quorum_7of11.v`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/quorum_7of11.v`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/build_bitstream.sh` — canonical, 3 copies of 1041 bytes, reclaimable 2082 bytes, sha256 `48e776e4b06a19f0`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/build_bitstream.sh`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/build_bitstream.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/test_sol_frame.c` — canonical, 2 copies of 2007 bytes, reclaimable 2007 bytes, sha256 `fef4b96038342fae`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/test_sol_frame.c`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/fuzz_parser.py` — canonical, 2 copies of 1989 bytes, reclaimable 1989 bytes, sha256 `5baee562c43b8b53`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/fuzz_parser.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/ADDENDUM_C_STORAGE_FIRMWARE_2026-12-15.md` — canonical, 2 copies of 1935 bytes, reclaimable 1935 bytes, sha256 `4e086cc174a09b52`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/ADDENDUM_C_STORAGE_FIRMWARE_2026-12-15.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/bootloader.h` — canonical, 2 copies of 1909 bytes, reclaimable 1909 bytes, sha256 `3dd3855e5d20e058`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/bootloader.h`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/macos/com.planeomegaprime.node.plist` — canonical, 2 copies of 1762 bytes, reclaimable 1762 bytes, sha256 `d4c8f968ce79e982`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/macos/com.planeomegaprime.node.plist`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/ADDENDUM_B_NETWORK_CRYPTO_2026-12-15.md` — canonical, 2 copies of 1596 bytes, reclaimable 1596 bytes, sha256 `df207784b60af46a`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/ADDENDUM_B_NETWORK_CRYPTO_2026-12-15.md`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/persist.py` — canonical, 2 copies of 1434 bytes, reclaimable 1434 bytes, sha256 `754c634b0ed2a56f`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/persist.py`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/linux/plane-omega-prime.service` — canonical, 2 copies of 1343 bytes, reclaimable 1343 bytes, sha256 `18b988208bc86325`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/linux/plane-omega-prime.service`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/startup_stm32h753.c` — canonical, 2 copies of 1318 bytes, reclaimable 1318 bytes, sha256 `45b780db382b5c6f`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/startup_stm32h753.c`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/sol_frame.h` — canonical, 2 copies of 1075 bytes, reclaimable 1075 bytes, sha256 `3997ecd52483566b`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/sol_frame.h`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/linux/install.sh` — canonical, 2 copies of 1031 bytes, reclaimable 1031 bytes, sha256 `894ff2564c630f9d`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/linux/install.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/macos/install.sh` — canonical, 2 copies of 869 bytes, reclaimable 869 bytes, sha256 `fbfdafe3ca498a42`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/macos/install.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/luks_setup.sh` — canonical, 2 copies of 684 bytes, reclaimable 684 bytes, sha256 `0cbc9c60d68f6819`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/luks_setup.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/windows/uninstall-service.ps1` — canonical, 2 copies of 681 bytes, reclaimable 681 bytes, sha256 `3423ceb6f0a93d04`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/windows/uninstall-service.ps1`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/secure_erase_allstop.sh` — canonical, 2 copies of 554 bytes, reclaimable 554 bytes, sha256 `481ac732c2f0bb1a`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/secure_erase_allstop.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/linker/stm32h753zi.ld` — canonical, 2 copies of 526 bytes, reclaimable 526 bytes, sha256 `cb4b65a462f96c1d`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/linker/stm32h753zi.ld`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/readonly_system.sh` — canonical, 2 copies of 468 bytes, reclaimable 468 bytes, sha256 `cf13844796666bd8`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/readonly_system.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/smart_health.sh` — canonical, 2 copies of 454 bytes, reclaimable 454 bytes, sha256 `41ee95bfc702bcab`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/smart_health.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/ab_update.sh` — canonical, 2 copies of 449 bytes, reclaimable 449 bytes, sha256 `5de8de20d16e293f`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/ab_update.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/_guard.sh` — canonical, 2 copies of 379 bytes, reclaimable 379 bytes, sha256 `8eb968506ec3a380`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/_guard.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/config/storage.toml.example` — canonical, 2 copies of 362 bytes, reclaimable 362 bytes, sha256 `5c7a4601f46876b7`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/config/storage.toml.example`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/Makefile` — canonical, 2 copies of 330 bytes, reclaimable 330 bytes, sha256 `9362d32ac9e17c0a`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/Makefile`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/backup_restore_drill.sh` — canonical, 2 copies of 316 bytes, reclaimable 316 bytes, sha256 `932c34394d4a0def`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/backup_restore_drill.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/tests/run_firmware_host.sh` — canonical, 2 copies of 280 bytes, reclaimable 280 bytes, sha256 `120c44eae7a0f8d9`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/tests/run_firmware_host.sh`
- `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/run_tests.sh` — canonical, 2 copies of 214 bytes, reclaimable 214 bytes, sha256 `744d69c58212592b`
  - redundant copy: `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/run_tests.sh`

## Near-duplicates by name

Same basename, different content. These are not safe to dedupe by hash; each needs a content decision, and the distinct versions may both be masters.

- `README.md` — 12 files, 7 distinct contents, sizes 444, 1259, 2848, 6166, 6201, 6436, 6885
  - `README.md`
  - `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/README.md`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/README.md`
  - `lattice/code/advanced_coding_2026_12_18/c_crypto/README.md`
- `Makefile` — 7 files, 4 distinct contents, sizes 330, 798, 1268, 2967
  - `lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/Makefile`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/Makefile`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/Makefile`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/Makefile`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/Makefile`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/Makefile`
  - `lattice/code/advanced_coding_2026_12_18/c_crypto/Makefile`
- `run_tests.sh` — 6 files, 3 distinct contents, sizes 48, 214, 3485
  - `lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/scripts/run_tests.sh`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/run_tests.sh`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/run_tests.sh`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/run_tests.sh`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/run_tests.sh`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/run_tests.sh`
- `sol_lattice_255_top.v` — 5 files, 2 distinct contents, sizes 2163, 10115
  - `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/sol_lattice_255_top.v`
  - `lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/rtl/sol_lattice_255_top.v`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/sol_lattice_255_top.v`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/sol_lattice_255_top.v`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/sol_lattice_255_top.v`
- `ulx3s_v20.lpf` — 5 files, 2 distinct contents, sizes 3912, 4025
  - `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/constraints/ulx3s_v20.lpf`
  - `lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/constraints/ulx3s_v20.lpf`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/constraints/ulx3s_v20.lpf`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/constraints/ulx3s_v20.lpf`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/constraints/ulx3s_v20.lpf`
- `install.sh` — 4 files, 2 distinct contents, sizes 869, 1031
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/linux/install.sh`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/macos/install.sh`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/linux/install.sh`
  - `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/macos/install.sh`
- `results.json` — 2 files, 2 distinct contents, sizes 4047, 2474388
  - `lattice/code/advanced_coding_2026_12_18/proofs/results.json`
  - `lattice/code/advanced_coding_2026_12_18/simulator/results.json`

### Near-duplicates by normalized name


## Clean-code violations

- scope: code extensions .py .c .h .v .sv .sh .ps1 .ld .service .plist .example .lpf plus Makefile; markdown, text and json excluded
- hash: every line containing the hash character, then split into shebang, C preprocessor, Verilog hash syntax, hash comment approx, other; C preprocessor and Verilog delay syntax are language syntax, counted because the clean rule bans the character, not because they are comments
- comments: Python by tokenizer COMMENT tokens exact; shell and PowerShell by hash at start or after whitespace, string contents can false-positive; C, header and Verilog by slash-slash or block markers after stripping quoted strings on that line, block state carried across lines
- output: Python by AST call to the builtin output function exact; C by printf family names; shell by echo or printf at command start; PowerShell by Write-Host, Write-Output or echo at command start; Verilog by system output tasks
- dollar: every line containing the dollar character, split into Verilog system task, shell or Makefile variable, other; shell variables and Verilog system tasks are language syntax, counted under the character ban
- docstrings: Python AST module, class and function docstrings
- incomplete_markers: lines naming TODO, FIXME, XXX, placeholder, stub, NotImplemented in code, plus Python functions whose whole body is pass, a constant, or raising the not-implemented error

| type | count | files affected |
|---|---:|---:|
| c_output_call_lines | 14 | 7 |
| c_preprocessor_lines | 218 | 36 |
| c_style_comment_lines | 0 | 0 |
| code_files_binary_skipped | 0 | 0 |
| code_files_scanned | 231 | 0 |
| dollar_char_lines | 484 | 75 |
| dollar_char_occurrences | 699 | 0 |
| dollar_other_lines | 62 | 11 |
| hash_char_lines | 825 | 114 |
| hash_char_occurrences | 834 | 0 |
| hash_comment_lines_approx | 212 | 5 |
| hash_other_lines | 2 | 1 |
| incomplete_marker_lines | 21 | 10 |
| powershell_output_command_lines | 18 | 4 |
| python_comment_tokens | 215 | 7 |
| python_docstrings | 49 | 1 |
| python_incomplete_functions | 11 | 3 |
| python_parse_errors | 0 | 0 |
| python_print_calls | 63 | 14 |
| python_tokenize_errors | 0 | 0 |
| shebang_lines | 31 | 31 |
| shell_comment_lines | 4 | 4 |
| shell_output_command_lines | 109 | 24 |
| shell_variable_lines | 304 | 41 |
| verilog_hash_lines | 362 | 47 |
| verilog_output_task_lines | 87 | 23 |
| verilog_system_task_lines | 118 | 23 |

### Top files by violation count

- 726 — `lattice/code/255_LATTICE_MASTER_2026-12-13.py` — dollar_char_lines=4, dollar_other_lines=4, hash_char_lines=211, hash_comment_lines_approx=208, hash_other_lines=2, incomplete_marker_lines=10, python_comment_tokens=209, python_docstrings=49, python_incomplete_functions=7, python_print_calls=21, shebang_lines=1
- 86 — `lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/Makefile` — dollar_char_lines=43, shell_variable_lines=43
- 60 — `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_top.v` — dollar_char_lines=6, hash_char_lines=22, verilog_hash_lines=22, verilog_output_task_lines=4, verilog_system_task_lines=6
- 60 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/run_tests.sh` — dollar_char_lines=24, hash_char_lines=1, shebang_lines=1, shell_output_command_lines=10, shell_variable_lines=24
- 60 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_top.v` — dollar_char_lines=6, hash_char_lines=22, verilog_hash_lines=22, verilog_output_task_lines=4, verilog_system_task_lines=6
- 60 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/run_tests.sh` — dollar_char_lines=24, hash_char_lines=1, shebang_lines=1, shell_output_command_lines=10, shell_variable_lines=24
- 60 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_top.v` — dollar_char_lines=6, hash_char_lines=22, verilog_hash_lines=22, verilog_output_task_lines=4, verilog_system_task_lines=6
- 60 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/run_tests.sh` — dollar_char_lines=24, hash_char_lines=1, shebang_lines=1, shell_output_command_lines=10, shell_variable_lines=24
- 60 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_top.v` — dollar_char_lines=6, hash_char_lines=22, verilog_hash_lines=22, verilog_output_task_lines=4, verilog_system_task_lines=6
- 48 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/service_installers.py` — dollar_char_lines=24, dollar_other_lines=24
- 48 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/service_installers.py` — dollar_char_lines=24, dollar_other_lines=24
- 46 — `lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/tb_security_quorum.v` — dollar_char_lines=7, hash_char_lines=13, incomplete_marker_lines=1, verilog_hash_lines=13, verilog_output_task_lines=5, verilog_system_task_lines=7
- 46 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/tb_security_quorum.v` — dollar_char_lines=7, hash_char_lines=13, incomplete_marker_lines=1, verilog_hash_lines=13, verilog_output_task_lines=5, verilog_system_task_lines=7
- 46 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/tb_security_quorum.v` — dollar_char_lines=7, hash_char_lines=13, incomplete_marker_lines=1, verilog_hash_lines=13, verilog_output_task_lines=5, verilog_system_task_lines=7
- 46 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/tb_security_quorum.v` — dollar_char_lines=7, hash_char_lines=13, incomplete_marker_lines=1, verilog_hash_lines=13, verilog_output_task_lines=5, verilog_system_task_lines=7
- 42 — `lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/scripts/build_ulx3s.sh` — dollar_char_lines=20, hash_char_lines=1, shebang_lines=1, shell_variable_lines=20
- 39 — `lattice/code/grok_audit_fixes_2026_12_18/tb/tb_grok_audit_fixes.v` — dollar_char_lines=4, hash_char_lines=14, verilog_hash_lines=14, verilog_output_task_lines=3, verilog_system_task_lines=4
- 38 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/build_bitstream.sh` — dollar_char_lines=16, hash_char_lines=1, shebang_lines=1, shell_output_command_lines=4, shell_variable_lines=16
- 38 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/build_bitstream.sh` — dollar_char_lines=16, hash_char_lines=1, shebang_lines=1, shell_output_command_lines=4, shell_variable_lines=16
- 38 — `lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/build_bitstream.sh` — dollar_char_lines=16, hash_char_lines=1, shebang_lines=1, shell_output_command_lines=4, shell_variable_lines=16

## Single source of truth recommendation

- Keep one canonical copy per exact-duplicate group, listed above; redundant copies are candidates only on Brian's later item-by-item order.
- Never delete sole-master unique-hash files: 101 files. Full list is in results.json under single_source_of_truth.sole_master_unique_hash_files.
- Never delete MASTER-named files without review, even where a duplicate exists: 4 files.
  - `lattice/code/255_LATTICE_MASTER_2026-12-13.py`
  - `q9/cheat-sheets/00_MASTER_FORMULAS_ALL_FILES_2026-12-15.md`
  - `q9/cheat-sheets/QUANTUM_NINE_PRIME_MASTER_BUILD_FILM_A89UPDATE_POSTKIT_2026-12-13.md`
  - `q9/cheat-sheets/QUANTUM_NINE_PRIME_MASTER_BUILD_FILM_POSTKIT_2026-12-13.md`
- Near-duplicate same-name files are version decisions, not duplicates; keep both until Brian rules which version governs.
- Nested trees that are fully duplicated outside are the safest first candidates if Brian orders cleanup; any tree with unique-hash files inside must be picked apart file by file.
- README map draft is in README_MAP_DRAFT.md beside this report. It is a draft only and was not applied to the repo.

