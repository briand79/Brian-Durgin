# Tests

Run everything: `./run_tests.sh`

- `tests/test_gateway_board.py` — pinout integrity (38 ULX3S
  signals, unique ECP5 sites, no shared WiFi/ADC pins, all
  3.3 V), SE050 pin table (20 pins, ENA/VIN/VOUT/VCC present),
  BOM completeness with no prices, power/thermal recomputation,
  WireGuard generator (both subnets, act bounds, private-key
  refusal, public-key validation), KiCad files carry all 77 nets
  and the not-run ERC/DRC status, audit corrections present
  (FIPS 204, subnet conflict, stale not-routed note).
- `firmware/stm32h753/test_gateway_board.c` — host-compiled
  register-driver tests against mock register blocks, including
  every supervisor-gate deny path and the USER_SUPPLY returns.

These are paper/simulation tests. They prove the files agree with
each other and the code logic is fail-closed. They do not prove
any board works — no board exists in hand, nothing was flashed,
wired or measured. Hardware proof is the T-01..T-12 series in
`GATEWAY_BOARD_PACKAGE.md` plus the bring-up checklist here,
run only on Brian's word with real hardware.
