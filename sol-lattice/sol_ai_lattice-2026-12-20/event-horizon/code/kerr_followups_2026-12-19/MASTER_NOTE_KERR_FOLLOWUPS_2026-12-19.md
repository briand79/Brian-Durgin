# Master Note — Kerr Follow-Ups (2026-12-19)

Note file only; MASTER_FILE_COMPLETE.md was not edited by this
package (parallel workers). Insert-ready summary for the master
fold-in. Brian Durgin design record; code written by Muse under
Brian's orders, open source under his name. Paper/simulation only.
Negative-energy source open (HOLD_SOURCE_OPEN). Manufacturing
closed.

Package: EVENT_HORIZON_KERR_FOLLOWUPS_2026-12-19
(kerr_followups.py, test_kerr_followups.py 22/22 PASS).

New results:

1. Kerr overtone excitation factors B_n, n = 1, 2, spins
   a/M = 0, 0.3, 0.6, 0.9, 0.99 — EM s = -1, l = m = 1 (Regge-Wheeler
   convention, B = B_T D / (4 omega^2), D the Teukolsky-Starobinsky
   constant reducing to lambda at a = 0) and gravitational s = -2,
   l = m = 2 (Sasaki-Nakamura convention, B = B_T c0 / (16 omega^4)).
   Method: complex-scaled contour norm integral in the variable
   Y = sqrt(r^2 + a^2) Delta^(s/2) R, generalising the overtone
   excitation package; direct A_in extraction is ill-conditioned
   for overtones and was not used. Raw B_T tabulated alongside.
   Headline values: EM |B_2| peaks at 0.588 (a/M = 0.9); grav
   |B_2| reaches 1.562 (a/M = 0.9) and 1.712 (a/M = 0.99).
   Validation at a = 0 against independent Regge-Wheeler contour
   values: EM to 3.1e-7, grav to 2.7e-5. Accuracy about 1e-5
   typical, about 5e-4 worst case (grav, a/M = 0.9, n = 2).
   EM overtone frequencies are new, from the same Leaver
   inverted-fraction solver (residuals at most 1.8e-9 at the
   tabulated 10-digit frequencies); grav frequencies are the
   EVENT_HORIZON_OVERTONES table, unchanged.

2. Kerr greybody factors EM l = m = 1 and grav l = m = 2, spins
   0, 0.6, 0.9, 0.99, re-computed with the flux machinery of
   EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19 (which
   already held this table; this is re-verification and
   consolidation, not a first computation). Sign check passes:
   Gamma < 0 exactly inside 0 < omega < m Omega_H, Gamma > 0
   outside, band-edge Gamma zero to below 1e-10. Gamma_min:
   EM -0.001046 / -0.014451 / -0.040652 and grav -0.000597 /
   -0.064201 / -0.547555 at a/M = 0.6 / 0.9 / 0.99. The corrected
   scalar b2 of EVENT_HORIZON_KERR_GREYBODY_B2_CORRECTION_2026-12-19,
   b2 = (-2 a m omega - lambda) / (2 q), remains the coefficient of
   record; the flux machinery reused here does not use it.

3. Spin-weighted spheroidal eigenvalue table
   A_{s,l,m}(a omega_QNM), fundamentals, s = 0, -1, -2, l = m up to
   4 (s = -2 starts at l = 2), spins 0 to 0.99, 55 rows. Basis
   convergence n_basis 30 vs 40 vs 50: maximum drift 1.1e-13.
   Leaver residuals at most 9.6e-14. Frequencies reproduce the
   higher-modes package for l = m = 3, 4.

Status lines for the master: standard Teukolsky/Leaver physics,
solver tooling only; moves no Event Horizon formula or design;
WB-001 untouched; negative-energy source OPEN (HOLD_SOURCE_OPEN);
superradiance is not a negative-energy source; fabrication next,
not done.
