# Electromagnetic Teukolsky Kerr QNM — s = ±1, l = m = 1

Brian Durgin · 2026-12-19 · **Paper / simulation only.** Nothing posted.
Negative-energy source remains **open**; manufacturing remains **closed**.
Moves no Event Horizon formula or design.

## Method
Reused from `EVENT_HORIZON_WB5_HIGH_SPIN_FIX_2026-12-19` (s = ±2):
spin-weighted spheroidal angular eigenvalue A from a **full angular basis**
(no same-parity cut — cos θ couples l to l±1, so cos²θ is formed before any
truncation), coupled to Leaver's continued fraction for the radial Teukolsky
equation. Units M = 1; frequencies are ωM. Ingoing at horizon, outgoing at
infinity. Fundamental mode n = 0, continued-fraction depth 3000, spin
continuation in steps ≤ 0.05 from the Schwarzschild seed.

## Results (ωM, identical for s = −1 and s = +1)

| a/M | Re ωM | Im ωM | A (s=−1) | A (s=+1) |
|---|---|---|---|---|
| 0.00 | 0.2482632642 | −0.0924877180 | 2.0000000000 | 0.0000000000 |
| 0.30 | 0.2718851496 | −0.0905352487 | 1.9151537575+0.0296371429i | −0.0848462425+0.0296371429i |
| 0.60 | 0.3085453970 | −0.0853322567 | 1.7970919425+0.0620215235i | −0.2029080575+0.0620215235i |
| 0.90 | 0.3875811159 | −0.0656248032 | 1.5831528746+0.0834098110i | −0.4168471254+0.0834098110i |
| 0.99 | 0.4633987711 | −0.0312924130 | 1.4185003595+0.0481730302i | −0.5814996405+0.0481730302i |

Continued-fraction residuals ≤ 2.5e-15 at every row.

## Validation
- **Schwarzschild anchor:** a = 0 gives 0.2482632642 − 0.0924877180i,
  matching the known EM l = 1 value 0.248263 − 0.092488i approx
  (|diff| < 1e-6, i.e. table rounding).
- **Isospectrality:** |ω(s=+1) − ω(s=−1)| < 1e-9 at all five spins;
  A(−1) − A(+1) = 2 exactly (angular limits A(−1)=2, A(+1)=0 at c=0).
- **Convergence:** angular basis 20 vs 60 and CF depth 1000 vs 6000
  agree < 1e-9 at a/M = 0.9, 0.99.
- **Tests: 8/8 PASS** (`python3 test_teukolsky_em_leaver.py`).

## Honest limits
Vacuum Kerr test-field Maxwell only — no plasma, no back-reaction, no
coupling to the Event Horizon engine, rings, or crystals. Standard
published physics (Teukolsky/Leaver); no new formula claimed, no design
change. Higher overtones and l ≠ m not computed here.

## Files
- `teukolsky_em_leaver.py` — solver (actual commands, no placeholders)
- `test_teukolsky_em_leaver.py` — 8 tests
- `make_cheat_sheet.py`, `CHEAT_SHEET_TEUKOLSKY_EM_2026-12-19.png`
- `MASTER_NOTE_TEUKOLSKY_EM_2026-12-19.md` — note for master file (master not edited)
