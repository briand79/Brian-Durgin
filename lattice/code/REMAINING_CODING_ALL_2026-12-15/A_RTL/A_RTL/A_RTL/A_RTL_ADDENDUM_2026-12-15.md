# Addendum A_RTL — 2026-12-15 (local package, not filed to Drive/master)

Brian Durgin, Plane Omega Prime / SOL Lattice. Designs, laws, bands and
rulings are Brian's; code implementation written under his orders.
Local only: no Drive upload, no master-file edit, no fabrication,
purchase, deployment, flashing or posting.

## Delivered

1. Full RTL top (`rtl/sol_lattice_255_top.v`) replacing the stub: ADC
   and DAC pins exposed (were internal/tied off), token SPI is a real
   slave (`rtl/token_spi_slave.v`) instead of MOSI→MISO loopback.
   ULX3S wrapper preserves the 38-signal interface; LPF and
   `u9_bridge.v` copied byte-identical from CHIP_PINS_BOARD_FIXED
   (md5s in README), 25.000 MHz.
2. Acts/bands in RTL (`rtl/act_band_decode.v`): 0 Sol never routable;
   1–15 Command, 16–95 Monitoring, 96–165 Intervention, 166–215
   Restoration, 216–245 Protection, 246–255 Science; 256 loopback
   only; 257–511 invalid. ALL_STOP is a separate signal, never an act.
3. Eight Laws priority gate (`rtl/eight_laws_gate.v`): Laws 0–8, lower
   wins, any violation denies with lowest violated law reported; Law 2
   signature (read-only Monitoring/Science exempt); Law 7 needs
   Congress authorisation (none obtained, defaults denied); Law 8 only
   at Act 8; critical needs quorum.
4. Hardening: 7-of-11 quorum with complement+parity vote encoding
   (`rtl/quorum_7of11.v`); security state true+complement+parity,
   corruption reads LOCKED, raises tamper, starts zeroize
   (`rtl/security_state.v`).
5. Zeroize overwrites and verifies the placeholder secret store and
   survives reset mid-wipe (pending flag + wipe index are not cleared
   by `rst_n`; wipe resumes and completes after reset release). Full
   power-cycle survival is a board/power matter, not claimed.
6. CDC synchronisers (`rtl/cdc_sync.v`): two-flop levels with fail-safe
   INIT, toggle pulse transfer, async-assert/sync-deassert reset; all
   async top inputs synchronised; token SCLK sampled at 25 MHz
   (keep ≤ 2.5 MHz).
7. Bitstream flow script (`scripts/build_bitstream.sh`):
   yosys → nextpnr-ecp5 → ecppack, with honest missing-tool failure.
   Produces a local `.bit` only; flashes nothing.

## Test results

Run on this machine 2026-12-15. iverilog/yosys/nextpnr-ecp5/ecppack
were not installed (apt install did not complete); Verilator 5.54 and
a minimal Yosys 0.71 (amaranth-yosys pip build, no synth_ecp5) were
used instead. Exact results, logs in `logs/`:

- `static_check.py`: PASS, 52 checks, 0 errors.
- `golden_model_check.py` (spec model, not RTL sim): PASS, 7,445
  checks, 0 errors.
- `tb_act_band_laws` (Verilator --timing): PASS, 538 checks, 0 errors
  (exhaustive decode 0-511 + 26 gate cases).
- `tb_security_quorum`: PASS, 2,086 checks, 0 errors (exhaustive
  2,048 vote vectors, encoding faults, state corruption, zeroize,
  zeroize with reset asserted mid-wipe).
- `tb_cdc`: PASS, 9 checks, 0 errors.
- `tb_top`: PASS, 19 checks, 0 errors.
- `tb_u9_bridge` (carried over unchanged): FAIL errors=3 under
  Verilator only - its three high-Z (`=== 16'hZZZZ`) checks need a
  4-state simulator; Verilator is 2-state. Re-run under iverilog to
  confirm; not counted as an RTL failure here, and not hidden.
- Verilator lint (`-Wall`, ULX3S wrapper top): clean, exit 0.
- Yosys elaboration (`read_verilog; proc`): exit 0, 0 errors.
  `synth_ecp5` is absent from the amaranth-yosys build, so no ECP5
  synthesis/PnR/timing result is claimed. `logs/yosys_synth.log`
  records that failed attempt.
- `scripts/build_bitstream.sh`: exits 2 with MISSING TOOL for yosys,
  nextpnr-ecp5, ecppack. No bitstream was built.

## Limits

- Simulation/synthesis source only; no board built or flashed, no
  timing closure claimed beyond any PnR log shipped in `logs/`.
- ML-DSA-87 verification is external; `sig_ok` is a fail-closed input.
- `law_viol` sensing is above this chip; gate is a priority gate, not
  a proven real-world decision system (A143 caution stands).
- Extra top ports need custom-board LOCATE entries before PnR; the
  preserved ULX3S LPF constrains only the 38-signal wrapper.
- No real keys in RTL; hardware-born keys remain USER_SUPPLY.
