# Flash-Fix Test Entrypoint

This folder contains a compatibility test runner for the canonical
[flash-fix package](../../../sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/README.md).
The RTL, constraints, gated scripts, and package tests are maintained there.

Run the canonical test suite from this folder with:

```sh
python -m unittest -v test_flash_fix.py
```

These checks do not flash hardware. A real flash remains subject to the
canonical package's explicit bench-sign-off and order gates.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 2 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [README.md](README.md)
- [test_flash_fix.py](test_flash_fix.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
