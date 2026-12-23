# Chip / SOL Lattice / Plane / Q9 Audit

This folder contains the dated paper-and-simulation audit and a test for its
key topics and arithmetic:

- `CHIP_LATTICE_PLANE_Q9_AUDIT_2026-12-19.md` is the primary audit, including
  status, cross-checks, decisions, and remaining work.
- `test_chip_lattice_plane_q9_audit.py` checks required audit topics and basic
  arithmetic. It also checks optional staged package files under
  `~/workspace/your_files`; that check is skipped when the directory is absent.

Run the local checks with:

```sh
python -m unittest -v test_chip_lattice_plane_q9_audit.py
```

This is documentation and test coverage only. It does not validate physical
hardware, authorize flashing, or claim fabrication, deployment, certification,
or an independent audit. See the audit for detailed limits and open decisions.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [CHIP_LATTICE_PLANE_Q9_AUDIT_2026-12-19.md](CHIP_LATTICE_PLANE_Q9_AUDIT_2026-12-19.md)
- [README.md](README.md)
- [test_chip_lattice_plane_q9_audit.py](test_chip_lattice_plane_q9_audit.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
