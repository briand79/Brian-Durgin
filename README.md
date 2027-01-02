# Brian-Durgin

## Open simulators

- **[Sol Lattice simulator](https://briand79.github.io/Brian-Durgin/)**
- **[Phone simulator](https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html)**
- **[Laptop simulator](https://briand79.github.io/Brian-Durgin/laptop-scenario.html)**
- **[C Omega BIOS](OPEN_C_OMEGA_BIOS.md)** — boot prototype and QEMU instructions.

Open these links directly in your browser without downloading simulator files.
The C Omega BIOS shortcut opens instructions; its boot image requires QEMU,
not a browser.
In GitHub's **Files** view, open one of the top-level `OPEN_*_SIMULATOR.md`
shortcut files, then tap the launch link inside.

Scenario guides are also at the top level:
[Sol Lattice and laptop](README_SOL_LATTICE_AND_LAPTOP_SCENARIOS.md)
| [Phone](README_PHONE_SCENARIOS.md).

## Getting started

[Start here](docs/start-here.md) for subsystem setup, shortcuts, and tests.
On Windows, the launchers are under `tools/launchers/`: `RUN_SOL_LATTICE.cmd`
runs the default simulation, `TRY_SOL_LATTICE.cmd` chooses simulated inputs,
`VISUAL_SOL_LATTICE.cmd` opens the visual demo, and
`SIMULATION_WORKBENCH.cmd` opens selected other models with copy and
remembered-input controls. Use
`BROWSE_SOL_LATTICE.cmd` there to browse the extracted files and subsystems.

The main Sol AI Lattice repository and subsystem documentation are under
[`sol-lattice/sol_ai_lattice-2026-12-20/`](sol-lattice/sol_ai_lattice-2026-12-20/README.md).

- [Bitcoin subsystem](sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md)
  contains the supported prototype and its research brief.
- [Lattice compatibility tests](sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/README.md)
  are grouped with the canonical Sol AI Lattice subsystem.
- [Shield layers 2 and 3](event-horizon/research/shield_layers23_2026-12-20/README.md)
  contains a paper/simulation study, code, and historical test output.

The repository describes paper and simulation work as such; it does not claim
that hardware has been flashed, fabricated, or deployed.

For runnable suites and their limits, see the [simulation test guide](docs/simulation-tests.md).
For a Python environment and optional dependencies, see the [setup guide](docs/SETUP.md).
See [run examples](docs/run-examples.md) and [recovery guidance](docs/recovery-guide.md)
for the main runnable components.
See the [backup guide](docs/BACKUP.md) for file snapshots and Git history.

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

## Directory navigation

Each tracked folder has a README with a start guide, overview, index, manifest,
and notes. After adding or removing tracked files, stage their paths and run
`python .\tools\repository\generate_directory_navigation.py` to refresh the navigation.
The [shareable file index](SHAREABLE_FILES.md) groups file links into smaller
areas; its [maintenance guide](shareable-index/README.md) explains how to
refresh those pages.
The [download package builder](event-horizon/download-parts/README.md)
separately regenerates its downloads README.

## README files

The following links list the README files tracked when this list was last
updated. Historical READMEs describe their own dated packages and may contain
older instructions or results.

<details>
<summary>Show all README files</summary>

<!-- readme-list:start -->
- [.github/README.md](.github/README.md)
- [.github/workflows/README.md](.github/workflows/README.md)
- [docs/README.md](docs/README.md)
- [event-horizon/cad-downloads/README.md](event-horizon/cad-downloads/README.md)
- [event-horizon/cad-tests/README.md](event-horizon/cad-tests/README.md)
- [event-horizon/concept-art/README.md](event-horizon/concept-art/README.md)
- [event-horizon/download-parts/downloads/README.md](event-horizon/download-parts/downloads/README.md)
- [event-horizon/download-parts/README.md](event-horizon/download-parts/README.md)
- [event-horizon/README.md](event-horizon/README.md)
- [event-horizon/research/advanced-test-reconstruction/README.md](event-horizon/research/advanced-test-reconstruction/README.md)
- [event-horizon/research/advanced-test-reconstruction/source_pull/02_Crystals_Facets/README.md](event-horizon/research/advanced-test-reconstruction/source_pull/02_Crystals_Facets/README.md)
- [event-horizon/research/advanced-test-reconstruction/source_pull/05_GATE05_Structure/README.md](event-horizon/research/advanced-test-reconstruction/source_pull/05_GATE05_Structure/README.md)
- [event-horizon/research/advanced-test-reconstruction/source_pull/09_Tests_Verification/README.md](event-horizon/research/advanced-test-reconstruction/source_pull/09_Tests_Verification/README.md)
- [event-horizon/research/advanced-test-reconstruction/source_pull/11_Master_Computer_Code/README.md](event-horizon/research/advanced-test-reconstruction/source_pull/11_Master_Computer_Code/README.md)
- [event-horizon/research/advanced-test-reconstruction/source_pull/12_Formulas_Studies/README.md](event-horizon/research/advanced-test-reconstruction/source_pull/12_Formulas_Studies/README.md)
- [event-horizon/research/advanced-test-reconstruction/source_pull/local/README.md](event-horizon/research/advanced-test-reconstruction/source_pull/local/README.md)
- [event-horizon/research/advanced-test-reconstruction/source_pull/README.md](event-horizon/research/advanced-test-reconstruction/source_pull/README.md)
- [event-horizon/research/audits/gate07-phase2-thermal-sources-2026-12-20/README.md](event-horizon/research/audits/gate07-phase2-thermal-sources-2026-12-20/README.md)
- [event-horizon/research/audits/gate07-phase3-blackness-2026-12-20/README.md](event-horizon/research/audits/gate07-phase3-blackness-2026-12-20/README.md)
- [event-horizon/research/audits/gate07-phase4-r0-fixes-2026-12-20/README.md](event-horizon/research/audits/gate07-phase4-r0-fixes-2026-12-20/README.md)
- [event-horizon/research/audits/gate07-phase5-nbtin-cfrp-2026-12-20/README.md](event-horizon/research/audits/gate07-phase5-nbtin-cfrp-2026-12-20/README.md)
- [event-horizon/research/audits/gate07-research-2026-12-20/README.md](event-horizon/research/audits/gate07-research-2026-12-20/README.md)
- [event-horizon/research/audits/gate08-prefab-2026-12-20/README.md](event-horizon/research/audits/gate08-prefab-2026-12-20/README.md)
- [event-horizon/research/audits/README.md](event-horizon/research/audits/README.md)
- [event-horizon/research/cheat-sheets/README.md](event-horizon/research/cheat-sheets/README.md)
- [event-horizon/research/code/breeding_blanket_2026-12-19/README.md](event-horizon/research/code/breeding_blanket_2026-12-19/README.md)
- [event-horizon/research/code/cad_solids_2026-12-20/README.md](event-horizon/research/code/cad_solids_2026-12-20/README.md)
- [event-horizon/research/code/delegated_rulings_2026-12-19/README.md](event-horizon/research/code/delegated_rulings_2026-12-19/README.md)
- [event-horizon/research/code/dt_fuel_addendum_2026-12-19/README.md](event-horizon/research/code/dt_fuel_addendum_2026-12-19/README.md)
- [event-horizon/research/code/evening_foldin_2026-12-19/README.md](event-horizon/research/code/evening_foldin_2026-12-19/README.md)
- [event-horizon/research/code/excitation_greybody_2026-12-19/README.md](event-horizon/research/code/excitation_greybody_2026-12-19/README.md)
- [event-horizon/research/code/facet_bus_ruled_rerun_2026-12-19/README.md](event-horizon/research/code/facet_bus_ruled_rerun_2026-12-19/README.md)
- [event-horizon/research/code/facet_bus_rulings_2026-12-19/README.md](event-horizon/research/code/facet_bus_rulings_2026-12-19/README.md)
- [event-horizon/research/code/facet_tolerance_2026-12-19/README.md](event-horizon/research/code/facet_tolerance_2026-12-19/README.md)
- [event-horizon/research/code/fork_tuning_em_2026-12-19/README.md](event-horizon/research/code/fork_tuning_em_2026-12-19/README.md)
- [event-horizon/research/code/fork_tuning_rerun_2026-12-19/README.md](event-horizon/research/code/fork_tuning_rerun_2026-12-19/README.md)
- [event-horizon/research/code/fork_tuning_tiein_2026-12-19/README.md](event-horizon/research/code/fork_tuning_tiein_2026-12-19/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/01_gold_rings/drawings/README.md](event-horizon/research/code/full_cad_2026-12-20/01_gold_rings/drawings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/01_gold_rings/README.md](event-horizon/research/code/full_cad_2026-12-20/01_gold_rings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/01_gold_rings/src/README.md](event-horizon/research/code/full_cad_2026-12-20/01_gold_rings/src/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/02_copper_z_ring/drawings/README.md](event-horizon/research/code/full_cad_2026-12-20/02_copper_z_ring/drawings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/02_copper_z_ring/README.md](event-horizon/research/code/full_cad_2026-12-20/02_copper_z_ring/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/02_copper_z_ring/src/README.md](event-horizon/research/code/full_cad_2026-12-20/02_copper_z_ring/src/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/03_brass_spine/drawings/README.md](event-horizon/research/code/full_cad_2026-12-20/03_brass_spine/drawings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/03_brass_spine/README.md](event-horizon/research/code/full_cad_2026-12-20/03_brass_spine/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/03_brass_spine/src/README.md](event-horizon/research/code/full_cad_2026-12-20/03_brass_spine/src/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/04_core_hubs/drawings/README.md](event-horizon/research/code/full_cad_2026-12-20/04_core_hubs/drawings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/04_core_hubs/README.md](event-horizon/research/code/full_cad_2026-12-20/04_core_hubs/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/04_core_hubs/src/README.md](event-horizon/research/code/full_cad_2026-12-20/04_core_hubs/src/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/05_gear_train/drawings/README.md](event-horizon/research/code/full_cad_2026-12-20/05_gear_train/drawings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/05_gear_train/README.md](event-horizon/research/code/full_cad_2026-12-20/05_gear_train/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/05_gear_train/src/README.md](event-horizon/research/code/full_cad_2026-12-20/05_gear_train/src/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/06_facets/drawings/README.md](event-horizon/research/code/full_cad_2026-12-20/06_facets/drawings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/06_facets/README.md](event-horizon/research/code/full_cad_2026-12-20/06_facets/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/06_facets/src/README.md](event-horizon/research/code/full_cad_2026-12-20/06_facets/src/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/07_bus_cells/drawings/README.md](event-horizon/research/code/full_cad_2026-12-20/07_bus_cells/drawings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/07_bus_cells/README.md](event-horizon/research/code/full_cad_2026-12-20/07_bus_cells/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/07_bus_cells/src/README.md](event-horizon/research/code/full_cad_2026-12-20/07_bus_cells/src/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/08_wobbler_cradle/drawings/README.md](event-horizon/research/code/full_cad_2026-12-20/08_wobbler_cradle/drawings/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/08_wobbler_cradle/README.md](event-horizon/research/code/full_cad_2026-12-20/08_wobbler_cradle/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/08_wobbler_cradle/src/README.md](event-horizon/research/code/full_cad_2026-12-20/08_wobbler_cradle/src/README.md)
- [event-horizon/research/code/full_cad_2026-12-20/README.md](event-horizon/research/code/full_cad_2026-12-20/README.md)
- [event-horizon/research/code/higher_modes_extremal_2026-12-19/README.md](event-horizon/research/code/higher_modes_extremal_2026-12-19/README.md)
- [event-horizon/research/code/integration_rulings_2026-12-19/README.md](event-horizon/research/code/integration_rulings_2026-12-19/README.md)
- [event-horizon/research/code/kerr_excitation_2026-12-19/README.md](event-horizon/research/code/kerr_excitation_2026-12-19/README.md)
- [event-horizon/research/code/kerr_followups_2026-12-19/README.md](event-horizon/research/code/kerr_followups_2026-12-19/README.md)
- [event-horizon/research/code/kerr_greybody_b2_correction_2026-12-19/README.md](event-horizon/research/code/kerr_greybody_b2_correction_2026-12-19/README.md)
- [event-horizon/research/code/kerr_greybody_overtone_fit_2026-12-19/README.md](event-horizon/research/code/kerr_greybody_overtone_fit_2026-12-19/README.md)
- [event-horizon/research/code/kerr_hawking_em_grav_2026-12-19/README.md](event-horizon/research/code/kerr_hawking_em_grav_2026-12-19/README.md)
- [event-horizon/research/code/kerr_hawking_totals_2026-12-19/README.md](event-horizon/research/code/kerr_hawking_totals_2026-12-19/README.md)
- [event-horizon/research/code/kerr_respa_qnm_2026-12-19/README.md](event-horizon/research/code/kerr_respa_qnm_2026-12-19/README.md)
- [event-horizon/research/code/kerr_ringdown_2026-12-19/README.md](event-horizon/research/code/kerr_ringdown_2026-12-19/README.md)
- [event-horizon/research/code/kerr_superradiance_tails_bus_2026-12-19/README.md](event-horizon/research/code/kerr_superradiance_tails_bus_2026-12-19/README.md)
- [event-horizon/research/code/leaver_qnm_2026-12-19/README.md](event-horizon/research/code/leaver_qnm_2026-12-19/README.md)
- [event-horizon/research/code/master_computer_solver_2026-12-19/README.md](event-horizon/research/code/master_computer_solver_2026-12-19/README.md)
- [event-horizon/research/code/master_consolidation_2026-12-19/README.md](event-horizon/research/code/master_consolidation_2026-12-19/README.md)
- [event-horizon/research/code/master_foldin_2026-12-19/README.md](event-horizon/research/code/master_foldin_2026-12-19/README.md)
- [event-horizon/research/code/master_foldins_2026-12-20/README.md](event-horizon/research/code/master_foldins_2026-12-20/README.md)
- [event-horizon/research/code/master_merge_2026-12-19/README.md](event-horizon/research/code/master_merge_2026-12-19/README.md)
- [event-horizon/research/code/neutron_transport_tbr_2026-12-20/README.md](event-horizon/research/code/neutron_transport_tbr_2026-12-20/README.md)
- [event-horizon/research/code/overtone_excitation_2026-12-19/README.md](event-horizon/research/code/overtone_excitation_2026-12-19/README.md)
- [event-horizon/research/code/overtones_2026-12-19/README.md](event-horizon/research/code/overtones_2026-12-19/README.md)
- [event-horizon/research/code/qnm_pseudospectrum_2026-12-19/README.md](event-horizon/research/code/qnm_pseudospectrum_2026-12-19/README.md)
- [event-horizon/research/code/README.md](event-horizon/research/code/README.md)
- [event-horizon/research/code/ringdown_2026-12-19/README.md](event-horizon/research/code/ringdown_2026-12-19/README.md)
- [event-horizon/research/code/scalar_wave_solver_2026-12-19/README.md](event-horizon/research/code/scalar_wave_solver_2026-12-19/README.md)
- [event-horizon/research/code/ship_integration_2026-12-19/README.md](event-horizon/research/code/ship_integration_2026-12-19/README.md)
- [event-horizon/research/code/ship_power_ledger_2026-12-19/README.md](event-horizon/research/code/ship_power_ledger_2026-12-19/README.md)
- [event-horizon/research/code/ship_rulings_2026-12-19/README.md](event-horizon/research/code/ship_rulings_2026-12-19/README.md)
- [event-horizon/research/code/tails_superradiance_2026-12-19/README.md](event-horizon/research/code/tails_superradiance_2026-12-19/README.md)
- [event-horizon/research/code/teukolsky_em_2026-12-19/README.md](event-horizon/research/code/teukolsky_em_2026-12-19/README.md)
- [event-horizon/research/code/teukolsky_grav_2026-12-19/README.md](event-horizon/research/code/teukolsky_grav_2026-12-19/README.md)
- [event-horizon/research/code/teukolsky_kerr_2026-12-19/README.md](event-horizon/research/code/teukolsky_kerr_2026-12-19/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/02_Crystals_Facets/README.md](event-horizon/research/code/verified-fixes-2026-12-19/02_Crystals_Facets/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/05_GATE05_Structure/README.md](event-horizon/research/code/verified-fixes-2026-12-19/05_GATE05_Structure/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/09_Tests_Verification/README.md](event-horizon/research/code/verified-fixes-2026-12-19/09_Tests_Verification/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/11_Master_Computer_Code/README.md](event-horizon/research/code/verified-fixes-2026-12-19/11_Master_Computer_Code/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/12_Formulas_Studies/README.md](event-horizon/research/code/verified-fixes-2026-12-19/12_Formulas_Studies/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/local/README.md](event-horizon/research/code/verified-fixes-2026-12-19/local/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/11_Master_Computer_Code/README.md](event-horizon/research/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/11_Master_Computer_Code/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/README.md](event-horizon/research/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/README.md)
- [event-horizon/research/code/verified-fixes-2026-12-19/README.md](event-horizon/research/code/verified-fixes-2026-12-19/README.md)
- [event-horizon/research/code/wb5_high_spin_fix_2026-12-19/README.md](event-horizon/research/code/wb5_high_spin_fix_2026-12-19/README.md)
- [event-horizon/research/code/wb6_kerr_extension_2026-12-19/README.md](event-horizon/research/code/wb6_kerr_extension_2026-12-19/README.md)
- [event-horizon/research/README.md](event-horizon/research/README.md)
- [event-horizon/research/shield_layers23_2026-12-20/README.md](event-horizon/research/shield_layers23_2026-12-20/README.md)
- [shareable-index/README.md](shareable-index/README.md)
- [sol-lattice/README.md](sol-lattice/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/compatibility/cheat-sheets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/compatibility/cheat-sheets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/compatibility/README.md](sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/compatibility/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md](sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/images/README.md](sol-lattice/sol_ai_lattice-2026-12-20/images/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/assurance/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/assurance/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/plans/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/plans/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/specs/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/deep-paper-layer-2026-12-19/specs/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/act-lifecycle-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/act-lifecycle-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/act254_255_overlay_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/act254_255_overlay_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/c_crypto/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/c_crypto/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/proofs/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/proofs/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/formal/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/formal/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/vectors/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank4_rtl/vectors/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/include/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/include/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank5_stm32/tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank6_repo/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank6_repo/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/attestations/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/attestations/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/templates/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/templates/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/ALL_PAPERWORK_A152_2026-12-16/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/ALL_PAPERWORK_A152_2026-12-16/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/board_pnr_rerun_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/board_pnr_rerun_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/board_pnr_rerun_2026-12-19/runA2_oss/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/board_pnr_rerun_2026-12-19/runA2_oss/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/board_pnr_rerun_2026-12-19/runA_board/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/board_pnr_rerun_2026-12-19/runA_board/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/board_pnr_rerun_2026-12-19/runB_lpf/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/board_pnr_rerun_2026-12-19/runB_lpf/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/crypto_complete_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/crypto_complete_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/deep-paper-layer-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/deep-paper-layer-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/EVERYTHING_PREP_A151_2026-12-16/EVERYTHING_PREP_A151_2026-12-16/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/EVERYTHING_PREP_A151_2026-12-16/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/EVERYTHING_PREP_A151_2026-12-16/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/scripts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/scripts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/attempt0_raw_runB_lpf/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/attempt0_raw_runB_lpf/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/logs/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/logs/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/pinconstrained_run/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/pinconstrained_run/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/sources/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/galactus_board_pinconstrained_pnr_2026-12-20/sources/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/firmware/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/firmware/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/firmware/stm32h753/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/firmware/stm32h753/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/kicad/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/kicad/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/wireguard/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway-board-2026-12-19/wireguard/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/firmware/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/firmware/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/kicad/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/kicad/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_board_fixes_2026-12-19/tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gateway_wireguard_10_99/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gemini-bash-outline-bom-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/gemini-bash-outline-bom-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/grok_audit_fixes_2026_12_18/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/grok_audit_fixes_2026_12_18/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/grok_audit_fixes_2026_12_18/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/grok_audit_fixes_2026_12_18/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/grok_audit_fixes_2026_12_18/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/grok_audit_fixes_2026_12_18/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/ground_site_map_2026-12-25/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/ground_site_map_2026-12-25/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/industry_standard_rulings_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/industry_standard_rulings_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/lattice_reset_split_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/lattice_reset_split_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/lpf_pin_fix_nitrokey_2026-12-19/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/lpf_pin_fix_nitrokey_2026-12-19/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/lpf_pin_fix_nitrokey_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/lpf_pin_fix_nitrokey_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/networking_complete_2026_12_19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/networking_complete_2026_12_19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/build/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/build/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/hil/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/hil/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/ml_dsa/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/ml_dsa/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/NEXT_SOFTWARE_2026-12-16/tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/NEXT_SOFTWARE_A150_2026-12-16/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/nitrokey_split_ruling_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/nitrokey_split_ruling_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/omega_stage/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/omega_stage/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_bundle_runner_2026-12-19/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_fix_stack_2026_12_19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_fix_stack_2026_12_19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_hw_contracts_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_hw_contracts_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_next_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_next_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_non_ship_bundle/omega_reports/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_non_ship_bundle/omega_reports/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_non_ship_bundle/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_non_ship_bundle/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_sequence_2026_12_19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_sequence_2026_12_19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_udp_nonce_fix_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/omega_udp_nonce_fix_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/paper_build_package_2026-12-19/docs/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/paper_build_package_2026-12-19/docs/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/paper_build_package_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/paper_build_package_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/scripts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/scripts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/plane_base_omega_os_ops_2026_12_19/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/plane_base_omega_os_ops_2026_12_19/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/plane_base_omega_os_ops_2026_12_19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/plane_base_omega_os_ops_2026_12_19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/scripts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/A_RTL/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/A_RTL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/scripts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/constraints/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/constraints/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/scripts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/A_RTL/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/A_RTL_nested/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/B_NETWORK_CRYPTO/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/B_NETWORK_CRYPTO_2026-12-15/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/config/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/config/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/include/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/include/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/linker/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/linker/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/scripts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/storage/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/storage/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE/tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/config/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/config/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/bootloader/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/include/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/include/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/linker/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/linker/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/firmware/stm32/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/scripts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/storage/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/storage/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/C_STORAGE_FIRMWARE/tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/C_STORAGE_FIRMWARE_2026-12-15/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/linux/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/linux/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/macos/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/macos/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/windows/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/installers/windows/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL/tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/linux/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/linux/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/macos/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/macos/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/windows/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/installers/windows/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/D_OS_AI_HIL/tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/D_OS_AI_HIL_nested/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/REMAINING_CODING_ALL_2026-12-15/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/rulings_wireguard_10_255_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/rulings_wireguard_10_255_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/security_ops_integration_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/security_ops_integration_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/scripts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/scripts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/u9_bridge_cdc_2026-12-19/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/verified-fixes-2026-12-19/advanced-fixes/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/verified-fixes-2026-12-19/advanced-fixes/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/verified-fixes-2026-12-19/negative-test/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/verified-fixes-2026-12-19/negative-test/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/verified-fixes-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/verified-fixes-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/vlan_mapping_2026_12_19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/vlan_mapping_2026_12_19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/code/chip_lattice_plane_q9_audit_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/code/chip_lattice_plane_q9_audit_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/code/flash-fix-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/code/flash-fix-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/compatibility/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/gerbers/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/gerbers/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/high-resolution-views/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/high-resolution-views/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/gateway-interconnect-visualizations/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/gateway-interconnect-visualizations/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/master_addendum_lattice_omega_q9_ai_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/master_addendum_lattice_omega_q9_ai_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/omega_q9_phase_advisory_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/omega_q9_phase_advisory_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/advanced-fixes/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/advanced-fixes/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/negative-test/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/negative-test/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/code/chip_complete_2026-12-19/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/code/Q9_CHIP_NEXT_LAYER_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/code/Q9_CHIP_NEXT_LAYER_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/code/q9_phase_fault_correction_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/code/q9_phase_fault_correction_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/code/rtl/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/code/rtl/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/code/tb/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/code/tb/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/advanced-fixes/README.md](sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/advanced-fixes/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/advanced-system-test/README.md](sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/advanced-system-test/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/drive-cleanup/README.md](sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/drive-cleanup/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/driver-hostile-test/README.md](sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/driver-hostile-test/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/negative-test-fixes/README.md](sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/negative-test-fixes/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/reports/2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/reports/README.md](sol-lattice/sol_ai_lattice-2026-12-20/reports/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/a125-hold-timer-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/a125-hold-timer-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/README.md](sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/rulings/a149-cdc-synchronizer-ruling-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/rulings/a149-cdc-synchronizer-ruling-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/rulings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/sol-lattice/rulings/README.md)
- [tests/README.md](tests/README.md)
- [tools/launchers/README.md](tools/launchers/README.md)
- [tools/README.md](tools/README.md)
- [tools/repository/README.md](tools/repository/README.md)
<!-- readme-list:end -->

</details>

## Sharing

The [exploratory CAD models and drawings](event-horizon/cad-downloads/README.md)
are available as a download. They require independent engineering review
before fabrication. GitHub Actions runs CAD pipeline unit tests and a STEP
round-trip geometry test on Linux and Windows, plus launcher tests on Windows.
On Linux it also generates and checks the models, drawings, and renders.

This repository is public. [`SHAREABLE_FILES.md`](SHAREABLE_FILES.md) links to
every tracked file on the current branch. The
[Event Horizon download package](event-horizon/download-parts/downloads/README.md)
provides six verified ZIP bundles and a manifest.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 10 tracked files and 7 tracked subfolders.

## Index

- [.github/](.github/README.md)
- [docs/](docs/README.md)
- [event-horizon/](event-horizon/README.md)
- [shareable-index/](shareable-index/README.md)
- [sol-lattice/](sol-lattice/README.md)
- [tests/](tests/README.md)
- [tools/](tools/README.md)

## Manifest

- [.gitignore](.gitignore)
- [OPEN_C_OMEGA_BIOS.md](OPEN_C_OMEGA_BIOS.md)
- [OPEN_LAPTOP_SIMULATOR.md](OPEN_LAPTOP_SIMULATOR.md)
- [OPEN_PHONE_SIMULATOR.md](OPEN_PHONE_SIMULATOR.md)
- [OPEN_SOL_LATTICE_SIMULATOR.md](OPEN_SOL_LATTICE_SIMULATOR.md)
- [README.md](README.md)
- [README_PHONE_SCENARIOS.md](README_PHONE_SCENARIOS.md)
- [README_SOL_LATTICE_AND_LAPTOP_SCENARIOS.md](README_SOL_LATTICE_AND_LAPTOP_SCENARIOS.md)
- [requirements-tests.txt](requirements-tests.txt)
- [SHAREABLE_FILES.md](SHAREABLE_FILES.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
