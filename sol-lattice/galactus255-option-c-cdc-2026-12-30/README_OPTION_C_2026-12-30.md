# Galactus-255 Option C — Hybrid Tiered CDC Upgrade

**Date:** December 30, 2026 (America/Chicago)  
**Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.**

Brian Joseph Durgin approved Option C of the December 20, 2026 CDC synchronizer ruling. This package targets the Lattice ECP5-5G LFE5UM5G-85F-EVN.

**Status:** RTL simulation and ECP5 synthesis/place-and-route only. No physical board was flashed or tested. The original baseline project was left unchanged.

## RTL changes

| File | Change |
|---|---|
| `rtl/cdc_sync.v` (new) | Verilog-2001 CDC library: `cdc_sync_2ff`, `cdc_sync_3ff`, `cdc_strobe_capture`, and `cdc_reset_sync`. Synchronizer and reset chains carry `ASYNC_REG = "TRUE"` and `syn_keep = 1`. |
| `rtl/galactus255_board.v` | One 3-FF chain for each of `glitch_volt`, `glitch_clk`, `glitch_temp`, `mesh_ok`, `tok_miso`, and `tok_present`. Adds 3-stage strobe capture for the 9-bit Sol Lattice bundle `{rx_last, rx_data}` and 2-stage strobe capture for the 20-bit ADC bundle `{adc_ch, adc_bus}`. Replaces the fully synchronous reset with asynchronous assertion and 4-cycle synchronous release. Feeds synchronized UART input to the LFSR. Slows board-level operator SPI. |
| `rtl/galactus255_top.v` | Passes `SENSORS_SYNCED` to the monitor and `SPI_DIV` to the crypto block. Defaults preserve standalone top-level synchronization and standalone SPI speed. External ports and register addresses are unchanged. |
| `rtl/redteam_monitor.v` | Standalone default: one internal 3-FF chain per sensor. On the board, uses the board's synchronized outputs directly, eliminating the previous doubled 4-FF path. Freeze, all-stop, zeroize, and authenticated clearing behavior remain unchanged. |
| `rtl/uart_bus_bridge.v` | Uses `cdc_sync_2ff` and exposes the same synchronized signal through `uart_rx_sync`. The UART receiver and LFSR share this single synchronizer; no duplicate UART chain was added. |

All nine previously audited crossing groups are covered:

1. Reset and PLL lock now assert reset immediately, even with the clock stopped. Reset releases on the fourth rising edge after both `rst_n` and `pll_lock` are high.
2–5. Glitch, mesh, and operator-token inputs use exactly three flip-flops.
6. Host UART uses two flip-flops.
7. The entropy LFSR no longer samples the raw `uart_rx` pin.
8. Sol Lattice data and last-byte flag are captured together after synchronized `rx_valid`.
9. ADC data and channel are captured together after synchronized `adc_strobe`.

ADC samples use the 2-FF strobe tier assigned to non-critical telemetry.

Implementation details differ from the draft ruling in three places: the on-board sensor path is collapsed to a single 3-FF chain instead of adding the monitor's 2-FF chain behind it; the LFSR uses synchronized UART input; and the board SPI clock is slowed to preserve token data. The LFSR remains a placeholder, not a TRNG.

## Interface timing requirements

The sender must present data no later than the rising edge of its strobe and hold it stable through capture.

- **Sol Lattice:** capture occurs 4 rising edges after the first edge that samples `rx_valid`. Hold data for at least 5 core cycles (104.17 ns at 48 MHz) after raising the strobe.
- **ADC:** capture occurs after 3 rising edges, and the channel demultiplexer stores the sample one cycle later. Hold data for at least 4 core cycles (83.33 ns at 48 MHz).
- Each rising edge transfers one word. The sender must return the strobe low between words. For an asynchronous sender, hold both the high and low phases for at least 2 core cycles each to guarantee sampling. The previous board interface transferred a Sol Lattice byte on every core cycle while `rx_valid` remained high, so a sender that streamed consecutive bytes without returning `rx_valid` low must change its timing.
- Pulses shorter than one core cycle can still be missed; the synchronizers do not guarantee capture of such pulses. Sub-cycle pulses between sampling edges are rejected in digital simulation, which does not model analog metastability.
- **Operator token:** board SPI divider is now 6 instead of 2, giving 4 MHz at a 48 MHz core (previously 12 MHz). A board-level probe showed that the original 12 MHz interface returned incorrect mode-0 token data through the existing 2-FF synchronizer. The slower clock allows the 3-FF output to settle. Standalone `galactus255_top` keeps its previous default.

## Preserved invariants and constraints

All 13 other RTL modules and `REGISTER_MAP.md` are byte-identical to the baseline. The Eight Laws gate, Sol Lattice envelope and receiver, crypto engine, and register map were not modified, preserving Sol 0 non-routing, Act 256 loopback, and the existing zero-barrier logic.

`constraints/ecp5_evn.lpf` retains all 83 pin assignments and adds 12 MHz input-clock, 48 MHz core-clock, asynchronous-path, and reset-path constraints. `scripts/gen_pins.py` now regenerates those same constraints. `scripts/run_tests.sh` includes the new CDC testbench.

## Verification

Final run of the complete Icarus Verilog suite: **929 passed, 0 failed** across 15 testbenches. The 14 existing testbenches passed **336/336**, and the new CDC testbench passed **593/593**. The red-team campaign defended **56/56** attacks.

