# Brian-Durgin

[Start here](START_HERE.md) for subsystem setup, shortcuts, and tests.
On Windows, `RUN_SOL_LATTICE.cmd` runs the default simulation and keeps the
result window open; `TRY_SOL_LATTICE.cmd` lets you choose simulated inputs.
For a visual interface, use `VISUAL_SOL_LATTICE.cmd`.
Use `BROWSE_SOL_LATTICE.cmd` to browse the extracted files and subsystems.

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
For a Python environment and optional dependencies, see the [setup guide](SETUP.md).
See [run examples](RUN_EXAMPLES.md) and [recovery guidance](RECOVERY_GUIDE.md)
for the main runnable components.
See the [backup guide](BACKUP.md) for file snapshots and Git history.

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
`python generate_directory_navigation.py` to refresh the navigation.
The [shareable file index](SHAREABLE_FILES.md) groups file links into smaller
areas; its [maintenance guide](shareable-index/README.md) explains how to
refresh those pages.
The [download package builder](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/README.md)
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
- [bitcoin/cheat-sheets/README.md](bitcoin/cheat-sheets/README.md)
- [bitcoin/README.md](bitcoin/README.md)
- [lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md](lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md)
- [lattice/code/flash-fix-2026-12-19/README.md](lattice/code/flash-fix-2026-12-19/README.md)
- [lattice/code/README.md](lattice/code/README.md)
- [lattice/README.md](lattice/README.md)
- [published-updates/ec0a2f198aff0e320359109ff7c57787b647b8d9a1856f765768c2ec2bb58ab4/README.md](published-updates/ec0a2f198aff0e320359109ff7c57787b647b8d9a1856f765768c2ec2bb58ab4/README.md)
- [published-updates/README.md](published-updates/README.md)
- [README.md](README.md)
- [SIMULATION_TESTS_README.md](SIMULATION_TESTS_README.md)
- [sol-lattice/README.md](sol-lattice/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md](sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/cad-downloads/README.md](sol-lattice/sol_ai_lattice-2026-12-20/cad-downloads/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/cad-tests/README.md](sol-lattice/sol_ai_lattice-2026-12-20/cad-tests/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-concept-art/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-concept-art/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/downloads/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/downloads/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/02_Crystals_Facets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/02_Crystals_Facets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/05_GATE05_Structure/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/05_GATE05_Structure/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/09_Tests_Verification/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/09_Tests_Verification/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/11_Master_Computer_Code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/11_Master_Computer_Code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/12_Formulas_Studies/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/12_Formulas_Studies/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/local/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/local/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/advanced-test-reconstruction/source_pull/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase2-thermal-sources-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase2-thermal-sources-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase3-blackness-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase3-blackness-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase4-r0-fixes-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase4-r0-fixes-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase5-nbtin-cfrp-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-phase5-nbtin-cfrp-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-research-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate07-research-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate08-prefab-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/gate08-prefab-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/audits/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/cheat-sheets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/cheat-sheets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/breeding_blanket_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/breeding_blanket_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/cad_solids_2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/cad_solids_2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/delegated_rulings_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/delegated_rulings_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/dt_fuel_addendum_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/dt_fuel_addendum_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/evening_foldin_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/evening_foldin_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/excitation_greybody_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/excitation_greybody_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/facet_bus_ruled_rerun_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/facet_bus_ruled_rerun_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/facet_bus_rulings_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/facet_bus_rulings_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/facet_tolerance_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/facet_tolerance_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/fork_tuning_em_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/fork_tuning_em_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/fork_tuning_rerun_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/fork_tuning_rerun_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/fork_tuning_tiein_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/fork_tuning_tiein_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/01_gold_rings/drawings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/01_gold_rings/drawings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/01_gold_rings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/01_gold_rings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/01_gold_rings/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/01_gold_rings/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/02_copper_z_ring/drawings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/02_copper_z_ring/drawings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/02_copper_z_ring/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/02_copper_z_ring/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/02_copper_z_ring/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/02_copper_z_ring/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/03_brass_spine/drawings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/03_brass_spine/drawings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/03_brass_spine/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/03_brass_spine/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/03_brass_spine/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/03_brass_spine/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/04_core_hubs/drawings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/04_core_hubs/drawings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/04_core_hubs/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/04_core_hubs/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/04_core_hubs/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/04_core_hubs/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/05_gear_train/drawings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/05_gear_train/drawings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/05_gear_train/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/05_gear_train/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/05_gear_train/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/05_gear_train/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/06_facets/drawings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/06_facets/drawings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/06_facets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/06_facets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/06_facets/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/06_facets/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/07_bus_cells/drawings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/07_bus_cells/drawings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/07_bus_cells/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/07_bus_cells/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/07_bus_cells/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/07_bus_cells/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/08_wobbler_cradle/drawings/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/08_wobbler_cradle/drawings/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/08_wobbler_cradle/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/08_wobbler_cradle/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/08_wobbler_cradle/src/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/08_wobbler_cradle/src/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/full_cad_2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/higher_modes_extremal_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/higher_modes_extremal_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/integration_rulings_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/integration_rulings_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_excitation_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_excitation_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_followups_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_followups_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_greybody_b2_correction_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_greybody_b2_correction_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_greybody_overtone_fit_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_greybody_overtone_fit_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_hawking_em_grav_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_hawking_em_grav_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_hawking_totals_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_hawking_totals_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_respa_qnm_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_respa_qnm_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_ringdown_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_ringdown_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_superradiance_tails_bus_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/kerr_superradiance_tails_bus_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/leaver_qnm_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/leaver_qnm_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_computer_solver_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_computer_solver_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_consolidation_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_consolidation_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_foldin_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_foldin_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_foldins_2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_foldins_2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_merge_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/master_merge_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/neutron_transport_tbr_2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/neutron_transport_tbr_2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/overtone_excitation_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/overtone_excitation_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/overtones_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/overtones_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/qnm_pseudospectrum_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/qnm_pseudospectrum_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/ringdown_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/ringdown_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/scalar_wave_solver_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/scalar_wave_solver_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/ship_integration_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/ship_integration_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/ship_power_ledger_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/ship_power_ledger_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/ship_rulings_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/ship_rulings_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/tails_superradiance_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/tails_superradiance_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/teukolsky_em_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/teukolsky_em_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/teukolsky_grav_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/teukolsky_grav_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/teukolsky_kerr_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/teukolsky_kerr_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/02_Crystals_Facets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/02_Crystals_Facets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/05_GATE05_Structure/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/05_GATE05_Structure/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/09_Tests_Verification/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/09_Tests_Verification/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/11_Master_Computer_Code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/11_Master_Computer_Code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/12_Formulas_Studies/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/12_Formulas_Studies/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/local/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/local/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/11_Master_Computer_Code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/11_Master_Computer_Code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/q9-cleanup-2026-12-20/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/verified-fixes-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/wb5_high_spin_fix_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/wb5_high_spin_fix_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/wb6_kerr_extension_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/wb6_kerr_extension_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/shield_layers23_2026-12-20/README.md](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/shield_layers23_2026-12-20/README.md)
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
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank6_repo/README_MAP_DRAFT.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank6_repo/README_MAP_DRAFT.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/attestations/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/attestations/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/templates/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/evidence/templates/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/rank7_soc2/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator/README.txt](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator/README.txt)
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
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/README_RUN.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/README_RUN.md)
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
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/gerbers/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/gerbers/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/high-resolution-views/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/high-resolution-views/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/galactus-255-adapter-rev2-routed-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/gateway-interconnect-visualizations/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/gateway-interconnect-visualizations/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/hardware/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/lattice/README.md](sol-lattice/sol_ai_lattice-2026-12-20/lattice/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/PLANE_OMEGA_PRIME_README_2026-12-19.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/PLANE_OMEGA_PRIME_README_2026-12-19.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/master_addendum_lattice_omega_q9_ai_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/master_addendum_lattice_omega_q9_ai_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/omega_q9_phase_advisory_2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/omega_q9_phase_advisory_2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/advanced-fixes/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/advanced-fixes/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/negative-test/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/negative-test/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/code/verified-fixes-2026-12-19/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/README.md](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/README.md)
- [sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/QUANTUM_NINE_BUILD_README.md](sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/QUANTUM_NINE_BUILD_README.md)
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

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 24 tracked files and 6 tracked subfolders.

