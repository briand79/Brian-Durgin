# Galactus-255 Option C CDC Chip Upgrade (2026-12-30)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This folder holds the verified Galactus-255 FPGA Option C (Hybrid Tiered CDC Synchronizer) chip upgrade package.

Read [README_OPTION_C_2026-12-30.md](README_OPTION_C_2026-12-30.md) for the design notes, verification results, integration paths, and SHA-256 checksums.

Status: RTL simulation and ECP5-5G synthesis/place-and-route only. No physical board was flashed.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 14 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [cdc_sync.v](cdc_sync.v)
- [ecp5_evn.lpf](ecp5_evn.lpf)
- [galactus255_board.v](galactus255_board.v)
- [galactus255_top.v](galactus255_top.v)
- [gen_pins.py](gen_pins.py)
- [option_c_synth_report_2026-12-30.md](option_c_synth_report_2026-12-30.md)
- [README.md](README.md)
- [README_OPTION_C_2026-12-30.md](README_OPTION_C_2026-12-30.md)
- [redteam_monitor.v](redteam_monitor.v)
- [run_tests.sh](run_tests.sh)
- [tb_cdc_option_c.v](tb_cdc_option_c.v)
- [tb_redteam_monitor.v](tb_redteam_monitor.v)
- [test_cdc_option_c_hil.py](test_cdc_option_c_hil.py)
- [uart_bus_bridge.v](uart_bus_bridge.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
