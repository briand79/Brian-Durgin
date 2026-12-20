**Kerr excitation / overtone excitation / Kerr ringdown / higher
modes + near-extremal / Kerr greybody + overtone fit
(folded in 2026-12-19 on Brian's order)**
[ESTABLISHED forms; runs NUMERICAL; standard Teukolsky / Leaver /
Sasaki-Nakamura physics, WB-001 untouched; solver tooling, moves
no Event Horizon formula/design; paper/simulation only]

1. Kerr excitation factors B = [A_out/(2 omega)]/(dA_in/domega),
fundamental modes, a/M = 0, 0.3, 0.6, 0.9, 0.99. Convention:
Kerr tortoise x = r + (2 r_+/(r_+ - r_-)) ln((r - r_+)/2)
- (2 r_-/(r_+ - r_-)) ln((r - r_-)/2), reducing to the
Schwarzschild package convention at a = 0. Scalar s = 0,
l = m = 1: B = -0.150670 + 0.022814i (a/M = 0) to
+0.029255 - 0.027549i (0.99); |B| falls 0.152387 to 0.040184.
Gravitational s = -2, l = m = 2, Sasaki-Nakamura convention
B = B_Teukolsky c0/(16 omega^4),
c0 = lambda(lambda + 2) - 12 i omega - 12 a omega (a omega - m):
B = +0.126902 + 0.020315i (a/M = 0) to -0.048050 + 0.032944i
(0.99); |B| falls 0.128518 to 0.058259; raw Teukolsky B_T in
the paper. a/M = 0 rows reproduce the Schwarzschild excitation
package to 9e-7 (scalar) and 7e-7 (gravitational); accuracy
about 1e-5. Fundamental modes only, no EM. Tests 26/26 PASS.
Package EVENT_HORIZON_KERR_EXCITATION_2026-12-19.

2. Overtone excitation factors B_n, n = 0, 1, 2, same
Berti-Leaver normalization/tortoise phase convention, by
complex-scaled contour norm integral (direct A_in extraction is
exponentially ill-conditioned for overtones and was abandoned,
not reported). Schwarzschild: scalar l = 1 B_0 = -0.15067047
+ 0.02281448i, B_1 = +0.02896600 + 0.18882132i,
B_2 = +0.09351452 - 0.08773398i; scalar l = 2 B_0 = +0.11935472
+ 0.01342848i, B_1 = +0.03552015 - 0.26427171i,
B_2 = -0.28608203 + 0.04591831i; grav l = 2 B_0 = +0.12690238
+ 0.02031510i, B_1 = +0.04768222 - 0.22375417i,
B_2 = -0.19028776 + 0.01574521i. |B_1| > |B_0| in every
Schwarzschild family (factors 1.25 / 2.22 / 1.78); n = 2 turns
down for scalar l = 1 and grav l = 2, keeps growing for scalar
l = 2; no monotonic low-n explosion. Kerr scalar l = m = 1
n = 1, 2 at a/M = 0, 0.6, 0.9: |B_n| grows with spin, largest
a/M = 0.9, n = 2, B_2 = -0.03492190 + 0.43284719i,
|B_2| = 0.43425364. Validation: n = 0 vs fundamental package
<= 5e-8, Kerr a = 0 vs Schwarzschild <= 1e-6, convergence
<= 1.8e-5 worst case. Limits: n <= 2, Kerr scalar only,
a/M <= 0.9 validated, double precision. Tests 15/15 PASS.
Package EVENT_HORIZON_OVERTONE_EXCITATION_2026-12-19.
FLAG (recorded honestly, prior package NOT silently fixed):
in the prior EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19 Kerr
basis the asymptotic-series coefficient b2 appears off by
+a^2 (prior code b2 = (2 a^2 q - 2 a m omega - lambda)/(2 q)
vs checked b_2 = (-2 a m omega - lambda)/(2 i omega) for the
outgoing branch). a = 0 is unaffected, so the Schwarzschild
excitation/greybody values above stand; the prior Kerr
greybody values at a > 0 (scalar l = m = 1, e.g. a/M = 0.9
Gamma(0.2) = -0.00134, Gamma(0.5) = 0.933 in the merged block
above) may shift slightly and need a rerun/correction package
before being quoted as exact.

3. Kerr time-domain ringdown, scalar l = m = 1, radial
Teukolsky PDE in tortoise coordinate with A_lm frozen at
l(l+1) = 2 (honest limit: not full 2+1 Teukolsky, angular
equation not evolved, true A_lm(a omega) is complex and
frequency-dependent). Two-branch fit t = 60-110M, Prony
cross-checked, vs WB-4 Leaver: a/M = 0: 0.292438 - 0.097449i
(err 0.170%/0.216%); 0.3: 0.319734 - 0.096866i
(0.122%/0.181%); 0.6: 0.360515 - 0.092815i (0.064%/0.622%);
0.9: 0.437907 - 0.072836i (0.154%/1.375%). Re errors
<= 0.17%, Im <= 1.375% at a/M = 0.9; grid refinement moves
omega under 0.02% at a/M = 0.9, so the Im residual is frozen-A
model error, not discretization. Supersedes RESPA trend values
for ringdown. Tests 16/16 PASS.
Package EVENT_HORIZON_KERR_RINGDOWN_2026-12-19.

4. Higher modes l = m = 3, 4 (scalar s = 0, EM s = -1,
grav s = -2, n = 0, a/M = 0 to 0.99) + near-extremal
extension, full-basis spheroidal angular solver + Leaver
continued fraction depth 3000, continuation steps <= 0.01 to
0.99, <= 0.0005 beyond (a 0.005 step past 0.99 jumped branches
for scalar l = m = 1; rejected value documented in the paper).
Headline omega M at a/M = 0.99: scalar l = m = 3:
1.3686344933 - 0.0302444534i, l = m = 4:
1.8110574209 - 0.0300345642i; EM l = m = 3:
1.3554898426 - 0.0298602615i, l = m = 4:
1.8005860500 - 0.0298219906i; grav l = m = 3:
1.3230831156 - 0.0294026680i, l = m = 4:
1.7731362936 - 0.0294746608i. Near-extremal: scalar l = m = 1
a/M = 0.995: 0.4991046548 - 0.0292706086i, 0.999:
0.5033441956 - 0.0175188955i; grav l = m = 2 0.995:
0.9056636997 - 0.0219106988i, 0.999:
0.9558544196 - 0.0105305890i (0.000392 below
m Omega_H = 0.9562460683). Validated vs Schwarzschild
reference values < 4e-11, residuals < 1e-12. Tests 21/21 PASS.
Package EVENT_HORIZON_HIGHER_MODES_EXTREMAL_2026-12-19.

5. Kerr greybody Gamma(omega), EM s = -1 l = m = 1 and
grav s = -2 l = m = 2, a/M = 0, 0.6, 0.9, 0.99, omega grid
0.05-1.0, flux-ratio method. Sign check PASS: Gamma negative
exactly for omega < m Omega_H (superradiant band), positive
above, zero at band edge (<1e-12); a = 0 matches Schwarzschild
Regge-Wheeler greybody to <2e-5. Peaks: EM Gamma_min
-0.040652 (a/M = 0.99, omega 0.400; 4.07% amplification);
grav Gamma_min -0.547555 (a/M = 0.99, omega 0.834; 54.8%
amplification). Superradiance is rotational-energy extraction,
NOT a negative-energy source; source gap unchanged.
Overtone ringdown fit (Schwarzschild scalar l = 1 FDTD, fixed
Leaver frequencies n = 0, 1, 2, least-squares amplitudes):
relative RMS at fit start t0 = 30 falls 0.1587 (n = 0 only)
to 0.000851 (n = 0+1+2+tail), t0 = 35: 0.05555 to 0.000138,
t0 = 40: 0.05808 to 0.000200 — about 190-400x early-time
improvement from including overtones; n = 2 useful early only
(tau_2 = 1.85), not late. Limits: frequencies fixed not
fitted; amplitudes depend on window, initial data, observer,
empirical Price tail column, FDTD dx; no Kerr Hawking mode sum
or free-frequency QNM fit claimed. Tests 15/15 PASS.
Package EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19.

Fold-in package EVENT_HORIZON_MASTER_FOLDIN_2026-12-19.
Paper/simulation only; negative-energy source open;
manufacturing closed; forks sensors only; nothing posted;
no video, manufacture, or flash.

