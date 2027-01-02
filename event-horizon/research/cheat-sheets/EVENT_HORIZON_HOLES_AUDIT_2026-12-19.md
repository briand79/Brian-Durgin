# Event Horizon 002G — holes audit (paper only, NO redesign)

> Historical pre-ruling audit: the 16-crystal baseline and "not adopted"
> wording below are superseded. See the [ledger update](EVENT_HORIZON_HOLES_AUDIT_LEDGER_UPDATE_2027-01-02.md).

Brian's whole-system holes audit, Event Horizon part · 2026-12-19
Designs, laws, architecture and rulings are Brian's. Code and checks by
Muse under his orders. Paper/simulation only: nothing ordered, quoted,
built, flashed, fabricated or posted. Manufacturing stays closed.

## Baseline of record — unchanged by this audit

- **16 crystals, 8/ring** · ledger **50.167 GW = 34.7 + 15.467 GW**
  (per crystal 0.967 GW rounded)
- **GATE_05: HOLD** — 32-bay diagonal 1.377 vs 1.39 floor
- **Negative-energy source: OPEN** — `HOLD_SOURCE_OPEN`, balance closed
- 40-bay / 20-crystal / 54.033 GW is a paper fallback only, **not adopted**
- Two gold rings X/Y, silver-clad copper Z, brass spine, bearing balls
  only on hardened track strips, crystals between bearing balls,
  0.50 / 0.50 RPM spin/precession, 3000:1 gearing, lighter hollow-shell
  machine 3,503.8 t

## Verdict of this audit

62 paper/simulation checks run (`event_horizon_holes_audit.py`, stdlib
only, reproducible): **17 PASS_PAPER · 11 HOLD · 10 OPEN ·
24 MISSING_INPUT**. That split is the honest picture: the arithmetic of
record reproduces, the wall and the material gap are still open, and
the largest bucket is not failed physics — it is inputs that are paper
defaults, measurements not yet made, or rulings still Brian's.

## What we HAVE on paper (contents, not counts)

1. **Ledger & geometry** — 50.167 GW closes; mass 1133.0 + 967.8 +
   1240.9 + 162.1 = 3,503.8 t closes; Ø X 42.86 / Y 36.61 / brass
   29.91 / copper Z 25.00 m; gearing 10×10×30 = 3000:1 exact, teeth
   840/28, 720/24, 600/20.
2. **Negative balance** — ρ_gap = 1.73×10⁴⁰(v/c)² − π²ħc/(720d⁴) −
   ρ_exotic(?). Casimir −4.334 J/m³ @100 nm (39.60 orders short),
   −535 @30 nm (37.51), −4.334×10⁴ @10 nm (35.60). Formula hunts,
   bubble-source hunts, speed/wall/stacking levers all run: no
   subsystem is the source. Crystals/forks/Tesla/sound shape, sense,
   drive — none creates negative energy.
3. **Structure** — ovalisation (176/94/204 mm @1 g two-point, cradle
   rule: never two-point), brass load 50.8 MPa, brass strut drawing
   32 bays with buckling margins, clearance envelope worst gaps
   0.499/1.025/0.429 m, assembly sequence + 16-saddle cradle, core last.
4. **Electrical/thermal rough sizing** — copper 1.97 A/mm² worst paper
   case, Joule ~0.90 MW, bearings ~262 W, radiator table vs waste
   fraction, crystal absorption table (1 ppm = 967 W/crystal).
5. **Crystals** — cone 47.1° vs 45° spacing (+2.1° overlap), simulated
   bench method PASS (real cone unmeasured), material stack selected
   on paper (langasite/AlN tune, sapphire face, diamond spreader).
6. **Core paper point** — B = 5 T, n = 1×10²⁰ m⁻³, T = 10 keV D–T,
   beta 3.22% (reproduced exactly in this audit), Lawson τ_E ≥ 3.0 s
   stated, unproved for this core.
7. **Control** — master computer re-solves at startup, Eight Laws gate,
   Q9 advisory only, fail-closed `HOLD_SOURCE_OPEN` (truth-table
   simulated here: READY in 1/32 cases, all-true only).
8. **Ship** — Rev 1 324.1×94.5×61.1 m, 151,696 t, Galactic Carrier,
   steering/aim before formation, zero is Sol.

## Holes — ranked, honest

### 1. The wall: negative-energy source (OPEN)
37.51 orders short at 30 nm; real gold (~0.44× ideal @100 nm) is
worse. Quantum-inequality payback stands. No known sustained source
passes the seven gates. This does not move by working everything else.

### 2. Shell material (OPEN)
Hoop demand 2.49×10³⁹ Pa vs ~10¹¹ Pa best-fibre class = **28.4 orders
gap** (recomputed). EVENT HORIZON composite is a specification; no
sample, no formation path.

