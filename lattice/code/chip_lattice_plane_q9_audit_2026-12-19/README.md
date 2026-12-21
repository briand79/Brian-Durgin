# Chip Lattice Audit Test Entrypoint

This folder contains a compatibility test runner for the canonical
[chip / Plane / Q9 audit package](../../../sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md).
The audit report, test suite, and optional staged-package checks are maintained
there.

Run the canonical test suite from this folder with:

```sh
python -m unittest -v test_chip_lattice_plane_q9_audit.py
```

The runner does not access hardware or authorize flashing.
