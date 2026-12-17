# Plane Base Omega — runnable set (2026-12-16)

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

Honest status: simulation/paper only. No hardware flashed, no keys
(keys USER_SUPPLY, born on Brian's hardware), no deployment, no
certification. Storage is current-standard NVMe/eMMC, not quantum
drives. The movie PLANE_BASE_OMEGA_CBASE_UPGRADE_2026-12-15.mp4
stays in the Drive folder (binary, listed in the combined file
manifest, not embedded in text).