| Testbench | Passed | Failed |
|---|---:|---:|
| `tb_sha256_core` | 5 | 0 |
| `tb_ledger_hash_chain` | 17 | 0 |
| `tb_eight_laws_gate` | 28 | 0 |
| `tb_redteam_monitor` | 31 | 0 |
| `tb_sol_lattice_envelope` | 37 | 0 |
| `tb_qubit_pulse_sequencer` | 28 | 0 |
| `tb_sha256_stream` | 19 | 0 |
| `tb_chacha20_poly1305` | 23 | 0 |
| `tb_lms_verify` | 22 | 0 |
| `tb_sol_lattice_aead_rx` | 12 | 0 |
| `tb_galactus_crypto` | 41 | 0 |
| `tb_galactus255_board` | 8 | 0 |
| `tb_galactus255_top` | 53 | 0 |
| `tb_redteam_campaign` | 12 | 0 |
| `tb_cdc_option_c` | 593 | 0 |

The original `tb_redteam_monitor.v` initially failed two checks (29/31 passed) because its simultaneous-event stimulus was timed for two synchronization stages. Its stimulus now waits one additional cycle. No expected result was removed or relaxed; the updated bench passes 31/31 and its updated copy is included.

`test_cdc_option_c_hil.py`: **27 passed, 0 failed** in the full project with the original A149 `hil_rig.py` supplied. It reproduces all 66 A149 CDC checks, runs the original A149 regression when that file is available, adds 3-FF, capture, and reset cases, checks RTL structure and protected files, and reruns the dedicated simulation. Running the same test from the standalone flat package gives 24 passed and 3 skipped, because the original A149 file and unchanged board modules are not bundled there.

The new CDC library, new testbench, and Python test contain no comments. The Python test also contains no docstrings or dollar signs, consistent with Omega = 4π sr, Ψ₀ = 1000 Hz, γ_sync = 0.05, τ_sync = 20 s, and ℓ₀ = 1 m. Modified existing RTL retains its pre-existing descriptive comments. Verilog simulation output necessarily uses system tasks such as display and finish.

Run from the full project root:

```bash
make test
python3 -m pytest -q test_cdc_option_c_hil.py
make pnr-ecp5
```

Set `A149_HIL_RIG` to the original `hil_rig.py` to include the original A149 implementation in the Python tests. From the flat package, set `GALACTUS_ROOT` to a full Galactus-255 project containing this upgrade to run the board simulation.

## Synthesis and timing

| Metric | Baseline | Option C |
|---|---:|---:|
| LUT4 | 32,499 | 32,643 |
| TRELLIS_FF | 25,696 / 83,640 | 25,701 / 83,640 |
| Post-route Fmax | 66.80 MHz | 60.96 MHz, PASS at 48 MHz |

See `option_c_synth_report_2026-12-30.md` for details and toolchain differences.

## Integration

Place each uploaded file into the corresponding path of the Galactus-255 project:

| Package file | Project path |
|---|---|
| `cdc_sync.v` | `rtl/cdc_sync.v` |
| `galactus255_board.v` | `rtl/galactus255_board.v` |
| `galactus255_top.v` | `rtl/galactus255_top.v` |
| `redteam_monitor.v` | `rtl/redteam_monitor.v` |
| `uart_bus_bridge.v` | `rtl/uart_bus_bridge.v` |
| `ecp5_evn.lpf` | `constraints/ecp5_evn.lpf` |
| `tb_cdc_option_c.v` | `tb/tb_cdc_option_c.v` |
| `tb_redteam_monitor.v` | `tb/tb_redteam_monitor.v` |
| `test_cdc_option_c_hil.py` | `test_cdc_option_c_hil.py` |
| `gen_pins.py` | `scripts/gen_pins.py` |
| `run_tests.sh` | `scripts/run_tests.sh` |
| `option_c_synth_report_2026-12-30.md` | `results/option_c_synth_report_2026-12-30.md` |
| `README_OPTION_C_2026-12-30.md` | `README_OPTION_C_2026-12-30.md` |

## SHA-256

| File | SHA-256 |
|---|---|
| `cdc_sync.v` | `d28d6f78b5ef0c80deef93b51a55cf8f71c11bc3c97e9326357904211409b908` |
| `galactus255_board.v` | `9ba9ef04c9838c6fea9d645c35e57494e0014bfc42d6628182f4b5cb646182ff` |
| `galactus255_top.v` | `baee7eac347a853aadb0b01a6d6c97e8676ff5d55b7815fb0eb26eeabd04ff7e` |
| `redteam_monitor.v` | `d3c777f565ea04a5f93453ba04561041254a41f9da7030bab7e72149e7f3a86d` |
| `uart_bus_bridge.v` | `60ac88b05798355a5301675c7828057ec7267fb545579dd9db6d4ed6350fb786` |
| `ecp5_evn.lpf` | `ae63007f80a842e95d7425b09dedf8250bd1bb722a66e08940f73a4d16ba9706` |
| `tb_cdc_option_c.v` | `89d5d9a527bd5008f85899e9428360c1f5ca68b6a9ce83b8e62f8081929d8a24` |
| `tb_redteam_monitor.v` | `a31c6f72163da6b50b88cf38861b1b1dd72de56364ae5926a584d76d746ed32f` |
| `test_cdc_option_c_hil.py` | `713ff26cf4fd2c202b4315a454648bff02353a39dea787d7cad5c2077201fe1d` |
| `gen_pins.py` | `98ab30900ac813014e462917ead459ab4215531216cdae31c31a6f107031b481` |
| `run_tests.sh` | `ae4676d66e4fdc03a9a94ad5514452fa85bdb494cc1f83dc859bd3675e2d3441` |
| `option_c_synth_report_2026-12-30.md` | `e2c101f0af9d74a8512226003e05678b3cc53720323bf48bd841eea5ab00345d` |

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
