# Kerr Time-Domain Ringdown — 2026-12-19

Brian Durgin's design/orders; code written under his orders, open source under
his name. **Paper/simulation only.** Standard physics; WB-001 untouched.
Moves no Event Horizon formula/design. Negative-energy source remains
**open**; manufacturing **closed**. Nothing posted, nothing uploaded from
this package.

## What this is, honestly

Time-domain Kerr scalar ringdown for l = m = 1, fundamental mode n = 0,
spins a/M = 0, 0.3, 0.6, 0.9, extracted by a two-branch damped-mode fit and
cross-checked by Prony, scored against the WB-4 Leaver table.

The evolution is the **separated radial Teukolsky equation (spin weight
s = 0) rewritten as a 1+1 PDE in tortoise coordinate, with the spheroidal
eigenvalue A_lm frozen at its Schwarzschild value l(l+1) = 2**. It is not a
full 2+1 Teukolsky evolution: the angular equation is not evolved, and the
true A_lm(aω) is complex and frequency-dependent (WB-4 record at a/M = 0.9:
A_11 = 1.969775 + 0.010250i). Everything else in the radial equation — the
K = (r² + a²)ω − am term, the a²ω² and −2amω terms in λ, frame dragging,
horizon rotation — is kept exactly, which is why this is far more accurate
than the earlier equatorial effective-potential RESPA model
(`EVENT_HORIZON_KERR_RESPA_QNM_2026-12-19`, trend only; its a/M = 0.9 value
0.61902 − 0.02446i is superseded for ringdown purposes by the value below).

## Derivation

Units G = c = M = 1, spin a = a/M. Ansatz exp(−iωt) exp(imφ) S(θ) R(r).
Radial Teukolsky equation (s = 0):

    Δ d/dr (Δ dR/dr) + [K² − Δλ] R = 0
    Δ = r² − 2r + a²,   K = (r² + a²)ω − am
    λ = A_lm + a²ω² − 2amω,   A_lm frozen at 2

With tortoise coordinate dr*/dr = (r² + a²)/Δ, S = r² + a², dividing by S²
and writing ω → i∂t gives the PDE actually evolved:

    c2(r) ∂ttR = (1/S) ∂r* (S ∂r*R) − i d(r) ∂tR + c0(r) R
    c2 = (S² − a²Δ)/S²
    d  = 4amr/S²                      (frame-drag term, m = 1)
    c0 = (a²m² − A_lm Δ)/S²,  A_lm = 2

Checks built into the tests: at a = 0, c2 = 1, d = 0,
c0 = −2(1 − 2/r)/r² (the R-variable form; the Schwarzschild ringdown
package evolved Ψ = rR with its +2M/r³ potential term — same QNM, different
variable). At the horizon r = r₊: c2 = 1, d = 2mΩ_H, c0 = (mΩ_H)² with
Ω_H = a/(2r₊), so the ingoing dispersion is k = −(ω − mΩ_H), as required.
At infinity c2 → 1, d → 0, c0 → 0.

## Numerics

Leapfrog FDTD, flux-form spatial operator (S at half-points), centred
frame-drag term solved pointwise, Mur absorbing boundaries, domain
r* = −80M to 160M, Δx = 0.05M, Courant 0.9. Gaussian initial data
(centre r* = 5M, width 1.5M, zero velocity, second-order start), observer
r* = 25M, evolved to t = 140M. Boundary reflections cannot reach the
observer before t = 190M (left) or 290M (right), so the fit window is
causally clean even though Mur is only approximate at a rotating horizon.
For r* far below −20M, r lies within double precision of r₊ and the
coefficients take their horizon-limit values, which is the correct
asymptotic behaviour there.

Extraction: real initial data excites both the prograde branch ω₊ and the
retrograde branch ω₋, and in Kerr the two branches split (different |Re ω|
and different damping), so a shared-damping mirror fit is wrong. The fit is
therefore two independent complex modes,
A exp(−iω₊(t−t₀)) + B exp(−iω₋(t−t₀)), on t = 60–110M, generic starting
guess ω = 0.35 (Leaver values are used only for scoring, never as a guess).
Prony (order 2, no guess at all) cross-checks every spin.

## Results (l = m = 1, n = 0, M = 1)

