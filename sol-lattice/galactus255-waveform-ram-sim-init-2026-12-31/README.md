# Galactus-255 waveform RAM simulation initialization — 2026-12-31

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Fix package for finding 3 of `galactus255-fuzz-fault-suite-2026-12-30`:
reading `WAVE_DATA` (`0x1B`) before any waveform upload made `uart_tx` X for
hundreds of cycles, because the per-channel waveform banks
(`g_ch[*].bank`, 16 channels x 256 x 16-bit) in `qubit_pulse_sequencer` are
uninitialized memory in simulation. The fuzz suite itself recorded this as a
simulation artifact, not a safety fault: on hardware the banks are written by
upload or zeroed by the sequencer zero-write path before use. Of the six
fuzz findings this was the only one with no fix package; this is it.

## Fix

Simulation initialization from the testbench, as the finding prescribes:
`tb_wave_ram_init.v` zero-initializes all 16 banks hierarchically before the
read when compiled with `-DWAVE_INIT`. The RTL is not touched — the RTL
files are the protected design of record, hash-locked by the HIL suite, and
no RTL change is needed for a simulation-only artifact.

## Result (Icarus Verilog, RTL from `galactus255-selfcontained-ci-2026-12-30`)

- Control build (no init): `WAVE_DATA` read returns `0000xxxx`,
  **192 X cycles** on `uart_tx` during the read — the finding reproduces.
- Fixed build (testbench zero-init): read returns `00000000`,
  **0 X cycles** — clean.

Evidence: `wave_ram_init_results_2026-12-31.log`,
`wave_ram_init_summary_2026-12-31.json`.

## Reproduce

```sh
python3 run_wave_ram_init.py
```

This compiles and runs both builds and rewrites the results log and summary.
`test_wave_ram_init_package.py` checks the recorded results. Any testbench
that reads `WAVE_DATA` before an upload should apply the same bank
initialization; the pattern is the generate block at the top of
`tb_wave_ram_init.v`.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [README.md](README.md)
- [run_wave_ram_init.py](run_wave_ram_init.py)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [tb_wave_ram_init.v](tb_wave_ram_init.v)
- [test_wave_ram_init_package.py](test_wave_ram_init_package.py)
- [wave_ram_init_results_2026-12-31.log](wave_ram_init_results_2026-12-31.log)
- [wave_ram_init_summary_2026-12-31.json](wave_ram_init_summary_2026-12-31.json)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
