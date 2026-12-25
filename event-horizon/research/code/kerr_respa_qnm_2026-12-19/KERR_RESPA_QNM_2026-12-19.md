# Kerr Scalar Wave + RESPA + QNM — 2026-12-19

Brian's design/direction, code written under his orders, open source under his name. Paper/simulation only.

Next paper layer after the Schwarzschild scalar wave solver, from Brian's summary direction (Kerr, RESPA multirate, resonance):

- Kerr geometry: horizons r± = M ± sqrt(M²−a²), ergosphere, prograde/retrograde ISCO and photon orbit
- Kerr tortoise coordinate dr*/dr = (r²+a²)/Δ, analytic form, Newton inversion roundtrip tested
- Equatorial effective scalar potential V = Δ/(r²+a²)² · [l(l+1) + 2Mr/(r²+a²)], exact Schwarzschild limit at a=0
- Complex m-mode evolution with frame-drag term 2i·m·Ω_drag·∂tΨ, implicit drag step for stability at a/M=0.9, Mur boundaries
- RESPA multirate: outer potential kick, inner Laplacian substeps, energy conservation and reference match tested
- QNM resonance extraction from time evolution: zero-crossing frequency, peak-envelope damping

Honest limit: equatorial effective-potential model with frame-drag advection, not full Teukolsky spheroidal separation. Kerr QNM values are model trend, not precision Kerr QNM table values.

Results, l=1, m=1, M=1:

| a/M | omega_R | gamma |
|---|---|---|
| 0.0 | 0.29294 | 0.09767 |
| 0.3 | 0.28912 | 0.09094 |
| 0.6 | 0.31530 | 0.07534 |
| 0.9 | 0.61902 | 0.02446 |

Schwarzschild check vs known scalar l=1 QNM 0.292936 − 0.097660i: matched. Trend with spin: frequency rises, damping falls, prograde.

ISCO: 6M at a=0, 2.32M at a/M=0.9 prograde. Photon orbit: 3M at a=0, 1.56M at a/M=0.9 prograde.

Tests 9/9 PASS: horizons, tortoise roundtrip, Schwarzschild potential limit, ergosphere/orbits, QNM known value, QNM Kerr trend, RESPA energy/convergence, RESPA reference match, Kerr stability.

Run: `python3 -c "import test_kerr_wave as t; [getattr(t,n)() for n in dir(t) if n.startswith('test_')]"`

Moves no Event Horizon formula/design. Solver tooling only. Negative-energy source remains open, manufacturing closed.
