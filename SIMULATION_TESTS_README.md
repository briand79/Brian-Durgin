# Simulation tests

This guide covers selected runnable simulation suites in the repository. It
does not test every file: many files are documentation, designs, or archived
artifacts, and some suites require tools or evidence not present here.
Passing a simulation is not proof of physical safety, fabrication, deployment,
independent audit, or a working warp drive.

## Run core simulations

For an isolated environment and optional dependencies, see the
[setup guide](SETUP.md).
See [run examples](RUN_EXAMPLES.md) and [recovery guidance](RECOVERY_GUIDE.md)
for the main component workflows.

From the repository root with Python 3.12:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\test_sol_ai_lattice.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\q9\code\test_quantum_nine_prime.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\test_simulation_boundaries.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\plane-omega-prime\code\test_plane_omega_prime.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\test_event_horizon_available_sources.py
```

See the [Lattice test guide](sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/README.md),
[Plane Omega Prime guide](sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/README.md),
and [CAD test guide](sol-lattice/sol_ai_lattice-2026-12-20/cad-tests/README.md)
for additional suites and dependencies. The repository's
[CI workflow](.github/workflows/lattice-linux.yml) lists its Linux and Windows
checks; the aggregate Lattice runner requires a POSIX shell and additional
compiler and hardware-simulation tools.

## Local results, 2026-12-22

On Windows, at Git revision `16902440ab20277e7fc524745bd43990b9a96648`,
the following selected checks passed:

| Area | Result |
|---|---|
| Sol Lattice | 174 checks; 3 cross-simulation boundary tests |
| Quantum Nine | Prime test passed; nine-unit 6,043, chip-model 565, fault-correction 6,095, and phase-fault 6,178 checks |
| Plane Omega Prime | 47 integration and 39 phase-advisory tests |
| Advanced whole-system simulator | 53 tests |
| Event Horizon Gate 07/08 CI regressions | 190 passed, 3 skipped; 11 subtests passed |
| Event Horizon source, Gate 07, and downloads | 4 source, 42 Gate 07, and 13 package tests |
| CAD | Full pipeline passed with 75 internal checks; 7 generator/launcher tests and the download test passed |
| Selected Lattice software | 25 network, 21 storage, 40 OS/HIL, 17 Omega bundle, 10 paper-validator, and 8 VLAN tests passed |

The A152, A151, and A150 suites also passed their runnable tests, with one
skip each for an unstaged parts list, unstaged evidence, and a missing
optional provider, respectively. Three Gate 08 regressions skipped because
external advanced-test sources or baseline checksums were not staged. Five
flash-fix checks skipped because POSIX `sh` or generated FPGA artifacts were
unavailable. Two storage shell-script tests were not run.

The POSIX/C/RTL aggregate runner, sanitizer builds, and FPGA toolchain checks
were not run in this Windows environment: `sh`, `gcc`, `make`, `iverilog`,
`verilator`, `yosys`, and `nextpnr-ecp5` were unavailable. These results
do not establish that all simulations or all repository files have been tested.
No live system or hardware was intentionally operated.
