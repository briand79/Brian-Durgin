# RTL — Q9 nine-unit simulation model

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Classical fixed-point simulation model of the Quantum Nine Prime
mathematics, for simulators such as Icarus Verilog. Not a physical
nine-state device.

- `q9_coin_vec.v` — the C9 coin, C9 = (2/9)J9 − I9, on one nine-amplitude
  complex unit vector (signed Q8.24), plus the `q9_prob_vec` measurement
  probability module (unsigned Q2.30).
- `q9_sum_gate.v` — the entangling SUM gate modulo 9,
  |a, b> → |a, (a + b) mod 9>, exact integer arithmetic.
- `q9_readout_sampler.v` — the 9×9 readout confusion sampler
  (sigma = 0.35), inverse CDF over Q0.32 cumulative thresholds, uniform
  supplied by the caller.
- `q9_nine_unit_top.v` — nine units with amplitude and symbol
  registers; applies the coin to all nine units through one shared
  datapath and the SUM gate on the symbol registers.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 5 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [q9_coin_vec.v](q9_coin_vec.v)
- [q9_nine_unit_top.v](q9_nine_unit_top.v)
- [q9_readout_sampler.v](q9_readout_sampler.v)
- [q9_sum_gate.v](q9_sum_gate.v)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
