# Root-Level Lattice Test Entrypoints

This folder preserves two compatibility test entrypoints. The complete package
contents and primary documentation are in the Sol AI Lattice subsystem:

- [Chip / Plane / Q9 audit report and tests](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/chip_lattice_plane_q9_audit_2026-12-19/README.md)
- [Flash-fix files and tests](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/README.md)
- [Shield layers 2 and 3 study](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/shield_layers23_2026-12-20/README.md)

Clicking a Python file on GitHub shows its source; it does not run the test.
To run a compatibility test on a computer with Python, open a terminal at
the repository root and use one of these commands:

```powershell
python .\lattice\code\chip_lattice_plane_q9_audit_2026-12-19\test_chip_lattice_plane_q9_audit.py
python .\lattice\code\flash-fix-2026-12-19\test_flash_fix.py
```

The tests here delegate to the canonical packages. The chip-audit suite's
optional staged-package check looks for `~/workspace/your_files` and skips if
it is absent. The flash-fix checks do not perform a hardware flash.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 1 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [code/](code/README.md)

## Manifest

- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
