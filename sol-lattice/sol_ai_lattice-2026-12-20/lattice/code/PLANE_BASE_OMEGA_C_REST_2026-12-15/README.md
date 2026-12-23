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

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 14 tracked files and 4 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [constraints/](constraints/README.md)
- [rtl/](rtl/README.md)
- [scripts/](scripts/README.md)
- [tb/](tb/README.md)

## Manifest

- [Makefile](Makefile)
- [PLANE_BASE_OMEGA_C_REST_ADDENDUM_2026-12-15.md](PLANE_BASE_OMEGA_C_REST_ADDENDUM_2026-12-15.md)
- [README.md](README.md)
- [sol_bottom_layers.c](sol_bottom_layers.c)
- [sol_bottom_layers.h](sol_bottom_layers.h)
- [sol_hw_trust.c](sol_hw_trust.c)
- [sol_hw_trust.h](sol_hw_trust.h)
- [sol_lattice.h](sol_lattice.h)
- [sol_os_net_zero_barrier.c](sol_os_net_zero_barrier.c)
- [sol_os_net_zero_barrier.h](sol_os_net_zero_barrier.h)
- [sol_plane_base_omega.c](sol_plane_base_omega.c)
- [sol_plane_base_omega.h](sol_plane_base_omega.h)
- [test_plane_base_omega.c](test_plane_base_omega.c)
- [test_sol_runner.c](test_sol_runner.c)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
