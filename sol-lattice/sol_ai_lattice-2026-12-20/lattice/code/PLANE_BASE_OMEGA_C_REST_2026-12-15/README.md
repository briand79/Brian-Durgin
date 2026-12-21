# Plane Base Omega C/RTL

Local C and RTL implementation for the Plane Base Omega package. The tests
and FPGA flow are host-side simulation and dry-run only.

## Run

From this directory:

```sh
make test-all test-plane
```

This runs the C host tests, Plane Base tests, U9 bridge simulation, Verilator
lint, Yosys synthesis, nextpnr placement-and-routing, timing check and bitstream
packing. The `flash` operation is not part of this flow.

## Latest validation — 2026-12-21

- C runner: 315 checks passed.
- Plane Base C tests: 38 checks passed.
- U9 bridge Verilog simulation and Verilator lint passed.
- 25 MHz PNR/timing passed with minimum reported Fmax of 193.05 MHz and zero
  timing violations.
- The packaged bitstream was generated only in a temporary test copy.

The ULX3S LPF remaps nine I/O signals from invalid CABGA381 sites to sites
that pass PNR. Confirm the physical board connector wiring before using this
mapping on hardware. No board was flashed or physically tested.
