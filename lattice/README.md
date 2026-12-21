# Root-Level Lattice Test Entrypoints

This folder preserves two compatibility test entrypoints. The complete package
contents and primary documentation are in the Sol AI Lattice subsystem:

- [Chip / Plane / Q9 audit package](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md)
- [Flash-fix package](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/README.md)

The tests here delegate to those canonical packages. The chip-audit suite's
optional staged-package check looks for `~/workspace/your_files` and skips if
it is absent. The flash-fix checks do not perform a hardware flash.
