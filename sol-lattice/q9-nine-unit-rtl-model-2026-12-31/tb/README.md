# Testbenches — Q9 nine-unit simulation model

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

- `tb_q9_units.v` — self-checking bench for the coin, SUM gate and
  readout sampler against the closed forms of the Python models;
  prints a RESULT line with exact check counts.
- `tb_q9_top.v` — self-checking bench for the nine-unit top level:
  basis-state coin readback on all nine units and the symbol SUM path.
- `tb_q9_crosscheck.v` — vector-driven bench used by
  `../test_q9_nine_unit_rtl_model.py` to compare the RTL against the
  Python models of record on identical inputs (plusargs MODE and N,
  vector files read from the working directory).

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [README.md](README.md)
- [tb_q9_crosscheck.v](tb_q9_crosscheck.v)
- [tb_q9_top.v](tb_q9_top.v)
- [tb_q9_units.v](tb_q9_units.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
