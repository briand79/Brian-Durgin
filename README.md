# Brian-Durgin

The main Sol AI Lattice repository and subsystem documentation are under
[`sol-lattice/sol_ai_lattice-2026-12-20/`](sol-lattice/sol_ai_lattice-2026-12-20/README.md).

- [`bitcoin/`](bitcoin/README.md) contains the research brief and points to the
  supported Bitcoin code in the Sol AI Lattice subsystem.
- [`lattice/`](lattice/README.md) contains root-level compatibility test
  entrypoints for two dated lattice packages.
- [Shield layers 2 and 3](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/shield_layers23_2026-12-20/README.md)
  contains a paper/simulation study, code, and historical test output.

The repository describes paper and simulation work as such; it does not claim
that hardware has been flashed, fabricated, or deployed.

For runnable suites and their limits, see the [simulation test guide](SIMULATION_TESTS_README.md).

## Run simulations

From the repository root with Python 3.12:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\sol_lattice_demo.py --interactive
python .\sol-lattice\sol_ai_lattice-2026-12-20\test_sol_ai_lattice.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\test_quantum_nine_prime.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\plane-omega-prime\code\test_plane_omega_prime.py
```

These are simulations, not hardware control or evidence of deployment.
See the simulation test guide for more tests, dependencies, and limitations.

## README files

The following links list the README files tracked when this list was last
updated. Historical READMEs describe their own dated packages and may contain
older instructions or results.

<details>
<summary>Show all README files</summary>

<!-- readme-list:start -->
- [bitcoin/README.md](bitcoin/README.md)
- [lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md](lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md)
- [lattice/code/flash-fix-2026-12-19/README.md](lattice/code/flash-fix-2026-12-19/README.md)
- [lattice/README.md](lattice/README.md)
- [README.md](README.md)
- [SIMULATION_TESTS_README.md](SIMULATION_TESTS_README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md](sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/cad-downloads/README.md](sol-lattice/sol_ai_lattice-2026-12-20/cad-downloads/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/cad-tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/cad-tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-concept-art/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-concept-art/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/downloads/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/downloads/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase3-blackness-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase3-blackness-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase4-r0-fixes-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase4-r0-fixes-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase5-nbtin-cfrp-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase5-nbtin-cfrp-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/cad_solids_2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/cad_solids_2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/shield_layers23_2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/shield_layers23_2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/assurance/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/assurance/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/c_crypto/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/c_crypto/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank6_repo/README_MAP_DRAFT.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank6_repo/README_MAP_DRAFT.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator/README.txt](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator/README.txt)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/plane_base_omega_os_ops_2026_12_19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/plane_base_omega_os_ops_2026_12_19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/README_RUN.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/README_RUN.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/high-resolution-views/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/high-resolution-views/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/gateway-interconnect-visualizations/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/gateway-interconnect-visualizations/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/PLANE_OMEGA_PRIME_README_2026-12-19.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/PLANE_OMEGA_PRIME_README_2026-12-19.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/QUANTUM_NINE_BUILD_README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/QUANTUM_NINE_BUILD_README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/a125-hold-timer-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/a125-hold-timer-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/rulings/a149-cdc-synchronizer-ruling-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/rulings/a149-cdc-synchronizer-ruling-2026-12-20/README.md)
<!-- readme-list:end -->

</details>

## Sharing

The [exploratory CAD models and drawings](sol-lattice/sol_ai_lattice-2026-12-20/cad-downloads/README.md)
are available as a download. They require independent engineering review
before fabrication. GitHub Actions runs CAD pipeline unit tests and a STEP
round-trip geometry test on Linux and Windows, plus launcher tests on Windows.
On Linux it also generates and checks the models, drawings, and renders.

This repository is public. [`SHAREABLE_FILES.md`](SHAREABLE_FILES.md) links to
every tracked file on the current branch. The
[Event Horizon download package](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/downloads/README.md)
provides six verified ZIP bundles and a manifest.
