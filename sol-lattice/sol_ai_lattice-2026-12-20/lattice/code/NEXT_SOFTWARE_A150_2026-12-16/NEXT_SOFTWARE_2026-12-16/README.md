# A150 Next Software 2026-12-16
ECP5 synthesis/PnR/timing/bitstream (ULX3S wrapper, 25 MHz PASS, Fmax 97.40 MHz), ML-DSA-87 liboqs provider, HIL simulation. Software/testing only. No flashing, fabrication, purchase, deployment, or real enrolled key. Keys USER_SUPPLY.
Rebuild: PATH with oss-cad-suite bin, then yosys synth_ecp5, nextpnr-ecp5 --85k --package CABGA381 --freq 25, ecppack --compress. Tests: python3 -m unittest tests.test_a150 -v

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 2 tracked files and 7 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [build/](build/README.md)
- [constraints/](constraints/README.md)
- [hil/](hil/README.md)
- [ml_dsa/](ml_dsa/README.md)
- [rtl/](rtl/README.md)
- [tb/](tb/README.md)
- [tests/](tests/README.md)

## Manifest

- [A150_NEXT_SOFTWARE_ADDENDUM_2026-12-16.md](A150_NEXT_SOFTWARE_ADDENDUM_2026-12-16.md)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