| a/M | time-domain fit ωM | WB-4 Leaver ωM | err Re | err Im | Prony ωM | Q | τ/M | fit resid |
|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.292438 − 0.097449i | 0.292936 − 0.097660i | 0.170% | 0.216% | 0.292809 − 0.097137i | 1.500 | 10.26 | 5.8e-4 |
| 0.3 | 0.319734 − 0.096866i | 0.320126 − 0.096691i | 0.122% | 0.181% | 0.319740 − 0.096319i | 1.650 | 10.32 | 6.0e-4 |
| 0.6 | 0.360515 − 0.092815i | 0.360285 − 0.092242i | 0.064% | 0.622% | 0.359994 − 0.092363i | 1.942 | 10.77 | 7.0e-4 |
| 0.9 | 0.437907 − 0.072836i | 0.437234 − 0.071848i | 0.154% | 1.375% | 0.436552 − 0.072737i | 3.006 | 13.73 | 1.5e-3 |

Retrograde branch from the same fits (no Leaver reference claimed):
a/M = 0: −0.292438 − 0.097449i; 0.3: −0.272382 − 0.096814i;
0.6: −0.256765 − 0.095601i; 0.9: −0.243422 − 0.093810i. Prograde amplitude
exceeds retrograde for a > 0 (at a/M = 0.9, 3.90e-3 vs 1.87e-3 at window
start), and the branches merge exactly at a = 0, as they must.

Trend: prograde spin raises Re ω, lowers damping, raises Q and τ — matching
WB-4 Leaver at every spin. Re ω is within 0.17% everywhere; Im ω degrades
with spin to 1.375% at a/M = 0.9. That is reported, not hidden.

## Convergence (dx/dt) — residual is model error, not discretization

a/M = 0.9, same fit window: Δx = 0.1M gives 0.437874 − 0.072849i;
Δx = 0.05M gives 0.437907 − 0.072836i; Δx = 0.025M gives
0.437913 − 0.072834i. Halving dt (Courant 0.45 at Δx = 0.05M) gives
0.437913 − 0.072833i. Total spread under refinement is below 0.02% in both
parts, while the Im error vs Leaver stays at 1.37–1.39% — so the remaining
error is the frozen-A_lm model approximation (plus fit-window tail/overtone
contamination), not grid error. Same at a/M = 0.6: Δx = 0.1/0.05/0.025M give
Im errors 0.629/0.622/0.619%.

Sensitivity diagnostic (not the headline result): rerunning a/M = 0.9 with
A_lm set to the WB-4 complex value 1.969775 + 0.010250i
(`extract(0.9, a_value=1.969775+0.010250j)`) gives 0.436175 − 0.072155i,
Im error 0.428% instead of 1.375%. This confirms the frozen real A_lm = 2 is
the dominant error source at high spin. It is a diagnostic only — it imports
a frequency-domain eigenvalue, so it is not a self-consistent time-domain
solve of A_lm(aω).

Fit-window stability at a/M = 0.6 (windows starting t = 50/60/70M, each 50M
long): Re ω spread 0.38%, Im ω spread 1.1% — the window choice is a
comparable uncertainty to the model error and is included in the honest
error picture above.

## Tests — 16/16 PASS

Tortoise roundtrip (all spins), Schwarzschild coefficient limit, horizon
coefficients (d = 2mΩ_H, c0 = Ω_H²), waveform finite/decays, a = 0 vs
Leaver (<0.5%), mid spins vs Leaver (Re <0.5%, Im <1%), high-spin honest
bound (Re <0.5%, Im <2%), spin trend, Prony–fit agreement (<1%), fit/Prony
residuals (<1%), retrograde branch (sign, amplitude ordering, branch
splitting), fit-window stability, Δx convergence, dt convergence, boundary
reflections causally excluded, Q/τ ranges. Full test run takes about a
minute (it includes the Δx = 0.025M and Courant-0.45 evolutions).

Run:

    python3 -c "import test_kerr_ringdown as t; [getattr(t, n)() for n in dir(t) if n.startswith('test_')]"
    python3 make_cheat_sheet.py

## Honest limits

- Radial Teukolsky PDE with A_lm frozen at 2 — not full 2+1 Teukolsky, no
  angular evolution, no self-consistent A_lm(aω). Im ω error grows with
  spin: 0.22% at a = 0 to 1.375% at a/M = 0.9.
- Scalar s = 0, l = m = 1, fundamental n = 0 only. No electromagnetic or
  gravitational modes, no overtones fitted, power-law tail not modelled.
- a/M = 0.99 (WB-4 Leaver 0.493423 − 0.036712i) is a reference value only;
  it was not evolved here, and the frozen-A error would be larger there.
- Mur boundaries are approximate at a rotating horizon; relied on only
  outside the causal reach of the fit window.
- This validates time-domain extraction against WB-4 Leaver and supersedes
  the RESPA trend values for ringdown. It moves no Event Horizon
  formula/design and does not close the negative-energy source (open) or
  any engine gate. Manufacturing closed.
