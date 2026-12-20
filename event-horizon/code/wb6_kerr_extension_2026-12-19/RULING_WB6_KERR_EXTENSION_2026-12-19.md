# Ruling — WB-6 Kerr extension adopted — 2026-12-19

Brian ruled 2026-12-19 19:45 CST: ADOPT the Kerr extension into WB-6.
Paper/simulation only. No video, no post; the Event Horizon film
stays held. Designs and rulings are Brian's; code by Muse under
his orders.

## What changed

The WB-6 block in MASTER_FILE_COMPLETE.md ("WB-6 — Price tails +
superradiance", added 2026-12-19) was extended in place — one block,
no duplicate — with the Kerr superradiance and Kerr tails results
from EVENT_HORIZON_KERR_SUPERRADIANCE_TAILS_BUS_2026-12-19
(tests 23/23 PASS for that package, build-specific). WB-001
untouched. The bus fault/dump portion of that package is NOT part
of WB-6; the bus rulings were filed separately on 2026-12-19.

## Kerr superradiance now in WB-6

Amplification Z = |R|^2 − 1, Teukolsky modes EM l=m=1 and
gravitational l=m=2, reported two independent ways (direct
reflection factor and horizon flux factor; agreement within 0.03
at every peak).

- a/M = 0.99: EM l=m=1 peak Z = +4.07 per cent at omega = 0.400;
  grav l=m=2 peak Z = +57.3 per cent (reflection) / +54.5 per cent
  (flux).
- a/M = 0.90: EM +1.445 per cent; grav +6.51 per cent.
- a/M = 0.50: EM +0.040 per cent; grav +0.012 per cent.
- Sign rule exact on the full scan: Z > 0 only inside
  0 < omega < m·Omega_H; absorption (Z < 0) everywhere outside.
  Schwarzschild limit Z = −Gamma verified. Spins stop at
  a/M = 0.99; nothing claimed above 0.99.

## Kerr tails now in WB-6

Scalar l=m=1, envelope slopes of |psi| at r* = 10M, 200–400M window:

- a/M = 0: slope −5.29 — Price −5 recovered.
- a/M = 0.50: slope −4.92 — tail reached, shallower than
  Schwarzschild.
- a/M = 0.90: floor-limited — NO exponent claimed.
- a/M = 0.99: ringdown-mixed — NO exponent claimed.

Effective-potential time-domain model, not a full 2+1 Teukolsky
evolution.

## Honest status

Superradiance draws rotational energy only. It is NOT a
negative-energy source, it does not close the Event Horizon
source gap, and the source stays OPEN (HOLD_SOURCE_OPEN).
Negative-energy source open; fabrication next, not done.
Paper/simulation only; nothing posted.
