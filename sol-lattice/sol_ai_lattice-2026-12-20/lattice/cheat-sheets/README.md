# Lattice cheat sheets and papers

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
