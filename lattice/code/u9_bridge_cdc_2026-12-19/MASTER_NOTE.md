# Master note — u9_bridge CDC synchronizers — 2026-12-19

For the master file, on Brian's order of 2026-12-19 19:51 CST. Paper/simulation only. Nothing flashed, ordered, fabricated, or deployed. This note lives inside the package; the master file itself was not edited by this package.

## Ruling implemented

Industry-standard rulings of 2026-12-19, item 1 (source: LATTICE_INDUSTRY_STANDARD_RULINGS_2026-12-19/RULINGS.md): the shared single clock stays, and the asynchronous external inputs of u9_bridge — ADC busy (adc_busy_a, adc_busy_b), DAC busy (dac_busy_n), and pwr_ok — get two-flop synchronizers. Async FIFOs only where a genuine second clock domain is introduced later. Designs and rulings are Brian's; code by Muse under his orders.

## Base of record

rtl/u9_bridge.v in this package is the fixed set of record (your_files/U9_BRIDGE_SET_FIXED_2026-12-15, MD5 0f1830cbc1c193a98577787714ab70be, byte-identical to the GitHub q9/code copy) with only the CDC changes below. No divergent fork: every other line is unchanged, verified by diff.

## Changes

1. One synchronizer block: pwr_ok, adc_busy_a, adc_busy_b, dac_busy_n each pass through a meta flop and a sync flop clocked on the shared clk, reset to the safe state (pwr_ok_s = 0, busy_a_s = busy_b_s = 0, dac_busy_n_s = 1).
2. Every internal use now reads the synchronized signal: tdm_oe gating, the ADC and DAC power/bypass branches, adc_reset, dac_clr_n, dac_reset_n, sel_busy, and the DAC busy wait.
3. The two busy timeout limits carry the synchronizer latency: busy_rise_limit = CONVST_TO_BUSY_CLKS + 2 and busy_wait_limit = BUSY_TIMEOUT_CLKS + 2. The parameters keep their pin-side meaning — the fault spec is measured at the ADC/DAC pins, and the two synchronizer clocks are part of the input path, so a converter inside its pin-side window can never be faulted by synchronizer delay alone.

## Tests (this package only, not merged with any other count)

- tb/tb_u9_bridge.v — the original fixed-set testbench, byte-identical, run against the modified RTL: PASS tb_u9_bridge (ADC banks A/B, tri-state, busy timeout fault, DAC SPI word 24'hD11234, overrun, bypass, contention interlock).
- tb/tb_u9_bridge_cdc.v — new CDC testbench: PASS tb_u9_bridge_cdc. It shows, in simulation:
  - adc_busy_a and dac_busy_n cross in exactly two clocks (sync output unchanged after the first posedge, updated after the second), on both edges.
  - A 10 ns busy pulse that fits between two clock edges never reaches the synchronized signal (glitch rejection at the synchronizer).
  - The synchronized outputs only ever change on a clock posedge (metastability-safe behaviour as observable in RTL simulation).
  - pwr_ok drop crosses in two clocks, adc_reset asserts one clock after the synchronized drop; a 10 ns pwr_ok glitch never drops pwr_ok_s and never asserts adc_reset.
  - A full ADC conversion (channel 5, word 16'hA005) completes with busy driven fully asynchronously at negedges, no fault.
- Run both with scripts/run_tests.sh (Icarus Verilog 12.0, -g2012).

## Honest limits

RTL simulation only. A two-flop synchronizer reduces metastability probability by design; simulation cannot measure MTBF, and no synchronizer makes an asynchronous input deterministic — it bounds the failure rate, which is the industry-standard treatment. No synthesis, place-and-route, or flash was run for this package; the MB1364 gate stands. The real converter busy timing on hardware is unmeasured.
