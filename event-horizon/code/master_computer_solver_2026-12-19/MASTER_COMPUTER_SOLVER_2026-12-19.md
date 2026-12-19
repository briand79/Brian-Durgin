# Master Computer Solver Tie-In — 2026-12-19

Brian's design: master computer re-solves at every startup on Linux C Omega. Quantum Nine advisory only. Paper/simulation only; manufacturing closed; negative-energy source open.

## Startup sequence
1. Hash the ruling record (SHA-256). Mismatch = solver fails, SAFE_HOLD.
2. Re-solve negative balance: rho_need 1.73e40 J/m3 vs Casimir at 30 nm, -535.03 J/m3. Shortfall 37.51 orders. Status HOLD_SOURCE_OPEN.
3. Re-solve WB-001 barrier: V0 0.247117 at r0 2.9517, r*0 1.4664. Reproduced.
4. Re-check WB-4 Teukolsky table: spheroidal A11 recomputed at each filed QNM spin 0 to 0.99; A11(0)=2 exact, values match WB-4 filing.
5. Recompute ledger: 34.7 + 19.33375 = 54.03375 GW (record 54.033 GW), 20 crystals, 0.9666875 GW each, bus 5,403.375 kA at 10 kV, waste allowance 5.403375 GW at 10%, bubble volume 50,965 m3 at 46 m, GATE_05 1.489 clears 1.39 floor, below 1.50 target.

## Gate logic
Solver checks pass does not authorise the engine. engine_authorised stays false while HOLD_SOURCE_OPEN. Shutdown returns SAFE_HOLD. No startup path bypasses the open source.

## Tests
10/10 PASS: hash stable, hash detects change, Casimir 30 nm, balance open 37.51 orders, WB-001 barrier, WB-4 zero spin and trend, ledger, startup hold, bad hash fails, shutdown safe.

## Limits
Startup re-solve verifies record consistency and solver tooling. It does not close the negative-energy source, does not fabricate hardware, and WB-4 QNM values are the filed shooting results re-checked through A11, not a fresh Leaver table.