## Index

- [.github/](.github/README.md)
- [bitcoin/](bitcoin/README.md)
- [lattice/](lattice/README.md)
- [published-updates/](published-updates/README.md)
- [shareable-index/](shareable-index/README.md)
- [sol-lattice/](sol-lattice/README.md)

## Manifest

- [.gitignore](.gitignore)
- [BACKUP.md](BACKUP.md)
- [BROWSE_SOL_LATTICE.cmd](BROWSE_SOL_LATTICE.cmd)
- [browse_sol_lattice.py](browse_sol_lattice.py)
- [generate_directory_navigation.py](generate_directory_navigation.py)
- [generate_shareable_file_index.py](generate_shareable_file_index.py)
- [README.md](README.md)
- [RECOVERY_GUIDE.md](RECOVERY_GUIDE.md)
- [requirements-tests.txt](requirements-tests.txt)
- [RUN_EXAMPLES.md](RUN_EXAMPLES.md)
- [RUN_SOL_LATTICE.cmd](RUN_SOL_LATTICE.cmd)
- [SETUP.md](SETUP.md)
- [setup_lattice.py](setup_lattice.py)
- [SHAREABLE_FILES.md](SHAREABLE_FILES.md)
- [simulation-report.json](simulation-report.json)
- [SIMULATION_TESTS_README.md](SIMULATION_TESTS_README.md)
- [START_HERE.md](START_HERE.md)
- [test_cheat_sheet_launchers.py](test_cheat_sheet_launchers.py)
- [test_generate_directory_navigation.py](test_generate_directory_navigation.py)
- [test_generate_shareable_file_index.py](test_generate_shareable_file_index.py)
- [test_setup_lattice.py](test_setup_lattice.py)
- [test_start_page_links.py](test_start_page_links.py)
- [TRY_SOL_LATTICE.cmd](TRY_SOL_LATTICE.cmd)
- [VISUAL_SOL_LATTICE.cmd](VISUAL_SOL_LATTICE.cmd)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