### 3. GATE_05 (HOLD) + an unreconciled margin
32-bay diagonal **1.377 vs 1.39 floor = 0.94% below floor**; needs
×1.0094 margin uplift. Also: the 2026-12-17 brass study gave diagonal
**1.48×** with 0.85 weld knockdown, 002G gives **1.377** — an implied
extra ×0.930 knockdown that is **not itemised** in the local 002G
reconciliation note. Yield, K factor, uneven-load factor and weld
factor must be reconciled input-by-input on paper before Brian is
asked to rule on the 40-bay fallback. No redesign made here.

### 4. Core fuel, neutrons, shielding (MISSING PAPER — built parametric here)
No fuel-cycle paper was on file. Built here, parametric because ledger
efficiency is unruled: if 50.167 GW is fusion power, D–T burn is
**7.70 kg/day tritium + 5.14 kg/day deuterium** (double at η=0.5);
neutrons carry **80.1% = 40.19 GW**, alphas 9.98 GW. Neutron wall
loading is 800 / 128 / 32 MW/m² for spherical wall R = 2 / 5 / 10 m
(ITER-class ~0.5–1 MW/m² for scale) — core radius/first-wall area is
not in the 002 record, so this cannot close. Tritium breeding
(~1 T per reaction, Li blanket), shielding and crew dose: no sized
paper. Lawson τ_E for this core: unproved.

### 5. Casimir gap control (OPEN — new paper check)
Plate attraction 13.0 Pa @100 nm, **1,605 Pa @30 nm** must be resisted
everywhere, with snap-in gradient 4P/d. Worse: thermal expansion — a
**0.00214 K** change moves a 1 m gold structure by the full 30 nm gap
(0.00021 K at 10 m). Gap metrology / thermal-stability paper is
missing; metre structures drift microns per kelvin against a 30 nm gap.

### 6. Crystal throughput (MISSING INPUT)
0.967 GW/crystal over facet area 0.01/0.1/1/10 m² =
9.67×10¹⁰/10⁹/10⁸/10⁷ W/m². Facet area is not in the record, so no
damage-threshold verdict is possible. Absorption ppm is a bench
measurement; no crystal exists. One dead crystal leaves a ~42.9°
uncovered arc — degraded-mode ruling is Brian's, not on file.

### 7. Electrical fault paper (MISSING)
Bus voltage unruled: 5,017 kA @10 kV, **502 kA @100 kV**, 50 kA @1 MV.
Copper-loop stored energy ~2.5–3.1 MJ at 347 kA (order-of-magnitude).
Insulation clearance, arc, quench/short-circuit dump: no paper.

### 8. Thermal closure (MISSING INPUT)
Radiator area at 1200 K: 474 m² (0.1% waste) to **47,407 m² (10%)**.
Waste-heat fraction is a ruling/measurement, not on file — thermal
cannot close until it is. Small heats (bearings, copper) are negligible.

### 9. Ship/bubble integration (OPEN)
Ship diagonal **343.1 m** vs 46 m bubble carried — 415× by volume.
Bubble ≥343 m class needed to enclose; integration open of record.

### 10. Smaller holes
- Stale numbers: pre-002 docs still say 57.9 GW / 24 crystals —
  history, but any sheet/post must use 50.167 GW / 16.
- Fatigue: 262,800 ring rev/yr, pinion-side ~788M rev/yr; full
  spectrum paper missing (brass Miner 0.0005 on file only).
- Sensor-loss degraded mode for engine sensors: no paper ruling.
- Dynamics that DO close: rotational KE 1.16 MJ, gyro torque
  2.32 MN·m reproduced, spin-up ~1.2 s at 1 MW net, emergency-stop
  torque 737 kN·m (1 min) — spin is not the problem; ground gravity is.
- Inputs awaiting Brian/measurement: bus voltage, waste fraction,
  exhaust speed, bubble size, real cone, facet area, core
  volume/radius, crystal mass, alloy certificates, forks-tractor ruling.

## What this audit built

- `event_horizon_holes_audit.py` — 62 checks, stdlib only, rerunnable
- `HOLES_AUDIT_RESULT_2026-12-19.json` / `HOLES_AUDIT_CHECKS_2026-12-19.csv`
- `VERIFICATION_HOLES_AUDIT_2026-12-19.txt`
- `CHEAT_SHEET_EVENT_HORIZON_HOLES_AUDIT.png`
- This addendum

## Honest status

Design, formulas and simulation held and complete where stated;
fabrication next, and only on Brian's word. Balance closed, source
open. GATE_05 holds. Nothing in this audit changes the design, adopts
the fallback, or claims a source, a material, a measurement or a build
that does not exist.
