# Flashing Procedure — Dry-Run Only, Nothing Flashed

No board has been flashed. Flashing happens only on Brian's explicit
order, on his hardware, after fabrication and first-article checks.

## Two different targets — do not confuse them
1. ULX3S (Lattice ECP5-85k): A150 bitstream
   sol_lattice_255_ulx3s_top.bit, SHA-256
   40dccdad0af3d16610ceb01fa9046125a209955da059a69839e9d79d9e1dcfa7,
   timing Fmax 97.40 MHz, PASS at 25.00 MHz. Wrapper ties extra ports
   fail-safe: gate denies routing, bridge off, fail closed.
2. Adapter board U9 (Lattice MachXO2 LCMXO2-4000HC): separate bridge
   programming, separate bitstream/toolchain. The ECP5 bitstream must
   never be written to U9. Custom-board LOCATE entries for the full top
   are still needed before a custom-board bitstream exists.

## Procedure (when Brian orders it)
1. Identify board, revision, target chip and JTAG chain; record serials.
2. Verify bitstream SHA-256 against the filed hash before touching
   hardware. Mismatch = stop.
3. Bench power with current limit; check rails and shorts first.
4. Read back / back up existing configuration where the device allows.
5. Program volatile SRAM first where supported; run smoke tests
   (clock, gate deny default, bridge loopback, all-stop input).
6. Only after volatile pass: write non-volatile configuration.
7. Power-cycle, re-run smoke tests plus HIL suite against real board.
8. Log board serial, bitstream hash, tool versions, operator, date,
   test results. File log to Drive subsystem 06.
9. Rollback: reprogram previous known-good bitstream from backup;
   if JTAG fails, stop and report — no forced writes.

## Safety gates
- Brian order required per board. No remote/unattended flashing.
- Fail-closed defaults stay until keys are enrolled (see key ceremony).
- Zeroize/all-stop inputs tested before any node enrolment.
