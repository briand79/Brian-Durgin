# Galactus-255 Option C — ECP5 Synthesis and Place-and-Route Report

**Date:** December 30, 2026 (America/Chicago)  
**Target:** Lattice ECP5-5G LFE5UM5G-85F-EVN, LFE5UM5G-85F-8BG381, CABGA381, speed grade 8, seed 1  
**Top:** `galactus255_board`  
**Status:** Simulation and synthesis/place-and-route only. No physical board was flashed or tested.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

## Results

| Metric | Recorded baseline | Baseline rebuilt with current tools | Option C | Option C minus recorded baseline |
|---|---:|---:|---:|---:|
| Yosys LUT4 | 32,499 | 32,760 | 32,643 | +144 |
| TRELLIS_FF (available 83,640) | 25,696 (30.72%) | 25,696 (30.72%) | 25,701 (30.73%) | +5 |
| Post-route TRELLIS_COMB (available 83,640) | 41,013 | not run | 41,223 | +210 |
| CCU2C carry cells | 3,098 | 3,109 | 3,117 | +19 |
| DP16KD block RAM | 37 | 37 | 37 | 0 |
| MULT18X18D | 2 | 2 | 2 | 0 |
| EHXPLLL | 1 | 1 | 1 | 0 |
| Post-route core Fmax | 66.80 MHz | not run | 60.96 MHz | -5.85 MHz |
| Timing at 48 MHz | PASS | not run | PASS | — |

The design fits on the target device. Post-route Fmax is **60.96 MHz**, below the recorded baseline of 66.80 MHz, but still above the required 48 MHz. The core period is 20.833 ns and the minimum reported period is 16.405 ns, leaving approximately **4.428 ns** of margin.

The net increase is 5 flip-flops. Removing the duplicate monitor synchronizers offsets most of the added synchronizer and capture registers.

## Toolchain and commands

The current run used OSS CAD Suite 2026-12-30: Yosys 0.72+157 and nextpnr-ecp5 nextpnr-0.11.1-257-gad890a9a. The recorded baseline used Yosys 0.52; a nextpnr version was not recorded in its log. Because the tool versions differ, the full difference in Fmax cannot be attributed solely to the RTL changes.

```bash
yosys -q -l results/yosys_ecp5.log synth/synth_ecp5.ys
nextpnr-ecp5 --um5g-85k --package CABGA381 --speed 8 \
  --json synth/galactus255_ecp5.json --lpf constraints/ecp5_evn.lpf \
  --freq 48 --seed 1 --report results/nextpnr_ecp5_report.json \
  --textcfg synth/galactus255_ecp5.config
```

Synthesis and place-and-route both exited successfully. Yosys's three final warnings concerned memories replaced by registers in existing chacha20 and SHA-256 modules. Verilator lint of the board reported only four initialization warnings for FPGA power-up initializers.

## Constraints and netlist inspection

nextpnr recognized both `FREQUENCY PORT "clk12" 12.000000 MHz;` and `FREQUENCY NET "clk" 48.000000 MHz;`. All 83 constrained pins were retained.

`BLOCK ASYNCPATHS;` and `BLOCK RESETPATHS;` were accepted. nextpnr still printed asynchronous delay figures (final report: 2.58 ns from asynchronous sources to the core, and 8.94 ns from the core to asynchronous endpoints), so these directives should not be read as proof that every asynchronous or reset path has been physically verified.

The synthesized netlist confirms:

- `uart_rx`, the three glitch inputs, `mesh_ok`, `tok_miso`, `tok_present`, `rx_valid`, and `adc_strobe` each enter only their synchronizer's first flip-flop.
- All 25 data-synchronizer and strobe-synchronizer flip-flops retain `ASYNC_REG` and `syn_keep` on their nets.
- Sol Lattice and ADC data registers are enabled by edges detected from the synchronized strobes.
- The reset synchronizer contains four asynchronous-set flip-flops. Yosys dropped the preservation attributes from the reset-chain nets, but retained all four stages.

## Limitations

These are tool estimates. No bitstream was loaded onto hardware, and no metastability, MTBF, or board-level timing measurement was made. Multi-bit correctness still depends on the sender holding data stable as specified in `README_OPTION_C_2026-12-30.md`.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
