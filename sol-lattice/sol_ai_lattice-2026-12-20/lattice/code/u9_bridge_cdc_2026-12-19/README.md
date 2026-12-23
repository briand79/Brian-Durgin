# U9 Bridge CDC Simulation

This package adds RTL simulation coverage for the U9 bridge's two-flop
synchronizers. It is not a hardware test and cannot measure metastability
MTBF.

## Run

From this directory:

```sh
bash scripts/run_tests.sh
```

The script runs the base U9 bridge testbench and the CDC testbench. Both passed
on 2026-12-21:

- `PASS tb_u9_bridge`
- `PASS tb_u9_bridge_cdc`

No FPGA bitstream was produced or flashed by this test.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 3 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [rtl/](rtl/README.md)
- [scripts/](scripts/README.md)
- [tb/](tb/README.md)

## Manifest

- [make_cheat_sheet.py](make_cheat_sheet.py)
- [MASTER_NOTE.md](MASTER_NOTE.md)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
