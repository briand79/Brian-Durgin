# Plane Base Omega — runnable set (2026-12-21)

All Plane Base Omega Drive zip files extracted here, plus the Drive
addenda and the prior combined one-file. Originals stay in Drive.

Run everything that runs in simulation:

    ./run_all_tests.sh

Parts:
- PLANE_BASE_OMEGA_C_REST_2026-12-15/ — C system (Plane Base Omega),
  `make test-c test-plane verilog` (315 + 38 checks, tb_u9_bridge).
- REMAINING_CODING_ALL_2026-12-15/ — A149: A_RTL, B_NETWORK_CRYPTO,
  C_STORAGE_FIRMWARE, D_OS_AI_HIL (nested zips also extracted).
- NEXT_SOFTWARE_A150_2026-12-16/ — A150 ECP5 bitstream (local file
  only, nothing flashed), ML-DSA-87 provider, HIL simulation tests.
- EVERYTHING_PREP_A151_2026-12-16/ — A151 readiness check.
- ALL_PAPERWORK_A152_2026-12-16/ — A152 simulation, 10/10 tests.

## Verification completed 2026-12-21

These are local simulation and dry-run results. Build outputs were created
in temporary copies; no board was flashed.

- Rank 4 RTL: 32,188 simulation cases, 7,061 synthesized cells, no inferred
  latches, and the bounded Yosys SAT proof passed.
- Rank 5 STM32 host model: 56/56 functional tests passed with
  `make test SANITIZERS=`. ASan/UBSan were not run because this Windows
  toolchain lacks their runtime libraries.
- Plane Base C/RTL: 315 C runner checks, 38 Plane Base checks, bridge
  simulation, 25 MHz PNR and timing passed; minimum reported Fmax was
  193.05 MHz with zero timing violations.
- A_RTL: tests and local bitstream builds passed in all three extracted
  copies. No bitstream was flashed.
- B_NETWORK_CRYPTO: both copies passed 25 Python tests, 9 C checks and a
  20,000-iteration parser fuzz run with zero crashes.
- Gateway Board Fixes: 8 Python tests and the C host checks passed using
  the documented sanitizer-free fallback.
- Gateway WireGuard: verification, simulation, 25 MHz PNR and timing
  passed; minimum reported Fmax was 193.05 MHz with zero timing violations.
- U9 bridge CDC: base and CDC simulations passed.
- Omega bundle runner: 15 tests and every dry-run stage passed. Its dry-run
  deliberately leaves nine known pin holes unconstrained.
- Flash package: all 7 package tests passed and a local bitstream build
  succeeded; nothing was flashed.

The live Signet smoke test remains unrun: no local Bitcoin Core Signet node,
wallet name and cookie-file path were configured. No cookie contents were
requested. ASan/UBSan coverage remains outstanding on a toolchain with those
runtimes.

Honest status: simulation/paper only. No hardware flashed, no keys
(keys USER_SUPPLY, born on Brian's hardware), no deployment, no
certification. Storage is current-standard NVMe/eMMC, not quantum
drives. The movie PLANE_BASE_OMEGA_CBASE_UPGRADE_2026-12-15.mp4
stays in the Drive folder (binary, listed in the combined file
manifest, not embedded in text).
