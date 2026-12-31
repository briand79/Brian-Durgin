# Galactus-255 Hardened v2 + P1 ECP5-5G bitstream (December 31, 2026)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This package rebuilds the Galactus-255 Hardened v2 ECP5-5G bitstream with the P1 Law 1 plant-life protection (`E_PLANT_LIFE`, effects bit 6). Simulation, synthesis, place-and-route, and bitstream packing only. No physical board was flashed.

## Sources

- Hardened v2 RTL, top module `galactus255_board`, and the ECP5-5G Evaluation Board flow from `sol-lattice/galactus255-hardened-v2-2026-12-30/` and the Option C constraints.
- P1 RTL from `sol-lattice/galactus255-p1-cleanup-2026-12-30/`: `eight_laws_gate.v` and `sol_lattice_envelope.v`.
- Target: LFE5UM5G-85F-8BG381C, CABGA381, speed grade 8, seed 1, 48 MHz core constraint, `constraints/ecp5_evn.lpf`.

Law 1 plant-life bit 6 produces a final latched Eight Laws verdict `0x02`. The envelope checker refuses datagrams with effects bit 6 as `0x1D`.

## Build

```bash
yosys -p "read_verilog -I rtl rtl/*.v; synth_ecp5 -top galactus255_board -json galactus255_hardened_v2_p1.json"
nextpnr-ecp5 --um5g-85k --package CABGA381 --speed 8 \
  --json galactus255_hardened_v2_p1.json --lpf constraints/ecp5_evn.lpf \
  --freq 48 --seed 1 --textcfg galactus255_hardened_v2_p1.config
ecppack --compress galactus255_hardened_v2_p1.config galactus255_hardened_v2_p1.bit --svf galactus255_hardened_v2_p1.svf
```

## Results

- Core Fmax 67.29 MHz (PASS at 48 MHz).
- Yosys LUT4 32,545; TRELLIS_FF 25,733 / 83,640; DP16KD 37 / 208; MULT18X18D 2 / 156.
- `tb_eight_laws_p1`: 40/40 PASS.
- `tb_hardening_v2`: 147/147 PASS.
- `tb_sol_lattice_envelope`: 39/39 PASS.
- Bitstream header part string `LFE5UM5G-85F-8CABGA381`, device ID `0x81113043`.
- `galactus255_hardened_v2_p1.bit`: 1,052,199 bytes, SHA-256 `08d47937035131b612f0f9551a29ba05b3b33b67d82d39b702a56ea77109c30a`.
- `galactus255_hardened_v2_p1.svf`: 2,225,360 bytes, SHA-256 `63788ae0f6b40a2f0b278bf846a104c7411df2d9297c5980198604a41c703509`.

See `TIMING_AND_UTILIZATION_REPORT.md` for the full timing, utilization, and Law 1 bit 6 synthesis record.

## Package check

```bash
pytest -v sol-lattice/galactus255-hardened-v2-p1-bitstream-2026-12-31/test_p1_bitstream_package.py
```

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 9 tracked files and 4 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [constraints/](constraints/README.md)
- [logs/](logs/README.md)
- [rtl/](rtl/README.md)
- [tb/](tb/README.md)

## Manifest

- [galactus255_hardened_v2_p1.bit](galactus255_hardened_v2_p1.bit)
- [galactus255_hardened_v2_p1.json](galactus255_hardened_v2_p1.json)
- [galactus255_hardened_v2_p1.svf](galactus255_hardened_v2_p1.svf)
- [nextpnr_ecp5_p1_report.json](nextpnr_ecp5_p1_report.json)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [synth_ecp5_stat.txt](synth_ecp5_stat.txt)
- [test_p1_bitstream_package.py](test_p1_bitstream_package.py)
- [TIMING_AND_UTILIZATION_REPORT.md](TIMING_AND_UTILIZATION_REPORT.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
