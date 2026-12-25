# Lattice cheat sheets and papers

[Start here](start-here.md) for the setup and selected-check launcher.
[Shortcuts](shortcuts.md) provides concise links to selected papers.

This folder collects Lattice design notes, cheat sheets, and historical paper
packages. They describe proposed designs and simulations, not deployed systems,
hardware certification, or independent audit. Older documents and recorded test
results are historical; check their dates and scope rather than assuming every
configuration is current.

## Start here

- [Act lifecycle paper](SOL_LATTICE_PLANE_ACT_LIFECYCLE_PAPER_2026-12-19.md):
  a simulated integration harness and its limitations.
- [VLAN mapping cheat sheet](SOL_LATTICE_VLAN_CHEAT_SHEET_2026-12-19.md):
  the paper mapping and its associated simulation.
- [Deep Paper Layer](deep-paper-layer-2026-12-19/README.md):
  specifications, test plans, and assurance documents.
- [Security operations cheat sheet](SOC2_SECURITY_OPS_CHEAT_SHEET_2026-12-19.md):
  paper status; SOC 2 compliance and an independent audit are not established.
- [Sol Lattice subsystem README](../../README.md): the advisory core and its
  interactive simulation demo.

The lifecycle paper describes simulated cryptographic interfaces; its tests
are not evidence of production cryptography or a real hardware deployment.
The documents include different dated network plans, including superseded
material. Review the applicable record before using any configuration.

## Run the related checks

From the repository root:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\test_sol_ai_lattice.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\lattice\code\act-lifecycle-2026-12-19\test_act_lifecycle.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\lattice\code\vlan_mapping_2026_12_19\test_vlan_mapping.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\lattice\code\deep-paper-layer-2026-12-19\test_assurance_validator.py
```

These are separate checks: the core, lifecycle, and VLAN tests exercise
simulated software; the assurance validator checks selected paper tables and
its own error handling. They do not verify all claims in this folder, certify
the system, or test real networks or hardware. The
[master test plan](deep-paper-layer-2026-12-19/plans/01_MASTER_TEST_PLAN.md)
describes additional planned work, not necessarily completed tests.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 34 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [deep-paper-layer-2026-12-19/](deep-paper-layer-2026-12-19/README.md)

## Manifest

- [CHEAT_SHEET_FLASH_FIX_2026-12-19.md](CHEAT_SHEET_FLASH_FIX_2026-12-19.md)
- [CHEAT_SHEET_GATEWAY_WIREGUARD_10_99_2026-12-19.md](CHEAT_SHEET_GATEWAY_WIREGUARD_10_99_2026-12-19.md)
- [CHEAT_SHEET_LPF_PIN_FIX_NITROKEY_2026-12-19.md](CHEAT_SHEET_LPF_PIN_FIX_NITROKEY_2026-12-19.md)
- [CHEAT_SHEET_OMEGA_HW_CONTRACTS_2026-12-19.md](CHEAT_SHEET_OMEGA_HW_CONTRACTS_2026-12-19.md)
- [CHEAT_SHEET_OMEGA_NON_SHIP_BUNDLE_2026-12-19.md](CHEAT_SHEET_OMEGA_NON_SHIP_BUNDLE_2026-12-19.md)
- [CHEAT_SHEET_OMEGA_SEQUENCE_2026-12-19.md](CHEAT_SHEET_OMEGA_SEQUENCE_2026-12-19.md)
- [CHEAT_SHEET_OMEGA_UDP_NONCE_FIX_2026-12-19.md](CHEAT_SHEET_OMEGA_UDP_NONCE_FIX_2026-12-19.md)
- [CHEAT_SHEET_PLANE_BASE_OMEGA_OS_OPS_2026-12-19.md](CHEAT_SHEET_PLANE_BASE_OMEGA_OS_OPS_2026-12-19.md)
- [CHEAT_SHEET_RULINGS_WIREGUARD_10_255_2026-12-19.md](CHEAT_SHEET_RULINGS_WIREGUARD_10_255_2026-12-19.md)
- [IP_MAPPING_REPLACED_2026-12-15.md](IP_MAPPING_REPLACED_2026-12-15.md)
- [LATTICE_255_COMPLETION_PASS_2026-12-10.md](LATTICE_255_COMPLETION_PASS_2026-12-10.md)
- [LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md](LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md)
- [LATTICE_255_CROSS_PLATFORM_DEPLOYMENT_RevB_2026-12-10.md](LATTICE_255_CROSS_PLATFORM_DEPLOYMENT_RevB_2026-12-10.md)
- [LATTICE_255_CRYPTO_AGILITY_ANNEX_2026-12-11.md](LATTICE_255_CRYPTO_AGILITY_ANNEX_2026-12-11.md)
- [LATTICE_255_SHIELD_COMPLETE_2026-12-12.md](LATTICE_255_SHIELD_COMPLETE_2026-12-12.md)
- [LATTICE_255_TWO_MINUTE_EXPLANATION_2026-12-11.md](LATTICE_255_TWO_MINUTE_EXPLANATION_2026-12-11.md)
- [LATTICE_ADVISORY_AI_BUILD_2026-12-11.md](LATTICE_ADVISORY_AI_BUILD_2026-12-11.md)
- [LATTICE_COMMANDS_SHEET.md](LATTICE_COMMANDS_SHEET.md)
- [LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md](LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md)
- [LATTICE_CRYPTOGRAPHY_255_CHECKED_NOTE_2026-12-11.md](LATTICE_CRYPTOGRAPHY_255_CHECKED_NOTE_2026-12-11.md)
- [LATTICE_ENERGY_MATH_NOTE_2026-12-10.md](LATTICE_ENERGY_MATH_NOTE_2026-12-10.md)
- [LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md](LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md)
- [LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md](LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md)
- [LATTICE_QUANTUM_AMENDMENT.md](LATTICE_QUANTUM_AMENDMENT.md)
- [LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md](LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md)
- [LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md](LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md)
- [LATTICE_STORYBOARD_PITCH_CHECKED_NOTE_2026-12-11.md](LATTICE_STORYBOARD_PITCH_CHECKED_NOTE_2026-12-11.md)
- [README.md](README.md)
- [RUN_ME.py](RUN_ME.py)
- [shortcuts.md](shortcuts.md)
- [SOC2_SECURITY_OPS_CHEAT_SHEET_2026-12-19.md](SOC2_SECURITY_OPS_CHEAT_SHEET_2026-12-19.md)
- [SOL_LATTICE_PLANE_ACT_LIFECYCLE_PAPER_2026-12-19.md](SOL_LATTICE_PLANE_ACT_LIFECYCLE_PAPER_2026-12-19.md)
- [SOL_LATTICE_VLAN_CHEAT_SHEET_2026-12-19.md](SOL_LATTICE_VLAN_CHEAT_SHEET_2026-12-19.md)
- [start-here.md](start-here.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
