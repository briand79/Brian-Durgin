# Gateway WireGuard C/RTL

Host-side verification package for the Gateway WireGuard board interface.
The FPGA flow is a local dry run; it does not apply network settings or flash
hardware.

## Run

From this directory:

```sh
make verify-omega check-timing
```

This runs the rulings/drift checks, Verilator lint, U9 bridge simulation,
Yosys synthesis, nextpnr placement-and-routing and timing validation. Use
`make bit-25mhz` only to pack the local bitstream; the `flash` target refuses
to program hardware.

## Latest validation — 2026-12-21

- C, Python, drift, lint and U9 bridge simulation checks passed.
- 25 MHz PNR/timing passed with minimum reported Fmax of 193.05 MHz and zero
  timing violations.
- The DAC shift register stores the 23 bits following the separately emitted
  first start bit; the U9 simulation checks the complete transmitted word.
- Timing parsing accepts both nextpnr's `achieved` field and the legacy
  `max_freq` field.

Nine ULX3S I/O assignments were moved from invalid CABGA381 sites to sites
that pass PNR. Verify physical connector wiring before hardware use. No board
was flashed or physically tested.
