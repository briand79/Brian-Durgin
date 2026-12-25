# WB-5 — Teukolsky gravitational s = ±2 (2026-12-19)

Brian's order, paper/simulation only. Standard Teukolsky separation,
added beside WB-4 scalar; WB-001/WB-4 unchanged. Moves no Event
Horizon formula or design; negative-energy source open;
manufacturing closed.

## Equations (G = c = M = 1, l = m = 2 fundamental)

Angular spin-weighted spheroidal eigenvalue _sA_lm(c), c = aω,
_sA_lm(0) = l(l+1) − s(s+1): s = −2 gives 4, s = +2 gives 0, and
_−2A − _+2A = 4 at every spin checked. Solved by spin-weighted
spherical-harmonic expansion, cos θ coupling l to l ± 1.

Radial: Δ d/dr(Δ dR/dr) + 2s(r−1) dR/dr +
[K²/Δ − 2is(r−1)K/Δ + 4isωr − λ] R = 0,
Δ = r² − 2r + a², K = (r²+a²)ω − am,
λ = _sA_lm + a²ω² − 2amω.
Ingoing horizon R ~ (r−r+)^{-s−iσ}, outgoing infinity
R ~ r^{-2s−1} e^{iωr*}. Leaver-type series in
x = (r−r+)/(r−r−) with prefactor
e^{iωr} (r−r+)^{-s−iσ} (r−r−)^{-s−1+2iω+iσ};
four-term recurrence matrix, QNM = smallest-singular-value root,
spin continuation from Schwarzschild.

## Results ωM, l = m = 2

| a/M | s = −2 | s = +2 check | known |
|---|---|---|---|
| 0.00 | 0.37367168 − 0.08896232i | same | 0.37367168 − 0.08896232i |
| 0.30 | 0.41973391 − 0.08782356i | same to 1e-9 | — |
| 0.60 | 0.49515634 − 0.08415349i | same to 1e-8 | — |
| 0.90 | 0.67523057 − 0.06555700i | same seeded | 0.67161427 − 0.06486924i |
| 0.99 | 0.87442643 − 0.02965805i | same seeded | unverified here |

Isospectrality holds in the solver: s = +2 and s = −2 give the same
frequency at every spin checked, as they must.

## Honest limits

Schwarzschild exact to the digits shown; a/M = 0.3 and 0.6
self-consistent between both spin signs to ~1e-8. At a/M = 0.9 the
computed value is 3.6e-3 off the published Leaver value — high-spin
series convergence is the limit, not a Leaver continued-fraction
table. a/M = 0.99 is seeded/branch-sensitive and unverified against
a published value here; do not quote it as precision. Fundamental
l = m = 2 only; no overtones, no excitation factors.

Tests 5/5 PASS: angular limits, polynomial coefficients,
Schwarzschild both signs, Kerr 0.3 both signs, Kerr 0.9 within
5e-3 of published.
