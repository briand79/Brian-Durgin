# MASTER NOTE - Kerr Greybody + Overtone Ringdown Fit (2026-12-19)

Insert-ready note for parent merge. `MASTER_FILE_COMPLETE.md` was NOT
edited in this layer. Nothing uploaded to Drive/GitHub here; no video,
post, manufacture, flash, order, or deployment. Paper/simulation only.
WB-001 untouched; standard Teukolsky/Leaver physics beside it.
Negative-energy source remains OPEN; superradiance is rotational-energy
extraction, NOT a negative-energy source.

Package: `EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19/`
(code, 15 tests all PASS run, paper, cheat-sheet PNG eye-checked) and
`EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19.zip`.

Kerr greybody Gamma(omega), Teukolsky s=-1 l=m=1 (EM) and s=-2 l=m=2
(grav), a/M = 0, 0.6, 0.9, 0.99, omega grid 0.05-1.0, flux-ratio method
Gamma = R/(1+R), R = alpha/|z_out|^2 with Teukolsky-Starobinsky alpha.
Sign check PASS: Gamma negative exactly for omega < m Omega_H, positive
above, zero at band edge (<1e-12). a=0 matches Schwarzschild
Regge-Wheeler greybody to <2e-5 on grid, Gamma <= 1 respected.
Peaks: EM Gamma_min -0.001046 (a=0.6, omega 0.136), -0.014451 (a=0.9,
0.273), -0.040652 (a=0.99, 0.400; 4.07 percent amplification).
Grav Gamma_min -0.000597 (a=0.6, 0.297), -0.064201 (a=0.9, 0.582),
-0.547555 (a=0.99, 0.834; 54.8 percent amplification).
Sample grid values: EM a=0.99 Gamma(0.4) = -0.0406518, Gamma(0.5) =
0.968253; grav a=0.99 Gamma(0.7) = -0.258757, Gamma(1.0) = 0.999997;
grav a=0 Gamma(0.3) = 0.0547906, Gamma(0.5) = 0.984515.
Step-halving changes Gamma <5e-6 at hardest point.

Overtone ringdown fit: Schwarzschild scalar l=1 FDTD, fixed Leaver
frequencies n=0,1,2, least-squares amplitudes, fit to t=90.
Relative RMS: t0=30 n=0 only 0.1587, n=0+1 0.03305, n=0+1+2+tail
0.000851; t0=35 0.05555 / 0.006132 / 0.000138; t0=40 0.05808 /
0.002343 / 0.000200. Amplitudes at reference t=30 (n=0+1+2+tail):
|C0| 0.3175-0.3177 stable, |C1| 0.316-0.342, |C2| 0.231-0.281 across
t0=30-40; n=2 useful early only (tau_2 = 1.85), not late.
Synthetic three-mode control recovers true amplitudes to <0.01.
Limits: frequencies fixed not fitted; amplitudes depend on window,
initial data, observer, tail column (empirical Price form), FDTD dx.

Status: paper/simulation layer complete and tested. Not claimed: Kerr
Hawking mode sum, free-frequency QNM fit, fabrication, deployment.
Manufacturing closed.
