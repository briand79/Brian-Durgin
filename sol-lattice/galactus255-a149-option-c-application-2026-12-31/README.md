# A149 Option C application — section 7 follow-up, 2026-12-31

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Brian Durgin signed off Option C of the A149 CDC synchronizer ruling on
2026-12-31 (PR #132, merged as `f69f6ac7d43bd1ff5608ad256886162c8655ebf8`)
and then ordered the section 7 follow-up done: "go ahead and do that."
This package is that follow-up. It records what section 7 required, what
was already in place, what this package adds, and the verification runs
behind each item.

**Status: simulation, synthesis and place-and-route only. Nothing has
run on silicon. No board was flashed.**

## Section 7, item by item

### 1. Apply the scheme to `rtl/galactus255_board.v` (and `rtl/redteam_monitor.v` if the double chain is collapsed)

Already applied, and verified in place in this run. The Option C RTL was
built on 2026-12-30 (`galactus255-option-c-cdc-2026-12-30`) and is the
integrated baseline in every current copy of the design, including the
Hardened v2 + P1 bitstream package
(`galactus255-hardened-v2-p1-bitstream-2026-12-31`). SHA-256 of the
files of record, identical in the option-c, reference-rig and P1
packages:

| File | SHA-256 |
|---|---|
| `galactus255_board.v` | `9ba9ef04c9838c6fea9d645c35e57494e0014bfc42d6628182f4b5cb646182ff` |
| `redteam_monitor.v` | `d3c777f565ea04a5f93453ba04561041254a41f9da7030bab7e72149e7f3a86d` |
| `ecp5_evn.lpf` | `ae63007f80a842e95d7425b09dedf8250bd1bb722a66e08940f73a4d16ba9706` |

What is in the board RTL, per the signed-off Option C:

- `cdc_sync_3ff` on `glitch_volt`, `glitch_clk`, `glitch_temp`,
  `mesh_ok` (INIT 1, fail-safe high), `tok_miso` and `tok_present` —
  the safety, control and authentication tier.
- `cdc_sync_2ff` on the UART host path inside `uart_bus_bridge` — the
  telemetry / host I/O tier.
- Sol Lattice datagram port: `cdc_strobe_capture` WIDTH 9, STAGES 3 —
  `{rx_last, rx_data}` held by the sender, captured only after the
  synchronized `rx_valid` rising edge is seen; `rx_busy` is returned by
  the receiver as the acknowledge.
- ADC TDM input: `cdc_strobe_capture` WIDTH 20, STAGES 2 —
  `{adc_ch, adc_bus}` captured together against the synchronized
  `adc_strobe`, then demultiplexed one cycle later.
- Reset: `cdc_reset_sync` — asynchronous assert (fires on
  `rst_n`/`pll_lock` loss with no clock edge), synchronous deassert
  through the existing 4-stage release chain.
- Entropy LFSR: still a placeholder, not a TRNG (see deviations).

The double synchronization chain **was collapsed**, as section 7 item 1
contemplates: `galactus255_top` is instantiated with
`SENSORS_SYNCED(1)`, so on the board the monitor consumes the board's
3-FF outputs directly instead of adding its own 2-FF chain behind them.
`redteam_monitor` keeps its internal `cdc_sync_3ff` chains for
standalone use.

Deviations of the integrated baseline from the ruling text, all
documented in the 2026-12-30 package and left as integrated:

- The ruling text keeps the monitor's 2-FF behind the board's 3-FF
  (5 flops in series); the baseline collapses to the single board 3-FF
  chain on the board path.
- The ruling text leaves the entropy LFSR sampling raw `uart_rx`; the
  baseline feeds it the synchronized `uart_rx_sync`. It remains a
  placeholder, not a TRNG, and feeds no control decision at SEAL time
  beyond the recorded honest-gap note in the board header.
- Board-level operator SPI divider is 6 instead of 2 (4 MHz at the
  48 MHz core), so the 3-FF `tok_miso` output has settled before it is
  sampled; standalone top keeps the old default.

### 2. CDC constraints in `constraints/ecp5_evn.lpf`; re-run nextpnr-ecp5; confirm 48 MHz

The constraints are in the of-record LPF: `FREQUENCY PORT "clk12"
12.000000 MHz`, `FREQUENCY NET "clk" 48.000000 MHz`,
`BLOCK ASYNCPATHS`, `BLOCK RESETPATHS`.

Place-and-route was re-run for this package from the P1 package sources
with the recorded flow (Yosys `synth_ecp5`, top `galactus255_board`;
nextpnr-ecp5 `--um5g-85k --package CABGA381 --speed 8 --freq 48
--seed 1`): **post-route Fmax 70.07 MHz, PASS at 48.00 MHz**;
TRELLIS_FF 25,733 of 83,640, the same flip-flop count as the P1 run.
This machine's toolchain is Yosys 0.33 / nextpnr-ecp5 0.6, older than
the Yosys 0.72 flow recorded in the P1 package, which is why the Fmax
figure differs from that run's 67.29 MHz; both pass the 48 MHz
constraint with margin. Full log:
`pnr_rerun_2026-12-31.log`. The P1 package's own recorded run of the
same sources reached 67.29 MHz, PASS at 48.00 MHz
(`galactus255-hardened-v2-p1-bitstream-2026-12-31/logs/nextpnr_ecp5.log`);
the 2026-12-30 Option C run reached 60.96 MHz, PASS at 48 MHz.

### 3. Extend `hil_rig.py` `cdc_regression()` with checks for the chosen scheme, keeping the existing 66

**This is the new work in this package.** `hil_rig.py` here is the
A149 rig of record (from `D_OS_AI_HIL`, SHA-256 of the original
`e0652c286239991ca1b7da65ffb896cbcfc6f39809653ce9d591dc1ee6a2494c`)
with `cdc_regression()` extended; the original file is unchanged in its
home package. `core.py` is an unchanged copy (SHA-256
`4cfceb8927a632c589f1ee6fab6b7ca2d1675633786a329a01056ef822bd53f2`),
included because `hil_rig.py` imports it.

Added models, mirroring `rtl/cdc_sync.v`:

- `ThreeFlopSynchronizer` — the 3-FF safety/auth tier. Output sequence
  for inputs (1,1,0,0,1,1) is [0,0,1,1,0,0]; latency bounds at the
  model's 10 ns destination period are 20–30 ns — the 3-FF case the
  ruling's comparison table said needed adding. An INIT=1 variant
  models the `mesh_ok` fail-safe chain.
- `StrobeCapture` — the strobe-qualified capture. Sol tier (width 9,
  3 stages): capture lands on step index 3 with the held
  `{rx_last, rx_data}` word intact, exactly once per strobe rising
  edge, and the stored word does not change while the strobe is low or
  held high. ADC tier (width 20, 2 stages): capture on step index 2,
  `{adc_ch, adc_bus}` unpacks exactly, and over-wide data is masked to
  the capture width.
- `ResetSync` — the reset scheme: asserted at power-on, re-asserted
  immediately (no clock step) when `rst_n` or `pll_lock` drops, and
  released on exactly the fourth step after both return.

Result: `cdc_regression()` now reports **83 checks (66 baseline + 17
Option C), all passed**. The return dict keeps every original key and
adds `baseline_checks`, `option_c_checks`, `baseline_passed`,
`option_c_passed`, `three_flop_outputs` and
`three_flop_latency_bounds_ns`; the note now records the ruling instead
of the open item. The A149 unittest suite
(`tests/test_d_os_ai_hil.py`, 40 tests) passes unchanged against the
extended rig, and `hil_report()` still passes.

## Verification runs for this package

| Run | Result |
|---|---|
| `tb_cdc_option_c` (Icarus, P1 RTL sources) | **593 passed, 0 failed** |
| `tb_redteam_monitor` (Icarus, P1 RTL sources) | **31 passed, 0 failed** |
| A149 unittest suite vs extended `hil_rig.py` | **40 ran, OK** |
| `cdc_regression()` extended | **83 checks, all passed** (66 + 17) |
| `test_option_c_hil_extension.py` (this package) | **6 passed** |
| `test_cdc_option_c_hil.py` (reference-rig package, unchanged) | **25 passed, 2 skipped** (matches its record) |
| nextpnr-ecp5 re-run, 48 MHz constraint | **70.07 MHz, PASS at 48.00 MHz** |

Evidence: `option_c_application_results_2026-12-31.log`,
`option_c_application_summary_2026-12-31.json`,
`pnr_rerun_2026-12-31.log`.

## Scope

Section 7 item 4 stands: hardware bring-up and an outside audit remain
ahead. Nothing in this package flashes a board, and **nothing has run
on silicon**.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 8 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [core.py](core.py)
- [hil_rig.py](hil_rig.py)
- [option_c_application_results_2026-12-31.log](option_c_application_results_2026-12-31.log)
- [option_c_application_summary_2026-12-31.json](option_c_application_summary_2026-12-31.json)
- [pnr_rerun_2026-12-31.log](pnr_rerun_2026-12-31.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_option_c_hil_extension.py](test_option_c_hil_extension.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
