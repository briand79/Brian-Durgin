# Curved Spacetime Scalar Wave Solver — 2026-12-19

Brian's design/summary, code written under his orders, open source under his name. Paper/simulation only.

Implemented from Brian's Drive summary *Numerical Methods for Curved Spacetime Scalar Wave Equations* (Schwarzschild):

- Covariant wave equation □_g Ψ = 0 reduced in tortoise coordinate r* = r + 2M ln|r/2M − 1|
- ∂ttΨ − ∂r*r*Ψ + V_l(r)Ψ = 0, V_l = (1−2M/r)[l(l+1)/r² + 2M/r³]
- FDTD leapfrog, Mur absorbing boundaries
- CFL Δt ≤ Δx/c, Courant 0.9 default
- Local timestepping: fine patch subcycled 2× coarse step
- Energy diagnostic

Tests 7/7 PASS: tortoise roundtrip, potential peak near photon sphere 3M, CFL limit, flat-space pulse split + energy conservation, Schwarzschild stability, second-order convergence vs analytic flat-space solution, LTS run.

Run: `python3 -c "import test_scalar_wave as t; [getattr(t,n)() for n in dir(t) if n.startswith('test_')]"`

Moves no Event Horizon formula/design. Solver tooling for master-computer work. Negative-energy source remains open, manufacturing closed.
