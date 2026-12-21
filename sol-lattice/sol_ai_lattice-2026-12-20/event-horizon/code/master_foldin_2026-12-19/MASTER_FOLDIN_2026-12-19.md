# Event Horizon — Master Fold-In (2026-12-19)

Brian Durgin design record. Code written under Brian's orders, open
source under his name. Paper/simulation only. Negative-energy
source open. Manufacturing closed. No video, post, manufacture,
or flash. WB-001 untouched; standard Teukolsky / Leaver /
Sasaki-Nakamura physics beside it.

This package records ONE fold-in block inserted into
MASTER_FILE_COMPLETE.md after the delegated best-solution rulings
block and before Chapter 2 (the same annex position as the WB-6
and overtones/EM/ringdown/excitation-greybody merges), summarizing
five packages built and tested locally on 2026-12-19:

1. EVENT_HORIZON_KERR_EXCITATION_2026-12-19 — Kerr excitation
   factors B, fundamental scalar l=m=1 and gravitational l=m=2,
   a/M = 0 to 0.99. Scalar B -0.150670+0.022814i (a=0) to
   +0.029255-0.027549i (0.99), |B| 0.152387 -> 0.040184;
   gravitational (Sasaki-Nakamura convention) B
   +0.126902+0.020315i to -0.048050+0.032944i, |B| 0.128518 ->
   0.058259. Tests 26/26 PASS.
2. EVENT_HORIZON_OVERTONE_EXCITATION_2026-12-19 — overtone
   excitation factors B_n, n=0,1,2, Schwarzschild scalar l=1/l=2
   and grav l=2, Kerr scalar l=m=1 n=1,2. |B_1|>|B_0| in every
   Schwarzschild family; largest Kerr value a/M=0.9, n=2,
   |B_2|=0.43425364. Tests 15/15 PASS.
   FLAG: in the prior EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19
   Kerr basis the asymptotic-series coefficient b2 appears off by
   +a^2 (prior b2 = (2 a^2 q - 2 a m omega - lambda)/(2 q) vs
   checked b_2 = (-2 a m omega - lambda)/(2 i omega), outgoing
   branch). a=0 unaffected; prior Kerr greybody values at a>0 may
   shift slightly. Recorded honestly in the master fold-in; the
   prior package was NOT silently fixed — a rerun/correction
   package is needed before quoting those a>0 values as exact.
3. EVENT_HORIZON_KERR_RINGDOWN_2026-12-19 — Kerr scalar l=m=1
   time-domain ringdown, radial Teukolsky PDE with A_lm frozen at
   l(l+1)=2 (not full 2+1). Fit vs WB-4 Leaver: Re errors
   <=0.17%, Im <=1.375% at a/M=0.9 (0.437907-0.072836i); Im
   residual is frozen-A model error, not discretization.
   Tests 16/16 PASS.
4. EVENT_HORIZON_HIGHER_MODES_EXTREMAL_2026-12-19 — l=m=3,4
   scalar/EM/grav QNMs to a/M=0.99 (e.g. grav l=m=4
   1.7731362936-0.0294746608i) plus near-extremal a/M=0.995/0.999
   scalar l=m=1 (0.999: 0.5033441956-0.0175188955i) and grav
   l=m=2 (0.999: 0.9558544196-0.0105305890i). Tests 21/21 PASS.
5. EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19 — Kerr
   EM/grav greybody with superradiant sign (Gamma<0 exactly for
   omega<m Omega_H); grav a/M=0.99 Gamma_min -0.547555 (54.8%
   amplification, rotational-energy extraction, NOT a
   negative-energy source); overtone ringdown fit relative RMS
   improves about 190-400x early when n=0+1+2+tail replaces
   n=0 only. Tests 15/15 PASS.

The exact inserted master block is reproduced in
FOLDIN_BLOCK_2026-12-19.md in this package, and a copy of the
updated MASTER_FILE_COMPLETE.md is included in the Drive zip.
test_master_foldin.py checks the block is present exactly once in
the master, in the right position (after delegated rulings,
before Chapter 2), with the headline values, test counts, limits,
and the b2 flag, and that WB-001/WB-6/delegated-rulings text is
still present.

Limits, honestly: standard-physics solver tooling only; moves no
Event Horizon formula or design. Kerr ringdown is frozen-A, not
full 2+1. Overtone excitation Kerr side is scalar only,
a/M<=0.9. Greybody/overtone-fit amplitudes are window/initial-
data dependent, frequencies fixed not fitted. The b2 flag above
stands until a correction rerun. Negative-energy source remains
OPEN; superradiance does not close it. Manufacturing CLOSED.
Forks sensors only. Nothing posted.
