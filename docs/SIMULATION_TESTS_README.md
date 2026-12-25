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

See the [Lattice test guide](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/README.md),
[Plane Omega Prime guide](../sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/README.md),
and [CAD test guide](../sol-lattice/sol_ai_lattice-2026-12-20/cad-tests/README.md)
for additional suites and dependencies. The repository's
[CI workflow](../.github/workflows/lattice-linux.yml) lists its Linux and Windows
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

## What the skipped checks need

These are prerequisites for the December 22 results above, not evidence that
the checks have since passed. On December 24 in this Windows workspace, `sh`,
`gcc`, `make`, `iverilog`, `verilator`, `yosys`, and `nextpnr-ecp5` were not
found on PATH. The availability of other inputs has not been rechecked.

- **A152 parts audit:** the test needs `PARTS_LIST_READY_2026-12-16.csv`.
  It can be placed beside `test_a152.py`, or the existing file can be selected
  with `SOL_AI_A152_PARTS_CSV`. The test checks its expected counts.
- **A151 evidence audit:** the test needs the five files listed in
  `readiness_check.py` under `EXPECTED`: the remaining-coding and A150 ZIPs,
  the ULX3S bitstream, and the Gerber and assembly ZIPs. Set
  `SOL_AI_A151_EVIDENCE_ROOT` to their parent evidence folder; the test checks
  the recorded hashes. Do not invent missing evidence.
- **A150 optional provider:** the skipped test requires a loadable `liboqs`
  provider. This is separate from the runnable tests that passed previously.
- **Event Horizon Gate 08:** three historical checks require the external
  advanced-test source tree or runner at the absolute path configured by the
  test, and a pre-existing baseline checksum file at `/tmp/g8_before.sha`.
  Inspect their setup and preserve the original evidence before rerunning;
  passing these checks would still not be physical sign-off.
- **Flash-fix:** the script checks need POSIX `sh`. Package and bitstream
  checks additionally require the generated FPGA build files listed in
  `test_flash_fix.py`. Review the scripts and use only their documented
  dry-run checks; do not flash hardware.
- **Storage shell checks and aggregate C/RTL checks:** the storage shell tests
  need POSIX `sh`. The aggregate, sanitizer, and FPGA checks also need the
  relevant compiler, build, and simulation tools listed above. Review each
  runner and its output locations before use.

Missing test inputs should come from their original trusted sources. Keep
private keys and other secrets outside the repository and shareable files.
Do not treat simulated results or generated build artifacts as approval to
operate or fabricate equipment.

## Gate 08 recheck, 2026-12-24

On Windows at Git revision `ca57215`, the Gate 08 analytical suite ran 37
tests: 34 passed and 3 skipped. The external advanced-test source tree and
runner were absent, as was the earlier baseline checksum file. The skipped
regressions remain unverified in this environment. No hardware was tested;
Gate 08 physical sign-off remains open.

The separately checked-in reconstruction contains a partial version of one
missing source test. Running its `test_eh_002g_prefab.py` produced 2 passes
and 1 skip: the HV bus and propulsion source module is absent. This partial
fixture is not the original external source tree and does not reproduce the
historical 73-test suite or clear the skipped Gate 08 regressions.
