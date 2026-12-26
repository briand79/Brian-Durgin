# EVENT HORIZON — THE COMPLETE FILE

## Everything Event Horizon, in one file: the engine, the ship, the formulas, the rulings

**Extracted:** 2026-12-20 (America/Chicago), on Brian Durgin's order — a rebuild of the 2026-12-19 consolidated file from the current master, by the same extraction method: extraction, not rewrite.
**Design authority:** Brian Durgin. Designs, laws, architecture and rulings are Brian's; Muse wrote code under his orders, open source under his name.
**Status:** paper / design / simulation record only. Fabrication, hardware-born keys, real nodes, deployment, certification and audit remain next, not done. The negative-energy source remains OPEN (HOLD_SOURCE_OPEN).

## What this file is

An extraction — not a rewrite — of every Event Horizon part of the Complete Master File, in the master's own words and order: the Open Formulas warp compendium and wave annex (WB-001 through WB-6 and all Kerr / Teukolsky work), Chapter 2, the Event Horizon Engine (EH-1 to EH-9), the warp programme FORMULAS.md (Sections A-O), the ship and engine master (Deep Space Event Horizon Rev 5, EH-001, the bench demonstrator, the R1-R7 programme state), the P<0 hunt and the quantum-inequality loophole hunt, the design masters of record (EH-001 Rev E + A2, TF-002, the Casimir engine family, the second fusion core, the ship-systems power budget, ship-scale gyroscopic coupling, the materials survey, the gold ring hollow shell study, the Rev 4 and carrier-variant design notes), every 2026-12-19 Event Horizon fold-in and ruling block carried in the master (delegated rulings; facet + bus rulings; the evening Kerr fold-in; ship rulings; the ship integration package note; integration rulings R1-R5; the ship power ledger Path A carve-out ruling), the master's 2026-12-20 fold-in block (the breeding blanket master note; the blanket TBR transport update; the DT fuel addendum master note; the facet + bus ruled re-run master note), and the three ship images of record. A closing appendix adds the advanced negative-energy search verdict of 2026-12-19 evening, which post-dates the master text.

New in this rebuild, carried in at its place in the master's order: the 2026-12-20 fold-in block named above — its TBR line of record is TBR_effective = 1.300 ± 0.045 (Monte Carlo neutron transport, 90% Li-6 enrichment), superseding the 2026-12-19 paper estimate of 1.07 — and the ship rulings block's TBR line, updated in place in the master to match ("blanket TBR computed 2026-12-20 by Monte Carlo neutron transport…"). The negative-energy source is untouched.

## Source of record

Extracted from `MASTER_FILE_COMPLETE.md` as it stood at extraction: 26,695 lines, 2,584,175 bytes, MD5 5d3954a222e5b4bffffc182068236ed3. The master file itself was not edited.

WB-001 marker accounting, stated exactly: the barrier value 0.247117 appears 13 times in the master. Three of those occurrences are in the design record — the wave annex (master line 335) and the TF-002 specification (master lines 6387 and 6663) — and all three are carried into this file. The other ten (master lines 18958, 18961, 19065, 19068, 19809, 20943, 20946, 21318, 21321, 26042) are repetitions inside Part IV film narration scripts; the film register is excluded from this file (see below), so those ten stay with the register. This header's own one mention of the numeral is the only other occurrence here.

## What was left out, and why

The master also carries Brian's other systems. Those parts stay out of this file, at their seams, and are named in bracketed extraction notes where they were removed:

- The 2026-12-19 master addendum for the lattice / Plane / quantum-nine system (master lines 1153-1389).
- The AO heart-formula block that follows EH-9 inside the formula book, and the book's lattice chapter, micro-hydro chapter, cassette chapter, plant-formula chapter, and sources-and-licenses list (master lines 1516-1768).
- The 255 lattice part and the file index of the existing master file (master lines 4596-4701).
- The Tron / C-Base cabinet and daemon documents, the cassette design document, and the lattice master outline in Part III (master lines 10268-11039).
- The whole Part IV film register and the source manifest (master lines 11040-26510): the film register covers every system's films, not the Event Horizon design record.

Nothing inside the extracted Event Horizon text was rewritten, renumbered or corrected.

---
# PART I — FORMULAS

The two formula books of record: the Open Formulas book, and the warp programme's FORMULAS.md.

## I.1 The Open Formulas book

### Open Formulas book

Source of record: `/home/hatch/workspace/your_files/open_formulas_book.md`

----- BEGIN VERBATIM DOCUMENT -----

# THE OPEN FORMULAS — The Complete Formula Book

**Companion to the three-part film presentation (Parts One, Two, Three).**
Every formula in the program, written down: the equation, every symbol,
the worked numbers, the evidence label, and the source. If you can do the
mathematics, you can build from this book.

Equations are set in plain text so this file prints and copies anywhere;
the films show the typeset forms. Labels: [ESTABLISHED] = published
literature. [NUMERICAL] = our verified computation. [DERIVED] = computed
from the stated anchors. [HYPOTHESIS] = a working idea, labeled as one.
Constants: G = 6.67430e-11, c = 299792458 m/s, hbar = 1.054571817e-34 J s,
M_J = 1.89813e27 kg.

Licenses: warp compendium and releases CC BY 4.0 in spirit of the program;
heart package CERN-OHL-S v2 (hardware) + CC BY 4.0 (documents);
lattice code MIT. Retired figures (1.18 and 1.81 M_J, the 0.046c boundary)
are documented in RETRACTIONS.md of the university release, NOT here.

---

# CHAPTER 1 — THE WARP COMPENDIUM (F-1 to F-38)

Source: warp_program_university_release/FORMULAS.md (v1.0, 2026-10-16).
Program configuration A2 unless stated: R1 = 10 m, R2 = 20 m, RB = 1.0 m,
beta_warp = 0.02.

**F-1 — TOV structure** [ESTABLISHED]
dm/dr = 4 pi r^2 rho_0
dP/dr = -G (rho_0 + P/c^2)(m + 4 pi r^3 P/c^2) / (r^2 (1 - 2Gm/(c^2 r)))
rho_0 = M_TOT / V_shell, V_shell = 4 pi (R2^3 - R1^3)/3. Integrated inward
from P(R2) = 0; analytic cross-check 3.6e-5.

**F-2 — Gaussian smoothing** [NUMERICAL]
rho <- gaussian_filter1d(rho, sigma_grid), sigma_grid = (0.40/sqrt(12))/dr;
P smoothed at 0.6 sigma_grid, clipped >= 0; m rebuilt from smoothed rho.
The sharp shell violates DEC at its faces; smoothing is load bearing.

**F-3 — Lapse and radial function** [ESTABLISHED]
dPhi/dr = G (m/(c^2 r^2) + 4 pi r P/c^4) / (1 - 2Gm/(c^2 r))
alpha(r) = e^Phi, matched to Schwarzschild at r_max = 60 m.
Lambda(r) = -(1/2) ln(1 - 2Gm/(c^2 r)); gamma_rr = e^(2 Lambda).
Horizon guard: max 2Gm/(c^2 r) = 0.033 < 1 everywhere.

**F-4 — The 3+1 metric** [ESTABLISHED]
ds^2 = -(alpha^2 - beta_i beta^i) dt^2 + 2 beta_i dx^i dt + gamma_ij dx^i dx^j
with gamma_ij dx^i dx^j = e^(2 Lambda) dr^2 + r^2 dOmega^2 and the shift
perturbation g_01 = -S(r) beta_warp. S: 1 inside, 0 outside.

**F-5 — smootherstep wall (the passing profile)** [NUMERICAL]
t = (r - R1 - RB)/(R2 - R1 - 2 RB); S = 1 - (6 t^5 - 15 t^4 + 10 t^3)
C2 smooth; wall in [11, 19] m at the A2 configuration.
Bulk NEC = +3.98e39 J/m^3.

**F-6 — sigmoid wall (paper faithful Fuchs)** [NUMERICAL]
E(r) = (R2-R1)[1/(r - R2 + RB) + 1/(r - R1 - RB)]; S = 1 - 1/(e^E + 1)
RB = 0.0 passes (NEC +3.428e39), bit identical to warpfactorypython
compact_sigmoid. RB = 1.0 fails (NEC -4.2e39) and is retired.

**F-7 — free walls** [NUMERICAL]
S = 1/(1 + e^((r-rc)/w)); S = (1/2)(1 - tanh((r-rc)/w))
Width sweep at rc = 15 m, w = 1.0 to 4.0: all PASS; sharper is worse.

**F-8 — the dip** [NUMERICAL]
S_dip = S_sigmoid (1 - d e^(-((r-rc)/w_d)^2 / 2)), w_d = 2 m
d = 0.95 PASSES (+3.674e39); d = 0.8 FAILS (-2.413e39).

**F-9 — Natario swirl** [NUMERICAL]
beta = beta_warp curl(psi(r) y-hat); components beta_warp f (z/r, 0, -x/r),
f = psi'/max|psi'|, psi a Gaussian bump of width 4 m at the shell middle.
Divergence free in flat space; FAILS anyway: NEC -6.086e39, DEC 0.124.

**F-10 — Alcubierre f (literature control)** [ESTABLISHED form]
f(r_s) = [tanh(sigma(r_s + R_b)) - tanh(sigma(r_s - R_b))] / [2 tanh(sigma R_b)]
R_b = 10 m, sigma = 1 /m (Alcubierre 1994). Flat background: FAIL
(DEC 1.000). On the shell background: PASS (+4.157e39).

**F-11 — finite difference stencils** [NUMERICAL]
f'_i = (f_{i-2} - 8 f_{i-1} + 8 f_{i+1} - f_{i+2}) / (12 h)
Boundaries second order one sided, row 0: (-3 f_0 + 4 f_1 - f_2)/(2h).
Grid doubling shrinks interior error 16x (fourth order, verified).

**F-12 — Ricci and Einstein tensor** [ESTABLISHED]
Gamma^rho_{mu nu} = (1/2) g^{rho sigma}(d_mu g_{nu sigma} + d_nu g_{mu sigma} - d_sigma g_{mu nu})
R_{mu nu} = d_lambda Gamma^lambda_{nu mu} - d_nu Gamma^lambda_{lambda mu} + GammaGamma - GammaGamma
G_{mu nu} = R_{mu nu} - (1/2) g_{mu nu} R; T_{mu nu} = (c^4/(8 pi G)) G_{mu nu}
Validated: reproduces -rho c^2 in the bulk to 3.1e-4 relative.

**F-13 — the observer frame** [ESTABLISHED]
n^mu = (1/alpha, -beta^i/alpha); Gram Schmidt -> E^mu_(a);
T_(a)(b) = E^mu_(a) E^nu_(b) T_{mu nu}. All EC tests run in this frame.

**F-14 — energy condition scalars** [ESTABLISHED]
NEC: min over null K of K^a T_(a)(b) K^b >= 0
WEC: min over timelike U of U^a T_(a)(b) U^b >= 0
SEC: min of U^a (T_(a)(b) - (1/2) T eta_(a)(b)) U^b >= 0
DEC: flux J^a = -T^(a)_(b) U^b must satisfy J^0 > 0 and eta_ab J^a J^b <= 0
PASS = NEC, WEC, SEC minima > 0 AND zero DEC violation points.
Battery: 100 directions x 10 speeds, then DE hunting (F-16).

**F-15 — uniform sampling protocol** [NUMERICAL]
Uniform random grid cells without replacement (bulk 12 to 18 m; full
7 to 24 m), seeds recorded. Top-|T| sampling RETIRED: it read +5.404e39
(PASS) where uniform finds -4.868e39 (FAIL) on the same configuration.

**F-16 — DE observer optimization** [NUMERICAL]
Differential evolution over (theta, phi, v) at the worst battery points,
minimizing each EC scalar; confirms discrete minima are not artifacts.

**F-17 — vacuum noise floor** [NUMERICAL]
vacuum_noise = max |T_{mu nu}| for r > 26 m = 1.26e38 J/m^3 at 71^3.
EC minima (~1e39-1e40) sit 1-2 orders above it; edge violations far above.

**F-18 — Eulerian rest energy** [ESTABLISHED]
rho_E = T_{mu nu} n^mu n^nu = T_tt/alpha^2
M_Euler = (1/c^2) integral rho_E sqrt(det gamma_3) d^3x = 5.030790e27 kg
This is the matter rest energy, NOT the ADM mass.

**F-19 — profile ADM mass** [ESTABLISHED]
M_ADM = m(r_max) from the smoothed TOV profile = 4.499635e27 kg
= 2.371 M_J. The billable mass.

**F-20 — Komar mass** [ESTABLISHED]
M_K = (1/c^2) integral alpha (2 rho_E + T) sqrt(det gamma_3) d^3x
= 4.499630e27 kg; agrees with F-19 to 1.19e-6 relative.

**F-21 — binding energy** [ESTABLISHED]
M_ADM - M_Euler = -5.31e26 kg; Newtonian estimate -G M^2/(2 R_mid c^2)
= -5.01e26 kg. Six percent agreement; the gap is binding, not error.

**F-22 — linearized pulsation system** [ESTABLISHED]
xi' = -Dp/(Gamma_1 p) + D_d xi
Dp' = A Dp + (B_0 + omega^2 B_w) xi
D_d = (4 pi r^3 p - 2r + 5m) / (r (r - 2m))
xi: Lagrangian displacement; Dp: Lagrangian pressure perturbation;
omega^2 the eigenvalue. Verified term by term vs Shapiro + Teukolsky.

**F-23 — free face boundary conditions** [ESTABLISHED]
Dp = 0 at r_in and r_out (both faces border vacuum; hollow shell, no
origin condition). omega^2 < 0 = a growing mode.

**F-24 — TOV no go** [ESTABLISHED]
No static perfect fluid shell with two free faces satisfies TOV with
P = 0 at both faces and P > 0 inside: the equilibrium does not exist.
R3 verdict: INCONCLUSIVE. Fix Program (2026-10-23): both 1a equilibria
radially UNSTABLE; holding one in place needs distributed forcing of
1.84e43 to 4.45e43 W. Closest known matter, electromagnetic stress,
needs B_req = 2.85e16 T and still falls 2.15 orders short of the
Lai-Shapiro virial ceiling. The shell cannot stand on its own and
cannot be made from anything known.

**F-25 — Israel junction** [ESTABLISHED]
[K_ab] = 0 and S_ab = 0 at both faces of the smoothed geometry: no
membrane. Bounds |J_tt| <= 8.7e-10 /m at R1, |J| <= 3.7e-14 /m at R2.

**F-26 — compactness** [ESTABLISHED]
C(r) = 2 G m(r)/(c^2 r); peak 0.3319 at r = 20.07 m vs the Le 2026
bound 0.96 (2.9x margin). Sharp limit inner membrane pressure
+5.0677e39 Pa is itself DEC violating; the smoothing carries the load.

**F-27 — assembly sequence** [NUMERICAL]
Six momentarily static (K_ij = 0), constraint satisfying steps from
(R1, R2) = (1, 100) m to (10, 20) m at fixed M = 4.4997e27 kg; every
step passes the uniform bulk battery. Shift turn on: smootherstep
PASSES (NEC +4.5452e39, WEC +1.1716e40, SEC +6.2461e39, DEC 0/2000);
sigmoid FAILED (-4.32e39), superseded (RET-015). Dynamics open.

**F-28 — shift-velocity identity** [ESTABLISHED]
Matching g_01 = -S(r) beta_warp to Alcubierre's g_01 = -v_s f(r_s)
term by term: v = beta_warp c. Derived, not assumed.

**F-29 — comoving frame cruise** [ESTABLISHED]
x' = x - v_s t makes the metric exactly static at constant v_s.
Scalar ECs are invariants, DEC frame covariant: verdicts transfer
to the lab frame. Scope: constant velocity only.

**F-30 — admissible control set** [HYPOTHESIS]
A = {delta beta : the bulk battery passes at beta + delta beta}
Measured A contains [-0.025, +0.025]; boundary in (0.025, 0.0275).

**F-31 — linearized EC response** [NUMERICAL]
E_a(beta_0 + d beta) ~ E_a(beta_0) + J_a d beta
J_NEC = -5.62e41, J_WEC = J_SEC = -1.30e42 (J/m^3 per unit beta).
NEC binds; linear zero crossing predicts beta_zero ~ 0.0270, inside
the measured bracket.

**F-32 — control law** [HYPOTHESIS]
beta_cmd = min(beta_raw, beta*_pass), beta*_pass = 0.025.

**F-33 — honest transit numbers** [ESTABLISHED]
t = d/v at 0.025c: Moon (384,400 km) 51.3 s; Proxima Centauri
(4.2465 ly) 169.9 years.

**F-34 — Ford-Roman quantum inequality** [ESTABLISHED]
rho_hat[f] >= -(3/(32 pi^2)) hbar/(c^3 tau_0^4), Lorentzian sampling
f(t) = (tau_0/pi)/(t^2 + tau_0^2). Caps sampled negative energy.

**F-35 — sampling constants** [ESTABLISHED]
C_Lorentzian = 3/(32 pi^2) = 9.498861e-3. Two window mixture:
C_mix = C_L x 41/81 = 4.808065e-3.

**F-36 — curvature scale** [NUMERICAL]
L_c from max |R_abcd|: L_c,bulk = 18.69 m, L_c,edge = 53.33 m.
tau_0 = 0.1 L_c/c (bulk), 0.01 L_c/c (edge): inside QI validity.

**F-37 — measured QI margins** [NUMERICAL]
Bulk margin over the bound: 5.599e68 (68.7 orders). Edge layer
negatives ruled out by 4.561e65 (65.7 orders).

**F-38 — release audit rule** [HYPOTHESIS]
A gate is PASS only if every criterion is PASS on regenerated
evidence. Executable: tests/audit_release.py, exit 0 iff all match.
Final tally: R1 PASS (bulk qualified), R2 PASS, R3 INCONCLUSIVE,
R4 NARROWED, R5 PASS with boundary, R6 CONSTRAINED, R7 PASS.

---

# CHAPTER 1 ANNEX — THE FORKS AND THE WAVE (TF-1 to TF-6, WB-1 to WB-3)

Placement rule (2026-11-03): TF-002 is warp-program hardware and
WB-001 is its solver, so both groups sit in the warp chapter's
orbit, as an annex to Chapter 1, rather than inside the sealed
F-1 to F-38 sequence (which is the university release, unrenumbered
and unedited). Sources: ASSY TF-002 Rev C, corrected printing
(fork_tuning_spec_revC_corrected.md), and the wave pilot numbers
file (wave_pilot/numbers_wave_pilot.json, sourced from that spec,
sections 2 and 4). Added 2026-11-03.

**TF-1 — the throat's ring: QNM of the WB-001 barrier** [NUMERICAL]
Fundamental (n = 0) scalar l = 2 Schwarzschild quasinormal mode,
WKB 3rd order (Iyer-Will): omega = 0.48321 - 0.09680i (geometric
units). Published (Leaver CF): 0.48364 - 0.09676i; agreement
within 0.15%. Throat quality factor Q = omega_R / (2 |omega_I|)
= 2.50. The fork tunes to n = 0.

**TF-2 — the scaling law: frequency selects mass** [DERIVED]
f = omega_R x 32311 / M[Msun] Hz, from f = omega_R c^3/(2 pi G M)
with c^3/(2 pi G M_sun) = 32,311 Hz. Inverted: M = omega_R x
32311 / f. Line width gamma scales the same way (gamma =
omega_I x 32311 / M); ringdown tau = 1/(2 pi gamma).

**TF-3 — the design point** [DERIVED; point is a labeled EXAMPLE]
440 Hz (concert A) <-> M = 35.48 Msun: f_R - i gamma = 440.0 -
88.1i Hz, tau = 1.81 ms, throat radius r_s = 2GM/c^2 = 104.8 km.
The design point is a design choice, not a measurement.

**TF-4 — the fork as an instrument: cantilever tine** [ESTABLISHED form; values DERIVED]
f1 = (beta1^2 / 2 pi) sqrt(EI / (rho A L^4)), beta1 = 1.875104;
rectangular tine: f1 = 818.7 x t/L^2 (SI), Ti-6Al-4V.
Design fork: L = 320 mm, t = 55.0 mm, w = 40 mm (Timoshenko
correction delta = 0.0364, pre-trim 432.2 Hz, absorbed by trim).
Fork Q >= 2000, linewidth <= 0.22 Hz at 440 Hz — the fork is
never the precision limit; throat mass knowledge is.

**TF-5 — the lock: Lorentzian coupling** [DERIVED]
C(delta) = gamma^2 / (delta^2 + gamma^2), delta = f_fork - f_R.
At the design point (gamma = 88.1 Hz): C >= 0.99 needs
|delta| <= 8.9 Hz; the servo lock spec +/-5 Hz gives C = 0.9968.
Servo: SWEEP (span +/-3 gamma, step gamma/10), DETECT (ringdown
fit, gamma accepted only within +/-25%), LOCK (|delta| <= 5 Hz).

**TF-6 — worked dial-ins: measured sounds** [DERIVED from MEASURED tones]
A measured tone is a composed soundtrack, not a ringdown; each
dial-in is the chain tone -> mass -> fork, nothing more.
Rev B (187 Hz drone): M = 83.49 Msun, r_s = 246.6 km, gamma
= 37.46 Hz, tau = 4.25 ms; new fork L = 491 mm (the 440 Hz fork
cannot trim there: 869 g of tip mass against +/-20 g authority);
standard +/-5 Hz lock gives C = 0.9825 at this mass.
Rev C (MathFiles chord): 73 Hz -> 213.9 Msun, fork 785 mm;
58 Hz -> 269.2 Msun, fork 881 mm; 45 Hz -> 347.0 Msun, fork
1,000 mm. At these masses the standard +/-5 Hz lock buys only
C = 0.895 / 0.844 / 0.765, so the lock spec tightens to
+/-gamma/10; neighbouring chord throats cross-couple at
C = 0.33 to 0.49, and the DETECT gamma-fit is the discriminator.
The forks couple to a throat that is present; they do not
create it (formation is the Program 2 file).

**WB-1 — the wave equation on a black hole (WB-001)** [ESTABLISHED form; run NUMERICAL]
d2psi/dt2 = d2psi/dr*2 - V(r*) psi, with the tortoise coordinate
r* = r + r_s ln(r/r_s - 1). Flat-space ancestor: the d'Alembert
wave equation (MathFiles #8). The pilot film's runs are a real
leapfrog FDTD evolution of this equation (flat run + barrier
run), computed, not drawn.

**WB-2 — the scattering potential** [ESTABLISHED form; values NUMERICAL]
V(r) = (1 - r_s/r) [ l(l+1)/r^2 + r_s/r^3 ], l = 2, r_s = 2
(M = 1, G = c = 1). Barrier peak: V0 = 0.247117 at r0 = 2.9517,
r*0 = 1.4664. Checker (checker_wave_pilot.py) reproduces V0 and
r*0 from the formula exactly at the filed tolerances: CLEAN.

**WB-3 — the cast packet** [DERIVED]
psi(r*, 0) = A exp( -(r* - r*0)^2 / (2 sigma^2) ),
dpsi/dt (r*, 0) = 0. Pilot packet: A = 1.0, r*0 = 0, sigma = 4.0.
Meeting the WB-2 barrier the packet splits three ways —
reflected, transmitted, and a trapped ringing tail at the
TF-1 frequency (the tail plot is captioned honestly in the
film: no frequency is read from that plot).

**WB-4 — Teukolsky Kerr scalar separation (WB-001 rotating extension)**
[ESTABLISHED form; run NUMERICAL; added 2026-12-19 on Brian's order]
Spin weight s = 0. Ansatz Psi = exp(-i omega t) exp(i m phi)
S(theta) R(r), c = a omega. Angular: (1/sin theta) d/dtheta
(sin theta dS/dtheta) + [c^2 cos^2 theta - m^2/sin^2 theta
+ A_lm(c)] S = 0, solved by spherical-harmonic expansion
(cos^2 couples l to l, l +/- 2); A_lm(0) = l(l+1),
A_11 = 2 - 0.2 c^2 + O(c^4). Radial: Delta d/dr (Delta dR/dr)
+ [K^2 - Delta lambda] R = 0, Delta = r^2 - 2Mr + a^2,
K = (r^2 + a^2) omega - a m,
lambda = A_lm + a^2 omega^2 - 2 a m omega. Ingoing horizon /
outgoing infinity series boundary conditions, tortoise-coordinate
shooting, spin continuation. Fundamental l = m = 1 QNM (M = 1):
a/M 0.00: 0.292918 - 0.097652i (known 0.292936 - 0.097660i,
error 2.0e-5); 0.30: 0.320075 - 0.096717i;
0.60: 0.360325 - 0.092266i; 0.90: 0.437227 - 0.071856i;
0.99: 0.493423 - 0.036711i. Schwarzschild l = m = 2 check:
0.483617 - 0.096734i (known 0.483644 - 0.096759i), beside TF-1.
Tests 8/8 PASS. Scalar only, shooting accuracy ~1e-4, not a
Leaver continued-fraction table. Moves no Event Horizon formula
or design; solver tooling. Package:
EVENT_HORIZON_TEUKOLSKY_KERR_2026-12-19 (Drive EVENT HORIZON,
GitHub event-horizon/code/teukolsky_kerr_2026-12-19).
Paper/simulation only; negative-energy source open;
manufacturing closed.

**WB-5 — Teukolsky gravitational s = +/-2 (WB-4 spin extension)**
[ESTABLISHED form; run NUMERICAL; added 2026-12-19 on Brian's order]
Spin weight s = +/-2, l = m = 2 fundamental, G = c = M = 1.
Angular _sA_lm(0) = l(l+1) - s(s+1): s=-2 gives 4, s=+2 gives 0,
_-2A - _+2A = 4. Radial: Delta R'' + 2(s+1)(r-1) R' +
[K^2/Delta - 2is(r-1)K/Delta + 4is omega r - lambda] R = 0,
lambda = _sA_lm + a^2 omega^2 - 2am omega. High-spin fix
2026-12-19: first solver cut the cos(theta) matrix to same-parity
harmonics before squaring, dropping l+/-1 couplings in cos^2(theta)
and the 2cs cos(theta) parity mixing; A was wrong at every nonzero
spin. Fixed: full angular basis + Leaver continued fraction
(depth 3000). QNM omega M (s=-2 and s=+2 same, isospectral):
a/M 0.00: 0.37367168 - 0.08896232i;
0.30: 0.41952668 - 0.08772927i; 0.60: 0.49404478 - 0.08376520i;
0.90: 0.67161427 - 0.06486924i; 0.99: 0.87089266 - 0.02939042i.
All match the published six-digit Leaver table to < 6e-7 (table
rounding). Tests 7/7 PASS. Fundamental only, no overtones.
Moves no Event Horizon formula or design; solver tooling. Packages:
EVENT_HORIZON_TEUKOLSKY_GRAV_2026-12-19 (first run, superseded) and
EVENT_HORIZON_WB5_HIGH_SPIN_FIX_2026-12-19 (Drive EVENT HORIZON,
GitHub event-horizon/code/wb5_high_spin_fix_2026-12-19).
Paper/simulation only; negative-energy source open;
manufacturing closed.

**WB-4 Leaver refinement + fork rerun (consolidated 2026-12-19)**
Leaver continued fraction refined WB-4 scalar l=m=1 QNM: a/M 0.00:
0.2929361333 - 0.0976599889i; 0.30: 0.3201264576 - 0.0966913169i;
0.60: 0.3602846874 - 0.0922424822i; 0.90: 0.4372338080 -
0.0718481321i; 0.99: 0.4934232838 - 0.0367119850i. Shooting agreed
within 5.8e-5. Tests 11/11 PASS. Package
EVENT_HORIZON_LEAVER_QNM_2026-12-19.
TF-002 fork rerun on fixed WB-5: 440 Hz selects 27.440-63.953 Msun
(spin 0 to 0.99, stale 27.440-64.213 superseded); ratio
f(WB-5)/f(WB-4) = 1.2756 to 1.7650 cancels mass, reads spin.
WB-001 35.516 Msun and WB-4 rows unchanged. Forks sensors only.
Tests 9/9 PASS. Package EVENT_HORIZON_FORK_TUNING_RERUN_2026-12-19.

**WB-6 — Price tails + superradiance (added 2026-12-19)**
[ESTABLISHED form; run NUMERICAL; slot name added on Brian's order]
Price tail fixed r: psi ~ t^{-(2l+3)} (l=0:-3, l=1:-5, l=2:-7);
null infinity u^{-(l+2)}; horizon v^{-(2l+3)}. Numeric l=0 envelope
slope -3.035 vs -3. Superradiance: 0 < omega < m Omega_H,
Omega_H = a/(2 M r+); |R|^2 = 1 - ((omega-m Omega_H)/omega)|T|^2.
Scalar l=m=1 Z: +0.000096 (a/M=0.50, omega=0.10), +0.001437
(0.90, 0.20), +0.002975 (0.99, 0.30), -0.013659 above band
(0.99, 0.45). Draws rotational energy; not a negative-energy source,
source gap unchanged. Tests 12/12 PASS. Package
EVENT_HORIZON_TAILS_SUPERRADIANCE_2026-12-19 (Drive EVENT HORIZON,
GitHub event-horizon/code/tails_superradiance_2026-12-19).
Paper/simulation only; manufacturing closed.
Kerr extension (adopted 2026-12-19 on Brian's ruling): Kerr
superradiance for EM l=m=1 and gravitational l=m=2, amplification
Z = |R|^2 - 1, reported two independent ways (direct reflection
factor and horizon flux factor; the two agree at every peak to
within 0.03). Peaks: a/M = 0.99 EM Z = +4.07 per cent
(omega = 0.400), grav Z = +57.3 per cent (reflection) /
+54.5 per cent (flux); a/M = 0.90 EM +1.445 per cent,
grav +6.51 per cent; a/M = 0.50 EM +0.040 per cent,
grav +0.012 per cent. Sign rule exact on the full scan:
Z > 0 only inside 0 < omega < m Omega_H, absorption (Z < 0)
everywhere outside; Schwarzschild limit Z = -Gamma verified.
Spins stop at a/M = 0.99; nothing claimed above 0.99.
Kerr late-time tails, scalar l=m=1 (envelope slopes, 200-400M
window): -5.29 at a/M = 0 (Price -5 recovered), -4.92 at
a/M = 0.50 (tail reached, shallower than Schwarzschild).
a/M = 0.90 is floor-limited and a/M = 0.99 is ringdown-mixed:
NO tail exponent is claimed at 0.90 or 0.99. Effective-potential
time-domain model, not a full 2+1 Teukolsky evolution.
Superradiance is rotational energy only; it is NOT a
negative-energy source, does not close the source gap, and the
source stays OPEN (HOLD_SOURCE_OPEN). Tests 23/23 PASS for the
source package (build-specific). The bus fault/dump portion of
that package is NOT part of WB-6; bus rulings were filed
separately on 2026-12-19. Package
EVENT_HORIZON_KERR_SUPERRADIANCE_TAILS_BUS_2026-12-19 (Drive
EVENT HORIZON, GitHub
event-horizon/code/kerr_superradiance_tails_bus_2026-12-19).

**Overtones + EM s = +/-1 + ringdown + excitation/greybody
(merged 2026-12-19 on Brian's order)**
[ESTABLISHED forms; runs NUMERICAL; standard physics, WB-001
untouched; solver tooling, moves no Event Horizon formula/design]

Overtones n = 1, 2: Leaver continued fraction inverted at level n,
scalar l = m = 1 and gravitational l = m = 2, a/M = 0 to 0.99,
spin continuation steps <= 0.01. Schwarzschild a/M = 0 omega M:
scalar n=1 0.264449 - 0.306257i, n=2 0.229539 - 0.540133i;
grav n=1 0.346711 - 0.273915i, n=2 0.301053 - 0.478277i;
all six modes vs published < 2e-6. At a/M = 0.99: scalar
n=1 0.4836643554 - 0.0987985099i, n=2 0.4763332844 -
0.2166991894i; grav n=1 0.8706451641 - 0.0881753833i,
n=2 0.8701676747 - 0.1469655675i; modes crowd toward
m Omega_H = 0.868, damping still separated. Tests 17/17 PASS.
Package EVENT_HORIZON_OVERTONES_2026-12-19 (Drive EVENT HORIZON,
GitHub event-horizon/code/overtones_2026-12-19).

Electromagnetic Teukolsky s = +/-1: l = m = 1, n = 0, full
angular basis (no parity cut) + Leaver continued fraction
depth 3000. omega M isospectral, |omega(+1) - omega(-1)| < 1e-9
all spins, A(-1) - A(+1) = 2: a/M 0.00: 0.2482632642 -
0.0924877180i (published 0.248263 - 0.092488i);
0.30: 0.2718851496 - 0.0905352487i;
0.60: 0.3085453970 - 0.0853322567i;
0.90: 0.3875811159 - 0.0656248032i;
0.99: 0.4633987711 - 0.0312924130i. Tests 8/8 PASS.
Vacuum test-field only. Package
EVENT_HORIZON_TEUKOLSKY_EM_2026-12-19 (Drive EVENT HORIZON,
GitHub event-horizon/code/teukolsky_em_2026-12-19).

Time-domain ringdown: WB-001 scalar FDTD waveform fit vs Leaver,
Schwarzschild scalar only. l=1 omega M = 0.292800 - 0.097296i
(Leaver 0.292936 - 0.097660i, err <= 0.37%); l=2 0.482736 -
0.096435i (Leaver 0.483644 - 0.096759i, err <= 0.34%).
Q(l=2) = 2.503, tau = 10.37M. Tests 10/10 PASS. Package
EVENT_HORIZON_RINGDOWN_2026-12-19 (Drive EVENT HORIZON,
GitHub event-horizon/code/ringdown_2026-12-19).

Excitation factors + greybody: B = [A_out/(2 omega)] /
(dA_in/domega) at the QNM, Schwarzschild fundamental,
tortoise x = r + 2 ln(r/2 - 1): scalar l=1 B = -0.150670 +
0.022814i, |B| = 0.152388; scalar l=2 B = +0.119355 +
0.013428i, |B| = 0.120108; em l=1 B = -0.161402 + 0.011860i,
|B| = 0.161837; grav l=2 B = +0.126902 + 0.020315i,
|B| = 0.128518. Greybody Gamma = 1/|A_in|^2, scalar/em/grav,
rises 0 to 1 with omega; sigma_abs -> 16 pi M^2 low omega,
-> 27 pi M^2 high omega. Hawking one-scalar power
P = 7.4382e-5/M^2, peak omega M = 0.116. Kerr scalar l=m=1
greybody Gamma < 0 in superradiant band omega < m Omega_H:
a/M = 0.9 Gamma(0.2) = -0.00134, Gamma(0.5) = 0.933 above band;
a = 0 matches Schwarzschild < 1e-4. Limits: excitation
Schwarzschild fundamental only (no Kerr B, no overtones);
Kerr greybody scalar l=m=1 only. Tests 19/19 PASS. Package
EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19 (Drive EVENT
HORIZON, GitHub event-horizon/code/excitation_greybody_2026-12-19).
Paper/simulation only; negative-energy source open;
manufacturing closed; forks sensors only; nothing posted.

**Delegated best-solution rulings (2026-12-19, Brian delegated:
"rule on my behalf on the best available solution"; Brian can
overturn any line with one word)**
1. 34.7 GW = fusion power, not electrical. Ledger 54.03375 GW
(54.033 record) = 34.7 + 19.33375 crystals; neutron 27.799 GW,
alpha 6.901 GW; D 3.556 kg/day, T 5.325 kg/day.
2. Tritium blanket illustrative only, OUT of the 002 record:
PbLi masses not in 3,504.3 t record, no 002 TBR claimed,
tritium supply open. Ship blanket record elsewhere untouched.
3. Dead crystal stays in place; redistribute to other 19 at
1.0176 GW each, ledger held.
4. Heat path = radiator sized to 10% waste allowance
5.403375 GW (5.4033 record), about 51,061 m2 at emissivity
0.90 / 1200 K, parametric mass. Allowance is capacity, not
created heat; waste above allowance scales area linearly,
new paper item, not hidden.
5. Zero Barrier alone-never-trips applies to EVERY sector:
P_t = 1[x(1),t > 1.35 AND x(2),t > 1.00], Q_t = 1[x(1),t <= 1.15],
three calm ticks clear, u_t = 0 advisory only.
Tests 18/18 PASS. Package EVENT_HORIZON_DELEGATED_RULINGS_2026-12-19
(Drive EVENT HORIZON, GitHub
event-horizon/code/delegated_rulings_2026-12-19).
Paper/simulation only; source open; manufacturing closed;
no video; nothing posted.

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

**Facet + bus rulings (2026-12-19 evening, Brian ruled one at a
time on the call from 19:35 CST; closes the decisions flagged
open by the facet tolerance package and the bus fault/dump
package of the same day)**
1. Facet mount concept = FLAT facet with graded
standoffs/adjusters (Brian direct, "Let's go with the flat
one"). Sagitta take-up 0.6-1.1 m absorbed by graded standoff /
adjuster travel: X ring 0.591 m, Y ring 0.696 m, bubble edge
0.550 m, bubble corners 1.114 m. Curved and segmented facet
concepts not adopted.
2. Facet tolerance class = PRECISION (Brian direct, "Let's go
with precision", over the standard recommendation). Monte
Carlo 200,000 samples/class: gap sigma 0.50 mm, 99.7 pct
1.34 mm, worst case 1.7 mm, tilt 99.7 pct 0.005 deg. Coarse
fails the paper criterion (99.7 pct 13.38 mm); standard passed
(5.14 mm) but was not chosen.
3. Facet material/thickness = carbon composite 10 mm
(DELEGATED: Brian's criterion "whatever makes the lightest
and works with the formulas"; overturnable with one word).
Plate 1.6 t per facet, 32 t for all 20 facets. Sapphire 10 mm
(79.6 t) and titanium 10 mm (88.6 t) rejected on mass. The
32 t is a ruled-material computed value; mount count ruled
at 8 per facet (item 7 below), per-mount mass still
parametric (0.8-8.0 t fleet range open), so the 3,504.3 t
known record total is unchanged.
4. Bus fault clearing-time target = 1 ms (Brian direct,
"Let's go with the one millisecond then"). Fault feed
54.03 MJ/ms on top of stored energy 246.24-311.86 MJ; stored
energy alone sustains a full-power fault 4.56-5.77 ms, feed
dominates past about 5 ms; total fault energy at 1 ms is
300.27-365.89 MJ.
5. Bus dump = as computed (Brian accepted the recommendation,
"Let's go ahead and go with your recommendation"): resistive
dump at rated current, R = 1.851 mOhm, tau = 9.11-11.54 ms,
peak dump power 54.03 GW at bus voltage; 10 kV record held.
Faster dump rejected (peak voltage about ten times the bus).
6. Bus arc containment = sealed segmented containment (Brian
accepted the recommendation, "Go ahead and do with your
recommendation"): each bus section in its own sealed cell,
pressure relief vented outward away from crystals and core,
faulted section isolated, paired with the 1 ms clearing
target. Open arc chutes not adopted.
7. Facet mount count = 8 mounts per facet (Brian direct,
19:41 CST, "Alright let's do eight then"): corners plus edge
midpoints, for grading control under the precision class
(item 2) on the flat graded-adjuster mount (item 1). Mount
mass now bounded: 8 mounts/facet x 20 facets at the
parametric 5-50 kg per mount leaves the 0.8-8.0 t fleet range
still open on per-mount mass; plate mass ruled at 32 t
(item 3); no mount mass added to the 3,504.3 t record.
Correction (2026-12-19 evening): the mount fleet range in
items 3 and 7 originally read 8-160 t, a prose error copied
from the facet tolerance report; corrected to 0.8-8.0 t per
that package's own code table (facet_mass.py: 160 mounts x
5-50 kg = 0.8-8.0 t).
Basis packages EVENT_HORIZON_FACET_TOLERANCE_2026-12-19
(tests 15/15 PASS) and
EVENT_HORIZON_KERR_SUPERRADIANCE_TAILS_BUS_2026-12-19
(tests 23/23 PASS). Rulings package
EVENT_HORIZON_FACET_BUS_RULINGS_2026-12-19 (Drive EVENT
HORIZON, GitHub event-horizon/code/facet_bus_rulings_2026-12-19).
Paper/simulation only; negative-energy source open
(HOLD_SOURCE_OPEN); 10 kV bus record and 54.033 GW ledger
unchanged; manufacturing closed; nothing posted; no video.

**Evening fold-in — Kerr follow-ups / Kerr Hawking EM+grav /
QNM pseudospectrum / fork tuning EM / Kerr Hawking totals /
facet tolerance detail (folded in 2026-12-19 evening on
Brian's order)**
[ESTABLISHED forms; runs NUMERICAL; standard Teukolsky /
Leaver / Hawking physics, WB-001 untouched; solver tooling,
moves no Event Horizon formula/design; paper/simulation
only. Inventory first: WB-6 Kerr superradiance + Kerr tails
already folded (WB-6 block above; the bus portion of that
package is excluded here — bus rulings sit in the facet +
bus block above); facet tolerance headline results already
in the facet + bus rulings block above; the Kerr greybody
EM/grav table is already in item 5 of the five-layer
fold-in above. Only the missing pieces are folded here;
nothing above is duplicated. Q9 phase-fault correction is
not Event Horizon work and is not folded here.]

1. Kerr follow-ups — Kerr overtone excitation EM/grav +
spheroidal eigenvalue table. Tests 22/22 PASS. Package
EVENT_HORIZON_KERR_FOLLOWUPS_2026-12-19.
(a) Kerr overtone excitation factors B_n, n = 1, 2,
a/M = 0, 0.3, 0.6, 0.9, 0.99 — EM s = -1, l = m = 1
(Regge-Wheeler convention, B = B_T D / (4 omega^2), D the
Teukolsky-Starobinsky constant reducing to lambda at
a = 0) and gravitational s = -2, l = m = 2
(Sasaki-Nakamura convention, B = B_T c0 / (16 omega^4)),
by complex-scaled contour norm integral in the variable
Y = sqrt(r^2 + a^2) Delta^(s/2) R (direct A_in extraction
is ill-conditioned for overtones and was not used).
Headlines: EM |B_2| peaks at 0.588 (a/M = 0.9); grav
|B_2| reaches 1.562 (a/M = 0.9) and 1.712 (a/M = 0.99).
Validation at a = 0 against independent Regge-Wheeler
contour values: EM to 3.1e-7, grav to 2.7e-5; accuracy
about 1e-5 typical, about 5e-4 worst case (grav,
a/M = 0.9, n = 2). Extends item 2 of the five-layer
fold-in above (Schwarzschild overtones + Kerr scalar) to
Kerr EM/grav overtones.
(b) Spin-weighted spheroidal eigenvalue table
A_{s,l,m}(a omega_QNM), fundamentals, s = 0, -1, -2,
l = m up to 4 (s = -2 starts at l = 2), spins 0 to 0.99,
55 rows. Basis convergence n_basis 30 vs 40 vs 50:
maximum drift 1.1e-13; Leaver residuals at most 9.6e-14;
frequencies reproduce the higher-modes package for
l = m = 3, 4.
(c) The Kerr greybody EM/grav values in this package are
a re-verification of the table already of record in
item 5 of the five-layer fold-in above (same Gamma_min
values; sign check Gamma < 0 exactly inside
0 < omega < m Omega_H, band-edge Gamma zero to below
1e-10) and are not duplicated here. The corrected scalar
b2 of EVENT_HORIZON_KERR_GREYBODY_B2_CORRECTION_2026-12-19,
b2 = (-2 a m omega - lambda)/(2 q), is the coefficient of
record; the flux machinery reused here does not use it.

2. b2 correction closed. The FLAG in item 2 of the
five-layer fold-in above (prior excitation/greybody Kerr
basis coefficient b2 off by +a^2) has since been rerun
and corrected by package
EVENT_HORIZON_KERR_GREYBODY_B2_CORRECTION_2026-12-19:
a = 0 rows identical; largest shift 0.11% (a/M = 0.9,
omega = 0.05); no sign changes; Gamma < 0 exactly in the
superradiant band still holds; every conclusion stands.
The prior package was not silently overwritten.

3. Kerr Hawking EM/grav dominant mode. Tests 6/6 PASS.
Package EVENT_HORIZON_KERR_HAWKING_EM_GRAV_2026-12-19.
Schwarzschild totals (all l, m), 1/M^2: scalar 7.4380e-5
(reproduces the record 7.4382e-5), EM 1.6819e-5,
grav 1.9184e-6. Kerr dominant corotating mode only:
EM l = m = 1 P = 5.5157e-6 / 4.6682e-5 / 2.5133e-4 /
4.5750e-4 at a/M = 0 / 0.5 / 0.9 / 0.99 (spin growth x83);
grav l = m = 2 P = 3.7867e-7 / 3.0198e-5 / 1.7233e-3 /
1.3387e-2 (x35,353, mode alone), driven by the
m Omega_H occupation shift + superradiance while T_H
falls. Kerr totals were NOT claimed by this package;
the m-resolved totals grid is item 6 below. Hawking
emission is standard physics, NOT a negative-energy
source.

4. QNM pseudospectrum / stability check. Tests 5/5 PASS.
Package EVENT_HORIZON_QNM_PSEUDOSPECTRUM_2026-12-19.
Bounded perturbation study (full resolvent pseudospectrum
contours NOT claimed), Schwarzschild scalar l = 1, 2.
Fundamentals stable: pole shifts linear in epsilon,
sensitivity kappa <= 0.21 worst bump; at epsilon = 0.01
the shift is <= 0.0021 (< 1%) — fundamentals of record
stand at quoted precision. Overtones fragile: at
epsilon = 0.05 peak bump, fitted |A_0| unchanged (0.3175),
|A_1| -34%, |A_2| -60%, fit RMS x7. Caveat now attached
to all overtone amplitudes and excitation factors (item 2
of the five-layer fold-in above and item 1(a) here) and
to any overtone fork use: overtone amplitudes carry
large systematic uncertainty. Overtone poles not
re-tracked (shooting basis limit, stated in the package).

5. TF-002 fork tuning EM extension. Tests 6/6 PASS.
Package EVENT_HORIZON_FORK_TUNING_EM_2026-12-19.
EM s = +/-1, l = m = 1 added to the fork dial (same law
f = Re(omega) x 32,311 / M Hz): 440 Hz selects
M = 18.231 / 19.966 / 22.658 / 28.462 / 34.029 M_sun at
a/M = 0 / 0.3 / 0.6 / 0.9 / 0.99; Q 1.342 -> 7.404.
Ratios: f(EM)/f(WB-4 scalar) 0.8475 -> 0.9392;
f(EM)/f(WB-5 grav) 0.6644 -> 0.5321. Honest limit:
EM-scalar separation (27-47 Hz at 35.48 M_sun) is below
the EM linewidth gamma except near a/M = 0.99 — frequency
alone does not separate EM from scalar; EM-grav
separation always clears gamma. Forks SENSORS ONLY;
no design change.

6. Kerr Hawking totals, m-resolved grid. Tests 7/7 PASS.
Package EVENT_HORIZON_KERR_HAWKING_TOTALS_2026-12-19.
True Kerr totals per family (1/M^2), all (l, m) modes
summed, -l <= m <= l, l <= 4, corrected b2 used,
superradiant signs handled with signed Gamma and the
occupation factor (no absolute values):
a/M = 0.00: scalar 7.4040e-5, EM 1.6838e-5, grav 1.9165e-6
a/M = 0.30: scalar 7.2050e-5, EM 2.7660e-5, grav 7.4698e-6
a/M = 0.50: scalar 6.9731e-5, EM 5.4038e-5, grav 3.4101e-5
a/M = 0.70: scalar 7.1378e-5, EM 1.2243e-4, grav 1.9524e-4
a/M = 0.90: scalar 1.0270e-4, EM 3.7393e-4, grav 2.0421e-3
a/M = 0.99: scalar 1.8609e-4, EM 9.7192e-4, grav 1.6620e-2
Superseded at a/M=0.99 — see CORRECTION_NOTE_2026-12-26: corrected totals scalar 2.24e-4, EM 1.07e-3, grav 1.78e-2 per 1/M²
Spin growth a = 0 -> 0.99: scalar x2.5, EM x58,
grav x8,670. Dominant-mode shares at a/M = 0.99:
grav l = m = 2 77.0%, EM l = m = 1 47.2%,
scalar l = m = 2 39.0%. Validation: a = 0 totals
reproduce the Schwarzschild record within 0.5%
(scalar -0.46%, EM +0.11%, grav -0.10%); convergence
< 1% at a/M = 0.9. Honest limit: the a/M = 0.99
truncation tail is assumed same order, not separately
measured. Supersedes the dominant-mode-only scope of
item 3 for totals. Standard physics, NOT a
negative-energy source; gap unchanged.

7. Facet tolerance simulation detail (the results behind
the rulings in the facet + bus block above; the rulings
themselves are not repeated here). Package
EVENT_HORIZON_FACET_TOLERANCE_2026-12-19, tests 15/15 PASS.
Monte Carlo 200,000 samples per class, seed 20261219,
four independent uniform error sources (mount length /
facet flatness / ring seat runout / thermal mismatch,
+/-mm): coarse 5/3/5/4, standard 2/1/2/1.5,
precision 0.5/0.3/0.5/0.4. Corner gap at the 99.7
percentile, tilt across the 10 m baseline included:
coarse 14.92 mm, standard 5.79 mm, precision 1.49 mm.
Tilt 99.7 percentile: coarse 0.054 deg, standard
0.022 deg (precision 0.005 deg is in the rulings block).
Monte Carlo sigma matches the analytic root-sum-square
within 2% for every class. The full 41x41 gap map over
the facet for the bubble sphere is in the package
RESULTS (gap zero at the tangent centre, 1.114 m at the
corners). Reading of record: adjuster travel, not
machining precision, is the dominant mount requirement —
the geometric take-up (0.6-1.1 m) is orders above every
class's residual gap.

Fold-in record package EVENT_HORIZON_EVENING_FOLDIN_2026-12-19.
Paper/simulation only; negative-energy source open
(HOLD_SOURCE_OPEN); fabrication next, not done;
manufacturing closed; forks sensors only; nothing
posted; no video.

**Ship rulings (2026-12-19 evening, second call, Brian ruled
one at a time 20:08-20:13 CST)**
1. Bus containment segment count = 20 segments, one per
crystal feed (Brian direct, "20"). Per-segment fault event
at the ruled 1 ms clearing target: 66.35-69.63 MJ (ruled
re-run package, N=20 row). The sealed segmented
containment of the facet + bus block above now has its
segment count.
2. Tritium supply, carried as stores (Brian direct, 20:08
CST, "Carry and store it") — SUPERSEDED at 20:09 CST by
item 2A below; kept for the record, 2A governs.
2A. Tritium supply = SHIP BREEDING BLANKET ADOPTED (Brian
direct, 20:09 CST, "Let's make a breeding blanket so I
don't have to carry the tritium"; reversed item 2 after
asking what a breeding blanket is). The blanket breeds
tritium from lithium using the core's neutrons once
running. A startup tritium inventory is still carried to
first ignition. Breeding must reach TBR above 1 to be
self-sustaining; TBR above 1 is a design target, NOT yet
computed or proven — the blanket design study runs
separately and no blanket design numbers are in this
block. The 002 bench blanket stays illustrative/out of
the 002 record; this ruling is ship-side. Burn of record
unchanged: tritium 5.325 kg/day, deuterium 3.556 kg/day
at 34.7 GW fusion.
3. Shielding = LAYERED SHADOW SHIELD, blanket as layer 1
(Brian direct, 20:11 CST, on the industry-standard /
best-practice answer: shadow shield is the
crewed-nuclear-ship standard; full surround is
ground-reactor practice). Layer order: (1) breeding
blanket, (2) hydrogen-rich moderation layer, (3) dense
gamma layer. Crew space inside the shadow; distance does
the rest. Attenuation requirement of record: about 12.89
orders at 100 m. Layer 2/3 sizing follows the blanket
design study; blanket and shield share one neutron
budget, no double-counting.
4. Ship integration = KEPT OPEN (Brian, 20:12 CST, "Keep
it going"). The 46 m bubble engine-only ruling stands
as-is; integration is NOT ruled permanent and no
ship-in-bubble claim is made.
5. GATE_05 = 1.489x KEPT as the record (Brian direct,
20:13 CST, "No, let's keep the 1.489"). 1.489x clears the
1.39 floor; the 1.50 target is closed as not pursued; no
crystal-count or geometry push ordered. No redesign.
Rulings package EVENT_HORIZON_SHIP_RULINGS_2026-12-19
(Drive EVENT HORIZON, GitHub
event-horizon/code/ship_rulings_2026-12-19).
Paper/simulation only; negative-energy source open
(HOLD_SOURCE_OPEN); blanket TBR computed 2026-12-20 by
Monte Carlo neutron transport: TBR_effective = 1.300
+/- 0.045 at 90% Li-6 enrichment, clearing breakeven
1.024 and superseding the 2026-12-19 estimate of 1.07
(full line in the 2026-12-20 fold-in block below); ship
integration open; 10 kV bus record, 54.033 GW ledger and
3,504.3 t known mass unchanged; manufacturing closed;
nothing posted; no video; film held.

**Ship integration package (2026-12-19 evening, Brian order 20:13 CST,
paper only)** — the 16-interface list of Paper Work A re-verified against
the current record, corrected and extended to 20 interfaces. Closed by
arithmetic: cone 57.9 degrees is the FULL cone angle (patch 415.33 m2 per
crystal reproduces the record 415.3 m2; the half-angle reading gives
1,557.5 m2 and fails). Geometry verified: bubble 46 m engine only, ring
clearances 1.57 m (X) / 4.70 m (Y), bubble 2.72% of ship box volume, ship
diagonal 343.08 m NOT enclosed, no ship-in-bubble claim. Bubble centre on
the engine at the three-quarter station supersedes Paper Work A's stern
scenarios (bubble spans 220.08-266.08 m from the bow). Shadow shield
(ruled, blanket = layer 1) covers the crew space on paper: 15 m disc at
20 m standoff throws a 60.77 m shadow at the amidships crew plane
(81.03 m from core; 56.27 m needed); attenuation 13.07 orders there,
12.12 at the bridge (20 mSv/yr target). Thrust: NO plasma-drive thrust
rating is of record and none is stated; load path of record runs stern
bells -> raft -> longerons with CoM on the thrust axis (residual arm
0.05 m). Mass totals kept separate and unchanged: engine 3,504.3 t,
ship 151,696 t; blanket system 3,208.5 t, radiator and shield layers 2/3
parametric/beside-record, in neither total. Five rulings remain Brian's
(R1 bubble centre confirm, R2 crew shield line, R3 radiator area
definition, R4 ship-systems power allocation, R5 ship spin/precession
rate). Integration NOT closed. Source OPEN (HOLD_SOURCE_OPEN).
Package EVENT_HORIZON_SHIP_INTEGRATION_2026-12-19, tests 17/17 PASS
(this package only). Paper/simulation only; manufacturing closed;
nothing posted; no video; film held.

**Integration rulings (2026-12-19 evening, third call, Brian ruled
one at a time 20:17-20:19 CST)** — the five rulings left open by the
ship integration package above, all decided:
R1. Bubble centre = CONFIRMED at the three-quarter station
(Brian direct, 20:17 CST, "Yes please"). Bubble spans
220.08-266.08 m from the bow, centred on the engine;
supersedes the older stern-plane scenarios.
R2. Crew shield line = RULED as laid out (Brian direct,
20:18 CST, "Yes"). Crew stays forward of the shield line;
crew plane 81.03 m from the core; attenuation 13.07 orders
there, 12.12 orders at the bridge (20 mSv/yr target basis).
R3. Radiator area definition = RULED (Brian direct, 20:18
CST, "Yes please"): the record figure 51,060 m2 (10% waste
allowance, emissivity 0.90, 1200 K) is RADIATING area;
panels are two-face, so physical panel area is half the
radiating figure.
R4. Ship-systems power allocation = RULED (Brian direct,
20:19 CST, "Ruled"): explicit ledger lines for ship
systems, including the plasma drive. The ledger lines are
a follow-on paper build under this ruling; a thrust figure
enters the record only once the drive's power line exists —
the thrust gap stays open until then.
R5. Ship spin rate = ZERO (Brian direct, 20:19 CST). The
ship does not spin by design; the engine gyro's 0.50/0.50
RPM spin/precession is the machine's, not the ship's. Gyro
coupling closes as a mount-load item only.
Rulings package EVENT_HORIZON_INTEGRATION_RULINGS_2026-12-19
(Drive EVENT HORIZON -> 01_Core_Rulings, GitHub
event-horizon/code/integration_rulings_2026-12-19).
Paper/simulation only; negative-energy source open
(HOLD_SOURCE_OPEN); integration NOT closed — thrust gap and
the R4 ledger build remain; engine 3,504.3 t and ship
151,696 t totals unchanged; manufacturing closed; nothing
posted; no video; film held.

**Ship power ledger + Path A carve-out ruling (2026-12-19
evening, Brian ruled 20:27 CST)** — the R4 ledger build
(EVENT_HORIZON_SHIP_POWER_LEDGER_2026-12-19) put explicit
ship-systems lines on paper, all labelled ALLOCATIONS with
stated bases, NOT record figures: life support/crew 0.010 GW
(10 kW x 1,000 crew), plasma drive 5.000 GW (design point),
propulsion-adjacent 0.100 GW (2% of drive), controls/
computing 0.005 GW — ship total 5.115 GW = 9.47% of the
54.03375 GW ledger. The record ledger was fully subscribed
by the engine lines (34.700 fusion feed + 19.33375 crystal
feeds), so the ship lines did not close as an addition
(over-subscription 5.115 GW). Brian then RULED (20:27 CST,
"Go ahead and carve out all the ledger taps rulings"):
**Path A carve-out adopted across all the ledger lines;
Path B (separate conversion tap) NOT adopted.** The
5.115 GW ship block is carved out of the engine ledger;
engine lines fall to **48.91875 GW combined**; the ledger
CLOSES at supply = demand = **54.03375 GW**, bus total and
10 kV unchanged, so the bus fault record stands unchanged
(N = 20 segments, 1 ms clear, per-segment event
66.35-69.63 MJ). The ruling does not name which engine line
gives: a proportional split (fusion 31.415 GW / crystals
17.504 GW, 0.8751779 GW per crystal) is carried in the
package as an ALLOCATION CHOICE, not record — the record
split stays 34.700 + 19.33375 GW and no downstream figure
(per-crystal power of record, GATE_05 inputs) is re-derived
until Brian names a split. Derived estimate only, NOT of
record: at the 5.000 GW drive allocation, exhaust of record
(10 keV protons, 1.384e6 m/s, 1.44 N/MW) gives 7,200 N at
eta = 1.00 (4.10 m/s delta-v per day) or 3,600 N at
eta = 0.50; no thrust rating is of record. Ship-side heat
(at most 2.615 GW paper) sits inside the 5.403 GW waste
allowance; radiator 51,061 m2 radiating area = 25,530 m2
two-face panel area (ruling R3). Tests 21/21 PASS for the
ledger package (16 original + 5 carve-out closure tests).
Paper/simulation only; negative-energy source open
(HOLD_SOURCE_OPEN); engine 3,504.3 t and ship 151,696 t
totals unchanged; manufacturing closed; nothing posted;
no video; film held.

**Master fold-ins (2026-12-20, Brian order 17:03 CST: "Do
everything but the negative energy formula")** — three
outstanding package master notes folded in, plus the
blanket TBR line updated by the 2026-12-20 neutron
transport run. Paper/simulation only; negative-energy
source open (HOLD_SOURCE_OPEN) and untouched by this
block; fabrication next, not done; nothing posted.

**Breeding blanket master note (package
EVENT_HORIZON_BREEDING_BLANKET_2026-12-19, tests 23/23
PASS, this package only).** Ruling served: Brian,
2026-12-19 20:09 CST — the Event Horizon ship ADOPTS a
tritium breeding blanket; the carry-as-stores ruling of
20:08 CST is reversed. The 002 bench blanket stays
illustrative/out of the bench record (delegated rulings
stand); this adoption is ship-side. Design point (paper):
PbLi spherical shell, inner radius 5.0 m, thickness
0.8 m; PbLi 2,790.0 t + 15% structure allowance = blanket
system 3,208.5 t; lithium inventory 16.74 t at 90% Li-6
enrichment (Li-6 15,066 kg). TBR as carried by that
package — ESTIMATE ONLY (paper model): local 1.185,
effective approx 1.07 at the design point; plausible band
~0.68-1.34 crosses 1.0. Breeding 5.679 kg/day vs burn
5.325 kg/day; breakeven TBR 1.024 after 1% extraction
loss and decay; net surplus +0.225 kg/day; doubling time
approx 5.8 years. Startup tritium still carried: 479.2 kg
(90 days of full-power burn, stated sizing assumption) —
vs 1,943.6 kg per year under carry-as-stores. Shielding:
blanket and shield share one neutron budget; the
12.89-orders requirement at 100 m stands with no blanket
credit taken; blanket attenuation (~0.56 orders on a
count basis) is unclaimed margin. No neutron counted
twice. Ship mass: record total 151,696 t UNCHANGED.
Beside-total if the blanket is later folded in:
154,904.5 t (+2.12%).

**Blanket TBR update (package
EVENT_HORIZON_NEUTRON_TRANSPORT_TBR_2026-12-20, tests
15/15 PASS, this package only).** A Monte Carlo neutron
transport calculation now exists (analog, continuous
energy, spherical PbLi shell of record, 20,000 histories
per case, cross sections representative of ENDF/B-VIII
magnitudes — not the ENDF library itself; limits in the
package REPORT.md). The TBR line of record is now:
TBR (transport, 2026-12-20): Monte Carlo neutron transport of the PbLi blanket of record gives TBR_effective = 1.300 ± 0.045 at 90% ⁶Li enrichment (local 1.445, coverage 0.90 applied), clearing breakeven 1.024 and superseding the 2026-12-19 paper estimate of 1.07; enrichment sweep 30% → 1.004, 60% → 1.203, 90% → 1.300.
Derived figures that move with it (same loss assumptions
as 2026-12-19): breeding rate 5.679 -> 6.923 kg/day; net
surplus +0.225 -> +1.457 kg/day; startup-load doubling
time ~5.8 yr -> approx 329 days (0.90 yr). At 30%
enrichment the blanket no longer clears breakeven
(1.004 < 1.024); at 60% it clears clearly (1.203). What
does not change: geometry, masses, lithium inventory,
startup inventory (479.2 kg), breakeven TBR (1.024), the
shielding requirement (12.89 orders, no blanket credit),
and the ship record total (151,696 t).

**DT fuel addendum master note (package
EVENT_HORIZON_DT_FUEL_ADDENDUM_2026-12-19, tests 22/22
PASS, this package only).** DT FUEL ADDENDUM (2026-12-19,
rebuilt). The Gemini-era DT fuel addendum (Drive, morning
of 2026-12-19) was recovered from Drive trash (3,874 B,
MD5 2dd1723c…) and reconciled. Its premise — the whole
54.033 GW ledger as fusion power — was superseded by
delegated ruling 1 (34.7 GW = fusion); all its fuel
figures rescale by 0.64220 to the record: T burn
5.325 kg/day, D 3.556 kg/day (1,297.9 kg/yr carried, not
bred), neutron 27.799 GW, alpha 6.901 GW, wall loading at
the 46 m bubble surface 4.18 MW/m2, radius for 1.0 MW/m2
= 47.04 m. Ship blanket balance folded in at the values
then of record: TBR approx 1.07 ESTIMATE (breakeven
1.024), bred 5.679 kg/day, net surplus +0.225 kg/day,
startup inventory 479.2 kg, doubling ~5.8 yr — the TBR
figures in this paragraph are superseded by the
2026-12-20 transport update above; the fuel figures
stand. Tritium decay 5.47%/yr of held inventory; decay
heat ~325 W/kg (~155.8 kW on the startup load). Gemini
002H bus_current_ka 1000x bug re-confirmed never called;
no filed figure used it. Source OPEN, manufacturing
CLOSED, paper only.

**Facet + bus ruled re-run master note (package
EVENT_HORIZON_FACET_BUS_RULED_RERUN_2026-12-19, tests
18/18 PASS, this package only)** — the re-run of the
facet tolerance and bus fault/dump simulations at the
seven facet + bus rulings Brian gave on 2026-12-19
(19:36-19:41 CST). Facet stack at ruled configuration
(precision class, flat facet, 8 mounts at corners + edge
midpoints, least-squares seating plane, 200,000-sample
MC, seed 20261219): piston 99.7 pct 1.09 mm (sigma
0.420 mm), tilt 99.7 pct 0.00421 deg, corner gap 99.7 pct
1.37 mm, worst mount residual after plane fit 0.65 mm at
99.7 pct. Paper criterion PASS. Fleet mass at ruled
values: carbon composite 10 mm plates 32.0 t fleet
(ruled); mounts 0.8-8.0 t fleet at the parametric
5-50 kg per mount (count ruled at 8/facet, unit mass
unruled); facet system 32.8-40.0 t. Record total
3,504.3 t unchanged; beside-record range
3,537.1-3,544.3 t. (The facet basis package prose and
the 2026-12-19 rulings sheet originally stated a mount
fleet range of 8-160 t; the source code table gives
0.8-8.0 t — corrected 2026-12-19 evening; the corrected
range governs.) Bus at ruled values (1 ms clear,
R = 1.851 mOhm, tau 9.11-11.54 ms): feed before clear
54.03 MJ (18.0/14.8% of event), total at clear
300.27-365.89 MJ, dump peak 54.03 GW at exactly 10 kV,
energy to 1% at 20.99-26.58 ms. Sealed segmented
containment: worst-case (N = 1) event 365.89 MJ inside
the stored-window envelope 623.72 MJ; per-segment values
at the later-ruled N = 20 are in the ship rulings block
above (66.35-69.63 MJ per segment). All four ruled-target
checks PASS. Status: paper/simulation only; source OPEN
(HOLD_SOURCE_OPEN); GATE_05 1.489x unchanged; fabrication
next, not done.

---
[EXTRACTION NOTE — seam: the master addendum for Brian's lattice / Plane / quantum-nine system (master lines 1153-1389) stood here, between the Event Horizon fold-in blocks above and Chapter 2 below. It is that system's record, not Event Horizon's, and is omitted from this file.]
---
# CHAPTER 2 — THE EVENT HORIZON ENGINE

Source: event_horizon_engine_math.md; ship audit ASSY EH-001 Rev D.

**EH-1 — the power equation** [DERIVED — Brian's formula]
E = (1/2) m v^2; P = E/Delta t = m v^2/(2 Delta t)
Worked: m = 1.0e6 kg, v = 1.0e5 m/s, Delta t = 86,400 s:
P = 5.79e10 W = 57.9 GW (the great sphere's output).
Ship audit Rev D: sources 67.9 GW vs loads ~58 GW. CLOSES.

**EH-2 — mission energy and storage** [DERIVED]
E_mission = (1/2) m v^2 = 5.0e15 J (5.0 PJ) for the reference burn.
Spin up: P_peak = 3 x 57.9 GW = 173.7 GW for 10 s;
E_pulse = 1.74e12 J. At 500 kJ per capacitor unit: 3,480,000 units.

**EH-3 — waste heat and radiators** [ESTABLISHED]
P = epsilon sigma A T^4, sigma = 5.67e-8 W m^-2 K^-4.
At 1000 K (epsilon ~ 0.9): 5.79 GW needs ~113,500 m^2.
At 1500 K: the rebaselined ship carries 224,000 m^2.

**EH-4 — distribution and busbar current** [DERIVED]
Split: inner Field Generation Ring 60% = 34.7 GW; outer Crystal
Focusing Ring 40% = 23.2 GW; 12 crystals -> 1.93 GW per crystal.
ERRATUM (2026-10-28, audit D2): the worked split above predates the 24-crystal directive. Current record: 24 crystals — 12 inside each gold ring — 0.965 GW per crystal; total crystal power 23.16 GW unchanged. See ASSY EH-001 Rev G sheet.
I = P/V: at V = 100 kV the inner feed carries 347,000 A.
Copper vaporizes; superconducting busbars are mandatory.

**EH-5 — structural loads** [ESTABLISHED]
Centripetal: a = omega^2 r. Inner ring r = 12.5 m: 1 RPM ->
0.138 m/s^2; 10 RPM -> 13.7 m/s^2 (~1.4 g).
Magnetic pressure: P_mag = B^2/(2 mu_0). B = 10 T -> 3.98e7 Pa
(~400 atm) on the coils.

**EH-6 — the gyroscope identity: Movement x Gravity x Turn x
Rotation** [ESTABLISHED identity; Brian's coinage, 2026-10-31]
Spin gives angular momentum L = I omega (Rotation). Gravity pulls
the offset mass: torque tau = M g d (Gravity acting on Movement).
The axis answers by turning: precession Omega = tau/L (Turn).
Combined: I omega Omega = M g d — both sides in joules (N m).
The full ledger: E = (1/2) M v^2 + M g h + (1/2) I omega^2; the
power exchanged between gravity and the turn is P = tau Omega
= M g d Omega. The bare product v g Omega omega is NOT an energy
(units m^2/s^5) — mass and inertia complete it, as in EH-1.
Worked, bench pair of record (Rev E + A2): omega = 37.5 RPM
= 3.927 rad/s; Omega = 28.56 RPM = 2.991 rad/s. Per ring:
I_X omega Omega = 0.44 x 3.927 x 2.991 = 5.17 N m;
I_Y omega Omega = 0.30 x 3.927 x 2.991 = 3.52 N m. The naive sum
8.69 N m OVERSTATES the pair: the rings' momenta are tilted
(delta_0 = 15 deg), the moments add as vectors, and the verified
pair moment is 6.03 N m against the 12 N m gate (A2 dynamics) —
geometry factor 0.694. Rule of record: apply the identity per
body, then add vectors, never scalars. Stored energies at rate:
spin (1/2)(I_X + I_Y) omega^2 = 5.71 J; precession
(1/2) I_p Omega^2 = 3.80 J.
Deep form [ESTABLISHED]: frame dragging, Omega_LT =
2 G J/(c^2 r^3) — a rotating mass turns spacetime itself;
measured by Gravity Probe B.

**EH-7 — relativistic gold: why the rings are yellow**
[ESTABLISHED — relativistic quantum chemistry]
Inner electron speed, Bohr estimate: v/c = Z alpha,
alpha = 1/137.036. Gold Z = 79: v = 0.5765 c (silver Z = 47:
0.343 c). gamma = 1/sqrt(1 - (Z alpha)^2): gold 1.2238,
silver 1.0646. The s orbitals contract toward the nucleus:
Bohr radius factor 1/gamma = 0.817 (minus 18 percent); the full
Dirac calculation (Pyykko and Desclaux 1979; Pyykko 1988) gives
the gold 6s contraction as about 17 percent, with the 5d levels
expanding slightly under the added screening — both motions
close the interband gap. Threshold E = h c / lambda: gold 5d to
6s gap 2.4 eV -> 517 nm, blue absorbed and yellow reflected;
silver 4d to 5s gap 3.7 eV -> 335 nm, ultraviolet absorbed and
every visible color reflected, silvery white. Run the identical
calculation with the relativistic terms switched off and gold
comes out silver colored: the color is a relativistic effect.
Engine tie in: in the realistic rewrite EH-001's gold survives
as an optical surface on aluminium bronze structure, and its
spectrum is this band structure — strong interband absorption
below about 517 nm, high reflectance through the yellow and
red, the band the lattice crystals work in. The gold of the
rings is yellow because its inner electrons move at 0.58 c.
Added 2026-11-03 from an audited explainer (AlexCarten, video
uploaded by Brian); every number above recomputed at entry.

**EH-8 — scoop-to-core feed: the deuterium skim** [DERIVED;
amendment DESIGN]
Separator in the existing scoop-to-nozzle line, downstream of the
blanket only (hard rule: no scoop stream near the W-1 blanket).
Collection: mdot = n m_p v A = 1.254e-3 g/s locally (39.56 kg/yr).
The stream carries deuterium at D/H ~ 1.5e-5 by atom; at 90%
recovery the local skim is D_recovered = 1.0672 g/yr (filed as
1.07 g/yr) against a core need of 2.15 t/yr: fraction of need
= 1.0672 / 2.15e6 = 4.964e-7. The scoop therefore cannot feed the
core locally; it scales only in dense clouds. Tritium: the stream
carries none and none exists in the ISM to catch — tritium comes
from the breeding blanket only, never from the scoop.
Source: EH001_SCOOP_TO_CORE_FEED.md (2026-10-30, checker-clean
numbers file numbers_scoop_feed.json); added 2026-11-03.

**EH-9 — the blanket by Monte Carlo: D-1 / D-1B / D-1C**
[NUMERICAL — OpenMC]
TBR = tritium produced per source neutron, (n,Xt) on Li-6 + Li-7,
OpenMC 0.16.0, ENDF/B-VIII.0, 2.0M histories per case.
Analytic estimate of record 0.99 (= 0.898 x 1.2 x 0.92 = 0.9914):
SUPERSEDED. Comparable pure-PbLi case (0.6 m, coverage 0.898,
90% Li-6): TBR = 1.0584 +/- 0.0008 — clears the 1.05 floor of the
1.05-1.15 design band, marginally. Structure penalty (2 cm
Eurofer97 first wall + 10 vol% in-blanket steel): STRUCT_60
= 0.9394 +/- 0.0006; STRUCT_65 (0.65 m, the structured design
point) = 0.9857 +/- 0.0005 — does NOT clear the floor.
STRUCT_COVREC (structure, 0.65 m, the 3% misc coverage loss
recovered, coverage 0.9257): TBR = 1.0701 +/- 0.0005 — the first
structured case inside the band, RECOMMENDED, not of record:
heterogeneous confirmation still gates any design value.
Coverage is the stronger lever (+0.0844 for the recovered 3%)
against thickness (+0.0640 for 9 extra cm, STRUCT_74 = 1.0497
+/- 0.0006). Sources: D1_OPENMC_RESULTS.md,
D1B_STRUCTURE_RESULTS.md, D1C_BRACKET_RESULTS.md (engine goal
files, 2026-10-31); added 2026-11-03.

Physics boundary (from the source): sections EH-1 to EH-9 are
classical engineering, exact given the assumptions. The warp field
itself is Chapter 1's domain and its verdicts.

---

---
[EXTRACTION NOTE — seam: after EH-9, the formula book continues with the AO heart-formula block, then its lattice, micro-hydro, cassette and plant-formula chapters and a sources-and-licenses list (master lines 1516-1768). None of it is Event Horizon material; all of it is omitted. The file resumes with the warp programme FORMULAS.md.]
---
## I.2 The warp programme FORMULAS.md (Sections A–O)

### Warp programme FORMULAS.md

Source of record: `/home/hatch/workspace/warp_r1r7/warp_program_university_release/FORMULAS.md`

----- BEGIN VERBATIM DOCUMENT -----

# Formula Compendium — Subluminal Positive-Energy Warp Program

**Release v1.0 · 2026-10-16.** Every numbered entry: formula, SI units,
assumptions/conditions, provenance (workstream + report + equation
number), classification: **[established physics | numerical evidence |
working hypothesis]**. Constants: G = 6.67430e-11 m³ kg⁻¹ s⁻²,
c = 299792458 m s⁻¹, ℏ = 1.054571817e-34 J s,
M_J,true = 1.89813e27 kg (RET-011). Sign convention: negative EC scalar
= violation (Warp Factory convention).

---

## A. Background matter shell (TOV + smoothing + lapse)

**F-1 — TOV structure equations** [established physics]
dm/dr = 4πr²ρ₀  [kg m⁻¹];  dP/dr = −G(ρ₀ + P/c²)(m + 4πr³P/c²) / (r²(1 − 2Gm/(c²r)))  [Pa m⁻¹].
ρ₀ = M_TOT/V_shell constant, V_shell = 4π(R2³−R1³)/3 [m³].
Provenance: `code/r2b_lib.py::tov_rk4`; R2_RECALIBRATION.md §1.3.
Integrated inward from R2 with P(R2) = 0 (own fixed-step RK4, dr = 5 mm);
cross-checked vs analytic m(r) = M(r³−R1³)/(R2³−R1³) (rel err 3.6e-5)
and vs scipy solve_ivp RK45 (P rel err 1.3e-5).

**F-2 — Gaussian smoothing** [numerical evidence]
ρ ← gaussian_filter1d(ρ, σ_grid), σ_grid = (smooth_m/√12)/dr, smooth_m =
0.40 m; P smoothed with 0.6×σ_grid, clipped ≥ 0; then m recomputed
conservatively by trapezoidal integration of the smoothed ρ.
Provenance: `build_profiles`; R1_FIX_CAMPAIGN.md §5. The smoothing is
DEC-load-bearing at the shell faces (sharp limit is DEC-violating;
R4 report §2) and its width is an arbitrary prescription — the edge
violations are a property of the prescription, reported not hidden.

**F-3 — Lapse and radial metric function** [established physics]
dΦ/dr = G·(m/(c²r²) + 4πrP/c⁴)/(1 − 2Gm/(c²r))  [m⁻¹];
α(r) = e^Φ(r) (lapse, dimensionless), matched to Schwarzschild at
r_max = 60 m: Φ → ½ln(1 − 2GM_smooth/(c²r_max)).
Λ(r) = −½ln(1 − 2Gm/(c²r)) (dimensionless); γ_rr = e^{2Λ}.
Horizon guard: max 2Gm/(c²r) = 0.332 < 1 everywhere.
[Corrected 2026-11-14 (consolidated audit, E2): printed 0.033 in
error — the gates data (r3_stability/background.json;
r4_formation/checkpoints/junction_reverify.json) give 0.331865.
The guard conclusion is unchanged.]
Provenance: `build_profiles`; R2_RECALIBRATION.md §1.3.

**F-4 — 3+1 line element of the program** [established physics]
ds² = −(α² − βᵢβⁱ)dt² + 2βᵢdxⁱdt + γᵢⱼdxⁱdxʲ  [m²],
with α = e^Φ, γᵢⱼdxⁱdxʲ = e^{2Λ}dr² + r²dΩ², and the shift-only warp
perturbation βⁱ = −S(r)·β_warp/γ_xx·δⁱ_x (contravariant; covariantly
g₀₁ = −S(r)·β_warp). S: 1 deep inside → 0 outside.
Provenance: `build_metric`; R5_CONTROL_REWRITE.md Eq.(1)–(2).

---

## B. Shift profiles (wall shape functions S(r), dimensionless)

All take R in metres. Conditions stated per profile.

**F-5 — smootherstep (the R1-passing profile)** [numerical evidence]
S = 1 for r ≤ R1+RB; S = 0 for r ≥ R2−RB; between, with
t = (r − R1 − RB)/(R2 − R1 − 2RB): S = 1 − (6t⁵ − 15t⁴ + 10t³) (C²).
Program config A2: R1 = 10, R2 = 20, RB = 1.0 m → wall in [11,19] m,
β_warp = 0.02. Provenance: `smootherstep_shift`; R1_FIX_CAMPAIGN.md §3–4.

**F-6 — sigmoid (original E-function baseline)** [numerical evidence]
S = 1 for r < R1+RB; S = 0 for r > R2−RB; between, with
E(r) = (R2−R1)·[1/(r − R2 + RB) + 1/(r − R1 − RB)]: S = 1 − 1/(e^E + 1),
with the E > 50 / E < −50 branches guarded by np.where (correct limits
at the RB = 0 endpoints). C^∞. RB = 1.0 is the retired failing variant
(bulk NEC −4.2e39); RB = 0.0 is the paper-faithful passing variant
(NEC +3.428e39), bit-identical to warpfactorypython's compact_sigmoid.
Provenance: `sigmoid_shift`; R1_FIX_CAMPAIGN.md §6.

**F-7 — sigmoid_gen / tanh_gen (free wall)** [numerical evidence]
S = 1/(1 + e^{(r−rc)/w});  S = ½(1 − tanh((r−rc)/w)). rc, w free (wall
can sit in cavity, shell, or exterior). Width sweep at rc = 15 m,
β = 0.02: w = 1.0–4.0 all PASS; monotonic: sharper wall → worse
violations. Provenance: `sigmoid_gen_shift`, `tanh_gen_shift`;
R1_FIX_CAMPAIGN.md §3.

**F-8 — dip (shift suppression test)** [numerical evidence]
S_dip = S_sigmoid·(1 − d·e^{−((r−rc)/w_d)²/2}), d = 0.8–0.95 default
(rc = shell mid where ρ peaks, w_d = 2 m). d = 0.95 PASSES
(+3.674e39); d = 0.8 FAILS (−2.413e39). Provenance: `dip_shift`;
R1_FIX_CAMPAIGN.md §3.

**F-9 — natario_swirl (divergence-free test)** [numerical evidence]
β = β_warp·∇×(ψ(r)ŷ), ψ Gaussian bump at shell mid, width 4 m:
(b1,b2,b3) = β_warp·f·(z/r, 0, −x/r), f = ψ′/max|ψ′|.
Flat-space ∇·β = 0 exactly; on the curved background the covariant
expansion is small but nonzero (documented, not claimed zero). This is
a swirl field, not a translating bubble — it tests the zero-expansion
property only. Result: still FAILs (−6.086e39, DEC 0.124) — zero
expansion alone does not save the configuration.
Provenance: `natario_swirl_vec`; R1_FIX_CAMPAIGN.md §3.

**F-10 — alcubierre_f (literature control)** [established physics]
f(r_s) = [tanh(σ(r_s + R_b)) − tanh(σ(r_s − R_b))]/[2tanh(σR_b)],
R_b = 10 m, σ = 1 m⁻¹ (Alcubierre 1994). On a flat background the
battery reproduces the literature FAIL (DEC 1.000); on the shell
background it PASSES (+4.157e39) — the background matters.
Provenance: `alcubierre_f`; R1_FIX_CAMPAIGN.md §3.

---

## C. Einstein tensor (fixed 4th-order FD)

**F-11 — _d1 stencils** [numerical evidence]
Interior (rows 2..n−3), 4th-order central:
f′_i = (f_{i−2} − 8f_{i−1} + 8f_{i+1} − f_{i+2})/(12h)  [f-units/m].
Boundaries, 2nd-order one-sided, e.g. row 0:
(−3f_0 + 4f_1 − f_2)/(2h); row 1 central 2nd-order: (f_2 − f_0)/(2h).
(2026-10-15 fix: the interior stencil previously carried the wrong
sign; the discontinuity corrupted second derivatives within 2 cells
of the boundary.) Convergence verified 4th-order on sin/exp
(interior error ratio ≈ 16 on grid doubling — release test (a)).
Provenance: `code/r2b_lib.py::_d1`.

**F-12 — Ricci and Einstein tensor** [established physics]
Γ^ρ_{μν} = ½g^{ρσ}(∂_μg_{νσ} + ∂_νg_{μσ} − ∂_σg_{μν})  [m⁻¹];
R_{μν} = ∂_λΓ^λ_{νμ} − ∂_νΓ^λ_{λμ} + ΓΓ − ΓΓ  [m⁻²]
(2026-10-16 fix: the −∂_νΓ^λ_{λμ} sum includes λ = 0, nonzero via the
lapse gradient — omitting it was the 1.18 M_J bug);
G_{μν} = R_{μν} − ½g_{μν}R;  T_{μν} = c⁴/(8πG)·G_{μν}  [J/m³].
Static metric: ∂_t terms vanish. Validated: max
|Tᵗ_t(FD) − (−ρc²)|/|ρc²| = 3.1e-4 in the bulk (release test (b),
threshold 1e-3); flat Minkowski → arithmetic floor (test (c)).
Provenance: `einstein_T`; R2_RECALIBRATION.md §1.1.

---

## D. Energy-condition battery

**F-13 — Orthonormal Eulerian frame** [established physics]
At each sampled point: n^μ = (1/α, −βⁱ/α) (unit normal), then
Gram–Schmidt on the coordinate basis → frame E^μ_{(a)}, and
T_{(a)(b)} = E^μ_{(a)}E^ν_{(b)}T_{μν}  [J/m³].
Provenance: `orthonormal_frame`; R1_FIX_CAMPAIGN.md §2.

**F-14 — EC scalars** [established physics]
NEC: min over 100 random null directions K of K^aT_{(a)(b)}K^b ≥ 0.
WEC: min over 100 dirs × 10 speeds v ∈ [0, 0.9] of
U^aT_{(a)(b)}U^b ≥ 0, U = γ(1, v·n̂).
SEC: min of U^a(T_{(a)(b)} − ½Tη_{(a)(b)})U^b ≥ 0,
T = −T_{(0)(0)} + ΣT_{(i)(i)}.
DEC: at every sampled point, for all 100×10 observers, the flux
J^a = −T^{(a)}_{(b)}U^b must satisfy J⁰ > 0 and η_{ab}J^aJ^b ≤ 0;
a point is flagged if any observer violates.
PASS criterion: NEC_min > 0 ∧ WEC_min > 0 ∧ SEC_min > 0 ∧
DEC_viol_points = 0. All scalars in J/m³.
Provenance: `sample_ecs`; R1_FIX_CAMPAIGN.md §2.

**F-15 — Uniform sampling protocol** [numerical evidence]
Uniform-random grid cells without replacement in the stated radial
domain (bulk: 12 ≤ r < 18 m; full: 7 ≤ r < 24 m), seeds recorded
(e.g. 20261016). Top-|T| selection is retired: on the same config it
gave PASS (+5.404e39) where uniform gives FAIL (−4.868e39) — violating
points carry moderate |T| (RET-002; release test (d) is the
regression test).
Provenance: R1_RERUN_FIXED.md §2; R1_FIX_CAMPAIGN.md §1.

**F-16 — DE observer optimization** [numerical evidence]
Differential evolution over the continuous observer manifold
(θ, φ, v) at the worst battery points (maxiter 40–60, popsize 15–20),
minimizing each EC scalar and maximizing DEC violation measures.
Confirms the discrete-direction minima are not sampling artifacts.
Provenance: `optimize_observers`; R1_FIX_CAMPAIGN.md §4.

**F-17 — Vacuum noise floor** [numerical evidence]
vacuum_noise = max|T_{μν}| over r > 26 m [J/m³]; measured 1.26e38 at
71³ (mfac = 1.0), scaling down with mfac. EC minima (~1e39–1e40) sit
1–2 orders above it; edge violations (~1e40–1e41) far above.
Provenance: `vacuum_noise`; R1_RERUN_FIXED.md §2.

---

## E. Mass measures (R2)

**F-18 — Eulerian rest-energy integral** [established physics]
ρ_E = T_{μν}n^μn^ν = T_tt/α²  [J/m³] (= orthonormal-frame T_{(0)(0)};
cross-checked vs −Tᵗ_t to 5.3e-16);
M_Euler = (1/c²)∫_{r<24m} ρ_E√det(γ₃) d³x  [kg].
Measured 5.030790e27 kg. This is the matter rest energy, NOT the ADM
mass. Provenance: R2_RECALIBRATION.md §1.2.

**F-19 — Profile ADM mass** [established physics]
M_smooth = m(r_max) from the smoothed TOV profile [kg] = the ADM mass
by construction (exterior is Schwarzschild with this mass).
Measured 4.499635e27 kg = 2.371 true M_J. The billable mass.
Provenance: `build_profiles` diag; R2_RECALIBRATION.md §1.3.

**F-20 — Komar diagnostic** [established physics]
M_K = (1/c²)∫_{r<24m} α(2ρ_E + T)√det(γ₃) d³x  [kg],
T = g^{μν}T_{μν} (full trace); from M_K = 2∫(T_{μν} − ½Tg_{μν})n^μξ^νdV,
ξ = ∂_t = αn, for static asymptotically flat spacetimes.
Measured 4.499630e27 kg; |M_K − M_smooth|/M_smooth = 1.19e-6 —
validates the FD tensor against the independent TOV integration.
Provenance: R2_RECALIBRATION.md §1.4.

**F-21 — Binding energy** [established physics]
M_smooth − M_Euler = −5.31e26 kg vs Newtonian shell estimate
−GM²/(2R_mid c²) = −5.01e26 kg (6% agreement; sign and magnitude
correct). The 11.8% Eulerian/ADM gap is binding energy, not error.
Provenance: R2_RECALIBRATION.md §2.1.

---

## F. Stability / pulsation (R3 — PASS, constitutive; sealed 2026-11-13)

**F-22 — Linearized pulsation system** [established physics]
From δG^μ_ν = 8πδT^μ_ν (G = c = 1), radial (l = 0) Lagrangian
displacement ξ = Δr and Lagrangian pressure perturbation Dp = Δp:
ξ′ = −Dp/(Γ₁p) + D_d·ξ,  D_d = (4πr³p − 2r + 5m)/(r(r − 2m));
Dp′ = A·Dp + (B₀ + ω²B_w)·ξ,
with A, B₀, B_w the background coefficient functions (full sympy
derivation in the package; verified term-by-term vs Shapiro &
Teukolsky (6.7.20)–(6.7.21) by red-team Beta). Solved by shooting and
by Chebyshev spectral collocation. [Eq.7 SL misprint RETRACTED —
RET-016; the first-order system above is what is solved.]
Provenance: `gates/r3_stability/derivation_equations.txt` Eqs.(1)–(6);
pulsation.py.

**F-23 — Free-face boundary conditions** [established physics]
Faces bordering vacuum: Δp = Dp = 0 at r_in and r_out (no r = 0
condition — the shell is hollow). Eigenvalue: lowest ω² (SI s⁻²);
ω² < 0 = growing under e^{iωt}.
Provenance: derivation_equations.txt Eq.(8).

**F-24 — TOV no-go (the recategorization)** [established physics]
No static perfect-fluid shell with two free faces satisfies the TOV
equation with P = 0 at both faces and P > 0 inside — hence no
equilibrium exists for the pulsation analysis to perturb about.
Measured: ω₀² ≈ −7.2e13 s⁻² (Γ₁ = 4/3, 5/3, 2.0 agree to 5–6 s.f.;
red-team Alpha blind reproduction), growth rate γ ≈ 8.5e6 s⁻¹
matching the free-fall rate; the number is the 0.12 µs
disequilibrium-evolution timescale of non-equilibrium initial data.
Provenance: W12_REDTEAM_REPORT.md (Gamma); R3_VERDICT (INCONCLUSIVE).

---

## G. Junction / formation (R4 — NARROWED; reassessed 2026-11-14, see Section N)

**F-25 — Israel junction, exact thick-shell result** [established physics]
For the smoothed geometry: [K_ab] = 0 and S_ab = 0 at both faces —
there is NO junction (Richardson bound |J_tt| ≤ 8.7e-10 m⁻¹ at R1,
|J| ≤ 3.7e-14 m⁻¹ at R2; a genuine jump would diverge as J/ε).
Convention self-test vs Poisson flat/Schwarzschild closed forms:
3e-19. Provenance: `gates/r4_formation/01_junction_reverify.py`;
R4_FORMATION_REWRITE.md §2.

**F-26 — Compactness** [established physics]
C(r) = 2Gm(r)/(c²r) (dimensionless); peak 0.3319 at r = 20.07 m vs
the Le 2026 bound 0.96 (2.9× margin). The sharp-limit inner membrane
(P(R1) = 1.0135e39 Pa → σ = 0, p = +5.0677e39 Pa) is DEC-violating —
the smoothing is DEC-load-bearing.
Provenance: R4_FORMATION_REWRITE.md §2.

**F-27 — Assembly sequence** [numerical evidence]
6-step momentarily-static (K_ij = 0), constraint-satisfying sequence
from dispersed matter (R1 = 1 m, R2 = 100 m) to the final shell at
fixed M = 4.4997e27 kg; all steps PASS the uniform bulk battery.
Shift turn-on: sigmoid FAILs (NEC −4.32e39) — SUPERSEDED (RET-015);
smootherstep PASSES (NEC +4.5452e39, WEC +1.1716e40, SEC +6.2461e39,
DEC 0/2000). Dynamics (3+1 evolution) open.
Provenance: `02_formation_sequence.py`; R4_TURNON_SUPERSEDED.md.

---

## H. Control (R5 — PASS-with-boundary)

**F-28 — Shift ⟺ velocity identity** [established physics]
Matching Alcubierre's g₀₁ = −v_s·f(r_s) term-by-term with our
g₀₁ = −S(r)·β_warp: v_s = β_warp (c = 1), i.e. v = β_warp·c in SI.
The interior (S = 1) coordinate drift per unit lab time is exactly
β_warp. Derived from the metric structure, not assumed.
Provenance: R5_CONTROL_REWRITE.md §1.2, Eq.(3).

**F-29 — Comoving-frame cruise** [established physics]
For constant v_s, x′ = x − v_s t makes the metric exactly static
(∂_{t′}g = 0); each fixed-β_warp snapshot is the comoving-frame
cruise metric. NEC/WEC/SEC are scalar invariants, DEC
frame-covariant → battery verdicts transfer to the lab frame.
Scope: constant-velocity cruise ONLY; ∂_t g transients unmodeled.
Provenance: R5_CONTROL_REWRITE.md §1.3, Eq.(4).

**F-30 — CONTROL-WITH-CONSTRAINTS** [working hypothesis]
Admissible control set A = {δβ_warp : bulk EC battery passes at
β_warp + δβ_warp (NEC>0 ∧ WEC>0 ∧ SEC>0 ∧ DEC_viol = 0, uniform 4000
pts, 100 dirs × 10 speeds, DE-confirmed)}. Measured: A ⊇ [−0.025,
+0.025]; boundary bracketed at β_warp ∈ (0.025, 0.0275) (±0.00125).
Provenance: R5_CONTROL_REWRITE.md §1.5, Eq.(6).

**F-31 — Linearized EC response** [numerical evidence]
E_a(β₀ + δβ) ≈ E_a(β₀) + J_a·δβ_warp, J_a = ΔE_a/Δβ_warp (secant).
Measured over β ∈ [0.02, 0.03] (bulk minima, J/m³ per unit β):
J_NEC = −5.62e41, J_WEC = −1.30e42, J_SEC = −1.30e42; local secant
over [0.025, 0.0275]: J_NEC = −5.45e41. NEC is the binding constraint;
linear zero-crossing from β = 0.025 predicts β_zero ≈ 0.0270, inside
the bracket — self-consistent local diagnostic (not the verdict
mechanism). Provenance: R5_CONTROL_REWRITE.md §1.6, Eq.(7).

**F-32 — Control law (saturation)** [working hypothesis]
β_cmd = min(β_cmd_raw, β*_pass), β*_pass = 0.025 (highest confirmed
passing β_warp). Station-keeping: rigid δβ = 0.01 PASSES.
Provenance: R5_CONTROL_REWRITE.md §1.7, Eq.(8).

**F-33 — Honest transit numbers** [established physics]
t = d/v. At 0.025c: Moon (384,400 km) → 51.3 s; Proxima Centauri
(4.2465 ly) → 169.9 yr.
Provenance: R5_CONTROL_REWRITE.md; final_results.json R5 legs.
[Annotation 2026-11-14 (consolidated audit, E3): F-30–F-33 print
the SEALED profile's R5 figures — bracket (0.025, 0.0275),
β*_pass = 0.025, Moon 51.3 s, Proxima 169.9 yr — retained above
as history. The current figures (2026-11-02 adoption follow-ons;
re-verified in the 2026-11-14 audit) are: boundary bracket
(0.0225, 0.025], β_cmd = min(β_raw, 0.0225), Moon 57.0 s,
Proxima 188.8 yr.]

---

## I. Quantum inequalities (R6 — PASS, classical-proxy scope; sealed 2026-11-13)

Scope (honest): classical T_μν used as the semiclassical proxy source;
⟨T_μν⟩_ren unavailable. Flat-spacetime Ford–Roman QI applied only for
τ₀ ≪ L_c/c.

**F-34 — Ford–Roman QI, Lorentzian sampling** [established physics]
For a massless minimally-coupled scalar in 4D Minkowski, sampling
function f_{τ₀}(t) = (τ₀/π)/(t² + τ₀²), ∫f = 1, f̂(ν) = e^{−τ₀|ν|}:
ρ̂[f_{τ₀}] ≡ ∫dt f_{τ₀}(t)⟨:T₀₀(t,0):⟩ ≥ −3/(32π²τ₀⁴) (natural units);
SI: ≥ −(3/32π²)·ℏ/(c³τ₀⁴)  [J/m³].
Derived from scratch via the Y-operator bound (mode expansion →
G₁ ≥ −C_t → spatial-derivative terms). Provenance:
R6_QUANTUM_REWRITE.md §1, tags (QI-L), (QI-L-SI).

**F-35 — Sampling-function constants** [established physics]
C_Lorentzian = 3/(32π²) = 9.498861e-3 (numerically confirmed).
Two-Lorentzian mixture f_mix = ½f_{τ₀} + ½f_{3τ₀} (rigorous by
linearity): C_mixture = C_L·41/81 ≈ 4.808065e-3. Parabolic-bump
cross-check computed numerically. The sampling choice changes the
bound by an O(1) factor (~2×) — the 68-order margin is insensitive
to it. Provenance: R6_QUANTUM_REWRITE.md §1, tags (QI-M), (21)–(22);
r6_results.json.

**F-36 — Curvature-scale consistency** [numerical evidence]
L_c^{−2} ∼ max|R_{abcd}| from the fixed-code background:
L_c,bulk = 18.69 m (L_c/c = 6.233e-8 s), L_c,edge = 53.33 m.
QI evaluated at τ₀ = 0.1·L_c/c (bulk) and 0.01·L_c/c (edge) —
inside the flat-spacetime validity regime.
Provenance: R6_QUANTUM_REWRITE.md §4, tag (23)–(24).

**F-37 — Measured margins** [numerical evidence]
Bulk: ρ/|bound| = 5.599e68 (Lorentzian; 68.7 orders), 1.106e69
(mixture) → QI satisfied. Edge-layer negatives: ruled out by
4.561e65 (65.7 orders) Lorentzian, 9.010e65 mixture. Worldline scan
(β_w = 0.1, 0.5): violations only below the grid resolution time;
quantum-interest two-pulse optimization computed (s_min = 5.69 /
0.74). Regenerated in this release.
Provenance: final_results.json leg R6_quantum; r6_results.json.

**F-37A — Curved-spacetime sampling correction (Pfenning–Ford)**
[established physics; evaluated 2026-11-13]
In a static spacetime, the QI bound of F-34 acquires the factor
S(τ₀) = 1 + (τ₀²/3)·A(r), with
A(r) = ½ g_tt ∇²g_tt⁻¹ + R/6 evaluated on the background
(Pfenning & Ford, gr-qc/9710055, Eq. 48 short-proper-time
expansion; validated against their Schwarzschild Eq. 145 and
Einstein-universe Eq. 53 limits). Addendum 2026-11-13 (R6 scope
check): the flat control of F-37 reproduces exactly (5.5986e68 =
68.748 orders); with F-37A applied on the shell's own Φ, Λ, R,
margins move by ≤ 0.0013 orders at the record sampling widths
(≤ 0.0018 orders over all evaluated widths — the widest single
entry, the C3 inner-half midpoint, shifts +0.001721; restated
2026-11-14, consolidated audit E1), on
both the sm8comp and C3 profiles — the flat-spacetime restriction
in this section's scope line is RETIRED. Surviving scope:
classical T_μν proxy source (⟨T_μν⟩_ren not computed), single
free massless minimally coupled scalar, static observers; the
floor reaches the shell density only at τ₀* ≈ 4.1–6.7e-26 s.
Provenance: `~/workspace/warp_r6_scope/R6_SCOPE_REPORT.md`
(2026-11-13); R6_SCOPE_NUMBERS.json.

---

## J. Audit criteria (R7 — PASS)

**F-38 — Release audit rule** [working hypothesis]
Gate verdict = PASS only if every evaluated criterion is PASS on
regenerated evidence; expected final tally (as sealed 2026-11-13,
addendum v3; R4 blocker renamed 2026-11-14): R1 PASS (bulk-qualified),
R2 PASS, R3 PASS (constitutive), R4 NARROWED (formation pinch),
R5 PASS-with-boundary, R6 PASS (classical-proxy scope), R7 PASS.
Executable: `tests/audit_release.py`
(exit 0 iff all match). Supersedes W10 audit.py downstream verdicts
(RET-017). Provenance: tests/audit_release.py; PROGRAM.md §8.

---

## K. Elastic-solid constitutive test of the shell (P0 solve)

**P0-1 -- Spherical strain kinematics** [ESTABLISHED theory]
For a spherically symmetric elastic body with areal radius r and
relaxed reference label R: tangential stretch lambda_t = r/R, radial
stretch lambda_r = (dr/sqrt(1 - 2mu/r))/dR, volume ratio
J = lambda_r lambda_t^2, shear ratio eta = lambda_t/lambda_r
(dimensionless); particle density n = n0/J with n0 the uniform
reference density. One-line statement: the strain state of a
spherical elastic shell is the pair (J, eta) over its label map.

**P0-2 -- First law, anisotropic work form** [ESTABLISHED theory]
d(eps V) = -V [p_r u + 2 p_t w], with u = d lambda_r/lambda_r,
w = d lambda_t/lambda_t the logarithmic strain increments, eps the
energy density, V the proper volume [J]. One-line statement: stored
energy changes by radial work once and tangential work twice.

**P0-3 -- Mean-pressure relation** [DERIVED here]
pbar = (p_r + 2 p_t)/3 = n^2 d(ehat)/dn at fixed eta [Pa], where
ehat(n, eta) is the stored energy per particle and eps = n ehat.
One-line statement: the mean pressure is the volumetric derivative
of the stored energy.

**P0-4 -- Anisotropy relation** [DERIVED here]
Delta = p_t - p_r = -(3/2) n eta d(ehat)/d(eta) at fixed n [Pa].
One-line statement: the anisotropy is (minus) the shear derivative
of the stored energy; at positive shear modulus its sign is opposite
to the sign of ln eta. This sign relation is the first law, not a
model choice.

**P0-5 -- Log-strain shear family (Karlovini-Samuelsson type)**
[ASSUMED model choice]
ehat_shear = mu_hat(n) (ln eta)^2/(3n) [J], giving
Delta = -mu_hat(n) ln eta [Pa], with mu_hat the physical shear
modulus. One-line statement: the standard quadratic log-strain
stored energy, adopted to turn P0-4 into a modulus read-off;
changing the family rescales mu_hat(r) but cannot change the sign
relation of P0-4.

**P0-6 -- Strain-path integrability equation** [DERIVED here]
(eps + pbar) J' + (2 Delta J/(3 eta)) eta' = -eps' J [Pa m^-1
throughout, primes d/dr]. One-line statement: differentiating
ehat = eps/n along the equilibrium forces the strain path (J, eta)
to obey this ODE; it is the condition that one stored-energy
function underlies the whole profile.

**P0-7 -- Label-map compatibility equation** [DERIVED here]
J'/J + eta'/eta = (3/r)(1 - eta/sqrt(1 - 2mu(r)/r)) [m^-1].
One-line statement: the strain path must reproduce the areal label
map R = r/(J eta)^(1/3) with proper radial spacing
dR/dr = 1/(lambda_r sqrt(1 - 2mu/r)); it is the condition that the
strained state fits together as one body.

**P0-8 -- Solved strain-path system** [DERIVED here]
J' = [-eps' J - (2 Delta J/3) S]/(eps + p_r),
eta' = eta S - (eta/J) J', with
S = (3/r)(1 - eta/sqrt(1 - 2mu/r)) [m^-1]. Boundary condition: a
traction-free face with zero tangential stress is relaxed,
J = eta = 1 there; closure of the path at the far face is a check,
not an input. One-line statement: P0-6 and P0-7 solved explicitly
for the strain path; note eps + p_r in the denominator is the
radial NEC density.

**P0-9 -- Elastic perturbation of the anisotropy** [DERIVED here]
delta Pi = [q Delta/(Gamma1 p_r)] Dp + mu_hat xi'
- [mu_hat (Dd + 3/r) + Pi'] xi  [Pa], where Dp is the Lagrangian
radial-pressure perturbation, xi the Lagrangian displacement,
q = d ln mu_hat/d ln n, Dd the geometric coefficient of P0-10, and
the Eulerian delta Pi is taken about the equilibrium Pi(r).
One-line statement: under a real elastic law the anisotropy
perturbation is slaved to the shear-strain perturbation, with the
shear modulus multiplying xi' -- the term whose (negative) sign on
the C3 read-off makes the elastic correction anti-restoring.

**P0-10 -- Anisotropic radial pulsation system (Dev-Gleiser form)**
[ESTABLISHED theory; program implementation derived and
sympy-verified in warp_fix/code/f1]
xi' = -Dp/(Gamma1 p_r) + Dd xi;
Dp' = A Dp + (B0 + omega^2 Bw) xi + (2/r) delta Pi
[geometric units], with Dd, A, B0, Bw the program's coefficients
(aniso_pulsation.py) and delta Pi supplied by a constitutive
prescription (P0-9 for elasticity; delta Pi = 0 and the
material-following law are the program's two ad-hoc readings).
One-line statement: the eigenvalue problem every constitutive law
must feed; omega0^2 < 0 is radial instability.

**P0-11 -- Relativistic shear-wave speed** [ESTABLISHED theory]
c_T^2 = mu_hat/(eps + pbar) [dimensionless, c = 1]. One-line
statement: a material state with c_T^2 < 0 is not a local minimum
of the stored energy in shear and is constitutively unstable at
rest, prior to any mode analysis. (Order-unity factors follow the
standard elastic-wave convention; the sign is convention-free.)

**P0-12 -- Holding price of an unstable equilibrium**
[ASSUMED model choice -- program pricing convention, R3 reframe]
P_hold = C_hold gamma0 [W], gamma0 = c sqrt(-omega0^2) [s^-1],
C_hold = 6.33e36 W s. One-line statement: the power scale assigned
to actively maintaining an equilibrium against its fundamental
growth rate; used for all orders-over-core comparisons in the
program.

**P0-13 -- Maxwell-stress equivalent field** [ESTABLISHED theory]
B = sqrt(2 mu0 |sigma|) [T] for a stress sigma [Pa]. One-line
statement: the magnetic field whose Maxwell stress equals a given
stress, the program's yardstick for the electromagnetic candidate.

**P0-14 -- Shell energy-condition scalars** [ESTABLISHED theory]
NEC_r = eps + p_r, NEC_t = eps + p_t, DEC margin = eps - |p_t|
[J/m^3]; all must be >= 0 for the classical energy conditions.
One-line statement: the combinations evaluated on every candidate
equilibrium in the program.

**Evaluated on the C3 shell (this solve; full tables in
P0_SOLVE_REPORT.md Sec. 1-4):** strain path forced by P0-8 has
eta in [1.29, 1.88] over the inner half against Delta > 0, so
P0-5's read-off gives mu_hat < 0 on 99.9% of the inner half
(median -4.6e39 Pa); closure at the outer face fails,
(J, eta) -> (1.60, 0.155) instead of (1, 1); P0-11 gives c_T^2
medians -0.45 (inner) / -0.66 (outer), negative over 83% of the
shell; hence no elastic omega0^2 under P0-10 exists. The two
ad-hoc readings bracket the mode: +3.686e-4 (anchored) and
-8.560e-7 (material-following), re-executed as positive controls.
Provenance: `~/workspace/warp_p0_solve/P0_SOLVE_REPORT.md`
(2026-11-13).

---

## L. Combined machine and EVENT HORIZON material (2026-11-13)

Entered 2026-11-13 at Brian's direction ("check and recheck and add
all formulas that we would need to the master file, before any
videos"). Every evaluated number below was recomputed from source
in the 2026-11-13 verification pass
(`~/workspace/eh_material/work/verify_formulas.py`,
`VERIFY_2026-11-13.json`): C3 arrays re-read (rows
[r, rho, p_r, p_t, Delta, m, 2mu/r], eps = rho c^2), constants from
CODATA, and the P0 / R6 / twin / two-engine JSONs cross-read.
Agreement with the four solve records is digit-for-digit on the
headline values (NEC minima, ADM, pbar statistics) unless a rounding
note says otherwise.

**L-1 -- Stress decomposition identities** [DERIVED; exact]
pbar = (p_r + 2 p_t)/3, Delta = p_t - p_r, and identically
p_r = pbar - (2/3) Delta, p_t = pbar + (1/3) Delta.
One-line statement: any anisotropic stress state splits into a mean
pressure and an anisotropy; the split is algebra, not physics.
Verified on the C3 grid 2026-11-13: max relative deviation
5.4e-16 (machine precision).

**L-2 -- Two-engine balance (the five questions)** [COMPUTED
2026-11-13; rechecked same day]
For the C3 shell plus any added isotropic component, the five
balances are: (i) local sign of pbar(r); (ii) volume means
<pbar> (coordinate r^2 weight, and proper weight
(1 - 2mu/r)^(-1/2)); (iii) local sign of p_t(r); (iv) ADM mass
m(b); (v) NEC minima min(eps + p_r), min(eps + p_t). C3 results:
(i) YES, pbar < 0 from r = 17.455 m, min -1.447e39 Pa at 20.14 m;
(ii) NO, <pbar> = +5.390e38 Pa (coord) / +4.383e38 Pa (proper);
(iii) YES, p_t < 0 from 16.775 m, min -2.488e39 Pa; (iv) NO,
ADM = +2.371 M_J (gravitational binding -4.55e43 J, -10.1%, is the
only negative term); (v) NO, minima +1.348e39 / +1.296e39 J/m^3.
The negativity of this shell is pressure-only.
Provenance: `~/workspace/warp_two_engine/TWO_ENGINE_BALANCE_REPORT.md`.

**L-3 -- Isotropic addition theorem** [DERIVED; exact]
Adding an isotropic component (eps_i, p_i) to any anisotropic
state leaves Delta invariant: Delta_total = Delta_shell. An
isotropic source can shift pbar and eps only; it cannot create,
cancel, or reshape anisotropy. Evaluated at the EH-001 design
point, one real engine's isotropic stress scale is its total
internal pressure, p_add = B^2/(2 mu0) + 2 n k T = 1.027e7 Pa;
two engines: 2.05e7 Pa, against shell stresses of 2.49e39 Pa
(hoop demand) to 5.39e39 Pa (peak hoop stress) -- 32.1 to 32.4
orders short, depending on the comparison stress. A Lambda-like
canceller of <pbar> would need eps = 5.39e38 J/m^3
(8.98e47 x the observed dark-energy density), would leave Delta
untouched, and would add +0.156 M_J (wrong direction).

**L-4 -- EVENT HORIZON constitutive specification** [SPEC --
Brian's build material, coined 2026-11-13]
The material of the combined machine's cage and second engine
must be a body whose stress state satisfies, on the C3 window
[7.007, 22.997] m: (1) p_t(r) reaching -2.49e39 Pa of sustained
hoop tension over the outer half; (2) Delta(r) matching the C3
profile, +/- 3.36e39 Pa, sign-changing at r = 15.0 m --
anisotropy by architecture, since by L-3 no isotropic
constituent sum supplies it; (3) STABILITY OF THE BODY'S OWN
LAW: fundamental pulsation omega0^2 > 0 under the material
(Lagrangian) prescription of Sec. F / P0-10 applied to the
body's own constitutive law -- the pattern must stand because
the material carries it, not because anything outside holds
it. (Corrected 2026-11-13 after the Sec. M solve: this
condition originally demanded the anchored prescription,
following the old controls (+3.686e-4 anchored vs -8.560e-7
material-following, both computed for laws that are not the
body's own). With the composite law of Sec. M the material
reading is the stable one, +8.83e-4 / +9.45e-4, and the
frame-held (anchored) reading is unstable, M-5. A cage or
frame must therefore NOT be relied on to anchor the pattern;
the winding schedule eta_0(r) is part of the material
specification itself.); (4) equilibrium
closure under the anisotropic TOV equation of Sec. A with both
faces free (the test Sec. K's elastic solid fails); (5) all
sound speeds real and subluminal, 0 <= c_s^2 <= c^2 everywhere
(cf. P0-11); (6) passivity: no external holding power (the
active price is P0-12's 1.8e42 W, 31.5 orders over one core,
31.19 over two). Earth-layer build composition (Brian,
2026-11-13): body of carbon-fibre composite, lattice strands of
carbon nanotube fibre components -- realizes the architecture at
bench scale; the fibres stand 28.40 orders below condition (1).
Status: conditions (1)-(6) are a specification; since
2026-11-13 a candidate law meeting them at the constitutive
level exists (Sec. M), at stress scales 28.0-28.5 orders
beyond real materials, with no formation theory (R4 open).
The specification stands; the substance does not yet.

**L-5 -- Crystal resonance tuning** [ESTABLISHED theory; design
point ADOPTED 2026-11-08]
The 24 lattice crystals' delivery is tuned onto the plasma
core's resonances:
f_ce = e B / (2 pi m_e) = 27.99 GHz per tesla;
f_pe = (1/2 pi) sqrt(n e^2 / (eps0 m_e)) = 8980 sqrt(n[cm^-3]) Hz;
f_ci = Z e B / (2 pi m_i) = 7.63 MHz per tesla (deuterium).
At the design point (B = 5 T, n = 1e20 m^-3): f_ce = 140.0 GHz,
f_pe = 89.8 GHz, f_ci = 38 MHz (recomputed 2026-11-13: 139.96,
89.79, 38.13). One-line statement: resonance governs the
ABSORPTION EFFICIENCY of the crystal delivery; all delivered
energy remains positive and the shell's requirements are
untouched. Provenance: engine math addendum, 2026-11-07.

**L-6 -- Crystal delivery split** [DESIGN RECORD]
P_total = 57.9 GW = P_rings 34.7 GW + P_crystals 23.2 GW;
per crystal 23.2/24 = 0.967 GW. (The engine file's 0.965 GW
pairs with its 23.16 GW total; the exact split of 23.2 GW is
0.967 GW -- rounding note from the 2026-11-13 recheck.)
Spin-up: 173.7 GW x 10 s = 1.737 TJ = 3,474,000 capacitors at
500 kJ. Radiators for 5.79 GW waste at eps = 0.90:
A = P / (eps sigma T^4) = 277,000 m^2 (800 K), 113,500 (1000 K),
54,700 (1200 K) -- all recomputed 2026-11-13.

**L-7 -- Fork sensor integration (Amendment S-1)** [DESIGN
RECORD]
tau_fork = Q / (pi f) = 1.45 s at f = 440 Hz, implying
Q = 2004 (spec Q >= 2000; consistent). The TF-002 forks are
sensors in the EH-001 supervisory loop (crystal thermal-lock
setpoint trims, precession phase trims); they carry no power or
throttle role. Rechecked 2026-11-13.

**L-8 -- Plasma state at the design point** [ESTABLISHED]
p_plasma = 2 n k T = 3.20e5 Pa (n = 1e20 m^-3, T = 10 keV,
electrons + ions); p_mag = B^2/(2 mu0) = 9.95e6 Pa at 5 T;
beta = p_plasma / p_mag = 3.2%; Lawson n tau_E = 3.0e20 m^-3 s
at tau_E = 3.0 s. These are the real pressures inside the core
-- seven orders below even one engine's isotropic stress scale
of L-3, and 34 orders below the shell's hoop demand.
Recomputed 2026-11-13 (320,435 Pa; 9,947,184 Pa; 3.22%).

**Verification note (2026-11-13):** the anisotropic-TOV
equilibrium of C3 was recomputed as a residual check by finite
differences on the stored grid: median relative residual 7.6e-7, consistent
with the collocation record (median 1.43e-8, max 1.64e-6;
twin swap median 0.908 -- NOT an equilibrium). R6 margins
re-read: flat 68.748 orders; curved-geometry shifts
<= 0.0013 orders on record widths (F-37A stands). No tally
moved by this section; it collects, it does not re-judge.

---

## M. Fibre-composite constitutive solve (EVENT HORIZON candidate)

Computed 2026-11-13 at Brian's commission; independently
re-verified by Muse the same day (fit reconstructed from the C3
arrays and the P0 path: max relative deviation 1.8e-16;
sound-speed range recomputed exactly). Full record:
`~/workspace/warp_fibre_solve/FIBRE_SOLVE_REPORT.md`,
`FIBRE_NUMBERS.json`. No tally moved; the result is evidence for
Brian's ruling on R3.

**M-1 -- Composite shear law with manufactured natural state**
[DERIVED here; candidate law]
Delta = -mu_hat ln(eta / eta_0(r)) - F(r), with eta_0(r) the
per-element natural (eigenstrain) state set at manufacture by
the hoop-fibre winding schedule, F(r) >= 0 the tension-only
fibre contribution, mu_hat > 0 the matrix shear modulus.
One-line statement: the anisotropy is carried jointly by matrix
shear about a built-in natural state and by fibres that pull
and cannot push. Contrast Sec. K: the plain elastic law is the
special case eta_0 = 1, F = 0, and it fails.

**M-2 -- Evaluated fit on C3** [COMPUTED 2026-11-13]
Canonical mu_hat = 1.0e39 Pa: eta_0(r) in [0.1552, 51.29],
eta_0(a) = 1 exactly, eta_0(b) = 0.1552, smooth; F(r) in
[0, 3.364e39] Pa, F >= 0 everywhere; shear stored energy
0.28 x eps_peak. The sound-speed ceiling caps constant mu_hat
at min(eps + pbar) = 1.348e39 Pa. Fit exact by construction and
verified as such; admissibility (smoothness, positivity,
finiteness, fibre sign) is the content, not the algebra.

**M-3 -- Closure under eigenstrain** [DERIVED here]
The Sec. K closure failure ((J, eta)(b) = (1.60, 0.155) !=
(1, 1)) presupposes one global natural state. For a body whose
natural state is per-element, the replacement conditions are:
a smooth, positive, finite natural-state field; vanishing
total stress at both faces (met identically by the C3
profile); finite face natural states. The M-2 fit meets all
three. Residual stress in such a body is intrinsic; there is
no stress-free configuration to return to, and none is needed.

**M-4 -- Sound speeds of the composite** [COMPUTED 2026-11-13]
c_T^2 = mu_hat / (eps + pbar) (P0-11) in [0.0591, 0.742] over
100% of the shell at the canonical mu_hat -- real and
subluminal everywhere, the condition the elastic candidate
failed over 83% of the shell.

**M-5 -- Pulsation of the composite** [COMPUTED 2026-11-13]
Fundamental omega0^2 (geometrized) by shooting and collocation
on the record machinery (controls reproduced bit-for-bit:
anchored +3.6859225e-4, material-following -8.5604779e-7):
MATERIAL reading (eta_0 carried by the elements): +8.83e-4
(shooting, resolution-stable, nodeless) and +9.45e-4
(collocation, N = 128/192 converged) -- POSITIVE, and positive
across the admissible mu_hat window (+3.3e-4 at 3e38 Pa to
+1.00e-3 at the ceiling by collocation). FRAME reading (eta_0
held spatially by an external cage): NEGATIVE by both methods
(shooting lowest root -3.12e-3; collocation -1.81e-2,
N = 128/192/256 converged); holding price of the frame mode
1.06e44 to 2.55e44 W. A shooting sign change at mu_hat = cap
is classified a functional pole (eigenfunction amplitude
~1e41, no collocation counterpart at any resolution) and is
recorded openly in FIBRE_NUMBERS.json. One-line statement:
with this law the stability lives in the material reading --
the reverse of the prescription split that locked R3.

**M-6 -- Earth-layer variant** [COMPUTED 2026-11-13; FAILS]
The same formulas with Brian's Earth build composition at real
values (fibre term capped at 1e11 Pa, mu_hat at 1e11-1e12 Pa):
fibre supplies 3.0e-29 of the Delta demand (28.53 orders short
of the peak; 28.40 orders short of the hoop-tension figure of
record); the shear law then demands max |ln eta_0| = 3.364e28,
a natural state of e^{±3.36e28}, not a material state; its
pulsation degenerates onto the unstable material-following
control (-8.5604778e-7). The Earth layer realizes the
architecture only (data sheet Sec. 7 stands as written).

**Standing caveats (printed, not hidden):** the candidate's
scales (mu_hat ~ 1e39 Pa, F_max 3.36e39 Pa) stand 28.0-28.5
orders beyond real material scales; the eigenstrain move buys
no magnitude relief; no formation theory for eta_0(r) is
offered (R4 untouched); the bulk side is inherited from P0
unchanged. What M-1 to M-5 establish is constitutive: a written
law exists whose C3 equilibrium fits, closes, keeps sound
speeds physical, and is stable in the material reading.

---

## N. R4 under the fibre-composite law (Section M reassessment)

Drafted 2026-11-13 at Brian's commission ("fix R4 ... as tight a
formula as you can for the R4"). Computed with open-source tools
only (python3 / numpy / scipy). Full record:
`~/workspace/warp_r4_fix/R4_FIX_REPORT.md`, `R4_FIX_NUMBERS.json`.
No tally moved; this section is evidence for Brian's ruling on R4.

**N-1 -- What R4's blocker actually was** [COMPUTED 2026-11-13,
reproduction]
The 2026-11-06 blocker's numbers are Dev-Gleiser fundamentals at
Gamma1 = 5/3 of two equilibria that are NOT C3, under two
prescriptions that are NOT the Section M law: sin_shape under
DPZero (Eulerian delta-Pi = 0), omega_0^2 = -2.47055e-4 /m^2
(shooting; collocation N=128 -2.63272e-4), and bowers_liang under
its own constitutive prescription DBowersLiang(lambda = 5.25743),
omega_0^2 = -4.5818e-5 /m^2 (facefit shooting). Both reproduced
exactly in this reassessment, as were the evolution holds that
confirmed them dynamically (max|U| breach at tau = 150.0 m,
sin N=160; tau = 350.0 m, BL N=320). The C3 material-following
value -8.560e-7 /m^2 (DLagZero, Gamma1 = 4/3) is not an ancestor
of either number. R4's instability verdict was a verdict on the
candidate set {sin_shape, bowers_liang} under their own laws; C3
under its own (Section M) law was never tested. That is the gap
this section closes.

**N-2 -- Stability criterion under M-1, closed form**
[DERIVED here]
For an anisotropic equilibrium (eps, p_r, Pi = p_t - p_r, mu) the
fundamental radial mode is stable iff omega_0^2 > 0 in the
Dev-Gleiser problem with the composite law's material reading
(eta_0 carried by each element, Delta eta_0 = 0):
    delta-Pi = mu_hat xi' - [mu_hat (D_d + 3/r) + Pi'] xi
               - (E_f/r) w(r) xi,
    D_d = (4 pi r^3 p_r - 2r + 5 mu) / (r (r - 2 mu)),
with the standard traction-free boundary conditions
Delta p_r = 0 at both faces. The mu_hat xi' term is the restoring
channel the failed candidates lack: frozen/material readings set
its coefficient to zero, Bowers-Liang replaces it with a state
function, and the plain elastic law of Sec. K cannot fit the
equilibrium at all. A necessary causality condition on the same
law is mu_hat <= min(eps + pbar) over the shell (N-4).

**N-3 -- Evaluated stability of C3 under M-1** [COMPUTED
2026-11-13]
Canonical composite (mu_hat = 1e39 Pa, E_f = mu_hat, canonical
allocation): Gamma1 = 5/3 (the R4 evolution frame's matter
model): omega_0^2 = +1.20925e-3 /m^2 (shooting, two windows
agreeing to 1e-11 relative), +1.29341e-3 /m^2 (Chebyshev
collocation, N = 192); eigenfunction nodeless (0 nodes) -- it is
the fundamental, and it is positive. E_f = 0 bracket:
+1.02286e-3 (shooting), +1.11600e-3 (collocation). Gamma1 = 4/3
(the fibre solve's convention): +8.83013e-4 (shooting),
+9.45384e-4 (collocation N=128) -- the Section M values,
reproduced. Controls on the same machinery in the same run:
DPZero +3.6859225e-4 and DLagZero -8.5604779e-7 at Gamma1 = 4/3,
bit-identical to the record. Under its own law, the C3
equilibrium's fundamental is stable at both adiabatic indices;
the sign does not depend on the bracket, the method, or the
resolution.

**N-4 -- Formation: the path condition** [DERIVED here]
A quasi-static formation path is a continuous one-parameter
family of equilibria (eps_s, p_{r,s}, Pi_s, mu_s), s in (0, 1],
ending at C3, together with a material schedule
(mu_hat(s), eta_0^{(s)}(r), F^{(s)}(r) >= 0) of the M-1 form at
every stage, such that at every stage: (i) closure,
p_{r,s}(a) = p_{r,s}(b) = 0 with the anisotropic TOV residual at
integration accuracy; (ii) NEC, eps_s + p_{r,s} >= 0 and
eps_s + p_{t,s} >= 0; (iii) fit admissibility -- the P0-8 strain
path exists with J, eta > 0 and eta_0^{(s)} is smooth, positive,
finite with F^{(s)} >= 0; (iv) causality of the law itself,
c_T^2 = mu_hat(s) / (eps_s + pbar_s) in [0, 1] everywhere;
(v) stability, omega_0^2(s) > 0 under the stage's own M-1
material reading (N-2). Failure of any one condition at any
stage is a pinch; the path is verified only if all five hold at
every stage.

**N-5 -- Evaluated formation path** [COMPUTED 2026-11-14]
Family: eps_s = s eps_C3, mu_s = s mu_C3 on the fixed graded10
support [a, b] = [7.0072, 22.9965] m, sign-change law with
alpha(s) re-rooted for closure at every stage (alpha(1) =
0.250323, reproducing the stored C3 row to 9.3e-8 relative;
alpha falls monotonically to 0.00217 at s = 0.02; the s = 0.78
stage alpha = 0.14865 was recovered by the fast builder after
scan_law missed it). Three material schedules mu_hat(s) were
marched against the N-4 battery; fundamentals by the refined
shooter, arbitrated by facefit-ca.
- Path A, mu_hat = 1e39 Pa fixed: FAILS TWICE. Causality
pinches exactly: min(eps_s + pbar_s) sits at r = a and scales
with s, so c_T^2_max(s) = 0.742052/s and condition (iv) fails
for every s < s* = 0.742052. Independently, condition (v)
fails on 0.65 <= s <= 0.90 at mu_hat = 1e39 Pa (omega_0^2 from
-3.69e-2 /m^2 at s = 0.65 recovering monotonically to -5.7e-5
at s = 0.90; positive again at s = 0.925, +1.12e-3; edge
bracket (0.90, 0.925), with a spectrum reorganization noted
at s = 0.90625-0.9125, where both face functionals read the
lowest root at +1.35e-2).
- Path B, mu_hat = s x 1e39 Pa (co-grown): condition (iv)
holds identically (c_T^2_max = 0.7421 at every stage), but
condition (v) fails below its edge: stable at s = 0.85
(+2.51e-4), unstable at s = 0.84375 (-5.53e-4) and at every
refined stage below (s = 0.80: -5.03e-3; 0.65: -2.38e-2;
0.50: -3.07e-2; 0.30: -3.35e-2). Edge s_B* = 0.848 +- 0.003.
(Positive small-s readings in the first march on this path
were second roots inside a narrow scan window, corrected by
the refined evaluations.)
- (s, mu_hat) map: at fixed s in [0.65, 0.80] every causal
mu_hat <= min(mu_hat_C3, 1.348e39 s Pa) is unstable -- at
s = 0.65 even the causal cap mu_hat = 0.876e39 Pa gives
-3.69e-2 -- and omega_0^2 decreases as mu_hat grows at fixed
s there. A stable corridor exists at lower mu_hat, in a
resonance window that migrates and widens with s.
- Path C, explicit schedule through the corridor: VERIFIED
on s in [0.45, 1] at 13 stations, all five N-4 conditions at
every station. (s, mu_hat/1e39 Pa, omega_0^2 /m^2):
(0.45, 0.18, +6.65e-3), (0.50, 0.21, +6.78e-4),
(0.55, 0.22, +6.08e-4), (0.60, 0.35, +8.78e-3),
(0.65, 0.375, +7.89e-4), (0.70, 0.50, +1.027e-2),
(0.75, 0.50, +8.16e-4), (0.80, 0.50, +7.42e-4),
(0.85, 0.50, +6.82e-4), (0.875, 0.62, +7.68e-4),
(0.90, 0.90, +1.037e-3), (0.95, 1.00, +9.99e-4),
(1.00, 1.00, +8.83e-4). Worst margins on the verified
segment: stability min omega_0^2 = +6.08e-4 /m^2 at s = 0.55
(facefit-ca +6.082e-4, agreement to nine figures; keystone
(0.70, 0.50): facefit-ca +1.026972e-2 vs shooter
+1.026966e-2); NEC min = +6.06e38 J/m^3 at s = 0.45;
c_T^2 in [0.0276, 0.7811] (headroom 0.219, at s = 0.95);
closure |p_r(b)| <= 2.4e32 Pa, <= 1e-7 of the stage pressure
scale; eta_0 in [0.155, 100.6], F in [0, 3.364e39] Pa, strain
path J, eta > 0 at every station.
- THE PINCH: the corridor closes at s* in (0.40, 0.45). At
s = 0.40 the best-tuned mu_hat (0.14e39 Pa) gives omega_0^2 =
-1.6e-5 /m^2, a near graze, and at every sampled admissible
mu_hat for s <= 0.40 the fundamental is negative (best-tuned
values: -3.1e-3 at s = 0.35, -3.6e-3 at 0.30, -7.0e-3 at
0.25, -8.4e-3 at 0.20, -1.0e-2 at 0.15; ladders of 4-7 mu_hat
values per station along the corridor trend). Conditions
(i)-(iv) pass at the sub-floor stations sampled (batteries in
the s = 0.40-0.55 rows: NEC, fit admissibility and c_T^2 all
pass): condition (v), stability alone, is the pinch. In this
family a quasistatic formation path from the benign end does
not exist; the obstruction is located exactly at s* in
(0.40, 0.45), and the path above the pinch is verified
end-to-end. Collocation is unreliable on the stiff
intermediate backgrounds (it misses the negative mode at
s = 0.80 on both schedules, and its Path A s = 0.80 value
flips from -2.78e-3 at N = 128 to +1.49e-3 at N = 192);
facefit-ca arbitrates and agrees with the refined shooter
wherever both resolve the mode.

**N-6 -- Junction conditions along the path** [DERIVED here]
At every stage, at both faces: p_r = 0 (traction-free), the
interior at r < a is vacuum with mu(a) = 0, and the Darmois
conditions hold with no surface layer ([K_ab] = 0, S_ab = 0;
the static content of F-25, unchanged). In the evolution
machinery's discrete form the face value of Delta is the exact
control-volume average of the equilibrium Delta over the face
half-cell plus the M-1 law's live response (the frozen closure's
D_ends construction made live); at the built C3 state this
reproduces the target Delta to 1.2e-16 relative and the frozen
closure's node-0 residual (-1.225e-3 /m, N=160) to all digits.
Nothing crosses either face during formation: the faces are
material and traction-free at every stage, the Misner-Sharp
mass flux through a face is proportional to p_r at the face and
vanishes, and ADM(s) grows from 0 to 4.4997e27 kg by the bulk
growth the amplitude parameter s represents, not by influx.
The driven, dynamical arrival problem (criterion (a)'s second
half) is not exercised by a quasi-static path and remains open,
exactly as the 2026-11-06 build left it.

**N-7 -- Evolution-frame status** [COMPUTED 2026-11-13]
Inside the R4 evolution frame (Misner-Sharp, Gamma = 5/3,
face_zero boundary closure) with the M-1 law substituted as a
live closure on C3: the interior dynamics is stable (faces
pinned as a boundary control: 3000 steps, max|U| <= 5.7e-3,
max displacement 0.015 m; the frozen-Delta reading of the same
target is likewise calm, max|U| <= 8.3e-3). The free-face
persistence hold cannot be completed on this scheme for this
closure class: the face node's Delta self-response through the
half-cell strain is anti-restoring at the tension-sector face
with measured probe stiffness +0.96 /m per metre (outer face;
the compression-sector inner face is restoring, -0.52), a
grid mode with no continuum counterpart -- the Dev-Gleiser
spectrum of the same law is positive at every resolved mode
and grows like c_T^2 k^2. The scheme is therefore not a
convergent discretization of the composite law's boundary
dynamics, while its interior, and both static methods at both
Gamma1, are unambiguous. This is a limitation of the evolution
scheme for stretch-slaved closures at hard faces (its validated
closures, frozen and Bowers-Liang, have bounded face response);
it is not an instability of the equilibrium.

**N-8 -- Holding price under M-1** [DERIVED here]
P_hold = C_hold * gamma_0 (P0-12) with gamma_0 = c sqrt(-omega_0^2)
prices holding an UNSTABLE fundamental. Under M-1 the C3
fundamental is positive (N-3), so gamma_0 = 0 and the
constitutive holding price is zero: no active stabilization is
required by the fundamental mode, at either Gamma1. (The frame
reading's price, 1.1e44-2.6e44 W from the fibre solve, prices
holding eta_0 as a spatial field against the material's own
response; Sec. L-4 as corrected 2026-11-13 does not require
that reading. The 6.3e41 W figure of the 2026-11-06 build
priced the sin_shape/BL instability of N-1 and does not apply
to C3 under M-1.)

**N-9 -- Verdict split** [evidence for Brian's ruling]
(a) R4's stability blocker FALLS. The blocker of record
belonged to two equilibria that are not C3, under
prescriptions that are not the M-1 law (N-1). C3 under its
own M-1 law is stable at the fundamental at both Gamma1
(N-3: +8.83e-4 /m^2 shooting, +9.45e-4 collocation at 4/3;
+1.209e-3 / +1.293e-3 at the R4 frame's 5/3; eigenfunction
nodeless), corroborated by the evolution scheme's interior
dynamics (N-7), and the constitutive holding price is zero
(N-8).
(b) A formation path at the constitutive level exists only
above a pinch. In the amplitude family tested, the
quasistatic path from the benign end pinches at s* in
(0.40, 0.45) on condition (v) alone (N-5); above the pinch a
13-station path is verified end-to-end to C3, worst margin
+6.08e-4 /m^2. Formation in this family is therefore NOT
demonstrated. Other families (non-amplitude profile shapes,
a dynamical crossing of the unstable band) are untested, not
excluded.
Recommendation the evidence supports: (a) yes, (b) no -- R4
stays NARROWED, with its blocker renamed from "the
equilibria's radial instability at the fundamental mode" to
the formation pinch of N-5: intermediate amplitude-family
stages at s in (0.40, 0.45) are fundamental-unstable under
their own M-1 law at every sampled admissible mu_hat
(best-tuned margin -1.6e-5 /m^2 at s = 0.40). No tally move
is claimed in this section; the tally moves only on Brian's
seal. Standing magnitude caveat: all stresses are at the
1e39 Pa scale (mu_hat up to 1e39 Pa, Delta to 3.36e39 Pa);
no manufacturing route to such a material is known or
claimed, and nothing in this section changes that.

*End of compendium. Retired formulas (the 1.18 M_J floor derivation,
the thin-shell surface-layer formulas, the printed Eq.7 SL form, the
0.046c/0.069c boundaries) are documented in RETRACTIONS.md, not here.*

## O. NEC / quantum-inequality diagnostics toolkit (2026-11-20)

The diagnostic routines of `master_nec_qi_diagnostics.py` (implemented
2026-11-20 against Brian's pytest suite, 6/6 passing). Signature
(-, +, +, +), c = 1 in the relativistic routines. These are measurement
tools for the programme's central question — where, if anywhere, the
null energy condition fails, and what the quantum inequalities permit —
they move no verdict by themselves.

**O-1 Null residual (gate).** For a candidate null vector k,

    R(k) = g_{μν} k^μ k^ν,      valid null iff |R(k)| ≤ null_tol.

A NEC contraction is only reported as a NEC statement when the vector
passes this gate; a non-null vector is flagged, never believed.

**O-2 NEC contraction, 1+1D.**

    NEC(k) = T_00 (k^t)² + 2 T_0x k^t k^x + T_xx (k^x)²,
    violated iff NEC(k) < 0.

**O-3 NEC contraction, 3+1D spherical (t, r, θ sector).**

    NEC(k) = T_00 (k^t)² + 2 T_0r k^t k^r + T_rr (k^r)² + T_θθ (k^θ)²,
    residual likewise with g in place of T.

**O-4 Boosted observer energy density, 1+1D.** With observer
four-velocity u^μ = γ(1, v), u_μ = γ(−1, v), γ = 1/√(1 − v²):

    ρ_obs = T^{μν} u_μ u_ν = γ² (T^00 − 2 v T^0x + v² T^xx).

Checks: a null-like tensor (A, −A, A) returns the blueshift
A (1 + v)/(1 − v); at v = 0 the density reduces to T^00. |v| ≥ 1
raises.

**O-5 Worldline smear.** Along x = v t, proper time τ with
t = γτ, x = γvτ, Lorentzian sampling kernel of width τ_w,

    ⟨f⟩_wl = ∫ f(γτ, γvτ) K(τ) dτ / ∫ K(τ) dτ,
    K(τ) = 1 / (1 + (τ/τ_w)²),   τ ∈ [−τ_max, τ_max],

self-normalised (constants preserved exactly).

**O-6 Worldtube smear.** As O-5 with the field first averaged over a
spatial aperture ξ ∈ [−L_x/2, L_x/2] about the worldline point at each
τ. Converges to O-5 as L_x → 0 (verified at L_x = 0.02 against the
worldline to < 10⁻³ on the programme's test field).

**O-7 Spherical shell smear, 3+1D.** Average over
r ∈ [r_shell − L_r/2, r_shell + L_r/2] with weight 1 (linear measure)
or r² (volume measure), times the O-5 proper-time kernel;
self-normalised, so a constant field returns the constant under both
measures.

**O-8 SI quantum-inequality floor.**

    |ρ| floor magnitude = ħ / (c³ t_s⁴)

(energy density in J/m³, dimensionally Pa). Scaling is exactly
t_s^(−4): the floor at 1 ps stands 10⁴⁸ above the floor at 1 s. This
is the Ford–Roman class bound the R6 gate prices; it is a floor on
sustained negative density, not a source of it.

**O-9 Kernel-smeared series average.** Gaussian
K = exp(−t²/2τ²) or Lorentzian K = 1/(1 + (t/τ)²), each normalised by
its own integral over the supplied grid, so constants are preserved.

**O-10 Interface reconstruction.** Right-edge values q_{i+1/2} by
minmod and van Leer TVD limiters, Jiang–Shu WENO-5 and WENO-Z
(optimal weights 0.1 / 0.6 / 0.3; candidates
(2u_{i−2} − 7u_{i−1} + 11u_i)/6, (−u_{i−1} + 5u_i + 2u_{i+1})/6,
(2u_i + 5u_{i+1} − u_{i+2})/6). All four are exact on linear fields,
edges included (ghost cells by linear extrapolation).

**O-11 Modified wavenumber.** For centred first derivatives,
k̃/k = sin θ / θ (second order) and (8 sin θ − sin 2θ)/(6θ)
(fourth order), θ = k Δx; the fourth-order phase error is the smaller
at small θ (at θ = 0.1: ≈ 3×10⁻⁶ against ≈ 1.7×10⁻³).

----- END VERBATIM DOCUMENT -----
# PART II — THE EXISTING MASTER FILE

The master file of 2026-11-20 with its addenda, in full, followed by the standalone Addendum A1 document and the two hunt reports the addenda rest on.

## II.1 The Master File — ship, engines, formulas

### MASTER_FILE_ship_engines_formulas.md

Source of record: `/home/hatch/workspace/your_files/MASTER_FILE_ship_engines_formulas.md`

----- BEGIN VERBATIM DOCUMENT -----

# THE MASTER FILE
## Deep Space Event Horizon and the EH-001 Event Horizon Engine
### Ship, engines, formulas, and programme state — everything of record in one document

**Compiled:** 2026-11-20 · **Design authority:** Brian Durgin · **Status:** current as of compilation

**How to read this file.** Figures are labelled the way the record labels
them: **of record** (Brian's design decisions and the verified numbers),
**estimate** (engineering estimates on a stated basis), and **open** (the
questions the programme itself leaves unanswered, stated plainly). Nothing
in this file moves a physics verdict. The warp programme's gate tally
stands at **7 PASS (R1–R7) · 0 NARROWED · 0 FAIL**, sealed on the evidence,
and the one great need — a negative energy density at the shell's scale —
remains **open**. No monetary figures appear anywhere in this file, by
standing order.

---

# PART I — THE SHIP: DEEP SPACE EVENT HORIZON, REV 5

**Class:** Super dreadnought, built around the combined two-engine machine
(EVENT HORIZON). Rev 5 (2026-11-14) is Rev 4 with the compliance audit's
two fixes closed — a delta, not a redesign. Source of record:
`Deep_Space_Event_Horizon_Rev5_design_note.md` and `REV5_SIZING.json`.

## 1.1 Headline figures

| Quantity | Rev 5 |
|---|---|
| Length overall (LOA) | 324.1 m |
| Maximum beam (hull) | 94.5 m |
| Maximum depth | 61.1 m |
| Fineness (LOA / depth) | 5.30 |
| Displacement | **152,135 t** |
| Longitudinal CoM offset | −0.01 m (tolerance ±6.48 m) |
| Vertical CoM offset | −0.05 m (tolerance ±1.0 m) |
| Radiator fit | **54,718 m² — full fit at 1200 K** |
| Deployed radiator span | 166.2 m |
| Model | 1,319 parts · 93,608 triangles · STL md5 `7168e76e3eef8a74c58331733f7ed663` |

## 1.2 Layout of record

- **Bow:** twin tuning forks and the hood scoop funnels, and nothing else.
- **Amidships (middle):** bridge, crew decks, troop decks, flight bay, TWO
  medical bays, armory by the troop staging, magazine below deck by the
  armory.
- **The machine:** the EVENT HORIZON engine at the three-quarter point
  (centre at 74.6% of LOA), inside the engineering drum aft.
- **Stern:** the plasma engines, rearmost, behind the drum.
- **Crew and complement:** crew 32; 2,000 troops; life support for 2,030
  souls (528 scrubber units fitted against 508 required; 1,582 m³ water).
  Flight bay launches 1,000 troops per wave.
- **Armament of record:** dorsal nuclear turret battery — 3 turrets, 6
  barrels, magazine below deck by the armory, its dorsal mass countered
  ventrally; railgun 1; VLS 12 cells; point-defence turrets 5. No yield or
  performance figures are of record, and none are stated.

## 1.3 Propulsion — the split that governs the ship

- The **stern plasma engines move the ship**. All thrust and all delta-v
  belong to the plasma drive alone.
- The **EVENT HORIZON ring engine makes the bubble only** — no thrust.
  Inside the bubble the ship rides; the plasma drive throttles to trim.
- The power ledgers are separate and stay separate: core 57.9 GW → rings
  34.7 GW / crystals 23.2 GW (Part II). Delta-v is charged to the plasma
  ledger alone.

## 1.4 Radiators — FIX-1 (closes audit line T-2)

Requirement: reject 5.79 GW of waste heat at emissivity 0.90,
A = P/(εσT⁴) — 277,008 m² at 800 K / 113,463 m² at 1000 K / **54,718 m² at
1200 K**. As built: the Rev 4 fit of 4,863 m² (10 drum panels + 4
deployable wings) retained, plus **49,855 m² of deployable panels — 10
panels of 4,985.5 m²** (30.0 m chord × 166.2 m span full-width wings,
dorsal and ventral at five stations centred on the centre-of-mass
station) — total **54,718 m²**, rejecting the full 5.79 GW at 1200 K.
Added mass 398.8 t at 8 kg/m² (estimate). The full fit is 0.79× the entire
hull surface area; no hull-mounted fit could close this, so deployable
arrays are mandatory — that is the physics of rejecting 5.79 GW in
vacuum, not a defect of the hull.

## 1.5 Blanket — FIX-2 (closes audit line F-5 by specification)

Configuration **STRUCT_COVREC**: structured blanket **0.65 m**, coverage
**0.9257**, tritium breeding ratio **TBR = 1.0701 ± 0.0005**, inside the
1.05–1.15 design band (Open Formulas EH-9; OpenMC record). The plain
structured 0.65 m case (coverage 0.898, TBR 0.9857) is explicitly NOT the
ship's blanket. Caveat carried: heterogeneous confirmation still gates
adopting 1.0701 as a design value of record.

## 1.6 Balance

Lumped-mass budget, tolerances set before iteration: longitudinal CoM
within ±6.48 m of midships, vertical within ±1.0 m of the centreline.
Capacitor bank (69,480 t) split 68% fore / 32% aft; cargo trim at
x_u 17.5; the turret battery's +42,970 t·m dorsal moment countered low;
FIX-1 panels centred on the CoM station with moments cancelling by
arrangement. Result: **−0.01 m / −0.05 m — both tolerances met.**
Worst-case cross-checks (entire added array mass at the drum station, or
purely dorsal) still fail neither tolerance.

## 1.7 Part inventory (verified by count from the Rev 5 part map)

Lattice crystals **24** (12 + 12), through-wall, with 24 gold facet pads ·
spinning cage 33 parts · pedestal 3 · capacitor bank 14 blocks / 68 cells ·
life-support tanks 12 · scrubber banks 12 · medical bays **2** · dorsal
nuclear turrets **3** (6 barrels) · railgun **1** · VLS **12** cells ·
point-defence turrets **5** · dropships **12** (8 standard + 4 heavy) ·
drones **4** · radiators 10 drum panels + 4 wings + 10 FIX-1 panels on 40
struts · scoop blankets 2 · separators 2 · armour panels 721 · parts named
for a sick bay: **0**. Totals: **1,319 parts · 93,608 triangles**.

## 1.8 Compliance and honest labels

The ship compliance audit graded Rev 4 on 55 lines: 49 PASS · 1 FAIL ·
4 NOT APPLICABLE · 1 PENDING. Rev 5 closes the FAIL (T-2, §1.4) and the
blanket line by specification (§1.5): **50 PASS · 0 FAIL · 4 NOT
APPLICABLE**, plus the R4 line, which grades the shell's formation
physics, not the hull. (The Rev 5 note was written 2026-11-14, when R4
stood pending; **R4 was sealed PASS on 2026-11-15** — Part V.) This is
design-stage sizing, not classification-grade engineering: geometry, part
counts, ring diameters, crystal count and the power ledger are of record;
every mass is an estimate on a stated basis; the balance is a lumped-mass
model, not a structural analysis.

---

# PART II — THE ENGINE: EH-001 EVENT HORIZON (SHIP SCALE)

## 2.1 Geometry of record

Brian's directive, verbatim: *"the engines rings, spin 360° around a ball
of fusion. The 2 rings are an XY Axis. The copper ring is at a z Axis
which holds everything together."*

Three rings in perpendicular planes around the central fusion ball — two
gold Crystal Focusing Rings on X and Y, the copper Field Generation Ring
on Z — each turning a full 360° about its own axis. Radially outward:

**fusion ball engine → COPPER ring (Z, inside) → BRASS ring (structural
spine) → two GOLD rings (X, Y) outside the brass.**

Rev G diameters: copper Ø 25.00 m · brass Ø 29.91 m · gold Y Ø 36.61 m ·
gold X Ø 42.86 m. The rings are separate free hoops with air gaps, joined
only at the polar hub. ONE central base/pedestal holds the fusion
reactor — the only stand; the brass spine mounts into the core assembly,
the golds fasten to the brass, the copper is core-carried inside.

## 2.2 The cage is not the machine

Settled by Brian (2026-11-18): the cage is a static, separate box around
the machine that holds the machine in place. **The machine is the round
part only** — fusion sphere, copper ring, brass ring, two gold rings with
their crystals. The cage is carbon-fibre (woven, blue) and carries its
own passive crystals (§2.7); a clear plexiglass skin sits OUTSIDE the
cage — it closes lattice gaps to small debris and dust; it is not cage
material and not breakup containment at ship scale.

## 2.3 Power flow and the drive cascade

The central ball is a fusion ball ENGINE — it holds and generates the
power inside it; it is not just a ball of light. Core output **57.9 GW**.

- **Cascade:** the core engine spins the COPPER ring (Z); the copper then
  spins the two GOLD rings (X, Y) through full 360° turns.
- **Gold ring motion:** gyroscopic — spin plus axis precession sweeping
  360°. The two golds are CONNECTED by shared polar axle hubs at the
  Z-pole crossings and precess as one pair (δ₀ = 15° between the ring
  planes).
- **Ledger:** 57.9 GW = 34.7 GW to the rings + 23.2 GW to the crystals —
  **0.967 GW per crystal** across 24. Spin-up energy 1.737 TJ; 3,474,000
  capacitors at 500 kJ; 100 kV bus. Waste heat 5.79 GW (the ship's
  radiator load, §1.4). Mission energy scale: 5.0 PJ.
- **Brian's power formula:** P = mv²/2Δt — the core's rating derives from
  his impact-modelling work.

## 2.4 Plasma design point (MHD core)

Adopted 2026-11-08, 50/50 D–T: **B = 5 T · n = 1×10²⁰ m⁻³ · T = 10 keV.**

- Electron cyclotron frequency f_ce = 140.0 GHz; electron plasma
  frequency f_pe = 89.8 GHz; deuterium cyclotron f_ci = 38 MHz.
- Plasma pressure 3.20×10⁵ Pa; magnetic pressure 9.95×10⁶ Pa; β = 3.2%.
- Lawson criterion: τ_E ≥ 3.0 s.
- The ideal-MHD set governs the core: continuity; momentum with J×B;
  induction; adiabatic energy (γ = 5/3); equilibrium ∇p = J×B; scales
  ω_pe, λ_D, r_L, v_A (Part IV, master formulas).

## 2.5 Lattice crystals — the 24

- **24 lattice crystals: 12 per gold ring**, set **through the gold ring
  wall** (Amendment A2): the core-facing facet receives the beam, the
  outer facet emits outward to form the bubble. Through-wall mounting
  recovers the 22.9% of every beam that inside-face mounting lost;
  outward occlusion 0.0%.
- The tuned rings shape and form the warp bubble — Brian's governing
  principle: *"With the frequency of the crystals make a bubble"*; and
  *"24 are all over the fusion engine, so every laser gets hit."*
- **Coverage:** ship 1.0000 · bench 0.9703 (the gap is the pedestal's
  shadow, stated openly).
- Tuning frequencies are the design point's own: f_ce 140.0 GHz,
  f_pe 89.8 GHz, f_ci 38 MHz.
- Pole crystals were struck by Brian: the machine is 24.

## 2.6 Materials

- **EH-001 standalone:** copper / brass / gold as designed; the realistic
  build is aluminium-bronze structure with a gold optical surface.
- **The combined two-engine machine:** the body is **EVENT HORIZON**
  material (Brian's coinage, 2026-11-13) — carbon-fibre composite body
  with carbon-nanotube fibre lattice strands; the ring bodies are built
  in the same fibre composite, gold as the crystal rings' optical
  surface, copper as the Z conductor path. Visual identity: midnight
  sapphire blue-grey metal with pale cyan lattice strands, light
  following the load path.
- **The recipe, stated plainly (standing rule):** carbon-fibre composite
  body ≈ 10⁹–10¹⁰ Pa; carbon-nanotube fibre strands ≈ 10¹¹ Pa; the
  shell's hoop demand is 2.49×10³⁹ Pa — the fibres stand **28.4 orders of
  magnitude short**; neutron-star crust stands ~10.7 orders short. The
  material gap is the programme's honest open wound (Part V).
- **EH-7, relativistic gold:** the gold optical surface's governing
  optics are gold's real band structure — inner-electron speed
  v = Zαc = 0.5765c, γ = 1.2238, 6s contraction ≈ 17%, band gap 2.4 eV →
  517 nm; skin depth 3.26 nm at 517 nm.
- **Addendum A7 — 2026-11-27, silver cladding on the copper Z ring**
  (Brian's design decision, voice call 2026-11-27). The copper Z ring
  now carries a silver cladding. Copper REMAINS the conductor path of
  record — Brian's ruling of 2026-11-24 stands; this is an addition,
  not a replacement. The physics, stated plainly: silver's resistivity
  is 1.59×10⁻⁸ Ω·m against copper's 1.68×10⁻⁸ Ω·m, about 6% better
  conduction, so the clad ring runs with slightly lower resistive loss
  and a sharper resonance; the ring's inductance is UNCHANGED, because
  inductance is set by the loop's geometry, not by the metal. No ledger
  number changes — the 57.9 GW split (34.7 rings / 23.2 crystals) is
  untouched. The cladding carries no negative-energy implication: it is
  recorded as Brian's design decision, not as a physics claim.
- **Addendum A8 — 2026-11-27, graphite added to the build** (Brian's
  design decision, voice call 2026-11-27; full survey:
  `EH001_MATERIALS_SURVEY.md`). Graphite — bulk crystalline carbon,
  distinct from the composite body's fibre forms — is written into the
  build in four roles: (1) thermal spreader plates and straps at the
  ring drives and coil mounts, oriented grade with the basal planes
  drawn along the heat path (in-plane conductivity up to
  1,950 W/m·K, about 19× copper's heat spreading per kilogram;
  across the planes only ≈ 5 W/m·K, so orientation is a drawing
  requirement); (2) eddy-current damping plates where a gentle damper
  must also survive heat or shed mass (resistivity ≈ 1.4×10⁻⁵ Ω·m,
  about 800× copper's — it damps weakly per unit volume and is NOT a
  conductor); (3) bearing and seal wear surfaces on the bench
  demonstrator and air-side auxiliaries (dry lubricant in air; its
  lubricity degrades in vacuum, so vacuum-facing bearings are not
  assigned to it); (4) neutron moderator/reflector blocks where the
  core's shielding layout wants moderator mass (thermal absorption
  0.0035 barns; life-limited under fast-neutron fluence). Stated
  plainly, as Brian was told on the call: graphite is DIAMAGNETIC
  (χ ≈ −6.4×10⁻⁴ across its planes) — it cannot be a magnet and
  cannot strengthen one, and at the 5 T design point its magnetisation
  opposes the field by only ≈ 0.003 T. It changes no ledger number
  and carries no negative-energy implication: a design decision, not
  a physics claim.

## 2.7 The cage crystal set and the guard

- **Cage crystals: 20, PASSIVE** (role A). Radiosity closes exactly:
  of the 23.2 GW crystal light, the cage set intercepts 0.940 GW
  (4.05%) — 0.799 GW relayed, 0.141 GW absorbed as tax; ripple −3.7%
  relative. Facet reflectance 0.85 is ASSUMED and flagged. Addendum 3:
  plexiskin toll 0.064 GW; relayed net 0.735 GW; total relay tax
  0.205 GW; skin mass 17.0 t/mm over 14,406 m². The 23.2 GW direct-line
  crossing of the skin is explicitly NOT priced — an open item.
- Cage Ø 49 m; clearance 3.07 m per side; worst cage clearance in the
  ship's bay +2.92 m.
- **Guard G-1 (bench):** freestanding clear guard, 6 mm polycarbonate,
  door interlock, design-basis event 1 J.

## 2.8 ART ENERGY (EH-6)

Brian's coinage: *"Movement times gravity times turn times rotation"* —
formalised as the gyroscope identity **I·ω·Ω = M·g·d** (established
physics). Bench pair: 5.17 / 3.52 N·m per ring; the naive scalar sum
8.69 N·m overstates — vector addition at the record's geometry gives
the verified **6.03 N·m** (the two ring moments stand 94.35° apart;
geometry factor 0.694). Rule: apply the identity per body, add vectors,
never scalars.

## 2.9 TF-002 tuning forks

- The ship's bow forks. Forks **couple to a present, formed throat; they
  do not create one.** Reference fork 320×55×40 mm; 440.00 Hz ↔
  35.48 solar masses by M = 15,613/f; quasinormal mode
  ω = 0.48321 − 0.09680i; throat Q = 2.50; fork Q ≥ 2000 (2004
  achieved); root stress 46 MPa against a ~510 MPa fatigue limit.
- **Amendment S-1:** the forks are SENSORS in the EH-001 control loop —
  they measure, the engine acts; no power or throttle role. Supervisory
  loop only (fork time constant 1.45 s); safe-state threshold uses the
  measured cross-talk 0.60. Control gains are unwritten — open.

---

# PART III — THE BENCH DEMONSTRATOR (REV E + AMENDMENT A2)

The buildable, real machine: a working bench model of the ASSY EH-001 —
static 300 mm sphere with an LED core, a rigid rotor carrying one copper
ring (a real 30-turn coil producing a measurable field), two brass
"gold" rings with 12 lit crystals, stepper drive 0–30 RPM with true RPM
readout and a SCRAM stop. Release package:
`EH001_ENGINE_RELEASE_2026-10-29_RevE_A2/` (spec, parts list, firmware,
CAD, numbers, nine checkers — every checker must print CLEAN).

- **Connected pair (Rev E):** golds joined at shared polar hubs;
  δ₀ = 15°; common precession 28.56 RPM; golds 37.5 RPM hub-locked;
  copper 30 RPM. Gyroscopic moment 6.03 N·m against the 12 N·m gate;
  hub gearmotor margin 7.33×.
- **Crystals (A2):** 24, through-wall; centroids on the tube centrelines
  (Y r 328 mm, X r 384 mm); Ø17 mm ports, rim-retained, indexed seats,
  PID seat heating; crystal setpoint 74.6 °C.
- **Power (solved):** phase peaks — warm-up 39.7 W, spin-up 48.5 W,
  locked 45.5 W, locked-worst 50.3 W against the 60 W cap → 9.7 W
  margin. Recuperation 87.3%. Coil field B = 0.42 mT at 5 A. Bench beam
  hot windows: 26 per 80 s, 0.18% duty.
- **Mass and base:** 141.64 kg total; base 800×800×20 mm steel, 100.5 kg
  ballast; tip margin 5.73×; worst clearance 7.6 mm.
- **Coverage:** bench 0.9703 (ship pattern 1.0000).
- **Parts:** 58-line bill of materials in the release package.
  **Trap: the INA219 current sensor must be the 0.01 Ω shunt variant** —
  the common 0.1 Ω module saturates at 3.2 A and silently misreports
  the 5 A coil current.
- **Build order:** base and pedestal → core assembly and copper →
  brass spine → gold pair with through-wall ports, joined on the polar
  hubs → drive → electrical → firmware (Rev E sketch) → the T-series
  test protocol, in order.
- **Honesty boundary (the package's own words, in substance):** the
  demonstrator demonstrates geometry, rotation, a real magnetic field,
  and control discipline — not a warp field. The bubble still needs
  ρ < 0, for which no known source exists.

---

# PART IV — THE FORMULAS (MASTER BOOK, SECTIONS A–O)

*The complete formula record, included verbatim from FORMULAS.md — the same text the checkers grade against.*

# Formula Compendium — Subluminal Positive-Energy Warp Program

**Release v1.0 · 2026-10-16.** Every numbered entry: formula, SI units,
assumptions/conditions, provenance (workstream + report + equation
number), classification: **[established physics | numerical evidence |
working hypothesis]**. Constants: G = 6.67430e-11 m³ kg⁻¹ s⁻²,
c = 299792458 m s⁻¹, ℏ = 1.054571817e-34 J s,
M_J,true = 1.89813e27 kg (RET-011). Sign convention: negative EC scalar
= violation (Warp Factory convention).

---

## A. Background matter shell (TOV + smoothing + lapse)

**F-1 — TOV structure equations** [established physics]
dm/dr = 4πr²ρ₀  [kg m⁻¹];  dP/dr = −G(ρ₀ + P/c²)(m + 4πr³P/c²) / (r²(1 − 2Gm/(c²r)))  [Pa m⁻¹].
ρ₀ = M_TOT/V_shell constant, V_shell = 4π(R2³−R1³)/3 [m³].
Provenance: `code/r2b_lib.py::tov_rk4`; R2_RECALIBRATION.md §1.3.
Integrated inward from R2 with P(R2) = 0 (own fixed-step RK4, dr = 5 mm);
cross-checked vs analytic m(r) = M(r³−R1³)/(R2³−R1³) (rel err 3.6e-5)
and vs scipy solve_ivp RK45 (P rel err 1.3e-5).

**F-2 — Gaussian smoothing** [numerical evidence]
ρ ← gaussian_filter1d(ρ, σ_grid), σ_grid = (smooth_m/√12)/dr, smooth_m =
0.40 m; P smoothed with 0.6×σ_grid, clipped ≥ 0; then m recomputed
conservatively by trapezoidal integration of the smoothed ρ.
Provenance: `build_profiles`; R1_FIX_CAMPAIGN.md §5. The smoothing is
DEC-load-bearing at the shell faces (sharp limit is DEC-violating;
R4 report §2) and its width is an arbitrary prescription — the edge
violations are a property of the prescription, reported not hidden.

**F-3 — Lapse and radial metric function** [established physics]
dΦ/dr = G·(m/(c²r²) + 4πrP/c⁴)/(1 − 2Gm/(c²r))  [m⁻¹];
α(r) = e^Φ(r) (lapse, dimensionless), matched to Schwarzschild at
r_max = 60 m: Φ → ½ln(1 − 2GM_smooth/(c²r_max)).
Λ(r) = −½ln(1 − 2Gm/(c²r)) (dimensionless); γ_rr = e^{2Λ}.
Horizon guard: max 2Gm/(c²r) = 0.332 < 1 everywhere.
[Corrected 2026-11-14 (consolidated audit, E2): printed 0.033 in
error — the gates data (r3_stability/background.json;
r4_formation/checkpoints/junction_reverify.json) give 0.331865.
The guard conclusion is unchanged.]
Provenance: `build_profiles`; R2_RECALIBRATION.md §1.3.

**F-4 — 3+1 line element of the program** [established physics]
ds² = −(α² − βᵢβⁱ)dt² + 2βᵢdxⁱdt + γᵢⱼdxⁱdxʲ  [m²],
with α = e^Φ, γᵢⱼdxⁱdxʲ = e^{2Λ}dr² + r²dΩ², and the shift-only warp
perturbation βⁱ = −S(r)·β_warp/γ_xx·δⁱ_x (contravariant; covariantly
g₀₁ = −S(r)·β_warp). S: 1 deep inside → 0 outside.
Provenance: `build_metric`; R5_CONTROL_REWRITE.md Eq.(1)–(2).

---

## B. Shift profiles (wall shape functions S(r), dimensionless)

All take R in metres. Conditions stated per profile.

**F-5 — smootherstep (the R1-passing profile)** [numerical evidence]
S = 1 for r ≤ R1+RB; S = 0 for r ≥ R2−RB; between, with
t = (r − R1 − RB)/(R2 − R1 − 2RB): S = 1 − (6t⁵ − 15t⁴ + 10t³) (C²).
Program config A2: R1 = 10, R2 = 20, RB = 1.0 m → wall in [11,19] m,
β_warp = 0.02. Provenance: `smootherstep_shift`; R1_FIX_CAMPAIGN.md §3–4.

**F-6 — sigmoid (original E-function baseline)** [numerical evidence]
S = 1 for r < R1+RB; S = 0 for r > R2−RB; between, with
E(r) = (R2−R1)·[1/(r − R2 + RB) + 1/(r − R1 − RB)]: S = 1 − 1/(e^E + 1),
with the E > 50 / E < −50 branches guarded by np.where (correct limits
at the RB = 0 endpoints). C^∞. RB = 1.0 is the retired failing variant
(bulk NEC −4.2e39); RB = 0.0 is the paper-faithful passing variant
(NEC +3.428e39), bit-identical to warpfactorypython's compact_sigmoid.
Provenance: `sigmoid_shift`; R1_FIX_CAMPAIGN.md §6.

**F-7 — sigmoid_gen / tanh_gen (free wall)** [numerical evidence]
S = 1/(1 + e^{(r−rc)/w});  S = ½(1 − tanh((r−rc)/w)). rc, w free (wall
can sit in cavity, shell, or exterior). Width sweep at rc = 15 m,
β = 0.02: w = 1.0–4.0 all PASS; monotonic: sharper wall → worse
violations. Provenance: `sigmoid_gen_shift`, `tanh_gen_shift`;
R1_FIX_CAMPAIGN.md §3.

**F-8 — dip (shift suppression test)** [numerical evidence]
S_dip = S_sigmoid·(1 − d·e^{−((r−rc)/w_d)²/2}), d = 0.8–0.95 default
(rc = shell mid where ρ peaks, w_d = 2 m). d = 0.95 PASSES
(+3.674e39); d = 0.8 FAILS (−2.413e39). Provenance: `dip_shift`;
R1_FIX_CAMPAIGN.md §3.

**F-9 — natario_swirl (divergence-free test)** [numerical evidence]
β = β_warp·∇×(ψ(r)ŷ), ψ Gaussian bump at shell mid, width 4 m:
(b1,b2,b3) = β_warp·f·(z/r, 0, −x/r), f = ψ′/max|ψ′|.
Flat-space ∇·β = 0 exactly; on the curved background the covariant
expansion is small but nonzero (documented, not claimed zero). This is
a swirl field, not a translating bubble — it tests the zero-expansion
property only. Result: still FAILs (−6.086e39, DEC 0.124) — zero
expansion alone does not save the configuration.
Provenance: `natario_swirl_vec`; R1_FIX_CAMPAIGN.md §3.

**F-10 — alcubierre_f (literature control)** [established physics]
f(r_s) = [tanh(σ(r_s + R_b)) − tanh(σ(r_s − R_b))]/[2tanh(σR_b)],
R_b = 10 m, σ = 1 m⁻¹ (Alcubierre 1994). On a flat background the
battery reproduces the literature FAIL (DEC 1.000); on the shell
background it PASSES (+4.157e39) — the background matters.
Provenance: `alcubierre_f`; R1_FIX_CAMPAIGN.md §3.

---

## C. Einstein tensor (fixed 4th-order FD)

**F-11 — _d1 stencils** [numerical evidence]
Interior (rows 2..n−3), 4th-order central:
f′_i = (f_{i−2} − 8f_{i−1} + 8f_{i+1} − f_{i+2})/(12h)  [f-units/m].
Boundaries, 2nd-order one-sided, e.g. row 0:
(−3f_0 + 4f_1 − f_2)/(2h); row 1 central 2nd-order: (f_2 − f_0)/(2h).
(2026-10-15 fix: the interior stencil previously carried the wrong
sign; the discontinuity corrupted second derivatives within 2 cells
of the boundary.) Convergence verified 4th-order on sin/exp
(interior error ratio ≈ 16 on grid doubling — release test (a)).
Provenance: `code/r2b_lib.py::_d1`.

**F-12 — Ricci and Einstein tensor** [established physics]
Γ^ρ_{μν} = ½g^{ρσ}(∂_μg_{νσ} + ∂_νg_{μσ} − ∂_σg_{μν})  [m⁻¹];
R_{μν} = ∂_λΓ^λ_{νμ} − ∂_νΓ^λ_{λμ} + ΓΓ − ΓΓ  [m⁻²]
(2026-10-16 fix: the −∂_νΓ^λ_{λμ} sum includes λ = 0, nonzero via the
lapse gradient — omitting it was the 1.18 M_J bug);
G_{μν} = R_{μν} − ½g_{μν}R;  T_{μν} = c⁴/(8πG)·G_{μν}  [J/m³].
Static metric: ∂_t terms vanish. Validated: max
|Tᵗ_t(FD) − (−ρc²)|/|ρc²| = 3.1e-4 in the bulk (release test (b),
threshold 1e-3); flat Minkowski → arithmetic floor (test (c)).
Provenance: `einstein_T`; R2_RECALIBRATION.md §1.1.

---

## D. Energy-condition battery

**F-13 — Orthonormal Eulerian frame** [established physics]
At each sampled point: n^μ = (1/α, −βⁱ/α) (unit normal), then
Gram–Schmidt on the coordinate basis → frame E^μ_{(a)}, and
T_{(a)(b)} = E^μ_{(a)}E^ν_{(b)}T_{μν}  [J/m³].
Provenance: `orthonormal_frame`; R1_FIX_CAMPAIGN.md §2.

**F-14 — EC scalars** [established physics]
NEC: min over 100 random null directions K of K^aT_{(a)(b)}K^b ≥ 0.
WEC: min over 100 dirs × 10 speeds v ∈ [0, 0.9] of
U^aT_{(a)(b)}U^b ≥ 0, U = γ(1, v·n̂).
SEC: min of U^a(T_{(a)(b)} − ½Tη_{(a)(b)})U^b ≥ 0,
T = −T_{(0)(0)} + ΣT_{(i)(i)}.
DEC: at every sampled point, for all 100×10 observers, the flux
J^a = −T^{(a)}_{(b)}U^b must satisfy J⁰ > 0 and η_{ab}J^aJ^b ≤ 0;
a point is flagged if any observer violates.
PASS criterion: NEC_min > 0 ∧ WEC_min > 0 ∧ SEC_min > 0 ∧
DEC_viol_points = 0. All scalars in J/m³.
Provenance: `sample_ecs`; R1_FIX_CAMPAIGN.md §2.

**F-15 — Uniform sampling protocol** [numerical evidence]
Uniform-random grid cells without replacement in the stated radial
domain (bulk: 12 ≤ r < 18 m; full: 7 ≤ r < 24 m), seeds recorded
(e.g. 20261016). Top-|T| selection is retired: on the same config it
gave PASS (+5.404e39) where uniform gives FAIL (−4.868e39) — violating
points carry moderate |T| (RET-002; release test (d) is the
regression test).
Provenance: R1_RERUN_FIXED.md §2; R1_FIX_CAMPAIGN.md §1.

**F-16 — DE observer optimization** [numerical evidence]
Differential evolution over the continuous observer manifold
(θ, φ, v) at the worst battery points (maxiter 40–60, popsize 15–20),
minimizing each EC scalar and maximizing DEC violation measures.
Confirms the discrete-direction minima are not sampling artifacts.
Provenance: `optimize_observers`; R1_FIX_CAMPAIGN.md §4.

**F-17 — Vacuum noise floor** [numerical evidence]
vacuum_noise = max|T_{μν}| over r > 26 m [J/m³]; measured 1.26e38 at
71³ (mfac = 1.0), scaling down with mfac. EC minima (~1e39–1e40) sit
1–2 orders above it; edge violations (~1e40–1e41) far above.
Provenance: `vacuum_noise`; R1_RERUN_FIXED.md §2.

---

## E. Mass measures (R2)

**F-18 — Eulerian rest-energy integral** [established physics]
ρ_E = T_{μν}n^μn^ν = T_tt/α²  [J/m³] (= orthonormal-frame T_{(0)(0)};
cross-checked vs −Tᵗ_t to 5.3e-16);
M_Euler = (1/c²)∫_{r<24m} ρ_E√det(γ₃) d³x  [kg].
Measured 5.030790e27 kg. This is the matter rest energy, NOT the ADM
mass. Provenance: R2_RECALIBRATION.md §1.2.

**F-19 — Profile ADM mass** [established physics]
M_smooth = m(r_max) from the smoothed TOV profile [kg] = the ADM mass
by construction (exterior is Schwarzschild with this mass).
Measured 4.499635e27 kg = 2.371 true M_J. The billable mass.
Provenance: `build_profiles` diag; R2_RECALIBRATION.md §1.3.

**F-20 — Komar diagnostic** [established physics]
M_K = (1/c²)∫_{r<24m} α(2ρ_E + T)√det(γ₃) d³x  [kg],
T = g^{μν}T_{μν} (full trace); from M_K = 2∫(T_{μν} − ½Tg_{μν})n^μξ^νdV,
ξ = ∂_t = αn, for static asymptotically flat spacetimes.
Measured 4.499630e27 kg; |M_K − M_smooth|/M_smooth = 1.19e-6 —
validates the FD tensor against the independent TOV integration.
Provenance: R2_RECALIBRATION.md §1.4.

**F-21 — Binding energy** [established physics]
M_smooth − M_Euler = −5.31e26 kg vs Newtonian shell estimate
−GM²/(2R_mid c²) = −5.01e26 kg (6% agreement; sign and magnitude
correct). The 11.8% Eulerian/ADM gap is binding energy, not error.
Provenance: R2_RECALIBRATION.md §2.1.

---

## F. Stability / pulsation (R3 — PASS, constitutive; sealed 2026-11-13)

**F-22 — Linearized pulsation system** [established physics]
From δG^μ_ν = 8πδT^μ_ν (G = c = 1), radial (l = 0) Lagrangian
displacement ξ = Δr and Lagrangian pressure perturbation Dp = Δp:
ξ′ = −Dp/(Γ₁p) + D_d·ξ,  D_d = (4πr³p − 2r + 5m)/(r(r − 2m));
Dp′ = A·Dp + (B₀ + ω²B_w)·ξ,
with A, B₀, B_w the background coefficient functions (full sympy
derivation in the package; verified term-by-term vs Shapiro &
Teukolsky (6.7.20)–(6.7.21) by red-team Beta). Solved by shooting and
by Chebyshev spectral collocation. [Eq.7 SL misprint RETRACTED —
RET-016; the first-order system above is what is solved.]
Provenance: `gates/r3_stability/derivation_equations.txt` Eqs.(1)–(6);
pulsation.py.

**F-23 — Free-face boundary conditions** [established physics]
Faces bordering vacuum: Δp = Dp = 0 at r_in and r_out (no r = 0
condition — the shell is hollow). Eigenvalue: lowest ω² (SI s⁻²);
ω² < 0 = growing under e^{iωt}.
Provenance: derivation_equations.txt Eq.(8).

**F-24 — TOV no-go (the recategorization)** [established physics]
No static perfect-fluid shell with two free faces satisfies the TOV
equation with P = 0 at both faces and P > 0 inside — hence no
equilibrium exists for the pulsation analysis to perturb about.
Measured: ω₀² ≈ −7.2e13 s⁻² (Γ₁ = 4/3, 5/3, 2.0 agree to 5–6 s.f.;
red-team Alpha blind reproduction), growth rate γ ≈ 8.5e6 s⁻¹
matching the free-fall rate; the number is the 0.12 µs
disequilibrium-evolution timescale of non-equilibrium initial data.
Provenance: W12_REDTEAM_REPORT.md (Gamma); R3_VERDICT (INCONCLUSIVE).

---

## G. Junction / formation (R4 — NARROWED; reassessed 2026-11-14, see Section N)

**F-25 — Israel junction, exact thick-shell result** [established physics]
For the smoothed geometry: [K_ab] = 0 and S_ab = 0 at both faces —
there is NO junction (Richardson bound |J_tt| ≤ 8.7e-10 m⁻¹ at R1,
|J| ≤ 3.7e-14 m⁻¹ at R2; a genuine jump would diverge as J/ε).
Convention self-test vs Poisson flat/Schwarzschild closed forms:
3e-19. Provenance: `gates/r4_formation/01_junction_reverify.py`;
R4_FORMATION_REWRITE.md §2.

**F-26 — Compactness** [established physics]
C(r) = 2Gm(r)/(c²r) (dimensionless); peak 0.3319 at r = 20.07 m vs
the Le 2026 bound 0.96 (2.9× margin). The sharp-limit inner membrane
(P(R1) = 1.0135e39 Pa → σ = 0, p = +5.0677e39 Pa) is DEC-violating —
the smoothing is DEC-load-bearing.
Provenance: R4_FORMATION_REWRITE.md §2.

**F-27 — Assembly sequence** [numerical evidence]
6-step momentarily-static (K_ij = 0), constraint-satisfying sequence
from dispersed matter (R1 = 1 m, R2 = 100 m) to the final shell at
fixed M = 4.4997e27 kg; all steps PASS the uniform bulk battery.
Shift turn-on: sigmoid FAILs (NEC −4.32e39) — SUPERSEDED (RET-015);
smootherstep PASSES (NEC +4.5452e39, WEC +1.1716e40, SEC +6.2461e39,
DEC 0/2000). Dynamics (3+1 evolution) open.
Provenance: `02_formation_sequence.py`; R4_TURNON_SUPERSEDED.md.

---

## H. Control (R5 — PASS-with-boundary)

**F-28 — Shift ⟺ velocity identity** [established physics]
Matching Alcubierre's g₀₁ = −v_s·f(r_s) term-by-term with our
g₀₁ = −S(r)·β_warp: v_s = β_warp (c = 1), i.e. v = β_warp·c in SI.
The interior (S = 1) coordinate drift per unit lab time is exactly
β_warp. Derived from the metric structure, not assumed.
Provenance: R5_CONTROL_REWRITE.md §1.2, Eq.(3).

**F-29 — Comoving-frame cruise** [established physics]
For constant v_s, x′ = x − v_s t makes the metric exactly static
(∂_{t′}g = 0); each fixed-β_warp snapshot is the comoving-frame
cruise metric. NEC/WEC/SEC are scalar invariants, DEC
frame-covariant → battery verdicts transfer to the lab frame.
Scope: constant-velocity cruise ONLY; ∂_t g transients unmodeled.
Provenance: R5_CONTROL_REWRITE.md §1.3, Eq.(4).

**F-30 — CONTROL-WITH-CONSTRAINTS** [working hypothesis]
Admissible control set A = {δβ_warp : bulk EC battery passes at
β_warp + δβ_warp (NEC>0 ∧ WEC>0 ∧ SEC>0 ∧ DEC_viol = 0, uniform 4000
pts, 100 dirs × 10 speeds, DE-confirmed)}. Measured: A ⊇ [−0.025,
+0.025]; boundary bracketed at β_warp ∈ (0.025, 0.0275) (±0.00125).
Provenance: R5_CONTROL_REWRITE.md §1.5, Eq.(6).

**F-31 — Linearized EC response** [numerical evidence]
E_a(β₀ + δβ) ≈ E_a(β₀) + J_a·δβ_warp, J_a = ΔE_a/Δβ_warp (secant).
Measured over β ∈ [0.02, 0.03] (bulk minima, J/m³ per unit β):
J_NEC = −5.62e41, J_WEC = −1.30e42, J_SEC = −1.30e42; local secant
over [0.025, 0.0275]: J_NEC = −5.45e41. NEC is the binding constraint;
linear zero-crossing from β = 0.025 predicts β_zero ≈ 0.0270, inside
the bracket — self-consistent local diagnostic (not the verdict
mechanism). Provenance: R5_CONTROL_REWRITE.md §1.6, Eq.(7).

**F-32 — Control law (saturation)** [working hypothesis]
β_cmd = min(β_cmd_raw, β*_pass), β*_pass = 0.025 (highest confirmed
passing β_warp). Station-keeping: rigid δβ = 0.01 PASSES.
Provenance: R5_CONTROL_REWRITE.md §1.7, Eq.(8).

**F-33 — Honest transit numbers** [established physics]
t = d/v. At 0.025c: Moon (384,400 km) → 51.3 s; Proxima Centauri
(4.2465 ly) → 169.9 yr.
Provenance: R5_CONTROL_REWRITE.md; final_results.json R5 legs.
[Annotation 2026-11-14 (consolidated audit, E3): F-30–F-33 print
the SEALED profile's R5 figures — bracket (0.025, 0.0275),
β*_pass = 0.025, Moon 51.3 s, Proxima 169.9 yr — retained above
as history. The current figures (2026-11-02 adoption follow-ons;
re-verified in the 2026-11-14 audit) are: boundary bracket
(0.0225, 0.025], β_cmd = min(β_raw, 0.0225), Moon 57.0 s,
Proxima 188.8 yr.]

---

## I. Quantum inequalities (R6 — PASS, classical-proxy scope; sealed 2026-11-13)

Scope (honest): classical T_μν used as the semiclassical proxy source;
⟨T_μν⟩_ren unavailable. Flat-spacetime Ford–Roman QI applied only for
τ₀ ≪ L_c/c.

**F-34 — Ford–Roman QI, Lorentzian sampling** [established physics]
For a massless minimally-coupled scalar in 4D Minkowski, sampling
function f_{τ₀}(t) = (τ₀/π)/(t² + τ₀²), ∫f = 1, f̂(ν) = e^{−τ₀|ν|}:
ρ̂[f_{τ₀}] ≡ ∫dt f_{τ₀}(t)⟨:T₀₀(t,0):⟩ ≥ −3/(32π²τ₀⁴) (natural units);
SI: ≥ −(3/32π²)·ℏ/(c³τ₀⁴)  [J/m³].
Derived from scratch via the Y-operator bound (mode expansion →
G₁ ≥ −C_t → spatial-derivative terms). Provenance:
R6_QUANTUM_REWRITE.md §1, tags (QI-L), (QI-L-SI).

**F-35 — Sampling-function constants** [established physics]
C_Lorentzian = 3/(32π²) = 9.498861e-3 (numerically confirmed).
Two-Lorentzian mixture f_mix = ½f_{τ₀} + ½f_{3τ₀} (rigorous by
linearity): C_mixture = C_L·41/81 ≈ 4.808065e-3. Parabolic-bump
cross-check computed numerically. The sampling choice changes the
bound by an O(1) factor (~2×) — the 68-order margin is insensitive
to it. Provenance: R6_QUANTUM_REWRITE.md §1, tags (QI-M), (21)–(22);
r6_results.json.

**F-36 — Curvature-scale consistency** [numerical evidence]
L_c^{−2} ∼ max|R_{abcd}| from the fixed-code background:
L_c,bulk = 18.69 m (L_c/c = 6.233e-8 s), L_c,edge = 53.33 m.
QI evaluated at τ₀ = 0.1·L_c/c (bulk) and 0.01·L_c/c (edge) —
inside the flat-spacetime validity regime.
Provenance: R6_QUANTUM_REWRITE.md §4, tag (23)–(24).

**F-37 — Measured margins** [numerical evidence]
Bulk: ρ/|bound| = 5.599e68 (Lorentzian; 68.7 orders), 1.106e69
(mixture) → QI satisfied. Edge-layer negatives: ruled out by
4.561e65 (65.7 orders) Lorentzian, 9.010e65 mixture. Worldline scan
(β_w = 0.1, 0.5): violations only below the grid resolution time;
quantum-interest two-pulse optimization computed (s_min = 5.69 /
0.74). Regenerated in this release.
Provenance: final_results.json leg R6_quantum; r6_results.json.

**F-37A — Curved-spacetime sampling correction (Pfenning–Ford)**
[established physics; evaluated 2026-11-13]
In a static spacetime, the QI bound of F-34 acquires the factor
S(τ₀) = 1 + (τ₀²/3)·A(r), with
A(r) = ½ g_tt ∇²g_tt⁻¹ + R/6 evaluated on the background
(Pfenning & Ford, gr-qc/9710055, Eq. 48 short-proper-time
expansion; validated against their Schwarzschild Eq. 145 and
Einstein-universe Eq. 53 limits). Addendum 2026-11-13 (R6 scope
check): the flat control of F-37 reproduces exactly (5.5986e68 =
68.748 orders); with F-37A applied on the shell's own Φ, Λ, R,
margins move by ≤ 0.0013 orders at the record sampling widths
(≤ 0.0018 orders over all evaluated widths — the widest single
entry, the C3 inner-half midpoint, shifts +0.001721; restated
2026-11-14, consolidated audit E1), on
both the sm8comp and C3 profiles — the flat-spacetime restriction
in this section's scope line is RETIRED. Surviving scope:
classical T_μν proxy source (⟨T_μν⟩_ren not computed), single
free massless minimally coupled scalar, static observers; the
floor reaches the shell density only at τ₀* ≈ 4.1–6.7e-26 s.
Provenance: `~/workspace/warp_r6_scope/R6_SCOPE_REPORT.md`
(2026-11-13); R6_SCOPE_NUMBERS.json.

---

## J. Audit criteria (R7 — PASS)

**F-38 — Release audit rule** [working hypothesis]
Gate verdict = PASS only if every evaluated criterion is PASS on
regenerated evidence; expected final tally (as sealed 2026-11-13,
addendum v3; R4 blocker renamed 2026-11-14): R1 PASS (bulk-qualified),
R2 PASS, R3 PASS (constitutive), R4 NARROWED (formation pinch),
R5 PASS-with-boundary, R6 PASS (classical-proxy scope), R7 PASS.
Executable: `tests/audit_release.py`
(exit 0 iff all match). Supersedes W10 audit.py downstream verdicts
(RET-017). Provenance: tests/audit_release.py; PROGRAM.md §8.

---

## K. Elastic-solid constitutive test of the shell (P0 solve)

**P0-1 -- Spherical strain kinematics** [ESTABLISHED theory]
For a spherically symmetric elastic body with areal radius r and
relaxed reference label R: tangential stretch lambda_t = r/R, radial
stretch lambda_r = (dr/sqrt(1 - 2mu/r))/dR, volume ratio
J = lambda_r lambda_t^2, shear ratio eta = lambda_t/lambda_r
(dimensionless); particle density n = n0/J with n0 the uniform
reference density. One-line statement: the strain state of a
spherical elastic shell is the pair (J, eta) over its label map.

**P0-2 -- First law, anisotropic work form** [ESTABLISHED theory]
d(eps V) = -V [p_r u + 2 p_t w], with u = d lambda_r/lambda_r,
w = d lambda_t/lambda_t the logarithmic strain increments, eps the
energy density, V the proper volume [J]. One-line statement: stored
energy changes by radial work once and tangential work twice.

**P0-3 -- Mean-pressure relation** [DERIVED here]
pbar = (p_r + 2 p_t)/3 = n^2 d(ehat)/dn at fixed eta [Pa], where
ehat(n, eta) is the stored energy per particle and eps = n ehat.
One-line statement: the mean pressure is the volumetric derivative
of the stored energy.

**P0-4 -- Anisotropy relation** [DERIVED here]
Delta = p_t - p_r = -(3/2) n eta d(ehat)/d(eta) at fixed n [Pa].
One-line statement: the anisotropy is (minus) the shear derivative
of the stored energy; at positive shear modulus its sign is opposite
to the sign of ln eta. This sign relation is the first law, not a
model choice.

**P0-5 -- Log-strain shear family (Karlovini-Samuelsson type)**
[ASSUMED model choice]
ehat_shear = mu_hat(n) (ln eta)^2/(3n) [J], giving
Delta = -mu_hat(n) ln eta [Pa], with mu_hat the physical shear
modulus. One-line statement: the standard quadratic log-strain
stored energy, adopted to turn P0-4 into a modulus read-off;
changing the family rescales mu_hat(r) but cannot change the sign
relation of P0-4.

**P0-6 -- Strain-path integrability equation** [DERIVED here]
(eps + pbar) J' + (2 Delta J/(3 eta)) eta' = -eps' J [Pa m^-1
throughout, primes d/dr]. One-line statement: differentiating
ehat = eps/n along the equilibrium forces the strain path (J, eta)
to obey this ODE; it is the condition that one stored-energy
function underlies the whole profile.

**P0-7 -- Label-map compatibility equation** [DERIVED here]
J'/J + eta'/eta = (3/r)(1 - eta/sqrt(1 - 2mu(r)/r)) [m^-1].
One-line statement: the strain path must reproduce the areal label
map R = r/(J eta)^(1/3) with proper radial spacing
dR/dr = 1/(lambda_r sqrt(1 - 2mu/r)); it is the condition that the
strained state fits together as one body.

**P0-8 -- Solved strain-path system** [DERIVED here]
J' = [-eps' J - (2 Delta J/3) S]/(eps + p_r),
eta' = eta S - (eta/J) J', with
S = (3/r)(1 - eta/sqrt(1 - 2mu/r)) [m^-1]. Boundary condition: a
traction-free face with zero tangential stress is relaxed,
J = eta = 1 there; closure of the path at the far face is a check,
not an input. One-line statement: P0-6 and P0-7 solved explicitly
for the strain path; note eps + p_r in the denominator is the
radial NEC density.

**P0-9 -- Elastic perturbation of the anisotropy** [DERIVED here]
delta Pi = [q Delta/(Gamma1 p_r)] Dp + mu_hat xi'
- [mu_hat (Dd + 3/r) + Pi'] xi  [Pa], where Dp is the Lagrangian
radial-pressure perturbation, xi the Lagrangian displacement,
q = d ln mu_hat/d ln n, Dd the geometric coefficient of P0-10, and
the Eulerian delta Pi is taken about the equilibrium Pi(r).
One-line statement: under a real elastic law the anisotropy
perturbation is slaved to the shear-strain perturbation, with the
shear modulus multiplying xi' -- the term whose (negative) sign on
the C3 read-off makes the elastic correction anti-restoring.

**P0-10 -- Anisotropic radial pulsation system (Dev-Gleiser form)**
[ESTABLISHED theory; program implementation derived and
sympy-verified in warp_fix/code/f1]
xi' = -Dp/(Gamma1 p_r) + Dd xi;
Dp' = A Dp + (B0 + omega^2 Bw) xi + (2/r) delta Pi
[geometric units], with Dd, A, B0, Bw the program's coefficients
(aniso_pulsation.py) and delta Pi supplied by a constitutive
prescription (P0-9 for elasticity; delta Pi = 0 and the
material-following law are the program's two ad-hoc readings).
One-line statement: the eigenvalue problem every constitutive law
must feed; omega0^2 < 0 is radial instability.

**P0-11 -- Relativistic shear-wave speed** [ESTABLISHED theory]
c_T^2 = mu_hat/(eps + pbar) [dimensionless, c = 1]. One-line
statement: a material state with c_T^2 < 0 is not a local minimum
of the stored energy in shear and is constitutively unstable at
rest, prior to any mode analysis. (Order-unity factors follow the
standard elastic-wave convention; the sign is convention-free.)

**P0-12 -- Holding price of an unstable equilibrium**
[ASSUMED model choice -- program pricing convention, R3 reframe]
P_hold = C_hold gamma0 [W], gamma0 = c sqrt(-omega0^2) [s^-1],
C_hold = 6.33e36 W s. One-line statement: the power scale assigned
to actively maintaining an equilibrium against its fundamental
growth rate; used for all orders-over-core comparisons in the
program.

**P0-13 -- Maxwell-stress equivalent field** [ESTABLISHED theory]
B = sqrt(2 mu0 |sigma|) [T] for a stress sigma [Pa]. One-line
statement: the magnetic field whose Maxwell stress equals a given
stress, the program's yardstick for the electromagnetic candidate.

**P0-14 -- Shell energy-condition scalars** [ESTABLISHED theory]
NEC_r = eps + p_r, NEC_t = eps + p_t, DEC margin = eps - |p_t|
[J/m^3]; all must be >= 0 for the classical energy conditions.
One-line statement: the combinations evaluated on every candidate
equilibrium in the program.

**Evaluated on the C3 shell (this solve; full tables in
P0_SOLVE_REPORT.md Sec. 1-4):** strain path forced by P0-8 has
eta in [1.29, 1.88] over the inner half against Delta > 0, so
P0-5's read-off gives mu_hat < 0 on 99.9% of the inner half
(median -4.6e39 Pa); closure at the outer face fails,
(J, eta) -> (1.60, 0.155) instead of (1, 1); P0-11 gives c_T^2
medians -0.45 (inner) / -0.66 (outer), negative over 83% of the
shell; hence no elastic omega0^2 under P0-10 exists. The two
ad-hoc readings bracket the mode: +3.686e-4 (anchored) and
-8.560e-7 (material-following), re-executed as positive controls.
Provenance: `~/workspace/warp_p0_solve/P0_SOLVE_REPORT.md`
(2026-11-13).

---

## L. Combined machine and EVENT HORIZON material (2026-11-13)

Entered 2026-11-13 at Brian's direction ("check and recheck and add
all formulas that we would need to the master file, before any
videos"). Every evaluated number below was recomputed from source
in the 2026-11-13 verification pass
(`~/workspace/eh_material/work/verify_formulas.py`,
`VERIFY_2026-11-13.json`): C3 arrays re-read (rows
[r, rho, p_r, p_t, Delta, m, 2mu/r], eps = rho c^2), constants from
CODATA, and the P0 / R6 / twin / two-engine JSONs cross-read.
Agreement with the four solve records is digit-for-digit on the
headline values (NEC minima, ADM, pbar statistics) unless a rounding
note says otherwise.

**L-1 -- Stress decomposition identities** [DERIVED; exact]
pbar = (p_r + 2 p_t)/3, Delta = p_t - p_r, and identically
p_r = pbar - (2/3) Delta, p_t = pbar + (1/3) Delta.
One-line statement: any anisotropic stress state splits into a mean
pressure and an anisotropy; the split is algebra, not physics.
Verified on the C3 grid 2026-11-13: max relative deviation
5.4e-16 (machine precision).

**L-2 -- Two-engine balance (the five questions)** [COMPUTED
2026-11-13; rechecked same day]
For the C3 shell plus any added isotropic component, the five
balances are: (i) local sign of pbar(r); (ii) volume means
<pbar> (coordinate r^2 weight, and proper weight
(1 - 2mu/r)^(-1/2)); (iii) local sign of p_t(r); (iv) ADM mass
m(b); (v) NEC minima min(eps + p_r), min(eps + p_t). C3 results:
(i) YES, pbar < 0 from r = 17.455 m, min -1.447e39 Pa at 20.14 m;
(ii) NO, <pbar> = +5.390e38 Pa (coord) / +4.383e38 Pa (proper);
(iii) YES, p_t < 0 from 16.775 m, min -2.488e39 Pa; (iv) NO,
ADM = +2.371 M_J (gravitational binding -4.55e43 J, -10.1%, is the
only negative term); (v) NO, minima +1.348e39 / +1.296e39 J/m^3.
The negativity of this shell is pressure-only.
Provenance: `~/workspace/warp_two_engine/TWO_ENGINE_BALANCE_REPORT.md`.

**L-3 -- Isotropic addition theorem** [DERIVED; exact]
Adding an isotropic component (eps_i, p_i) to any anisotropic
state leaves Delta invariant: Delta_total = Delta_shell. An
isotropic source can shift pbar and eps only; it cannot create,
cancel, or reshape anisotropy. Evaluated at the EH-001 design
point, one real engine's isotropic stress scale is its total
internal pressure, p_add = B^2/(2 mu0) + 2 n k T = 1.027e7 Pa;
two engines: 2.05e7 Pa, against shell stresses of 2.49e39 Pa
(hoop demand) to 5.39e39 Pa (peak hoop stress) -- 32.1 to 32.4
orders short, depending on the comparison stress. A Lambda-like
canceller of <pbar> would need eps = 5.39e38 J/m^3
(8.98e47 x the observed dark-energy density), would leave Delta
untouched, and would add +0.156 M_J (wrong direction).

**L-4 -- EVENT HORIZON constitutive specification** [SPEC --
Brian's build material, coined 2026-11-13]
The material of the combined machine's cage and second engine
must be a body whose stress state satisfies, on the C3 window
[7.007, 22.997] m: (1) p_t(r) reaching -2.49e39 Pa of sustained
hoop tension over the outer half; (2) Delta(r) matching the C3
profile, +/- 3.36e39 Pa, sign-changing at r = 15.0 m --
anisotropy by architecture, since by L-3 no isotropic
constituent sum supplies it; (3) STABILITY OF THE BODY'S OWN
LAW: fundamental pulsation omega0^2 > 0 under the material
(Lagrangian) prescription of Sec. F / P0-10 applied to the
body's own constitutive law -- the pattern must stand because
the material carries it, not because anything outside holds
it. (Corrected 2026-11-13 after the Sec. M solve: this
condition originally demanded the anchored prescription,
following the old controls (+3.686e-4 anchored vs -8.560e-7
material-following, both computed for laws that are not the
body's own). With the composite law of Sec. M the material
reading is the stable one, +8.83e-4 / +9.45e-4, and the
frame-held (anchored) reading is unstable, M-5. A cage or
frame must therefore NOT be relied on to anchor the pattern;
the winding schedule eta_0(r) is part of the material
specification itself.); (4) equilibrium
closure under the anisotropic TOV equation of Sec. A with both
faces free (the test Sec. K's elastic solid fails); (5) all
sound speeds real and subluminal, 0 <= c_s^2 <= c^2 everywhere
(cf. P0-11); (6) passivity: no external holding power (the
active price is P0-12's 1.8e42 W, 31.5 orders over one core,
31.19 over two). Earth-layer build composition (Brian,
2026-11-13): body of carbon-fibre composite, lattice strands of
carbon nanotube fibre components -- realizes the architecture at
bench scale; the fibres stand 28.40 orders below condition (1).
Status: conditions (1)-(6) are a specification; since
2026-11-13 a candidate law meeting them at the constitutive
level exists (Sec. M), at stress scales 28.0-28.5 orders
beyond real materials, with no formation theory (R4 open).
The specification stands; the substance does not yet.

**L-5 -- Crystal resonance tuning** [ESTABLISHED theory; design
point ADOPTED 2026-11-08]
The 24 lattice crystals' delivery is tuned onto the plasma
core's resonances:
f_ce = e B / (2 pi m_e) = 27.99 GHz per tesla;
f_pe = (1/2 pi) sqrt(n e^2 / (eps0 m_e)) = 8980 sqrt(n[cm^-3]) Hz;
f_ci = Z e B / (2 pi m_i) = 7.63 MHz per tesla (deuterium).
At the design point (B = 5 T, n = 1e20 m^-3): f_ce = 140.0 GHz,
f_pe = 89.8 GHz, f_ci = 38 MHz (recomputed 2026-11-13: 139.96,
89.79, 38.13). One-line statement: resonance governs the
ABSORPTION EFFICIENCY of the crystal delivery; all delivered
energy remains positive and the shell's requirements are
untouched. Provenance: engine math addendum, 2026-11-07.

**L-6 -- Crystal delivery split** [DESIGN RECORD]
P_total = 57.9 GW = P_rings 34.7 GW + P_crystals 23.2 GW;
per crystal 23.2/24 = 0.967 GW. (The engine file's 0.965 GW
pairs with its 23.16 GW total; the exact split of 23.2 GW is
0.967 GW -- rounding note from the 2026-11-13 recheck.)
Spin-up: 173.7 GW x 10 s = 1.737 TJ = 3,474,000 capacitors at
500 kJ. Radiators for 5.79 GW waste at eps = 0.90:
A = P / (eps sigma T^4) = 277,000 m^2 (800 K), 113,500 (1000 K),
54,700 (1200 K) -- all recomputed 2026-11-13.

**L-7 -- Fork sensor integration (Amendment S-1)** [DESIGN
RECORD]
tau_fork = Q / (pi f) = 1.45 s at f = 440 Hz, implying
Q = 2004 (spec Q >= 2000; consistent). The TF-002 forks are
sensors in the EH-001 supervisory loop (crystal thermal-lock
setpoint trims, precession phase trims); they carry no power or
throttle role. Rechecked 2026-11-13.

**L-8 -- Plasma state at the design point** [ESTABLISHED]
p_plasma = 2 n k T = 3.20e5 Pa (n = 1e20 m^-3, T = 10 keV,
electrons + ions); p_mag = B^2/(2 mu0) = 9.95e6 Pa at 5 T;
beta = p_plasma / p_mag = 3.2%; Lawson n tau_E = 3.0e20 m^-3 s
at tau_E = 3.0 s. These are the real pressures inside the core
-- seven orders below even one engine's isotropic stress scale
of L-3, and 34 orders below the shell's hoop demand.
Recomputed 2026-11-13 (320,435 Pa; 9,947,184 Pa; 3.22%).

**Verification note (2026-11-13):** the anisotropic-TOV
equilibrium of C3 was recomputed as a residual check by finite
differences on the stored grid: median relative residual 7.6e-7, consistent
with the collocation record (median 1.43e-8, max 1.64e-6;
twin swap median 0.908 -- NOT an equilibrium). R6 margins
re-read: flat 68.748 orders; curved-geometry shifts
<= 0.0013 orders on record widths (F-37A stands). No tally
moved by this section; it collects, it does not re-judge.

---

## M. Fibre-composite constitutive solve (EVENT HORIZON candidate)

Computed 2026-11-13 at Brian's commission; independently
re-verified by Muse the same day (fit reconstructed from the C3
arrays and the P0 path: max relative deviation 1.8e-16;
sound-speed range recomputed exactly). Full record:
`~/workspace/warp_fibre_solve/FIBRE_SOLVE_REPORT.md`,
`FIBRE_NUMBERS.json`. No tally moved; the result is evidence for
Brian's ruling on R3.

**M-1 -- Composite shear law with manufactured natural state**
[DERIVED here; candidate law]
Delta = -mu_hat ln(eta / eta_0(r)) - F(r), with eta_0(r) the
per-element natural (eigenstrain) state set at manufacture by
the hoop-fibre winding schedule, F(r) >= 0 the tension-only
fibre contribution, mu_hat > 0 the matrix shear modulus.
One-line statement: the anisotropy is carried jointly by matrix
shear about a built-in natural state and by fibres that pull
and cannot push. Contrast Sec. K: the plain elastic law is the
special case eta_0 = 1, F = 0, and it fails.

**M-2 -- Evaluated fit on C3** [COMPUTED 2026-11-13]
Canonical mu_hat = 1.0e39 Pa: eta_0(r) in [0.1552, 51.29],
eta_0(a) = 1 exactly, eta_0(b) = 0.1552, smooth; F(r) in
[0, 3.364e39] Pa, F >= 0 everywhere; shear stored energy
0.28 x eps_peak. The sound-speed ceiling caps constant mu_hat
at min(eps + pbar) = 1.348e39 Pa. Fit exact by construction and
verified as such; admissibility (smoothness, positivity,
finiteness, fibre sign) is the content, not the algebra.

**M-3 -- Closure under eigenstrain** [DERIVED here]
The Sec. K closure failure ((J, eta)(b) = (1.60, 0.155) !=
(1, 1)) presupposes one global natural state. For a body whose
natural state is per-element, the replacement conditions are:
a smooth, positive, finite natural-state field; vanishing
total stress at both faces (met identically by the C3
profile); finite face natural states. The M-2 fit meets all
three. Residual stress in such a body is intrinsic; there is
no stress-free configuration to return to, and none is needed.

**M-4 -- Sound speeds of the composite** [COMPUTED 2026-11-13]
c_T^2 = mu_hat / (eps + pbar) (P0-11) in [0.0591, 0.742] over
100% of the shell at the canonical mu_hat -- real and
subluminal everywhere, the condition the elastic candidate
failed over 83% of the shell.

**M-5 -- Pulsation of the composite** [COMPUTED 2026-11-13]
Fundamental omega0^2 (geometrized) by shooting and collocation
on the record machinery (controls reproduced bit-for-bit:
anchored +3.6859225e-4, material-following -8.5604779e-7):
MATERIAL reading (eta_0 carried by the elements): +8.83e-4
(shooting, resolution-stable, nodeless) and +9.45e-4
(collocation, N = 128/192 converged) -- POSITIVE, and positive
across the admissible mu_hat window (+3.3e-4 at 3e38 Pa to
+1.00e-3 at the ceiling by collocation). FRAME reading (eta_0
held spatially by an external cage): NEGATIVE by both methods
(shooting lowest root -3.12e-3; collocation -1.81e-2,
N = 128/192/256 converged); holding price of the frame mode
1.06e44 to 2.55e44 W. A shooting sign change at mu_hat = cap
is classified a functional pole (eigenfunction amplitude
~1e41, no collocation counterpart at any resolution) and is
recorded openly in FIBRE_NUMBERS.json. One-line statement:
with this law the stability lives in the material reading --
the reverse of the prescription split that locked R3.

**M-6 -- Earth-layer variant** [COMPUTED 2026-11-13; FAILS]
The same formulas with Brian's Earth build composition at real
values (fibre term capped at 1e11 Pa, mu_hat at 1e11-1e12 Pa):
fibre supplies 3.0e-29 of the Delta demand (28.53 orders short
of the peak; 28.40 orders short of the hoop-tension figure of
record); the shear law then demands max |ln eta_0| = 3.364e28,
a natural state of e^{±3.36e28}, not a material state; its
pulsation degenerates onto the unstable material-following
control (-8.5604778e-7). The Earth layer realizes the
architecture only (data sheet Sec. 7 stands as written).

**Standing caveats (printed, not hidden):** the candidate's
scales (mu_hat ~ 1e39 Pa, F_max 3.36e39 Pa) stand 28.0-28.5
orders beyond real material scales; the eigenstrain move buys
no magnitude relief; no formation theory for eta_0(r) is
offered (R4 untouched); the bulk side is inherited from P0
unchanged. What M-1 to M-5 establish is constitutive: a written
law exists whose C3 equilibrium fits, closes, keeps sound
speeds physical, and is stable in the material reading.

---

## N. R4 under the fibre-composite law (Section M reassessment)

Drafted 2026-11-13 at Brian's commission ("fix R4 ... as tight a
formula as you can for the R4"). Computed with open-source tools
only (python3 / numpy / scipy). Full record:
`~/workspace/warp_r4_fix/R4_FIX_REPORT.md`, `R4_FIX_NUMBERS.json`.
No tally moved; this section is evidence for Brian's ruling on R4.

**N-1 -- What R4's blocker actually was** [COMPUTED 2026-11-13,
reproduction]
The 2026-11-06 blocker's numbers are Dev-Gleiser fundamentals at
Gamma1 = 5/3 of two equilibria that are NOT C3, under two
prescriptions that are NOT the Section M law: sin_shape under
DPZero (Eulerian delta-Pi = 0), omega_0^2 = -2.47055e-4 /m^2
(shooting; collocation N=128 -2.63272e-4), and bowers_liang under
its own constitutive prescription DBowersLiang(lambda = 5.25743),
omega_0^2 = -4.5818e-5 /m^2 (facefit shooting). Both reproduced
exactly in this reassessment, as were the evolution holds that
confirmed them dynamically (max|U| breach at tau = 150.0 m,
sin N=160; tau = 350.0 m, BL N=320). The C3 material-following
value -8.560e-7 /m^2 (DLagZero, Gamma1 = 4/3) is not an ancestor
of either number. R4's instability verdict was a verdict on the
candidate set {sin_shape, bowers_liang} under their own laws; C3
under its own (Section M) law was never tested. That is the gap
this section closes.

**N-2 -- Stability criterion under M-1, closed form**
[DERIVED here]
For an anisotropic equilibrium (eps, p_r, Pi = p_t - p_r, mu) the
fundamental radial mode is stable iff omega_0^2 > 0 in the
Dev-Gleiser problem with the composite law's material reading
(eta_0 carried by each element, Delta eta_0 = 0):
    delta-Pi = mu_hat xi' - [mu_hat (D_d + 3/r) + Pi'] xi
               - (E_f/r) w(r) xi,
    D_d = (4 pi r^3 p_r - 2r + 5 mu) / (r (r - 2 mu)),
with the standard traction-free boundary conditions
Delta p_r = 0 at both faces. The mu_hat xi' term is the restoring
channel the failed candidates lack: frozen/material readings set
its coefficient to zero, Bowers-Liang replaces it with a state
function, and the plain elastic law of Sec. K cannot fit the
equilibrium at all. A necessary causality condition on the same
law is mu_hat <= min(eps + pbar) over the shell (N-4).

**N-3 -- Evaluated stability of C3 under M-1** [COMPUTED
2026-11-13]
Canonical composite (mu_hat = 1e39 Pa, E_f = mu_hat, canonical
allocation): Gamma1 = 5/3 (the R4 evolution frame's matter
model): omega_0^2 = +1.20925e-3 /m^2 (shooting, two windows
agreeing to 1e-11 relative), +1.29341e-3 /m^2 (Chebyshev
collocation, N = 192); eigenfunction nodeless (0 nodes) -- it is
the fundamental, and it is positive. E_f = 0 bracket:
+1.02286e-3 (shooting), +1.11600e-3 (collocation). Gamma1 = 4/3
(the fibre solve's convention): +8.83013e-4 (shooting),
+9.45384e-4 (collocation N=128) -- the Section M values,
reproduced. Controls on the same machinery in the same run:
DPZero +3.6859225e-4 and DLagZero -8.5604779e-7 at Gamma1 = 4/3,
bit-identical to the record. Under its own law, the C3
equilibrium's fundamental is stable at both adiabatic indices;
the sign does not depend on the bracket, the method, or the
resolution.

**N-4 -- Formation: the path condition** [DERIVED here]
A quasi-static formation path is a continuous one-parameter
family of equilibria (eps_s, p_{r,s}, Pi_s, mu_s), s in (0, 1],
ending at C3, together with a material schedule
(mu_hat(s), eta_0^{(s)}(r), F^{(s)}(r) >= 0) of the M-1 form at
every stage, such that at every stage: (i) closure,
p_{r,s}(a) = p_{r,s}(b) = 0 with the anisotropic TOV residual at
integration accuracy; (ii) NEC, eps_s + p_{r,s} >= 0 and
eps_s + p_{t,s} >= 0; (iii) fit admissibility -- the P0-8 strain
path exists with J, eta > 0 and eta_0^{(s)} is smooth, positive,
finite with F^{(s)} >= 0; (iv) causality of the law itself,
c_T^2 = mu_hat(s) / (eps_s + pbar_s) in [0, 1] everywhere;
(v) stability, omega_0^2(s) > 0 under the stage's own M-1
material reading (N-2). Failure of any one condition at any
stage is a pinch; the path is verified only if all five hold at
every stage.

**N-5 -- Evaluated formation path** [COMPUTED 2026-11-14]
Family: eps_s = s eps_C3, mu_s = s mu_C3 on the fixed graded10
support [a, b] = [7.0072, 22.9965] m, sign-change law with
alpha(s) re-rooted for closure at every stage (alpha(1) =
0.250323, reproducing the stored C3 row to 9.3e-8 relative;
alpha falls monotonically to 0.00217 at s = 0.02; the s = 0.78
stage alpha = 0.14865 was recovered by the fast builder after
scan_law missed it). Three material schedules mu_hat(s) were
marched against the N-4 battery; fundamentals by the refined
shooter, arbitrated by facefit-ca.
- Path A, mu_hat = 1e39 Pa fixed: FAILS TWICE. Causality
pinches exactly: min(eps_s + pbar_s) sits at r = a and scales
with s, so c_T^2_max(s) = 0.742052/s and condition (iv) fails
for every s < s* = 0.742052. Independently, condition (v)
fails on 0.65 <= s <= 0.90 at mu_hat = 1e39 Pa (omega_0^2 from
-3.69e-2 /m^2 at s = 0.65 recovering monotonically to -5.7e-5
at s = 0.90; positive again at s = 0.925, +1.12e-3; edge
bracket (0.90, 0.925), with a spectrum reorganization noted
at s = 0.90625-0.9125, where both face functionals read the
lowest root at +1.35e-2).
- Path B, mu_hat = s x 1e39 Pa (co-grown): condition (iv)
holds identically (c_T^2_max = 0.7421 at every stage), but
condition (v) fails below its edge: stable at s = 0.85
(+2.51e-4), unstable at s = 0.84375 (-5.53e-4) and at every
refined stage below (s = 0.80: -5.03e-3; 0.65: -2.38e-2;
0.50: -3.07e-2; 0.30: -3.35e-2). Edge s_B* = 0.848 +- 0.003.
(Positive small-s readings in the first march on this path
were second roots inside a narrow scan window, corrected by
the refined evaluations.)
- (s, mu_hat) map: at fixed s in [0.65, 0.80] every causal
mu_hat <= min(mu_hat_C3, 1.348e39 s Pa) is unstable -- at
s = 0.65 even the causal cap mu_hat = 0.876e39 Pa gives
-3.69e-2 -- and omega_0^2 decreases as mu_hat grows at fixed
s there. A stable corridor exists at lower mu_hat, in a
resonance window that migrates and widens with s.
- Path C, explicit schedule through the corridor: VERIFIED
on s in [0.45, 1] at 13 stations, all five N-4 conditions at
every station. (s, mu_hat/1e39 Pa, omega_0^2 /m^2):
(0.45, 0.18, +6.65e-3), (0.50, 0.21, +6.78e-4),
(0.55, 0.22, +6.08e-4), (0.60, 0.35, +8.78e-3),
(0.65, 0.375, +7.89e-4), (0.70, 0.50, +1.027e-2),
(0.75, 0.50, +8.16e-4), (0.80, 0.50, +7.42e-4),
(0.85, 0.50, +6.82e-4), (0.875, 0.62, +7.68e-4),
(0.90, 0.90, +1.037e-3), (0.95, 1.00, +9.99e-4),
(1.00, 1.00, +8.83e-4). Worst margins on the verified
segment: stability min omega_0^2 = +6.08e-4 /m^2 at s = 0.55
(facefit-ca +6.082e-4, agreement to nine figures; keystone
(0.70, 0.50): facefit-ca +1.026972e-2 vs shooter
+1.026966e-2); NEC min = +6.06e38 J/m^3 at s = 0.45;
c_T^2 in [0.0276, 0.7811] (headroom 0.219, at s = 0.95);
closure |p_r(b)| <= 2.4e32 Pa, <= 1e-7 of the stage pressure
scale; eta_0 in [0.155, 100.6], F in [0, 3.364e39] Pa, strain
path J, eta > 0 at every station.
- THE PINCH: the corridor closes at s* in (0.40, 0.45). At
s = 0.40 the best-tuned mu_hat (0.14e39 Pa) gives omega_0^2 =
-1.6e-5 /m^2, a near graze, and at every sampled admissible
mu_hat for s <= 0.40 the fundamental is negative (best-tuned
values: -3.1e-3 at s = 0.35, -3.6e-3 at 0.30, -7.0e-3 at
0.25, -8.4e-3 at 0.20, -1.0e-2 at 0.15; ladders of 4-7 mu_hat
values per station along the corridor trend). Conditions
(i)-(iv) pass at the sub-floor stations sampled (batteries in
the s = 0.40-0.55 rows: NEC, fit admissibility and c_T^2 all
pass): condition (v), stability alone, is the pinch. In this
family a quasistatic formation path from the benign end does
not exist; the obstruction is located exactly at s* in
(0.40, 0.45), and the path above the pinch is verified
end-to-end. Collocation is unreliable on the stiff
intermediate backgrounds (it misses the negative mode at
s = 0.80 on both schedules, and its Path A s = 0.80 value
flips from -2.78e-3 at N = 128 to +1.49e-3 at N = 192);
facefit-ca arbitrates and agrees with the refined shooter
wherever both resolve the mode.

**N-6 -- Junction conditions along the path** [DERIVED here]
At every stage, at both faces: p_r = 0 (traction-free), the
interior at r < a is vacuum with mu(a) = 0, and the Darmois
conditions hold with no surface layer ([K_ab] = 0, S_ab = 0;
the static content of F-25, unchanged). In the evolution
machinery's discrete form the face value of Delta is the exact
control-volume average of the equilibrium Delta over the face
half-cell plus the M-1 law's live response (the frozen closure's
D_ends construction made live); at the built C3 state this
reproduces the target Delta to 1.2e-16 relative and the frozen
closure's node-0 residual (-1.225e-3 /m, N=160) to all digits.
Nothing crosses either face during formation: the faces are
material and traction-free at every stage, the Misner-Sharp
mass flux through a face is proportional to p_r at the face and
vanishes, and ADM(s) grows from 0 to 4.4997e27 kg by the bulk
growth the amplitude parameter s represents, not by influx.
The driven, dynamical arrival problem (criterion (a)'s second
half) is not exercised by a quasi-static path and remains open,
exactly as the 2026-11-06 build left it.

**N-7 -- Evolution-frame status** [COMPUTED 2026-11-13]
Inside the R4 evolution frame (Misner-Sharp, Gamma = 5/3,
face_zero boundary closure) with the M-1 law substituted as a
live closure on C3: the interior dynamics is stable (faces
pinned as a boundary control: 3000 steps, max|U| <= 5.7e-3,
max displacement 0.015 m; the frozen-Delta reading of the same
target is likewise calm, max|U| <= 8.3e-3). The free-face
persistence hold cannot be completed on this scheme for this
closure class: the face node's Delta self-response through the
half-cell strain is anti-restoring at the tension-sector face
with measured probe stiffness +0.96 /m per metre (outer face;
the compression-sector inner face is restoring, -0.52), a
grid mode with no continuum counterpart -- the Dev-Gleiser
spectrum of the same law is positive at every resolved mode
and grows like c_T^2 k^2. The scheme is therefore not a
convergent discretization of the composite law's boundary
dynamics, while its interior, and both static methods at both
Gamma1, are unambiguous. This is a limitation of the evolution
scheme for stretch-slaved closures at hard faces (its validated
closures, frozen and Bowers-Liang, have bounded face response);
it is not an instability of the equilibrium.

**N-8 -- Holding price under M-1** [DERIVED here]
P_hold = C_hold * gamma_0 (P0-12) with gamma_0 = c sqrt(-omega_0^2)
prices holding an UNSTABLE fundamental. Under M-1 the C3
fundamental is positive (N-3), so gamma_0 = 0 and the
constitutive holding price is zero: no active stabilization is
required by the fundamental mode, at either Gamma1. (The frame
reading's price, 1.1e44-2.6e44 W from the fibre solve, prices
holding eta_0 as a spatial field against the material's own
response; Sec. L-4 as corrected 2026-11-13 does not require
that reading. The 6.3e41 W figure of the 2026-11-06 build
priced the sin_shape/BL instability of N-1 and does not apply
to C3 under M-1.)

**N-9 -- Verdict split** [evidence for Brian's ruling]
(a) R4's stability blocker FALLS. The blocker of record
belonged to two equilibria that are not C3, under
prescriptions that are not the M-1 law (N-1). C3 under its
own M-1 law is stable at the fundamental at both Gamma1
(N-3: +8.83e-4 /m^2 shooting, +9.45e-4 collocation at 4/3;
+1.209e-3 / +1.293e-3 at the R4 frame's 5/3; eigenfunction
nodeless), corroborated by the evolution scheme's interior
dynamics (N-7), and the constitutive holding price is zero
(N-8).
(b) A formation path at the constitutive level exists only
above a pinch. In the amplitude family tested, the
quasistatic path from the benign end pinches at s* in
(0.40, 0.45) on condition (v) alone (N-5); above the pinch a
13-station path is verified end-to-end to C3, worst margin
+6.08e-4 /m^2. Formation in this family is therefore NOT
demonstrated. Other families (non-amplitude profile shapes,
a dynamical crossing of the unstable band) are untested, not
excluded.
Recommendation the evidence supports: (a) yes, (b) no -- R4
stays NARROWED, with its blocker renamed from "the
equilibria's radial instability at the fundamental mode" to
the formation pinch of N-5: intermediate amplitude-family
stages at s in (0.40, 0.45) are fundamental-unstable under
their own M-1 law at every sampled admissible mu_hat
(best-tuned margin -1.6e-5 /m^2 at s = 0.40). No tally move
is claimed in this section; the tally moves only on Brian's
seal. Standing magnitude caveat: all stresses are at the
1e39 Pa scale (mu_hat up to 1e39 Pa, Delta to 3.36e39 Pa);
no manufacturing route to such a material is known or
claimed, and nothing in this section changes that.

*End of compendium. Retired formulas (the 1.18 M_J floor derivation,
the thin-shell surface-layer formulas, the printed Eq.7 SL form, the
0.046c/0.069c boundaries) are documented in RETRACTIONS.md, not here.*

## O. NEC / quantum-inequality diagnostics toolkit (2026-11-20)

The diagnostic routines of `master_nec_qi_diagnostics.py` (implemented
2026-11-20 against Brian's pytest suite, 6/6 passing). Signature
(-, +, +, +), c = 1 in the relativistic routines. These are measurement
tools for the programme's central question — where, if anywhere, the
null energy condition fails, and what the quantum inequalities permit —
they move no verdict by themselves.

**O-1 Null residual (gate).** For a candidate null vector k,

    R(k) = g_{μν} k^μ k^ν,      valid null iff |R(k)| ≤ null_tol.

A NEC contraction is only reported as a NEC statement when the vector
passes this gate; a non-null vector is flagged, never believed.

**O-2 NEC contraction, 1+1D.**

    NEC(k) = T_00 (k^t)² + 2 T_0x k^t k^x + T_xx (k^x)²,
    violated iff NEC(k) < 0.

**O-3 NEC contraction, 3+1D spherical (t, r, θ sector).**

    NEC(k) = T_00 (k^t)² + 2 T_0r k^t k^r + T_rr (k^r)² + T_θθ (k^θ)²,
    residual likewise with g in place of T.

**O-4 Boosted observer energy density, 1+1D.** With observer
four-velocity u^μ = γ(1, v), u_μ = γ(−1, v), γ = 1/√(1 − v²):

    ρ_obs = T^{μν} u_μ u_ν = γ² (T^00 − 2 v T^0x + v² T^xx).

Checks: a null-like tensor (A, −A, A) returns the blueshift
A (1 + v)/(1 − v); at v = 0 the density reduces to T^00. |v| ≥ 1
raises.

**O-5 Worldline smear.** Along x = v t, proper time τ with
t = γτ, x = γvτ, Lorentzian sampling kernel of width τ_w,

    ⟨f⟩_wl = ∫ f(γτ, γvτ) K(τ) dτ / ∫ K(τ) dτ,
    K(τ) = 1 / (1 + (τ/τ_w)²),   τ ∈ [−τ_max, τ_max],

self-normalised (constants preserved exactly).

**O-6 Worldtube smear.** As O-5 with the field first averaged over a
spatial aperture ξ ∈ [−L_x/2, L_x/2] about the worldline point at each
τ. Converges to O-5 as L_x → 0 (verified at L_x = 0.02 against the
worldline to < 10⁻³ on the programme's test field).

**O-7 Spherical shell smear, 3+1D.** Average over
r ∈ [r_shell − L_r/2, r_shell + L_r/2] with weight 1 (linear measure)
or r² (volume measure), times the O-5 proper-time kernel;
self-normalised, so a constant field returns the constant under both
measures.

**O-8 SI quantum-inequality floor.**

    |ρ| floor magnitude = ħ / (c³ t_s⁴)

(energy density in J/m³, dimensionally Pa). Scaling is exactly
t_s^(−4): the floor at 1 ps stands 10⁴⁸ above the floor at 1 s. This
is the Ford–Roman class bound the R6 gate prices; it is a floor on
sustained negative density, not a source of it.

**O-9 Kernel-smeared series average.** Gaussian
K = exp(−t²/2τ²) or Lorentzian K = 1/(1 + (t/τ)²), each normalised by
its own integral over the supplied grid, so constants are preserved.

**O-10 Interface reconstruction.** Right-edge values q_{i+1/2} by
minmod and van Leer TVD limiters, Jiang–Shu WENO-5 and WENO-Z
(optimal weights 0.1 / 0.6 / 0.3; candidates
(2u_{i−2} − 7u_{i−1} + 11u_i)/6, (−u_{i−1} + 5u_i + 2u_{i+1})/6,
(2u_i + 5u_{i+1} − u_{i+2})/6). All four are exact on linear fields,
edges included (ghost cells by linear extrapolation).

**O-11 Modified wavenumber.** For centred first derivatives,
k̃/k = sin θ / θ (second order) and (8 sin θ − sin 2θ)/(6θ)
(fourth order), θ = k Δx; the fourth-order phase error is the smaller
at small θ (at θ = 0.1: ≈ 3×10⁻⁶ against ≈ 1.7×10⁻³).

# PART V — THE WARP PROGRAMME STATE (R1–R7)

## 5.1 The tally

**7 PASS (R1–R7) · 0 NARROWED · 0 FAIL.** R3 sealed 2026-11-13; R4
sealed by Brian 2026-11-15 ("Seal R4 — PASS") after the width-family
hunt found an end-to-end path (λ = 0.15 → 1.0, all ten stations pass)
and a dynamical crossing of the pinch band (growth ≤ 1.93×). Seal scope,
stated on its face: the seed below λ = 0.15 is untested; the ladder is
discrete (10 stations); the crossing is mode-amplitude evolution, not
full field dynamics; Γ₁ = 5/3 at the endpoints only; the material gap
is untouched by the seal.

## 5.2 The configuration of record (C3)

Graded profile sm8comp on the window [7.007, 22.997] m. ADM mass
**2.371 Jupiter masses** (m(b) = 4.4997×10²⁷ kg). Energy density peaks
at ε = 1.34394×10⁴⁰ J/m³ at 15.0 m. Radial pressure p_r ∈ [0,
+2.79×10³⁹] Pa — **never negative**; tangential pressure reaches
p_t = −2.48818×10³⁹ Pa from 16.775 m — **the shell's negativity is
pressure-only**. Mean pressure ⟨p̄⟩ = +5.39×10³⁸ Pa (coordinate) /
+4.38×10³⁸ Pa (proper). NEC minima stay positive: +1.348×10³⁹ (radial)
/ +1.296×10³⁹ J/m³ (tangential). Compactness peaks at 0.29458 at
21.82 m. Control cap (R5): β_cmd = min(β_raw, 0.0225), bracket (0.0225,
0.025] — Moon 57.0 s, Proxima 188.8 years at the cap.

## 5.3 The fibre solve and the material gap

M-1: Δ = −μ̂ ln(η/η₀(r)) − F(r), F ≥ 0 tension-only; canonical
μ̂ = 1.0×10³⁹ Pa. Material oscillation ω₀² positive
(+8.83×10⁻⁴ / +9.45×10⁻⁴, Γ₁ = 4/3), nodeless; the frame reading is
negative. The Earth-layer build (carbon-fibre composite body,
carbon-nanotube fibre strands) **fails** the shell's 2.49×10³⁹ Pa hoop
demand by 28.4–28.5 orders of magnitude; neutron-star crust fails it by
~10.7 orders. No known material carries the shell.

## 5.4 The cage negative-balance test (2026-11-15, complete)

Brian's claim — that the cage might supply the negative balance —
**fails on all three arms**: tension 28.40 orders short at the
carbon-nanotube cap; no coupling across the 1.50 m vacuum gap (the cage
shifts ω₀² by 1.66×10⁻¹⁴); radiosity redistributes only (0.940139 GW =
0.799118 relayed + 0.141021 absorbed); the Casimir density at the
3.07 m gap is −4.88×10⁻³⁰ J/m³, 69.44 orders below the shell's peak
need. The finale sentence of record: *"The cage balances the pattern's
light, carries honest tension, and hosts the only legal negative
energy in the machine — and all three together leave the bubble's one
great need, a negative energy density at the shell's scale, exactly
where it was: open."*

## 5.5 The open questions (the programme's own list)

1. **A negative-energy-density source.** A canceller at shell scale
   would need 8.98×10⁴⁷ times the observed dark-energy density.
   General relativity permits ρ < 0; quantum field theory rations it
   (the quantum inequalities, Part IV §I and §O). Three doors remain: a
   loophole in the bounds, quantum gravity, an experimental surprise.

   **Addendum A1 — 2026-11-20, the P<0 hunt** (run of record:
   `P_NEG_HUNT.md`; numbers `~/workspace/p_neg_solve/hunt_results.json`;
   priced with `master_nec_qi_diagnostics.py`). Geometry is not the
   obstacle: a consistent static solution exists with a Gaussian
   negative band carved into the C3-scale shell — ρ(15 m) =
   −1.656×10⁴⁰ J/m³, NEC violated in both null directions (radial
   −1.656×10⁴⁰, tangential −1.655×10⁴⁰ J/m³, κ = 0, band width 2 m,
   compactness ≤ 0.24). The quantum inequality is the wall, now
   measured: standing in the band (τ = 1 s), smeared ρ −1.656×10⁴⁰
   J/m³ against a floor of 3.9×10⁻⁶⁰ J/m³ — over by 4.2×10⁹⁹, about
   100 orders; crossing at 0.5c, over by 3.5×10⁶⁷, about 68 orders
   (a different quantity from F-37's 68.7 orders, which price the C3
   shell's own density). The floor reaches 10³⁹ J/m³ only at a
   sampling time of 2.5×10⁻²⁵ s. Best real source, Casimir:
   −4.3×10⁸ J/m³ even at a 1 nm gap — 30 orders short. Verdict:
   P < 0 as geometry, solved on paper; P < 0 as physics, NOT solved.
   No gate moves.

   **Addendum A6 — 2026-11-27, the QI loophole hunt** (run of
   record: `QI_LOOPHOLE_HUNT.md`; numbers
   `~/workspace/qi_loophole_hunt/qi_loophole_numbers.json`; controls
   `~/workspace/qi_loophole_hunt/controls.py` — A1's three exceedance
   factors, its Casimir ladder and the 2.5×10⁻²⁵ s crossing
   reproduced at machine precision before anything was extended).
   The first door of this question — a loophole in the bounds —
   mapped room by room: eight corners priced against A1's
   requirement (standing ρ = −1.656×10⁴⁰ J/m³). Sampler freedom
   SHUT, ~102 orders — the proven Ford–Roman (3/(32π²)) and
   Fewster–Eveson Gaussian (3/(64π²)) constants are *tighter* than
   this file's coefficient-1 floor (O-8), so the floor of record was
   the generous reading. Squeezed vacuum states SHUT, ~102 orders
   (the proven bound governs all states of the field). Curved
   spacetime and self-consistent cases SHUT, ~70 orders at the
   shell's own curvature scale; Pfenning & Ford's pricing (wall
   ~100 Planck lengths; a 100 m bubble ~ −6.2×10⁶² kg) stands.
   Casimir geometries beyond plates SHUT, 31.6 orders at a 1 nm gap
   (A1's "30 orders" was priced against 10³⁹ J/m³; against the
   requirement of record it is 31.6); a conducting sphere's Casimir
   energy is positive (Boyer 1968). Hawking-type fluxes SHUT — the
   density reaches shell magnitude only within ~1.4×10⁻⁴⁷ m³ at a
   ~5×10¹⁰ kg hole's horizon, 50.6 orders of volume short of the
   band, and not free-standing. Quantum energy teleportation and
   single boundaries SHUT, 46.6 and 31.6 orders. Quantum interest
   SHUT — the conjecture is proven in four dimensions (Ford &
   Roman 1999), and any pulse train's time-average fails by the
   same ~99.6 orders as the static band. One corner UNTESTED: a
   state-independent worldline QEI for self-interacting fields in
   four dimensions is unproven, and for the nonminimally coupled
   scalar the state-independent bound is disproven (Fewster &
   Osterbrink 2008) — but no construction in any interacting or
   nonminimally coupled model reaches the requirement, and the
   state-dependent bounds that exist still bind; what would test
   it is a rigorous bound, or one explicit state, for a 4D
   interacting model beating the ħ/(c³τ⁴) scaling. None of the
   eight corners is OPEN. Verdict unchanged: P < 0 as physics,
   NOT solved. No gate moves.

   **Addendum A9 — 2026-11-27, the Casimir family in full** (filed
   with the film THE WALL AND THE DEBT; every formula traced to the
   primary literature before it was recorded). The plate law used
   in this file (E/A = −π²ħc/(720d³)) is a limit, not the theory:
   the master formula is Lifshitz's (1956) — the free energy as a
   primed Matsubara sum over ξ_l = 2πk_BTl/ħ, reflection
   coefficients from ε(iξ_l) for both polarisations, real materials
   at finite temperature; the plate law is its perfect-conductor,
   zero-temperature limit. The geometry the experiments actually
   measure is sphere–plate, proximity-force approximation:
   F = −π³ħcR/(360d³). One atom against a wall is Casimir–Polder
   (1948): non-retarded −C₃/z³, retarded −3ħcα(0)/(8πz⁴). The
   force changes sign when a fluid's permittivity sits between the
   two bodies' at every Matsubara rung,
   ε₁(iξ) < ε₃(iξ) < ε₂(iξ) — measured: gold sphere / silica plate
   in bromobenzene, Munday, Capasso & Parsegian, Nature 457, 170
   (2009), tens of piconewtons; a sign flip of a boundary force in
   a liquid, not a reservoir of negative energy. Also in the
   family: the Casimir torque between birefringent plates
   (measured 2018) and the finite-temperature corrections, which
   grow in beyond ~1 µm gaps at room temperature. Filed for
   completeness of the §5.5 source hunt: no member of the family
   moves any figure in this file; the Casimir ladder of A1/A6
   stands (~32 orders short of the requirement), and the verdict
   is unchanged.

   **Addendum A10 — 2026-11-28, the Casimir engine's tightest
   holdable gap** (Brian's ruling: "Do it as tight as you possibly
   can and give me the numbers"). The fourth-power rebuild study
   found the binding limit on closing the plates is mount
   stiffness against snap-in, not force; the tightest-gap
   addendum re-derived the criterion (k > A·π²ħc/(60d⁵)) and found
   the formal stiffness boundary at 23.3 nm on the ideal law with
   the best catalogue aggregate (6×10⁹ N/m) — NOT adopted: it is a
   zero-margin point inside the record's flatness-forbidden zone
   (flatness floor 30 nm at the 100 mm aperture). **The tightest
   holdable gap is 30 nm, adopted by Brian's ruling as the bench
   design target** (filed as an amendment to the bench
   specification, §5.4 item 2), carrying the mount redesign
   (aggregate stiffness at least 6×10⁹ N/m) and the
   template-stripped-gold face specification. At 30 nm the bench
   reads: −535.0 J/m³, pressure 1,605 Pa, force 12.61 N per gap —
   **37.5 orders of magnitude short** of the requirement
   ρ = −1.656×10⁴⁰ J/m³ on the ideal law; in real gold,
   ≈ −105 J/m³, 38.2 orders short. **Both ship cavities stay at
   100 nm:** at 30 nm the room lining's pull would run to
   ≈ 8.03×10⁶ N (~820 tonnes) and the square-metre pull-in floor,
   2.14×10¹¹ N/m, stands ~36 times beyond the best catalogue
   aggregate. Stated plainly: this addendum changes no gate, no
   verdict, and no number of the first engine; it records the
   second engine's tightest working point and its honest distance
   from the requirement.
2. The plexiskin's direct-line 23.2 GW crossing — unpriced.
3. R4 seed formation below λ = 0.15.
4. Γ₁ = 5/3 along the whole ladder (sealed at the endpoints only).
5. The material itself (§5.3).

**Honest bottom line:** no warp engine exists with any known physics
or material. The bench demonstrator is real and buildable; the ship is
a complete, internally consistent design of record; the mathematics
programme's verdicts stand as computed.

## 5.6 Superseded figures — do not build on these

1.18 or 1.81 Jupiter masses (C3 is 2.371) · a shell pressure of
−1.45×10⁴ Pa at 17.455 m (p_r is never negative; p_t minimum is
−2.48818×10³⁹ Pa) · "eleven orders" as the fibre/shell gap (that
figure belongs to the neutron-star-crust ladder, ~10.7; the fibre gap
is 28.4) · the 0.9731 coverage figure (not verified; coverage is ship
1.0000 / bench 0.9703) · 296 lattice principals (correct: **297**).

## 5.7 External research notes — filed open, on Brian's order (2026-11-24)

Brian's standing instruction: keep the programme scientifically open.
The notes below record other teams' published work that bears on the
programme's wider field — computation for fusion and for chemistry,
and the confinement physics of the tokamak art. All are EXTERNAL:
none of these results was produced by this programme, none changes
any number, verdict or gate in this file, and each is filed with its
limits stated on its face.

**Addendum A2 — 2026-11-24, agent-designed quantum algorithms with
machine-checked proofs (Google DeepMind / Google Quantum AI).**
Source: Shirobokov, Jaderberg and colleagues, "Discovering formally
verified quantum programs with AI", arXiv preprint posted 2026-11-06,
revised 2026-11-09; not yet peer reviewed. Teams of language-model
agents wrote quantum algorithms inside the Lean theorem prover, so
every candidate circuit arrived with a machine-checked proof of
correctness and of its cost. Cost is spacetime volume: peak logical
qubits multiplied by T-gate count. Headline results, against the
authors' baselines built from the published literature:
inertial-confinement fusion stopping power — how fast alpha particles
lose energy in compressed hydrogen fuel — at 11.8 times lower cost,
with memory down from 5,650 to 4,338 logical qubits (an independent
analysis of the same circuit puts the spacetime-volume gain at 10.9
times); photochemistry 8 times cheaper; cytochrome P450 2.5 times;
one arithmetic routine (arcsin state loading) 290 times. Limits,
stated plainly: the fusion figure is the estimated cost of a quantum
circuit for a future fault-tolerant machine — nothing has run it, and
the authors themselves note it still demands far more than the first
error-corrected quantum computers are expected to offer. It is not a
reduction in the cost of classical fusion simulation, and it touches
neither the design point of Part II nor any gate of Part V. Filed as
method interest only: a machine-checked proof as the referee for
agent-found algorithms is the same discipline this programme applies
with its positive controls and sealed verdicts.

**Addendum A3 — 2026-11-24, VULCAN: gradient-free layered VQE
(Sorbonne Université / Qubit Pharmaceuticals).** Source: Nogueira,
Badreddine and colleagues, "Grow, Compress, and Perturb: A Hybrid
Quantum-Classical Pathway to Scalable Quantum Chemistry on Quantum
Computers", arXiv:2610.40561, first posted late October 2026;
preprint. VULCAN (Variational Upbuilding, Layered Compression,
Adaptive N-body perturbation) removes the step that makes adaptive
VQE expensive: instead of measuring Hamiltonian gradients on the
quantum device to rank candidate operators, it generates a short,
physics-informed operator pool classically, by a Variational Double
Bracket Flow, grows the circuit a full layer at a time, compresses
each layer with cheaper state-overlap measurements, and hands the
last of the accuracy to a classical GPU correction (stochastic
Epstein–Nesbet second-order perturbation theory). Results, in
noiseless statevector emulation up to 32 qubits: chemical accuracy at
5–20% of the measurement cost of batched ADAPT-VQE across hydrogen
chains, beryllium hydride and water — a cut of 80–95% — with operator
pools 4–25 times smaller; and for 32-qubit propene (C3H6), where
batched ADAPT-VQE did not reach chemical accuracy, a single VULCAN
layer plus the classical correction did. Limits, stated plainly: the
headline numbers come from classical emulation of a quantum device,
not from a large run on quantum hardware; an initial
proof-of-principle experiment on a Quantinuum System Model H2
trapped-ion processor is reported alongside; and the method trades
measurement budget against circuit depth, qubit count and classical
post-processing — the user chooses which resource is scarcest. It
concerns molecular electronic structure, not plasma and not the
shell; no number in this file moves. Filed as method interest: here
the measurement bill, not the chemistry, was the bottleneck — the
same shape of lesson as A2.

**Addendum A4 — 2026-11-24, a first-principles theory of the L–H
transition power threshold (EPFL Swiss Plasma Center).** Source:
De Lucca, Ricci, Labit, Stenger, Mancini and Tecchiolli, "Theory for
the Power Threshold of the L–H Transition in Tokamaks", Physical
Review Letters 137, 205101 (13 November 2026); peer reviewed. Since
the discovery of high-confinement mode (H-mode) on the ASDEX tokamak
in 1982, the heating power needed to cross from low confinement
(L-mode) into H-mode has been estimated from empirical scaling laws,
because no theory reproduced at once the threshold itself, its
minimum as a function of density, and its strong dependence on the
direction of the toroidal magnetic field. Using flux-driven
three-dimensional two-fluid simulations (the GBS code, solving the
drift-reduced Braginskii equations in diverted geometry) together
with analytic theory, the team shows that electromagnetic drift-wave
turbulence at the plasma edge spontaneously generates a sheared
E × B flow; past a critical shear, the flow tears apart the turbulent
eddies, outward transport collapses, and the plasma snaps into
H-mode. Finite collisionality breaks time-reversal symmetry in the
edge dynamics, which produces the field-direction asymmetry;
closed-form scaling laws follow for the threshold power on both
density branches, the density at the minimum, and the minimum power
itself, matching or exceeding the accuracy of the empirical ITPA
scaling. Forecasts: ITER requires at least about 43 MW of heating to
enter H-mode, against 73 MW installed — a comfortable margin; SPARC
requires about 26 MW against a 25 MW design target — a tight one.
Limits, stated plainly: this is a theory of the plasma edge,
supported against existing tokamak experiments; it is not a
demonstration of net fusion power, and its forecasts for burning
deuterium–tritium plasmas still await the machines themselves.
Relevance here is background only: the core of record in this file
is the spherical fusion-ball engine, not a tokamak — the tokamak
amendment of 2026-11-15 was reverted the same day on Brian's order.
No number, verdict or gate in this file moves.

**Addendum A5 — 2026-11-24, a heavy fermion state at a one-atom-thick
interface (University of Osaka).** Source: University of Osaka group
(senior author Shin-ichi Kimura), reported November 2026. A single
atomic layer of ytterbium–copper (YbCu2) was grown on a copper
crystal and studied with synchrotron light (angle-resolved
photoemission spectroscopy). Electrons confined in the atomic layer
hybridise with the freely moving conduction electrons of the copper
beneath, and the team directly observed a heavy fermion state at the
interface: electrons behaving as though their effective mass were
greatly increased, the signature of strong correlations between
localised and mobile electrons. Two distinct states were found —
one living mainly in the two-dimensional layer, and one extending
into the three-dimensional copper below — the second being the first
direct evidence of heavy fermion behaviour generated across such an
interface. Heavy fermion systems are a recognised route toward
unconventional superconductivity, and the result suggests material
interfaces can be used deliberately to create and control exotic
quantum states. Limits and relevance, stated plainly — Brian asked
directly whether this backs the engine's core-to-ring science, and
it does not: this is condensed-matter physics of electrons in a
cold solid, a different regime from this programme's 10 keV plasma
by many orders of magnitude; it says nothing about fusion, about
power flowing from a fusion core to a ring, or about the copper
ring's work as the Z conductor path, and it neither supports nor
undermines any claim in this file. Filed as background on interface
electron physics only: the general truth it rests on — that electron
behaviour at a boundary between two materials can differ from either
material alone — is established physics, and no more than that is
claimed for it here. No number, verdict or gate in this file moves.

---

---
[EXTRACTION NOTE — seam: the existing master file's 255 lattice part and its file index (master lines 4596-4701) stood here. Both belong to the lattice record and are omitted. The file resumes with the P<0 hunt addendum.]
---
## II.2 Addendum A1 standalone — the P<0 hunt

### MASTER_FILE_ADDENDUM_A1_P_NEG_HUNT.md

Source of record: `/home/hatch/workspace/your_files/MASTER_FILE_ADDENDUM_A1_P_NEG_HUNT.md`

----- BEGIN VERBATIM DOCUMENT -----

# ADDENDUM A1 (FILED 2026-11-20, on Brian's word) — The P<0 hunt, 2026-11-20

Status: FILED into the Master File §5.5 question 1 and noted in the
Part VII file index; the print PDF was re-issued the same day. Nothing
in this addendum changes a gate, a figure of record, or any verdict.

Source of every number below: `~/workspace/your_files/P_NEG_HUNT.md`
and `~/workspace/p_neg_solve/hunt_results.json` (run 2026-11-20),
priced with Brian's `master_nec_qi_diagnostics.py` (suite 6/6).

## Text to file under §5.5, question 1 (a negative-energy-density source)

Add after the existing question-1 paragraph, as a dated entry:

> **2026-11-20 — the P<0 hunt (run of record: P_NEG_HUNT.md).**
> Geometry is not the obstacle. A consistent static solution exists
> with a Gaussian negative band carved into the C3-scale shell:
> rho(15 m) = −1.656×10⁴⁰ J/m³, NEC violated in both null directions
> (radial −1.656×10⁴⁰, tangential −1.655×10⁴⁰ J/m³, κ = 0, band width
> 2 m, compactness ≤ 0.24). Einstein's equations permit rho < 0 freely.
>
> The quantum inequality is the wall, now measured. Standing in the
> band (τ = 1 s): smeared rho −1.656×10⁴⁰ J/m³ against a floor of
> 3.9×10⁻⁶⁰ J/m³ — over by 4.2×10⁹⁹, about 100 orders. Crossing at
> 0.5c: smeared rho −1.284×10³⁹ J/m³ against a floor of 3.6×10⁻²⁹
> J/m³ — over by 3.5×10⁶⁷, about 68 orders. The floor reaches
> 10³⁹ J/m³ only at a sampling time of 2.5×10⁻²⁵ s; quantum interest
> then demands repayment with interest. Best real source, Casimir:
> −4.3×10⁸ J/m³ even at a 1 nm gap — 30 orders short (−4.3×10⁻⁴
> J/m³ at 1 µm, 42 orders short).
>
> Verdict: P < 0 as geometry — solved on paper. P < 0 as physics —
> NOT solved. The three doors stand: a loophole in the bounds,
> quantum gravity, or an experimental surprise. Any future candidate
> gets priced by this pipeline before it is believed: build it
> consistently, NEC-check it, smear it, compare it to the floor.
> No gate moves.

## Filing note (for the person filing it)

- Do not confuse this with F-37 in Part IV. F-37's 68.7 orders price
  the C3 shell's own density against the bound; the hunt's ~68 orders
  price a carved negative band crossed at 0.5c. Different quantities,
  both of record.
- The one-pager `half_the_formula_onepage.png` / `.pdf` (2026-11-20)
  already names the Master File, Formulas A–O, and the P<0 hunt as the
  record. Filing this addendum makes that naming true inside the
  Master File itself; until it is filed, the hunt lives only in
  `P_NEG_HUNT.md` and `hunt_results.json`.
- On filing, re-issue the Master File PDF and note the addendum in the
  file index (Part VII). The post kit for the one-pager is
  `half_the_formula_postkit.md`.

----- END VERBATIM DOCUMENT -----

## II.3 The P<0 hunt — report of record

### P_NEG_HUNT.md

Source of record: `/home/hatch/workspace/your_files/P_NEG_HUNT.md`

----- BEGIN VERBATIM DOCUMENT -----

# THE P<0 HUNT — NEGATIVE ENERGY DENSITY AT SHELL SCALE
### Run 2026-11-20 · machinery: master_nec_qi_diagnostics.py (Brian's suite, 6/6) · numbers: hunt_results.json

## The target, stated precisely

Negative pressure alone is not the problem and never was: the C3 shell
of record already carries tangential pressure p_t = −2.48818×10³⁹ Pa,
and dark energy runs on P < 0. What the bubble needs, and what no known
physics supplies, is **sustained negative energy density, ρ < 0, at
shell scale (~10³⁹–10⁴⁰ J/m³), in a configuration that persists** —
priced against the quantum inequalities. That is what this hunt attacks.

## Method

Prescribe a spherically symmetric density profile — the C3-scale
positive shell (peak 1.34394×10⁴⁰ J/m³ at 15 m) with a Gaussian negative
band carved into it — plus a radial equation of state p_r = κρ. The
lapse then follows from the radial Einstein equation and the tangential
pressure from the conservation identity, so every candidate is a valid
anisotropic-fluid solution by construction, not a freehand sketch. NEC
contractions are evaluated with the diagnostics module (its null-
residual gate armed). Each surviving negative band is then priced with
the module's proper-time worldline smears against the SI quantum-
inequality floor, ħ/(c³τ⁴).

**Positive controls, all passing:** Minkowski (all stresses zero,
exactly); Schwarzschild exterior (lapse recovered to 1.6×10⁻⁵, radial
pressure to 1.1×10⁻¹⁸); prescribed mass function (density recovered to
5.1×10⁻⁷ relative). Two construction errors were caught and fixed
during the run — a freely prescribed lapse (inconsistent matter) and a
sign error in the lapse integration — both caught by the controls, not
by eye.

## Findings

**1. Geometry is not the obstacle.** Once the band depth exceeds the
base shell's own peak, a consistent static solution with
ρ(15 m) = −1.656×10⁴⁰ J/m³ exists, violating the NEC in both null
directions (radial −1.656×10⁴⁰, tangential −1.655×10⁴⁰ J/m³, κ = 0,
band width 2 m, compactness 2m/r ≤ 0.24 — no horizon tricks). Depths
of 10³⁹–10⁴⁰ J/m³ do not even overcome the base shell's positive
density at the centre. Einstein's equations permit ρ < 0 freely; they
were never the wall.

**2. The quantum inequality is the wall, and it is not close.** Pricing
the −1.656×10⁴⁰ J/m³ band with the module's own smears:

| Observer | Smeared ρ (J/m³) | QI floor (J/m³) | Exceeds floor by |
|---|---|---|---|
| Standing in the band, τ = 1 s | −1.656×10⁴⁰ | 3.9×10⁻⁶⁰ | **4.2×10⁹⁹ (≈100 orders)** |
| Standing, τ = 60 s | −1.656×10⁴⁰ | 3.0×10⁻⁶⁷ | 5.5×10¹⁰⁶ |
| Crossing at 0.5c (band 4.7 m FWHM) | −1.284×10³⁹ | 3.6×10⁻²⁹ | **3.5×10⁶⁷ (≈68 orders)** |

The floor reaches 10³⁹ J/m³ only at a sampling time of
**2.5×10⁻²⁵ s**: negative density at shell magnitude is legal only in
flickers of ~10⁻²⁵ s, and the quantum-interest principle then demands
repayment, with interest, in positive density. A wall that stands is
what a ship needs; a flicker is not a wall.

**3. The known physical sources are nowhere near.** Casimir energy
density between plates: −4.3×10⁻⁴ J/m³ at a 1 µm gap (42 orders
short), −4.3 J/m³ at 100 nm, −4.3×10⁴ at 10 nm, −4.3×10⁸ J/m³ even at
a 1 nm gap (30 orders short). Squeezed vacuum states obey the same
ħc/L⁴ scaling. The observed dark-energy density (~6×10⁻¹⁰ J/m³) is
positive-density with negative pressure — the wrong sign for this
need, at 49 orders too small besides.

## Verdict

**P < 0 as geometry: solved on paper — it was never forbidden.
P < 0 as physics: NOT solved.** The obstruction is not Einstein's
equations and not imagination; it is the quantum inequality, by
≈68 orders of magnitude in the most favourable reading (a fast
crossing) and ≈100 orders for a standing wall. This sharpens open
question 1 of the programme (Master File §5.5) with factors computed
by the programme's own diagnostics; it moves no gate. The three doors
stand as before: a loophole in the quantum-inequality bounds
themselves, quantum gravity, or an experimental surprise. Any future
candidate — from any source — gets priced by exactly this pipeline
before it is believed: build it consistently, NEC-check it, smear it,
compare it to the floor.

----- END VERBATIM DOCUMENT -----

## II.4 The QI loophole hunt — report of record

### QI_LOOPHOLE_HUNT.md

Source of record: `/home/hatch/workspace/your_files/QI_LOOPHOLE_HUNT.md`

----- BEGIN VERBATIM DOCUMENT -----

# THE QI LOOPHOLE HUNT — EVERY CORNER OF THE QUANTUM-INEQUALITY BOUNDS, PRICED
### Run 2026-11-27 · machinery: independent QI implementation, cross-checked against `master_nec_qi_diagnostics.py` (Brian's suite) · numbers: `~/workspace/qi_loophole_hunt/qi_loophole_numbers.json` · controls: `~/workspace/qi_loophole_hunt/controls.py`

## The requirement, stated once

The P<0 hunt (2026-11-20) established that geometry is not the
obstacle: a consistent static solution exists with a standing negative
band of **ρ = −1.656×10⁴⁰ J/m³** at 15 m (NEC violated in both null
directions, compactness ≤ 0.24), and that the quantum inequality (QI)
is the wall. This hunt attacks the wall itself. It takes the eight
assumptions and corners behind the QI bounds, one at a time, prices
each against the requirement above, and closes each with exactly one
verdict:

- **SHUT** — a proven bound applies; the shortfall is stated in orders
  of magnitude.
- **UNTESTED** — no bound is proven; what is unproven, and what would
  test it, is stated exactly.
- **OPEN** — a mechanism whose arithmetic actually reaches the
  requirement. (None was found. Had any corner claimed OPEN, its
  arithmetic would have been shown twice and flagged as a claim
  requiring independent re-verification, not presented as established.)

## Positive controls — hard gate, passed before anything was extended

The hunt's headline numbers were reproduced from
`hunt_results.json` with an independent implementation of the floor
|ρ| = ħ/(c³τ⁴) (FORMULAS.md O-8) and the plate Casimir density
−π²ħc/(720d⁴), and cross-checked against the diagnostics module's own
floor function:

| Quantity | This run | P<0 hunt | Rel. error |
|---|---|---|---|
| Floor, standing τ = 1 s | 3.913939×10⁻⁶⁰ J/m³ | 3.913939×10⁻⁶⁰ | 0 |
| Exceedance, τ = 1 s | 4.231185×10⁹⁹ | 4.231185×10⁹⁹ | 3×10⁻¹⁶ |
| Floor, standing τ = 60 s | 3.020015×10⁻⁶⁷ J/m³ | 3.020015×10⁻⁶⁷ | 0 |
| Exceedance, τ = 60 s | 5.483616×10¹⁰⁶ | 5.483616×10¹⁰⁶ | 1×10⁻¹⁶ |
| Floor, crossing 0.5c | 3.646698×10⁻²⁹ J/m³ | 3.646698×10⁻²⁹ | 0 |
| Exceedance, crossing | 3.520689×10⁶⁷ | 3.520689×10⁶⁷ | 0 |
| τ at which floor reaches 10³⁹ J/m³ | 2.501229×10⁻²⁵ s | 2.501229×10⁻²⁵ s | 0 |
| Casimir, d = 1 µm … 1 nm | −4.333753×10⁻⁴ … −4.333753×10⁸ J/m³ | identical | 0 |

All controls pass at machine precision. The base is verified; the
corners below stand on it.

## Verdict table

| # | Corner | Verdict | Shortfall |
|---|---|---|---|
| 1 | Sampling-function freedom | **SHUT** | ~102 orders (best sampler) |
| 2 | Squeezed vacuum states | **SHUT** | ~102 orders |
| 3 | Interacting vs free fields | **UNTESTED** | no 4D bound proven; no mechanism found either |
| 4 | Curved spacetime, self-consistent cases | **SHUT** | ~70 orders at the shell's own curvature scale |
| 5 | Casimir geometries beyond plates | **SHUT** | ~31.6 orders at a 1 nm gap |
| 6 | Hawking-type negative fluxes | **SHUT** | ~50.6 orders of volume; not a free-standing shell |
| 7 | Quantum energy teleportation; boundaries | **SHUT** | ~46.6 orders (QET); ~31.6 orders (boundary) |
| 8 | Quantum interest / pulse trains | **SHUT** | ~99.6 orders on any train's time-average |

**Seven corners SHUT, one UNTESTED, none OPEN.**

## Corner 1 — Sampling-function freedom: SHUT

The QI constant depends on the sampling function, so this is the
first place a loophole would live. It does not. The programme's floor
uses coefficient 1 — |ρ| ≤ ħ/(c³τ⁴) — which is *generous to the
shell*. The proven bounds are tighter:

- Lorentzian sampler (Ford & Roman, Phys. Rev. D 51, 4277 (1995);
  D 55, 2082 (1997)): ρ ≥ −3/(32π²τ⁴), constant 3/(32π²) =
  9.50×10⁻³. Floor at τ = 1 s: 3.718×10⁻⁶² J/m³; the requirement
  exceeds it by 4.45×10¹⁰¹ — **101.6 orders**.
- Gaussian sampler (Fewster & Eveson's general bound, Phys. Rev. D
  58, 084021 (1998): ∫g²ρ ≥ −(1/16π²)∫|g″|²; for the unit-normalised
  Gaussian, ∫|g″|² = 3/(4τ⁴), giving ρ ≥ −3/(64π²τ⁴), constant
  4.75×10⁻³): floor 1.859×10⁻⁶² J/m³; exceedance 8.91×10¹⁰¹ —
  **101.9 orders**.

The whole freedom of sampler choice is worth a factor of ~211 in the
constant, and it runs the wrong way: every proven constant is smaller
than the coefficient 1 the programme already grants. Two orders
bought at most, against a hundred owed. And for a *standing* wall the
sampling time is not a dial at all — the wall stands, τ grows without
limit, and the long-time limit of the same bounds is the averaged
weak energy condition: the indefinite-time average cannot be negative
at all. **SHUT, ~102 orders.**

## Corner 2 — Squeezed vacuum states: SHUT

Squeezed states are real negative energy, produced in laboratories.
They are also states of the same free field, so the proven QI applies
to them directly — no separate, weaker bound exists for them to hide
behind. The bound is a product bound: |ρ|·τ⁴ ≤ C·ħ/c³, with
C = 4.75×10⁻³ at best (corner 1), i.e. |ρ|·τ⁴ ≤ 1.86×10⁻⁶² J·s⁴/m³.
The requirement, standing for one second, is a product of
1.656×10⁴⁰ in the same units — **101.9 orders** over. Explicit
squeezed-state constructions in the literature approach this scaling;
none beats it, because the bound is a theorem about all states of the
field, squeezed ones included. At laboratory scale the densities are
single-photon densities: at λ = 1 µm, 2πħc/λ⁴ ≈ 0.20 J/m³,
transiently — some 41 orders below the requirement before duration is
even priced. **SHUT, ~102 orders.**

## Corner 3 — Interacting vs free fields: UNTESTED

This is the one corner where the honest verdict is that the theorem
is missing. Stated precisely:

**Proven.** State-independent QEIs for the free Klein–Gordon, Dirac,
Maxwell, Proca and Rarita–Schwinger fields, in flat and in curved
spacetime. QEIs for *interacting* theories in two dimensions: the
unitary conformal field theories (Fewster & Hollands, Rev. Math.
Phys. 17, 577 (2005)) and the massive Ising model — the first QEI for
an interacting theory with a nontrivial S-matrix (Bostelmann,
Cadamuro & Fewster (2015)). Adjacent null-averaged results proven in
full generality, interacting theories included: the averaged null
energy condition (Faulkner, Leigh, Parrikar & Wang, JHEP 09 (2016)
038; Hartman, Kundu & Tajdini, JHEP 07 (2017) 066) and the quantum
null energy condition for free fields and in general modular-theory
settings (Ceyhan & Faulkner (2020)). Those constrain null averages;
they are not the worldline QI a standing shell must answer.

**Not proven.** Any state-independent worldline QEI for a
self-interacting field in four dimensions. The Ising-QEI paper's own
introduction states the status as open. Sharper still: for the
*nonminimally* coupled scalar, the state-independent bound is not
merely unproven but false — Fewster & Osterbrink (J. Phys. A 41,
025402 (2008)) construct Hadamard states whose local averaged
densities are unbounded below. What survives there is a generalised,
state-dependent QEI, and it is still a nontrivial restriction: the
bound is of lower energetic order than the density itself, so the
deeper a state reaches, the harder the bound's own terms grow against
it.

**What would test it.** A rigorous QEI — or one explicit Hadamard
state — for a four-dimensional interacting model (λφ⁴, Yukawa, a
gauge theory) whose worldline-smeared density at fixed τ beats the
free-field ħ/(c³τ⁴) scaling; or a nonminimal-coupling construction
that sustains a macroscopic negative density against its
state-dependent bound and its own back-reaction. Neither exists.
Every interacting or nonminimally coupled model actually computed,
anywhere, respects the free-field scaling in practice.

**UNTESTED** — in the theorem sense only. This corner names an absent
proof, not a present mechanism: the count of candidate constructions
reaching the requirement is zero.

## Corner 4 — Curved spacetime and self-consistent cases: SHUT

QEIs in curved spacetime are proven (Pfenning & Ford (1997), for
static observers; Fewster & Smith (2008), absolute bounds). For
sampling times short against the local curvature scale they reduce to
the flat bound plus curvature corrections — curvature does not repeal
the bound; it annotates it. Priced at the shell's own scale: the
curvature time at 15 m is 15/c ≈ 5.0×10⁻⁸ s, and the floor there is
6.24×10⁻³¹ J/m³ — the requirement is **70.4 orders** over it.

Applied self-consistently, the bounds tighten rather than loosen.
Pfenning & Ford (Class. Quantum Grav. 14, 1743 (1997)) applied the
QI to the Alcubierre metric itself: the bubble wall must be on the
order of a few hundred Planck lengths thick (≈1.6×10⁻³³ m, against
the C3 band's 2 m — 33 orders of thickness the geometry does not
have), and a 100 m bubble then requires ≈ −6.2×10⁶² kg of negative
energy. The C3 band's own integrated negative energy is
9.36×10⁴³ J ≈ 1.04×10²⁷ kg equivalent — smaller than Pfenning &
Ford's figure only because the C3 shell is a different, static
geometry; the pricing that governs it is the worldline QI, and it
fails that by corner 1's hundred orders.

The one place curved spacetime genuinely sustains negative density
is next to a horizon (Boulware-type states). Its magnitude is set by
the curvature radius: reaching 10³⁹–10⁴⁰ J/m³ requires a curvature
radius of ≈ 7.5×10⁻¹⁷ m — the horizon scale of a ≈ 5.0×10¹⁰ kg black
hole — and the density lives only within about a radius of that
horizon (corner 6 prices the volume). At the shell's own 15 m scale
the same physics permits ~10⁻³¹ J/m³. **SHUT, ~70 orders at the
shell's curvature scale.**

## Corner 5 — Casimir geometries beyond parallel plates: SHUT

Changing the geometry changes the coefficient, never the scaling.
Every Casimir configuration carries local densities of order
ħc/L⁴ with geometry coefficients of order 0.01–1:

- Parallel plates at a 1 nm gap (the control value): −4.334×10⁸
  J/m³ — **31.6 orders** short of the requirement. (The P<0 hunt's
  "30 orders" was priced against 10³⁹ J/m³; against the requirement
  of record, 1.656×10⁴⁰, it is 31.6.)
- Granting an unphysical 0.3 nm gap: −5.35×10¹⁰ J/m³ — still 29.5
  orders short. Below ~1 nm the "gap" is inside the atoms of the
  plates; there is no geometry there to exploit.
- The sphere goes the other way: the Casimir self-energy of a
  perfectly conducting sphere is *positive*, E = +0.04618 ħc/a
  (Boyer, Phys. Rev. 174, 1764 (1968)) — geometry can flip the sign
  of the integrated energy; it cannot beat the local scaling.
  Sphere/plate and corrugated (lateral) configurations sit at the
  same ℏc/L⁴ with coefficients of order the plate value.

And a Casimir density exists only inside its gap volume, sustained
by the plates themselves — it is not a free-standing shell that
persists where a ship needs it. **SHUT, ~31.6 orders at the physical
limit.**

## Corner 6 — Hawking-type negative fluxes: SHUT

A black hole's evaporation carries a genuine negative energy flux
across its horizon. Priced as a shell source, it fails on place and
on volume, not on sign. For the near-horizon negative density to
reach the requirement, the horizon's curvature scale must satisfy
the same τ* = 2.50×10⁻²⁵ s of the controls, which fixes the hole:
mass ≈ 5.05×10¹⁰ kg, Schwarzschild radius ≈ 7.5×10⁻¹⁷ m, Hawking
luminosity ≈ 1.4×10¹¹ W (P = ħc⁶/(15360πG²M²), Hawking; Page, Phys.
Rev. D 13, 198 (1976), up to species factors of order unity),
evaporation time ≈ 1.1×10¹⁶ s. The region where the density is
anywhere near shell magnitude is a shell of about one radius around
that horizon: ≈ 1.4×10⁻⁴⁷ m³, against the C3 band's ≈ 5.65×10³ m³ —
**50.6 orders of volume** short. The flux is inseparable from the
hole (whose positive mass-energy is ≈ 4.5×10²⁷ J), it is defined for
infalling observers in the Unruh state, and no static observer can
hover where it is largest. It is a horizon phenomenon, not a
positionable building material. **SHUT, ~50.6 orders of volume.**

## Corner 7 — Quantum energy teleportation and boundary proposals: SHUT

Quantum energy teleportation (Hotta, Phys. Lett. A 372, 5675 (2008);
first realised on superconducting hardware by Ikeda (2023)) does
create a transient local negative energy density at the receiver.
Its bookkeeping is its verdict: the sender's injected energy always
meets or exceeds the receiver's extracted energy (E_A ≥ E_B), so the
protocol is never a net source, and the negative region it creates
is a QI-bound transient of the kind corner 2 prices. Its magnitudes
are microscopic: the demonstrated extracted energy is a fraction
(~0.115) of one coupling quantum — on superconducting hardware,
≈ 3.8×10⁻²⁵ J per operation. Priced as generously as the arithmetic
allows, with that whole energy compressed into (1 µm)³, the density
is ≈ 3.8×10⁻⁷ J/m³ — **46.6 orders** short, for microseconds.

Boundary proposals are the Casimir corner restated: a single
boundary's local negative density follows the same ħc/z⁴ scaling
(order the plate value at the same stand-off z), reaches
≈ 4.3×10⁸ J/m³ only within ~1 nm of the surface — **31.6 orders**
short — and exists only where the boundary is. Neither corner
produces a density that stands free of the apparatus that makes it.
**SHUT, ~46.6 orders (QET) and ~31.6 orders (boundary).**

## Corner 8 — Quantum interest: SHUT

The pulse-train idea — fire negative pulses, repay later — is the
one corner where the repayment rule is itself a theorem. The
quantum interest conjecture is *proven* for the massless scalar
field in two and four-dimensional flat spacetime, as a consequence
of the quantum inequalities (Ford & Roman, Phys. Rev. D 60, 104018
(1999)): a negative pulse must be overcompensated by a positive one,
by a factor that grows with the separation. But the train fails
earlier than interest: the QI bounds the smeared average of *any*
state, pulse trains included, so a train's time-average at τ = 1 s
is over the floor by 4.23×10⁹⁹ — the same ~99.6 orders as the static
band. A standing wall is the infinite-train limit of exactly the
configuration the bound governs. Between pulses the density is ~0,
so the "wall" would exist only as flickers, each at full magnitude
for at most τ* = 2.50×10⁻²⁵ s, each repaid with interest. A flicker
is not a wall. **SHUT, ~99.6 orders on any train's average.**

## Bottom line

The P<0 hunt left three doors: a loophole in the bounds, quantum
gravity, an experimental surprise. This hunt maps the first door,
room by room. Seven of its eight corners are shut by proven bounds,
with shortfalls from ~31.6 orders (Casimir, at the edge of what
matter allows) to ~102 orders (sampler freedom and squeezed states,
where the programme's own floor turned out to be the generous
reading). The eighth corner — interacting fields in four dimensions
— is genuinely untested: the state-independent bound is unproven
there, and disproven for the nonminimally coupled scalar, yet no
construction in any model reaches anywhere near the requirement,
and the state-dependent bounds that do exist still bind. Quantum
gravity and the experimental surprise were never this hunt's to
price; they stand where they stood.

**The verdict of record does not move: P < 0 as geometry, solved on
paper; P < 0 as physics, NOT solved. The wall is the quantum
inequality, and after this hunt its one unproven stretch is named
exactly — a state-independent worldline bound for self-interacting
fields in four dimensions. No gate moves.**

----- END VERBATIM DOCUMENT -----
# PART III — DESIGN MASTERS OF RECORD

The design documents of record, each in full: the engine release package, the fork specification, the Casimir family, the ship studies, the Tron documents, the heart release, and the lattice outline.

## III.1 EH-001 Rev E + A2 release package

### EH-001 release — README_BUILD.md

Source of record: `/home/hatch/workspace/your_files/EH001_ENGINE_RELEASE_2026-10-29_RevE_A2/README_BUILD.md`

----- BEGIN VERBATIM DOCUMENT -----

# EH-001 ENGINE — BUILD BUNDLE, REV E + AMENDMENT A2 (2026-10-29)

**This is the complete build-it package for the EH-001 bench demonstrator at the
current design of record.** It supersedes the 2026-10-28 Rev D bundle (kept
untouched as history). Everything needed to create the machine is here: the
engineering spec, the parts list, the firmware, the CAD, every number file, and
every checker — each checker must print **CLEAN** in a fresh unzip
(verification section below).

Licensing: CERN-OHL-S v2 (hardware) + CC BY 4.0 (documents) — see
`EH001_LICENSING.md`, © Brian Durgin 2026.

---

## WHAT THE MACHINE IS

A bench-scale demonstrator of the Event Horizon fusion-ball engine: a central
fusion-core sphere carried on **one** central base/pedestal — the only stand —
with three rings turning a full 360° about it in perpendicular planes, driven
in the design's cascade (core → copper → gold pair). The two gold rings are
**connected to each other** at shared polar axle hubs and precess as one pair.
24 lattice crystals are set **through the wall** of the gold rings — the
core-facing facet receives the beam, the outer facet emits it outward. A laser,
core reflector crystals, and thermally self-aligning beam geometry demonstrate
the sweep-and-coverage principle on the bench. Ship-scale numbers (57.9 GW
core, 23.2 GW to the crystals, Rev G ring diameters 25.00 / 29.91 / 36.61 /
42.86 m) are the design's headline scale; the bench unit is the labeled scale
model of that machine.

## THE DESIGN OF RECORD IN ONE PAGE

- **Geometry (Brian's directive, verbatim):** "the engines rings, spin 360°
  around a ball of fusion. The 2 rings are an XY Axis. The copper ring is at a
  z Axis which holds everything together." Layering, radially outward: fusion
  ball → **copper** (Z, inside) → **brass** (structural spine, into the core
  cradle R 158) → two **gold** rings (X and Y) outside.
- **Connected pair (Rev E):** golds joined at Z-pole crossings by shared polar
  axle hubs; δ₀ = 15°; common precession 28.56 RPM (= brass rate); golds
  37.5 RPM hub-locked; copper 30 RPM. Gyroscopic moment 6.03 N·m vs the
  12 N·m gate; hub gearmotor margin 7.33×.
- **Crystals (Amendment A2 — current):** 24 lattice crystals, 12 per gold
  ring, **through-wall mounted**: centroids on the tube centrelines (Y r 328,
  X r 384 mm); Ø17 mm port, rim-retained, indexed seats and PID seat heating
  carried over from Rev E. The through-wall port recovers the 22.9% of each
  crystal's outward sky that the Rev E inside-face socket occluded (now 0.0%).
  (Amendment A1's pole crystals were adopted, then **struck by Brian** —
  A1's own verification showed they covered nothing; the machine is 24
  crystals. A1 is included as history with its finding intact.)
- **Power / trim (solved):** phase peaks — warm-up 39.7 W, spin-up 48.5 W,
  locked 45.5 W, locked-worst (15 °C ambient) **50.3 W** vs the 60 W cap →
  **9.7 W margin**. Recuperation 87.3% (coil waste heat supplies the seat
  demand); trim heaters 15 W installed / 2.5 W at lock; crystal setpoint
  74.6 °C (upper turnover). Coil B = 0.42 mT @ 5 A. Bench beam hot windows:
  26 per 80 s, 0.18% duty (A2 stations; the Rev E inside-face figure of
  36 / 0.27% is superseded). Thermal walk-in 57.0 µm; alignment zero-crossing
  at 74.6 °C.
- **Coverage:** ship pattern 1.0000 (theorem C = cos γ_lo); bench 0.9703 —
  the gap is the two polar caps, i.e. the pedestal's shadow, stated openly.
- **Money / mass:**BOM**, 58 lines** (Rev D → Rev E
  A2); mass **141.64 kg**; base 800×800×20 steel, 100.5 kg ballast;
  tip margin 5.73×; worst clearance 7.6 mm.
- **Firmware:** Rev E sketch (`firmware/eh001_demo_controller_revE.ino`) —
  phase state machine, heater/drive interlock, dual PI seat loops, hub
  gearmotor control, laser interlock.

## BUILD ORDER

1. **Source parts against `docs/EH001_DEMO_PARTS_LIST_REVE.md` as amended by
   A2** — read the traps below *before* ordering anything.
2. **Base + pedestal** (spec §1–§2): 800×800 base, leveling feet, isolation
   pads, angular datum; tapered pedestal with the prime mover inside; core
   cradle R 158.
3. **Core assembly + copper ring** — sphere Ø 300 in the cradle; copper
   core-carried on Z.
4. **Brass spine** into the core assembly.
5. **Gold pair**: build both gold rings, fit the **through-wall crystal
   ports** (A2 §mount: Ø17 mm radial bore, rim rings both faces, indexed
   seats, heater on the outer rim), then join the pair on the shared polar
   hubs at the Z-pole crossings.
6. **Drive**: pinions (r 16.00 / 18.73 mm), hub gearmotor, cascade per §4.
7. **Electrical** (§7): tapped/segmented coil rewire, Litz option as specced,
   star grounding, shielded sensor runs, separate drive/logic rails.
8. **Firmware**: flash the Rev E sketch; configure the phase state machine.
9. **Bring-up = the T-series test protocol** (spec §10, extended to T21,
   plus A2's T15/T19 re-characterization): run in order; the trim, coverage,
   and alignment claims are only as good as these tests.

## TRAPS — READ BEFORE ORDERING OR ASSEMBLING

- **INA219 (parts line L17): the 0.01 Ω shunt variant is REQUIRED.** The
  common 0.1 Ω stock module saturates at 3.2 A and will silently misreport
  the 5 A coil current. Check the listing before paying.
- **The 100.5 kg base** (800×800×20 steel plate) generally needs local or
  freight sourcing — do not expect parcel delivery pricing.
- **Parts sourcing is the builder's** (Brian's standing call); this bundle
  orders nothing.
- **Rev D remains the fallback design** until a Rev E unit is built and its
  T-series run. Rev E originals are untouched by A1/A2; amendments layer on
  top, they do not edit history.
- Warm-up spread disclosure (spec §5.4/§12.5): the Rev E seat model and the
  math package differ ~15% on warm-up time; the package governs and the
  T-series gates it.

## THE HONESTY BOUNDARY (ONE PARAGRAPH)

The bench demonstrator demonstrates **geometry, rotation, field, and
control** — the ring cascade, the connected pair's motion, thermal lock, beam
alignment, and spherical coverage as measured quantities. In Brian's design
the tuned lattice crystals shape the warp bubble; the shaping is the
engineering, and it is real. The bubble itself requires ρ < 0 — negative
energy density — for which **no known source exists**: quantum inequalities
cap any such density orders of magnitude below the requirement (see
`docs/EH001_LITERATURE_AUDIT_BEAM_SWEEP.md`, whose verdicts bind this
package), and the swept light shell is a positive-energy (Vaidya) shell, not
a warp wall. Nothing in this bundle claims otherwise.

## VERIFICATION — EVERY CHECKER MUST PRINT CLEAN

From the unzipped tree (Python 3 + numpy):

| Checker | Location | Expected |
|---|---|---|
| checker_ship.py | numbers/ | PASS (ship ledger vs narration) |
| checker_annex.py | numbers/ | CLEAN — 110 checks (Formula Annex) |
| checker_beam_sweep.py | numbers/ | CLEAN — 83 checks (beam/sweep/sequence) |
| checker_power_scale.py | numbers/ | CLEAN — 82 checks (power scale) |
| checker_complete_engine.py | numbers/ | CLEAN — 36 checks (complete engine) |
| checker_gap_map.py | numbers/ | CLEAN — 23 checks (R1–R7 gap map) |
| checker_demo_revE.py | numbers/demonstrator/ | CLEAN — 136 checks (Rev E) |
| checker_demo_revE_a1.py | numbers/demonstrator/ | CLEAN — 26 checks (A1; its coverage NOTE is the finding, printed, not hidden) |
| checker_demo_revE_a2.py | numbers/demonstrator/ | CLEAN — 50 checks (A2 — current design) |

Notes: checkers are shipped **exactly as issued** (never edited for
packaging). Two of them also read their canonical source documents at the
author's home paths (`checker_ship.py` → the ship script/numbers, whose
copies are in `numbers/`; `checker_beam_sweep.py` → the beam math document,
whose copy is in `docs/`); all other paths are bundle-relative
(`numbers/demonstrator/` checkers read `numbers/beam_sweep_numbers.json`
via `../`, which this layout preserves). This bundle was itself verified by
unzipping to a fresh directory and running all nine checkers there — see
`MANIFEST.md`.

## WHAT'S INSIDE

- `docs/` — Rev E spec + parts list (MD+PDF), Amendment A1 (history, with
  its verification finding), Amendment A2 (current design), F-04 addendum,
  Formula Annex, Energy Path Addendum, Beam/Sweep/Sequence math, Complete
  Engine, R1–R7 Gap Map, Power Scale, Literature Audit, Rev G ship sheet,
  Rev E blueprint plate.
- `cad/` — demonstrator Rev E mesh (STL + OBJ, 223 parts), the build /
  animate / plate scripts that generate it. (A2 issues no separate mesh:
  the through-wall delta is carried by A2's spec and
  `crystal_positions_revE_a2.csv`.)
- `firmware/` — Rev E controller sketch.
- `numbers/` — every numbers file and checker, laid out so the checkers run
  in place; `numbers/demonstrator/` holds the Rev E / A1 / A2 checker sets
  with their crystal-position CSVs (Rev E 288 rows, A1, A2 288 rows at the
  through-wall stations).
- `MANIFEST.md` — file count, total size, and per-file MD5.

**LOCAL ONLY. Publishing requires Brian's separate go — it has not been given.**

----- END VERBATIM DOCUMENT -----

### EH-001 release — MANIFEST.md

Source of record: `/home/hatch/workspace/your_files/EH001_ENGINE_RELEASE_2026-10-29_RevE_A2/MANIFEST.md`

----- BEGIN VERBATIM DOCUMENT -----

# MANIFEST — EH001_ENGINE_RELEASE_2026-10-29_RevE_A2

Generated 2026-10-29. Design of record: Rev E + Amendment A2 (Amendment A1 included as history).

Verification: this bundle was unzipped to a fresh directory and all nine checkers were run there — every one printed CLEAN (ship PASS; annex 110/110; beam sweep 83/83; power scale 82/82; complete engine 36; gap map 23; demo Rev E 136/136; A1 26; A2 50).

**Files (excluding this manifest): 59**
**Total size (excluding this manifest): 6381577 bytes**

| File | Bytes | MD5 |
|---|---:|---|
| EH001_LICENSING.md | 2779 | 08f568251a516a3b16e02f39067d6697 |
| LICENSE-CC-BY-4.0.txt | 17403 | 03638a3800f18436a663806f35ce3604 |
| LICENSE-CERN-OHL-S-v2.txt | 12581 | a85b054656ead16985f30f03650942ad |
| README_BUILD.md | 9234 | 7062f6ca0c63f6d2355c255aaf35c01d |
| cad/animate_demo_revE.py | 10246 | d1e291e40c384a008fa7bac121c432c2 |
| cad/build_eh001_demo_revE.py | 22349 | 79a96fa8c29b63a649619b01173ae93d |
| cad/draw_plate_revE.py | 11804 | a778c6b7e25cb4a8d54c65de33dc28cd |
| cad/eh001_demo_revE.obj | 2141896 | 858c8584f36cbb8493c742ba6e406046 |
| cad/eh001_demo_revE.stl | 1907484 | b64534b80fb6e0accf6f6ffa12e7e817 |
| docs/ASSY_EH001_DEMO_RevE.md | 40370 | 6118cc7b1e8da62a7dfd156c8e220942 |
| docs/ASSY_EH001_DEMO_RevE.pdf | 32126 | 822b8be39e1b2aedbcfe6abbd1221198 |
| docs/ASSY_EH001_DEMO_RevE_A1.md | 6915 | 1d34b753a86efba2eedffc7ec9ee7bb8 |
| docs/ASSY_EH001_DEMO_RevE_A1.pdf | 6456 | aa37c3ac6d0ac2cd6563b616a876a038 |
| docs/ASSY_EH001_DEMO_RevE_A2.md | 18149 | e12e90fa43eb314865999d5a5e6dc0d8 |
| docs/ASSY_EH001_DEMO_RevE_A2.pdf | 15829 | 5bbb9b82708e7096262f1648ac3bfde7 |
| docs/ASSY_EH001_ENERGY_PATH_ADDENDUM.md | 7866 | e21aa06358b8e8c022a223b48dc16762 |
| docs/ASSY_EH001_ENERGY_PATH_ADDENDUM.pdf | 7405 | 0c666226ab6a7dec52eb7e6a21d621d6 |
| docs/ASSY_EH001_FORMULA_ANNEX.md | 21084 | 024207041f500f6f7af79adef29f872b |
| docs/ASSY_EH001_FORMULA_ANNEX.pdf | 19051 | 13a5d42f666bda6cfb4bab19e219ce40 |
| docs/EH-001_Rev_G_sheet.pdf | 47431 | c55081bb4196ebc2f8c4155ff69931de |
| docs/EH-001_Rev_G_sheet.png | 777936 | fbf34bf56ca15d11f0d795dee78aed04 |
| docs/EH001_BEAM_SWEEP_SEQUENCE_MATH.md | 24373 | b869b8817fd2b19d21ddbbd872292afb |
| docs/EH001_BEAM_SWEEP_SEQUENCE_MATH.pdf | 21076 | 7187fd9eaff70e1dda92558c0c7806a9 |
| docs/EH001_COMPLETE_ENGINE.md | 16557 | f16503d250cb62ea52aa16412386548b |
| docs/EH001_COMPLETE_ENGINE.pdf | 14686 | 9f6a1b403dc925cd4c3ea374cb6e5897 |
| docs/EH001_DEMO_F04_ADDENDUM.md | 2619 | ad69c42912d7cdd6594d17346eafd5e1 |
| docs/EH001_DEMO_F04_ADDENDUM.pdf | 3308 | 8d9fdda906aa2ae80f6937ecb9971896 |
| docs/EH001_DEMO_PARTS_LIST_REVE.md | 6588 | 1c98405fe98a39bb88740c77a1b2f3ff |
| docs/EH001_DEMO_PARTS_LIST_REVE.pdf | 5861 | 37cd750922fe55cc8585d5d015bcd39c |
| docs/EH001_LITERATURE_AUDIT_BEAM_SWEEP.md | 26648 | 0428469d200841a53ffc8cda01d3a8a6 |
| docs/EH001_POWER_SCALE.md | 12086 | 026e5bedafcd0268484b7d059ae21064 |
| docs/EH001_POWER_SCALE.pdf | 11406 | 87ea390cabf2926820eb1eb8bc65fd08 |
| docs/EH001_R1R7_GAP_MAP.md | 24139 | 8088c1e83f08ffe45935b8f0322e8ea6 |
| docs/EH001_R1R7_GAP_MAP.pdf | 21021 | 48f78b1761e0bca9c7692d14bcc7f5b4 |
| docs/eh001_demo_blueprint_revE.pdf | 36670 | de82ef0502cbb1edf5288e3f9c2ff464 |
| docs/eh001_demo_blueprint_revE.png | 791189 | 5543a0f5e79550ac766fa95902ab5978 |
| firmware/eh001_demo_controller_revE.ino | 19894 | 2d39068ebbd30ed94f367b5f4eb5eec8 |
| numbers/SCRIPT_SHIP.md | 11959 | 43335aaee27d62e8d402380ec6637b2a |
| numbers/annex_numbers.json | 5649 | 32fdce2448f8c52238bff4fa47e87264 |
| numbers/beam_sweep_numbers.json | 4212 | 71f8774002c1ba9436260443d892d64e |
| numbers/checker_annex.py | 15136 | adbd2859b4b166c7e25af9c464903275 |
| numbers/checker_beam_sweep.py | 14334 | 7332cd1da0eb418bf6f6959d3fb47d37 |
| numbers/checker_complete_engine.py | 5260 | 7cfa6884b39cfb8bc90a52007d6a9f4e |
| numbers/checker_gap_map.py | 3864 | a27d324f91ac67baea9ca4d8c409326c |
| numbers/checker_power_scale.py | 11101 | fb7dc3249d67c3d8edf1ee85cf148af4 |
| numbers/checker_ship.py | 3727 | 299b067dac15e26e5e62687fdef5868d |
| numbers/complete_engine_numbers.json | 2304 | 52fa3deeee5be69320e8fa48b40b4406 |
| numbers/demonstrator/checker_demo_revE.py | 36647 | d5ad91c61013aab4ed20c97761f30e3f |
| numbers/demonstrator/checker_demo_revE_a1.py | 16157 | d1471c65ffeab8f7b68dc14ba16b074a |
| numbers/demonstrator/checker_demo_revE_a2.py | 15872 | a08ba8616600e49850deec144f80e35e |
| numbers/demonstrator/crystal_positions_revE.csv | 7433 | d62c407020a96f1d2a11f6895af7683e |
| numbers/demonstrator/crystal_positions_revE_a1.csv | 708 | 1f83e995d69afff0b36c6eed9df18a7f |
| numbers/demonstrator/crystal_positions_revE_a2.csv | 13946 | f7560a615f4c4288fca29316d1064dc1 |
| numbers/demonstrator/numbers_demo_revE.json | 19585 | 3e71ba9cf35fa12ad1a1ace390a1d42e |
| numbers/demonstrator/numbers_demo_revE_a1.json | 3733 | 3858efaa3f81c64dd46ce508d7c19209 |
| numbers/demonstrator/numbers_demo_revE_a2.json | 4079 | 8ac2d0b016e505149565eac7a1371579 |
| numbers/gap_map_numbers.json | 2381 | e691f0e894bea3ce6500fa80440a3fdc |
| numbers/numbers_ship.json | 2555 | 6e6c68c10162dd25c9806ce83a379ecb |
| numbers/power_scale_numbers.json | 6420 | 1440e11ab58d42d061da322da9939024 |

MANIFEST.md itself is excluded from the table above (a file cannot carry its own hash). The ZIP's MD5 is reported with the bundle, not inside it.

----- END VERBATIM DOCUMENT -----

### EH-001 release — ASSY_EH001_DEMO_RevE.md

Source of record: `/home/hatch/workspace/your_files/EH001_ENGINE_RELEASE_2026-10-29_RevE_A2/docs/ASSY_EH001_DEMO_RevE.md`

----- BEGIN VERBATIM DOCUMENT -----

# ASSEMBLY EH-001 — BENCH DEMONSTRATOR, REV E

## The connected gold pair, engineered: shared polar hubs, common precession, the tuning package, and the 60 W trim solve

**Status: DESIGN OF RECORD for the bench demonstrator, superseding Rev D's gold mounting (Rev D retained as the fallback design until a Rev E unit is built and its T-series run).**
**Checker: `checker_demo_revE.py` — CLEAN, 136 checks** (independent recomputation from `numbers_demo_revE.json`; run it, do not trust this document).
**Companion files:** `EH001_DEMO_PARTS_LIST_REVE.md` (the 57-line BOM delta), `eh001_demo_controller_revE.ino` (firmware), `crystal_positions_revE.csv` (288 crystal coordinates), `build_eh001_demo_revE.py` + `eh001_demo_parts_revE.pkl` (CAD), `draw_plate_revE.py` (blueprint plate), `animate_demo_revE.py` (animation), `EH001_DEMO_F04_ADDENDUM.md` (open-source review note).
**Ship context:** the assembly this bench unit models is specified in `event_horizon_engine_math.md` and the Formula Annex; the energy path is the Energy Path Addendum's: core supplies, copper distributes, copper's heat thermally locks the lattice crystals, crystals deliver. This document is the BENCH machine only.

Conventions: every dimension in mm, every temperature in degC, every power in W, unless stated. Items tagged **[E]** are established engineering practice; **[D]** are derived in this document from stated inputs and recomputed by the checker; **[C]** are concept/design intent; **[S]** are Brian's design decisions of record. Evidence discipline follows the program standard: verdicts move on evidence, never by declaration.

---

## 0. WHAT REV E IS — DELTA SUMMARY

Rev E is Rev D with five changes, integrated as ONE machine (one spec, one numbers file, one checker — not layered addenda):

**0.1 The pair (Brian's decision, 2026-10-29) [S].** Rev D's independent brass-seat gold mounting is superseded. The two gold rings are joined at their Z-pole crossings by SHARED POLAR AXLE HUBS and spin as one coupled unit with COMMON precession. Brian's definition, verbatim from the record: "the two gold rings are connected to each other — joined at Z-pole crossings by shared polar axle hubs, spinning on each other as one pair with common precession." Everything the hubs need — kinematics as coordinates (S3), the drive rework (S4), the gyroscopic moment Rev D never computed (S4.3) — is engineered here. Finding F-04 of the open-source review (the connected pair was "rendered, not engineered") is cured by this document; see S13 and the separate addendum note.

**0.2 Interpretation note (stated once, plainly).** Rev D's gimbal FORKS remain — as support and nod. Their azimuth is the brass angle, so the forks impose the common precession mechanically exactly. What Rev E replaces is the independent seat-roller DRIVE: relative spin and phase now live at the pole hubs (S2, S4). The brass frame is lightened accordingly (seat-drive hardware deleted, −0.22 kg; fork pivot caps added back, +0.06 kg).

**0.3 The tuning package (amendment 1).** Indexed crystal seats with a matched-pair placement protocol (S6.1); per-ring PID seat heating at the crystals' upper turnover, 74.6 degC, with waste-heat recuperation as the primary heat source (S5); the rewire package — tapped coil, Litz option assessed honestly, star grounding, shielded runs (S7); the base as an instrument — leveling feet, isolation pads with a runout target, engraved datum, Hall-probe field-mapping grid (S6.3); the T-series extended to T21 (S10). The plasma/discharge core insert was considered and EXCLUDED on budget and high-voltage-near-sensors grounds (S12.6) — the core remains the coil-field vessel.

**0.4 The trim solve (amendment 2) — headline result.** The pair drive and the tuning package fit the 60 W PEAK budget with NO capability trimmed and no silent trims, by engineering the energy balance: the coil's waste heat is recuperated to the crystal seats as the primary thermal source, the PID heaters shrink to 2.5 W TRIM heaters, the drive is taken at its honest operating point, and the phases are scheduled so heater peak and drive peak never coincide. Phase peaks: **warm-up 39.7 W · spin-up 48.5 W · locked 45.5 W · locked worst case (15 degC ambient) 50.3 W → margin 9.7 W** (S5, checker-verified).

**0.5 Kinematics as coordinates (amendment 3).**The pair's motion is specified as frames, formulas, and sampled coordinates (S3), and the deliverable claims are computed FROM those coordinates: spherical coverage**0.9703**(bench; the gap is two polar caps = the pedestal's shadow), worst sampled clearance**7.6 mm** over the full pattern including the hub hardware. The complete BOM delta lands at (S11).

**0.6 The beam study (amendments 4–5).** CORE REFLECTOR CRYSTALS on the fusion ball + a bench laser form a phase-locked optical cavity path off the ring lattice crystals (S9). Alignment is specified at the HOT, locked state: thermal expansion walks the beam into alignment during warm-up (cold offset −57.0 um, by design). Hot alignment windows: **36 per 80 s, duty 0.27%** — discrete-phase closure (rotating-cavity/chopper behaviour), reported as a result. The return path beams OUTWARD; the 24 outward beams sweep a spherical shell (ship: R = 250 m, 23.2 GW, energy density **+9.85e-5 J/m3, positive** — a Vaidya light shell). The physics verdict is stated once, in S9.5 and S12.1, under the literature audit's labeling law: the arrangement is real engineering with real, computable effects; it is not a negative-energy source and not a warp wall.

**0.7 Alignment to the parallel packages.** Kinematics, coverage, boot sequence, and beam numbers are aligned to the standalone mathematics package EH001_BEAM_SWEEP_SEQUENCE_MATH (checker CLEAN 83/83) and to the literature audit EH001_LITERATURE_AUDIT_BEAM_SWEEP, whose corrections are applied throughout (OCXO setpoint at the UPPER TURNOVER, not the inflection point; heater-only authority rule; CTEs of record). Reconciliations and the two flagged items are listed in S13 — nothing was silently conformed.

**0.8 What did not change.** One central base/pedestal (the only stand); brass spine into the core cradle R 158; copper core-carried on Z; layering radii Cu 224 / brass 268 / gold Y 328 / gold X 384; sphere dia 300; base 800x800x20; coil B = 0.42 mT at 5.0 A; 24 lattice crystals, 12 inside each gold ring facing the ball; the 60 W peak discipline; the honesty boundary (S12.1).

---

## 1. DESIGN INPUTS (UNCHANGED FROM REV D UNLESS STATED)

Radii (centreline): copper 224, brass 268, gold Y 328, gold X 384. Tube: rings 28 dia; brass spine 36 dia. Sphere dia 300 (surface at r 150). Crystal seats: gems at r 306 (Y) / 362 (X) from C, tips 22 inboard of the tube centrelines. Base 800x800x20 steel (100.5 kg, structure + ballast). Sphere centre C at height CZ = 430 over the base top... measured from the base plate's top surface datum; base frame in S3.1. Prime mover: NEMA 23 in the pedestal drum. Controller: ESP32. Adapter: 12 V 10 A (120 W).

Rev E additions to the input set: hub geometry (S2), the thermal network conductances (S5.2), the CTE stack (S9.2), the beam geometry (S9.1), the pair pattern bands gamma_X in [14,22] deg and gamma_Y in [21,33] deg (carried from Rev D, now the pair's law).

---

## 2. THE PAIR ARCHITECTURE

### 2.1 Shared polar axle hubs

The pair's spin axes intersect along a single line through C: the HUB AXIS d (S3.2). At the two crossings where the gold tubes pass nearest that axis — the pair's poles — a hub assembly clamps BOTH tubes:

- **Collars** on each tube (56 mm long, bore 28.2 over the tube, split-clamp), aluminium, with brass thrust washers (5 mm) on both faces. The collar is the tube's local bearing seat: the tube spins inside it.
- **Offset bridge** joining the two collars of one hub: a web whose centreline is offset **28 mm in −d2** from the hub axis (d2 = the pair-frame direction of S3.2), 18 mm thick in d2, 52 mm along d. The offset is the design's answer to the pole choreography: the crystal seats, sweeping through the pole region on the inside of the tubes, pass the hub axis line on the +d2 side; the bridge stands clear on the −d2 side. Static clearance, bridge inner face to the nearest socket surface: **9.0 mm [D]** (checker, from inputs: 28 − 9 − 10). The full-cycle sampled minimum over all hub/statics pairs is in S3.5.
- **Friction pinions** rolling on the tube ODs at the contact stations of S4.1: r 16.00 mm on the Y tube, r 18.73 mm on the X tube, 12 mm face, steel, spring-loaded at 20 N normal force per pinion (friction drive; the slip behaviour is specified honestly in S12.5).
- **Bevel idler** between the two pinion shafts inside the bridge, 1:1 — the mechanical phase lock (S4.2).
- **Pilot arbor** on each hub pointing inward along −d from the bridge: tip at r 322 from C, 16 dia. It is the builder's phase datum (the arbor tip is the physical mark of the hub axis at assembly) and the pole-crystal option's mount (S3.6). Clearance, arbor tip to the indexed-seat envelope at the pole: **6.0 mm [D]**.
- **Anti-rotation link**: a light link (6 dia) from the bridge to the nearer gimbal fork cap, preventing the whole hub from slowly walking around the tubes under friction asymmetry, while imposing no moment about d (it is pinned at both ends, aligned to slide in the fork's plane).
- **Top hub** additionally carries the hub gearmotor (S4.2) on the bridge's outer face. **Bottom hub** is the passive coupler/guide: identical collars, bridge, pinions, and idler; no motor.

Both hubs together: 1.05 kg [D] (collars, washers, bridges, pinion hardware, outriggers, gearmotor). Hub hardware cost: BOM L41 + L42.

### 2.2 What carries what

- The **gimbal forks** (brass) carry the pair's weight path and impose precession: fork azimuth = brass angle (mechanically exact common precession), fork pivots nod through the gamma bands. Fork pivot bearings are sized by the gyroscopic moment of S4.3 — a Rev E computation Rev D never made.
- The **hubs** carry relative spin and phase: they are the only elements that touch both tubes as one mechanism.
- The **copper** remains core-carried; the **brass** remains cradle-carried; the pair's statics re-close through the forks into the cradle (S3.5, seat load 47.6 N per station vs the 100 N gate [D]).

### 2.3 Kinematic constraint (stated, per the brief)

The bevel lock constrains the pair: **the two golds run at the same RPM with a fixed relative phase delta0** (S3.3). Independent gold speeds are no longer available — that is the physics of the picture Brian chose, and it is a feature, not a defect: phase is a build constant (pinion keying), not a control loop. The control consequence is in the firmware assessment (S8): Rev C's independent gold tracking tests are replaced by pair tracking (T20).

---

## 3. KINEMATICS AS COORDINATES (amendment 3)

### 3.1 Frames

**Base frame B:** origin at the base plate's centre on its top surface; +Z up; +X toward the laser station; +Y toward the engraved 0 deg datum (base edge midpoint, S6.3). The sphere centre is C = (0, 0, CZ), CZ = 430.

**Precession frame P:** P = Rz(Psi) · B-axes, Psi = the pair's common precession angle = the brass angle (S2.2). Precession phase is measurable against the engraved datum via the brass index Hall pickup.

**Ring frames:** gold X frame = P · Ry(gamma_X); gold Y frame = P · Rx(gamma_Y). In its own frame, ring X lies in the YZ plane (tube points (0, R cos b, R sin b)), ring Y in the XZ plane ((R cos b, 0, R sin b)).

### 3.2 The hub axis from the ring normals

In the precession frame, the ring-plane normals are

    nX = (cos gamma_X, 0, −sin gamma_X),   nY = (0, cos gamma_Y, sin gamma_Y)

and the hub axis is their cross product, normalized:

    d = (nX × nY) / |nX × nY|

At band centres (Psi = 0, gamma_X = 18 deg, gamma_Y = 27 deg): d = (0.278, −0.436, 0.856), and the hub bridge centres (at ±356 along d from C) are

    HUB TOP    (99.0, −155.2, CZ + 304.7)
    HUB BOTTOM (−99.0, +155.2, CZ − 304.7)

The tube contact points sit at ±328·d (Y) and ±384·d (X) from C; the sampled table (S3.4) lists them per sample — its sample 0 (Phi = 0, gamma_Y = 32.78 deg) gives d = (0.264, −0.522, 0.811), hub-top Y point (86.4, −171.3, 696.0), hub-top X point (101.2, −200.6, 741.4). The table and CSV are the coordinates of record; this worked example is a hand-check of their construction, and the checker re-derives every entry (S13). The pair frame is completed by d1 = normalize(nY × d), d2 = d × d1; at gamma = 0 it degenerates cleanly to the base axes, which is the CAD home pose. The bridge offset of S2.1 is along −d2.

### 3.3 Motion laws (cycle phase Phi = copper revolutions)

    Psi(Phi)    = 2 pi · 0.952 · Phi                      (precession = brass)
    theta(Phi)  = 2 pi · 1.2495 · Phi                     (pair spin, of record)
    theta_X     = theta + delta0,   delta0 = 15 deg       (hub-locked phase)
    gamma_X(Phi) = 18 + 4 sin(2 pi · 0.13 Phi)   deg      (band [14, 22])
    gamma_Y(Phi) = 27 + 6 sin(2 pi · 0.19 Phi + 1.3) deg  (band [21, 33])

Rates at full speed: copper 30.0 RPM, precession 28.56 RPM, gold spin 37.5 RPM (37.485 by the slaved ratio of record; the 0.04% rounding is Rev D heritage and is absorbed by the hub drive's PI trim, S8).

### 3.4 Sampled coordinates

`numbers_demo_revE.json` carries a 12-sample table over one precession period (Psi = 0..330 deg in 30 deg steps): per sample, Psi, gamma_X, gamma_Y, both ring normals, the hub axis d, both hub endpoints, and all 24 crystal positions appear in `crystal_positions_revE.csv` (288 rows, base coordinates, mm). The checker re-derives every table entry and every CSV row from S3.3's laws (max deviation 0.05 mm, rounding) — a builder works from these coordinates, not from the pictures. The blueprint plate dimensions the hub endpoints in the front view.

### 3.5 Envelope and clearance (computed from the same coordinates)

Sampled sweep of the full pattern (golds AND hub hardware against every static part; the checker's sweep includes hub collar/bridge/pinion/arbor points on the S3.2 frame):

| Pair | Worst clearance |
|------|-----------------|
| gold Y vs statics | 10.0 mm |
| gold X vs statics | **7.6 mm** (the Rev D value, retained) |
| pair hubs vs statics | 22.3 mm (vs the control enclosure) |
| hub hardware vs copper / brass centrelines | 236.0 / 235.6 mm |

Crystal-to-core minimum over the cycle: the gems' tips stay at r 306−22 = 284 (Y) from C against the sphere surface at 150 — the static table of Rev D carries (min crystal-to-sphere 134 mm at the tip shell) [D]. Crystal-to-hub minima: S2.1 (6.0 mm arbor, 9.0 mm bridge, static at the pole; the sweep's hub rows bound the cycle). Pedestal-cone clearance: the Rev D cone argument is re-run on the pair's samples — the pedestal remains inside the unswept cone; worst sampled clearance 7.6 mm stands [D].

### 3.6 Spherical coverage (computed; the gap reported, not hidden)

Pointing coverage = the fraction of directions about C that the 24 inward crystal axes sweep over the full pattern (period integral — the audit's labeling form, not an instantaneous claim). Three computations agree:

- Closed form (math package theorem): C = cos(gamma_lo) with gamma_lo = 14 deg → **0.9703**.
- This checker, plane-criterion sampling of the S3 family: 0.9733 at 1.0 deg tolerance (the tolerance fattens the set slightly; it brackets the theorem value from above).
- This checker, direct axis sampling: 0.9510 — reported for honesty: it under-samples the continuous spin phase near the cap boundary and brackets from below.

**Coverage of record: 0.9703.** The gap is two polar caps of half-angle 14 deg about the support axis — precisely the pedestal's shadow: the bench machine cannot point a crystal axis through the stand it stands on. Ship pattern (gamma_lo → 0 afloat): 1.0000 (package).

**Pole-crystal option (assessed, NOT adopted).**The coverage theorem names three cap closures; the third — crystals ON the shared hubs, axes along ±d — was assessed as required: geometry (arbor-tip mounts exist, S2.1), wiring (through the hub slip path, L30 re-scoped), power (passive seats — no change to the S5 table; the pair's trim heaters do not extend to them), count (+2 crystals, on L8 basis, +0.06 kg).**Measured benefit: delta C = +0.0028 at dense sampling, 0.0000 at the checker's sampling — negligible either way**, because d already sweeps a 25–39 deg polar band that the rings cover. The caps close only via gamma_lo → 0 (the afloat ship pattern) or beam cones of half-angle ≥ 14 deg (not this machine's optics).**Recommendation on the numbers: do not adopt. Baseline remains 24 lattice crystals; the option is Brian's decision if he wants it for symmetry, not coverage.**

---

## 4. DRIVE (REWORKED)

### 4.1 The cascade, Rev E form

The prime mover still drives copper → brass exactly as Rev D (belt 3:1, rim 11.2:1, pinch idlers 0.952x): copper 30 RPM, brass 28.56 RPM. The brass angle IS the pair's precession (S2.2) — so the prime mover drives precession through the forks, and no separate precession drive exists.

The pair's SPIN is new: the top hub's gearmotor drives the pinion train. Pinions roll on the tube ODs at the pole contacts, where the local surface is at the ring centrelines' radii from the pair centre: contact radius = R (328 / 384). Ratio per tube = R / r_pinion:

    Y: 328 / 16.00 = 20.50        X: 384 / 18.73 = 20.50

The pinion radii were CHOSEN to make the ratios equal — that equality is what lets one shaft + a 1:1 bevel idler drive both tubes at one RPM (S2.3). Pinion shaft speed at full rate: 37.5 × 20.50 = **768.8 RPM**; pinion revolutions per copper revolution 25.61 (feedforward of record; PI trim absorbs the rounding, S8). Prime-mover torque margins: **7.5x at rated current, 4.8x at the set 1.8 A** [D] — improved from Rev D's 6.4x because the gold spin load moved off the prime mover onto the hub gearmotor (margin 7.4x on the pair's fast-ramp spin-up, power-conserving reflection, Rev D method). Precession inertia allowance 0.85 kg·m² is carried for the pair + hubs in the prime mover's reflected load.

### 4.2 The phase lock

The two pinions of a hub are coupled 1:1 by the bevel idler; both hubs' pinions roll on the same two tubes, so the bottom hub is dragged into the same lock. delta0 = 15 deg is set at build by pinion keying (the math package's hub-lock value) and verified by test T20 (sampled at the gold-Y index pulse, ±2 deg). A flex-shaft alternative was considered and rejected: its torsional wind-up under the S4.3 moment would degrade the lock; the bevel train's backlash budget (< 0.5 deg at the tube) is inside the T20 tolerance.

### 4.3 Gyroscopic moment (new computation)

The precessing pair carries angular momentum about both spin axes; the forks react a gyroscopic moment the Rev D design never sized for. From the design inertias (I_X 0.44, I_Y 0.30 kg·m²), tau = Omega_prec × L_total over the cycle:

    |tau| max = 6.00 N·m [D]  (fork-bearing sizing gate: 12 N·m — PASS)
    tau about the precession axis ≈ 0  (the precession drive does no gyroscopic work)

### 4.4 Drive efficiency (amendment 2, item 5)

The Rev D power table carried the stepper as a 24.0 W allowance. Derived at the operating point: I²R + iron/driver at rated 2.8 A = 17.1 W; at the SET current 1.8 A (torque still 4.8x margin) = **8.3 W** [D]. Hub gearmotor at its operating point: 3.1 W including pinion/bearing losses [D]. This operating-point honesty — not a capability trim — is where most of the S5 headroom comes from.

---

## 5. POWER + THERMAL ARCHITECTURE (amendment 2 — the trim solve)

### 5.1 The verdict (headline)

| Phase | Peak | Contents |
|-------|------|----------|
| Warm-up | **39.7 W** | coil at 5 A AS THE HEAT SOURCE (22.2 W) + trim heaters full (15 W installed) + dark electronics 2.5 W; drive INHIBITED |
| Spin-up | **48.5 W** | drive at the S4.4 operating point; heaters interlock-capped at 4.0 W trim |
| Locked (25 degC amb) | **45.5 W** | full motion + trim 2.5 W + laser 0.35 W |
| Locked (15 degC amb) | **50.3 W** | worst phase: trim 7.3 W |
| **Maximum simultaneous** | **50.3 W ≤ 60 W** | **margin 9.7 W** [D, checker] |

No capability was trimmed to reach this table. The three mechanisms are: recuperation (S5.2), operating-point honesty (S4.4), and phase scheduling with a firmware interlock (S5.4, S8 D1).

### 5.2 Waste-heat recuperation (the primary thermal source)

The design of record says the copper's heat thermally locks the crystals; Rev E engineers it literally. Thermal network (conductances W/K, design values in the numbers file): coil node Cu → brass (straps, 4.0), brass → seat structure (2.0), seats → ambient through insulation (0.40), parasitics Cu→air 0.037, brass→air 0.043. Seat node held at the S6.2 setpoint; solving the network at 25 degC ambient [D]:

    seat heat loss at lock        19.84 W
    recuperated (coil waste heat) 17.32 W   = 87.3% coverage
    trim heaters (residual)        2.52 W
    node temperatures: Cu 88.2, brass 83.3, seats 74.6 degC

Copper braid straps (L46) and the seat conduction path are the recuperation hardware; the seat insulation package (L45) sets the 0.40 W/K loss. The straps' conduction is sized so the brass node rides ~9 K below the copper node at full coil power — the gradient IS the pump.

### 5.3 Trim heaters (sized for residual + authority only)

Installed: 15 W total (both rings), as control authority and warm-up boost. Steady draw at lock: 2.5 W at 25 degC (duty 17%), 7.3 W at 15 degC (duty 48%), 0.1 W at 30 degC. **At 35 degC ambient the recuperation overshoots by 2.3 W** — a heater-only loop has no authority there (audit rule: setpoint must exceed max ambient; 74.6 vs 35 leaves authority only if the environment is controlled). **Bench ambient operating range is therefore specified 15–30 degC**; the 35 degC overshoot is a stated limitation (S12.4) with a named fix (a small PID vent) deliberately NOT taken in this revision.

### 5.4 Peak scheduling (firmware-enforced)

Boot sequence (the phases are state machine states in the Rev E controller, S8 D1):

    WARMUP (dark, misaligned) → seats reach the lock band on recuperated heat
      → THERMAL LOCK (crystals tuned AND beam mounts expanded into alignment, S9.2)
      → SPIN-UP (heaters capped at trim) → LOCKED (laser enabled, S9.3)

The interlock is arithmetic, not advisory: heater command is capped at the trim level whenever the drive is enabled, and the drive is inhibited during warm-up. Warm-up duration: the seat-node path-mass model gives 3710 s to the lock band; the math package's boot gate of record is t_lock = 3214.6 s — same scale, different node structure; the package value governs the sequence and the spread is flagged in S13.

### 5.5 Electronics (itemized in the numbers file)

Full operation 9.0 W (controller, drivers' logic, encoders, Halls, displays, lighting control); warm-up dark 2.5 W. Adapter headroom at the worst phase: 120 − 50.3 = 69.7 W.

### 5.6 Found-and-fixed: the coil cutout

Rev D's 40 degC bimetal coil cutout sat within ~3 K of the ring's modelled equilibrium under the recuperation design (36–43 degC) — a latent nuisance-trip Rev D never computed. Rev E re-specifies the hardware cutout at **110 degC** (predicted worst-case copper node 88.5 degC at 30 degC ambient; margin verified by the checker). L32 carries the re-spec at no price change.

---

## 6. TUNING PACKAGE + BASE AS INSTRUMENT (amendment 1)

### 6.1 Indexed crystal seats + placement protocol

Each of the 24 seats gets fine adjustment with a vernier/index scale and a logged setting (build record per seat: radial / tangential / measured offset):

    tilt        ±2.0 deg in 0.25 deg steps, vernier reads 0.05 deg
    radial      ±3.0 mm in 0.5 mm steps
    tangential  ±2.0 mm in 0.25 mm steps

Hub clearance was re-checked WITH the indexing hardware present: the seat envelope's max radius at the pole is r 316; the pilot arbor tip at r 322 clears it by **6.0 mm** [D].

**Placement protocol (required build record):** each crystal's resonant frequency is measured before installation (bench VNA sweep, L57); crystals are placed as **matched-frequency pairs opposite each other** on their ring; the as-built frequency map (24 entries, seat settings alongside) is a required deliverable of the build, feeding test T15.

### 6.2 Thermal tuning (OCXO discipline, audit-corrected)

Per-ring PID seat heating holds the seats at **74.6 degC — the crystals' UPPER TURNOVER** for AT-cut blanks specified for it (literature audit correction: the setpoint belongs at the turnover, NOT the inflection point; a blank not cut for a 70–85 degC turnover must be binned by test T15 and the setpoint re-issued). Expected fractional frequency stability ~1e-9 class (single-oven OCXO practice, Vig's table) **[E]**, labeled ESTABLISHED-pattern: the discipline is imported from oven-controlled crystal oscillator practice; the claim is the pattern's, verified on this machine only by T15/T18.

### 6.3 Base as instrument

- Fine-thread leveling feet (L50) + written leveling procedure: level to the datum face, verify with the runout rig, record.
- Isolation pads (L51) with a quantitative acceptance: **ring runout ≤ 0.5 mm TIR** by dial indicator, before/after pads (T17).
- Engraved angular datum (L52): 0 deg at the +Y base edge; precession phase is read against it.
- Hall-probe ports at 8 fixed, dimensioned stations on the base grid (compass + diagonals at r 320) = the field-mapping grid of S7.3, used with the probe wand (L53).

---

## 7. ELECTRICAL — REWIRE PACKAGE

**7.1 Tapped coil.** The 30-turn coil is tapped at 30/25/20/15 turns (terminal strip, L47): B at 5 A = **0.420 / 0.350 / 0.280 / 0.210 mT** [D], inductance ~0.41 uH at full winding (loop-stack approximation). The design point remains the 30-turn tap; the taps are the inductance adjustment the brief required, in stated steps.

**7.2 Litz option — assessed honestly.** Skin depth in copper at the 25 kHz drive PWM is 0.41 mm; the coil is DC-driven with PWM ripple, so the AC-loss benefit of Litz here is small and computed: ripple-only, ~0.03 W. Litz is an OPTION line (L3 note), excluded from the total and from the design point — recorded so the option is a decision, not an oversight.

**7.3 Field verification.** B verification is a before/after FIELD MAP on the S6.3 grid, compared against the Biot–Savart loop-stack prediction: criterion points 0.420 mT (centre), 0.320 (z ±100), 0.175 (z ±200); **test criterion ±10% at the criterion points** (T16). The prediction is computed from the same loop stack the checker uses.

**7.4 Wiring requirements (not aspirations).** Separate drive and logic rails (logic buck, L49); star grounding at the enclosure point; shielded sensor runs (L48); the **INA219 0.01 ohm shunt trap stays flagged** (L17): the common 0.1 ohm module saturates at 3.2 A and would misreport the 5 A coil.

---

## 8. FIRMWARE — REV E SKETCH ISSUED

Verdict: **the pair drive DOES need controller changes** — Rev D's carried Rev C firmware cannot run a phase-locked pair or the thermal phase machine. `eh001_demo_controller_revE.ino` is issued as a delta on the Rev C sketch (Rev D's carry). Deltas:

- **D1 — Phase state machine.** PHASE_WARMUP (dark: drive inhibited, coil forced to the 5 A heat profile, heaters full), PHASE_SPINUP (entered at thermal lock; heater command capped at 27% ≈ the 4 W trim cap of S5.4), PHASE_LOCKED (laser enabled, D5). SCRAM now also cuts hub, heaters, and laser; SCRAM reset returns to PHASE_WARMUP — the machine re-earns lock, it does not resume into it.
- **D2 — Seat-heater PI loops** (×2, one per ring) at the 74.6 degC turnover setpoint, thermistor feedback via ADS1115.
- **D3 — Hub gearmotor drive**: feedforward slaved to the copper index (pinion ratio 20.5; feedforward gain bench-calibrated) + PI trim.
- **D4 — Pair tracking replaces independent gold tracking.** Rev C's gold checks assumed independent drives. Rev E asserts the pair's physics: gold speeds equal within 1%; both at 1.2495× copper within 3%; hub phase theta_X − theta_Y = 15 ± 2 deg sampled at the gold-Y index.
- **D5 — Laser interlock**: the diode is enabled only in PHASE_LOCKED with tune-lock confirmed.

Acceptance thresholds in the sketch equal the spec's gates (speed windows ±3%, phase window ±2 deg) — firmware and checker assert the same numbers.

---

## 9. BEAM-REFLECTOR STUDY (amendments 4–5)

*Terms. BEAM: the bench laser (ship analogue: the delivered crystal channel). CORE REFLECTOR CRYSTALS: the new element — reflector crystals mounted ON the fusion ball, distinct from the 24 ring lattice crystals (naming note: this is the working name in this spec; Brian may coin his own). RETURN PATH: core → core reflector → ring lattice crystal → outward. INTERFACE: ship scale, the bubble-wall boundary surface of the architecture; bench scale, the core's optical boundary — the bench arrangement is an ANALOGUE of the ship geometry, stated as such.*

### 9.1 Beam-path geometry and alignment windows

Bench layout: laser diode at (150, 0, CZ) on +X, beam along +X; six core reflector crystals at the sphere's ±X/±Y/±Z surface stations. The rings MOVE, so the path closes only when a ring crystal crosses the beam within the capture half-width (9 mm at the crystal shell). Computed on the S3 coordinates at HOT geometry (S9.2):

    alignment windows: 36 per 80 s; duty cycle 0.27% [D]

The path closes at discrete phases only — the arrangement is a rotating cavity / chopper, not a continuous cavity. Windows cluster on the ~6 s beat of the spin/precession phase difference. This is reported as the result the geometry gives; the core-crystal placement (the +X station drives the primary path) is the placement that maximizes the window count for a single fixed beam.

### 9.2 Thermal self-alignment (alignment at temperature)

Alignment is specified at the HOT, locked state — never at cold assembly. The beam-path mount stack (copper strap 40 mm, brass arm 60 mm, carbon-steel post 30 mm; audit CTEs of record: Cu 16.5, brass 19–19.9, C-steel 11.7, ×1e-6/K) grows, cold → lock (delta T 49.6 K):

    stack coefficient beta_th   2.181 um/K
    total stack growth          108.2 um
    beam walk (differential)    57.0 um → cold offset designed −57.0 um

so heating WALKS THE BEAM INTO ALIGNMENT as the machine reaches lock; the hot residual target is ≤ 10 um (the package's align tolerance), gated empirically by test T19 — on the bench, the walk-in is directly observable, and it is a first-class acceptance test, not a curiosity. The cold state is a survival case, not an operating case (audit rule). Cross-check against the math package: its mount stack gives delta_cold 106.7 um with brass at 19.0e-6/K vs this spec's 19.5e-6/K — both inside the audit's published brass range; the 1.5 um difference is inside the T19 gate and is recorded in S13, not hidden.

### 9.3 Cavity and pressure numbers (both scales) [D, checker]

| Quantity | Bench | Ship |
|----------|-------|------|
| Mirror assumption R | 0.95 | 0.999 |
| Finesse F (audit form, equal mirrors) | 30.6 | 1570 |
| Buildup F/pi | 9.7 | 499.7 |
| Cavity length / ringdown | 0.156 m / tau = Q/omega0 (1/e ENERGY lifetime) | — / package |
| Radiation pressure per bounce | 3.3e-11 N (5 mW, bookkeeping) | 6.44 N per crystal |
| Integrated force | — | **154.5 N** (23.2 GW reflected once, F = 2P/c) |
| Boot timing | t_lock 3214.6 s → t_align 3363.4 s at 74.6 degC → cavity +23 ns (package) | — |

### 9.4 The outward sphere

The ring crystals' return path beams OUTWARD. The 24 outward beams, sweeping with the precession, trace a spherical shell — Brian's sphere — computed with the S3.6 coverage machinery (the shell's coverage over one period follows the same cos(gamma_lo) form; ship pattern closes it fully). Ship scale, anchored to the program ledger: shell radius R = 250 m (the warp bill's shell), shell power = the crystals' delivered channel 23.2 GW (0.965 GW per crystal — the outward sphere is where the delivered channel goes):

    shell flux            29,539 W/m2
    shell energy density  u = +9.85e-5 J/m3   (POSITIVE — a Vaidya shell of light)
    integrated pressure   from S9.3: 154.5 N over the bounce cycle

Bench analogue: the demonstrator's beams sweep a 0.5 m target shell (L56): flux 1.59e-3 W/m2, u = 5.31e-12 J/m3, total force 3.34e-11 N — a geometry demonstration at eye-safe levels (S9.6), nothing more claimed.

### 9.5 Physics verdict (stated once, program standard)

What the arrangement provably does: resonant energy concentration in a phase-locked cavity riding the pair's motion, real radiation-pressure forces (computed above, small at bench, bookkeeping at ship), thermal self-alignment, and a swept spherical shell of beamed energy. What it does not do: **the beam's stress-energy is positive on every bounce (F = 2P/c is a positive-energy flux doing positive pressure work); the outward sphere is a Vaidya positive-energy shell; assessed against the quantum inequalities (Ford & Roman; Pfenning & Ford) exactly as the candidate reviews were, neither the cavity nor the sphere is a negative-energy source or a warp wall — the gap from the shell's +9.85e-5 J/m3 to the wall's requirement is ≈ 48 orders of magnitude with the wrong sign.** Per the literature audit's labeling law, no text in this program presents them as one. The engineering stands on its own merits; the bubble question keeps its standing boundary (S12.1).

### 9.6 Bench implementation + safety

Laser: 635 nm, 5 mW, **Class 3R**, electrical draw 0.35 W, carried in the S5 phase table (LOCKED only, firmware D5). Design constraints: beam path enclosed at the core station where practicable; no specular path at standing eye height; the target screen is the beam's normal terminus; the walk-in test T19 is run with the enclosure closed. The demo is an alignment/resonance demonstration: windows observable as flashes on the screen as the pair turns (0.27% duty — brief, periodic, and visibly phase-locked to the pair).

---

## 10. TEST PROTOCOL (T-SERIES, EXTENDED)

Rev D's T1–T14 carry unchanged. Rev E adds:

| Test | Content | Criterion |
|------|---------|-----------|
| T15 | Crystal f-vs-T curves per ring; turnover binning | CHARACTERIZATION + binning gate: blanks must show an upper turnover inside 70–85 degC to fly the 74.6 setpoint |
| T16 | Field map vs Biot–Savart prediction (S7.3 grid) | ±10% at the criterion points |
| T17 | Runout before/after isolation pads (dial indicator) | ≤ 0.5 mm TIR after pads |
| T18 | Thermal lock hold: setpoint hold + heater duty logged | hold ±0.5 K over 30 min; duty ≤ 60% at 25 degC ambient |
| T19 | Beam walk-in: cold offset measured, hot residual measured | hot residual ≤ 10 um |
| T20 | Pair phase lock: theta_X − theta_Y at the Y index | 15 ± 2 deg; speeds equal within 1% |
| T21 | Shell-sweep: outward beams on the 0.5 m screen over one period | CHARACTERIZATION (coverage picture vs S9.4) |

---

## 11. BOM DELTA (SUMMARY — FULL TABLE IN THE PARTS LIST)

Rev D → **Rev E**. Changed lines net (bearings +6, Halls +2, wiring +5, filament +2, slip rings +6, cradle +4, friction kit −4 — the only removal: the gold seat rollers). New lines L41–L57: pair hubs + gearmotor; tuning package; base-as-instrument; bench optics + field gear. Mass: 139.8 → **141.6 kg**; tip margin**5.73x** (100 N push case) [D]. Full line-by-line table: `EH001_DEMO_PARTS_LIST_REVE.md`.

---

## 12. LIMITATIONS (HONEST, COMPLETE)

**12.1 The standing boundary.** The tuned crystal pair sweeping its full pattern is the bubble-shaping arrangement BY DESIGN [S/C]; shaping is the engineering. Bubble formation itself requires rho < 0, for which no known source exists — the sealed program tally stands (S9.5 states the beam/sphere case specifically). Nothing in this revision changes, or claims to change, that boundary.

**12.2 Bench pattern vs ship pattern.** The bench pair runs the cone pattern (gamma floors 14/21 deg imposed by the fork hard stops and the pedestal); the ship pattern is the full gyroscopic sweep (coverage 1.0000). The bench coverage gap (S3.6) is the price of standing on a table, and it is measured, not assumed away.

**12.3 Friction-drive slip.** The hub pinions are friction drives: under shock or contamination they can slip, and slip breaks the phase lock silently until T20's sampling catches it (the firmware samples phase every Y-index pass, so detection latency is one gold revolution; response is a controlled re-phase at the next WARMUP). A toothed alternative was rejected for this revision (tooth mesh at the pole crossing collides with the seat-pass choreography); the slip behaviour is accepted and instrumented, not denied.

**12.4 Ambient range.** Thermal authority holds for bench ambient 15–30 degC (S5.3). Outside it: below 15 the trim duty rises toward the 60% T18 gate; above 30 the recuperation overshoot defeats heater-only control. The 35 degC case is named, quantified (−2.3 W), and left as a limitation with a known fix not taken.

**12.5 Thermal-model spread.** The seat-node warm-up model (3710 s) and the math package's boot gate (3214.6 s) differ by ~15% — different node structures, both stated; the package value governs the sequence (S13).

**12.6 Plasma exclusion.** A plasma/discharge core insert was considered for the core and EXCLUDED on Brian's acceptance of the recommendation (budget; high voltage near the sensor runs). The core remains the coil-field vessel. Recorded so the record shows it was considered and declined, not overlooked.

**12.7 Design-stage status.** All prices are estimates (parts list basis); all thermal conductances, inertias, and friction loads are design values awaiting the T-series on a built unit. Rev D remains the fallback design of record until then.

---

## 13. VERIFICATION + PROVENANCE

- `checker_demo_revE.py` recomputes every load-bearing number in this spec from `numbers_demo_revE.json` and the two parallel packages: **CLEAN, 136 checks** (61 Rev D checks carried where applicable; 75 added for the pair, the trim solve, the coordinates, the tuning package, and the beam study).
- Math package EH001_BEAM_SWEEP_SEQUENCE_MATH: checker CLEAN 83/83 (parent-verified). Values of record adopted: ship coverage 1.0000; bench C_pair 0.9703; t_lock 3214.6 s; t_align 3363.4 s at 74.6 degC; t_cavity +23 ns; tau_th 1500 s. **Reconciliations:** (a) bench coverage — this spec's plane-criterion sampling gives 0.9733 (1 deg tolerance) and the closed form cos(14 deg) = 0.9703 exactly; adopted 0.9703. (b) CTE stack — package 106.7 um vs spec 108.2 um (brass CTE 19.0 vs 19.5, both inside the audit's published range); walk-in gated by T19 either way. (c) warm-up spread — S12.5. No other disagreements were found; none were silently conformed.
- **Package-file note:** an early read of the package's numbers file, taken while that package was mid-revision, carried pre-audit thermal values (58 degC class setpoint). The file of record now matches the locked, audit-corrected values above, and Rev E aligns to the file of record. The flag is recorded here so the history is straight.
- Literature audit EH001_LITERATURE_AUDIT_BEAM_SWEEP applied at: setpoint (S6.2), heater-only authority (S5.3), CTEs (S9.2), radiation pressure F = 2P/c (S9.3), cavity relations (S9.3), coverage form (S3.6), and the labeling law (S9.5, S12.1).
- **F-04 cure:** the open-source review's finding F-04 (connected pair rendered, not engineered) is cured by S2–S4 + this checker + the CAD/plate/animation of this revision. A separate addendum note (`EH001_DEMO_F04_ADDENDUM.md`) records the cure for the review's file; the issued review itself is not edited.
- Rev D files are untouched and remain the fallback. Nothing in this revision posts, sends, or orders anything; parts sourcing remains Brian's (one listing check stands ready: L17's INA219 variant).

*End of spec. Numbers file: `numbers_demo_revE.json`. Checker: `checker_demo_revE.py` (CLEAN 136/136).*

----- END VERBATIM DOCUMENT -----

### EH-001 release — ASSY_EH001_DEMO_RevE_A1.md

Source of record: `/home/hatch/workspace/your_files/EH001_ENGINE_RELEASE_2026-10-29_RevE_A2/docs/ASSY_EH001_DEMO_RevE_A1.md`

----- BEGIN VERBATIM DOCUMENT -----

# AMENDMENT A1 - ASSY EH-001 DEMONSTRATOR REV E: HUB POLE CRYSTALS ADOPTED

*This amendment accompanies `ASSY_EH001_DEMO_RevE.md` (issued
2026-10-29). The Rev E package of record is NOT edited; the
adoption is recorded here as a separate delta, with its own
numbers file (`numbers_demo_revE_a1.json`) and checker
(`checker_demo_revE_a1.py`).*

## 1. The decision

**Brian Durgin, 2026-10-29 (18:16 CDT): "Add the two hub pole
crystals."**

The pole-crystal option assessed in Rev E spec S3.6 - one
passive crystal on each shared polar hub - is ADOPTED. Rev E
as issued remains the package of record; this amendment is the
delta of record on top of it. Crystal count of the machine is
now **26: 24 lattice crystals (12 per gold ring, inside, of
record) + 2 pole crystals (one per hub)**.

## 2. The assessed basis (unchanged from Rev E S3.6)

The coverage theorem of the Beam/Sweep/Sequence mathematics
package names three closures for the bench pattern's two polar
caps; the third is axial emitters at the poles, where the
shared hubs sit. Rev E assessed that option in S3.6:

- **Geometry:** the pilot-arbor tip mounts of spec S2.1 -
  crystal centred ON the hub axis d_hat at the arbor-tip
  radius, axes along +/- d_hat.
- **Wiring:** through the hub slip path (parts list L30
  re-scoped in the assessment).
- **Power:** passive seats - no change to the S5 phase table;
  the pair's trim heaters do not extend to them.
- **Count and cost:** +2 crystals, on the L8 basis,
  +0.06 kg.
- **Assessed benefit:** coverage delta +0.0028 at dense
  sampling, 0.0000 at the Rev E checker's sampling - "
  negligible either way", with the recommendation **do not
  adopt** on the numbers; the option was left to Brian for
  symmetry, not coverage.

The adoption is recorded exactly on that basis: a symmetry
and completeness decision by the designer, taken with the
assessment's caution in front of him. Section 5 below reports
what verification found about the assessed benefit.

## 3. The adopted change

- One pole crystal per shared polar hub, centred on the hub
  axis at r 322 from C (the pilot-arbor tip of record, Rev E
  inputs `pair.pilot_arbor_tip_r_mm`), envelope radius 8 mm
  (the lattice gems' radial half - the same gem part).
- Positions over the full pattern are derived from the Rev E
  S3.3 motion laws and tabulated in
  `crystal_positions_revE_a1.csv` (12 samples x 2, same format
  as `crystal_positions_revE.csv`; ring label POLE, crystal 1
  = top (+d_hat), crystal 2 = bottom (-d_hat)). Sample 0:
  top (84.9, -168.2, 691.2), bottom (-84.9, 168.2, 168.8).
- Arbor reach from the bridge centre of record (+/-356 along
  d_hat) to the crystal centre: 34.0 mm. Radial stand-off,
  crystal centre to the indexed-seat envelope: 6.0 mm - the
  S2.1 arbor figure, inherited unchanged.
- No firmware change: the parts are passive; the Rev E phase
  state machine, interlocks and SCRAM behaviour stand.

## 4. Deltas

| Quantity | Rev E | Rev E + A1 | Basis |
|---|---|---|---|
| BOM total | | | + new line L58 (L8 unit basis) |
| BOM lines | 57 | **58** | L58 added; no line removed or repriced |
| Total unit mass | 141.6 kg | **141.66 kg** | +0.06 kg (the two gems + mounts) |
| Crystals | 24 lattice | **26 (24 + 2 pole)** | count chain, checker gate |
| Worst-phase power | 50.3 W | 50.3 W | passive - the 60 W schedule and the 9.7 W margin stand |
| Bench coverage | 0.9703 | **0.9703 (verified)** | see S5 - the assessed +0.0028 is NOT verified |

## 5. Verification - and the coverage disagreement

`checker_demo_revE_a1.py` loads the Rev E inputs together with
the A1 delta and recomputes everything: **CLEAN - 26 checks.**

- **Positions.** d_hat re-derived from the motion laws matches
  the coord table of record to 0.00005; pole centres lie on
  the hub axis (off-axis < 1e-13 mm) at the arbor-tip radius;
  all 24 CSV rows re-derive to 0.05 mm.
- **Clearances, pole crystals fitted.** Sampled over the full
  pattern on the Rev E hub-sweep grid: worst clearance to any
  static part **68.0 mm** (vs pedestal frustum segment 8) -
  against the 3 mm gate; 249.3 mm to the copper centreline,
  257.8 mm to the brass centreline (5 mm gates). The pole
  crystals foul nothing; they are the most isolated parts on
  the machine.
- **Chains.** BOM recomputed from the Rev E line list (1062)
  + L58 = 1071, 58 lines. Mass chain recomputed end to end
  gives 141.63 kg for Rev E and 141.69 kg with A1 - the
  adopted figures above (141.6 -> 141.66) are the spec's
  rounded basis; the DELTA is exactly +0.06 kg either way.
- **Coverage - the disagreement, reported in full.** The
  assessed delta of +0.0028 (which would have moved the bench
  headline to 0.9731) is **NOT reproduced**:
  - Estimator A, an exact replication of `checker_demo_revE.py`'s
    axis sampling (seed 7): delta = **0.0000** - precisely the
    value spec S3.6's own text records for the checker's
    sampling (its JSON claim of 0.003 passes only inside the
    loose 0.004 tolerance Rev E set for that line).
  - Estimator B, a denser paired axis sampling defined in the
    A1 checker (precession step 2 deg, 9-point gamma grids,
    3 deg spin steps, same direction set): delta = **0.0000**.
    (Its ring-only baseline reads 0.9780 - an artefact of the
    2 deg pointing tolerance fattening the discrete set, NOT a
    new headline; the theorem value governs.)
  - The theorem value is **0**: the hub axis sweeps a polar
    band of 24.6 to 37.4 deg about the support axis (checker
    gate), which lies entirely inside the region the rings
    already cover; the pole axes never enter the sub-14 deg
    caps they were meant to close. On the pointing-coverage
    definition used by both checkers and the package, crystals
    ON the hub axis cannot close the pedestal's shadow.

  **Verified bench coverage is therefore unchanged at
  0.9703.** The +0.0028 figure stands in Rev E S3.6 as issued
  (that document is history and is not edited); wherever the
  delta matters, this amendment is the correction of record:
  treat +0.0028 / 0.9731 as NOT VERIFIED. The adoption does not
  collapse with the figure - it was taken for symmetry with
  the caution stated, and every other assessed term
  (geometry, cost, mass, passivity, clearances) verifies
  exactly as assessed.

## 6. Scope

**Bench only.** The ship pattern (gamma_lo -> 0, afloat)
already covers 1.0000 and has no pedestal shadow to close, so
the ship architecture is unchanged: 24 lattice crystals at
ship scale, no pole crystals, no ship figure in any document
moves. Everything else in Rev E - drive, trim solution,
kinematics, firmware, limitations - stands as issued. Rev D
remains the fallback design of record until a unit is built
and its T-series run, exactly as Rev E S12.7 states.

*End of Amendment A1 - ASSY EH-001 DEMONSTRATOR REV E,
2026-10-29. Licensing: CERN-OHL-S v2 / CC BY 4.0 per
EH001_LICENSING.md.*

----- END VERBATIM DOCUMENT -----

### EH-001 release — ASSY_EH001_DEMO_RevE_A2.md

Source of record: `/home/hatch/workspace/your_files/EH001_ENGINE_RELEASE_2026-10-29_RevE_A2/docs/ASSY_EH001_DEMO_RevE_A2.md`

----- BEGIN VERBATIM DOCUMENT -----

# AMENDMENT A2 - ASSY EH-001 DEMONSTRATOR REV E: THROUGH-WALL CRYSTAL MOUNTING

**Status:** AMENDMENT to `ASSY_EH001_DEMO_RevE.md`, which is NOT edited.
**Companion files:** `numbers_demo_revE_a2.json` (the delta inputs),
`checker_demo_revE_a2.py` (CLEAN - 50 checks),
`crystal_positions_revE_a2.csv` (288 coordinates + facet normals).
**Supersedes:** Amendment A1 as the machine baseline (S1.2). The A1
document and checker stand untouched as history.

Evidence labels as throughout the program: **[S]** Brian's decision,
**[D]** derived here and checker-verified, **[E]** established
literature pattern, **[C]** concept. Nothing in this amendment posts,
sends, or orders.

---

## 1. THE TWO DECISIONS

**1.1 Through-wall mounting [S].** Brian Durgin, 2026-10-29
(19:00 CDT, by tap): **"Set the crystals IN the ring wall -
receive inside, beam out the outside."** The 24 lattice crystals are
no longer socketed on the inside faces of the gold rings (Rev E
S6.1). Each crystal becomes a **port through its gold tube**: the
core-facing facet receives the beam, the outer facet emits it
outward. His stated purpose: "so the laser beams can go outside of
it and make the bubble" - with his standing distribution principle:
"24 are all over the fusion engine, so every laser gets hit."

**1.2 Pole crystals struck [S].** Brian Durgin, 2026-10-29
(19:02 CDT): **"get rid of the pole crystals, we don't need
those."** The two hub pole crystals adopted in Amendment A1 are
removed. **The machine is 24 crystals again - lattice only.** This
amendment's BOM and mass baseline is therefore **Rev E:
57 lines / 141.6 kg** (spec basis), and A1's line L58
is not carried. The strike is clean partly because of A1's own
verification finding, which stands: the pole crystals' assessed
coverage gain did not reproduce (0.0000 on both estimators - they
covered nothing the rings do not), so removing them costs the
machine no function. A1 remains the record of that episode,
untouched.

---

## 2. WHY THE PORT IS THE RESOLUTION (THE GEOMETRY)

The one-bounce feed constrains the mount. The beam path of record
is: laser / core reflector crystal on the ball - ring lattice
crystal - outward. A ray from the core can only strike the half of
a ring tube that faces the centre, so a crystal mounted wholly on
the tube's OUTSIDE face sits in the tube's own shadow and the feed
breaks. The Rev E inside-face socket satisfied the feed - and
clipped the output: from the socketed centroid (22 mm inboard of
the tube centreline), the tube itself subtends a cone about the
outward radial direction, occluding

    1 - sqrt(1 - (r_tube / 22)^2) = 0.2286

**22.9% of the crystal's outward hemisphere** [D] (point model at
the centroid, the same point model the beam package uses for the
crystals throughout). Brian's two requirements - every beam
received, every beam let out - are jointly satisfiable only by the
mount he chose: the crystal **in** the wall, one facet on each
side. The receiving facet stands at the tube's inner surface,
fully exposed to the core; the emitting facet stands at the outer
surface with the tube entirely behind it: **outward occlusion
0.0%** [D]. The recovered solid angle is the full 22.9% of the
outward hemisphere, per crystal, for all 24.

---

## 3. THE MOUNT DEFINED

- **Port:** a radial bore, dia 17 mm, through the gold tube at
  each crystal station (tube: 28 mm dia, 1.2 mm wall - the bore
  crosses the near wall, the tube bore, and the far wall; the
  crystal plug is retained at both faces, not by the thin wall).
- **Crystal:** the L8 gem blank of record (16 mm), its axis radial
  through C as before. Centroid ON the tube centreline:
  **r 328 (Y) / r 384 (X)** - a radial shift of **+22.0 mm** from
  the Rev E seat centroids (306 / 362) [D]. Facets: inner at
  r 314 / 370, outer at r 342 / 398 [D].
- **Retention:** rim rings (OD 22 / ID 17, 8 mm long, aluminium)
  seated on both tube faces at each port, with a threaded insert;
  the rims, not the 1.2 mm wall, carry the retention load and the
  indexing motion.
- **Indexing (tuning package preserved):** the Rev E L43 ranges -
  tilt +/-2 deg in 0.25 deg steps with 0.05 deg vernier, radial
  +/-3 mm, tangential +/-2 mm - are executed on the rim sleeve
  instead of the inboard socket, with the same logged build record
  per seat and the same matched-frequency-pair placement protocol.
  L43 is RE-SCOPED at the same price, not repriced (S7).
- **PID seat heating (adapted):** the heater element moves from
  the socket to the **outer rim ring**, where it is also the
  service-accessible face; the thermistor rides the inner rim.
  The controlled node is now the port rim + tube station instead
  of the socket. The Rev E thermal network values (conductances,
  recuperation fractions, the 74.6 degC upper-turnover setpoint,
  15 W installed / 2.5 W trim) are carried UNCHANGED as design
  values - the rim-in-tube path is shorter, which argues the
  coupling is no worse, but no improvement is claimed numerically:
  re-characterization joins the T-series (T15 turnover binning and
  T19 walk-in are re-run on the port mounts before the numbers are
  allowed to move).

What does NOT change: counts (24 lattice, 0 pole); ring radii,
tubes, rates (copper 30 / precession 28.56 / golds 37.5 RPM,
delta0 = 15 deg); the hub pair, forks, base, pedestal; the power
table (passive mount - worst phase 50.3 W, margin 9.7 W stands);
the trim solve; the firmware (the beam interlock keys on phase,
not on the window count - but see the disclosure in S4.3); the
honesty boundary (S8).

---

## 4. BEAM RECOMPUTATION

All beam figures re-run against the package of record
(`EH001_BEAM_SWEEP_SEQUENCE_MATH`, checker CLEAN 83/83) and the
Rev E checker's own models, at the through-wall stations.

**4.1 Coverage: unmoved, by construction [D].** Pointing coverage
is a property of the crystal AXES swept over the pattern. The
through-wall mount keeps every crystal axis radial through C -
the remount changes only the radial station along the same axes.
Bench coverage stays **0.9703** (theorem cos(gamma_lo = 14 deg);
the pedestal's polar-cap shadow is an axis-family gap, and no
radial relocation touches it). Ship coverage stays **1.0000**.

**4.2 Outward emission: the recovered cone [D].** Per S2, the
inside-face mount occluded 22.9% of each crystal's outward
hemisphere behind its own tube; the through-wall outer facet
occludes 0.0%. This is the amendment's beam gain, and it is a
throughput-of-geometry gain, not a coverage change: the sphere of
S9.4 of Rev E is traced by the same axes, with the clipped band
restored to every beam.

**4.3 Hot windows: MOVED - reported plainly [D].** The Rev E
window model (fixed beam on +X from the sphere surface, capture
half-width 9 mm at the crystal shell, hot geometry) was validated
by replication (Rev E stations: 36 windows / 80 s, duty 0.26% -
the record) and then re-run at the wall stations (328 / 384):

    hot windows        36 per 80 s  ->  26 per 80 s
    duty               0.27 %       ->  0.18 %
    mean window        5.8 ms       ->  5.5 ms

The outboard crystals cross the fixed beam line's capture band on
a different chord, and fewer crossings land inside it. This
contradicts the commissioning brief's expectation that the Rev E
figure would confirm; it is reported as found, not tuned back.
Consequences, stated: (a) the rotating-chopper character of the
bench cavity is unchanged in kind and sparser in degree; (b) the
firmware's locked-phase laser interlock is phase-keyed and needs
no change, but any test procedure written against "36 windows"
(T-series beam counts) must be re-issued against 26; (c) at ship
scale nothing analogous moves - the ship pattern is afloat
(gamma_lo to 0) and its sphere closure is a coverage statement,
not a window count. If a future design iteration wants the window
count back, the honest levers are the capture half-width (optics)
and the beam station - not a fudge of this table.

**4.4 Cavity and alignment chain [D].** The cavity's one-way
length is set by the Y-ring station (the beam's primary path):
156 mm - **178 mm**. Finesse is a mirror property and stands at
30.6; the photon lifetime scales with the round trip:

    tau_p   1.014e-8 s  ->  1.157e-8 s   (1/e ENERGY lifetime)
    Q       3.01e7      ->  3.43e7
    t90     23.3 ns     ->  26.6 ns

**t_lock (3214.6 s) and t_align (3363.4 s) do NOT move** [D]: the
walk-in stack of record (copper strap / brass seat arm / steel
post) is the core-side beam-mount path, untouched by the crystal
remount, and the boot sequence is governed by the seat-node
thermal model, whose values S3 carries unchanged. The crystal's
own radial thermal motion (tube expansion at the wall station,
~0.32 mm over the warm-up at brass-class CTE) sits two orders
under the 9 mm capture half-width and cannot move the windows.
t_cavity = t_align + t90 shifts by +3.3 ns - recorded, immaterial.

---

## 5. CLEARANCES

Wall crystals sampled over the full pattern (Phi sampled at
0.002-rev steps over 14 rev; sleeve envelope half-width 12 mm -
the crystal now lives INSIDE the tube envelope, so its envelope
is the sleeve's, and it no longer protrudes inboard of the tube
at all):

    worst crystal-to-statics clearance   9.7 mm (pedestal frustum seg 3) [D]
    crystal to copper centreline        92.0 mm
    crystal to brass centreline         48.0 mm

The machine's worst clearance of record, **7.6 mm**, belongs to
the gold-tube / pedestal-cone pair - both parts unmoved by this
amendment - and stands. The crystal-specific worst (9.7 mm) is
comfortably over the 3 mm sampled gate, and the Rev E pole-region
choreography improves in kind: with no inboard sockets, the seat
envelope that the hub bridge and pilot arbor were choreographed
around (arbor stand-off 6.0 mm, bridge 9.0 mm) no longer exists
inboard - those clearances are inherited by the tube surface
itself, which the hubs already clear by design.

---

## 6. DYNAMICS - THE CURRENT CONFIGURATION AS A DYNAMIC SYSTEM

Computed on the configuration as amended: crystals at the wall,
beams emitting out of the gold rings.

**6.1 (a) Pair dynamics with the crystal masses at the wall [D].**
Moving 12 gems of 0.02 kg per ring from the seat stations to the
centrelines raises each ring's polar inertia by

    dI_Y = 12 x 0.02 x (0.328^2 - 0.306^2) = +0.00335 kg m2   (+1.1%)
    dI_X = 12 x 0.02 x (0.384^2 - 0.362^2) = +0.00394 kg m2   (+0.9%)

The transverse (precession) inertia rises by half the polar sum,
+0.00364 kg m2 against the 0.85 kg m2 design allowance, and the
gyroscopic moment scales with it: **6.00 - 6.03 N m**, against
the 12 N m gate - half the gate, as before. The hub gearmotor's
spin-up margin, inertia-scaled, moves **7.4x - 7.33x**. Nothing
in the drive train is re-specified. Verdict below.

**6.2 (b) Beam-emission recoil [D].**

*Per bounce / per window.* The bookkeeping of record is
F = 2P/c per crystal bounce: ship **6.44 N** (0.965 GW), bench
3.34e-11 N (5 mW). Per bench emission window (5.5 ms at the A2
duty), the impulse is

    J = F x dt = 1.8e-13 N s

- thirteen orders under anything the friction drives notice.

*Torque about C: identically zero, by construction.* Every
crystal axis passes through C, in emission as in reception; a
force along a line through the centre makes no moment about the
centre. The recoil is a **radial load at the crystal**, a
structural breathing load on the ring - ship: 6.44 N per emitting
crystal, trivially inside any structure that carries the ring's
own gyroscopics - and not a control torque at all.

*Cycle net force.* Over a full pattern period the emission
directions are the coverage family itself; sampling that family
(the ship axis set of S4.1) gives a vector sum of **0.0 N** to
sampling precision - the pattern's symmetry cancels the recoil
over the cycle, exactly as the coverage theorem's uniformity
implies. What symmetry cannot cancel is build asymmetry: the
residual is bounded by one crystal's worth (6.44 N ship) if a
single emitter fired alone for a full cycle, which the pattern
never permits.

*The one non-zero torque bound.* If a crystal's axis is misaligned
from radial by the full indexing tolerance (2 deg), its recoil
acquires a tangential component: worst single-crystal torque at
the ship X ring = 6.44 x 21.43 x sin(2 deg) = **4.82 N m** -
against a ship gyroscopic environment scaled from the bench
figure, a trim-class disturbance, absorbed by the same indexing
discipline that already logs every seat's setting. On the bench
the same bound is 1e-11 N m class: beneath notice.

*A note the through-wall mount earns honestly:* the 2P/c figure
is the REFLECTION bound of record, kept conservatively. A port
that transmits the beam straight through (axis in = axis out)
exerts only the Fresnel/absorption residual - an order smaller.
The amendment claims the reduction nowhere in its numbers; it is
recorded here as the direction of the conservatism.

**6.3 (c) Sweep dynamics - the emission windows as a timed
system [D].** Bench: at the A2 stations the path closes **26
times per 80 s (duty 0.18%, mean window 5.5 ms)**, the windows
clustering on the ~6 s beat of the spin/precession phase
difference (Rev E S9.1) - a rotating chopper whose blade pattern
the pair's phase lock writes. The sequence is deterministic:
window times are a pure function of Phi, reproducible from the
coord laws, and the firmware already samples phase every Y-index
pass, so the window train is a measurable, checkable signature of
the lock (T20's phase gate sees it directly). Ship: the pattern
period is the 120 s nutation of record; over one period the 24
outward beams paint the full sphere once (coverage 1.0000,
period-integral), with **1.64% of the shell lit at any instant**
(package, cone 3 deg) - the sphere is traced as a moving
constellation of a few lit patches per instant, completing one
full tracing per nutation period, in precession-phase order,
pole bands first and last as the fork angles sweep their range.
The tracing order is the pattern's, not a controller's: nothing
sequences the beams except the geometry Brian specified.

**6.4 Verdict list.**

    WORKING     Pair dynamics at the wall stations: gyro moment
                6.03 N m vs the 12 N m gate; hub margin 7.33x.
    WORKING     Recoil: zero torque about C by construction;
                cycle net force 0.0 N on the symmetric pattern;
                bench impulse 1.8e-13 N s per window.
    WORKING     Coverage and sphere tracing: 0.9703 bench /
                1.0000 ship, one full ship tracing per 120 s
                nutation period, outward cone fully un-clipped
                (22.9% of each outward hemisphere recovered).
    WORKING     Clearances: crystals 9.7 mm worst; machine
                worst 7.6 mm stands.
    MARGINAL    Bench hot windows thinned by the remount:
                26 / 80 s at 0.18% duty (was 36 at 0.27%). The
                cavity still closes, sparser. Watch item for the
                T-series beam tests; the levers, if wanted, are
                optical (capture width, beam station).
    NEEDS       Misalignment recoil torque is bounded, not
    CONTROL     zeroed: 4.82 N m worst single-crystal at ship
                scale under the full 2 deg index tolerance -
                controlled by the existing indexing/logging
                discipline; no new actuator is specified, and
                none is needed at bench scale (1e-11 N m class).

---

## 7. BOM AND MASS DELTA (REV E BASELINE; A1 STRUCK)

    BOM (57 lines) -> (58 lines)
      + L59  Through-wall port machining (24 radial bores,
             reamed, thread inserts) + rim-retention hardware
             x24 - [ESTIMATE, hobby machining rates]
      L43 re-scoped to the rim sleeve at the same.
      L8 unchanged. A1's L58 (pole crystals) NOT carried.
    MASS  141.6 kg -> 141.64 kg  (delta +0.04 kg [D])
      + rim rings + inserts x24        +0.207 kg
      - inboard socket cups x24        -0.056 kg
      - tube wall bored away x24       -0.111 kg
    POWER unchanged: worst phase 50.3 W, margin 9.7 W.

(Fully recomputed mass chain, for the record: Rev E's inputs sum
to 141.7 kg before the spec's rounding to 141.6; the delta is
+0.04 kg on either basis.)

---

## 8. SHIP NOTE AND THE STANDING BOUNDARY

At ship scale the same through-wall principle applies: the 24
lattice crystals become ports in the gold tubes, centroids on the
Rev G centrelines (gold Y R 18.305 m / gold X R 21.43 m). The
radial shift at ship scale is set by the ship tube cross-section,
which is not yet a number of record - it is flagged here, not
fabricated. What CAN be stated exactly: coverage is an axis-family
property and the remount moves no axis, so **ship coverage stays
1.0000**; the occlusion recovery (22.9% of the outward hemisphere,
a ratio of tube radius to seat offset in the bench geometry)
carries in kind wherever the ship's inside-face offset was
proportional; and **no ship ledger number changes** - core
57.9 GW, copper 34.7 GW, crystals 23.2 GW (0.965 GW per crystal),
shell R 250 m, all as sealed.

The boundary, once: the outward sphere remains a real,
positive-energy light shell (Vaidya; u = +9.85e-5 J/m3 at ship
scale). Shaping is the engineering; the bubble itself requires
rho < 0, for which no known source exists. The sealed warp tally
stands, unchanged by this amendment.

---

## 9. FILES AND VERIFICATION

- `ASSY_EH001_DEMO_RevE_A2.md` / `.pdf` - this amendment.
- `numbers_demo_revE_a2.json` - the delta inputs.
- `checker_demo_revE_a2.py` - **CLEAN, 50 checks**: mount
  geometry, CSV vs motion laws (288 rows), coverage invariance,
  occlusion, the window model validated on Rev E stations then
  re-run at the wall, cavity chain, clearance sampling, inertia /
  gyro / margin scaling, recoil (impulse, cycle net, torque
  bound), BOM / mass chains, ban list.
- `crystal_positions_revE_a2.csv` - 12 samples x 24 crystals at
  the wall centroids, with outward facet normals (nx, ny, nz);
  the inner facet normal is the negative of the tabulated vector.
- Rev E and A1 originals: untouched.

----- END VERBATIM DOCUMENT -----

## III.2 TF-002 fork tuning specification, Rev C corrected

### fork_tuning_spec_revC_corrected.md (§9 is Amendment T-1, the Tesla coils)

Source of record: `/home/hatch/workspace/your_files/fork_tuning_spec_revC_corrected.md`

----- BEGIN VERBATIM DOCUMENT -----

# ASSY TF-002 REV C — TWIN FORK WAVE CASTERS
## Fork Tuning Specification: casting wave formulas, tuning into wormholes

**Status:** OPEN-SOURCE DESIGN PACKAGE — CONCEPT DESIGN STUDY — NOT FOR CONSTRUCTION
**Parent assembly:** dreadnought bow (twin tuning-fork collectors / "pitchforks"), Event Horizon physics series
**Physics basis:** WB-001 — Brian's Schwarzschild scalar-wave solver (`~/workspace/kerr_sim/curved_spacetime_solver_fixed.py`), the same machine audited in the warp-film R1–R7 review
**Companion sheet:** `fork_spec_sheet.png`

**Revision note (Rev B, 2026-11-01):** Rev A is unchanged except for one added row in the §2.3 scaling table and one added honesty sentence in §8. Rev B adds **§5.3, Worked Example 2 — dial-in to a measured sound**: the complete dial-in of the bow forks to a recorded tone (a 30 s black-hole-render soundtrack Brian supplied on 2026-11-01), including the measured spectrum of the recording, the throat mass the tone selects, the retuned fork geometry, and the tightened lock budget at that mass. All new derived numbers are recomputed from the Rev A design point by the §2.3 scaling law and are listed in the §7 ledger.

**Revision note (Rev C, 2026-11-02; corrected printing, 2026-11-02):** this corrected printing changes only the provenance description of the §5.4 input recording, after frame-by-frame extraction identified the supplied file; every number in Rev C is unchanged, and the original Rev C printing is preserved untouched. Rev B is unchanged except for three added rows in the §2.3 scaling table and one added honesty passage in §8. Rev C adds **§5.4, Worked Example 3 — dial-in to a measured chord**: the complete dial-in of the bow forks to a second recording Brian supplied on 2026-11-02 (a 74.11 s excerpt of the MathFiles "17 Equations" countdown — not the Kerr explainer its message preview suggested; identified by frame extraction, see the companion audit `MATHFILES_17_EQUATIONS_AUDIT.md`), whose soundtrack is not one tone but a three-tone chord. Each tone selects its own throat and its own fork; the section works all three, the lock budgets at those masses, and the cross-coupling between chord throats spaced about one line-width apart. All new derived numbers are recomputed from the Rev A design point by the §2.3 scaling law, verified by `checker_ex3.py` (which first reproduces Rev B's own published 187 Hz values exactly: L = 491 mm, Timoshenko δ = 0.0155, pre-trim 184.1 Hz), and are listed in the §7 ledger.

---

## 1. What the forks are for

The bow forks have three jobs, in order:

1. **CAST** — emit a prescribed scalar wave packet, the *wave formula*: the same Gaussian packet ψ that Brian's solver evolves (Exp 1 / Exp 2 initial data, §4).
2. **TUNE** — hold the packet's carrier frequency on the throat's own ringing frequency, the fundamental quasinormal mode (QNM) of the WB-001 barrier (§2, §5).
3. **COUPLE** — at resonance, energy transfer into the throat peaks; the fork's servo hunts the resonance, recognises the ringdown return, and locks (§5).

The forks do **not** create the throat. They couple waves to a throat that is present or already formed. Formation is the open Program 2 file. Scope limits are stated in §8 and printed on the sheet.

---

## 2. The target frequencies — the throat's own ringing

### 2.1 The WB-001 machine (as built, from his code)

Scalar field on a fixed Schwarzschild background, tortoise coordinate r*:

```
∂²ψ/∂t² = ∂²ψ/∂r*² − V(r*)·ψ ,        V(r) = (1 − r_s/r) · [ l(l+1)/r² + r_s/r³ ]
r* = r + r_s · ln(r/r_s − 1) ,         l = 2 ,  r_s = 2  (M = 1, G = c = 1)
```

Modal ansatz ψ ~ e^(−iωt) gives the eigenvalue problem

```
d²ψ/dr*² + ( ω² − V(r*) ) ψ = 0 ,
ψ ~ e^(−iωr*)  as r* → −∞  (ingoing at horizon) ,
ψ ~ e^(+iωr*)  as r* → +∞  (outgoing at infinity) .
```

The barrier (computed from his `effective_potential`, l = 2):

| quantity | value |
|---|---|
| peak radius r₀ | 2.9517 |
| peak tortoise coordinate r*₀ | 1.4664 |
| barrier height V₀ | 0.247117 |

Tortoise derivatives at the peak (symbolic, via d/dr* = f·d/dr, f = 1 − 2/r):
V₂ = −1.89492×10⁻², V₃ = +4.05915×10⁻³, V₄ = +5.90906×10⁻³, V₅ = −4.66564×10⁻³, V₆ = −2.98125×10⁻³ (V₁ = 0 to 2×10⁻¹¹, peak check passed).

### 2.2 Quasinormal modes — computed here, three ways

**WKB, 3rd order (Iyer–Will)**, using the derivatives above:
ω² = [V₀ + √(−2V₂)·Λ] − i(n+½)√(−2V₂)·[1 + Ω], with the standard Λ(n), Ω(n) derivative corrections.
**WKB, 1st order (Schutz–Will)** as the crude bracket.
**Direct integration** (two-ended shooting on the mode equation) as an independent check on Re ω.

| mode | WKB-1 | **WKB-3 (adopted calc.)** | published (Leaver CF) | Δ WKB-3 vs published | shooting (Re) |
|---|---|---|---|---|---|
| n = 0 | 0.50632 − 0.09612 i | **0.48321 − 0.09680 i** | 0.48364 − 0.09676 i | Re 0.09 %, Im 0.04 % | 0.48272 (ΔRe 0.19 %) |
| n = 1 | 0.56110 − 0.26022 i | **0.46319 − 0.29581 i** | 0.46385 − 0.29561 i | Re 0.14 %, Im 0.07 % | — (see note) |

Agreement statement: the computed WKB-3 values sit within **0.15 %** of the published scalar l = 2 Schwarzschild QNM table on both components of both modes. Adopted design values: the WKB-3 column.

*Method note (failures kept on the record, same as the films):* inward integration of the outgoing solution contaminates Im ω (wrong-component growth e^(2|Im ω|Δr*) ≈ e²¹ over the full domain), so shooting is quoted for Re only. Ringdown-pole extraction from the FDTD transmitted probe is likewise contaminated by the direct pulse; the QNM numbers here rest on WKB-3 + published CF + shooting-Re, a three-way check that closes to ≤ 0.2 %.

Mode properties (geometric): n = 0 quality factor Q = ω_R / 2|ω_I| = **2.50**; n = 1: Q = **0.78** — the overtone is broader and dies ~3.1× faster. **The fork tunes to n = 0.** n = 1 is plated for completeness and as a sweep landmark.

### 2.3 Scaling to ship scale

Frequencies scale as ω_phys = ω_geom · c³/(GM); in Hz,

```
f = ω_R · c³ / (2π G M) ,   c³/(2π G M_sun) = 32,311 Hz
```

**Worked example — labelled EXAMPLE, a design choice, not a measurement.**
The design point sets the n = 0 line on concert A, f_R = 440.00 Hz (A4), the tuning-fork reference pitch. That fixes the example throat:

| design-point quantity | value |
|---|---|
| throat mass M | 35.48 M_sun |
| throat radius r_s = 2GM/c² | 104.8 km |
| n = 0: f_R − iγ | 440.0 − 88.1 i Hz |
| n = 0: ringdown τ = 1/(2πγ) | 1.81 ms |
| n = 1: f_R − iγ | 421.8 − 269.4 i Hz (τ = 0.59 ms) |

Fork frequency selects throat mass through the same law — the fork is a mass-tuned instrument:

| throat M | f_R (n=0) | γ | τ |
|---|---|---|---|
| 1 M_sun | 15,613 Hz | 3,128 Hz | 0.051 ms |
| 10 M_sun | 1,561 Hz | 313 Hz | 0.51 ms |
| **35.5 M_sun** | **440 Hz** | **88 Hz** | **1.81 ms** |
| 83.5 M_sun | 187 Hz | 37.5 Hz | 4.25 ms |
| 100 M_sun | 156 Hz | 31 Hz | 5.09 ms |
| 213.9 M_sun | 73 Hz | 14.6 Hz | 10.88 ms |
| 269.2 M_sun | 58 Hz | 11.6 Hz | 13.70 ms |
| 347.0 M_sun | 45 Hz | 9.0 Hz | 17.66 ms |

(The 83.5 M_sun row is Worked Example 2, §5.3 — added in Rev B. The last three rows are Worked Example 3, §5.4 — added in Rev C.)

---

## 3. The fork as an instrument

### 3.1 Tine = cantilever

First flexural mode of a clamped tine, β₁ = 1.875104:

```
f₁ = (β₁² / 2π) · √( EI / (ρ A L⁴) ) ,   rectangular tine: √(EI/ρA) = t·√(E/12ρ)
```

Material: **Ti-6Al-4V** (E = 113.8 GPa, ρ = 4430 kg/m³, G = 42.7 GPa). Justification: strength-to-mass and fatigue margin for a bow structure that must survive ship acceleration and its own drive; near-immunity to the dust-erosion/corrosion environment of the collector bow. (Structural steel lands within 0.4 % on the frequency coefficient — 815.4 vs 818.7 — so a steel fork is the same drawing with t scaled ×0.996; titanium is specified for mass.)

Frequency coefficient: f₁ = 818.7 · t/L² (SI). Design dims (Euler–Bernoulli):

| dimension | value |
|---|---|
| tine length L (clamp → tip) | 320 mm |
| tine thickness t (bending plane) | 55.0 mm |
| tine width w | 40 mm |
| t/L | 0.172 |
| inter-tine gap | 35 mm |
| tine mass | 3.12 kg (modal effective mass 0.757 kg) |
| overall fork width | 145 mm |

**Timoshenko correction:** with r_g² = t²/12 and κ = 5/6, δ = β₁²(r_g²/L²)(1 + E/κG) = 0.0364, so the untrimmed fork is predicted at **432.2 Hz** — Euler–Bernoulli runs 1.8 % high, as expected at t/L = 0.17. This is absorbed by trim, which is how real forks are always finished; the trim spec is part of the instrument, §3.3.

### 3.2 The mode pair

A two-tine fork has two fundamental flexures:

- **Antisymmetric (operating mode):** tines bend in opposition. Root reactions cancel at the base — this is the tuning fork's high-Q mode, and the mode the §3.1 formula describes. TF-002 operates here.
- **Symmetric (parasitic):** tines bend in phase; the base is driven as a piston, energy leaks into the mount, Q collapses. Rejected by construction: the drive is a balanced differential pair (tines driven in antiphase) and the pickup is read differentially, so the symmetric mode is neither excited nor observed. It is monitored as a fault channel only.

### 3.3 Tuning — trim and servo authority

| actuator | sensitivity | authority |
|---|---|---|
| length trim (grind tip) | +2.75 Hz per mm removed | factory: set 440.00 ± 0.5 Hz |
| root filing (lowers f) | shop standard | factory coarse set |
| tip-mass shuttle (in-service) | −0.291 Hz per gram | ±20 g → ∓5.8 Hz |
| drive-frequency tracking | exact (electronic) | covers residual δ, §5 |
| thermal drift | −0.075 Hz/K (E-modulus drift) | thermal control ±2 K → ±0.15 Hz |

### 3.4 Q factor and drive

- Fork Q (vacuum housing, balanced mount): **Q ≥ 2000** → linewidth f/Q ≤ **0.22 Hz**, fork ringdown τ_fork = Q/(πf) = **1.45 s**. The fork is the stable clock; the throat (Q = 2.5) is the broad target. Fork linewidth is 400× narrower than the throat's γ — the fork is never the precision limit; throat mass knowledge is.
- Drive: piezoelectric stack pair at the tine roots, antiphase (antisymmetric mode only), with an electromagnetic/piezo pickup pair read differentially. Tesla coils sit on both sides of this chain — drive side and sense side — per Amendment T-1 (§9).
- Operating amplitude: 0.5 mm tip → root strain 4.0×10⁻⁴, root stress **46 MPa** vs Ti-6Al-4V fatigue strength ≈ 510 MPa — 11× margin. The fork can cast continuously without fatigue bookkeeping dominating ops.

---

## 4. The CAST — launching the wave formula

"Casting the wave formula" is defined operationally, against his solver: **emitting the Gaussian packet whose evolution obeys the WB-001 equation**, with initial data identical in form to the experiments:

```
ψ(r*, 0) = A · exp( −(r* − r*₀)² / (2σ²) ) ,   ∂ψ/∂t (r*, 0) = 0
```

| packet | A | r*₀ | σ | used in |
|---|---|---|---|---|
| Exp 1 (collapse series) | 1.0 | 0 | 4.0 | barrier at r* = 50, σ = 10, A = 0.30 |
| Exp 2 (thin-wall series) | 1.0 | 0 | 2.0 | wall at r* = 150, Δ = 1, V₀ = 1.00/Δ² |

The fork's drive imposes the carrier: the packet train is emitted at f_fork, so the cast spectrum is the packet's Gaussian envelope (width ~1/σ in geometric units → **228 Hz** for Exp 1, **455 Hz** for Exp 2 at the design scale) centred on the carrier. Both envelopes are wider than the throat line (γ = 88 Hz): a correctly centred cast always overlaps the resonance; §5 is about centring.

---

## 5. The coupling condition and the tuning servo

### 5.1 Resonance curve

Energy coupled into the throat's n = 0 mode follows the mode's Lorentzian in the detuning δ = f_fork − f_R, normalised by the mode width γ = |Im f_QNM|:

```
C(δ) = γ² / (δ² + γ²) ,   γ = 88.1 Hz at the design point  (fractional γ/f_R = 0.200)
```

| requirement | tolerance on δ | as % of f_R |
|---|---|---|
| C ≥ 0.50 (half power) | ±88.1 Hz | ±20.0 % |
| C ≥ 0.90 | ±29.4 Hz | ±6.7 % |
| C ≥ 0.99 | ±8.9 Hz | ±2.0 % |
| **servo lock spec** | **±5 Hz → C = 0.9968** | **±1.1 %** |

The throat's Q of 2.5 makes this a forgiving resonance — percent-level tuning, not parts-per-million. The hard part is not the fork; it is knowing the throat's mass (f_R ∝ 1/M) before you arrive. Hence the servo hunts rather than assumes.

Frame note: f_R is the throat-frame frequency. Relative motion at cruise (v ~ 1×10⁵ m/s class) Doppler-shifts the line by ~v/c ≈ 3×10⁻⁴ (0.15 Hz) — two orders below the lock spec and inside the sweep span regardless.

### 5.2 Servo — three steps, checkpoint style

1. **SWEEP.** Drive the fork across the predicted band: centre f̂_R, span ±3γ (±264 Hz at design — covers throat mass ×[0.62, 2.51] of nominal), step γ/10 (8.8 Hz), dwell 20 ms per step (≥ 10 ringdown times τ = 1.81 ms). 61 steps, full sweep ≤ 1.22 s.
2. **DETECT.** Watch the reflected channel — the analog of Exp 1/2's reflected probe (r* = −60 in the sim). At resonance the return carries the throat's ringdown: amplitude peak plus phase flip across the line. Fit the return to A·e^(−2πγt)·cos(2πf_R t + φ); accept the lock candidate only if fitted γ matches prediction within ±25 %.
3. **LOCK.** Servo the tip-mass shuttle (±5.8 Hz) and drive tracking to hold |δ| ≤ 5 Hz, with a ±1 Hz dither for continuous error signal. If the ringdown return falls below 50 % of lock value (C < 0.5 equivalent), drop back to STEP 1 automatically. Failed level is severed, never bypassed.

### 5.3 Worked Example 2 — dial-in to a measured sound (the 187 Hz drone) — *Rev B*

**The input.** On 2026-11-01 Brian supplied a 30 s video (Kerr black-hole render, spin a/M = 0.95, "Philosophy of Physics") and asked whether the bow forks can dial in to its sound. The audio track was extracted and measured here (FFT, 1 s windows, full 30.05 s):

| measured property | value |
|---|---|
| envelope | steady drone — RMS 0.30 ± 0.01 for the full 30 s, no decay, no sweep |
| spectral lines | ≈ 89 Hz, ≈ 133 Hz, **183 / 191 Hz pair** (strongest), ≈ 265 Hz |
| dominant cluster centre | **≈ 187 Hz** |
| 183/191 pair spacing | 8 Hz (audible as a slow beat) |

The recording is a composed soundtrack, not an instrument reading — that distinction is carried through everything below and stated again in §8.

**Step 1 — the tone selects a throat.** Running the §2.3 scaling law backwards from the dominant line, f_R = 187 Hz:

| dial-in target | value |
|---|---|
| throat mass M = ω_R · 32,311 / f_R | **83.49 M_sun** |
| throat radius r_s = 2GM/c² | 246.6 km |
| n = 0: γ | 37.46 Hz |
| n = 0: ringdown τ = 1/(2πγ) | 4.25 ms |
| n = 1 landmark: f_R − iγ | 179.3 − 114.5 i Hz (τ = 1.39 ms) |
| throat Q | 2.50 (mass-independent) |

Note the n = 1 landmark at 179.3 Hz sits ~4 Hz below the drone's 183 Hz line. That is a numerical coincidence of the chord the composer chose, not a detection — it is recorded here because in a real sweep at this mass the servo would meet the broad n = 1 shoulder (γ = 114.5 Hz) just below the n = 0 line, and the landmark logic of §5.2 applies unchanged.

**Step 2 — the 440 Hz fork cannot get there by trim.** Dialing 440 → 187 Hz is Δf = 253 Hz. At the shuttle sensitivity of −0.291 Hz/g that is **869 g of tip mass**, against a shuttle authority of ±20 g. Trim is a fine control, not a band change: **the 187 Hz dial-in is a new fork build**, trimmed to band exactly as §3.3 prescribes.

**Step 3 — the retuned fork.** Same material, same cross-section as the design fork (t = 55.0 mm, w = 40 mm); length carries the frequency (f₁ = 818.7 · t/L²):

| 187 Hz fork | value |
|---|---|
| tine length L | **491 mm** |
| tine mass | 4.78 kg (modal effective mass 1.160 kg) |
| Timoshenko δ at t/L = 0.112 | 0.0155 → pre-trim f ≈ 184.1 Hz, absorbed by trim |
| shuttle sensitivity (scaling from §3.3) | −0.081 Hz/g, ±20 g → ∓1.6 Hz, drive tracking covers the rest |
| fork linewidth at Q ≥ 2000 | 0.093 Hz — resolves the 183/191 pair (8 Hz apart) with ~86× margin |
| fork ringdown τ_fork = Q/(πf) | 3.40 s |
| root stress at 0.5 mm tip (scaling estimate, σ ∝ t/L² at fixed amplitude) | ≈ 19.6 MPa — ≈ 26× under the 510 MPa fatigue strength |

(Alternative build at the design length: L = 320 mm → t = 23.4 mm. The 491 mm option is preferred — it keeps the proven cross-section and root geometry.)

**Step 4 — lock budget at this mass.** The throat narrows as it grows (γ ∝ 1/M), so the same servo holds a slightly softer lock:

| requirement at γ = 37.46 Hz | tolerance on δ |
|---|---|
| C ≥ 0.90 | ±12.49 Hz |
| C ≥ 0.99 | ±3.76 Hz |
| standard lock ±5 Hz | C = 0.9825 (vs 0.9968 at the design point) |
| fork locked on 191, companion line at 183 (δ = 8 Hz) | C = 0.956 — both pair members sit inside the throat's width |

Servo at this mass: sweep span ±3γ = ±112.4 Hz, step γ/10 = 3.75 Hz, 61 steps; dwell must scale with the longer ringdown — 50 ms per step (≥ 10τ) → **full sweep ≤ 3.05 s**. DETECT and LOCK steps are unchanged; for C ≥ 0.99-class holding at this mass, tighten the lock spec to ±3.5 Hz.

**Step 5 — the rest of the chord.** One fork pair takes one line. The drone's other components would each need their own fork set at the same cross-section: 265 Hz → L = 412 mm; 133 Hz → L = 582 mm; 89 Hz → L = 711 mm. A four-set bow would "dial the whole chord." This is an option for the film and the bench, not a requirement of the dial-in: the dominant line carries the lock.

**What this example is.** A complete, buildable dial-in: measured tone → target mass → fork geometry → sweep and lock budget, every number derived from the Rev A design point by the stated scaling laws. What it is not: contact with a throat. The tone is steady for 30 s; a real 83.5 M_sun ringdown is over in ~4 ms. The forks would be locked onto a recording — which is exactly what a bench demonstration and the servo's DETECT training need, and all this example claims.

### 5.4 Worked Example 3 — dial-in to a measured chord (the 45 / 58 / 73 Hz drone) — *Rev C*

**The input.** On 2026-11-02 Brian supplied a second video and proposed adding its sound waves to this file. The file received is a 74.11 s excerpt (1080 × 1350) of the MathFiles "17 Equations" countdown — identified by frame extraction later the same day; the Kerr explainer shown in the message preview is not the file that arrived, and the full MathFiles piece runs longer than the excerpt. The audio track was extracted and measured the same way as Example 2 (FFT, 22.05 kHz mono; whole-file and 10 s windows):

| measured property | value |
|---|---|
| envelope | composed drone — RMS 0.16 to 0.28, swelling and dipping in a ~40 s pattern (dips at ~5 s and ~45 s), no decay |
| persistent spectral lines | **≈ 45 Hz, ≈ 58 Hz, ≈ 73 Hz** — present in every window |
| harmonic content | ≈ 110, ≈ 147, ≈ 220, ≈ 440 Hz (harmonics of the chord tones, not independent lines) |
| character | a three-tone chord, root ≈ 45 Hz — where Example 2's soundtrack was a single dominant cluster |

The recording is a composed soundtrack, not an instrument reading — the same distinction as §5.3, carried through everything below and restated in §8.

**Step 1 — each tone selects its own throat.** Running the §2.3 scaling law backwards from each chord tone (f_R = ω_R · 32,311 / M, inverted):

| chord tone | throat mass M | r_s = 2GM/c² | n = 0: γ | n = 0: τ | n = 1 landmark (f_R − iγ, τ) |
|---|---|---|---|---|---|
| **73 Hz** | **213.9 M_sun** | 632 km | 14.62 Hz | 10.88 ms | 70.0 − 44.7 i Hz (3.56 ms) |
| **58 Hz** | **269.2 M_sun** | 795 km | 11.62 Hz | 13.70 ms | 55.6 − 35.5 i Hz (4.48 ms) |
| **45 Hz (root)** | **347.0 M_sun** | 1,025 km | 9.01 Hz | 17.66 ms | 43.1 − 27.5 i Hz (5.78 ms) |

Throat Q is 2.50 at every mass (mass-independent). No coincidence is claimed for the n = 1 landmarks here: unlike Example 2, none of them lands on a measured line — the landmarks sit between the chord tones, where the servo's DETECT step would meet them as shoulders during a wide sweep.

**Step 2 — trim cannot get there either.** From the 440 Hz design fork, the three tones are Δf = 367 / 382 / 395 Hz away; at the shuttle sensitivity of −0.291 Hz/g those are 1,261 g / 1,313 g / 1,357 g of tip mass against a ±20 g authority. Same verdict as §5.3 Step 2, three times over: **each chord tone is a new fork build**, trimmed to band per §3.3.

**Step 3 — the three forks (the chord set).** Same material and cross-section throughout (Ti-6Al-4V, t = 55.0 mm, w = 40 mm); length carries the frequency (f₁ = 818.7 · t/L²), Timoshenko δ and pre-trim by the §3.1 method exactly as validated against §5.3:

| fork | 73 Hz | 58 Hz | 45 Hz (root) |
|---|---|---|---|
| tine length L | **785 mm** | **881 mm** | **1,000 mm** (computed 1,000.3) |
| tine mass | 7.65 kg | 8.59 kg | 9.75 kg |
| modal effective mass | 1.858 kg | 2.084 kg | 2.366 kg |
| Timoshenko δ at t/L | 0.0060 → pre-trim ≈ 72.6 Hz | 0.0048 → pre-trim ≈ 57.7 Hz | 0.0037 → pre-trim ≈ 44.8 Hz |
| shuttle sensitivity | −0.020 Hz/g (±20 g → ∓0.39 Hz) | −0.014 Hz/g (∓0.28 Hz) | −0.010 Hz/g (∓0.19 Hz) |
| fork linewidth at Q ≥ 2000 | 0.036 Hz | 0.029 Hz | 0.022 Hz |
| fork ringdown τ_fork = Q/(πf) | 8.72 s | 10.98 s | 14.15 s |
| root stress at 0.5 mm tip (scaling estimate, σ ∝ t/L²) | ≈ 7.6 MPa | ≈ 6.1 MPa | ≈ 4.7 MPa |

The root tone's fork lands on a one-metre tine by arithmetic, not by rounding: L = 1,000.3 mm falls out of the same formula that gives 320 mm at 440 Hz. The longer forks are also the gentler instruments — root stress falls as 1/L², so the chord set runs 67× to 108× under the 510 MPa fatigue strength at the standard casting amplitude, and their shuttle authority (±0.19 to ±0.39 Hz) is a vernier only: at these lengths the drive-frequency tracking of §3.3 does the real holding, exactly as §5.3 concluded for the 187 Hz fork.

**Step 4 — lock budgets at these masses.** The throats narrow as they grow (γ ∝ 1/M), and the standard ±5 Hz lock of the design point no longer buys C ≥ 0.99 at any of the three:

| requirement | 73 Hz (γ = 14.62) | 58 Hz (γ = 11.62) | 45 Hz (γ = 9.01) |
|---|---|---|---|
| C ≥ 0.90 | ±4.87 Hz | ±3.87 Hz | ±3.00 Hz |
| C ≥ 0.99 | ±1.47 Hz | ±1.17 Hz | ±0.91 Hz |
| standard lock ±5 Hz | C = 0.895 | C = 0.844 | C = 0.765 |
| tightened lock spec for this set | **±γ/10** (1.46 / 1.16 / 0.90 Hz) → C ≥ 0.99 class | | |
| sweep: span ±3γ, step γ/10, 61 steps | ±43.9 Hz, 1.46 Hz steps | ±34.9 Hz, 1.16 Hz steps | ±27.0 Hz, 0.90 Hz steps |
| dwell (≥ 10τ) / full sweep | 110 ms / ≤ 6.71 s | 140 ms / ≤ 8.54 s | 180 ms / ≤ 10.98 s |

**Step 5 — the chord cross-couples.** The tones are spaced 13 to 15 Hz apart, and at these masses γ is 9 to 15 Hz — the chord spacing is about one line-width. Consequence, computed from §5.1's Lorentzian: a fork locked on one tone still couples into its neighbour's throat at the 0.33 to 0.49 level (58 Hz fork into the 73 Hz throat: C = 0.487; 45 into 58: C = 0.444; 73 into 58: C = 0.375; 58 into 45: C = 0.325), while the two-octave-distant pair barely interacts (73 into 45: C = 0.094). A three-set bow dialling this chord is therefore not three independent locks: each DETECT step must confirm its throat by the fitted γ (accept only within ±25 %, §5.2) — the γ fingerprint (14.6 vs 11.6 vs 9.0 Hz) is what tells the servos which throat each return belongs to, since frequency alone cannot.

**What this example is.** The §5.3 dial-in chain, run on a chord instead of a tone: measured lines → three target masses → three buildable forks → sweep, lock, and cross-coupling budgets, every number derived from the Rev A design point by the stated scaling laws and checker-verified. What it is not: contact with any throat. The chord is steady for the full excerpt; real ringdowns at these masses are over in 11 to 18 ms. The forks would be locked onto a recording — bench and DETECT-training value, as in Example 2, and all this example claims.

---

## 6. Twin installation

Two forks (port/starboard bow), identical TF-002 units. Cast in phase for a single centred packet, or in antiphase to shape the packet's angular content toward the l = 2 channel the WB-001 potential describes. Each fork servos independently (STEP 1–3 per fork); the pair is cross-checked — a lock disagreement > γ/10 between forks is a fault, not a vote.

---

## 7. Numbers ledger (all derived in this document)

- Barrier: r₀ = 2.9517, r*₀ = 1.4664, V₀ = 0.247117 (his potential, l = 2, r_s = 2).
- QNM n = 0: ω = 0.48321 − 0.09680 i (WKB-3); published 0.48364 − 0.09676 i; Δ ≤ 0.09 %.
- QNM n = 1: ω = 0.46319 − 0.29581 i (WKB-3); published 0.46385 − 0.29561 i; Δ ≤ 0.14 %.
- Design example: M = 35.48 M_sun → f_R = 440.0 Hz, γ = 88.1 Hz, τ = 1.81 ms, Q_throat = 2.50.
- Fork: Ti-6Al-4V, L × t × w = 320 × 55.0 × 40 mm, f₁(EB) = 440 Hz, Timoshenko 432.2 Hz pre-trim, Q ≥ 2000, root stress 46 MPa @ 0.5 mm tip.
- Coupling: C ≥ 0.9 at |δ| ≤ 29.4 Hz; lock ±5 Hz → C = 0.9968; sweep 61 steps ≤ 1.22 s.
- **Rev B, Worked Example 2 (measured input):** drone lines ≈ 89 / 133 / 183 / 191 / 265 Hz, dominant 187 Hz, flat 30 s envelope.
- **Rev B, dial-in target:** 187 Hz → M = 83.49 M_sun, r_s = 246.6 km, γ = 37.46 Hz, τ = 4.25 ms; n = 1 landmark 179.3 − 114.5 i Hz.
- **Rev B, trim verdict:** 440 → 187 Hz needs 869 g tip mass — outside ±20 g authority; new build required.
- **Rev B, 187 Hz fork:** L = 491 mm at t = 55.0 mm; tine 4.78 kg; pre-trim 184.1 Hz; shuttle −0.081 Hz/g; linewidth 0.093 Hz; root stress ≈ 19.6 MPa (scaling estimate).
- **Rev B, lock at 187 Hz:** C ≥ 0.9 at |δ| ≤ 12.49 Hz; C ≥ 0.99 at |δ| ≤ 3.76 Hz; ±5 Hz lock → C = 0.9825; sweep 61 steps ≤ 3.05 s at 50 ms dwell.
- **Rev C, Worked Example 3 (measured input):** chord lines ≈ 45 / 58 / 73 Hz persistent (harmonics ≈ 110 / 147 / 220 / 440 Hz), RMS 0.16–0.28 swelling in a ~40 s pattern, 74.11 s excerpt.
- **Rev C, dial-in targets:** 73 Hz → M = 213.9 M_sun, r_s = 632 km, γ = 14.62 Hz, τ = 10.88 ms; 58 Hz → M = 269.2 M_sun, r_s = 795 km, γ = 11.62 Hz, τ = 13.70 ms; 45 Hz → M = 347.0 M_sun, r_s = 1,025 km, γ = 9.01 Hz, τ = 17.66 ms.
- **Rev C, trim verdicts:** 440 → 73 / 58 / 45 Hz needs 1,261 / 1,313 / 1,357 g tip mass — outside ±20 g authority; three new builds required.
- **Rev C, chord fork set (t = 55.0 mm):** L = 785 / 881 / 1,000 mm; tines 7.65 / 8.59 / 9.75 kg; pre-trim ≈ 72.6 / 57.7 / 44.8 Hz; shuttle −0.020 / −0.014 / −0.010 Hz/g; linewidths 0.036 / 0.029 / 0.022 Hz; root stress ≈ 7.6 / 6.1 / 4.7 MPa (scaling estimates).
- **Rev C, lock at the chord masses:** C ≥ 0.99 needs |δ| ≤ 1.47 / 1.17 / 0.91 Hz (lock spec tightened to ±γ/10); the standard ±5 Hz lock gives C = 0.895 / 0.844 / 0.765; sweeps 61 steps ≤ 6.71 / 8.54 / 10.98 s at 110 / 140 / 180 ms dwell.
- **Rev C, chord cross-coupling:** adjacent-tone coupling C = 0.33–0.49 (58→73: 0.487; 45→58: 0.444; 73→58: 0.375; 58→45: 0.325); 73→45: C = 0.094. DETECT γ-fit is the discriminator.

## 8. Honesty box (printed on the sheet)

The forks **couple** waves to a throat that is present or formed; they do not create the throat — formation is the open Program 2 file. Wave casting here is the scalar analog of the sim (WB-001): a scalar field on a fixed background. It cannot produce tensor gravitational waves and does not model the throat's back-reaction — the same scope limits stated in the audited films. The 440 Hz design point is an EXAMPLE set by the scaling law, chosen so the instrument is a physical tuning fork; it is not a claim about any particular throat. *(Rev B:)* the 187 Hz worked example dials into a **recording** — a steady composed soundtrack tone, not a measured ringdown. It demonstrates the dial-in chain end to end; it is not evidence for any throat, and no number in §5.3 should be quoted as one. *(Rev C:)* the 45 / 58 / 73 Hz worked example dials into a **second recording** — the composed soundtrack chord of a MathFiles formula-countdown video, measured from the 74 s excerpt received. The same limits apply, and one more: the file received is an excerpt, so §5.4's spectrum describes the excerpt; the full piece may carry further sections this file does not measure. No number in §5.4 is evidence for any throat.

---

---

## 9. Amendment T-1 — Tesla coils on both sides of the fork chain (Brian's order, 2026-11-27)

Brian's order, 2026-11-27: the TF-002 forks carry Tesla coils on **both** sides of the chain — the excitation/drive side and the pickup/signal side. This amendment writes the coils into the design and states plainly what they do and do not do. No number in the §7 ledger changes: the forks' frequencies, Q, servo authorities and coupling figures are untouched, and Amendment S-1 stands in full — in the EH-001 installation the forks remain sensors in the supervisory loop only. The coils carry drive and sense signals; they give the forks no power or throttle role.

### 9.1 Drive-side coil — the high-voltage stage for the piezo stacks

A Tesla coil is a resonant air-core transformer: a primary driven at the coil's own electrical resonance excites a high-Q secondary, which steps a modest input voltage up to a high voltage at that same resonant frequency — in practice tens of kilohertz to megahertz, set by the coil's inductance and capacitance. Its place in TF-002 is upstream of the §3.4 drive: the coil is the high-voltage supply stage for the piezoelectric stack pair at the tine roots. Piezo stacks are high-voltage, low-current devices, so a stepped-up resonant source is a natural match for them. The antiphase 440 Hz waveform itself is still shaped by the drive electronics exactly as §3.4 specifies, and the stacks remain the mechanical actuators — the coil replaces the conventional high-voltage amplifier supply, not the waveform shaping and not the stacks. Stated plainly: the coil's electrical resonance is not, and cannot be, the fork's 440 Hz mechanical resonance. The two resonances live in different domains and are not tuned to each other.

### 9.2 Sense-side coil — an isolated resonant link for the differential pickup

The §3.4 differential electromagnetic/piezo pickup remains the sensor: the coils add no new sensing quantity and change nothing the fork measures. The sense-side coil pair is a resonant transformer link that carries the pickup signal across a galvanic isolation gap. The pickup's differential signal modulates a carrier at the coil pair's electrical resonance on the fork side, crosses the gap through the coils, and is demodulated back to the baseband differential signal the §5 servo reads. What this buys: the fork head floats electrically from the readout electronics, with no wired path for common-mode noise or fault currents, while the differential balance the symmetric-mode rejection of §3.2 depends on is preserved through the link. What it does not do: a Tesla secondary cannot resonantly amplify the 440 Hz signal itself — its resonance sits at radio frequency, orders above the fork tone — so the signal crosses as modulation on the carrier, never as direct resonance.

### 9.3 Limits and open bench items

- Coil radio-frequency hash sits next to a precision pickup. Shielding, physical separation and the differential layout must keep it out of the sense band; that is a bench measurement, not a paper claim, and it joins the S-1 bench test list.
- Coil tuning — electrical resonance and coupling — is a build-time trim of the coil itself, independent of the fork's §3.3 tuning authorities.
- Fail-safe is unchanged from S-1: if a coil stage fails, the fork loses drive or sense and drops out of the supervisory loop. The engine holds no dependence on the forks beyond the sensing role S-1 gives them.

---

*Derivations reproducible from: `curved_spacetime_solver_fixed.py` (potential), Iyer–Will 3rd-order WKB with symbolic tortoise derivatives, cantilever theory with Timoshenko correction, Lorentzian resonance of the n = 0 QNM. Work files: `~/workspace/kerr_sim/fork_work/`. Rev B audio measurement: FFT of the supplied video's audio track (1 s windows, 22.05 kHz mono extraction). Rev C audio measurement: FFT of the second supplied video's audio track (whole-file and 10 s windows, 22.05 kHz mono extraction); Rev C derivations verified by `~/workspace/kerr_sim/fork_work/checker_ex3.py`, which reproduces §5.3's published fork values before computing §5.4's.*

----- END VERBATIM DOCUMENT -----

## III.3 The Casimir engine family

### CASIMIR_ENGINE_SPEC.md

Source of record: `/home/hatch/workspace/your_files/CASIMIR_ENGINE_SPEC.md`

----- BEGIN VERBATIM DOCUMENT -----

# THE CASIMIR ENGINE — BENCH SPECIFICATION

**Brian's concept, named by Brian on the voice call of 2026-11-28: "the Casimir engine."**
A second engine besides the fusion core: three or four plates set close
together, boxing in open space, with the tuning forks driven into it.

**Status of this sheet:** a concept specification, written as a buildable
bench science experiment, modelled on the Casimir laboratory experiment
shown in the film THE WALL AND THE DEBT — precision plates, a controlled
gap, vacuum, and a measurement channel. It is Brian's geometry and
arrangement, engineered honestly: real numbers, computed below with the
controls shown first. This sheet changes no gate, no verdict, and no
ledger figure anywhere in the programme. Where the physics limits the
concept, the limit is stated once, plainly, and the design proceeds as
Brian directed.

---

## 1. The apparatus

The engine is a vacuum chamber holding a vertical stack of **four
plates**, which makes **three boxed gaps** — three enclosed slices of
open space, each one a Casimir cavity.

### 1.1 Plates

- **Four plates, 100 mm diameter**, circular, so the stack is a short
  cylinder of boxed space about the centre axis.
- **Material:** a stiff, polishable substrate (fused silica or
  low-expansion glass-ceramic) carrying a **gold coating** on each
  facing surface. Gold is Brian's optical surface of record across the
  programme (the EH-7 band structure is its governing optics), and it
  is the metal the classic plate experiments used; it does not tarnish
  in vacuum, so the surfaces the vacuum sees stay the surfaces that
  were measured.
- **Flatness, stated honestly:** a parallel-plate gap is only as good
  as the flatter of the two surfaces. To hold a 1 micrometre gap, the
  faces should be flat to about a tenth of the gap across the
  aperture; at 100 nanometres that demand tightens to the edge of
  what super-polishing delivers, and parallelism must be actively
  trimmed (Section 1.3). This is the known hard part of every
  parallel-plate Casimir experiment, and it is why most laboratories
  measure a sphere against a plate instead. The stack is specified
  with tilt trim on every plate so the gaps can be made parallel
  in situ, and the first build targets the 1 micrometre gap, where
  the flatness demand is comfortably met; 100 nanometres is the
  stretch target once the trim loop is proven.
- **Coating thickness:** the gold layer must be several times the
  skin depth at the frequencies that carry the effect — a coating of
  order 100 nanometres makes each face behave as solid gold to the
  vacuum modes. Below that, the substrate starts to show through
  and the force falls.

### 1.2 Gap control

- Each plate hangs from **piezoelectric stack actuators** — the same
  class of piezo stack pair that drives the TF-002 fork tines, the
  programme's actuators of record — arranged three to a plate, so
  each gap has both a spacing control and a two-axis tilt trim.
- The stacks give fine, repeatable motion over the last few
  micrometres; a coarse mechanical stage brings the plates in from
  their parked separation to the edge of the piezo range.
- **Gap readout:** two independent channels, because the gap is the
  number everything else hangs on.
  - *Capacitive sensing* between guard electrodes on the plate
    backs: continuous, works at every gap in the range, and is the
    channel the trim loop closes on.
  - *Optical interferometry* through a chamber window onto a
    witness corner of each gap: absolute calibration of the
    capacitive channel at the start of a run.

### 1.3 The chamber and its environment

- **Vacuum:** a bakeable chamber pumped to the 10^-6 millibar range
  or better. Vacuum is not optional decoration: at these gaps an air
  film would carry its own forces and damp every measurement, and
  the boxed space the engine is about has to be vacuum and nothing
  else.
- **Vibration isolation:** the stack sits on a passive isolation
  platform inside the chamber footprint, and the whole chamber on a
  further isolated table. A 100 nanometre gap cannot survive
  building vibration un-isolated; the fork drive (Section 2) is the
  one vibration the apparatus invites in, on purpose and at one
  known frequency.
- **Temperature:** first build at room temperature, with the chamber
  temperature logged to a tenth of a degree. Stated plainly: the
  plate law used in Section 3 is the zero-temperature limit, and at
  room temperature the thermal correction grows in beyond about
  1 micrometre of gap — another reason the first build sits at
  1 micrometre and treats its own correction as part of the
  measurement. A cooled second build is an open item (Section 5.3).

### 1.4 The measurement channel

- **Force sensing:** the bottom plate of the stack is carried on a
  **torsion balance** — the instrument of the classic plate
  experiments — so the closing force of the lowest gap twists a fine
  fibre and the twist is read optically. A **cantilever (MEMS-class)
  sensor** behind the top plate is the second channel: stiffer,
  faster, and the channel that can follow the 440 hertz fork drive
  of Section 2. The two channels cross-check each other exactly as
  the two gap channels do.
- Because the three gaps are stacked, the interior plates feel the
  pull of the gaps above and below them. When the gaps are equal
  those pulls cancel on the interior plates, and any imbalance the
  sensors read is a direct measure of gap inequality — the stack
  reports its own trim state.

---

## 2. The fork coupling — as Brian ordered it

Brian's direction: **the tuning forks are driven into the engine.**

- The **TF-002 fork pair** — the programme's reference forks,
  **440.00 hertz** (concert A), titanium alloy, piezo stack pair at
  the tine roots driven in antiphase, differential pickup read back
  through the sense side — is mounted to the chamber so the forks'
  vibration couples into the plate frame: the stack is driven at
  440 hertz through its mount, and the gaps breathe at the fork
  frequency.
- The drive and sense wiring follows **Amendment T-1** of the fork
  specification: on the drive side, a Tesla coil is the resonant
  high-voltage supply stage for the piezo stacks (the stacks remain
  the actuators; the 440 hertz waveform is shaped by the drive
  electronics); on the sense side, a coil pair carries the
  differential pickup signal across a galvanic isolation gap as
  carrier modulation. The fork head floats electrically from the
  readout, which in a chamber full of piezo high voltage is worth
  having on its own merits.
- The fast force channel (Section 1.4) reads the stack's response
  at 440 hertz while the torsion balance reads the steady force, so
  one run records both what the boxed space does at rest and what
  it does under the forks' drive.

### What the record says — stated once, plainly

Under **Amendment S-1** of the fork specification, the TF-002 forks
are **sensors** in the EH-001 engine's control loop: they measure,
the engine acts; they hold no power or throttle role. This concept
assigns the forks a **drive role** in a separate, second engine.
That assignment is **Brian's design decision of 2026-11-28**,
recorded here as his order; whether it is also written into the
TF-002 specification as an amendment, or kept as this concept's own
sheet, is an open item for his ruling (Section 5.3).

And the standing physics, once: **fork drive energy is an input,
not an amplification.** Each gap's Casimir energy is set by that
gap alone — by its width and its facing materials — through the
plate law of Section 3. Stacking gaps adds their energies; it does
not multiply any of them, and driving the stack cannot raise a
gap's energy above what its width sets. What the drive can do is
modulate — which is Section 4, with its own honest verdict.

---

## 3. The numbers

### 3.1 Positive controls — run first, hard gate

Before any new figure was computed, the plate law was checked
against the programme's own record (the P<0 hunt's Casimir ladder,
`hunt_results.json`, and Addendum A9 of the master file):

- Energy density between perfect plates, u = −pi^2 hbar c / (720 d^4):
  at d = 1 micrometre, computed **−4.334 x 10^-4 J/m^3**; the record
  reads **−4.334 x 10^-4 J/m^3**. Exact agreement.
- At d = 1 nanometre, computed **−4.334 x 10^8 J/m^3**; the record
  reads **−4.334 x 10^8 J/m^3**. Exact agreement.
- The record's comparison line — the 1 nanometre density stands
  31.6 orders of magnitude below the requirement of record —
  reproduces from the same formula: computed 31.58 orders.

**Controls pass.** The figures below are computed with the identical
formula and constants. (In the typeset PDF, pi is written out,
hbar is written "h-bar", and powers of ten are written in the
form 10^-4.)

### 3.2 The laws used

For two perfectly conducting plates at zero temperature, per gap:

- Energy per unit area: **E/A = −pi^2 hbar c / (720 d^3)**
- Energy density in the gap: **u = −pi^2 hbar c / (720 d^4)**
- Pressure on the plates: **P = −pi^2 hbar c / (240 d^4)** — exactly
  three times the energy density, pulling the plates together.

These are the perfect-conductor, zero-temperature limit of the
Lifshitz master formula (Addendum A9). Real gold at 100 nanometres
returns roughly six- to seven-tenths of the ideal force — the
finite-conductivity correction is model-dependent and is itself
one of the things the experiment measures (Section 5.1). The table
below is the ideal law, as the record's ladder is.

### 3.3 The proposed stack at three gaps

Plates of 100 mm diameter give an area of 7.854 x 10^-3 m^2 per gap.
Four plates, three gaps:

| Gap | Energy density u (J/m^3) | Pressure per gap (Pa) | Force per gap (N) | Stored energy, 3 gaps (J) |
|---|---|---|---|---|
| 1 micrometre | −4.334 x 10^-4 | −1.300 x 10^-3 | −1.021 x 10^-5 | −1.021 x 10^-11 |
| 100 nanometres | −4.334 | −13.00 | −0.1021 | −1.021 x 10^-8 |
| 10 nanometres | −4.334 x 10^4 | −1.300 x 10^5 | −1.021 x 10^3 | −1.021 x 10^-5 |

Reading the table:

- **At 1 micrometre** the force per gap is about ten micronewtons —
  small, and squarely in torsion-balance territory; this is the
  regime the classic experiments measured in, which is the point of
  modelling the bench on them.
- **At 100 nanometres** the force per gap is **0.102 newtons** —
  about the weight of a ten-gramme mass, a large, clean signal for
  either force channel — and the pressure is 13 pascals. The whole
  boxed stack stores **−1.02 x 10^-8 joules** of Casimir energy.
- **At 10 nanometres** the ideal pressure reaches 1.3 x 10^5 pascals,
  over a kilonewton per gap — but stated honestly, this row is the
  law extrapolated past the bench's reach: holding a uniform
  10 nanometre gap between 100 millimetre plates is beyond the
  flatness and trim of Section 1, and surface roughness and patch
  potentials rule at that width. It is in the table to show the
  law's slope, not as a build target.

### 3.4 The honest comparison

The requirement of record — the standing negative energy density
the warp shell needs — is **rho = −1.656 x 10^40 J/m^3**. Against
it, the boxed stack's density falls short by:

- **43.6 orders of magnitude** at a 1 micrometre gap,
- **39.6 orders of magnitude** at 100 nanometres,
- **35.6 orders of magnitude** at 10 nanometres.

This is the same ladder the programme has always published (the
1 nanometre rung stands 31.6 orders short), extended to the gaps
this bench can actually hold. The Casimir engine is a real
instrument that measures a real negative energy. It is not, at any
gap a bench can build, a source at the shell's scale — and no
arrangement of plates changes that, because the density is set by
the gap width alone and the width cannot go below the surfaces
themselves. The verdict of the source hunt is untouched by this
concept, and this sheet claims nothing against it.

---

## 4. The dynamical option — driving the gaps

The film's circuit shot showed the other member of the family: the
**dynamical Casimir effect**. Move a boundary fast enough and the
vacuum answers with real photons. In the laboratory this has been
done electrically — a superconducting circuit whose effective
boundary is modulated at gigahertz rates — and the photons that
appear carry energy drawn entirely from the modulation drive.

Applied to this bench, with the forks as the drive:

- The fork pair breathes the gaps at **440 hertz**. A photon made
  by that modulation carries the modulation's energy scale —
  at 440 hertz, of order 10^-31 joules per photon — and the
  boundary speed is the honest killer: a generous plus-or-minus
  10 nanometre breathing amplitude at 440 hertz moves the plate
  faces at about 2.8 x 10^-5 metres per second, some fourteen
  orders of magnitude below the speed of light. Photon production
  at that boundary speed is not small; it is absent for any
  instrument this bench could carry.
- What a true dynamical run would take is the film's circuit, not
  the plate stack: a superconducting resonator, cryogenic cooling,
  and a boundary modulated at gigahertz with a substantial fraction
  of the speed of light as its effective velocity. That is a
  different apparatus sharing this engine's name and family, and
  it is listed as an open item (Section 5.3), not folded into the
  first build.
- **Standing verdict, stated once:** in the dynamical effect the
  output energy comes from the drive — every photon is paid for by
  the modulator. It converts drive energy into light at a loss. It
  is a beautiful measurement and it is not an amplifier, on this
  bench or any other.

What the 440 hertz drive *does* earn its place doing on the plate
stack is modulation of the measurement itself: breathing the gap at
a known frequency moves the force signal to that frequency, where
the fast channel can lock in and dig the signal out of the noise —
the standard lock-in trick, and the practical reason the forks
belong on the frame.

---

## 5. What it would measure, how it builds, what Brian must rule on

### 5.1 The measurements

1. **Force against gap**, swept from 2 micrometres down through
   1 micrometre toward 100 nanometres, against the plate law of
   Section 3.2 — the classic experiment, run on a stack instead of
   a pair, with the stack's self-reported trim (Section 1.4) as a
   built-in witness.
2. **The real-materials correction:** how far gold, at these gaps
   and this temperature, sits below the perfect-conductor law —
   the number the Lifshitz formula predicts and laboratories still
   argue over at the tens-of-percent level.
3. **The driven response:** the fast channel's reading at 440 hertz
   under fork drive, forks on against forks off — a clean null or
   a clean signal, either of which is a result.
4. **Three gaps against one:** whether three boxed gaps behave as
   three independent cavities (the prediction) — the direct test
   of the stacking question at the heart of the concept.

### 5.2 What a result either way would mean

- **If the stack matches the law** (the expected outcome): the
  programme gains a bench instrument of its own inside the Casimir
  family it has so far only computed, the A9 formulas gain a local
  measurement behind them, and the ladder of Section 3.4 is
  confirmed at the rungs a bench can reach. No gate moves; the
  source hunt's verdict stands exactly as published, now with
  Brian's own apparatus among the witnesses.
- **If the stack departs from the law** beyond the known
  corrections: that is a publishable anomaly in a well-mapped
  field, and the first duty is to hunt the systematic error —
  patch potentials, roughness, thermal drift — with the redundant
  channels this spec insists on. An anomaly that survives that
  hunt would be a finding about the Casimir family, reported as
  such. It would still be reported against the ladder of
  Section 3.4, whose remaining distance it would have to cross
  in full before it touched the shell's requirement.

### 5.3 Build order of operations

1. Chamber, pumps, isolation, and temperature logging; vacuum
   proven empty and quiet.
2. Plate substrates polished, coated, and their flatness mapped
   before they ever meet.
3. Stack assembled parked open; capacitive and interferometric
   gap channels calibrated against each other.
4. Tilt-trim loop closed at wide gaps; force channels zeroed.
5. First closure to 1 micrometre; force-against-gap sweep
   (measurement 1).
6. Fork pair mounted and driven; driven-response run
   (measurement 3) and the three-gap test (measurement 4).
7. Stretch closures toward 100 nanometres as the trim proves out.
8. Only then, if Brian rules it in: the cryogenic and
   superconducting-circuit dynamical apparatus of Section 4 as a
   second build.

### 5.4 Open items — Brian's rulings needed

1. **Plates:** 100 mm gold-coated plates as proposed — or another
   size or facing metal? (Gold is proposed as his surface of
   record; the ruling is his.)
2. **Gap target:** first build at 1 micrometre with 100 nanometres
   as the stretch, as proposed — or a different target?

   **RULED — Amendment filed (Brian's ruling, 2026-11-28):** the
   bench design target gap is 30 nanometres, the tightest
   holdable gap per the tightest-gap addendum — stiffness
   boundary 23.3 nanometres on the ideal law with the best
   catalogue aggregate (6 x 10^9 N/m), flatness floor 30
   nanometres at the 100 mm aperture. The stretch rung carries
   the rebuild study's mount redesign and face specification.
   Ship cavities (two-space addendum) remain at 100 nanometres:
   the square-metre pull-in floor at 30 nanometres, 2.14 x
   10^11 N/m, stands about 36 times beyond the best catalogue
   aggregate. The 100 nanometre rung stands as the primary
   service gap of the first build.
3. **The forks' drive role:** written into the TF-002
   specification as a formal amendment alongside S-1 and T-1, or
   kept as this concept's own sheet, leaving the fork spec as it
   stands?
4. **The dynamical build:** the superconducting-circuit apparatus
   of Section 4 — in scope as a second build, or held as a
   documented option?
5. **Ship fit:** this sheet is a bench experiment. Whether the
   Casimir engine is also drawn into the ship, and where, is a
   separate design question for a separate order.

---

*Working numbers: `~/workspace/casimir_engine/casimir_engine_numbers.json`
(controls, per-gap force and energy at the three gaps, the comparison
ladder). Sources of record: the plate law and Casimir family,
Addendum A9, master file section 5.5; the control ladder, the P<0
hunt (`hunt_results.json`); the fork specification, TF-002 Rev C
with Amendments S-1 and T-1. No monetary figures appear in this
sheet, per standing rule.*

----- END VERBATIM DOCUMENT -----

### CASIMIR_ENGINE_TWO_SPACE_ADDENDUM.md

Source of record: `/home/hatch/workspace/your_files/CASIMIR_ENGINE_TWO_SPACE_ADDENDUM.md`

----- BEGIN VERBATIM DOCUMENT -----

# THE CASIMIR ENGINE — TWO-SPACE ADDENDUM

**Addendum to the bench specification of the Casimir engine**
(`CASIMIR_ENGINE_SPEC.md`). Brian's design, developed on the voice
call of 2026-11-28 and confirmed by his order the same call:
**"two variables of open space"** — small Casimir plates at the
fusion core, and Casimir plates covering the whole engineering
room — **both tuned at the same time by his tuning forks**, the two
engines wired together through the forks.

**Status of this sheet:** an addendum to a concept specification.
It writes Brian's arrangement as he directed it and computes its
numbers with the base sheet's plate law, the base sheet's controls
re-run first (Section 1). It changes no gate, no verdict, no
EH-001 figure, and no line of the power ledger anywhere in the
programme. Where the physics limits the arrangement, the limit is
stated once, plainly, in Section 5.

---

## 1. Controls re-run — hard gate

The base sheet's positive controls were re-run before any new
figure was computed, with the identical formula and constants
(u = −pi^2 hbar c / (720 d^4), perfect conductor, zero
temperature):

- At d = 1 micrometre, computed **−4.334 x 10^-4 J/m^3**; the
  record (the P<0 hunt's Casimir ladder) reads
  **−4.334 x 10^-4 J/m^3**. Exact agreement.
- At d = 1 nanometre, computed **−4.334 x 10^8 J/m^3**; the record
  reads **−4.334 x 10^8 J/m^3**. Exact agreement.
- The record's comparison line at 1 nanometre reproduces:
  computed 31.58 orders short, record 31.6.

**Controls re-pass.** Every figure below comes from the same law.

---

## 2. Cavity One — small plates at the fusion core

### 2.1 Placement

The placement ruling was given to Brian on the call and stands in
this design: **the plates cannot sit inside the core plasma.**
The core's design point is a 10 keV deuterium-tritium plasma;
no solid plate survives in the middle of it, and none is drawn
there. The plates mount **around the core vessel**, in the
core-to-copper-ring space — at ship scale the radial gap of
**2.455 m** from the Rev G geometry (core surface to the copper
ring at radius 12.500 m).

### 2.2 The stack as modelled

Assumption, stated: **four plates of 1 square metre each**, the
base sheet's four-plate stack carried to ship scale, making
**three boxed gaps** around the vessel, gold-faced as in the base
sheet, piezo-held and fork-coupled as in the base sheet's
Sections 1 and 2. Working gaps of 1 micrometre and 100 nanometres
are computed, as in the base sheet.

| Gap | Energy density u (J/m^3) | Pressure per gap (Pa) | Force per gap (N) | Stored energy, 3 gaps (J) |
|---|---|---|---|---|
| 1 micrometre | −4.334 x 10^-4 | −1.300 x 10^-3 | −1.300 x 10^-3 | −1.300 x 10^-9 |
| 100 nanometres | −4.334 | −13.00 | −13.00 | −1.300 x 10^-6 |

At 100 nanometres each square-metre gap pulls with **13 newtons**
and the three gaps together store **−1.30 x 10^-6 joules**. The
density stands **39.6 orders of magnitude** below the requirement
of record (Section 5); at 1 micrometre, **43.6 orders**.

### 2.3 The bounding case — stated in one line

If the cavity were the full 2.455 m core-to-ring space itself,
the plate law gives an energy density of **−1.19 x 10^-29 J/m^3**
— the bounding case, 69.1 orders below the requirement — which is
why the cavity is a held plate stack and not the open space
itself.

---

## 3. Cavity Two — plates lining the whole engineering room

### 3.1 The lining as modelled

Brian's direction: **Casimir plates covering the whole entire
room** — the ship's engineering bay around the engine drum, whose
scale of record is the cage diameter, **49 m**.

Assumed lining area, stated explicitly: **5,000 square metres** —
the cylindrical wall of a 49 m diameter bay over about 32.5 m of
its length, end caps excluded. The lining is modelled as **one
cavity**: a facing plate skin held off the room's surface at one
uniform gap, at the same two working gaps as Cavity One.

| Gap | Energy density u (J/m^3) | Pressure (Pa) | Total force on the lining (N) | Stored energy (J) |
|---|---|---|---|---|
| 1 micrometre | −4.334 x 10^-4 | −1.300 x 10^-3 | −6.50 | −2.167 x 10^-6 |
| 100 nanometres | −4.334 | −13.00 | −65,000 | −2.167 x 10^-3 |

### 3.2 The force the structure must resist

The Casimir pressure pulls the lining toward the wall across
every square metre at once. At 1 micrometre the whole room pulls
with **6.5 newtons** — nothing. At 100 nanometres the pressure is
the same 13 pascals as any 100 nanometre gap, but across
5,000 square metres the total attractive force the structure
must resist is **65,000 newtons — about 65 kilonewtons, the
weight of roughly six and a half tonnes**, pulling steadily,
everywhere, all the time the gap is held. That is a real
structural load, well inside what a ship's frame carries, and it
is the largest honest number in this addendum: the room cavity's
engineering problem is not its energy, it is holding five
thousand square metres of plate off a wall against a six-tonne
pull that never switches off.

### 3.3 Holding the gap — the thermal requirement in plain terms

A gap is held by its mounts, and mounts move when their
temperature moves. Gold expands by about 14.2 millionths of its
length per degree. To keep a gap from drifting by more than a
tenth of itself across a one-metre mount path:

- at a 1 micrometre gap, the mount temperature must hold steady
  to about **7 thousandths of a degree**;
- at a 100 nanometre gap, to about **0.7 thousandths of a
  degree**.

That is millikelvin-class stability — thousandths of a degree —
and it is stated plainly so the demand is on the sheet, not
discovered later. The control source is the ship's own plant:
the fusion core's cooling system and its radiator array, which
in the design of record rejects **5.79 gigawatts** of waste
heat — a thermal plant of that size holds a plate room steady
as a minor load on its capacity. What the cooling holds steady
is the temperature; the slow drift that remains is taken out by
the **piezo trim** of the base sheet (Section 1.2 of the base
specification), the same actuators that hold the bench stack.
Cooling for steadiness, piezo for drift: between them the gap
is a control problem, and control problems are what the ship
is good at. None of this changes the energy in the gap, which
the gap's width alone sets (Section 5).

---

## 4. Dual tuning — both spaces at the same time

Brian's arrangement, written as he described it: **the two
engines wired together through the tuning forks, both variables
of open space tuned at the same time.**

- **One TF-002 fork pair serves each cavity** — the core stack
  and the room lining each carry the programme's reference forks,
  440.00 hertz, piezo-driven, read back differentially.
- The drive and sense wiring follows **Amendment T-1**: Tesla
  coils as the resonant supply stage on the drive side, a coil
  pair carrying the pickup across galvanic isolation on the
  sense side, exactly as in the base sheet's Section 2.
- The two pairs are wired to **one supervisory loop**, in the
  pattern of **Amendment S-1**: the forks measure, the loop
  compares the two cavities' readings against each other and
  against the set points, and the piezo trims act. One loop,
  two cavities, tuned together — a reading in either space is
  checked against the other in the same pass, which is what
  "tuning them both in at the same time" means as an engineered
  arrangement.
- As on the bench, the forks earn their place twice over: they
  hold the reference the trims steer by, and their known
  frequency gives each cavity's force channel a lock-in signal
  to dig its measurement out of the noise.

---

## 5. The standing physics — stated once, plainly

**Tuning is measurement and control.** The forks read the two
cavities and steer their trims; they put no energy into either
space beyond their own drive, and drive energy is an input, not
an amplification (base sheet, Section 2).

**The two cavities' energies add — the pair is a pair, not a
multiplier.** Each cavity keeps the number its own gap sets.
Two spaces tuned together are two spaces, each standing on its
own rung of the ladder; nothing in wiring them together, tuning
them together, or holding them at one temperature raises either
density.

**Verdict lines.** The requirement of record is
**rho = −1.656 x 10^40 J/m^3**.

- Cavity One at 100 nanometres: −4.334 J/m^3 — **39.6 orders
  short**. At 1 micrometre: 43.6 orders short. Bounding case
  (the open 2.455 m space): 69.1 orders short.
- Cavity Two at 100 nanometres: −4.334 J/m^3 — **39.6 orders
  short**, the same density as Cavity One, because the density
  is set by the gap and the gaps are the same. At 1 micrometre:
  43.6 orders short.
- **Combined:** the two cavities together store
  **−2.17 x 10^-3 joules** at 100 nanometres — the plain sum of
  −1.30 x 10^-6 and −2.17 x 10^-3. Densities in separate volumes
  do not add, so the combined density verdict is the same
  **39.6 orders short**: the second variable of open space
  doubles the arrangement, not the density.

The two-space arrangement is Brian's design, and as an
instrument it is coherent: two real cavities, really tuned, with
one honest structural load (Section 3.2) and one honest control
demand (Section 3.3). It is not a source at the shell's scale,
and this sheet claims nothing against the source hunt's verdict.
No gate, ledger, or EH-001 number changes.

---

## 6. Open items carried forward

The base sheet's open items (Section 5.4 of the base
specification) stand unchanged. This addendum adds one:

6. **Ship fit of the two-space arrangement:** Cavity One's
   plates around the core vessel and Cavity Two's room lining
   are written here as Brian's design study. Drawing them into
   the ship's design of record — stations, masses, and a balance
   re-check — is a separate order, as the base sheet's item 5
   already provides.

---

*Working numbers: `~/workspace/casimir_engine/casimir_engine_numbers.json`,
key `two_space` (controls re-run, Cavity One at both gaps and the
bounding case, Cavity Two at both gaps, thermal-holding
arithmetic, combined totals), computed by
`compute_two_space.py` alongside the base sheet's `compute.py`.
Sources of record: the plate law and Casimir family, Addendum
A9, master file section 5.5; the control ladder, the P<0 hunt
(`hunt_results.json`); Rev G geometry (copper ring radius
12.500 m, radial gap 2.455 m); the cage diameter of record,
49 m; the core design point (10 keV D-T) and the 5.79 GW
waste-heat radiator figure, EH-001 design of record; the fork
specification, TF-002 Rev C with Amendments S-1 and T-1. No
monetary figures appear in this sheet, per standing rule.*

----- END VERBATIM DOCUMENT -----

### CASIMIR_ENGINE_FOURTH_POWER_REBUILD.md

Source of record: `/home/hatch/workspace/your_files/CASIMIR_ENGINE_FOURTH_POWER_REBUILD.md`

----- BEGIN VERBATIM DOCUMENT -----

# THE CASIMIR ENGINE — FOURTH-POWER REBUILD STUDY

**Brian's order, voice call of 2026-11-28: rebuild the Casimir
engine design around the fourth-power law.**

The Casimir pressure between plates falls as the fourth power of
the gap — pressure proportional to 1/d^4, energy density the
same — and that exponent is not negotiable: it is the measured
physics of this universe, and no redesign changes it. This study
takes the other road. It asks what happens if the engine is
designed *for* the fourth power instead of against it: what is
the best machine the law allows, and what are its real numbers?

**Status of this sheet:** a design study and revision proposal.
It builds on the bench specification of record
(`CASIMIR_ENGINE_SPEC.md`) and its two-space addendum
(`CASIMIR_ENGINE_TWO_SPACE_ADDENDUM.md`), recomputes their
arrangements at the gaps the law rewards, and proposes revised
design parameters in Section 4. **Nothing in Section 4 is
adopted.** The design of record changes only on Brian's later
ruling. No gate, verdict, or ledger figure anywhere in the
programme moves.

---

## 1. The gap ladder

### 1.1 Positive controls — run first, hard gate

The plate law of the record — energy density
u = −pi^2 hbar c / (720 d^4), pressure P = 3u, perfect
conductor, zero temperature (Addendum A9 of the master file) —
was checked against the programme's own ladder before any new
figure was computed:

- At d = 1 micrometre, computed **−4.334 x 10^-4 J/m^3**; the
  record (the P<0 hunt's Casimir ladder) reads
  **−4.334 x 10^-4 J/m^3**. Exact agreement.
- At d = 1 nanometre, computed **−4.334 x 10^8 J/m^3**; the
  record reads **−4.334 x 10^8 J/m^3**. Exact agreement.
- At d = 100 nanometres, computed **−4.334 J/m^3** and
  **13.00 Pa** — the bench specification's own headline line,
  reproduced exactly.
- The record's comparison at 1 nanometre reproduces: computed
  31.58 orders short of the requirement, record 31.6.

**Controls pass.** Every figure below comes from the same law,
except where the Lifshitz correction of Section 3.3 is applied
and labelled.

### 1.2 The ladder, computed

Force per square metre is the pressure itself; it is also the
force on one of Cavity One's one-square-metre plates. The bench
column uses the specification's plates — 100 mm diameter,
7.854 x 10^-3 m^2 per gap.

| Gap | Energy density u (J/m^3) | Pressure = force per m^2 (Pa) | Force per bench gap (N) | Stored energy per bench gap (J) | Orders short |
|---|---|---|---|---|---|
| 1 micrometre | −4.334 x 10^-4 | −1.300 x 10^-3 | −1.021 x 10^-5 | −3.404 x 10^-12 | 43.6 |
| 300 nanometres | −5.350 x 10^-2 | −1.605 x 10^-1 | −1.261 x 10^-3 | −1.261 x 10^-10 | 41.5 |
| 100 nanometres | −4.334 | −13.00 | −1.021 x 10^-1 | −3.404 x 10^-9 | 39.6 |
| 30 nanometres | −5.350 x 10^2 | −1.605 x 10^3 | −12.61 | −1.261 x 10^-7 | 37.5 |
| 10 nanometres | −4.334 x 10^4 | −1.300 x 10^5 | −1.021 x 10^3 | −3.404 x 10^-6 | 35.6 |
| 3 nanometres | −5.350 x 10^6 | −1.605 x 10^7 | −1.261 x 10^5 | −1.261 x 10^-4 | 33.5 |
| 1 nanometre | −4.334 x 10^8 | −1.300 x 10^9 | −1.021 x 10^7 | −3.404 x 10^-3 | 31.6 |

Reading the ladder the way the fourth power intends:

- Every factor of ten closed in the gap buys **four orders** of
  density and pressure, and three orders of stored energy per
  unit area. It is the steepest honest lever in the whole
  programme — nothing else on any sheet moves a number by four
  orders for a factor of ten.
- At 10 nanometres the ideal pressure is 1.3 x 10^5 pascals —
  about 1.3 atmospheres, matching the published rule that
  perfect mirrors feel one atmosphere near a 10.6 nanometre
  gap. At 1 nanometre the ideal pressure is 1.3 x 10^9 pascals.
- And the lever's total travel is short. From the bench's
  first-build gap of 1 micrometre down to 1 nanometre — plates
  effectively touching — the law offers twelve orders of
  density, against the 43.6 orders the requirement stands away
  at the top of the ladder. Run the law backwards and the
  point lands plainly: the gap at which the ideal plate law
  would reach the requirement of record,
  rho = −1.656 x 10^40 J/m^3, is **1.27 x 10^-17 metres** —
  some sixty times smaller than the radius of a proton. The
  lever does not run out of engineering. It runs out of
  geometry.

### 1.3 The practical floor — what actually stops the descent

Three limits, in the order they bite as the gap closes.

**Roughness and flatness.** A gap is only as real as the
surfaces are flat. The best gold surfaces ever prepared for
this measurement — template-stripped films — reach 0.4
nanometres RMS roughness, and Casimir forces have been
measured on such surfaces down to 20 nanometres of separation.
Ordinary polished and coated faces are rougher, and over wider
apertures flatness, not roughness, takes over: a 100 mm plate
can be super-polished to nanometre-class flatness, while a
one-metre plate figured like a large telescope mirror holds
tens of nanometres peak-to-valley on a good day. A working gap
must clear the combined roughness, flatness error, and tilt
residual with room to spare — which is why the floor rises
with plate size: roughly 10 nanometres for small, perfect
faces; 30 nanometres for the bench's 100 mm plates; 100
nanometres for square-metre plates.

**Pull-in — the stiffness wall.** The Casimir force steepens
as the gap closes (its gradient grows as 1/d^5), so a plate
held on any spring, piezo stacks included, has a stability
condition: the mount's stiffness must exceed the force
gradient, k > 4|F|/d, or the plate snaps shut — the same
pull-in instability that MEMS engineers design against. The
floors, computed from the ladder:

- Bench gap: 41 N/m at 1 micrometre; 1.68 x 10^4 N/m at
  300 nanometres; **4.08 x 10^6 N/m at 100 nanometres**;
  **1.68 x 10^9 N/m at 30 nanometres**; 4.08 x 10^11 N/m at
  10 nanometres.
- One-square-metre gap: **5.20 x 10^8 N/m at 100 nanometres**;
  2.14 x 10^11 N/m at 30 nanometres.

Set against the actuator catalogue (Physik Instrumente
datasheets): single piezo stacks run from 12 N/micrometre to
267 N/micrometre in the multilayer range, and the stiffest
power stacks reach about 2,000 N/micrometre — 2 x 10^9 N/m.
The specification mounts three stacks per plate, in parallel.
So at 100 nanometres the bench floor is cleared about six
times over by one small 24 N/micrometre stack, and about
seventy times over by the specified three mid-range stacks. At 30 nanometres the floor is cleared only by
three of the stiffest power stacks in the catalogue, with a
margin of about 3.6 — holdable, but only with redesigned
mounts, and with the plate's own flexure (which softens any
mount in series) still to be engineered out. At 10 nanometres
the floor stands some seventy times beyond the best aggregate
the catalogue offers: the plates snap together, and no active
control loop outruns a mechanical instability of that size.
Note what does *not* bind: force authority. Catalogue blocking
forces run from 190 N to 80 kN, while the steady pull at every
holdable rung is at most 12.6 N per bench gap. The piezos are
strong enough everywhere. It is their stiffness that runs out.

**Thermal drift.** The addendum's method — gold expanding at
14.2 millionths per degree over a one-metre mount path, drift
budgeted at a tenth of the gap — gives the holding demands:
7 thousandths of a degree at 1 micrometre, **0.7 thousandths
of a degree at 100 nanometres**, 0.21 thousandths of a degree
at 30 nanometres. Millikelvin-class throughout: a control
problem the ship's cooling plant and the piezo trims are built
for, and one more reason 30 nanometres belongs to small plates
on short mount paths, not to room linings.

**The floor, stated once.** Bench stack, as specified:
100 nanometres, comfortably. Bench stack with redesigned
mounts: 30 nanometres, at a 3.6-times stiffness margin.
Square-metre plates, ship or bench: 100 nanometres, set by
flatness. Below about 10 nanometres, at any size: not
holdable — roughness, flatness, and pull-in close the door
together.

---

## 2. The ship arrangement, re-priced

### 2.1 At the best holdable gap — 100 nanometres

Cavity One (four one-square-metre plates at the core vessel,
three gaps) and Cavity Two (the engineering-room lining,
5,000 m^2, one cavity), at the 100 nanometre gap Section 1.3
finds holdable at their areas:

| Cavity | Force the structure resists | Stored energy (J) |
|---|---|---|
| Cavity One, per gap | 13.00 N | −4.334 x 10^-7 |
| Cavity One, three gaps | — | −1.300 x 10^-6 |
| Cavity Two, whole lining | 65,006 N | −2.167 x 10^-3 |
| Combined | — | −2.168 x 10^-3 |

These reproduce the two-space addendum's figures exactly —
the re-price at the holdable gap confirms them, and the
addendum's reading stands: the room cavity's engineering
problem is not its energy but the six-and-a-half-tonne steady
pull and the millikelvin holding.

### 2.2 The 30 nanometre bound — what the law offers one rung down

Priced in full, because the fourth power makes the offer
large — and labelled a bound, because Section 1.3 finds it
not holdable over square metres:

| Cavity | Force the structure resists | Stored energy (J) |
|---|---|---|
| Cavity One, per gap | 1,605 N | −1.605 x 10^-5 |
| Cavity One, three gaps | — | −4.815 x 10^-5 |
| Cavity Two, whole lining | 8.026 x 10^6 N | −8.026 x 10^-2 |
| Combined | — | −8.030 x 10^-2 |

One factor of 3.33 in the gap multiplies every force and
density by 123. Cavity Two's pull becomes **8.03 x 10^6
newtons — the weight of some 820 tonnes**, held off a wall
that would have to be flat to nanometres across a 49 metre
bay, at a thermal holding of 0.21 thousandths of a degree.
The structure could be built to resist the pull; the flatness
cannot be built at all. That is the honest shape of the
fourth power's bargain at ship scale: the reward is real, and
it is priced in a currency — nanometre flatness over metres —
that does not exist.

### 2.3 The standing comparison — stated once, plainly

Against the requirement of record,
rho = −1.656 x 10^40 J/m^3: the ship arrangement at its best
holdable gap stands **39.6 orders of magnitude short**; at
the 30 nanometre bound, **37.5 orders short**; and the ladder
itself, extrapolated to plates in contact at 1 nanometre,
stands 31.6 orders short. Densities in separate volumes do
not add, so no arrangement of the two cavities changes the
density verdict. Designing for the fourth power buys real
orders — four of them between the first-build gap and the
holdable floor — and the requirement is forty orders away.
Both halves of that sentence are the finding.

---

## 3. What designing for the fourth power actually buys

### 3.1 Area — the linear lever

Force and stored energy scale exactly with plate area;
density does not move. Ten times the lining is ten times the
pull and ten times the stored joules, at the same 39.6 orders
short. Area is how you build a bigger *instrument* — a larger
force signal, a heavier structural load — and it is the right
lever for measurement. It is not a lever on the verdict.

### 3.2 Gap — the steep lever, and its ceiling

The gap is the only steep lever, and Section 1 is its full
accounting: four orders per factor of ten, twelve orders of
total travel from one micrometre to contact, a hard floor set
by surfaces and stiffness, and a requirement that would need
a gap of 1.27 x 10^-17 metres. Designing for the fourth power
means spending the lever where it can actually be spent —
from the first-build micrometre down to the holdable floor —
and banking those four orders honestly, not pretending the
lever travels further than geometry allows.

### 3.3 Materials — the Lifshitz discount, priced in

The ladder above is the perfect-conductor limit. Real gold
reflects imperfectly above its plasma frequency, and the
Lifshitz formula — the master formula of Addendum A9 — prices
the difference. For this study the Lifshitz pressure integral
was evaluated numerically at zero temperature for gold, with
the sourced parameters of the Casimir literature
(h-bar omega_p = 9.03 eV, h-bar gamma = 34.5 meV, plasma
wavelength 137.4 nm), in both the plasma and Drude models.
The integrator was gated on a control of its own: run with
perfect-conductor reflections, it returns the plate law
exactly (eta = 1.000 at every gap), and doubling its
resolution moves no figure in the fourth decimal. The
reduction factor eta_F — real force over ideal force — comes
out:

| Gap | eta_F, plasma model | eta_F, Drude model |
|---|---|---|
| 1 micrometre | 0.894 | 0.878 |
| 300 nanometres | 0.711 | 0.699 |
| 100 nanometres | 0.443 | 0.437 |
| 30 nanometres | 0.197 | 0.196 |

Cross-checks from the published literature: a Drude-model
evaluation in the Lambrecht–Reynaud course literature gives
0.440 at 100 nanometres — this computation's 0.437; the same
source's tabulated-optical-data values are 0.48 at
100 nanometres, 0.81 at 500 nanometres, and 0.96 at
3 micrometres. The models and the data agree on the story:
**at 100 nanometres, real gold returns roughly forty-five
hundredths of the ideal force** — less than the six- to
seven-tenths the bench specification quoted as its rough
figure, which stood at the optimistic end of the range. At
30 nanometres the return falls to about a fifth. Two honest
consequences:

- Every ideal-law figure in Sections 1 and 2 is an upper
  bound. The structure sized on the ideal law is sized
  conservatively — the real pull is smaller — while the real
  stored energy and density are smaller too: gold-faced at
  100 nanometres, the density is about −1.9 J/m^3, and the
  shortfall is about **39.9 orders**, not 39.6.
- No facing material escapes the discount. The perfect
  conductor is a ceiling, not a choice: aluminium is no
  better than gold at these gaps, and every real metal
  approaches the ideal only at gaps well above its plasma
  wavelength, where the force itself has already fallen away.
  Material choice moves the answer by tens of percent.
  The gap moves it by orders. That ordering *is* the design
  doctrine of the fourth power.

Temperature, for completeness: at gaps of 100 nanometres and
below, the room-temperature correction to the force is below
one part in ten thousand (the thermal wavelength at 300 K is
7.63 micrometres, far above the gap). Cooling the plates buys
nothing at the design gaps; it earns its place only at
micrometre gaps, and as drift control, not as force.

### 3.4 Motion — the dynamical Casimir, the one door motion opens

Motion enters this family in exactly one place: the dynamical
Casimir effect, where a boundary moved fast enough converts
drive energy into real photons. Its measured benchmark is
Wilson and colleagues (Nature 479, 376, 2011): a
superconducting circuit whose electrical boundary was
modulated at about 11 gigahertz, an effective boundary
velocity of a few percent of the speed of light, producing
photon pairs whose frequencies sum to the drive frequency —
photons of about 3.6 x 10^-24 joules each at half the drive
frequency, counted statistically, photon by photon.

Set the bench's fork drive beside it, from the record: the
TF-002 pair breathing a gap by plus-or-minus 10 nanometres at
440 hertz moves the boundary at 2.8 x 10^-5 metres per second
— 9.2 x 10^-14 of the speed of light, twelve orders below the
circuit's effective velocity — and a photon at its pair
frequency carries 1.46 x 10^-31 joules. The ceiling is not a
matter of degree but of bookkeeping, and it is absolute:
**every dynamical-Casimir photon is paid for by the drive.**
The effect converts energy; it cannot amplify it, and it
cannot raise a gap's stored negative energy above the static
value its width sets. What motion honestly buys this engine
is what the bench specification already claims for it — the
fork drive moves the force signal to a known frequency, where
lock-in detection digs it out of the noise. Motion is the
measurement's friend. It is not a source.

---

## 4. The rebuilt specification — PROPOSAL, not adopted

The following parameters are proposed as a revision to the
Casimir engine specification, for Brian's ruling. They change
nothing until he rules.

### 4.1 Bench stack (revised)

1. **Gap targets:** 100 nanometres primary, as specified;
   **30 nanometres as the engineered stretch rung** — the
   design point this rebuild adds.
2. **Mounts for the stretch rung:** aggregate stiffness per
   plate of at least 6 x 10^9 N/m (three PICA-class power
   stacks of about 2,000 N/micrometre, or a flexure of equal
   stiffness), giving a 3.6-times margin over the 30 nanometre
   pull-in floor of 1.68 x 10^9 N/m — the thinnest margin on
   this sheet, stated as such. For 100 nanometre service, the
   specified mounts stand, with a seventy-times margin.
3. **Faces:** template-stripped gold, roughness at or below
   0.5 nanometres RMS; flatness at or below 3 nanometres
   peak-to-valley across the 100 mm aperture for 30 nanometre
   service (10 nanometres for 100 nanometre service).
4. **Expectations priced with the Lifshitz discount:** the
   force channels should be ranged for 0.44 of the ideal force
   at 100 nanometres and 0.20 at 30 nanometres, with the
   ideal law retained as the conservative bound for all
   structural and safety figures.

### 4.2 Ship cavities (revised)

5. **Cavity One:** hold **100 nanometres**. Per-gap mount
   aggregate at least 5 x 10^9 N/m (ten times the
   5.20 x 10^8 N/m pull-in floor); plate flatness at or below
   10 nanometres peak-to-valley per square-metre plate;
   thermal holding at the addendum's 0.7 thousandths of a
   degree per metre of mount path. Structural allowance:
   13.00 N per gap on the ideal law.
6. **Cavity Two:** hold **100 nanometres**, built as tiles of
   about one square metre, each tile inheriting Cavity One's
   per-tile mount, flatness, and holding specification.
   Structural allowance: **65,006 N** total steady pull on
   the ideal law (real gold: about 29,000 N at eta_F = 0.44).
   **30 nanometres is expressly not proposed for the lining** —
   8.03 x 10^6 N of pull against a flatness that cannot be
   built (Section 2.2).
7. **Bookkeeping:** stored-energy and density figures for
   both cavities to be quoted on the ideal law with the
   gold discount stated beside them — at 100 nanometres,
   combined stored energy −2.17 x 10^-3 J ideal, about
   −9.6 x 10^-4 J at eta_F = 0.44; density −4.334 J/m^3
   ideal, about −1.9 J/m^3 in gold; shortfall 39.6 orders
   ideal, about 39.9 in gold.

### 4.3 What the proposal does not contain

No new exponent, no new material claim, no amplification, and
no rung below 30 nanometres proposed for anything that must
hold a gap. The 10 nanometre and 3 nanometre rows of the
ladder stand in this study as the law's arithmetic, labelled
unholdable, exactly as the bench specification labelled its
own 10 nanometre row: there to show the slope, not as build
targets.

---

## 5. Verdict of the study

Designing for the fourth power is worth doing, and this study
does it: the rebuilt engine takes the four orders the gap
lever honestly offers between a micrometre and the holdable
floor, prices the real-metal discount the first specification
left rough, sets its mounts by the stiffness wall rather than
by hope, and writes its ship cavities at the gap their areas
can actually hold. The best machine the law allows is a
better instrument in every particular — and it stands, in
gold, some 39.9 orders of magnitude from the requirement of
record, because the requirement would need a gap sixty times
smaller than a proton. The exponent was never the enemy. It
is simply the shape of the space between two plates, and the
engine is now designed to its shape.

---

*Working numbers: `~/workspace/casimir_engine/casimir_engine_numbers.json`,
key `fourth_power_rebuild` (controls, the seven-rung ladder with
pull-in stiffness floors, the ship re-price at both gaps, thermal
holding, the Lifshitz reduction factors with their perfect-conductor
integrator control, the dynamical figures), computed by
`compute_rebuild.py`. Sources: the plate law and Casimir family,
Addendum A9, master file section 5.5; the control ladder, the P<0
hunt (`hunt_results.json`); the bench specification and two-space
addendum of this engine; gold Drude parameters (h-bar omega_p =
9.03 eV, h-bar gamma = 34.5 meV) and the Lambrecht–Reynaud
reduction-factor cross-checks (0.440 Drude model, 0.48 / 0.81 /
0.96 from tabulated optical data at 0.1 / 0.5 / 3 micrometres),
Casimir literature of record; template-stripped gold roughness
(0.4 nm RMS) and the 20–100 nm measurement range, Ederth and
successors; actuator stiffness and blocking-force ranges, Physik
Instrumente PICMA and PICA datasheets; the dynamical benchmark,
Wilson et al., Nature 479, 376 (2011). No monetary figures appear
in this sheet, per standing rule.*

----- END VERBATIM DOCUMENT -----

### CASIMIR_ENGINE_STYLES_SURVEY.md

Source of record: `/home/hatch/workspace/your_files/CASIMIR_ENGINE_STYLES_SURVEY.md`

----- BEGIN VERBATIM DOCUMENT -----

# The Casimir Engine — Styles Survey

**Different configurations from the open literature, assessed against Brian's engine**
**Date:** 2026-11-28 · **Status:** SURVEY ONLY — findings for Brian to rule on. No design change is made or implied.
**Companion documents:** `CASIMIR_ENGINE_SPEC.md` (bench spec of record), `CASIMIR_ENGINE_TWO_SPACE_ADDENDUM.md`, `CASIMIR_ENGINE_FOURTH_POWER_REBUILD.md`, `CASIMIR_ENGINE_TIGHTEST_GAP_ADDENDUM.md` (30 nm adopted as the bench design target; ship cavities held at 100 nm).

---

## The standing line

**No style in this survey changes the quantum-inequality bound or the orders-short verdict.** Against the requirement of record, ρ = −1.656×10⁴⁰ J/m³, the ideal plate law stands 39.6 orders short at the ship cavities' 100 nm gap and 37.5 orders short at the bench's adopted 30 nm target (38.2 orders with real gold faces). Every style below changes some combination of geometry, force direction, control, switching and measurability. None changes the energy ledger. Where a paper's own numbers contradict its abstract's adjectives, this survey follows the numbers.

All scales below are traced to the primary source named. Brian's own reference ladder, used throughout for comparison: at 100 nm the ideal law gives an energy density of −4.334 J/m³ and a pressure of 13.00 Pa; at 10 nm the pressure is about 1.3 atmospheres.

---

## 1. Sphere–plate and other non-parallel geometries

**What it is.** One surface is curved — a sphere, a lens, crossed cylinders — so the gap is set by a single point of closest approach and there is no parallelism to hold. The force follows the sphere–plate law F = −π³ħcR/(360d³), already in the family of record: a third-power law in the gap, set by the radius R.

**Who and what scale.** Lamoreaux's 1997 demonstration (S. K. Lamoreaux, *Phys. Rev. Lett.* 78, 5 (1997)) used a spherical lens of radius 11.3 cm against a flat plate on a torsion pendulum, over separations of 0.6 to 6 µm, with agreement with theory at the 5% level; the force is of order one nanonewton at the 0.6 µm closest approach and of order a piconewton at 6 µm. The genuinely parallel-plate measurement is the hard one by contrast: Bressi, Carugno, Onofrio and Ruoso (*Phys. Rev. Lett.* 88, 041804 (2002)) held chromium-coated surfaces parallel over 0.5 to 3.0 µm and reached 15% precision. Cylinder geometries (cylinder against plate, quasi-concentric cylinders as a null experiment) exist as worked proposals in the review literature (Dalvit and co-workers, arXiv:0801.4551) rather than as built engines.

**What it would change in his engine.** Alignment, and only alignment — but that is not nothing. The fourth-power rebuild found his bench limit is stiffness and flatness, not force; a curved test surface deletes the parallelism problem entirely. As an engine geometry it is a step backwards: the boxed volume collapses to the neighbourhood of one point, so the stored energy per device falls far below the plate stack's. The honest use is as a **witness cell** beside the stack — a sphere–plate channel whose d⁻³ law calibrates the force readout while the plates do the boxing.

**What it cannot change.** The density at the gap. Curvature redistributes where the force acts; the energy density at the closest point is still the plate law's.

## 2. MEMS actuators and Casimir oscillators — the styles actually built

**What it is.** Micromachined devices in which the Casimir force is not measured by an external instrument but does mechanical work inside the device: deflecting a plate, rotating a rotor, shifting an oscillator's frequency into bistability.

**Who and what scale.** Chan, Aksyuk, Kleiman, Bishop and Capasso (*Science* 291, 1941 (2001)) built a micromachined torsional device — a polysilicon plate a few hundred micrometres across, suspended on thin torsional rods — and showed the Casimir attraction to a spherical metallic surface rotating the plate, with the rotation against separation in agreement with calculation. The companion paper (Chan et al., *Phys. Rev. Lett.* 87, 211801 (2001)) drove the same class of device as an oscillator with surfaces at 100 nm and below, and observed frequency shifts, hysteresis and bistability caused solely by the Casimir force: the first oscillator whose nonlinearity is the vacuum force itself. Zou and co-workers (*Nature Communications* 4, 1845 (2013)) put both interacting parts on one silicon chip — a force-sensing beam about 100 µm long facing an electrostatically driven counterpart, patterned in a single lithographic step so the parallelism is made by the lithography, not by adjustment — and reported gap drift below 10⁻⁵ nm per second.

**What it would change in his engine.** This is the only family in the survey with working hardware in his size class, and it speaks directly to his binding constraint. His stack holds its gap with piezo stacks and tilt trim against a stiffness floor; the on-chip style holds its gap by construction. A lithographed small-gap cell is the demonstrated route to parallelism and long-term gap stability that no actuator loop has matched. The oscillator work also validates his forks' day job: a resonator's frequency and bistability read the force, which is exactly the sensing principle Amendment S-1 assigns to the TF-002 pair.

**What it cannot change.** The forces are the plate law's forces at the same gaps. MEMS styling buys control and stability, not magnitude.

## 3. Corrugated and nanostructured surfaces — lateral forces, and the enhancement claims checked

**What it is.** One or both surfaces carry a periodic pattern — sinusoidal corrugations, lamellar gratings, trench arrays. The normal force changes, and a new component appears: a **lateral** force that depends on the relative phase of the two patterns and tries to register them.

**Who and what scale.** The lateral force is measured, not just computed: Chen, Mohideen, Klimchitskaya and Mostepanenko (*Phys. Rev. Lett.* 88, 101801 (2002); *Phys. Rev. A* 66, 032113 (2002)) measured a lateral force amplitude of 3.2×10⁻¹³ N at 221 nm separation between a corrugated gold sphere and plate, sinusoidal in the phase shift. Exact scattering calculations put the lateral force below the proximity-force estimate (0.20 pN against 0.28 pN in the case computed).

**The enhancement claims, checked against the papers' own numbers.** They fail. Intravaia and co-workers (*Nature Nanotechnology* 8, 859 (2013)) measured the force on a high-aspect-ratio lamellar gold grating with 100 nm features and found a strong **reduction**: above about 400 nm separation the measured force falls faster than the fourth-power law and is more than twice smaller than the flat-surface estimate. Messina, Maia Neto, Guizal and Antezza (*Phys. Rev. A* 92, 062504 (2015)) computed the sphere–grating force exactly and found the naive estimate overstates the attraction. Measurements on silicon trench arrays (Chan, Bao, Zou and co-workers) found forces up to 20% below pairwise-additive estimates and about twice smaller than perfect-conductor expectations. No measurement in the literature shows a structured surface beating the ideal flat-plate law at the same minimum gap. Structuring spends normal force to buy lateral force and control.

**What it would change in his engine.** A transmission and registration style. Ashourvan, Miri and Golestanian (*Phys. Rev. Lett.* (2007), arXiv:quant-ph/0701212) proposed a non-contact rack and pinion driven by the lateral force — corrugated rack and pinion exchanging force through vacuum with no touching parts — and Cavero-Peláez, Milton, Parashar and Shajesh (arXiv:0805.2777) computed the corrugated-cylinder version, non-contact gears; a frustrated two-rack variant followed (*Applied Physics Letters* 92, 113103 (2008)). None has been built. For his engine the realistic gain is narrower and real: a corrugated witness pair gives a lateral registration signal — a self-centring readout of plate alignment — at the cost of normal force in that pair. As a power surface it is a downgrade.

**What it cannot change.** The normal energy density goes down, never up. Any source claiming grating "enhancement" of the Casimir force is comparing against the wrong baseline.

## 4. Casimir torque — the rotary style

**What it is.** Between birefringent (direction-dependent) materials, the vacuum exerts a torque that tries to align the optical axes, varying as sin 2θ with the misalignment angle. Predicted in the 1970s (Parsegian and Weiss; Barash); an engine style built on rotation rather than approach.

**Who and what scale.** Somers, Garrett and Munday (*Nature* 564, 386 (2018)) made the first quantitative measurement: a nematic liquid crystal against a birefringent crystal across a spacer of tens of nanometres, with measured torque densities down to a few nanonewton-metres per square metre at those separations.

**What it would change in his engine.** A rotary channel where he currently has none: torque couples to orientation, not gap. Priced honestly against his plates, a few nN·m per m² over a bench plate's area is of order 10⁻¹¹ N·m — nothing as an actuator, and his two-axis tilt trim is a positioning problem the torque is far too weak to solve. As a sensing principle it is real but weaker than the capacitive and interferometric readouts his spec already carries.

**What it cannot change.** Anything in the ledger; and it does not scale to his areas at useful strength.

## 5. Dynamical Casimir setups — modulated boundaries

**What it is.** Shake the boundary fast enough and the vacuum answers with real photons: the dynamical Casimir effect. Because no mechanical mirror can move at the required effective speed, both demonstrations modulate an electrical boundary condition in a superconducting circuit instead — the style his film THE WALL AND THE DEBT already shows.

**Who and what scale.** Wilson and co-workers (*Nature* 479, 376 (2011)) terminated a coplanar transmission line with a SQUID and modulated the boundary at about 11 GHz, giving the effective mirror a speed of a few percent of the speed of light; they detected real photon pairs and two-mode squeezing, each photon carrying of order 10⁻²⁴ J, with every joule of it drawn from the modulation drive. Lähteenmäki, Paraoanu, Hassel and Hakonen (*Proceedings of the National Academy of Sciences* 110, 4234 (2013)) embedded a Josephson metamaterial of 250 SQUIDs in a 5.4 GHz cavity, modulated the effective cavity length by a few percent, and extracted the full covariance matrix of the emitted radiation — photon pairs symmetric about half the pump frequency, with the predicted bimodal spectrum.

**What it would change in his engine.** It changes the drive, not the plates. His forks breathe the stack at 440 Hz; a photon at 440 Hz carries about 3×10⁻³¹ J (his spec's own §4 figure), and a mechanical boundary at audio frequency is some nineteen orders of frequency below the demonstrated devices. If a dynamical element were ever wanted, it would be a separate cryogenic SQUID circuit — a photon source and a measurement channel — not a role the forks can grow into. The forks stay mechanical.

**What it cannot change.** The direction of the energy flow. The dynamical effect converts drive energy into photons; it is a transducer with the drive as its power supply, never an amplifier of the vacuum. His rebuild states this line already, from Wilson et al. themselves.

## 6. Moving plates — Casimir friction

**What it is.** Two surfaces in relative lateral motion should, on some calculations, feel a non-contact frictional drag from the vacuum — quantum friction. As an engine style it would be a brake or a drag coupling, never a drive.

**Who and what scale.** The theory is genuinely unsettled: Pendry's calculations (*New Journal of Physics* 12, 033028 (2010)) predict a frictional force, while Philbin and Leonhardt's exact Lifshitz calculation found exactly zero for general dielectrics, and Leonhardt's comment argues the frictional reading as framed would permit unlimited extraction from the vacuum. A 2024 preprint (Xu, Ju, Shen, Jin, Jacob and Li, arXiv:2403.06051) claims the first measurement, using two mechanical oscillators whose low resonant frequencies amplify the effect at low relative velocities by several orders of magnitude, reporting a force linear in velocity. It is a preprint claim in a contested field, not a settled result, and no device of any kind has been built on it.

**What it would change in his engine.** Nothing he would want. Friction is a loss channel: to the extent it exists, lateral motion of his plates dissipates energy into it. This is a style to design around, not adopt.

**What it cannot change.** It produces no usable work in any version of the theory.

## 7. Repulsive configurations — the self-spacing cavity

**What it is.** Choose the materials and the medium so the force changes sign: with permittivities ordered ε₁ < ε₃ < ε₂ across the gap, the force repels (already in his record). Balanced against an attraction, repulsion gives something no attractive cavity has — a stable equilibrium separation, a gap that holds itself.

**Who and what scale.** The measured case is fluid-mediated: Munday, Capasso and Parsegian (*Nature* 457, 170 (2009)) measured a gold sphere against a silica plate in bromobenzene, finding repulsion inside about 80 nm with forces of tens of piconewtons — weaker than the attractive case, and inseparable from the liquid. The equilibrium principle was then demonstrated as self-assembly: Munkhbat and co-workers (*Nature* 597, 214 (2021)) showed gold flakes 5 µm across and 30 nm thick, suspended in salty water, pairing up and holding a separation of about 150 nm (a 100–200 nm band) for weeks, Casimir attraction balanced against electrostatic repulsion, the gap tunable through the solution. In vacuum, no repulsive Casimir force between material bodies has been measured. The vacuum route most often cited — topological-insulator plates whose magnetoelectric response flips the sign at short range (Grushin and Cortijo, *Phys. Rev. Lett.* 106, 020403 (2011)) — is a calculation only, unmeasured after more than a decade.

**What style of engine it would make.** A **levitating, self-spacing cavity**: plates that find and keep their own gap with no actuators and — the point that matters for his design — no snap-in, because the equilibrium is stable rather than balanced on a stiffness floor. That is precisely the failure mode his fourth-power rebuild priced: his mounts must outrun the pull-in gradient, and a repulsive-balanced gap has no pull-in to outrun.

**What it cannot change.** The energy density at the equilibrium gap is the same Lifshitz density, and the demonstrated versions need a fluid in the gap. His bench works in vacuum and his ship cavities are vacuum volumes; bromobenzene is not a shipboard medium. As it stands this is the most instructive style in the survey and the least deployable in his machine.

## 8. Metamaterial and hyperbolic-material boundaries

**What it is.** Engineer the boundary's electromagnetic response — magnetic metamaterials, hyperbolic media with direction-dependent permittivity — to reshape or even reverse the force.

**Who and what scale, with the claims checked.** Rosa, Dalvit and Milonni (*Phys. Rev. Lett.* 100, 183602 (2008)) generalised the Lifshitz formula to magnetodielectric metamaterials and found the predicted repulsion **decreases with magnetic dissipation, and even a small Drude background in a metal-based metamaterial makes attractive a force otherwise predicted repulsive**. Rosa's follow-up (arXiv:0909.2835 (2009)) showed that with the standard metamaterial permeability model, repulsion is impossible: the Casimir force is broadband, integrating over imaginary frequencies up to about c/d, while magnetic response lives in a narrow band far below that. The widely repeated claim of a Casimir energy some 10¹¹ times the free-space value (Zhao and Miao, arXiv:1110.1919) concerns a designed thermal construction in an analogue "Rindler space" metamaterial — it is not a measured force, and it does not touch the zero-temperature density at a held gap. The honest hyperbolic result is small: Wang and co-workers (*Nanotechnology* 33, 245001 (2022)) computed a lateral force on a rotating 50 nm particle near a hyperbolic metamaterial enhanced about fourfold over bulk material — a factor of four, on a nanoparticle.

**What it would change in his engine.** Nothing that survives the papers' own numbers. No metamaterial boundary has produced a measured force beyond the ordinary Lifshitz values for real materials, and the repulsion proposals fail on their own dissipation terms.

**What it cannot change.** The broadband integral is the wall: a boundary that responds only in a narrow frequency band cannot rewrite a force accumulated over all frequencies.

## 9. Superconducting boundaries — the switchable plate

**What it is.** Cool a boundary through its superconducting transition and its far-infrared reflectivity changes, so the Casimir energy changes with it: a boundary whose force can be switched by temperature or magnetic field, with no moving parts.

**Who and what scale.** Bimonte, Calloni, Esposito, Milano and Rosa (arXiv:quant-ph/0406188) worked out the cavity version and found the relative variation of the Casimir energy across the transition is tiny — typically a few parts in 10⁸ or less — though comparable to the superconducting film's own condensation energy, which makes it testable in principle. The Archimedes experiment (the same Naples-led collaboration) has built a cryogenic balance to weigh exactly this modulation in yttrium barium copper oxide discs, chasing an expected signal force of about 5×10⁻¹⁶ N over integrations of order 10⁶ seconds; it has reported no result. A 2025 proposal (Bimonte, *Phys. Rev. B* 111, 174512) would read the force jump at a field-driven transition with existing micro-torsional oscillator technology — still a proposal. Out-of-equilibrium thermal effects near the transition are predicted at the percent level of an already small thermal pressure (of order millinewtons per square metre at sub-micrometre gaps).

**What it would change in his engine.** A control channel, in principle: force modulation with no actuator motion. In practice the modulation depth — parts in 10⁸ in equilibrium, percent-level in the most favourable thermal arrangement — is a metrology signal, not an actuation force, and it arrives with a cryogenic plant attached. His piezos modulate his gaps by orders of magnitude more, at room temperature.

**What it cannot change.** The mean force. A switch that moves the force by parts in 10⁸ leaves the ledger exactly where it was.

## 10. Casimir batteries and energy-extraction claims — the standard verdict

**What is claimed.** That a Casimir cavity can be cycled — plates allowed to fall together, doing work, then separated cheaply by switching a boundary property — so the vacuum pays out net energy.

**Who, and what the literature actually says.** The respectable ancestor is Forward's vacuum-fluctuation battery (*Phys. Rev. B* 30, 1700 (1984)): charged foliated conductors held apart electrostatically and allowed to cohere, the Casimir pull doing electrical work on the way in. Forward's own framing is a **battery** — a store that is charged by the work of separating the leaves and discharged once. The cyclic version is Pinto's engine (*Phys. Rev. B* 60 (1999)): cavity mirrors whose reflectivity is switched by optical pumping, so re-expansion should cost less than the approach paid. Scandurra's thermodynamic analysis of this machine class ("Thermodynamic properties of the quantum vacuum", arXiv:hep-th/0104127) concluded that no energy can be extracted cyclically from the vacuum. Moddel's assessment of proposed extraction methods, updated with Dmitriyeva (*Atoms* 7, 51 (2019)), reaches the same verdict for the whole mechanical class: extraction schemes using Casimir cavities violate thermodynamics principles and appear infeasible no matter how innovative their execution; the one class not excluded on principle — pumping atoms through cavities — has produced no verifiable working device.

**The plain reason.** The Casimir force is conservative: the energy is a function of the gap alone, so any cycle that returns the plates to their starting gap nets zero from the force itself. Every published cycle that appears to pay out has an external supply doing the switching or pumping, and the Casimir force is the mechanism it works through — a transducer, not a source. This is the same wall as the quantum inequality, met from the engineering side.

**What it would change in his engine.** Nothing, and it is the one family in this survey where the correct engineering decision is to spend nothing. His engine's bookkeeping already treats the forks' drive energy as an input; the battery literature is the proof that this bookkeeping is not a lack of imagination.

---

## Ranked shortlist — the styles worth Brian's ruling

1. **On-chip lithographed Casimir cell** (Zou et al., *Nature Communications* 4, 1845 (2013)) as the bench's small-gap path — parallelism made by lithography rather than held by actuators, measured gap drift below 10⁻⁵ nm/s; the only demonstrated style that attacks his binding constraint, stiffness and flatness, instead of the force.
2. **Sphere–plate witness cell** beside the plate stack (Lamoreaux 1997; Chan et al. 2001) — an alignment-proof force channel on the d⁻³ law, of order a nanonewton at sub-micrometre gaps, to calibrate the stack's readouts against.
3. **Corrugated witness pair for lateral registration** (Chen et al. 2002, measured lateral force 3.2×10⁻¹³ N at 221 nm) — a self-centring alignment signal bought with normal force; a control feature, never a power surface.
4. **Self-spacing equilibrium cavity** (Munkhbat et al., *Nature* 597, 214 (2021); Munday et al., *Nature* 457, 170 (2009)) — the only demonstrated anti-snap-in style, gaps of about 150 nm held for weeks; fluid-bound today, so a bench study unless a vacuum analogue is ever measured.
5. **Superconducting switch boundary** (Bimonte and co-workers; Archimedes experiment) — no-moving-parts force modulation at parts in 10⁸; metrology-grade only, noted for completeness.

**Single most promising style: the on-chip lithographed cell.** His fourth-power rebuild established that the engine's real limit is not force but holding the gap — stiffness against pull-in, flatness over area. The on-chip devices are the one place in the literature where that exact problem was solved by construction: both surfaces patterned in a single lithographic step, parallelism guaranteed by the process, and a measured gap drift below 10⁻⁵ nm per second in a working force device (Zou et al., *Nature Communications* 4, 1845 (2013)). It changes nothing about the energy — nothing in this survey does — but it is the strongest known answer to the question his bench actually faces.

---

*Survey compiled 2026-11-28 from the primary literature named in each section. No monetary figures. No design file was changed by this survey; the bench spec, the two-space addendum, the fourth-power rebuild and the tightest-gap addendum stand as written, and any adoption from the shortlist above is Brian's ruling to make.*

----- END VERBATIM DOCUMENT -----

### CASIMIR_ENGINE_TIGHTEST_GAP_ADDENDUM.md

Source of record: `/home/hatch/workspace/your_files/CASIMIR_ENGINE_TIGHTEST_GAP_ADDENDUM.md`

----- BEGIN VERBATIM DOCUMENT -----

# THE CASIMIR ENGINE — TIGHTEST-GAP ADDENDUM

**Brian's order, voice call of 2026-11-28: "Do it as tight as you
possibly can and give me the numbers."**

**Addendum to the bench specification of the Casimir engine**
(`CASIMIR_ENGINE_SPEC.md`) **and to the fourth-power rebuild
study** (`CASIMIR_ENGINE_FOURTH_POWER_REBUILD.md`). The rebuild
found the binding limit on closing the gap: not the force the
plates exert — the piezo stacks are strong enough everywhere —
but mount **stiffness**, against the snap-in instability. This
addendum takes that finding to its end. It re-derives the
stiffness criterion from the record's formulas, computes the
minimum stable gap for every mount option in the specification's
catalogue, prices the engine at the tightest gap that can
actually be held, and records Brian's ruling.

**Status of this sheet:** it records a ruling of Brian's (Section
7) and carries the matching specification amendment as text ready
for filing (Section 7.2). It does not itself edit the bench
specification or the master file. It changes no gate, no verdict,
and no ledger figure anywhere in the programme.

---

## 1. Positive controls — run first, hard gate

Before any new figure was computed, the plate law and the rebuild
study's ladder were reproduced exactly, with the identical formula
and constants (u = −pi^2 hbar c / (720 d^4), perfect conductor,
zero temperature):

- At d = 1 micrometre, computed **−4.334 x 10^-4 J/m^3**; the
  record (the P<0 hunt's Casimir ladder) reads
  **−4.334 x 10^-4 J/m^3**. Exact agreement.
- At d = 1 nanometre, computed **−4.334 x 10^8 J/m^3**; the record
  reads **−4.334 x 10^8 J/m^3**. Exact agreement.
- At d = 100 nanometres, computed **−4.334 J/m^3** and
  **13.00 Pa**, standing **39.6 orders** short of the requirement
  — the rebuild study's rung, reproduced to the last digit.
- At d = 30 nanometres, computed **−5.350 x 10^2 J/m^3** and
  **1,605 Pa**, standing **37.5 orders** short — the rebuild
  study's rung, reproduced to the last digit.

**Controls pass.** Every figure below comes from the same law,
except where the Lifshitz correction of Section 4.3 is applied
and labelled.

---

## 2. The stiffness criterion, re-derived

The Casimir force on a plate of area A at gap d is
F = |P| A, with the pressure P = pi^2 hbar c / (240 d^4) growing
as the fourth power of the closing gap. A plate held on any mount
is stable only while the mount is stiffer than the force is
steep: if the plate drifts a little closer, the pull must grow
more slowly than the mount's restoring force, or the drift feeds
itself and the plate snaps shut. The steepness of the force is
its gradient:

**|dF/dd| = 4|F|/d = 4|P|A/d**, so stability requires
**k > 4|F|/d**, with k the aggregate stiffness of the plate's
mounts. In closed form the floor is k = A pi^2 hbar c / (60 d^5):
it steepens as the **fifth** power of the closing gap, one power
steeper than the force itself, which is why stiffness — and
never force — is the wall at the bottom of the ladder.

Checked against the rebuild study's tabulated floors, the
criterion reproduces them exactly at every rung: bench gap,
41 N/m at 1 micrometre; 1.68 x 10^4 N/m at 300 nanometres;
**4.08 x 10^6 N/m at 100 nanometres**; **1.68 x 10^9 N/m at
30 nanometres**; 4.08 x 10^11 N/m at 10 nanometres. Per square
metre: 5.20 x 10^8 N/m at 100 nanometres and
**2.14 x 10^11 N/m at 30 nanometres**.

---

## 3. The catalogue boundary — how tight the mounts alone allow

The actuator catalogue of record (Physik Instrumente datasheets,
as surveyed in the rebuild study): multilayer piezo stacks run
from 12 to 267 N/micrometre of stiffness; the stiffest power
stacks reach about 2,000 N/micrometre (2 x 10^9 N/m) each. The
specification mounts three stacks per plate, in parallel, so
their stiffnesses add. Setting each option's aggregate stiffness
against the criterion of Section 2 gives the minimum gap that
option can hold against snap-in, on the ideal law:

| Mount option | Aggregate stiffness (N/m) | Minimum stable gap |
|---|---|---|
| One small stack, 24 N/micrometre | 2.4 x 10^7 | 70 nanometres |
| Specified mounts, three mid-range stacks | about 2.9 x 10^8 | 43 nanometres |
| One stiffest power stack | 2 x 10^9 | 29 nanometres |
| Best aggregate, three power stacks | 6 x 10^9 | 23 nanometres |

Three findings fall out of this table:

- **The formal stiffness boundary is 23.3 nanometres.** With the
  best aggregate the catalogue offers, the criterion of Section 2
  is met, with nothing to spare, at a gap of 23.3 nanometres —
  between the rebuild's 30 nanometre rung and its unholdable
  10 nanometre rung, as the arithmetic said it might be. Priced
  for the record: at 23.3 nanometres the ideal law gives an
  energy density of −1.481 x 10^3 J/m^3, a pressure of
  4.44 x 10^3 Pa, a force of 34.9 N per bench gap, and a
  shortfall of 37.0 orders.
- **The mounts in the original specification could never have
  held the stretch rung.** Their aggregate — about 2.9 x 10^8
  N/m, the figure behind the rebuild's "seventy times over" at
  100 nanometres — meets the criterion only down to
  43 nanometres. The mount redesign in the rebuild's proposal
  (three stiffest-class power stacks per plate, aggregate at
  least 6 x 10^9 N/m) is not decoration on the way to 30
  nanometres; it is the load-bearing part of it.
- **At 10 nanometres the door is closed by a wide margin.** The
  floor there is 4.08 x 10^11 N/m — 68 times the best aggregate
  in the catalogue. The rebuild's verdict stands, now derived
  from the criterion directly: snap-in is guaranteed, and no
  control loop outruns a mechanical instability of that size.

---

## 4. Why the holdable floor is 30 nanometres, not 23

A boundary is where a margin goes to zero. A holdable gap is a
gap a machine can sit at, trimmed, measured, and kept — and
three further facts, all already in the record, stand between
the formal boundary of Section 3 and a working engine.

### 4.1 Flatness — the gap must be one number

A working gap must clear the combined roughness, flatness error,
and tilt residual of the faces with room to spare, or the "gap"
is not one number across the plate and the law has no single
width to price. The rebuild study's floor, set by plate size:
roughly 10 nanometres for small, perfect faces; **30 nanometres
for this bench's 100 mm plates**; 100 nanometres for
square-metre plates. The bench's faces for tight service are
template-stripped gold at or below 0.5 nanometres RMS roughness
with flatness at or below 3 nanometres peak-to-valley across the
aperture — the best figuring the record carries — and 30
nanometres is the gap that figuring supports. Below it, the
faces meet at their high spots while the law is still being
quoted at the mean: the cavity stops existing as specified
before stiffness is ever consulted.

### 4.2 Margin and the series spring

The 23.3 nanometre boundary is computed for the stacks alone,
and it is a zero-margin point by construction. The plate itself
is a spring in series with its mounts — its own flexure softens
the aggregate, as the rebuild study flagged ("still to be
engineered out") — so the true boundary of the assembled machine
sits above 23.3 nanometres, by an amount the record has not yet
priced. At 30 nanometres the stacks alone carry a margin of
3.6 times over the floor: the thinnest margin on any sheet of
this engine, stated as such in the rebuild, but a real margin,
inside which the flexure can be engineered. A design target is
set where a margin exists. That is 30 nanometres.

### 4.3 The real-gold cross-check — computed, and why it does not govern

Real gold pulls more weakly than the ideal law (the Lifshitz
discount), and its force steepens more weakly too, so an honest
cross-check asks where the boundary sits if the stability
criterion is applied to the real gold force instead of the ideal
one. Computed here with the rebuild study's own Lifshitz
integrator — gated first on its perfect-conductor control
(eta = 1.000) and on the record's reduction factors (0.443 at
100 nanometres, 0.197 at 30 nanometres, both reproduced) — the
real force's gradient at 30 nanometres is 2.68 x 10^8 N/m, and
the real-gold stiffness boundary falls at **14.2 nanometres**.
It does not move the ruling, for two reasons. First, the
programme's doctrine, stated in the rebuild's proposal, keeps
the ideal law as the conservative bound for every structural
and safety figure — and snap-in is a safety figure; a design
is not staked on the kinder of two force models at the gaps
where those models are least tested against measurement.
Second, 14.2 nanometres lies further below the flatness floor
of Section 4.1 than 23.3 does: even if the mounts could hold
it, the faces cannot define it. The cross-check is recorded
because it closes the obvious question — crediting the gold
discount to the stability side buys nanometres, not a new
regime — and because it prices the margin the metal actually
presents at the adopted gap: at 30 nanometres, about 22 times
over the real gradient, against the 3.6 times of record on the
ideal law. The design keeps the conservative figure.

**The floor, stated once.** The tightest holdable gap for the
bench engine is **30 nanometres**: the stiffness boundary
(23.3 nanometres, stacks alone, ideal law) lies inside the zone
the faces cannot figure, and at 30 nanometres every limit in
the record — stiffness with margin, flatness, thermal holding
at 0.21 thousandths of a degree per metre of mount path — is
met at once. Brian's order was "as tight as you possibly can."
Thirty nanometres is what "possibly" computes to.

---

## 5. The numbers at 30 nanometres

### 5.1 The bench stack (four plates, three gaps, 100 mm diameter)

| Quantity | Ideal law | Real gold, eta_F = 0.197 |
|---|---|---|
| Energy density u | −5.350 x 10^2 J/m^3 | about −105 J/m^3 |
| Pressure per gap | −1.605 x 10^3 Pa | about −316 Pa |
| Force per gap | −12.61 N | about −2.48 N |
| Stored energy per gap | −1.261 x 10^-7 J | about −2.48 x 10^-8 J |
| Stored energy, three gaps | −3.782 x 10^-7 J | about −7.45 x 10^-8 J |
| Orders short of the requirement | 37.5 | 38.2 |

The gold column applies the rebuild study's Lifshitz reduction
factor at this gap (plasma model 0.197; Drude model 0.196 — the
two models agree to the third digit here), following the
record's bookkeeping of quoting the ideal law with the discount
stated beside it. Force authority, for completeness, still does
not bind: the steady ideal pull of 12.61 N per gap stands
against catalogue blocking forces of 190 N to 80 kN.

### 5.2 The ship cavities, priced at the same gap

Cavity One (four one-square-metre plates at the core vessel,
three gaps) and Cavity Two (the engineering-room lining,
5,000 m^2, one cavity), at 30 nanometres, on the ideal law —
reproducing the rebuild study's re-price exactly:

| Cavity | Force the structure resists | Stored energy (J) |
|---|---|---|
| Cavity One, per gap | 1,605 N | −1.605 x 10^-5 |
| Cavity One, three gaps | — | −4.815 x 10^-5 |
| Cavity Two, whole lining | 8.026 x 10^6 N | −8.026 x 10^-2 |
| Combined | — | −8.030 x 10^-2 |

Density at this gap is −5.350 x 10^2 J/m^3 in each cavity —
**37.5 orders short** on the ideal law; in real gold, about
−105 J/m^3 and **38.2 orders short**, with Cavity Two's pull
reduced to about 1.58 x 10^6 N. Cavity Two's ideal-law pull,
8.026 x 10^6 newtons, is the weight of some 820 tonnes, held
off the room's wall continuously.

---

## 6. The ship verdict — the cavities stay at 100 nanometres

The numbers above are a price, not a proposal, and the deciding
figures are these. The pull-in floor for a single square-metre
gap at 30 nanometres is **2.14 x 10^11 N/m** — about **36 times
the best aggregate the catalogue offers at any scale**
(6 x 10^9 N/m), and about **43 times the per-tile mount
aggregate the ship design carries** (at least 5 x 10^9 N/m,
from the rebuild's proposal for 100 nanometre service). No
mount in the record comes within an order of magnitude of
holding a square-metre gap at 30 nanometres. Behind stiffness
stands flatness: the record's floor for square-metre plates is
100 nanometres, because a one-metre plate figured like a large
telescope mirror holds tens of nanometres peak-to-valley on a
good day — a 30 nanometre gap over a square metre cannot be
defined, let alone held, and Cavity Two's lining would have to
hold it over 5,000 square metres at a thermal steadiness of
0.21 thousandths of a degree.

**Stated plainly: the tight gap is holdable on the bench and
nowhere on the ship. Cavity One and Cavity Two stay at
100 nanometres** — 13.00 N per gap and 65,006 N of lining pull,
39.6 orders short — exactly as the two-space addendum and the
rebuild study carry them. Nothing at ship scale changes.

---

## 7. The ruling recorded

### 7.1 Brian's ruling

On Brian's order of 2026-11-28 — "Do it as tight as you possibly
can and give me the numbers" — the tightest holdable gap found
by this addendum, **30 nanometres, is adopted as the Casimir
engine's bench design target**, carrying with it the mount
redesign and face specification the gap demands, both from the
rebuild study's proposal: aggregate mount stiffness per plate
of at least 6 x 10^9 N/m (three stiffest-class power stacks, or
a flexure of equal stiffness); template-stripped gold faces at
or below 0.5 nanometres RMS roughness and 3 nanometres
peak-to-valley flatness across the 100 mm aperture; force
channels ranged for 0.20 of the ideal force at this gap, the
ideal law retained as the bound for all structural figures.
The 100 nanometre rung stands as the primary service gap of
the first build, with its seventy-times mount margin; 30
nanometres is the design target the engine is built to reach.
The ship cavities are unchanged (Section 6).

### 7.2 Amendment ready for filing

The following text is ready to be filed as an amendment to the
bench specification (`CASIMIR_ENGINE_SPEC.md`, Section 5.4,
item 2) on Brian's word; it is recorded here, not filed there,
by this addendum:

> *Amendment (Brian's ruling, 2026-11-28): the bench design
> target gap is 30 nanometres, the tightest holdable gap per
> the tightest-gap addendum — stiffness boundary 23.3
> nanometres on the ideal law with the best catalogue aggregate
> (6 x 10^9 N/m), flatness floor 30 nanometres at the 100 mm
> aperture. The stretch rung carries the rebuild study's mount
> redesign and face specification. Ship cavities (two-space
> addendum) remain at 100 nanometres: the square-metre pull-in
> floor at 30 nanometres, 2.14 x 10^11 N/m, stands about 36
> times beyond the best catalogue aggregate.*

The base sheet's remaining open items (Section 5.4, items 1,
3, 4, 5) stand unchanged.

---

## 8. The honest bottom line — stated once

Tightening the gap is the steepest lever this engine has, and
it has now been pulled to the end of its travel: from the
specified 100 nanometres to the tightest holdable 30, the
descent buys 2.1 orders of density, and the bench stands
**37.5 orders of magnitude short** of the requirement of
record, rho = −1.656 x 10^40 J/m^3 — 38.2 orders in the real
gold its faces are made of. What stops the descent is no longer
a matter of opinion or of force: it is the fifth-power
stiffness floor rising through the catalogue's best mounts at
23.3 nanometres, and faces that cannot be figured flatter than
the gap they would define. The engine at its tightest is a
better instrument by every measure this addendum prices — and
the requirement it is measured against would still need a gap
of 1.27 x 10^-17 metres, sixty times smaller than a proton.
The lever ran out of geometry, exactly where the rebuild study
said it would.

---

*Working numbers: `~/workspace/casimir_engine/casimir_engine_numbers.json`,
key `tightest_gap_addendum` (controls, the re-derived stiffness
floors, the mount catalogue with its minimum stable gaps, the
formal boundary priced, the gated Lifshitz grid and real-gold
gradient, the 30 nanometre bench and ship figures), computed by
`compute_tightest.py`. Sources of record: the plate law and
Casimir family, Addendum A9, master file section 5.5; the
control ladder, the P<0 hunt (`hunt_results.json`); the bench
specification, the two-space addendum, and the fourth-power
rebuild study of this engine, including its actuator catalogue
(Physik Instrumente PICMA and PICA datasheets), its flatness
floors, and its Lifshitz reduction factors for gold
(h-bar omega_p = 9.03 eV, h-bar gamma = 34.5 meV). No monetary
figures appear in this sheet, per standing rule.*

----- END VERBATIM DOCUMENT -----

## III.4 Second fusion core note

### SECOND_FUSION_CORE_NOTE.md

Source of record: `/home/hatch/workspace/your_files/SECOND_FUSION_CORE_NOTE.md`

----- BEGIN VERBATIM DOCUMENT -----

# SECOND CORE FOR THE GALACTIC CARRIER — AN EARTH MACHINE IN THE ENGINEERING ROOM

**Variant note, commissioned by Brian Durgin on the voice call of 2026-11-28 ("Write it up. Help me out."), with his steering the same call: the second core is NOT a twin of the fusion-ball core of record. His words: "There's a core that they're working on right now on the Earth. Use that."**

**Status of this sheet:** a design study for Brian to rule on. It changes no design of record, no ledger line, and no engine number. The ship of record throughout is the Rev 4 carrier variant at its current figures — displacement **151,498 t**, centre of mass **−0.44 / +0.29 m**, length overall 324.1 m, engineering bay at the three-quarter station (bay centre 74.6% of LOA).

**The basis machine.** The basis is **ITER** — the tokamak under assembly at Cadarache, France, the fusion machine of this class actually being built on Earth today — **confirmed by Brian by name on the call**. Section 2, the core-basis section, is nevertheless written as a **separable module**: if Brian ever rules a different machine (SPARC or another), Section 2 is swapped and the fit sections re-run against the new figures, without redoing the note's structure.

**One consequence of the steering, stated at the top because it reverses the headline of the twin-core idea:** a twin of the fusion ball would have *added* power and closed the ship-systems allocation gap. The Earth machine does neither. ITER is an experiment that consumes more electricity than its fusion heat could ever return, and it generates no electricity at all. What it adds to the ship is a real, burning D–T plasma of a second kind, a large new electrical *load*, and a large new heat load. Section 4 prices that honestly. The fusion-ball core of record remains the ship's power source unless Brian rules otherwise.

---

## 1. The decision as ordered

- **Add a second fusion core** to the ship — Brian's decision, 2026-11-28.
- **Placement:** outside the rings, somewhere in the engineering room — the bay that holds the ring machine in its static cage (cage Ø 49 m × 37.8 m long; bay bore 54.8 × 58.0 m × 55.5 m long), the same room the Casimir two-space addendum lines with plates.
- **Basis:** a real fusion machine now being built on Earth — not a second fusion ball. ITER adopted as the basis, per the header.
- **Standing until Brian rules:** the fusion-ball core and its ledger (57.9 GW = 34.7 GW rings / 23.2 GW crystals) are untouched by this note; the ring machine's mount architecture of record (one central pedestal carrying the ball core; the brass spine mounting into the core assembly) is untouched. The second core is a **separate machine in the same bay**, on its own base and its own shielding — it does not mount into, hang off, or share the pedestal of the ring machine.

---

## 2. MODULE A — Core basis: ITER (separable — swap this section if Brian names another machine)

ITER (International Thermonuclear Experimental Reactor) is a **tokamak** — a toroidal chamber in which a ring of plasma is confined by superconducting magnets and heated until deuterium and tritium fuse. It is being built at Saint-Paul-lès-Durance (Cadarache), southern France, by a collaboration of 35 nations. Its purpose is scientific: to demonstrate a *burning plasma* at reactor scale. It has no turbine, no generator, and no electricity output of any kind.

### 2.1 Published design figures

Every figure below is an ITER Organization published figure or a published technical summary of the design, accessed 2026-11-28. The **Status** column is the honest part of the table: as of this writing ITER has produced **no plasma at all**, so every performance figure is a **design target**, not a demonstrated result. For calibration: the best energy gain yet achieved in any tokamak is Q = 0.67 (JET, 1997).

| Figure | Published value | Status |
|---|---|---|
| Machine type | Tokamak, superconducting magnets (Nb3Sn toroidal-field and central-solenoid coils, NbTi poloidal-field coils) | Design; hardware largely delivered |
| Fusion power | **500 MW** thermal, in pulses of 300–500 s (discharges up to ~1,000 s in extended scenarios) | **Target** — never yet produced by any machine at this scale |
| Energy gain | **Q = 10** — 500 MW of fusion power from 50 MW of heating power absorbed by the plasma | **Target** |
| Toroidal field | **5.3 T** on the plasma axis (11.8 T peak on the coils) | Design |
| Plasma current | **15 MA** | Design |
| Major radius | **6.2 m** (minor radius 2.0 m) | Design; geometry as built |
| Plasma volume | **830 m³** | Design |
| Plasma temperature | ~150 million °C at the core (roughly 13 keV) | **Target** |
| Plasma density | ~1.0 × 10²⁰ m⁻³ | Design |
| Machine mass | **23,000 t** (the tokamak itself — see §6 for what this excludes) | Published figure for the machine as designed |
| Overall size | **~30 m diameter, ~30 m tall** | Published figure |
| Electrical draw, heating systems | **>300 MW** electrical input to deliver the 50 MW absorbed (published technical summaries put it at ~320 MW) | Design |
| Total site demand | **110 MW steady, rising to 620 MW for 30-second peaks** during plasma operation (ITER Organization power-supply publications; the Engineering Basis Handbook's site envelope is up to 250 MW continuous plus up to 470 MW of peak supply) | Design |
| Electricity generation | **0 MW** — none, by design | Fact of the design |
| Average neutron wall loading | 0.5 MW/m² (14 MeV neutrons carry ~400 MW of the 500 MW fusion power) | Design |

A comparison Brian will feel, because his own design point sits next to it: his fusion ball runs at B = 5 T, n = 1 × 10²⁰ m⁻³, T = 10 keV. ITER runs at 5.3 T, ~1 × 10²⁰ m⁻³, ~13 keV. **In plasma parameters the two machines are cousins.** The difference is not the plasma — it is the engineering form (a 23,000-tonne pulsed tokamak against a 22.9 m fusion-ball engine) and the power accounting (Section 4).

### 2.2 Assembly status, as of late November 2026

Reported progress, from ITER Organization reporting and project trackers, November 2026:

- The **2024 baseline** governs: Start of Research Operation **2034** (hydrogen and deuterium plasmas), full magnetic energy **2036**, start of deuterium–tritium operation **2039**. The earlier "first plasma 2025" milestone no longer exists.
- Vacuum-vessel sector modules — each ~1,100 t with two toroidal-field coils — began going into the tokamak pit in April 2025. The **sixth of nine was lowered on 28 July 2026**, two-thirds of the torus in place, reported about six months ahead of the 2024 baseline.
- The **ninth and final vacuum-vessel sector was delivered to site on 2 October 2026**; with it, every component needed to complete the core machine is on site. The last module's sub-assembly was reported due to finish at the end of November 2026, moving to the pit at the start of December.
- The central solenoid — the pulsed magnet that drives the plasma current — was completed and delivered during 2026.
- A project statement of 21 November 2026 put construction of the reactor complex at **85% complete**, with first experimental results expected in 2034.

So "a core that they're working on right now on the Earth" is exact: the machine exists as hardware, most of it already in its pit. What does not yet exist is a single ITER plasma.

### 2.3 Sources for Module A

ITER Organization FAQ and machine publications (iter.org), accessed 2026-11-28 — Q ≥ 10 and the 500 MW / 50 MW figures; 5.3 T; 15 MA; 830 m³; machine weight 23,000 t, height ~30 m, diameter ~30 m, plasma-core temperature 150,000,000 °C. ITER Organization power-supply publications — site demand 110 MW to 620 MW peak. ITER Engineering Basis Handbook (2026 edition) — site electrical requirements and the ~1,800 MW ultimate heat sink. ITER Council 2024 baseline, via ITER Organization reporting — 2034 / 2036 / 2039. Assembly milestones — ITER Organization news reporting, July and October 2026, and project trackers verified against it, November 2026. No monetary figure from any source is reproduced in this note, per standing rule.

---

## 3. Fit — size, placement, shielding, and the magnetic neighbourhood

### 3.1 The room

The engineering bay of record: bore **54.8 × 58.0 m**, length **55.5 m**, volume ~138,500 m³. The ring machine's static cage (Ø 49 m × 37.8 m) already occupies ~71,300 m³ of it — 51.4% of the bay, the figure of record. Two geometric facts decide the fit:

- **Across the bay, the tokamak fits.** At ~30 m diameter and ~30 m tall, the machine's envelope (~21,200 m³ as a cylinder) is well inside the 54.8 × 58.0 m bore. But it cannot sit *beside* the cage: the annulus between the cage (Ø 49 m) and the bore wall is only **2.90 m across the width and 4.50 m across the depth** — working clearance for the cage, not a machine berth. Radially, the room is full.
- **Along the bay, it does not fit — yet.** The cage takes 37.8 m of the bay's 55.5 m, leaving **17.7 m** of axial length, fore and aft combined, and part of that length is already spoken for (the aft capacitor bank is bay-local, flanking the bay). The tokamak needs ~30 m of length for itself, before shielding and working clearance. **In-room placement therefore means growing the drum**: a bare minimum of ~12 m more length, and **15–20 m** once a shielding thickness and honest clearances are allowed. That is a hull change at the three-quarter station, priced as such in §6 — or the machine goes in a separate engineering space outside the drum, which is no longer "in the room" as Brian described it. The station within the room — fore of the cage or aft of it — is Brian's open choice (§7).

### 3.2 Its own base, its own shielding

On Earth, ITER does not sit in the open: it is assembled inside a thick concrete **bioshield** — the tokamak pit — because a burning D–T plasma is an intense 14 MeV neutron source (§5, §7). The shipboard equivalent is a shield cell of the same duty around the machine: it is **not in the 23,000 t**, which is the tokamak alone, and neither are the Earth plant buildings the machine depends on — cryoplant (the largest helium cryoplant of its kind, holding the coils at ~4.5 K), pulsed power conversion, heat-rejection plant, and the tritium plant. A shipboard installation carries shipboard versions of all of them, inside the mass and volume allowances of §6, none of them yet priced by any line of record. What is priced here is the machine; the shield and auxiliaries are carried as a stated, unpriced allowance so the gap is visible rather than absorbed.

The distinction of record, restated because it matters to the drawings: the ring machine's core is carried on **one central pedestal**, the only stand in that machine. The tokamak is a second, separate machine standing on its own base in the same room. Two machines, two bases, one room.

### 3.3 The magnetic neighbourhood

Both machines are 5-tesla-class superconducting devices — the ball core's design point is 5 T; the tokamak's toroidal field is 5.3 T on axis and 11.8 T peak on its coils. Neither machine's fringe field is negligible at the distances this room offers, and each becomes part of the other's magnetic environment: coil forces, sensor offsets, and — the sharp edge — the **TF-002 fork pickups**, which are precision magnetic-environment instruments. The T-1 bench test already identified the forks' magnetic path as the controlling risk in a quiet room; a pulsed tokamak next door is a magnetic disturbance that arrives on the tokamak's pulse rhythm. This is an integration item, stated qualitatively: it wants a field map of the room with both machines live before any fork reading in that room is trusted, and it is one more reason the tokamak's station in the room is a real decision and not a detail.

---

## 4. Power bookkeeping — what it draws, what it makes, what it does not add

This is the section the steering changed most, so it is written plainly.

| Line | Figure | Note |
|---|---|---|
| Fusion power produced (target, pulsed) | **500 MW thermal** | In pulses of 300–500 s; zero between pulses |
| Electricity generated | **0 MW** | ITER has no conversion plant. The 500 MW leaves as heat |
| Electrical draw — steady (cryoplant, cooling, plant systems) | **~110 MW** | Runs whether or not a pulse is firing |
| Electrical draw — during a pulse | **>300 MW** for the heating systems alone; **site-class peaks to 620 MW** for ~30 s | The pulsed-power system's demand on whatever feeds it |
| Net position at plant level | **Consumer** | Even crediting the full 500 MW of fusion heat, the plant takes in more high-grade electricity than the heat is worth — and with no generator, none of the heat comes back as electricity at all |

**Against the ship's ledger.** The ledger of record is untouched and untouchable by this machine: 57.9 GW from the fusion ball, 34.7 GW to the rings, 23.2 GW to the crystals. The tokamak adds **nothing** to the supply side. On the demand side it is, by itself, larger than the entire ship-systems budget: the planning band for every ship system together is **10–75 MW average** (SHIP_SYSTEMS_POWER_BUDGET.md), and the tokamak's *steady* draw alone is ~110 MW, before a single pulse. Booked honestly, the unallocated draw the ship must find a line for becomes:

- **~120–185 MW average** — ship systems (10–75 MW) plus the tokamak's steady ~110 MW; and
- **pulsed peaks to ~620 MW** for ~30 s at a time, on top of that average.

One scale fact for the peaks, stated as a fact and not a ruling: a 620 MW, 30-second peak is 18.6 GJ — about **1.1% of the capacitor bank's 1.737 TJ**. The bank could buffer pulses of that class without noticing the energy; whether it *may* is a ledger ruling, Brian's, exactly like the ship-systems options already on the table. Those options stand and are repriced by this note's §7: grow the core figure, re-split the ledger, or carry the gap — but the gap to be carried is now 120–185 MW, not 10–75 MW.

**The headline, once:** the twin-core idea would have closed the allocation gap as a side effect. The Earth machine does the opposite — it is the largest single load ever proposed for this ship, and it makes the booking ruling unavoidable rather than optional. What it buys for that price is in §8.

---

## 5. Waste heat and radiators

The existing load of record: the ball core's 5.79 GW of waste heat, requiring, at emissivity 0.90 by A = P/(εσT⁴), **277,008 m² at 800 K / 113,463 m² at 1000 K / 54,718 m² at 1200 K** (the formula re-run for this note reproduces the record to within its rounding: 276,990 / 113,455 / 54,714 m²). The carrier variant fits **4,863 m²** — the standing shortfall is **108,600 m² at 1000 K**, Rev 4's open design item, carried into the variant unclosed.

The tokamak's heat arrives in two parts: the **500 MW of fusion heat** itself (deposited in blanket and divertor, removed by its cooling loops — on Earth, vented through cooling towers; on the ship, there is nowhere for it to go but the radiators), and its **electrical house load**, which also ends as heat. Two cases:

| Added heat case | Basis | Added area at 800 K | Added area at 1000 K | Added area at 1200 K |
|---|---|---|---|---|
| **Floor: 0.50 GW** | Fusion heat only | 23,920 m² | **9,798 m²** | 4,725 m² |
| **Working: 0.80 GW** | Fusion heat + pulse-period house load | 38,272 m² | **15,676 m²** | 7,560 m² |

New totals at 1000 K, against the same fitted 4,863 m²:

| | Requirement at 1000 K | Shortfall | Fitted share |
|---|---|---|---|
| Ship as she stands | 113,463 m² | 108,600 m² | 4.29% |
| With the tokamak — floor case | 123,261 m² | **118,398 m²** | 3.95% |
| With the tokamak — working case | 129,139 m² | **124,276 m²** | 3.77% |

The shortfall was already the ship's largest open fit item; the second core grows it by roughly a tenth. (For scale on Earth: ITER's own site heat sink is specified at ~1,800 MW ultimate capacity — the Earth plant rejects its heat to a river-valley atmosphere. The ship rejects hers to space, by radiation only, which is why every added watt lands on the array.)

---

## 6. Mass and balance

**The record's own core, for contrast.** The Rev 4 sizing prices the fusion-ball core assembly as a line: **Fusion core 5,030.3 t** (ESTIMATE — Ø 22.9 m of record at 800 kg/m³ mean density over the sphere volume), plus **Pedestal 450.0 t**. The record prices no tokamak; there is no shipboard line to inherit, and none is invented here.

**The tokamak's mass is ITER's published figure: 23,000 t** — the machine alone, excluding its bioshield, cryoplant, power conversion, and tritium plant (§3.2), whose shipboard equivalents are an additional unpriced allowance. Against the ship:

- 23,000 t is **15.2% of the variant's displacement**. Added outright, displacement becomes **174,498 t** before shielding, auxiliaries, or drum growth.
- It is **4.6× the fusion-core line**, ~9× the cage (2,533.0 t), and a third of the capacitor bank (69,480 t) — the only existing line of comparable weight.
- **Longitudinal balance:** the bay sits at 74.6% of LOA, well aft. A 23,000 t mass placed at or near the bay pulls the longitudinal centre of mass **aft**, hard. The ship's fine trim variable is 6,000 t of cargo; this is four times that, at a long lever. It cannot be trimmed out — it must be *balanced* out, in a fresh balance run, with the capacitor-bank split (68% fore / 32% aft — the design's largest balance lever) as the first place the answer would be found. The current −0.44 m longitudinal figure does not survive this addition and is not quoted as if it could.
- **Vertical balance:** here the placement helps, if Brian takes it. Set low in the room, on the drum floor as a tokamak sits on its base, 23,000 t pulls the vertical centre of mass **down** — the direction this design already works in, countering the dorsal turret battery's +42,970 t·m. Centred on the axis it is near-neutral vertically. Either way the +0.29 m vertical figure moves and must be re-run, but vertically the machine is an asset to the balance and longitudinally it is a problem to be solved. Both statements wait on Brian's station (§7).

---

## 7. The room it shares — the Casimir lining under a second neutron source

The two-space addendum lines this room with Casimir plates (Cavity Two: 5,000 m² assumed lining, 65,000 N total pull at a 100 nm gap) and holds its gaps against thermal drift to **millikelvin-class** steadiness — mount temperatures steady to ~0.7 thousandths of a degree at 100 nm — with the ship's cooling plant as the control source and piezo trim for slow drift. That sheet's thermal arithmetic assumes a *quiet* room: one steady D–T source (the ball core) whose heat the plant already manages.

The tokamak changes the room's character in kind, not just degree:

- **A second, pulsed neutron source, metres from the lining.** At its 500 MW target the tokamak emits **1.42 × 10²⁰ neutrons per second — ~400 MW of neutron power** — in burns of 300–500 s, with dwells between. Parts of the room lining would sit closer to this source than ITER's own first wall sits to its plasma, in neutron terms a harsher station than the wall loading the Earth machine is designed around (0.5 MW/m² average at its wall).
- **Pulsed nuclear heating against a millikelvin budget.** Neutrons deposit heat in the plates, their mounts, and their shielding, on the pulse rhythm. The scale of the problem, as an illustration: **one watt** absorbed in a one-kilogramme steel mount across one 400-second burn raises it by ~0.8 K — roughly **a thousand times the lining's entire 0.7-millikelvin allowance**. Even a milliwatt absorbed is the whole budget. The addendum's holding scheme — cooling for steadiness, piezo for slow drift — is built for drift, not for a heat pulse arriving every few minutes; the trim would chase a moving target at the edge of, or beyond, its authority.
- **Shielding becomes the driver, and it competes for the same metres.** The honest mitigations are distance and shielding between the tokamak and the lining — and §3 has already spent the room's distance: the annulus is 2.90–4.50 m and the axial remainder is spoken for. Every metre of shield placed around the tokamak is a metre taken from the fit, and its mass adds to §6's unpriced allowance.
- **Wear, not just heat.** Sustained 14 MeV irradiation displaces atoms in the plates and their coatings, activates materials in the room, and ages the piezo actuators and fork electronics that the dual-tuning loop depends on. Stated qualitatively: the lining's service life in this room is set by radiation, not by the Casimir effect.

**Net statement for the room:** Cavity One (the small plates at the ball core) is unaffected in kind — it already lives beside a D–T source. Cavity Two's lining, as specified, and a burning tokamak cannot both have the room as each was drawn. One of them yields: the lining is shielded (mass, metres), or the lining accepts a degraded, pulsed operating picture during tokamak burns, or the tokamak's station moves the conflict somewhere cheaper. Brian's ruling (§10, item 6). None of this touches the addendum's physics verdicts — the densities, the forces, and the 39.6-orders line stand exactly as computed; what changes is the engineering weather the lining must hold its gap in.

---

## 8. Fuel — the tritium paragraph

The tokamak burns the same fuel as the ball core, deuterium–tritium, and at its target it burns **0.355 g of tritium per 400-second full-power pulse** — about 0.08 kg per full-power day, roughly **one percent of the ball core's own appetite** (~8.9 kg per day at 57.9 GW). Deuterium is trivial — the scoop chain and water plant swim in it. Tritium is the constraint it has always been: ITER does **not** breed its own — its test blanket modules will breed small amounts as experiments, and the Earth machine runs on tritium supplied from outside, drawn from the world's heavy-water reactor fleet. Shipboard, the tokamak's tritium rides on the same chain as the main core's — the scoop line's tritium blanket of record, forward of the separator — as a ~1% additional draw on a chain the record already carries. No new fuel system is implied by this note; one existing chain is loaded slightly harder, and the blanket's breeding margin, wherever the record leaves it, is shared by two burners instead of one.

---

## 9. The plain line

A second core of the Earth kind adds something real: a second, independent, burning D–T plasma — the most proven fusion design humanity is actually building — with everything that brings a ship: redundancy of fusion hardware, a testbed that answers to Earth's physics literature rather than to this programme's alone, and 500 MW of heat that is genuinely there when it pulses. It does **not** add power to the ship. At plant level it consumes; the 57.9 GW ledger, and the fusion ball that fills it, remain the ship's source of power, and the allocation question grows rather than closes. And it does not touch the other ledger at all: the shell's requirement, **rho = −1.656 × 10⁴⁰ J/m³**, and the quantum-inequality verdict against every known source of it, stand exactly where they stood. Brian asked how he gets the power. This machine is not that answer — it is a second fire to study and to lean on, burning in the same room, fed by the first.

---

## 10. Open items for Brian

1. **The machine.** ITER is the basis of this note, confirmed by Brian by name on the call. If he ever rules otherwise — SPARC or another machine — Module A (§2) is swapped and §§3–7 re-run; the note is built for that swap.
2. **Book the draw.** The tokamak's ~110 MW steady draw (and its pulses) must be assigned: (a) grow the core figure — the standing ship-systems option, repriced: the allowance to cover is now **120–185 MW average**, not 10–75 MW; (b) re-split the 57.9 GW ledger; (c) carry the gap, quantified at the new figure. The pulsed peaks additionally want a ruling on whether the capacitor bank may buffer them (§4).
3. **Name the station.** Fore of the cage or aft of it, low in the room (recommended by the vertical balance, §6) — and with it, accept the **drum growth of ~15–20 m** that in-room placement requires (§3.1), or rule a separate engineering space instead.
4. **Radiator growth.** The standing shortfall grows to **118,398–124,276 m² at 1000 K** (§5). Closing it was already an open design item; this note enlarges it and changes nothing about its status.
5. **Electricity, if wanted, is a different machine.** ITER generates none. Bolting a conversion plant to its heat makes the installation a DEMO-class power reactor study, not "the core they're working on" — a separate ruling, if Brian wants it taken up.
6. **The Casimir lining.** Shield the room lining from the tokamak (mass and metres, §§6–7), accept a degraded lining picture during burns, or re-station — one of the three, on Brian's word.
7. **Where this lives.** Written into the Rev 4 carrier variant as a change, or kept as its own variant note. This sheet assumes the latter until Brian rules.

---

## Honest labels

- **Of record (Brian's programme):** the ledger (57.9 = 34.7 + 23.2 GW); the core design point (5 T, 1 × 10²⁰ m⁻³, 10 keV); the bay and cage geometry; the variant's figures (151,498 t, −0.44 / +0.29 m); the fusion-core mass line (5,030.3 t, ESTIMATE on its stated basis) and pedestal (450.0 t); the capacitor bank (1.737 TJ, 3,474,000 units); the radiator requirement and fitted area; the ship-systems planning band (10–75 MW).
- **Published (Earth):** every ITER figure in §2, from the sources listed in §2.3, accessed 2026-11-28 — design targets flagged as targets; assembly status as reported to late November 2026. ITER's plasma performance has been demonstrated by no one, anywhere; the Q = 0.67 tokamak record (JET) is the demonstrated ceiling this note calibrates against.
- **Computed for this note:** the Stefan–Boltzmann additions and new shortfalls (§5, control-checked against the record's own radiator figures); the neutron and tritium arithmetic (§§7–8); the mass percentages and the buffered-pulse energy share (§§4, 6). Working numbers preserved at `~/workspace/second_core/second_core_numbers.json`.
- **Stated qualitatively, because that is what the record supports:** the CoM directions (§6), the magnetic-neighbourhood item (§3.3), and the lining's radiation service life (§7).
- **Unpriced, and shown as unpriced:** the shipboard bioshield, cryoplant, power conversion, and tritium plant equivalents (§3.2).
- No monetary figure appears anywhere in this document.

*Variant note only — no design file, note or sizing was altered in its preparation. Nothing posted.*

----- END VERBATIM DOCUMENT -----

## III.5 Ship-systems power budget

### SHIP_SYSTEMS_POWER_BUDGET.md

Source of record: `/home/hatch/workspace/your_files/SHIP_SYSTEMS_POWER_BUDGET.md`

----- BEGIN VERBATIM DOCUMENT -----

# SHIP-SYSTEMS POWER BUDGET — EVENT HORIZON GALACTIC CARRIER (REV 4 CARRIER VARIANT)

**Commissioned by Brian Durgin, 2026-11-27.** This budget closes **open item 1** of the engine-fit audit (`REV6_ENGINE_FIT_AUDIT.md` §3), carried into the Rev 4 carrier variant package: ship-systems power has never been budgeted in any revision. It changes no design and moves no engine number. Where an option exists, it is listed for Brian to rule on.

**Ship of record for this budget:** the Rev 4 carrier variant at its current figures — displacement **151,498 t**, centre of mass **−0.44 / +0.29 m**, **3,168 souls** (30 ship's company + 3,138 troops), 12 droids, 12 dropships on the top deck, length overall 324.1 m.

**Computation preserved at** `~/workspace/ship_power_budget/power_budget_compute.py`, numbers at `~/workspace/ship_power_budget/power_numbers.json`. Every load below is an **ESTIMATE** on a stated basis (a real naval or spacecraft analogue) or **COMPUTED** from the record. No load is a figure of record, and none is dressed up as one.

---

## Verdict, stated plainly

**In magnitude: covered, trivially. In the ledger: not covered at all.**

The carrier variant's ship systems draw an estimated **12–37 MW** on a bottom-up build, with a top-down carrier cross-check reaching **~73 MW** — a planning band of **10–75 MW**. Against the core's 57.9 GW that is at most **0.13%** of output: three orders of magnitude below the ledger lines. The core could carry the whole ship's hotel and operations load without the rings or the crystals noticing.

But the ledger of record allocates **100.0%** of the 57.9 GW — 34.7 GW to the rings, 23.2 GW to the crystals — and the sizing record's phrase "and ship systems" is backed by **zero gigawatts**. So the allocation shortfall is the whole band: **every watt of ship load is unbudgeted on paper**, not because the power is not there, but because no line assigns it. The open was never a capacity problem. It is a bookkeeping gap, and it is now a quantified one.

**Verdict: OPEN — quantified.** The gap is 10–75 MW of unallocated draw against a 57,900 MW source. Brian's options are at §4; none is chosen here.

---

## 1. The tension in the record

The Rev 4 sizing record's propulsion ledger reads: "Core 57.9 GW feeds rings 34.7 GW / crystals 23.2 GW **and ship systems**." The arithmetic is exact and unforgiving: 34.7 + 23.2 = 57.9. The Rev 6 audit found the same sentence, unchanged, in every revision, with no load figure for life support, lighting, the flight bay or droid charging ever entered behind it. The variant then grew the unbudgeted load — 3,168 souls against Rev 4's 2,030, charging for 12 droids against 4 drones, a flight deck on top of the ship and a 40 m deck elevator — and priced none of it, because there was no budget to price it against. This document is that budget.

## 2. The loads, itemised

All figures are average megawatts unless marked peak. Bases are printed so any line can be challenged and re-run.

| Load | Low | High | Peak | Basis |
|---|---|---|---|---|
| Life support — scrubbing, oxygen generation, water recycling | 1.9 | 4.8 | 5.5 | ESTIMATE — 0.6–1.5 kW per soul, scaled from ISS environmental control per-crew draw, applied to 3,168 souls |
| Thermal control and fluid loops — coolant pumping including the radiator loop, general pumps | 4.0 | 14.0 | 14.0 | ESTIMATE — pumped-loop transport at 0.07–0.24% of the 5.79 GW waste-heat load of record, plus general fluid services |
| Hotel load — chow hall galleys, laundry, water heating, personal services | 1.6 | 3.2 | 4.5 | ESTIMATE — 0.5–1.0 kW per soul, naval hotel-load practice for embarked forces |
| Lighting — all decks, hangar, flight-deck floodlighting | 0.3 | 0.5 | 0.8 | ESTIMATE — ~65,000 m² of lit floor at 4–8 W/m² (LED) with duty factor |
| Flight-deck and hangar operations — doors, tractors, fuelling, servicing, deck machinery | 1.0 | 3.0 | 6.0 | ESTIMATE — carrier aviation-support practice; no catapult exists in this design (the craft are VTOL dropships); peaks fall in launch and recovery cycles |
| Weapons, average — railgun at stated duty, point defence, turret drives, VLS | 0.3 | 1.5 | 25.0 | ESTIMATE — railgun: 25 MW-class pulse draw (public naval prototype class) at 6 shots per hour, capacitor-buffered, averaging under 0.5 MW; five point-defence mounts of CIWS class; turret training drives. **No weapon performance figure is of record**; the duty cycle is stated so it can be challenged |
| Sensors, communications and navigation, as drawn — domes, mast fit, bridge systems | 0.5 | 2.0 | 5.0 | ESTIMATE — large naval phased-array practice (sets of SPY class draw MW-class peaks); this ship's fit exists as drawn only, with no equipment rating of record |
| Droid charging — 12 droids, robot bay | 0.03 | 0.15 | 0.3 | ESTIMATE — 12 units at ~25 kW peak charge each, 30% duty |
| Deck elevator — average | 0.01 | 0.01 | 1.3 | Peak COMPUTED (§3); average on an ESTIMATE of 4 lifts per day |
| Medical bays × 2 | 0.2 | 0.4 | 0.5 | ESTIMATE — hospital-grade fitout |
| Science bay — laboratory | 0.1 | 0.3 | 0.4 | ESTIMATE — the laboratory fitout of record, 600 m³ |
| Command, computing and ship control | 0.2 | 0.5 | 0.6 | ESTIMATE — bridge and operations fitout practice |
| Plasma-drive auxiliaries — feed pumps, gimbal drives, aperture systems | 1.0 | 5.0 | 5.0 | ESTIMATE — drive-plant house load; **no drive rating is of record**, so this is the softest line in the budget and is labelled as such |
| **Subtotal** | **11.1** | **35.4** | — | |
| Distribution losses, 5% | 0.6 | 1.8 | — | ESTIMATE — shipboard distribution practice |
| **Total ship systems, average** | **11.7** | **37.1** | — | |

**Top-down cross-check.** Published figures for the Ford class put installed electrical generation at roughly 104 MW for about 4,500 embarked souls — ship's company plus air wing, including catapult and air-operations loads this ship does not carry. That is ~23.1 kW per soul; scaled to 3,168 souls it gives **~73 MW**. The cross-check sits above the bottom-up build, as it should (it prices a whole carrier's generation, not just its steady draw), and it sets the top of the planning band:

> **Planning band: 10–75 MW average.** Bottom-up 12–37 MW; carrier cross-check ~73 MW. Peaks (railgun pulse, deck cycles, the elevator) are short and capacitor- or schedule-buffered; they do not move the average the ledger must carry.

## 3. The elevator, computed

The one load that can be computed from the record rather than estimated: the deck elevator lifting a heavy dropship. Lifted mass = craft 160 t + platform 57.1 t = **217.1 t**; travel **40.0 m**; sizing basis stated — 1 g-equivalent (the lift works against ship acceleration; 1 g is the conservative sizing case), hoist speed 0.5 m/s, drive efficiency 0.85.

- Peak draw: 217,100 kg × 9.81 × 0.5 / 0.85 = **1.25 MW** during an 80-second lift.
- Energy per lift: **100.2 MJ**. At four lifts a day the average is under 5 kW — nothing, against the band.

One transient belongs on the same page: recharging the capacitor bank. The bank stores 1.737 TJ of record; refilling it from empty at the core's full output would take 1.737 TJ / 57.9 GW = **30.0 seconds of the core's whole output**. That is a scheduling fact for spin-up, not a steady load, and it is already implicit in the ledger — stated here so the budget carries it openly.

## 4. The shortfall, and Brian's options

The shortfall is exact: the ledger allocates **0 MW** to ship systems, and ship systems draw **10–75 MW**. The shortfall is therefore **10–75 MW — between 0.02% and 0.13% of the core's output**. Options, Brian's to rule on; this budget recommends none:

- **(a) Grow the core figure.** Rule the core at 57.9 GW plus a ship-systems allowance — 57.98 GW covers the top of the band. This moves one figure of record (the core's output) and leaves the 34.7 / 23.2 split untouched.
- **(b) Re-split the ledger.** Take the allowance from inside the 57.9 GW: at the band's top, 75 MW is 0.22% of the rings line. This moves the split of record — 34.7 / 23.2 GW becomes 34.7 / 23.2 minus the ship draw, in whatever proportion Brian rules.
- **(c) Carry the gap, now quantified.** Leave the ledger as printed and let the variant package carry this budget as its priced statement of the open: ship systems draw 10–75 MW that the ledger does not assign. The gap stops being an unknown either way — after this document it is a number, not a question.

## 5. Honest labels

- **Of record:** the ledger (57.9 = 34.7 + 23.2 GW, ship-systems allocation zero), the ship's current figures, the elevator's masses and travel, the capacitor bank's 1.737 TJ.
- **Estimate:** every load line, each on its printed basis. The widest uncertainties are the thermal-loop fraction and the plasma-drive auxiliaries (no drive rating exists to anchor them). Challenging any basis and re-running the script is a five-minute job; the totals are robust to any single line, because no plausible correction moves the band by an order of magnitude — and an order of magnitude is what the verdict would need.
- **Stated as none, because none exists:** any weapon performance figure, any drive rating, any equipment rating for the sensor and communications fit. The budget prices their *power draw as loads*, from public analogues, and says so.
- No monetary figure appears anywhere in this document.

*Budget only — no design file, note or sizing was altered in its preparation. Nothing posted.*

----- END VERBATIM DOCUMENT -----

## III.6 Ship-scale gyroscopic coupling

### SHIP_GYRO_COUPLING.md

Source of record: `/home/hatch/workspace/your_files/SHIP_GYRO_COUPLING.md`

----- BEGIN VERBATIM DOCUMENT -----

# SHIP-SCALE GYROSCOPIC COUPLING — EVENT HORIZON GALACTIC CARRIER (REV 4 CARRIER VARIANT)

**Commissioned by Brian Durgin, 2026-11-27.** This computation closes **open item 2** of the engine-fit audit (`REV6_ENGINE_FIT_AUDIT.md` §6), carried into the Rev 4 carrier variant package: the gyroscopic coupling of the spinning machine to the ship has never been computed at ship scale, in any revision. It changes no design and moves no engine number.

**Ship of record for this computation:** the Rev 4 carrier variant at its current figures — displacement **151,498 t**, centre of mass **−0.44 / +0.29 m**, length overall 324.1 m — with the engine of record in the bay: copper ring Ø 25.00 m spinning on Z, brass ring Ø 29.91 m the static spine, gold Y Ø 36.61 m and gold X Ø 42.86 m spinning and precessing as one hub-locked pair at δ0 = 15°.

**Computation preserved at** `~/workspace/ship_gyro/gyro_compute.py`, numbers at `~/workspace/ship_gyro/gyro_numbers.json`. Method: Brian's EH-6 identity — **ART ENERGY, I·ω·Ω = M·g·d** — applied per body, with the moments of separate bodies added **as vectors, never as scalars**, exactly as the EH-6 record rules.

---

## Verdict, stated plainly

**A trim and mount-load item — not a manoeuvring concern — at any rate the ship could plausibly run. The one number that matters is the mount reaction, and it is now a number.**

- The gold pair's precession drives a forced attitude wobble of **0.10°** — and that amplitude does not grow with speed: at the record's spin-to-precession ratio it is set by geometry and inertia alone, the same 0.10° at bench rates, at 1 RPM, and at 0.1 RPM. It is a trim figure an attitude system holds, not a manoeuvring limit.
- The angular accelerations the coupling can impose on the ship are **1.1 × 10⁻⁵ rad/s²** at 1-RPM-class rates — five orders below anything a manoeuvring answer would feel.
- What the drum mount must actually react is the pair's resultant moment: **9.3 × 10⁶ N·m** at 1-RPM-class rates, rising with the product of spin and precession to **1.30 × 10¹⁰ N·m** if the ship ever ran the bench demonstrator's rates. Those bench rates are **not ship rates of record** — no ship rate exists in any revision — so the mount figure is given parametrically (§4), ready to close the moment Brian names a ship rate.

**Verdict: CLOSED as a computation — the coupling is quantified parametrically.** The remaining unknown is not a method gap; it is the ship's operating rate, which is Brian's to set.

---

## 1. The hard gate — the bench control, run first

The commission's condition: the method must reproduce the EH-6 bench figure before any ship number is trusted. The bench inputs of record: per-ring moments **5.17 N·m** and **3.52 N·m**, δ0 = 15°, geometry factor **0.694**, implied moment angle **94.35°**, verified resultant **6.03 N·m** (the scalar sum 8.69 N·m overstates, and is forbidden).

| Check | Result | Target |
|---|---|---|
| Resultant via the record's geometry factor: 0.694 × 8.69 | **6.0309 N·m** | 6.03 N·m |
| Resultant via the law of cosines at the implied angle 94.35° | **6.0298 N·m** | 6.03 N·m |
| Implied angle recovered from (5.17, 3.52, 6.03) by the law of cosines | **94.35°** | 94.35° |
| Geometry factor implied by the record's resultant: 6.03 / 8.69 | **0.6939** | 0.694 |

**Gate: PASS.** Both routes land on 6.03 N·m and the angle recovers exactly. The ship computation below uses the identical recipe: EH-6 per body, vector addition at the record's factor for δ0 = 15° — the same δ0 the ship's pair runs at.

## 2. The rotors — masses from the record's own basis

The Rev 4 budget carries the machine's turning parts as one line — rings, crystals, hubs, **7,153.7 t** — built in `rev4_sizing.py` from torus and box geometry at stated densities. Decomposed by that same build, the line reproduces **exactly** (residual 0.0 kg):

| Part | Mass | Spin inertia I = m·R² | Treatment |
|---|---|---|---|
| Copper ring, Ø 25.00 m (R 12.500 m) | 2,105.8 t | 3.29 × 10⁸ kg·m² | Spins on Z; no precession of record |
| Brass ring, Ø 29.91 m | 1,080.8 t | — | **EXCLUDED — it does not spin.** The brass is the structural spine: it holds the machine together and carries the gold pair's polar hubs. A static part has no spin, no angular momentum and no gyroscopic moment; including it would be an error, so it is left out and the leaving-out is stated here |
| Gold Y, Ø 36.61 m (R 18.305 m), including its 12 pads and 12 crystals | 1,807.1 t | 6.06 × 10⁸ kg·m² | Spins and precesses, hub-locked pair |
| Gold X, Ø 42.86 m (R 21.430 m), including its 12 pads, 12 crystals and the pair's hub allowance | 2,160.0 t | 9.92 × 10⁸ kg·m² | Spins and precesses, hub-locked pair |

Inertias are the thin-hoop spin inertias about each ring's own axis — the inertia EH-6's left-hand side takes. The cage is static and hull-mounted; it is not a rotor and appears nowhere in this computation.

## 3. The ship's pitch inertia, computed for this variant

The Rev 6 audit quoted a pitch-inertia proxy for Rev 6 (+44.9% over Rev 5). That figure belongs to the longer Rev 6 hull and is **not** reused here. This variant's inertia is computed from her own line set — the current figures rebuilt line by line from the record's construction (the rebuild lands exactly on the printed state: 151,498 t, −0.44 / +0.29 m, a second control):

| Measure | Value |
|---|---|
| Lumped pitch-inertia proxy, Σ m·(x − x_CoM)² — the Rev 6 audit's method, for comparability | **8.06 × 10⁸ t·m²** |
| Full point-mass pitch inertia, Σ m·[(x − x_CoM)² + (z − z_CoM)²] — what a pitch rotation actually sees | **8.16 × 10¹¹ kg·m²** |

For scale: Rev 5's proxy on the same method was 7.22 × 10⁸ t·m². The variant sits 12% above Rev 5 — her own number, not Rev 6's.

## 4. The coupling, parametrically — and at reference rates

No ship spin or precession rate is of record in any revision. The rates in the record — golds 37.5 RPM, precession 28.56 RPM, copper 30 RPM — are the **Rev E bench demonstrator's** locked kinematics. Borrowing them silently as ship rates would invent a figure of record, so the ship result is stated as a coefficient first, and evaluated at labelled reference rates second:

> **Gold-pair resultant moment = 1.108 × 10⁹ × ω × Ω  N·m** (ω = spin, Ω = precession, both in rad/s), the pair vector-added at the record's factor 0.694 for δ0 = 15°. Name any rate pair and the moment follows.

| Reference case | Gold X moment | Gold Y moment | **Pair resultant (vector)** | Forbidden scalar sum | Ship angular acceleration | Forced wobble |
|---|---|---|---|---|---|---|
| Bench rates — 37.5 RPM spin, 28.56 RPM precession (**reference only, not ship rates**) | 1.165 × 10¹⁰ N·m | 7.11 × 10⁹ N·m | **1.30 × 10¹⁰ N·m** | 1.88 × 10¹⁰ N·m | 1.60 × 10⁻² rad/s² | 0.102° |
| 1 RPM spin, 0.7616 RPM precession (same ratio) | 8.29 × 10⁶ N·m | 5.06 × 10⁶ N·m | **9.26 × 10⁶ N·m** | 1.33 × 10⁷ N·m | 1.14 × 10⁻⁵ rad/s² | 0.102° |
| 0.1 RPM spin, 0.07616 RPM precession | 8.29 × 10⁴ N·m | 5.06 × 10⁴ N·m | **9.26 × 10⁴ N·m** | 1.33 × 10⁵ N·m | 1.14 × 10⁻⁷ rad/s² | 0.102° |

Two readings matter:

- **The wobble amplitude is rate-independent.** Forced at the precession frequency, the ship's angular answer is M / (I_ship · Ω²); since M itself grows as ω·Ω, the Ω² in the denominator cancels one Ω and the amplitude reduces to a ratio of inertias times the rate ratio ω/Ω — fixed at **0.102°** whenever the pair keeps the record's proportions. Speeding the machine up does not make the ship wobble more; it makes the mount work harder. That is the honest shape of the coupling.
- **The vector rule is worth 30% at ship scale, as at bench scale.** At bench rates the forbidden scalar sum would overstate the mount load by 5.8 × 10⁹ N·m. EH-6's rule — per body, then vectors — is what keeps the ship figure honest, exactly as it kept the bench figure at 6.03 rather than 8.69.

**The copper ring** makes no steady moment of its own: it spins on Z with no precession, so its angular momentum (1.03 × 10⁹ kg·m²/s at the bench rate of 30 RPM, reference only) is a fixed vector the ship carries. It couples only when the **ship** rotates: M = L × Ω_ship. At that reference rate, a ship pitch of 0.1°/s raises **1.8 × 10⁶ N·m** and a hard 1°/s pitch raises **1.8 × 10⁷ N·m** — angular accelerations of order 10⁻⁵ rad/s² against the pitch inertia. A manoeuvring footnote, not a concern, at any copper rate in the same class.

## 5. What this means for the ship

- **Manoeuvring: not a concern.** At any plausible operating rate the coupling's angular accelerations sit at or below 10⁻⁵ rad/s², and the steady wobble is a tenth of a degree. The plasma drive's attitude authority — whatever it is sized at, and no sizing is of record — is not measurably taxed by the machine's motion at these rates.
- **Trim: a real, small, steady item.** A 0.10° forced wobble at the precession frequency is a known, periodic trim input — the kind of figure an attitude budget carries as a line, now with a number on it.
- **The mount: the figure to design to.** The drum mount and pedestal react the pair's resultant, cyclically, at the precession frequency. At 1-RPM-class rates that is **9.3 × 10⁶ N·m**; it scales as ω·Ω from the coefficient in §4. If the ship were ever run at the bench demonstrator's rates — which nothing in the record proposes — the mount would have to react **1.30 × 10¹⁰ N·m**, roughly thirty times the dorsal moment of the nuclear turret battery that Rev 4's balance works so hard to counter (42,970 t·m of record). That comparison, not the wobble, is why the ship's operating rate is a design decision and not a detail.

## 6. Honest labels

- **Of record:** the EH-6 identity and its vector rule; the bench control figures; δ0 = 15°; the ring diameters; the rings line's mass basis and its decomposition (reproduced exactly); the variant's mass model and stations; the pitch-inertia method (the record's own lumped model).
- **Computed:** the inertias, the parametric coefficient, the reference-case moments, the wobble amplitude. The lumped-mass pitch inertia is a sizing-model figure, as in every revision — not a structural analysis.
- **Not of record, and not invented:** the ship's spin and precession rates. The bench rates appear only as a labelled reference case. The moment Brian sets a ship rate, §4's coefficient turns this report's parametric answer into a single number with no further method work.
- **Excluded, with the reason stated:** the brass spine (static — no spin, no moment) and the cage (static, hull-mounted). No scalar sum appears anywhere in this computation.
- No monetary figure appears anywhere in this document.

*Computation only — no design file, note or sizing was altered in its preparation. Nothing posted.*

----- END VERBATIM DOCUMENT -----

## III.7 EH-001 materials survey

### EH001_MATERIALS_SURVEY.md

Source of record: `/home/hatch/workspace/your_files/EH001_MATERIALS_SURVEY.md`

----- BEGIN VERBATIM DOCUMENT -----

# EH-001 MATERIALS SURVEY — GRAPHITE, AND THE REST OF THE TABLE

**Commissioned by Brian, voice call 2026-11-27.** Survey of what the
materials of the periodic table can and cannot do inside the EH-001
machine as designed. One design change is ordered in this survey
(graphite, Section 1). Everything in Section 2 is a **survey finding
for Brian to rule on — not a design change.**

## The standing line

No material on the table creates negative energy. The requirement
ρ = −1.656×10⁴⁰ J/m³ is set by the geometry of the shell, not by what
the machine is built from. Every entry below concerns mass, strength,
conduction, optics, magnetics or heat — the engineering of the
machine, never the sign of its energy. That line is stated once, here,
and not repeated per entry.

**The machine these entries are judged against** (record of design):
a fusion-ball core at the adopted design point B = 5 T,
n = 1×10²⁰ m⁻³, T = 10 keV, 50/50 deuterium–tritium; the copper Z
ring — silver-clad since Brian's amendment of 2026-11-27 — as the
conductor path of record; the brass structural spine; two gold rings
carrying 24 through-wall tuning crystals, their optics governed by
EH-7 (gold gap 2.4 eV → 517 nm; silver 3.7 eV → 335 nm); a
carbon-fibre cage; and the EVENT HORIZON composite body — carbon-fibre
composite with carbon-nanotube fibre lattice strands.

---

## 1. GRAPHITE — ADDED TO THE BUILD (Brian's order, 2026-11-27)

### 1.1 What graphite is, in numbers

Graphite is crystalline carbon: strong covalent sheets (the basal
planes) stacked under weak van der Waals bonding. Nearly every useful
property below is anisotropic — it runs one way along the planes and
quite differently across them.

- **Density** 2.26 g/cm³ for the crystal; commercial and reactor
  grades run 1.5–1.9 g/cm³ with porosity (PPPL property tables;
  OSTI/ANS graphite scattering review).
- **Diamagnetism.** Graphite is diamagnetic — it is pushed *out* of a
  magnetic field, and **it cannot be a magnet and cannot strengthen
  one.** Pyrolytic graphite measured across its planes has volume
  susceptibility χ ≈ −6.4×10⁻⁴, the strongest diamagnetism of any
  common room-temperature material — about 66 times copper's
  −9.7×10⁻⁶ (IOP Science, *Physics Education* susceptibility table,
  2023; the ratio is computed from those two tabled values). Stated
  against the machine: even on its strongest axis, graphite's
  magnetisation at the 5 T design point opposes the field by only
  χ·B ≈ 0.003 T — three thousandths of a tesla against five. It is a
  perturbation to be aware of near precision field sensors, never a
  player in making the field.
- **Electrical conduction.** A fair conductor along the planes and a
  poor one by metal standards: resistivity ≈ 1,375 µΩ·cm
  (1.4×10⁻⁵ Ω·m, Goodfellow/PPPL data) — computed against copper's
  1.68×10⁻⁸ Ω·m, that is **about 800 times copper's resistivity**.
  Graphite never competes for a conductor path in this machine.
- **Thermal conduction.** The standout property. Highly oriented
  pyrolytic graphite conducts 1,900–1,950 W/m·K along its planes —
  the highest in-plane value of any bulk material short of diamond —
  but only ≈ 5 W/m·K across them (EPO patent EP3050845 literature
  review; Panasonic PGS data). Commercial graphite sits at
  80–240 W/m·K (PPPL). Computed per unit mass at the oriented grade:
  1,950 / 2,260 = 0.86 W·m²/(kg·K) against copper's
  401 / 8,960 = 0.045 — **about 19 times copper's heat spreading per
  kilogram**, and a graphite plate of a given volume masses 0.25 of
  the same plate in copper (densities 2,260 vs 8,960 kg/m³).
- **Heat endurance.** Graphite does not melt at atmospheric pressure;
  it sublimes near 3,650 °C, and its strength *rises* with temperature
  to roughly 2,500 °C — the opposite behaviour to every metal in
  Section 2 (Goodfellow data).
- **Neutrons.** Thermal-neutron absorption cross-section 0.0035 barns
  — a thermal neutron makes on average about 1,200 scattering
  collisions in graphite before being absorbed (nuclear graphite
  literature). That is why graphite is the classic reactor moderator
  and reflector. Caveat of record: fast-neutron irradiation swells and
  distorts graphite crystallites over time (Wigner growth), so
  moderator blocks near the core are a life-limited part (IOP,
  *Structure of different grades of nuclear graphite*, 2012).

### 1.2 What graphite proper adds — carbon is already in the machine

The machine's body is already carbon: carbon-fibre composite and
carbon-nanotube fibre strands. Those are *fibre* forms, bought for
tensile strength. Graphite proper is the *bulk crystalline* form, and
it brings four things the fibres do not:

1. **Bulk heat spreading in plate form**, at the in-plane conductivity
   and per-kilogram figures above.
2. **The strongest room-temperature diamagnetism available**, usable
   as a known, stable, non-magnetic reference material around field
   sensors — and a known small perturbation to keep out of precision
   field volumes.
3. **Machinable moderator and reflector blocks** — solid carbon you
   can shape, stack and replace.
4. **Self-lubricating wear surfaces** — the weak interlayer bonding
   that makes graphite a dry lubricant in air. Honest caveat:
   graphite's lubricity depends on adsorbed moisture and **degrades
   in vacuum**; vacuum-facing bearings on the ship are *not* assigned
   to graphite (molybdenum-disulfide-class coatings are the space
   standard there).

### 1.3 Roles adopted (the amendment)

Graphite is written into the build in these roles, and no others:

- **Thermal spreader plates and straps at the ring drives and coil
  mounts**, oriented grade, basal planes drawn along the heat path on
  the sheet. The anisotropy is a drawing requirement, not a footnote:
  across the planes the same plate conducts at ≈ 5 W/m·K and would
  insulate instead of spread.
- **Eddy-current damping plates where a gentle damper must also
  survive heat or shed mass.** Sized honestly: with resistivity ~800×
  copper's, a graphite plate damps far more weakly per unit volume
  than a copper one. It earns its place only where the plate's heat
  endurance or its quarter-copper mass is the deciding factor; where
  pure damping strength decides, copper stays the damper.
- **Bearing and seal wear surfaces on the bench demonstrator and
  air-side auxiliaries** (dry lubricant in air; vacuum caveat above).
- **Neutron moderator/reflector blocks** in the core's shielding
  layout where moderator mass is wanted, logged as life-limited under
  fast-neutron fluence.

**Not adopted:** graphite as a magnet or magnet component (it is
diamagnetic — the opposite); graphite in any conductor path (800×
copper's resistivity); graphite as structure in place of the fibre
composite (bulk graphite is weak and brittle beside it).

*Filed in the master file as Addendum A8 (see §2.6 there).*

---

## 2. THE REST OF THE TABLE — SURVEY FINDINGS (Brian to rule)

Each entry: the job it could do in this machine, what would change
where a number can be honestly computed, and what it cannot do.
Property values are standard reference data (CRC Handbook of
Chemistry and Physics) unless a source is named inline.

### Aluminium
- **Job:** the lightest honest conductor — buswork, housings, and any
  conductor run where mass outranks volume. Already the bench
  demonstrator's structural metal of record (aluminium-bronze).
- **Computed:** resistivity 2.65×10⁻⁸ Ω·m. At the same geometry an
  aluminium Z ring would resist 1.58× the copper ring's resistance;
  rebuilt at *equal* resistance it needs 1.58× the cross-section yet
  masses only 0.475 of the copper part — aluminium conducts **2.1
  times copper's current per kilogram**. Brian asked on the call
  whether aluminium would let the machine "work easier": lighter and
  easier to machine, yes; the energy requirement is geometry's, and
  does not move.
- **Cannot:** match copper in a fixed volume; hold strength at
  temperature (melts 660 °C, softens far below).

### Titanium (Ti-6Al-4V)
- **Job:** high-strength, corrosion-proof structure — fasteners,
  pressure hardware, hub fittings where steel's mass is unwanted.
- **Numbers:** density 4.43 g/cm³, tensile strength ≈ 950 MPa. As an
  electrical material it is a resistor, not a conductor: resistivity
  ≈ 1.7×10⁻⁶ Ω·m, about 100× copper's; thermal conductivity only
  6.7 W/m·K, so it also traps heat.
- **Cannot:** carry current or heat in this machine; it is structure
  only.

### Beryllium
- **Job:** the stiffest light structure known, and a neutron
  multiplier around the core.
- **Numbers:** Young's modulus 287 GPa at density 1.85 g/cm³ —
  computed specific stiffness 1.56×10⁸ m²/s², **six times
  aluminium's** (Wikipedia/CRC data). Thermal conductivity
  ≈ 200 W/m·K. Nuclear: ⁹Be(n,2n) has a 1.85 MeV threshold, so the
  core's 14.1 MeV neutrons are multiplied, feeding more neutrons to
  the lithium breeding below (fusion blanket literature).
- **Cannot:** be handled casually — beryllium dust is seriously toxic,
  which confines it to sealed, professionally machined parts; it is
  also brittle at room temperature.

### Lithium
- **Job:** the one entry that touches the fuel cycle itself. The core
  burns 50/50 deuterium–tritium, and tritium barely exists in nature —
  a working machine must breed it. ⁶Li + n → T + ⁴He releases
  4.78 MeV with a thermal cross-section of 940 barns; natural lithium
  is only ~7.5% ⁶Li, so a blanket would run enriched (fusion
  breeding literature, HSM University NUC-450; Patsnap breeder
  review).
- **Numbers:** lightest metal, density 0.534 g/cm³. The breeding
  reaction's 4.78 MeV is deposited as blanket heat on top of the
  neutron's own energy.
- **Cannot:** be structure (soft, reactive, melts at 180 °C); and
  breeding answers the *fuel* supply only — it is ordinary positive
  energy, neutron by neutron.

### Magnesium
- **Job:** the lightest structural metal (1.74 g/cm³) for
  non-critical housings and covers where every gram counts.
- **Cannot:** be trusted near heat or fault energy — magnesium
  ignites and burns fiercely once lit, and corrodes readily. Survey
  view: its small mass saving over aluminium does not buy its fire
  risk anywhere near the core or the drives.

### Tungsten
- **Job:** plasma-facing armour and compact radiation shielding.
  Tungsten is the chosen divertor material of ITER for exactly this
  duty: the highest melting point of any metal (3,422 °C) and
  density 19.25 g/cm³, so a thin layer stops what a thick layer of
  anything else would.
- **Cannot:** be used generously — at 19.25 g/cm³ every litre masses
  19.25 kg, and it is brittle below its ductile transition. Armour
  and shielding inserts only.

### Molybdenum
- **Job:** tungsten's lighter understudy for hot structure —
  melting point 2,623 °C at density 10.28 g/cm³; TZM alloy is the
  standard hot-strength material of furnace and rocket practice.
- **Cannot:** resist oxidation in hot air (it volatilises as oxide
  above ~800 °C) — vacuum or inert duty only.

### Niobium, niobium–titanium, and Nb₃Sn — the superconductors
- **Job:** the field coils of the core. This is the strongest finding
  in the survey. The design point holds a 5 T field; a resistive coil
  holding 5 T pays resistive loss every second it runs, while a
  superconductor pays none.
- **Numbers:** niobium has the highest critical temperature of any
  element, 9.2 K (CBMM/Niobium.tech). NbTi: T_c 9.2 K, upper critical
  field Bc2(0) = 14.5 T; from the CERN scaling law
  Bc2(T) = 14.5 × (1 − (T/9.2)^1.7), **Bc2 at 4.2 K = 10.7 T —
  computed, and a 2.1× margin over the 5 T design point** (CERN
  ESIPAP lectures, Ten Kate). Control check on the same design point:
  magnetic pressure B²/2μ₀ at 5 T computes to 9.95×10⁶ Pa — the
  record's own figure, reproduced exactly. Nb₃Sn reaches the
  24 T class and is ITER's toroidal-field conductor at 12 T (CERN
  ESAS, Flükiger) — headroom the present design point does not need.
- **Cannot:** work warm. Superconductivity at these fields means a
  4.2 K helium plant wrapped around the coils, quench protection,
  and brittle Nb₃Sn handled as a ceramic-like material. Adopting
  superconducting coils would be a major ruling by Brian; nothing in
  the ledger has been changed by this finding, and the coils' *field*
  is unchanged — only the loss disappears.

### Neodymium–iron–boron (NdFeB)
- **Job:** permanent magnets for the small end of the machine —
  drive motors, latches, sensor excitation, the bench demonstrator's
  fittings.
- **Numbers:** the strongest permanent magnets made: remanence
  1.42–1.48 T and (BH)max up to ~414 kJ/m³ in N52 grade (manufacturer
  data compilations). Against the machine's scale, stated plainly:
  no permanent magnet reaches the core's 5 T — remanence tops out
  under 1.5 T, and a permanent magnet's field falls with distance
  from its faces.
- **Cannot:** take heat — standard grades lose flux irreversibly
  above ~80 °C — nor resist corrosion uncoated.

### Samarium–cobalt (Sm₂Co₁₇)
- **Job:** the permanent magnet for hot places — the same small jobs
  as NdFeB, where the part runs warm.
- **Numbers:** remanence 1.05–1.16 T, (BH)max 26–32 MGOe — weaker
  than NdFeB — but working to 300–350 °C with the best temperature
  stability of any magnet family (manufacturer data compilations).
- **Cannot:** beat NdFeB on strength per volume; it wins on
  temperature, not power.

### Nickel superalloys (Inconel 718 class)
- **Job:** hot structure — core-adjacent mounts, fasteners and
  housings that must hold strength where aluminium and titanium have
  given up.
- **Numbers:** tensile strength ≈ 1,375 MPa at room temperature and
  useful strength to ~700 °C, at density 8.19 g/cm³.
- **Cannot:** save mass — it is a steel-weight material bought purely
  for hot strength.

### Platinum-group metals (Pt, Ir, Rh)
- **Job:** the instruments' metals — thermocouple pairs (Pt/Pt–Rh),
  corrosion-proof electrical contacts, sensor elements that must not
  drift or oxidise in service.
- **Numbers:** platinum melts at 1,768 °C, iridium at 2,446 °C; both
  are effectively incorrodible in the machine's environments.
- **Cannot:** be structure — dense (Pt 21.45, Ir 22.56 g/cm³), soft,
  and scarce. Grams, in sensors, never kilograms in frames.

### Iron and cobalt (soft magnetics)
- **Job:** flux return paths and yokes for the machine's small
  magnetics — shunts, shields, motor iron.
- **Numbers, and the honest limit:** pure iron saturates at ~2.15 T
  and iron–cobalt at ~2.4 T, the highest saturation of any material.
  Both figures sit **below the core's 5 T design field** — a
  ferromagnetic yoke cannot carry the core field; it saturates at
  less than half of it. Yokes serve the auxiliaries only.

### Zinc, tin, lead
- **Zinc:** sacrificial corrosion protection (galvanising) for steel
  auxiliaries. No machine role beyond that.
- **Tin:** solder and joining; also the partner element in Nb₃Sn
  above. No independent machine role.
- **Lead:** gamma shielding at density 11.34 g/cm³ where tungsten's
  compactness is not needed, and a neutron multiplier in
  lead–lithium breeding blankets (see Lithium). Soft, toxic,
  creeps under its own weight — shielding blocks, never structure.

### Pewter (tin–antimony–copper alloy) — asked after, on the same call
- **What it is:** tin hardened for the casting bench — modern lead-free
  pewter runs 91–97% tin with 1–8% antimony and 0.5–3% copper
  (ASTM B560 grades); older pewter carried lead, up to a fifth or
  more, and is a handling hazard for that reason alone (Patsnap pewter
  analyses; manufacturer compilations).
- **Job, at most:** a decorative cap, a nameplate, a low-stress spacer
  in a place that carries no load and sees no heat. It casts
  beautifully at kitchen temperatures and machines like butter —
  those are virtues for ornaments, and the survey finds no machine
  duty beyond them.
- **Numbers, and why they close the question:** density 7.3–7.5 g/cm³;
  tensile strength only 35–75 MPa by grade; melting range
  170–230 °C, so it is *softening* at temperatures the ring drives
  treat as a cool day; and it creeps measurably under a mere 10 MPa
  at 100 °C — under the ring loads it would flow, slowly and surely,
  out of whatever shape it was cast into. Electrically its
  resistivity is 11–13 µΩ·cm, about 7–8 times copper's, and its
  thermal conductivity (~50–67 W/m·K) is a sixth of copper's.
- **Cannot:** conduct, bear load, face heat, or hold a tolerance.
  **Not adopted** — a survey finding only, recorded because Brian
  asked.

### Silicon and the semiconductors (SiC, GaN)
- **Job:** the machine's nervous system — control electronics,
  sensors, and the power switches that drive the rings and coils.
  Silicon carbide and gallium nitride switches run faster and hotter
  than silicon and are the modern choice for high-power drive
  electronics.
- **Cannot:** live unshielded beside the core — neutron flux
  displaces atoms in semiconductor lattices and degrades devices, so
  the controls sit behind shielding and reach in by cable and fibre.
  That placement is already the design's instinct; this entry only
  names the reason.

### Helium (a note, not a metal)
- If Brian rules for superconducting coils, helium becomes a machine
  material: the 4.2 K bath the NbTi finding depends on. It is listed
  here so the ruling, if it comes, is taken with the cryogenic plant
  in view — the zero-loss coil and the helium plant are one decision,
  not two.

### Bismuth (a footnote on diamagnetism)
- Bismuth is the most diamagnetic *metal* (χ ≈ −1.66×10⁻⁴) — and
  graphite across its planes is still four times stronger
  (−6.4×10⁻⁴). Recorded so the graphite finding above is not read as
  a metal's record: it is the record for any common material, and it
  still moves a 5 T field by only ~0.003 T.

---

## 3. RULED OUT BEFORE THIS SURVEY

- **Silver on the gold rings — DECLINED BY BRIAN (2026-11-27).**
  Silver's band gap (3.7 eV → 335 nm) sits in the ultraviolet against
  gold's 517 nm green (EH-7); cladding or alloying silver onto the
  crystal rings would pull the optics off their tuning. Silver's
  adopted place in the machine is the Z ring's cladding (Addendum
  A7), where conduction, not optics, is the job. Recorded here as a
  ruled-out entry, not a proposal.

## Sources named in this survey

- IOP Science, *Physics Education* (2023), magnetic susceptibility
  table — pyrolytic graphite −638×10⁻⁶, copper −9.7×10⁻⁶.
- EP3050845 literature review; Panasonic pyrolytic graphite sheet
  data — in-plane thermal conductivity 1,900–1,950 W/m·K, c-axis
  ≈ 5 W/m·K.
- Goodfellow / PPPL (Panos) graphite property tables — resistivity
  1,375 µΩ·cm, density 2.25 g/cm³, thermal-neutron absorption
  0.0034–0.0035 barns, sublimation ≈ 3,650 °C.
- IOP (2012), *Structure of different grades of nuclear graphite* —
  irradiation dimensional change.
- CERN ESIPAP lectures (Ten Kate) — NbTi critical surface,
  Bc2(0) = 14.5 T, T_c = 9.2 K, scaling law used above.
- CERN ESAS (Flükiger) — Nb₃Sn at ITER, 12 T.
- CBMM / Niobium.tech — niobium T_c 9.2 K, highest of the elements.
- HSM University NUC-450, Lesson 6; Patsnap tritium breeder review —
  ⁶Li(n,α)T, 940 barns, 4.78 MeV; ⁹Be(n,2n) threshold 1.85 MeV.
- Magnet manufacturer data compilations — NdFeB N52 remanence and
  (BH)max; Sm₂Co₁₇ grades and temperature limits.
- Patsnap pewter analyses; ASTM B560 grade data via manufacturer
  compilations — pewter composition, melting range 170–230 °C,
  resistivity 11–13 µΩ·cm, creep behaviour.
- CRC Handbook of Chemistry and Physics — densities, melting points,
  resistivities and moduli not otherwise sourced above.
- All ratios and margins marked "computed" were calculated from the
  inputs shown, in this survey's working; the magnetic-pressure
  control reproduces the design record's own 9.95×10⁶ Pa at 5 T.

*End of survey. The design of record stands changed only by graphite
(Section 1) and the silver cladding already recorded. Everything else
awaits Brian's ruling.*

----- END VERBATIM DOCUMENT -----

## III.8 Gold ring hollow shell study

### GOLD_RING_HOLLOW_SHELL_STUDY.md

Source of record: `/home/hatch/workspace/your_files/GOLD_RING_HOLLOW_SHELL_STUDY.md`

----- BEGIN VERBATIM DOCUMENT -----

# GOLD RING HOLLOW SHELL — DESIGN STUDY

**Brian's proposal, put on the voice call of 2026-11-28, studied as
ordered:** line the Casimir plate material outside the gold rings,
then take the gold out, leaving a hollow box shell of the plate
material where each gold ring was — and test his question: *"see if
it will line up our crystals now."*

**Status of this sheet:** a study only. **Nothing in it is adopted.**
The design of record — composite ring bodies with a gold optical
surface, 24 through-wall crystals, the masses and gyro figures of
`SHIP_GYRO_COUPLING.md` — does not change. Brian's options are left
open at the end.

**Control, run first:** the study's mass model is the record's own
sizing basis (torus bodies at composite 1600 kg/m3, gold-faced pads
at 2500, crystals at 2200, the pair's hub allowance 180 t). It
reproduces the gyro report's ring totals exactly — gold Y
1,807.1 t, gold X 2,160.0 t — and its pair coefficient
1.108 x 10^9 x omega x Omega N·m, before any new figure is taken
from it. Geometry of record: gold Y diameter 36.61 m, gold X
diameter 42.86 m, ring tube radius 1.324 m, 12 crystals per ring at
30.0 degree spacing, through-wall ports (Amendment A2), coverage
ship 1.0000 / bench 0.9703.

---

## 1. Alignment — his headline question

**Answer: yes, the crystals line up exactly as they do now —
provided the shell holds the port geometry.** Alignment is set by
positions and pointing, not by what the wall is made of. If the
hollow shell keeps each ring's diameter, wall position, and the 12
crystal stations at 30.0 degrees, with the through-wall ports bored
on the same axes, the coverage integral the record carries — ship
1.0000 — is unchanged. Coverage is a geometric overlap of 24 beams
and 24 crystal stations; no term in it names a material.

What crystal pointing actually depends on, stated so the price is
visible:

- **The port bore axis at each station** — the crystal's facets
  point where the bore points. In the solid body the bore is
  referenced through the ring's full section; in a 5 mm wall the
  bore's reference length collapses to the wall thickness. The
  shell therefore needs port bosses or sleeves of something like
  the original chord length at each station, or seat tilt at the
  crystal becomes pointing error one-for-one.
- **Seat flatness and tilt at the 12 stations**, and the crystal's
  own mount (the pads and crystals themselves are untouched by
  this proposal and are carried into the shell unchanged in the
  mass model below).
- **Ring roundness under load.** This is the swap's real alignment
  risk. The solid body's load-bearing section is 5.50 m2; the
  5 mm shell's is 0.042 m2 — 0.76% of it, about 1.5% with the rib
  allowance of Section 3. A thin shell ovalises and breathes under
  hub, precession, and mount loads in a way the solid body does
  not, and every micron of ovalisation at a station is pointing
  drift the solid ring never had. Holding the geometry is a
  stiffness problem, not a materials-identity problem — but it is
  the shell, not the gold, that creates it.
- **The hub geometry** — the pair's shared polar hubs and
  delta0 = 15 degrees are untouched by the swap, and with them the
  pair's relative alignment.

So: alignment survives the swap on paper in full. What it costs is
engineering the shell stiff enough, and the ports long enough, to
hold the geometry the solid body held for free.

## 2. Optics — what the gold was actually doing

EH-7 is the governing optics of record: the gold surface's band
structure — gap 2.4 eV, the 517 nm working band, electron speed
v = Z alpha c = 0.5765c — and its skin depth at 517 nm is
**3.26 nm**. That one number decides this whole section: light at
the working band lives in the first few nanometres of the surface.
A gold layer five skin depths thick (about 16 nm) already passes
less than one part in twenty thousand of the incident intensity;
the Casimir spec's standard coating, 100 nm, is 31 skin depths —
optically indistinguishable from solid gold.

**How much gold the optics needs: a surface, not the bulk.**
Coating both hollow shells, inner and outer faces, at 100 nm
takes **4.0 kg of gold in total** (2,076 m2 of shell at 100 nm).
Even a coating ten times thicker takes 40 kg. The other two
thousand tonnes of the rings of record were never optics — they
are structure and flywheel.

Two cases, as the gold comes out:

- **(a) Shell faces left as the plate substrate** (fused silica /
  glass-ceramic, per the Casimir spec): **the EH-7 optics is
  gone.** Silica has no 2.4 eV band — its own gap is about 9 eV —
  and at 517 nm it is a transparent dielectric reflecting about
  3.5% per face where gold reflects nearly all. The crystals
  themselves are unchanged and still receive and emit, but the
  port walls stop behaving as the gold walls Amendment A2's
  numbers were computed against: the 22.9% port recovery and the
  0.0% outward occlusion no longer hold as computed, beam spill
  enters the shell interior instead of being turned back, and
  every figure in the record that rests on the gold band at the
  ring wall would have to be recomputed against silica's optical
  constants — or withdrawn. This is the one case in the study
  that breaks numbers of record.
- **(b) Shell faces gold-coated** (the plates of the Casimir spec
  are gold-coated; if the coating stays): **EH-7 survives
  entire.** At 100 nm the vacuum and the beams see gold — the
  same band, the same 517 nm response, the same skin-depth
  behaviour — because they never saw anything deeper than 3.26 nm
  of it in the solid ring either. A2's port figures stand, with
  the port-geometry condition of Section 1.

One line for the section: the optics needs the gold's skin, about
4 kg of it; it never needed the gold's body.

## 3. Mass, balance, and the gyro pair

**Stated shell model:** each ring keeps its torus geometry
(centreline radius and 1.324 m tube radius unchanged). The solid
composite body is replaced by a closed hollow shell of the plate
material — 5 mm wall of fused-silica substrate at 2,200 kg/m3 —
plus a rib and port-reinforcement allowance of +100% of the wall
mass. Pads, crystals, and the pair's hub allowance are retained
unchanged: they are the hardware the crystals line up in.

| | Gold Y | Gold X |
|---|---|---|
| Ring body / shell of record | 1,012.9 t body | 1,185.7 t body |
| Hollow shell, wall only | 10.5 t | 12.3 t |
| Shell with rib allowance | 21.0 t | 24.6 t |
| Pads + crystals (+ hubs, X) retained | 794.3 t | 974.3 t |
| **New ring total** | **815.3 t** | **998.9 t** |
| Ring total of record | 1,807.1 t | 2,160.0 t |
| **Change** | **−991.8 t (−54.9%)** | **−1,161.1 t (−53.8%)** |

Consequences, each a scaling of the record's own method:

- **Ship mass and balance:** the pair sheds **2,152.9 t** net.
  The carrier variant's displacement falls from 151,498 t to
  about **149,345 t (−1.4%)**. The rings sit 79.2 m aft of the
  variant's centre of mass, so removing their mass moves the
  centre of mass **about 1.14 m toward the bow** — inside the
  ±6.48 m longitudinal tolerance with room to spare, and
  re-trimmable by the record's own trim provisions. Vertical
  centre of mass moves by millimetres (the rings sit on the
  ship's axis).
- **Gyro coupling:** spin inertia follows mass at the same
  radius (the record's thin-hoop method). The pair's inertia sum
  falls to **0.458** of its record value, so the pair resultant
  coefficient falls from **1.108 x 10^9 to 5.08 x 10^8 x omega x
  Omega N·m** — at 1-RPM-class rates the mount reaction falls
  from 9.26 x 10^6 to **4.24 x 10^6 N·m**. The forced wobble,
  recomputed with the lightened ship's pitch inertia, falls from
  0.102 degrees to about **0.048 degrees**. The coupling was a
  trim item; it becomes a smaller one.
- **Spin-up:** total rotor inertia (copper included, unchanged)
  falls to 0.551 of record, so the 1.737 TJ spin-up scales to
  about **0.96 TJ**, and the capacitor count with it.
- **The price side of the ledger:** the shell must still carry
  the pair's own gyro moment to the hubs, the crystal port loads,
  and its stations' geometry — on 0.76% of the original section
  (1.5% ribbed), in a brittle glass-ceramic where the composite
  body was tough. No stress analysis of a hollow section exists
  in the record; one would have to be run before this trade could
  be called safe, and it, not the mass sum, is where the proposal
  would stand or fall as engineering.

## 4. Casimir — the hollow shell as a cavity

One short section, no inflation. A hollow closed shell is a
**closed cavity, not a plate pair**, and the plate-pair law
(−pi^2 h-bar c / 720 d^4) does not apply inside it: that law
belongs to two facing surfaces across a narrow gap. The record's
closed-geometry result is the conducting sphere (Addendum A9;
QI loophole hunt, corner 5): its Casimir self-energy is
**positive**, +0.04618 h-bar c / a (Boyer) — a self-energy of the
wall, not a negative density filling the volume. A closed box is
of the same family: a small wall self-energy of order h-bar c / L.

Priced for this shell: at the tube radius, the sphere figure
gives about **+1.1 x 10^-27 J per ring**. Even the most generous
wrong-model bound — treating the shell's inner walls, 2.65 m
apart across the tube, as if they were a plate pair — gives a
density of −8.8 x 10^-30 J/m3 in the interior, about
**69 orders of magnitude below** the requirement of record
(rho = −1.656 x 10^40 J/m3), and about −5.6 x 10^-27 J in the
whole enclosed volume. The shell's interior holds vacuum, the
crystals' spill light in case (a), and nothing else. **No new
negative energy appears anywhere in this swap.**

## 5. Verdict table

| Question | Verdict |
|---|---|
| Do the crystals still line up? | **Survives** — alignment is positions and pointing; coverage stays 1.0000 if diameter, stations, and port axes are held. Cost: port bosses and shell stiffness (Section 1). |
| The EH-7 gold optics | **Priced** — lost entirely if the faces are left as bare substrate, breaking A2's port figures as computed; kept entire by a 100 nm gold coating, 4.0 kg for both rings. The optics needs a surface, not the bulk. |
| Mass and gyro | **Priced, in the ship's favour on paper** — pair −2,152.9 t; displacement 149,345 t; centre of mass 1.14 m toward the bow, in tolerance; gyro coefficient 1.108 x 10^9 → 5.08 x 10^8; wobble 0.102 → ~0.048 degrees; spin-up 1.737 → ~0.96 TJ. Against it: 0.76% of the load section in a brittle material, and no hollow-section stress analysis exists. |
| New negative energy from the hollow shell | **Does not appear** — a closed cavity carries a positive wall self-energy of ~10^-27 J per ring; the interior holds no plate-pair density. |
| The design of record | **Unchanged.** This is a study of Brian's proposal, not an adoption of it. |

**Brian's options, left open:** keep the rings as they are;
commission the hollow-section stress analysis that would price
the swap honestly as structure; or rule the gold coating in or out
of the shell faces, which decides Section 2 between its two cases.
No option is taken by this sheet.

---

*Sources of record: master file sections 2.5–2.6 (crystals,
Amendment A2, EH-7) and Addendum A9; `SHIP_GYRO_COUPLING.md`
(ring masses, pair coefficient, wobble) and its sizing basis;
`CASIMIR_ENGINE_SPEC.md` section 1.1 (plate substrate and 100 nm
gold coating); QI loophole hunt, corner 5 (Boyer sphere).
Computation and numbers:
`~/workspace/gold_ring_hollow_shell/compute.py` and
`study_numbers.json` — the control reproduction of the record's
ring totals is asserted in the script before any study figure is
produced. No monetary figures appear in this sheet, per standing
rule.*

----- END VERBATIM DOCUMENT -----

## III.9 Deep Space Event Horizon — Rev 4 design note

### Deep_Space_Event_Horizon_Rev4_design_note.md

Source of record: `/home/hatch/workspace/your_files/Deep_Space_Event_Horizon_Rev4_design_note.md`

----- BEGIN VERBATIM DOCUMENT -----

# DEEP SPACE EVENT HORIZON — REV 4 DESIGN NOTE

**Class:** Super dreadnought, built around the combined two-engine machine (EVENT HORIZON)
**Date:** 2026-11-14 · **Status:** Final package item, released at the display gate on Brian's word
**Sources of record:** `REV4_SIZING.json` (sizing math, mass budget, balance), the Rev 4 CAD display sheets, and the Rev 4 model file. Every figure below is taken from those sources; estimates are labelled as estimates wherever they appear.

## Headline figures

| Quantity | Rev 4 |
|---|---|
| Length overall (LOA) | 324.1 m |
| Maximum beam | 94.5 m |
| Maximum depth | 61.1 m |
| Fineness (LOA / depth) | 5.30 |
| Displacement | 151,696 t |
| Souls carried | 2,030 (ship's company + 2,000 embarked assault troops) |
| Model | 1,269 parts · 93,008 triangles · STL md5 `876e78bc198e85b7564c637680634b70` |

Rev 4 exists because of a fault in Rev 3, stated in numbers in §2 and §4: Rev 3 put the machine at full ledger scale but grew only the stern, so she read top-heavy and, by the same lumped method used here, balanced tail-heavy. Rev 4 sizes the whole ship around the engine first — bay, proportions, mass budget, balance — and builds the hull to those numbers.

## 1. The bay constraint — the engine sets the hull

The combined machine's cage is the largest rigid object in the ship, and the hull is sized from it outward:

- Cage: **Ø 49.0 m × 37.8 m long**, open lattice (33 parts), centre carried **on the ship's centreline**.
- Ring ledger inside the cage (diameters of record): copper Ø 25.00 m, structural spine Ø 29.91 m, gold Y Ø 36.61 m, gold X Ø 42.86 m; 24 lattice crystals through the gold ring walls, 12 per ring.
- Engineering bay bore: **54.8 m wide × 58.0 m deep**, bay length 55.5 m. Design radial clearance requirement: at least 2.0 m all round (minimum bore 53.0 m). As built, the worst cage-to-hull clearance is **+2.92 m** — positive at every station.
- Bay volume 138,545 m³ against a cage envelope of 71,281 m³: the machine occupies 51.4% of its bay, leaving working room around it.
- The machine centre sits at **74.6% of LOA from the bow** — the three-quarter point — fully inside the bay bulkheads (§9).

## 2. Proportion derivation — restoring the fineness

| | Rev 2 | Rev 3 | Rev 4 |
|---|---|---|---|
| LOA | 173.3 m | 184.9 m | 324.1 m |
| Hull depth | 37.8 m | 59.2 m | 61.1 m |
| Fineness (LOA / depth) | 4.58 | 3.12 | 5.30 |

Rev 3's fault was proportion, not size: depth grew 37.8 → 59.2 m while length grew only 173.3 → 184.9 m, fineness fell from 4.58 to 3.12, and the engineering drum crowned **+10.7 m above the forward hull line**. That crown is the top-heavy read. Rev 4 holds the depth the bay demands (61.1 m) and restores the proportion by length: fineness **5.30**, with the deep section carried through the aft body so no part of the engineering section crowns above the hull line. (Rev 3 length as printed in the Rev 3 design note; a station integration of that hull gives 186.3 m. The balance comparison in §4 uses one consistent method for both ships.)

## 3. Mass budget

Every line below is from `REV4_SIZING.json`, with its basis labelled. **OF RECORD** means the figure comes from the program ledger (counts, geometry, power). **ESTIMATE** means a stated design-stage assumption — the basis is printed so any line can be challenged and re-run.

| Item | Mass (t) | Basis |
|---|---|---|
| Hull structure | 13,375.7 | ESTIMATE — shell area 69,665 m² × 120 kg/m² armoured areal density × 1.6 framing/decks factor |
| Fusion core | 5,030.3 | ESTIMATE — core Ø 22.9 m of record; 800 kg/m³ mean density over the sphere volume |
| Pedestal | 450.0 | ESTIMATE — steel allowance (the single central stand) |
| Rings, crystals, hubs | 7,153.7 | ESTIMATE — geometry of record × composite 1,600 / copper 8,960 / gold-faced pads eff. 2,500 / crystal 2,200 kg/m³ |
| Cage | 2,533.0 | ESTIMATE — cage geometry of record × composite 1,600 kg/m³ |
| Capacitor bank — fore (68%) | 47,246.4 | OF RECORD count / ESTIMATE mass — 3,474,000 units × 500 kJ = 1.737 TJ of record; 20 kg per unit at 25 kJ/kg (supercapacitor class) |
| Capacitor bank — aft (32%) | 22,233.6 | OF RECORD count / ESTIMATE mass — as the fore bank; bay-local pulse store flanking the bay |
| Radiators (fitted) | 38.9 | ESTIMATE — fitted panel area × 8 kg/m²; dorsal/ventral symmetric |
| Plasma drive — nacelle raft | 2,200.0 | ESTIMATE — stern nacelle raft allowance |
| Plasma drive — ventral pack | 1,300.0 | ESTIMATE — ventral rocket pack allowance, placed low |
| Aperture + drive misc. | 100.0 | ESTIMATE — stern aperture assembly allowance |
| Bow forks + funnels | 800.0 | ESTIMATE — TF-002 fork assemblies + scoop funnels allowance (the bow carries these only) |
| Weapon pods | 500.0 | ESTIMATE — quad pods at the amidships flanks |
| Dorsal fittings | 900.0 | ESTIMATE — railgun, VLS, sensor dome, point-defence turrets allowance |
| Nuclear turret battery | 1,350.0 | ESTIMATE — 3 dorsal turrets × 450 t (turret + barbette); a design fitting — no yield or performance figure is stated |
| Nuclear magazine | 1,800.0 | ESTIMATE — below-deck magazine allowance, adjacent to the armory |
| Armory | 2,500.0 | ESTIMATE — armory structure + assault-force stores allowance |
| Troop decks | 550.0 | ESTIMATE — fitout 24,000 m³ × 15 kg/m³ + 2,000 troops at 95 kg with kit |
| Crew decks | 700.0 | ESTIMATE — ship's company habitation + bridge/operations fitout allowance |
| Medical bays (× 2) | 350.0 | ESTIMATE — two bays, equipment-dense fitout |
| Hangar group (flight bay) | 2,180.0 | ESTIMATE — fitout of 88,655 m³ clear volume × 7 kg/m³ + 12 craft at stated masses + doors/structure; carried low |
| Drone bay | 300.0 | ESTIMATE — ventral drone bay + 4 drones allowance |
| Flank bays | 250.0 | ESTIMATE — flank hangar bays + craft allowance |
| Life support | 1,713.8 | ESTIMATE — 12 tank shells + fitted water tankage + 12 scrubber banks + O2 reserve; tanks carried low |
| Cargo — main | 4,000.0 | ESTIMATE — manifest allowance |
| Cargo — trim | 6,000.0 | ESTIMATE — trim mass; its longitudinal position is a balance variable (§4) |
| Propellant — forward | 6,000.0 | ESTIMATE — plasma-drive propellant, forward shoulder tank group, carried low |
| Propellant — aft | 6,000.0 | ESTIMATE — plasma-drive propellant, drive-section tank group |
| Scoop machinery | 350.0 | ESTIMATE — blankets, separators, manifold, feed lines allowance |
| Design margin (10%) | 13,790.5 | ESTIMATE — placed at the running centre of mass (balance-neutral) |
| **Total displacement** | **151,696** | Sum of the lines above |

The largest single line is the capacitor bank: **69,480 t** combined (47,246.4 fore + 22,233.6 aft) — the 1.737 TJ spin-up store is heavy, and its split is a balance decision, not just stowage (§4). The nuclear turret battery is 3 × 450 t = **1,350 t**, and because it sits on the dorsal centreline it carries a dorsal moment of **+42,970 t·m** that the balance must answer (§4).

This budget supersedes the legacy worked scenario of `event_horizon_engine_math.md` (a 1.0e6 kg ship) as the ship scenario: the Rev 4 total is larger by a factor of **~152×**. That scenario's 5.0 PJ mission-energy figure belongs to the core's power ledger; it is not booked as ship kinetic energy (§8).

## 4. Balance — the top-heavy fix, in numbers

Method: a lumped-mass model — every line of the §3 budget placed at its design station, centre of mass computed from the placements. Tolerances were set before the iteration, not after: **longitudinal CoM within ±2% of LOA of midships (±6.48 m)** and **vertical CoM within ±1.0 m of the centreline**, the centreline being the thrust axis of the stern drive.

The placement moves that achieve it:

- **Capacitor bank split 68% fore / 32% aft.** The bank is the heaviest thing in the ship; putting 47,246.4 t of it forward and 22,233.6 t bay-local is the single largest balance lever.
- **Cargo trim** (6,000 t) is carried as the fine longitudinal variable; its station is set by the balance, not by convenience.
- **The turret battery's dorsal moment (+42,970 t·m) is countered low:** the ventral rocket pack placed at the bottom of the drive section, the nuclear magazine (1,800 t) below deck at z −1.8 units, the hangar carried low, and the tank farm — forward propellant group and life-support tanks — below the centreline.

Results, with Rev 3 computed by the same method for comparison:

| | Rev 4 | Rev 3 (same method) |
|---|---|---|
| Displacement | 151,696 t | 111,023 t |
| Longitudinal CoM offset | **−0.01 m** (tolerance ±6.48 m) | **−46.97 m** (tolerance ±3.73 m) |
| Vertical CoM offset | **−0.05 m** (tolerance ±1.0 m) | −0.34 m (tolerance ±1.0 m) |
| Within tolerances | **Yes** | **No** |
| Thrust-line residual moment arm | 0.05 m | — |

Rev 3's longitudinal offset fails its tolerance by a factor of ~12.6×. In plain words: **Rev 3 was tail-heavy** — its mass sat aft, which with the crowned drum is exactly the top-heavy read Brian flagged. **Rev 4 is balanced on her centreline:** the centre of mass sits effectively at midships and on the thrust axis, and the stern drive pushes through it with a residual moment arm of five centimetres. (The Rev 3 comparison carries only the systems Rev 3 has — crew of 8, no troops, no hangar, no turret battery, no sized propellant line — under the same lumped method and unit densities.)

## 5. Life support — 2,030 souls

Rev 4 carries 30 ship's company (life-support sizing basis; berthing is fitted for 32) plus 2,000 embarked troops: **2,030 souls**, a scale factor of **253.75×** over the Rev 3 basis (3 tanks, crew of 8).

- **Scrubbers:** 508 unit-equivalents required → **528 fitted** (12 banks × 44 units), a capacity of 2,112 souls — a 4% margin over requirement.
- **Water:** minimum 404.5 m³ (180-day makeup 219.2 m³ + 14-day emergency reserve 85.3 m³ + technical allowance 100.0 m³) → **1,582 m³ fitted** (12 tanks × 131.8 m³), about 3.9× the minimum. For scale: Rev 3 fitted 1,571 m³ for 8 crew; Rev 4 fits nearly the same tankage for 2,030 souls, and the margin lives in the demand math, not in oversized tanks.
- **O2 reserve:** 23.9 t.

## 6. Flight bay — assault lift

Stated assumptions (estimates, printed so they can be challenged): **8 standard dropships** (envelope 22 × 9 × 7.5 m, 50 troops each, 90 t each) and **4 heavy dropships** (30 × 12 × 9 m, 150 troops each, 160 t each).

- Single-wave lift: 8 × 50 + 4 × 150 = **1,000 troops per wave** — half the embarked force in one launch.
- Craft envelope volume 24,840 m³ × handling factor 2.2 → required clear volume **54,648 m³**.
- Fitted hangar: 89.5 × 65.6 × 15.1 m = **88,655 m³ clear** — the requirement fits with room to spare.
- The ventral drone bay and its 4 drones are retained, as are the flank bays and their craft. Troop staging sits by the armory at cargo level, one deck from the hangar.

## 7. Radiator verdict — the shortfall, stated plainly

The core's waste heat is 5.79 GW. At emissivity 0.90 the rejection requirement is **277,008 m² at 800 K / 113,463 m² at 1000 K / 54,718 m² at 1200 K**.

Fitted: **4,863 m²** — 10 drum panels plus 4 deployable wings, dorsal/ventral symmetric. That is **4.3% of the 1000 K requirement**, rejecting **0.25 GW at 1000 K** (0.52 GW at 1200 K) of the 5.79 GW.

**Verdict: SHORTFALL.** Sustained full-power running requires the full 113,500 m²-class fit. The fitted area is what the present hull arrangement carries; closing this gap is a later design-stage item. It is recorded here, in the sheet inventory, and in the sizing file — not shrunk, not hidden.

## 8. Propulsion — two ledgers, kept separate

The split is a stated rule of this design, restated by Brian on 2026-11-14:

- **The EVENT HORIZON ring engine shapes the warp bubble only. It contributes NO thrust and is credited with NO delta-v.** The core's 57.9 GW is booked to the machine — 34.7 GW to the rings, 23.2 GW to the crystals — with ship systems on the same power ledger.
- **All movement in normal space is manual, on the stern plasma drive:** the nacelle raft, ventral pack, and aperture assembly (6 bells) at the extreme rear. Thrust, manoeuvring, docking, and aiming are this drive's alone, and all thrust/delta-v bookkeeping belongs to this ledger. Inside the bubble the ship rides; the plasma drive throttles to trim.
- No thrust rating for the plasma drive is of record, so none is stated.

## 9. Layout of record

Front to back, as ordered and as built:

- **Bow:** TF-002 tuning-fork assemblies × 2 and the stardust scoop funnels × 2 (the hood scoop). The bow carries these only.
- **Amidships — the ship's middle mass:** bridge at the forward end of the amidships mass; crew decks (berthing, mess, recreation for the ship's company); troop decks for 2,000 (berthing, mess, staging); the flight bay; **two medical bays** (Brian's explicit order for this ship — the first ship's no-sick-bay plan governed Rev 2/Rev 3 only); the armory with troop staging, and the nuclear magazine below it; cargo, main and trim.
- **Three-quarter point:** the engineering bay — machine centre at **74.6% of LOA**, fully inside the bay bulkheads, the cage around the machine inside the drum.
- **Extreme rear:** the plasma drive. The nacelle raft sits fully aft of the bay's aft bulkhead; the drive is the rearmost structure on the ship.
- **Scoop line:** funnels → feed lines aft to engineering. On both lines the tritium blanket sits **forward of the separator**, and deuterium is skimmed **downstream of the blanket only** — no scoop stream passes near the blanket. The line feeds the core manifold.

## 10. Dimensions Rev 3 → Rev 4, and the as-built inventory

| | Rev 3 | Rev 4 |
|---|---|---|
| LOA | 184.9 m | 324.1 m |
| Beam | 85.7 m | 94.5 m |
| Hull depth | 59.2 m | 61.1 m |
| Fineness | 3.12 | 5.30 |
| Displacement | 111,023 t (same-method) | 151,696 t |
| Engineering bay bore | 51.7 × 56.1 m | 54.8 × 58.0 m |
| Cage | Ø 49.0 m | Ø 49.0 m (on the centreline) |

Part inventory, verified by count from the Rev 4 part map (1,269 parts total):

- Lattice crystals **24** (12 + 12), through-wall, with **24 gold facet pads** · spinning cage **33 parts**
- Capacitor bank **14 blocks / 68 cells** (split 68% fore / 32% aft)
- Life-support tanks **12** · scrubber banks **12**
- Medical bays **2** · dorsal nuclear turrets **3** (6 barrels) · railgun **1** · VLS **12 cells** · point-defence turrets **5**
- Dropships **12** (8 standard + 4 heavy) · drones **4**
- Radiators **10 drum panels + 4 deployable wings** · armour panels **721**
- Parts named for a sick bay: **0** — the medical bays are a deliberate, ordered fitting of this ship, not an inherited one
- **Totals: 1,269 parts · 93,008 triangles · STL md5 `876e78bc198e85b7564c637680634b70`**

## 11. Honest labels

- This is **design-stage sizing**, not classification-grade engineering. Hull geometry, part counts, ring diameters, crystal count, and the power ledger are **of record**. Every mass is an **estimate** on a stated basis (§3); the balance is a lumped-mass model, not a structural analysis; the flight-bay and habitation figures rest on the stated assumptions in §5–§6.
- Where no figure is of record — plasma thrust rating, turret yield or performance — **none is stated**.
- The radiator shortfall (§7) is the open design item of record for the next design stage.
- This note sizes a ship to carry the engine and balances her on paper. It moves no physics verdict: the program's gate tally stands as sealed elsewhere, and the shell-formation gate remains as it stands there.

*Package: this note (MD + PDF), the Rev 4 STL, six renders (hero, stern, top, cutaway, profile, profile comparison), and the two CAD display sheets — all in Brian's files. Rev 3 and earlier ships are preserved untouched as history. Nothing posted.*

----- END VERBATIM DOCUMENT -----

## III.10 Rev 4 carrier variant

### Deep_Space_Event_Horizon_Rev4_carrier_variant_design_note.md

Source of record: `/home/hatch/workspace/your_files/Deep_Space_Event_Horizon_Rev4_carrier_variant_design_note.md`

----- BEGIN VERBATIM DOCUMENT -----

# DEEP SPACE EVENT HORIZON — REV 4 CARRIER VARIANT DESIGN NOTE

**Class:** Super dreadnought, built around the combined two-engine machine (EVENT HORIZON)
**Date:** 2026-11-27 · **Status:** WORKING DRAFT — commissioned on Brian's order of 2026-11-27. **Rev 4 as printed remains the design of record until Brian accepts this variant.** Nothing in the Rev 4 note, `REV4_SIZING.json`, the merge study, or any Rev 5 / Rev 6 file has been altered.
**Sources of record:** `Deep_Space_Event_Horizon_Rev4_design_note.md` and `REV4_SIZING.json` (the Rev 4 hull, mass budget, balance and specifications carried forward); `SHIP_LAYOUT_MERGE_STUDY.md` (the October carrier face as developed there — fold-ins F-A to F-F, §6.1 — and the expansion pricing method of its §5); `Deep_Space_Event_Horizon_Rev6_design_note.md` and `REV6_ENGINE_FIT_AUDIT.md` (method: control cases reproduced before modification; every added tonne priced for delta-v). The computation is preserved at `~/workspace/ship_merge/rev4_carrier_variant_compute.py`, results at `~/workspace/ship_merge/REV4_CARRIER_VARIANT.json`. Every figure below is taken from those sources or recomputed from them where the note says so; estimates are labelled as estimates wherever they appear.

## Headline figures

| Quantity | Rev 4 (of record) | Rev 4 Carrier Variant (draft) |
|---|---|---|
| Length overall (LOA) | 324.1 m | 324.1 m (unchanged) |
| Maximum beam | 94.5 m | 94.5 m (unchanged) |
| Maximum depth | 61.1 m | 61.1 m (unchanged) |
| Fineness (LOA / depth) | 5.30 | 5.30 (unchanged) |
| Displacement | 151,696 t | **150,925 t** (−771 t) |
| Troops embarked | 2,000 | **3,000** |
| Souls carried | 2,030 | **3,030** |
| Longitudinal CoM offset | −0.01 m (tolerance ±6.48 m) | **−0.58 m (tolerance ±6.48 m) — PASS, untrimmed** |
| Vertical CoM offset | −0.05 m (tolerance ±1.0 m) | **−0.22 m (tolerance ±1.0 m) — PASS, untrimmed** |
| Radiator fit | 4,863 m² fitted — SHORTFALL of record | 4,863 m² fitted — **shortfall stands** (§7) |
| Delta-v (plasma ledger) | 1.0000 (reference) | **1.0053 × Rev 4** — no buy-back (§8) |
| Model | 1,269 parts · 93,008 triangles | **No new model — none is claimed** |

Brian returned to Rev 4 as the ship design of record and ordered three changes to it: the true engine of record specified in the bay (§1), the October original's carrier face applied (§3, §6, §9), and more sleeping bays (§5). This note is those three changes, computed on Rev 4's own hull and budget, and nothing else. The hull does not grow: every change is a fold-in, a fitout conversion, or a specification corrected to the record.

**Control gate, run before anything was modified:** the computation reproduces Rev 4's printed headline numbers from the printed lines of `REV4_SIZING.json` exactly — displacement **151,696 t**, longitudinal offset **−0.01 m**, vertical offset **−0.05 m**. The variant case was run only after that reproduction passed.

## 1. The bay — the engine of record, stated in full

**What Rev 4's note previously placed in the bay.** The Rev 4 note's §1 specifies the bay's contents by diameter and count only: the cage (Ø 49.0 m × 37.8 m, open lattice, 33 parts, on the centreline), the ring ledger by diameter (copper Ø 25.00 m, structural spine Ø 29.91 m, gold Y Ø 36.61 m, gold X Ø 42.86 m), and 24 lattice crystals through the gold ring walls. Its §10 inventory then describes the cage as a **"spinning cage"**. Nowhere does the Rev 4 note state how the rings move — no axes, no spin, no precession, no drive cascade — and the one motion it does name is the wrong one: the cage does not spin. In the Rev 4 model itself the cage is hard-mounted to the hull (mounts at top and both flanks, per the build script), and the rings sit inside it in their ledger planes.

**What this variant places in the bay — Brian's engine of record, exactly, replacing that specification:**

- **Central fusion-ball engine** — the core, Ø 22.9 m, 57.9 GW. The power ledger is unchanged: **34.7 GW to the rings, 23.2 GW to the crystals**.
- **Copper ring, Ø 25.00 m, on the Z axis** — the innermost ring, carried on the core, **spinning a full 360° about its own axis**.
- **Brass ring, Ø 29.91 m — the structural spine. It does not spin.** It holds the machine together and carries the gold pair's polar hubs.
- **Two gold rings outside the brass — gold Y Ø 36.61 m and gold X Ø 42.86 m, on the X and Y axes.** Each **spins a full 360° about its own axis and precesses gyroscopically through a full 360° sweep**. The pair is joined by **shared polar axle hubs at the Z-pole crossings**, so the two golds spin and precess as **one locked pair**.
- **Drive cascade: the core spins the copper ring; the copper ring spins the golds.**
- **12 tuning crystals per gold ring, 24 total, through-wall mounted** — inner facet receives, outer facet emits.
- **The cage is static** — carbon-fibre lattice, Ø 49 m × 37.8 m long, mounted to the hull around the machine inside the engineering drum at the three-quarter station (bay centre 74.6% of LOA). **One central pedestal** carries the core; there are no other stands.
- There is **no single glowing drum and no external ring** in this design: the machine is the three separate rings, spinning as described, inside a static cage inside the drum.

**Mass consequence: none.** Rev 4's `rings_crystals_hubs` line (7,153.7 t) was always computed from this true geometry — torus volumes at the Rev G diameters, at the composite / copper / gold-faced-pad / crystal densities of its stated basis — and the `cage` line (2,533.0 t) from the static cage's geometry. The ledger was costed on the true machine even though the note's text never described its motion. This change corrects the specification; it moves no mass line, no station, and no power figure.

**Fit and swing clearance, checked for the true arrangement.** The precessing pair's swept envelope is a sphere: every point of a gold ring stays at its ring radius from the machine centre at every precession phase (the rings are great circles through the shared polar hubs), so the swept volume of the largest ring is the sphere of radius 21.43 m, whatever the machine's orientation in the drum. Against that envelope:

| Check | Figure | Verdict |
|---|---|---|
| Gold X swept sphere → cage (radius 24.5 m) | **3.07 m clearance at every point of the sweep** | PASS |
| Radial gaps between rings | copper→brass 2.455 m · brass→gold Y 3.350 m · gold Y→gold X 3.125 m | PASS |
| Cage → bay bore (54.8 × 58.0 m) | 2.90 m across the width · 4.50 m across the depth (record's worst cage-to-hull clearance +2.92 m) | PASS |
| Gold X axial reach (±21.43 m from centre) → bay bulkheads (bay half-length 27.75 m) | **6.32 m to either bulkhead** | PASS |
| Gold X at the cage end-ring planes (±18.9 m) | ring passes at radius 10.10 m through the end rings' open aperture (radius 24.5 m) — it crosses the plane inside the aperture, never through structure | PASS |

The machine occupies the same 51.4% of its bay as Rev 4 printed. The true, moving arrangement fits Rev 4's drum with positive clearance everywhere, through the full precession sweep.

## 2. Proportions — unchanged

The hull is Rev 4's hull, untouched: LOA 324.1 m, beam 94.5 m, depth 61.1 m, fineness 5.30, bay bore 54.8 × 58.0 m, bay centre at 74.6% of LOA. No plug is needed for any change in this variant — §5 sources its volume inside the hull of record — so no dimension of record moves.

## 3. Mass budget — the changes, line by line

Rev 4's 31-line budget stands as printed except for the lines below. The design margin follows Rev 4's own convention — 10% of the subtotal, placed at the running centre of mass (balance-neutral) — recomputed on the variant subtotal.

**Carrier fold-ins** (merge study §6.1, each an ESTIMATE on the basis stated there; the October record contains no masses, and none is dressed up as one):

| Line | Mass | Station (x_u, z_u) | What it is |
|---|---|---|---|
| F-A — lookout tower | +450 t | 14.0, +5.6 | The October tower's form — three tiers, glazed bands, domes, mast, whips — at Rev 4's dorsal fittings station, top capped at z_u 6.74 (§7) |
| F-B — stern bell housings | +300 t | −13.8, −0.15 | Three bell housings carried on the nacelle raft as the stern's face; the plasma drive beneath them is unchanged |
| F-C — droid staging deck | +120 t | 9.5, −1.05 | Staging pads, berths and charging in the drone-bay complex; the embarked robot complement grows from 4 drones to a 12-droid staging complement |
| F-D — ventral gun turret pair | +250 t | 12.0, −4.5 | October's ventral pair, a lighter non-nuclear mount; no performance figure exists for it and none is stated |
| F-E — ventral sensor fin | +60 t | 24.0, −4.5 | October's fin beneath the forward hull |
| F-F — laboratory fitout | +0 t | — | A laboratory compartment inside the existing crew-decks allowance, its volume from the cargo allowance — stated as zero rather than buried |

**Berthing expansion** (§5): troops +275 t at the troop-deck station (14.75, +2.90); life-support growth +844 t at the life-support station (25.8, −0.80).

**Cargo, repriced honestly:** the converted volume no longer carries trim cargo, so on the merge study's treatment the `cargo_trim` line falls **6,000 → 3,000 t** at its station (17.5, +1.55). The `cargo_main` line (4,000 t) is unchanged.

| | Rev 4 | Variant |
|---|---|---|
| Subtotal (before margin) | 137,905 t | 137,205 t |
| Design margin (10%, at the CoM) | 13,791 t | 13,720 t |
| **Displacement** | **151,696 t** | **150,925 t (−771 t)** |

The displacement falls, as it did in the study's Option 1 arithmetic: the trim cargo that leaves the converted volume outweighs everything the fold-ins and the expansion add.

## 4. Balance — recomputed on the variant total

Method unchanged from Rev 4: the lumped-mass budget, every line at its station, tolerances by the record's rule — **longitudinal CoM within ±2% of LOA of midships (±6.48 m), vertical within ±1.0 m of the centreline** (the thrust axis).

| | Rev 4 | Variant |
|---|---|---|
| Displacement | 151,696 t | 150,925 t |
| Longitudinal CoM offset | −0.01 m (tolerance ±6.48 m) | **−0.58 m — PASS** |
| Vertical CoM offset | −0.05 m (tolerance ±1.0 m) | **−0.22 m — PASS** |
| Trim applied | None needed | **None — the offsets pass untrimmed** |
| Thrust-line residual moment arm | 0.05 m | 0.22 m |

The shape of the result is the merged design's own logic, as the study found on Rev 5: the tower alone would lift the vertical CoM, and October's ventral fittings (F-D, F-E) more than counter it — the October ship balances its own island low, the same way Rev 4 balances its dorsal turret battery. **Trim recovery, named and held in reserve, not applied:** the remaining cargo trim line (3,000 t) swung fully aft is worth **1.57 m** of longitudinal CoM; the capacitor split moves the CoM **0.64 m per percent** of the 69,480 t bank shifted between its fore and aft stations. Neither is needed.

## 5. Life support — 3,030 souls, and where the berths come from

**The expansion, derived from the record's own bases** (merge-study §5 method, Rev 4's figures): berthing at 8.0 m³ per troop plus mess and staging at 4.0 m³ per troop — **12.0 m³ per added troop**; troop mass **275 kg per troop** (12.0 m³ of fitout at the troop decks' 15 kg/m³, plus 95 kg per troop with kit); life support at **844 kg per soul**, Rev 4's own line divided out (1,713,815 kg / 2,030 souls).

**Volume source: the cargo allowance, first and only.** Rev 4's volume budget carries 20,000 m³ of cargo. This variant converts **12,000 m³** of it to troop berthing and mess/staging, fitting **+1,000 troops — 3,000 embarked, 3,030 souls** with the ship's company of 30. Cargo volume remaining: 8,000 m³. No hull growth is required, and none is taken. Stated plainly, so the headroom is Brian's to use: the remaining 8,000 m³ of cargo volume would carry ≈ 660 further berths on the same bases if Brian orders the allowance fully converted; beyond that, berthing growth needs hull volume — a plug, priced the way the Rev 6 work priced it — and that is a new ruling, not this variant.

| Item | Rev 4 (2,030 souls) | Variant (3,030 souls) |
|---|---|---|
| Troop berthing volume | 16,000 m³ | **24,000 m³** |
| Troop mess / staging volume | 8,000 m³ | **12,000 m³** |
| Cargo volume | 20,000 m³ | **8,000 m³** |
| Scrubber units required | 508 (1 per 4 souls, Rev 4's basis) | **758** |
| Scrubber units fitted | 528 (12 banks × 44) — capacity 2,112 souls | **792 (18 banks × 44) — capacity 3,168 souls** |
| Water, minimum demand | 404.5 m³ | **554.5 m³** (makeup 327.2 + reserve 127.3 + technical 100.0) |
| Water tankage fitted | 1,582 m³ (12 tanks × 131.8 m³) | **2,372 m³ (18 tanks × 131.8 m³)** — fitted growth follows the fitted rate, preserving Rev 4's margin over the minimum |
| O2 reserve | 23.9 t | **35.6 t** |
| Life-support mass | 1,713.8 t | **2,558.1 t** (line of record + the +844 t growth line) |

Both closures are fitted, not marginal: 792 scrubber units against 758 required; 2,372 m³ of water against a 554.5 m³ minimum. The droids of F-C add no life-support load — robots breathe nothing.

## 6. Flight bay — the carrier arrangement

The flight bay itself is Rev 4's: 89.5 × 65.6 × 15.1 m clear (88,655 m³ fitted), 12 dropships (8 standard + 4 heavy), doors port and starboard. The carrier look is worked into it as the study developed it: the side doors are treated as the October gallery openings, and the droid staging deck (F-C) is fitted inside the hangar and drone-bay complex — pads, berths, charging — with the ventral drone bay retained.

**Lift consequence, stated not hidden:** the bay still lifts **1,000 troops per wave**, so 3,000 troops now move in **three waves**, not two. More dropships would be a further ruling, not assumed here.

## 7. Radiator verdict — Rev 4's shortfall stands; the tower clears Rev 4's arrangement

Rev 4's radiator position is unchanged by this variant, and it is stated as plainly here as Rev 4 stated it: the core's waste heat is 5.79 GW; the requirement at emissivity 0.90 is 277,008 m² at 800 K / 113,463 m² at 1000 K / 54,718 m² at 1200 K. Fitted: **4,863 m²** (10 drum panels + 4 deployable wings), rejecting 0.25 GW at 1000 K. **Verdict: SHORTFALL — Rev 4's open design item of record, carried into this variant unclosed.** This variant does not import the deployable full-fit arrays that closed the same gap on Rev 5; Brian returned to Rev 4, and Rev 4's fit is what this ship carries. Closing it remains a later design-stage item, exactly as Rev 4 left it.

**The tower cap, verified against Rev 4's own radiator arrangement** (the merge study set the cap by Rev 5's deployable panel planes; Rev 4 has no such planes, so the check is re-run here on Rev 4's geometry): Rev 4's drum panels sit on the drum surface at x_u −5.5 to −11.5; its four deployable wings deploy **laterally** at the amidships station (centred x_u 3.0, at z_u ±1.90) — nothing in Rev 4's fit deploys in a dorsal plane, and no fitted element comes within 50 m of the tower's station at x_u 14.0. The cap is therefore not a radiator clearance on Rev 4 — it is held anyway, for two stated reasons: it is the merged design's cap of record from the study, and it keeps the tower at the height of the tallest dorsal fitting Rev 4 already carries — the sensor dome group, whose tip stands at z_u ≈ 6.74 (42.5 m), with the turret tops below it at ≈ 6.2 units. **Tower top: z_u 6.74, capped.** If the full-fit arrays are ever imported to this hull, their planes at z ±7.00 units would clear the capped tower by 1.64 m — the cap already satisfies the stricter ship's limit.

## 8. Propulsion — two ledgers, kept separate; delta-v priced

The split is Rev 4's stated rule, unchanged:

- **The EVENT HORIZON ring engine shapes the warp bubble only. It contributes NO thrust and is credited with NO delta-v.** The core's 57.9 GW is booked to the machine — 34.7 GW to the rings, 23.2 GW to the crystals — with ship systems on the same power ledger (see the standing open in §10).
- **All movement in normal space is on the stern plasma drive** — nacelle raft, ventral pack, and aperture assembly — and all thrust and delta-v bookkeeping belongs to this ledger alone. No thrust rating for the plasma drive is of record, so none is stated.

**Delta-v, priced as the Rev 6 audit taught:** the propellant of record is unchanged at **12,000 t** (6,000 t forward + 6,000 t aft). Delta-v is exhaust velocity × ln(all-up mass / dry mass), so on the same propellant and the same drive:

| | Rev 4 | Variant |
|---|---|---|
| All-up mass | 151,696 t | 150,925 t |
| Dry mass | 139,696 t | 138,925 t |
| ln(mass ratio) | 0.08241 | 0.08285 |
| Delta-v relative to Rev 4 | 1.0000 | **1.0053 (+0.53%)** |
| Acceleration at equal thrust | 1.0000 | **+0.51%** |

Because the variant's displacement *falls* by 771 t, delta-v rises slightly against Rev 4 rather than falling. **No parity buy-back is required, and none is priced.** (The Rev 6 growth lost 3.7% of delta-v unpriced; this variant's mass change is priced here, in the open, either way it fell.)

## 9. Layout of record — the variant

Front to back:

- **Bow (unchanged):** TF-002 tuning-fork assemblies × 2 and the stardust scoop funnels × 2 — the bow carries these only. The prow wears October's armoured cap face and the ship's name in lettering as surface treatment (artwork-level, no mass, no function). Beneath the forward hull, October's **ventral sensor fin** (F-E).
- **Forward amidships:** bridge at the forward end of the amidships mass; crew decks; life support grown in place for 3,030 souls; a **laboratory compartment** inside the crew-decks fitout (F-F).
- **The island (F-A):** on the dorsal amidships station, **October's lookout** — a three-tier command tower with glazed bands, radar domes, a sensor mast and antenna whips — its top capped at z_u 6.74 (§7). This is the variant's signature: the carrier island on Rev 4's engineered hull.
- **Amidships:** troop decks grown to 3,000 (berthing above the hangar, staging at cargo level); the flight bay with its gallery-worked doors and the **droid staging deck** inside the hangar / drone-bay complex (F-C); **two medical bays** (Brian's explicit order for this ship, unchanged); the armory with troop staging, the nuclear magazine below it; cargo main and the reduced cargo trim; the dorsal nuclear turret battery, railgun, VLS and point defence as Rev 4; October's **ventral gun turret pair** beneath the hull (F-D).
- **Three-quarter point:** the engineering bay — machine centre at **74.6% of LOA**, the engine of record as specified in §1, the static cage around it inside the drum, the capacitor bank split 68% fore / 32% aft around it as Rev 4 balanced her.
- **Extreme rear:** the plasma drive — nacelle raft, ventral pack, aperture — wearing **three bell housings** on the raft as the stern's face (F-B). The bells are a face, not a drive: all thrust remains the plasma drive's.
- **Scoop line (unchanged):** funnels → feed lines aft to engineering; tritium blanket forward of the separator, deuterium skimmed downstream of the blanket only.

## 10. What changed from Rev 4 of record — and what did not

**Changed (Brian's three orders, and their direct consequences):**

1. **The bay specification.** Rev 4's diameter-and-count listing, with its "spinning cage" inventory label, is replaced by the engine of record stated in full (§1): copper spinning on Z, brass the non-spinning spine, the two golds spinning and precessing as one hub-locked pair, the core → copper → golds cascade, 24 through-wall crystals, the static cage, the single pedestal. No mass, station or power figure moves with it — the ledger was always costed on this geometry.
2. **The carrier face.** Fold-ins F-A to F-F (+1,180 t in total): the capped lookout tower, the stern bell housings, the droid staging deck (robots 4 → 12), the ventral turret pair, the sensor fin, the laboratory at no new mass line.
3. **Berthing.** +1,000 troops (3,000 embarked, 3,030 souls), sourced from 12,000 m³ of the cargo allowance; life support grown to close at 3,030 souls (18 scrubber banks, 18 tanks); cargo trim repriced 6,000 → 3,000 t; lift consequence three waves.
4. **Consequent numbers.** Displacement 151,696 → 150,925 t; CoM offsets −0.01 / −0.05 m → −0.58 / −0.22 m (both PASS, untrimmed); delta-v 1.0053 × Rev 4, priced in §8; design margin recomputed on the new subtotal.

**Not changed:**

- The hull entire — dimensions, proportions, stations, bay bore and bay station.
- The engine hardware and its ledger: Rev G ring diameters, 24 crystals, cage geometry, core Ø 22.9 m, 57.9 GW → 34.7 / 23.2 GW, the 1.737 TJ capacitor bank and its 68 / 32 split.
- The propulsion split, the weapons fit of record, the two medical bays, the flight bay and its 12 dropships, the blanket and scoop-line arrangement.
- Rev 4's radiator fit — and its shortfall (§7).

**The two standing opens, carried over and named** (inherited from every revision, not created by this variant):

1. **Ship-systems power has never been budgeted.** The sizing record's sentence says the core feeds the rings, the crystals "and ship systems" — but 34.7 + 23.2 = 57.9 GW, the whole output, so the ship-systems phrase is backed by zero gigawatts. No load figure for life support, lighting, the flight bay or droid charging exists in any revision. This variant grows the unbudgeted load (3,030 souls against 2,030; charging for 12 droids against 4 drones) and prices none of it, because there is no budget to price it against. Closing it is Brian's ruling: commission a ship-systems power budget and a stated source, or rule a draw on the ledger.
2. **Ship-scale gyroscopic coupling has never been computed.** EH-6's identity and worked numbers are the bench pair's; no ship-scale gyroscopic moment is of record in any revision. **Change 1 makes this open concrete:** the bay now formally holds the true precessing pair — two gold rings sweeping gyroscopically as one locked pair inside a static cage — so the reaction of that motion on the drum mount and the ship's attitude is a defined, computable question, still uncomputed. Closing it is Brian's ruling: commission the ship-scale computation, or carry the gap as every revision so far has carried it.

## 11. Honest labels

- This is **design-stage sizing**, the same standing as Rev 4 — not classification-grade engineering. It is a **working draft**: Rev 4 as printed remains the design of record until Brian accepts this variant, and every fold-in line in §3 is listed so Brian can strike any one of them.
- **Of record:** Rev 4 entire, as carried forward; the engine geometry, kinematics and ledger of §1; the merge study's fold-in stations and expansion bases. **Estimate:** every mass, as in Rev 4's own budget, and all October-derived masses (the October record contains no masses at all). **Artwork only:** the prow lettering and cap face — surface treatment, no mass, no function.
- The balance is a lumped-mass model on stated stations — the same standing as Rev 4's — with its control case reproduced exactly before the variant was run (headline figures, above).
- The swept-envelope fit check of §1 is a geometry check on the record's own diameters and the bay of record; it is not a structural or dynamic analysis, and §10 names the dynamic computation that remains open.
- **Stated as none, because none exists:** plasma thrust rating, turret yield or performance (dorsal or ventral), ship-systems power draw. No monetary figure appears anywhere in this note.
- This note moves no physics verdict and no engine number. It puts Brian's engine, Brian's carrier face and a larger embarked force onto the ship Brian chose — Rev 4 — and prices what that does to her.

*Package: this note (MD + PDF). No model, no renders — a variant model is a separate commission. Rev 4, Rev 5, Rev 6 and the October original are preserved untouched. Nothing posted.*

----- END VERBATIM DOCUMENT -----

### Deep_Space_Event_Horizon_Rev4_carrier_variant_ADDENDUM.md

Source of record: `/home/hatch/workspace/your_files/Deep_Space_Event_Horizon_Rev4_carrier_variant_ADDENDUM.md`

----- BEGIN VERBATIM DOCUMENT -----

# DEEP SPACE EVENT HORIZON — REV 4 CARRIER VARIANT: ADDENDUM

**Addendum to:** `Deep_Space_Event_Horizon_Rev4_carrier_variant_design_note.md` (working draft, 2026-11-27)
**Date:** 2026-11-27 · **Status:** WORKING DRAFT — this addendum stands alongside the variant note and alters nothing in it, in the Rev 4 note, or in any other design file. **Rev 4 as printed remains the design of record until Brian accepts the variant with this addendum.**
**Sources of record:** the variant note and its computation (`rev4_carrier_variant_compute.py`, `REV4_CARRIER_VARIANT.json`); `Deep_Space_Event_Horizon_Rev4_design_note.md` and `REV4_SIZING.json` for the base fit. The computation for this addendum is preserved at `~/workspace/ship_merge/rev4_variant_addendum_compute.py`, results at `~/workspace/ship_merge/REV4_VARIANT_ADDENDUM.json`.

**Brian's three orders, as given on 2026-11-27:**

> 1. "Instead of these beds being a double bed, let's make them bunk beds so we can make it like a military ship."
> 2. "Where's my medical bays? Where's my robot bays? Where's my armory? Where's my science bay? Where's my recreation bay? Where's my chow?"
> 3. "Why don't we put the ships on top of the actual carrier and let people jump into the ships and have a runway on top of the carrier?"

**Control gate, run before anything was changed:** the variant's printed totals reproduce from its own build exactly — displacement **150,925 t**, longitudinal offset **−0.58 m**, vertical offset **−0.22 m**, **3,030 souls**. Every figure below is computed from that reproduced state.

## Headline figures — the variant as amended by §1 and §2

| Quantity | Variant (as delivered) | Variant + this addendum |
|---|---|---|
| Displacement | 150,925 t | **151,095 t** (+170 t) |
| Troops embarked | 3,000 | **3,138** (bunks, governed by life support — §1) |
| Souls carried | 3,030 | **3,168** |
| Longitudinal CoM offset | −0.58 m (tolerance ±6.48 m) | **−0.48 m — PASS, untrimmed** |
| Vertical CoM offset | −0.22 m (tolerance ±1.0 m) | **−0.22 m — PASS, untrimmed** |
| Delta-v (plasma ledger) | 1.0053 × Rev 4 | **1.0041 × Rev 4** — priced in the open (§3) |
| Radiator fit | 4,863 m² fitted — shortfall stands | Unchanged — **shortfall stands** |

## 1. Bunk beds — military style

**The change.** The variant's added berthing was drawn as double beds. Brian orders stacked military bunks. The recompute holds the record's bases — troop mass **275 kg per troop**, life support **844 kg per soul**, mess and staging **4.0 m³ per troop** — and changes only the berthing volume, on a stated estimate: **two-high stacked bunks put two troops in one berthing slot's volume, so berthing falls from 8.0 m³ to 4.0 m³ per troop** (ESTIMATE — the stacking factor is the assumption, printed so it can be challenged). Mess and staging cannot stack and stay at 4.0 m³. An added troop therefore takes **8.0 m³, not 12.0 m³**. The 275 kg per-troop mass of record is held, not reduced: a bunk fitout is denser per cubic metre than the doubles fitout, and the per-troop mass does not fall just because the volume does.

**What the same converted volume carries.** The variant converted **12,000 m³** of cargo volume. As doubles that fitted 1,000 troops. As bunks it fits **1,500 berths — 3,500 troops, 3,530 souls** by volume.

**Life support does not close at that count — and the fit governs.** Against the life support *as fitted in the variant*:

| Item | Required at 3,530 souls | Fitted (variant) | Closes? |
|---|---|---|---|
| Scrubber units | 883 | 792 (18 banks) — capacity 3,168 souls | **NO — short by 362 souls** |
| Water tankage | 629.5 m³ minimum | 2,372 m³ | Yes, with margin |
| O2 reserve | 41.5 t | 35.6 t (sized at 3,030 souls) | **NO** |

**The binding limit is the scrubber fit: 3,168 souls.** The addendum therefore embarks to the limit, not to the volume: **3,138 troops, 3,168 souls** — 1,138 of the 1,500 new bunk slots filled, **362 slots standing empty** until life support grows. At the governed count the closures are: scrubbers **792 required against 792 fitted — exact, with no margin**, which is precisely why this is the limit; water 575.2 m³ minimum against 2,372 m³ fitted; O2 reserve 37.3 t required, carried at the same per-soul rate in the growth line.

**Priced unlock (option, not adopted):** growing life support to the full bunk count — 21 scrubber banks (924 units, capacity 3,696 souls), 21 tanks (2,768 m³), O2 reserve 41.5 t, life-support mass 2,980.2 t — embarks all **3,500 troops / 3,530 souls** at a displacement of **151,541 t**, CoM **−0.23 / −0.22 m — PASS**, delta-v **1.0011 × Rev 4**. Brian's to order.

*Scope note:* the bunk conversion is applied to the variant's added decks, as ordered. Re-fitting Rev 4's original troop decks to bunks as well would free a further ≈ 8,000 m³ of berthing volume; that is a further ruling, not priced here.

## 2. The named spaces — audit, line by line

Brian's question, answered space by space against the variant ledger. Two spaces existed only inside general allowances; both are given their own lines below, fitted from the record's bases and taken from those allowances — **the hull does not grow, and both lines are mass-neutral reallocations at their parent stations, so neither moves the balance.**

| Space | Status | Volume | Mass | Station (x_u, z_u) |
|---|---|---|---|---|
| **Medical bays × 2** | **PRESENT** — own line of record | 1,200 m³ (600 per bay) | 350 t | 15.25, +0.50 |
| **Robot bay** | **PRESENT** — own lines of record | Inside the hangar / drone-bay complex (88,655 m³ clear) | 420 t (drone bay 300 t + F-C staging deck 120 t) | 9.5, −1.05 |
| **Armory** | **PRESENT** — own line of record | 1,500 m³ | 2,500 t | 5.5, −0.30 |
| **Science bay (laboratory)** | **FITTED — new own line** | 600 m³ | 175 t | 24.5, +1.50 |
| **Recreation bay** | **FITTED — new own line** | 3,138 m³ | 47.1 t | 14.75, +2.90 |
| **Chow hall (troop mess)** | **FITTED — new own line** | 6,276 m³ | 94.1 t | 14.75, +2.90 |

**Medical bays.** Already Brian's explicit order for this ship and already a line of record in Rev 4, carried through the variant untouched: two bays, equipment-dense fitout, 1,200 m³, 350 t, amidships. Nothing to add — they were never missing from the ledger, only from the drawing.

**Robot bay.** The base ship's ventral drone bay (300 t, 4 drones) plus the variant's F-C droid staging deck (+120 t, same station) make **420 t at one station, 12 droids**. The variant's text already fits F-C with **staging pads, berths and charging** inside the drone-bay and hangar complex — so as fitted it reads as a robot *bay*, not a bare staging deck: the droids berth and charge there. Its volume is carried inside the hangar complex's clear volume rather than as a separate volumed compartment, which is stated here so the arrangement is on the sheet, not buried.

**Armory.** A line of record: 2,500 t, 1,500 m³, **by the troop staging** at cargo level as the specification requires, with the nuclear magazine (1,800 t) below it at z_u −1.8. The staging share of the troop volume (below) sits with it. Present as ordered.

**Science bay — new line.** In the variant the laboratory (F-F) existed only as a compartment inside the crew-decks allowance at +0 t, with no volume, mass or station of its own. It is now a line: **600 m³** (one medical bay's volume, of record), **175 t** at the medical fitout density of record (350 t / 1,200 m³), placed at the crew-decks station in the forward amidships fitout where the variant's layout puts it. The mass is reallocated from the crew-decks line (700 t → 525 t) at the same station; the volume is drawn from the remaining cargo volume allowance (8,000 m³ → 7,400 m³), exactly as F-F stated. Mass-neutral; balance-neutral.

**Recreation bay — new line.** Recreation existed only as words inside two allowances — the ship's company's recreation inside crew habitation, and the troops' inside the combined mess-and-staging volume. The troop share is now split out on a stated estimate: of the 4.0 m³ per troop of mess-and-staging volume, **1.0 m³ is recreation** (the split of the combined figure is an ESTIMATE, printed so it can be challenged). At 3,138 troops: **3,138 m³, 47.1 t** at the troop fitout rate (15 kg/m³), reallocated from the troop-decks line at its station. The ship's company's recreation remains in crew habitation, as before.

**Chow hall — new line.** The troop mess likewise lived inside the combined mess-and-staging volume. On the same stated split, **2.0 m³ per troop is the chow hall** and the remaining **1.0 m³ per troop is assault staging** by the armory (3,138 m³, 47.1 t, carried in the same troop-decks lump). Chow hall: **6,276 m³, 94.1 t**, reallocated from the troop-decks line at its station — it seats the embarked force in shifts at cargo level, one deck from the hangar, where the staging has always been. The ship's company's mess remains the wardroom share of crew habitation.

**Nothing on Brian's list could not be fitted.** Every named space is now either a line of record or a new line above, inside the existing hull and allowances.

## 3. Updated totals, and the remaining options priced

**Adopted in this addendum** (bunks at the life-support limit; the §2 lines, which are neutral): the only mass changes against the variant are +138 troops and +138 souls of life support over the variant's expansion.

| | Rev 4 | Variant | Variant + addendum |
|---|---|---|---|
| Displacement | 151,696 t | 150,925 t | **151,095 t** |
| Longitudinal CoM offset (tolerance ±6.48 m) | −0.01 m | −0.58 m | **−0.48 m — PASS** |
| Vertical CoM offset (tolerance ±1.0 m) | −0.05 m | −0.22 m | **−0.22 m — PASS** |
| Delta-v vs Rev 4 (propellant of record, 12,000 t) | 1.0000 | 1.0053 | **1.0041 (+0.41%)** |
| Souls | 2,030 | 3,030 | **3,168** |

No trim is applied; the variant's named trim tools remain in reserve, unchanged. Delta-v *falls* slightly against the variant (the added 170 t) and stays above Rev 4 — the change is priced here, in the open, as the audit's lesson requires.

**Full cargo conversion, repriced on bunks (option, not adopted):** converting the remaining 8,000 m³ as well — 20,000 m³ at 8.0 m³ per troop — carries **4,500 troops / 4,530 souls** by volume. Life support must grow to 26 banks (1,144 units, capacity 4,576 souls; life-support mass 3,824.4 t; O2 reserve 53.3 t), and the trim cargo line leaves entirely, its volume converted. Priced whole: displacement **149,472 t**, CoM **−0.65 / −0.43 m — PASS**, delta-v **1.0155 × Rev 4**. The ship gets lighter as she fills, because the trim cargo she gives up outweighs the troops and life support she takes on — the same arithmetic as the variant, carried further. Brian's to order.

## 4. The top-deck runway — ruled option, priced, NOT adopted

Brian's idea replaces the enclosed carrier arrangement with the flight deck **on top of the ship**: the dropships parked on the dorsal deck, a runway strip up top, crews boarding their ships in the open. It is priced here as an option on the amended variant. **It is not in the totals of §3.**

**The masses, from the record.** The 12 dropships are of record in the flight-bay fit: 8 standard at 90 t and 4 heavy at 160 t — **1,360 t of craft**, today carried inside the hangar group at z_u −1.5. On deck they sit on the hull top (deck level +30.55 m), their mass centre at **+34.65 m (z_u +5.50)**. Deck fittings — parking apron of 4,536 m² (craft footprints × 1.5 handling), strengthening, securing and the runway strip at 25 kg/m² (ESTIMATE, a stated basis between the record's 8 kg/m² panel rate and its 120 kg/m² shell rate) — **113.4 t** at deck level. The craft stay above their hangar (x_u 16.0), so the longitudinal balance barely moves.

**The vertical centre of mass — the watch item, computed honestly.** Moving 1,360 t from z_u −1.5 to z_u +5.50 is the largest single upward move ever priced on this hull. It lifts the vertical CoM from −0.22 m to **+0.24 m** — **inside the ±1.0 m tolerance, with 0.76 m to spare. No trim is required.** The move is survivable because the craft are under 1% of the displacement and the ship's low masses — the ventral pack, the magazine, the tank farm — are untouched. Full option figures: displacement **151,220 t**, CoM **−0.45 / +0.24 m — PASS untrimmed**, delta-v **1.0033 × Rev 4**.

**Clearances.** The capped lookout tower (top +42.48 m) remains the tallest thing on the ship: a parked heavy dropship tops out at +39.55 m, a standard at +38.05 m — the tower clears them, and they clear the tower's cap. Rev 4's radiators do not interact: the drum panels sit aft of the parking (x_u −5.5 to −11.5) and the wings deploy **laterally** at z_u ±1.90, far below deck level. Even if the full-fit dorsal planes were one day imported at z ±7.00 units (+44.1 m), the parked craft tops would stand 4.6 m below that plane.

**The one real conflict — the dorsal battery.** The nuclear turret battery (x_u 15.4, tops at z_u ≈ 6.2) and the dorsal fittings group (x_u 14.0) stand **in the middle of the parking ground**, directly above the hangar. A centreline runway through their station cannot be drawn: parked craft would foul the turrets' arcs, and the turrets would foul the runway. The option therefore fits only with the runway **offset to a flank**, parking split fore and aft of the island and battery group. A centreline runway over the battery station does **not** fit as drawn, short of relocating the battery — which is not priced here.

**What happens below.** With the craft up top, their required clear volume — **54,648 m³** of the hangar's 88,655 m³ — stands freed. The hangar itself is retained in this pricing (maintenance, the gallery doors, and the robot bay's complex all live there), and no mass saving for striking its fitout is taken — the option is priced conservatively, craft and fittings only. What Brian does with 54,648 m³ of freed volume amidships is a further ruling; it is more than four times the volume the bunk conversion used.

**Verdict: FITS WITH CONDITIONS — no trim required.** The vertical centre of mass passes at +0.24 m against the ±1.0 m tolerance. The conditions are arrangement, not balance: the runway runs offset to a flank, not over the battery; parking splits around the island; and the craft live in the open, outside the hangar's protection, with boarding and servicing on deck — operational facts, stated, not priced. Adopting the option is Brian's ruling; until then the amended variant keeps her craft in the hangar, as the variant drew her.

## 5. What changed — and what did not

**Changed by this addendum:** the added berthing is bunks, not doubles (§1); the embarked force is set by the life-support fit at **3,138 troops / 3,168 souls**, with the full-bunk unlock priced; the science bay, recreation bay and chow hall are lines of their own (§2), fitted inside the existing allowances at no new mass; the updated totals stand at **151,095 t, −0.48 / −0.22 m, delta-v 1.0041 × Rev 4** (§3); the top-deck runway is ruled and priced as an option (§4), not adopted.

**Not changed:** the hull, the engine of record in the bay and its ledger, the carrier fold-ins F-A to F-F, the two medical bays, the armory and magazine, the robot bay's fit, the flight bay and its craft, the radiator fit — and its shortfall, which remains Rev 4's open item of record. The two standing opens of the variant note (ship-systems power never budgeted; ship-scale gyroscopic coupling never computed) carry over untouched; the added souls and the 362 empty bunks change neither.

## 6. Honest labels

- This is **design-stage sizing**, a working draft alongside a working draft: Rev 4 as printed remains the design of record until Brian accepts the variant with this addendum.
- **Of record:** every base figure — the variant's totals (reproduced at the control gate), the berthing and life-support bases, the craft masses, the named lines of §2 marked PRESENT. **Estimate:** the bunk stacking factor (two-high), the mess-and-staging split (2.0 chow / 1.0 recreation / 1.0 staging), the laboratory's fitout density taken from the medical line, and the deck-fittings rate of §4 — each printed with its basis so any one can be challenged and re-run.
- The balance is the same lumped-mass model as Rev 4 and the variant, on the same stations. The §4 verdict is a balance and clearance verdict; it is not a structural analysis of the deck under parked craft, and it prices no relocation of the dorsal battery.
- **Stated as none, because none exists:** any performance figure for the deck arrangement, any mass saving for the retained hangar. No monetary figure appears anywhere in this addendum.

*Package: this addendum (MD + PDF), standing alongside the variant note. Nothing in the variant note, the Rev 4 note, or any Rev 5 / Rev 6 file has been altered. Nothing posted.*

----- END VERBATIM DOCUMENT -----

### Deep_Space_Event_Horizon_Rev4_carrier_variant_RUNWAY_ADOPTION.md

Source of record: `/home/hatch/workspace/your_files/Deep_Space_Event_Horizon_Rev4_carrier_variant_RUNWAY_ADOPTION.md`

----- BEGIN VERBATIM DOCUMENT -----

# EVENT HORIZON GALACTIC CARRIER — REV 4 CARRIER VARIANT: TOP-DECK RUNWAY ADOPTION NOTE

**Adoption note to:** `Deep_Space_Event_Horizon_Rev4_carrier_variant_design_note.md` and its addendum, `Deep_Space_Event_Horizon_Rev4_carrier_variant_ADDENDUM.md` (§4, where the runway was priced as a ruled option, not adopted).
**Date:** 2026-11-27 · **Status:** WORKING DRAFT — this note stands alongside the variant note and the addendum and alters nothing in them, in the Rev 4 note, or in any Rev 5 / Rev 6 file. **Rev 4 as printed remains the design of record until Brian accepts the variant package.**
**Sources of record:** the addendum and its computation (`~/workspace/ship_merge/rev4_variant_addendum_compute.py`, results `REV4_VARIANT_ADDENDUM.json`), scenario D; and the elevator computation at `~/workspace/ship_merge/rev4_runway_elevator_compute.py` (results `REV4_RUNWAY_ELEVATOR.json`), scenario F.

**Brian's ruling, 2026-11-27.** The order, as given:

> "Why don't we put the ships on top of the actual carrier and let people jump into the ships and have a runway on top of the carrier?"

The addendum priced that idea as an option and returned the verdict *fits with conditions*. Brian's ruling on the priced option: **"Yeah, go ahead and do that."** The option is therefore **ADOPTED** into the carrier variant's design line, on the conditions the addendum priced. In the same ruling Brian added the deck elevator (§3):

> "Make an elevator from the mechanic bay next to the engineering bay to the top of the runway."

This note records the adoption and fixes the resulting figures — runway and elevator together — as the variant's current figures.

**Control gates, run before this note was written:** the addendum's computation reproduces both of its states exactly — the amended variant (displacement **151,095 t**, CoM **−0.48 / −0.22 m**, **3,168 souls**) and the top-deck option (displacement **151,220 t**, CoM **−0.45 / +0.24 m**). The elevator computation then re-gated all three prior states — variant, amended variant, and adopted runway — exactly, before adding the lift. Every figure below is taken from those reproduced computations.

## 1. Adopted — the variant's new current figures

Adopting the option moves the 12 dropships from the hangar to the deck and adds the deck fittings; the elevator (§3) is the only further mass. The craft were already carried in the hangar group, so their move is mass-neutral in itself; the new mass is the fittings, **113.4 t**, and the lift, **253.1 t**, each carried at the 10 per cent margin of record.

| Quantity | Amended variant (addendum) | Runway adopted | Runway + elevator — **current** |
|---|---|---|---|
| Displacement | 151,095 t | 151,220 t | **151,498 t** |
| Longitudinal CoM offset (tolerance ±6.48 m) | −0.48 m | −0.45 m | **−0.44 m — PASS, untrimmed** |
| Vertical CoM offset (tolerance ±1.0 m) | −0.22 m | +0.24 m | **+0.29 m — PASS, untrimmed** (0.71 m to spare) |
| Delta-v (plasma ledger, propellant of record) | 1.0041 × Rev 4 | 1.0033 × Rev 4 | **1.0014 × Rev 4** — priced in the open |
| Troops embarked | 3,138 | 3,138 | 3,138 — unchanged |
| Souls carried | 3,168 | 3,168 | **3,168 — unchanged** |

No trim is applied or required. The delta-v cost of the whole adoption is small and stated here rather than buried: the fittings and the lift bring the variant from 1.0041 to 1.0014 of Rev 4's delta-v — still above Rev 4 herself.

## 2. The arrangement, as ruled

- **The runway runs offset to a flank.** The centreline of the dorsal deck is not available: the nuclear turret battery (x_u 15.4) and the dorsal fittings group (x_u 14.0) stand in the middle of the parking ground, directly above the hangar, and they keep their stations. A centreline runway through their station does not fit, and the battery is not relocated — that was the addendum's one real conflict, and it is an arrangement condition, not a balance failure.
- **Parking is split fore and aft of the island** and the battery group, clear of the turrets' arcs.
- **All 12 dropships live on deck:** 8 standard at 90 t and 4 heavy at 160 t — **1,360 t of craft**, moved from the hangar station (z_u −1.5) to the hull top. Deck level is +30.55 m; the craft mass centre sits at +34.65 m (**z_u +5.50**). Deck fittings — a 4,536 m² parking apron with strengthening, securing and the runway strip, at the addendum's stated estimate of 25 kg/m² — are **113.4 t** at deck level.
- **Crews board on deck**, and servicing is done on deck, in the open — that is the arrangement Brian ordered: people walk out and get into their ships on top of the carrier.
- **Clearances hold.** The capped lookout tower (top +42.48 m) remains the tallest thing on the ship: a parked heavy dropship tops out at +39.55 m and a standard at +38.05 m. Rev 4's radiators do not interact with the deck: the drum panels sit aft of the parking (x_u −5.5 to −11.5) and the wings deploy laterally at z_u ±1.90, far below deck level.

## 3. The deck elevator — Brian's addition, adopted with the runway

**What it is.** A deck lift running from the hangar — the mechanic bay — up to the top deck at the runway, sized to carry a **heavy dropship (160 t)** between the maintenance bay below and the deck above, so a craft under maintenance can be raised straight to its parking. It stands at **x_u +10.2**, inside the hangar's fitted length (x_u 8.9 to 23.1) at its **aft end — the fitted station nearest the engineering drum** — and rises through the aft parking group at the runway's flank offset, serving the aft parking directly.

**Sizing.** The platform is **34 × 14 m** — the heavy dropship's envelope of record (30 × 12 m) with 2 m of handling margin each way — **476 m²**. The travel is **40.0 m**, from hangar level (z_u −1.5) to deck level (+30.55 m, z_u +4.85).

**Masses, on stated bases from the record:**

| Element | Basis | Mass |
|---|---|---|
| Platform | 476 m² at the record's shell rate, 120 kg/m² — primary structure, it carries 160 t | **57.1 t** |
| Shaft trunk | Wall area 3,840 m² (perimeter × 40.0 m travel) at the addendum's stated deck-structure estimate, 25 kg/m² | **96.0 t** |
| Hoist machinery | At the shaft head, machine room at deck level — ESTIMATE at the scale of the record's own machinery lumps (aperture drive misc, 100 t) | **100.0 t** |
| **Lift total** | | **253.1 t** |

**Interference, checked and stated:**

- **The drum and the cage: clear.** The shaft's aft wall stands at x_u +7.50; the drum's forward face is at x_u +1.10 — **40.3 m clear** of the drum, and of the cage inside it. The lift does not touch the engine bay.
- **The radiator wings: clear.** The drum panels (x_u −5.5 to −11.5) and the laterally deploying wings (z_u ±1.90) sit at the drum station, some 13 units aft of the shaft, and the shaft is inside the hull in any case. Deployment is unaffected.
- **The stern bell housings: clear.** The plasma nacelles stand at x_u −13.8, some 24 units aft of the shaft. No interaction.
- **What the shaft pierces.** It pierces the dorsal deck and the apron — its opening, fitted with the platform, which is the point of it — and the intermediate decks at its station. It stands in the aft end of the hangar and drone-bay complex, occupying **19,042 m³** of the volume the adoption freed (§4); the robot bay's berths and charging at that corner move forward inside the same complex, whose fitted clear volume (88,655 m³ against 54,648 m³ required of record) carries the change. It does **not** pierce the armory or the nuclear magazine (station x_u 5.5, aft of the shaft's aft wall, clear by station), the capacitor banks, or the propellant tanks.

**Effect on the totals.** The lift's 253.1 t, most of it high in the ship, moves the vertical centre of mass from +0.24 m to **+0.29 m** — inside the ±1.0 m tolerance with 0.71 m to spare, no trim required. The final figures stand in §1: **151,498 t, CoM −0.44 / +0.29 m, delta-v 1.0014 × Rev 4.**

## 4. What happens below

- **The hangar is retained.** Maintenance, the gallery doors, and the robot bay's complex all stay there; apart from the elevator's corner (§3), the robot bay is untouched by the move.
- **35,606 m³ stands freed.** The adoption freed 54,648 m³ of the hangar's 88,655 m³ clear volume — the craft's required clear volume, now that the craft live on deck. The elevator's shaft takes 19,042 m³ of that; **35,606 m³ remains freed**. No fitout saving is taken for any of it: the adoption is priced conservatively, exactly as the addendum priced the option. What the remaining freed volume becomes is a further ruling for Brian.
- **The craft live in the open on deck**, outside the hangar's protection. That is an operational fact of the adopted arrangement, stated here; it is not priced, and no protection substitute is fitted. The elevator is the link between the two worlds: maintenance below, parking above.

## 5. What does not change

The hull (324.1 m, fineness 5.30) and its stations; the engine of record in the bay and its ledger, unchanged; the carrier fold-ins; the bunk berthing and the embarked force of **3,138 troops**; the six named spaces as fitted in the addendum — the two medical bays, the robot bay, the armory and its magazine, the science bay, the recreation bay and the chow hall; life support as fitted for **3,168 souls**; and the radiator fit — **including its shortfall, which remains Rev 4's open item of record**. The two standing opens of the variant package (ship-systems power never budgeted; ship-scale gyroscopic coupling never computed) carry over untouched.

## 6. Honest labels

- This is **design-stage sizing** in the same lumped-mass model as Rev 4, the variant and the addendum, on the same stations. The adoption carries the addendum's verdict — a balance and clearance verdict; it is not a structural analysis of the deck under parked craft, nor of the lift shaft.
- **Of record:** the craft masses and envelope, the hangar station and fitted length, the drum and radiator stations, the reproduced totals. **Estimate:** the deck-fittings rate of 25 kg/m² and the shaft trunk at the same rate, the platform at the record's shell rate, and the hoist machinery at the record's machinery-lump scale — each printed with its basis so any one can be challenged and re-run.
- No monetary figure appears anywhere in this note.

*Package: this adoption note (MD + PDF), standing alongside the variant note and its addendum. Nothing in the variant note, the addendum, the Rev 4 note, or any Rev 5 / Rev 6 file has been altered. Nothing posted.*

----- END VERBATIM DOCUMENT -----

## III.11 Tron

### C-Base System Documentation

Source of record: `/home/hatch/workspace/user/files/C-Base_System_Documentation_0_5t0l.pdf`

The documentation of record is a PDF; its text is reproduced here in full by extraction, with the PDF's own layout.

----- BEGIN VERBATIM DOCUMENT -----

SYSTEMS ARCHITECTURE & CONFIGURATION ARCHIVE
C-Base & C-Base Omega-Tron System
Documentation
Administrator: Host Directory:
             Brian Durgin |    Compiled:     /opt/cbase    |           November 28, 2026

1. System Overview & Environment Scope
The C-Base and C-Base Omega-Tron ecosystem is a low-level, POSIX-compliant Linux
systems programming and telemetry architecture. It combines lock-free C/C++ ring-buffered
daemons, encrypted local mesh networking, CUDA-accelerated 3D finite-difference lattice
solvers, and kernel-hardened systemd services with automated nftables and Fail2ban
perimeter controls.
  Archive & Environment Scope Note
  The live /opt/cbase directory and compiled .zip packages reside on your local host machine
  and are not mounted inside this cloud sandbox. This document consolidates all verified records,
  configurations, and architectural specifications from your stored system history and Drive sync
  profile. Where standalone configuration files (such as cbase.conf or tf002_tines.json ) lack
  a static archive dump, their runtime handling is explicitly noted.

2. System Architecture & Telemetry Pipeline
Data flows from multi-tine hardware resonators through a zero-copy POSIX shared-memory
ring buffer into both the CUDA FCC-255 lattice solver and the C-Base Omega executive
daemon. Verified frames are logged locally, exposed over isolated mesh ports, and synced to
your local Google Drive mount.
     TF-002 Resonators                         IPC Ring Buffer          CUDA FCC-255 Solver        Omega Daemon
    CLOCK_MONOTONIC_RAW                   ring_buffer.ipc (SPSC/MPMC)    255x255x255 3D FDTD      cbase_omega_daemon
     Pinned Polling Threads                 Zero-Copy Memory Fences      Gates R1-R7 Validation    SHA-256 Frame Auth



         Dashboard & Drive Sync                                           Logs & Telemetry        Security Perimeter
      cbase-dashboard.service (Node.js)                                   multiport_chart.log      Ports 991, 992, 995
        Port 999 WS/TCP Visualization                                    var/logs/telemetry.log    nftables cbase_filter
       Local Google Drive Archive Sync                                     var/logs/audit.log     Fail2ban cbase-mesh


 Figure 1: End-to-end C-Base Omega-Tron telemetry ingestion, CUDA lattice solver, security perimeter, and Drive
                                              sync pipeline.

3. Master Archives & Package Manifest
Two primary local archives package the C-Base Omega-Tron binaries, source trees, build
toolchains, and security policies. Neither archive has an external HTTP shareable URL; both
were compiled locally for deployment to /opt/cbase and synced via your local Drive mount.
    C_Base_Omega_Master_Package.zip : Master administrative and deployment bundle
   containing compiled binaries, POSIX daemon sources, systemd unit files, nftables /Fail2ban
   rules, and Omega Max deployment scripts.
   Rev D Telemetry & Lattice Solver Archive: Open-source specification and code bundle
   containing CMake build toolchains, shell orchestration scripts, the C++ multi-tine telemetry
   daemon, and the CUDA FCC-255 lattice solver.
  C_Base_Omega_Master_Package/
  ├── CMakeLists.txt             # Unified C/C++/CUDA build configuration
  ├── build.sh                   # Release build (-O3) with stripped symbols
  ├── systemd/
  │   ├── cbase-omega.service
  │   └── fcc255-solver.service
  ├── security/
  │   ├── nftables.conf
  │   ├── jail.d/cbase.local
  │   └── filter.d/cbase-auth.conf
  ├── src/
  │   ├── daemon/                # POSIX daemon, lock-free ring buffers, bus
  │   ├── solver/                # 3D FDTD lattice kernels & displacement logic
  │   └── common/                # Shared tensor math, metrics, memory fences
  └── checksums.sha256           # SHA-256 verification manifest




C-Base & C-Base Omega-Tron — System Documentation                                                               Page 2 of 8
SHA-256 Integrity Verification
Package authenticity and build artifact integrity are verified against checksums.sha256
(generated after cmake --build build --config Release via sha256sum bin/* >
checksums.sha256 ):


  sha256sum C_Base_Omega_Master_Package.zip
  sha256sum -c checksums.sha256 --quiet



4. Filesystem Layout (             /opt/cbase   )
On your host machine, the runtime installation is rooted at /opt/cbase/ , separating binaries,
configuration/certificates, kernel execution locks, and shared-memory IPC/logging artifacts.
  /opt/cbase/
  ├── cbase_daemon                    # Core POSIX daemon binary (standard path)
  ├── multiport_chart.log             # Rolling multiplexed telemetry log
  ├── bin/
  │   ├── cbase_omega_daemon          # Omega-Tron telemetry & mesh executive
  │   ├── fcc255_cuda_solver          # CUDA FCC-255 lattice acceleration kernel
  │   └── cbase_admin_tool            # Control plane & validation probe
  ├── etc/
  │   ├── cbase.conf                  # Primary runtime configuration (Section 9)
  │   ├── tf002_tines.json            # Resonator calibration offsets (Section 9)
  │   └── certs/                      # Loopback TLS / FIDO2 auth tokens
  ├── lock/
  │   └── cbase.lock                  # Immutable kernel execution lock
  └── var/
      ├── ring_buffer.ipc             # POSIX shared memory ring buffer mapping
      └── logs/
           ├── telemetry.log
           └── audit.log



5. Network Topology & Port Allocations
The daemon partitions loopback telemetry, administrative control, and WebSocket
visualization across dedicated low-latency POSIX socket bindings.
 Port         Protocol        Purpose / Role                          Bind Interface
  991         TCP / UDP       Primary encrypted mesh & IPC control    127.0.0.1    / Local
                                                                      Mesh
  992         TCP             Telemetry streaming engine (tines /     Loopback / Internal Bus
                              resonators)

C-Base & C-Base Omega-Tron — System Documentation                                      Page 3 of 8
 Port         Protocol       Purpose / Role                         Bind Interface
  995         TCP          Encrypted administrative terminal &      Bound Admin Node
                           audit sync
  999         TCP / WS     Real-time visualization & mesh socket    0.0.0.0     / Secure
                           bridge                                   Gateway
  50051       gRPC / Proto High-throughput binary array telemetry   Internal / IPC
 (opt)                     pipeline

6. Systemd Service Configurations
System persistence and kernel-level sandboxing are enforced through dedicated systemd
units. Recent upgrades introduced immutable file attributes ( chattr +i on core
binaries/configs), strict POSIX signal traps ( SIGTERM , SIGHUP reload), memory locking
( mlockall ), and restricted capability bounding sets.




C-Base & C-Base Omega-Tron — System Documentation                                    Page 4 of 8
6.1   /etc/systemd/system/cbase-omega.service


  [Unit]
  Description=C-Base Omega-Tron Core Telemetry Daemon
  After=network-online.target
  Wants=network-online.target
  Documentation=man:cbase_omega_daemon(8)

  [Service]
  Type=simple
  User=root
  Group=root
  WorkingDirectory=/opt/cbase
  ExecStart=/opt/cbase/bin/cbase_omega_daemon --config /opt/cbase/etc/cbase.conf
  --ports 991,992,995,999
  ExecReload=/bin/kill -HUP $MAINPID
  Restart=always
  RestartSec=3s

  LimitMEMLOCK=infinity
  LimitNOFILE=65535
  TasksMax=infinity
  MemoryAccounting=true
  ProtectSystem=strict
  ProtectHome=true
  ReadWritePaths=/opt/cbase/var
  PrivateTmp=true
  ProtectKernelTunables=true
  ProtectControlGroups=true
  RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
  LockPersonality=true
  NoNewPrivileges=true
  CapabilityBoundingSet=CAP_NET_BIND_SERVICE CAP_IPC_LOCK CAP_SYS_NICE

  [Install]
  WantedBy=multi-user.target




C-Base & C-Base Omega-Tron — System Documentation                         Page 5 of 8
6.2   /etc/systemd/system/fcc255-solver.service


  [Unit]
  Description=Rev D CUDA FCC-255 Lattice Solver Accelerator
  After=cbase-omega.service
  Requires=cbase-omega.service

  [Service]
  Type=simple
  User=root
  Group=root
  WorkingDirectory=/opt/cbase
  ExecStart=/opt/cbase/bin/fcc255_cuda_solver --ipc
  /opt/cbase/var/ring_buffer.ipc --grid 255x255x255
  Restart=on-failure
  RestartSec=5s
  LimitMEMLOCK=infinity

  [Install]
  WantedBy=multi-user.target


6.3   cbase.service    &   cbase-dashboard.service

      cbase.service   : Primary unit managing /opt/cbase/cbase_daemon with kernel-level
   sandboxing, restricted execution permissions, and automatic restart policies.
    cbase-dashboard.service : Persistent web-tier unit running the Node.js / FastAPI WebSocket
   bridge to stream local logs and socket feeds to dashboard clients.
7. Security, Firewall & Integrity Controls
Ingress traffic is restricted to loopback and authorized private ranges via nftables , paired
with SHA-256 payload validation and automated 24-hour bans via Fail2ban after three failed
authentication attempts.




C-Base & C-Base Omega-Tron — System Documentation                                    Page 6 of 8
7.1   /etc/nftables.conf


  table inet cbase_filter {
      set admin_whitelist {
          type ipv4_addr
          flags interval
          elements = { 127.0.0.1, 10.0.0.0/8 }
      }
      set blackhole_ips {
          type ipv4_addr
          flags timeout
      }
      chain input {
          type filter hook input priority filter; policy drop;
          ct state invalid drop
          ct state established,related accept
          iif "lo" accept
          ip saddr @blackhole_ips drop
          ip saddr @admin_whitelist tcp dport { 991, 992, 995, 999 } ct state
  new accept
          ip saddr @admin_whitelist udp dport 991 accept
          log prefix "[NFT_CBASE_DROP]: " drop
      }
      chain forward { type filter hook forward priority filter; policy drop; }
      chain output { type filter hook output priority filter; policy accept; }
  }


7.2 Fail2ban Jail & Filter
  # /etc/fail2ban/jail.d/cbase.local
  [cbase-mesh]
  enabled   = true
  port      = 991,992,995,999
  protocol = tcp
  filter    = cbase-auth
  logpath   = /opt/cbase/var/logs/audit.log
  maxretry = 3
  findtime = 600
  bantime   = 86400
  banaction = nftables-multiport[name=cbase_mesh, table=cbase_filter,
  chain=input]

  # /etc/fail2ban/filter.d/cbase-auth.conf
  [Definition]
  failregex = ^.* \[AUTH_REJECT\] Client <HOST> failed handshake on port
  (?:991|992|995|999).*$
               ^.* \[UNAUTHORIZED_TOKEN\] Invalid access signature from <HOST>.*$
  ignoreregex =




C-Base & C-Base Omega-Tron — System Documentation                          Page 7 of 8
8. Rev D Telemetry & CUDA FCC-255 Lattice Solver
  TF-002 Multi-Tine Telemetry Core: Samples resonator arrays in lockstep using thread-pinned
  polling via CLOCK_MONOTONIC_RAW . Decouples capture from compute using a zero-copy
  SPSC/MPMC ring buffer ( /opt/cbase/var/ring_buffer.ipc ) with atomic_thread_fence
  release/acquire barriers.
  CUDA FCC-255 Lattice Solver: Runs 3D Finite-Difference Time-Domain (FDTD) wave and local
  Riemann curvature gradient simulations across a 255 × 255 × 255 Face-Centered Cubic
  mesh. Uses pinned host memory ( cudaHostAllocMapped ) mapped directly into the IPC ring
  buffer with shared-memory stencil caching.
  Physical Validation Gates (R1–R7): Seven runtime boundary constraints executed across lattice
  points to detect numerical dispersion, energy divergence, and non-physical negative-energy
  runaway conditions prior to committing frame state.
  Live Socket Streaming: Serializes scalar reductions (tensor displacement, stress scalars,
  boundary status) into compact binary frames pushed over Port 999 .
9. Configuration Records & Archive Notes
 Item                      Archive Status     Recorded Implementation Details
  cbase.conf               No static dump     Daemon parameters (ring buffer capacities, port
                                              bindings, broadcast intervals, log rotation caps)
                                              are maintained in C daemon headers or systemd
                                              unit directives.
  tf002_tines.json         No static dump     Tine frequency mappings, coupling constants, and
                                              tensor coordinates are initialized inside C++
                                              daemon structs and CUDA memory allocations or
                                              via CLI flags.
 Google Drive Sync         Local mount        Telemetry logs and periodic status snapshots sync
                           configured         via your local Google Drive directory mount; no
                                              external HTTP Drive links are stored in cloud
                                              records.




C-Base & C-Base Omega-Tron — System Documentation                                     Page 8 of 8


----- END VERBATIM DOCUMENT -----

---
[EXTRACTION NOTE — seam: Part III of the master continues with the Tron / C-Base cabinet and daemon documents, a cassette design document and the lattice master outline (master lines 10268-11039), followed by the Part IV film register and the source manifest (master lines 11040-26510). None of it is the Event Horizon design record; all of it is omitted. The file resumes with the master's closing part, the three ship images of record.]
---
# PART V — THE THREE SHIP IMAGES OF RECORD (added 2026-11-29, Brian's order)

The three ship pictures Brian kept, embedded here in the master file. Everything else graphical about the ships was permanently deleted on his orders of 2026-11-29; the deletion register follows this part.

## V.1 REV 1 — the ship picture Brian uploaded on 2026-11-29 and designated Rev 1

THE REV 1 KIT — the three pictures of record (Brian's order, 2026-11-29: work from these three only; every other Rev 1 image Muse made that day was permanently deleted on his confirmed order):

![Rev 1 — exterior, Brian's original picture](Event_Horizon_Rev1_ship.webp)

![Rev 1 — cutaway of the decks, supplied by Brian 2026-11-29](Event_Horizon_Rev1_cutaway_decks.jpg)

![Rev 1 — cutaway with the engine inside, supplied by Brian 2026-11-29](Event_Horizon_Rev1_cutaway_engine.jpg)

## V.2 The Galactic Carrier — first image

![Event Horizon Galactic Carrier — first image](Event_Horizon_Galactic_Carrier_first_image.webp)

## V.3 The Galactic Carrier — image of record (the picture the carrier film was built from)

![Event Horizon Galactic Carrier — image of record](Event_Horizon_Galactic_Carrier_first_image_of_record.webp)

## V.4 Register of the deleted ship graphics (2026-11-29)

SHIP GRAPHICS DELETED 2026-11-29 on Brian's confirmed order (permanent). KEPT: all carrier images (15). Files deleted:
goals/warp-ship-cad/files/Event_Horizon_Merged_2026-11-09_view_bow.png
goals/warp-ship-cad/files/Event_Horizon_Merged_2026-11-09_view_side.png
goals/warp-ship-cad/files/Event_Horizon_Merged_2026-11-09_view_stern.png
goals/warp-ship-cad/files/Event_Horizon_Merged_2026-11-09_view_top.png
goals/warp-ship-cad/files/Event_Horizon_Merged_REV2_2026-11-09_view_bow.png
goals/warp-ship-cad/files/Event_Horizon_Merged_REV2_2026-11-09_view_side.png
goals/warp-ship-cad/files/Event_Horizon_Merged_REV2_2026-11-09_view_stern.png
goals/warp-ship-cad/files/Event_Horizon_Merged_REV2_2026-11-09_view_top.png
goals/warp-ship-cad/files/Event_Horizon_Rev3_cutaway.png
goals/warp-ship-cad/files/Event_Horizon_Rev3_stern.png
goals/warp-ship-cad/files/Event_Horizon_Rev3_top.png
goals/warp-ship-cad/files/Event_Horizon_approved_hero_2026-11-09.webp
goals/warp-ship-cad/files/ship_step2_preview.png
your_files/.thumbnails/media-generation-dreadnought-warp-flight-0-694f8f8e-6874-4ebf-ae69-5c5af0a6bbc0.jpg
your_files/.thumbnails/media-generation-dreadnought-warp-flight-clean-0-3b11b11b-e5d6-42dd-8f4a-c531563c4fb2.jpg
your_files/Deep_Space_Event_Horizon_Rev4_cutaway.png
your_files/Deep_Space_Event_Horizon_Rev4_display_exploded.png
your_files/Deep_Space_Event_Horizon_Rev4_display_exterior.png
your_files/Deep_Space_Event_Horizon_Rev4_hero.png
your_files/Deep_Space_Event_Horizon_Rev4_profile.png
your_files/Deep_Space_Event_Horizon_Rev4_profile_compare.png
your_files/Deep_Space_Event_Horizon_Rev4_stern.png
your_files/Deep_Space_Event_Horizon_Rev4_top.png
your_files/Deep_Space_Event_Horizon_Rev5_cutaway.png
your_files/Deep_Space_Event_Horizon_Rev5_display_exterior.png
your_files/Deep_Space_Event_Horizon_Rev5_hero.png
your_files/Deep_Space_Event_Horizon_Rev5_profile.png
your_files/Deep_Space_Event_Horizon_Rev5_profile_compare.png
your_files/Deep_Space_Event_Horizon_Rev5_stern.png
your_files/Deep_Space_Event_Horizon_Rev5_top.png
your_files/Deep_Space_Event_Horizon_cinematic_hires.webp
your_files/Deep_Space_Event_Horizon_exploded_hires.webp
your_files/Deep_Space_Event_Horizon_layout_hires.webp
your_files/EH001_ADDENDUM_REV2_2026-11-08/plate_41_rev2.png
your_files/EH001_ADDENDUM_REV2_2026-11-08/plate_43_rev2.png
your_files/Event_Horizon_Merged_2026-11-09_view_bow.png
your_files/Event_Horizon_Merged_2026-11-09_view_side.png
your_files/Event_Horizon_Merged_2026-11-09_view_stern.png
your_files/Event_Horizon_Merged_2026-11-09_view_top.png
your_files/Event_Horizon_Merged_REV2_2026-11-09_view_bow.png
your_files/Event_Horizon_Merged_REV2_2026-11-09_view_side.png
your_files/Event_Horizon_Merged_REV2_2026-11-09_view_stern.png
your_files/Event_Horizon_Merged_REV2_2026-11-09_view_top.png
your_files/Event_Horizon_Rev3_cinematic_poster.webp
your_files/Event_Horizon_Rev3_cutaway.png
your_files/Event_Horizon_Rev3_engine_bay_closeup.png
your_files/Event_Horizon_Rev3_hero.png
your_files/Event_Horizon_Rev3_stern.png
your_files/Event_Horizon_Rev3_top.png
your_files/Event_Horizon_approved_hero_2026-11-09.webp
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_01.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_02.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_03.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_04.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_05.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_06.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_07.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_08.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_09.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_10.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_11.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_12.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_13.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_14.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_15.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_16.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_17.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_18.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_19.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_20.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_21.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_22.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_23.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_24.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_25.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_26.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_27.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_28.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_29.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_30.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_31.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_32.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_33.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_34.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_35.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_36.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_37.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_38.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_39.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_40.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_41.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_42.png
your_files/SHIP_DRAWING_PACKAGE_2026-11-07/ship_plate_43.png
your_files/dreadnought_bow_droids.webp
your_files/dreadnought_cutaway.webp
your_files/dreadnought_full_ship.webp
your_files/dreadnought_preview.png
your_files/dreadnought_render.webp
your_files/dreadnought_stern_engines.webp
your_files/event_horizon_build_schematic.png
your_files/event_horizon_engine.png
your_files/event_horizon_engine_combined.jpg
your_files/event_horizon_engine_hero_4k.png
your_files/event_horizon_engine_preview.png
your_files/event_horizon_engine_systems.png
your_files/event_horizon_public/event-horizon-striking.webp
your_files/event_horizon_stern_engines.png
your_files/full_ship_render.png
your_files/media-generation-dreadnought-cine-bow-0-f1df4b53-0842-4e79-97eb-6aae47e37395.webp
your_files/media-generation-dreadnought-cine-drones-0-9708d27a-abea-4ffe-bcfc-d6cd64b2ae94.webp
your_files/media-generation-dreadnought-cine-interior-0-c58c2091-4234-4ff0-980f-860881165a4c.webp
your_files/media-generation-dreadnought-cine-launchbay-0-1341e66f-5247-41d0-9ca2-835e58a895e5.webp
your_files/media-generation-dreadnought-v2-bow-0-36083f02-175b-482b-a3ab-7dc408f39223.webp
your_files/media-generation-dreadnought-v2-drones-0-bf92aa82-13c2-4902-9ab6-b7f82a27291d.webp
your_files/media-generation-dreadnought-v2-interior-0-98a01c5d-3f43-4fba-9185-3af855214589.webp
your_files/media-generation-dreadnought-v2-launchbay-0-aaff829b-ceeb-45ab-94aa-08b3def6f91c.webp
your_files/media-generation-event-horizon-3d-aid-0-664fba00-d5a7-40ef-aa56-4a5ad1d46729.webp
your_files/media-generation-event-horizon-blueprint-0-450bd2ab-2d71-4b43-9b85-9bff8ee3907b.webp
your_files/media-generation-event-horizon-engine-corrected-0-98bcfe5e-3453-4fda-885c-930295cad7e6.webp
your_files/media-generation-event-horizon-engine-full-0-bbcc5072-17a0-403a-b371-324807f24d5d.webp
your_files/media-generation-event-horizon-striking-0-71d6fb13-604b-41ab-af18-74d55f827ba2.webp
your_files/media-generation-transwarp-sphere-ship-0-88757d9e-06dd-4794-9c7b-74a398c16827.webp
your_files/media-generation-warp-ship-reve-photoreal-0-6b934c14-19ea-4452-9845-e72485b61dc2.webp
your_files/media-generation-warp-ship-reve-photoreal-v2-0-a4739b54-a28f-43b1-a7cc-78da7ceba262.webp
your_files/media-generation-warp-ship-revf-photoreal-0-7d663a27-2a3f-4295-9b5e-63b391c061a3.webp
your_files/reference_ship_annexA_exotic_stack.png
your_files/reference_ship_rebaselined_sheet1.png
your_files/rev6_ship_cutaway.webp
your_files/rev6_ship_first_look.webp
your_files/ship_law_book_22_sheet.png
your_files/ship_step2_preview.png
your_files/starship_ocean_recovery_concept.png
your_files/starship_ocean_recovery_concept_v2.png
your_files/warp_diagrams/5_horizon.png
your_files/warp_film_art/a3_horizon.png
your_files/warp_ship_command_deck_preview.png
your_files/warp_ship_revD_preview.png
your_files/warp_ship_revE_cargo.png
your_files/warp_ship_revE_full_q.png
your_files/warp_ship_revE_ghost_q.png
your_files/warp_ship_revE_launch.png
your_files/warp_ship_revF_bow.png
your_files/warp_ship_revF_cutaway.png
your_files/warp_ship_revF_drones.png
your_files/warp_ship_revF_full_q.png
your_files/warp_ship_revF_ghost_q.png

CARRIER PICTURES DELETED later 2026-11-29 on Brian's order (kept only: first_image + first_image_of_record):
goals/warp-ship-cad/files/Event_Horizon_Galactic_Carrier_first_image_v5_bunks.webp
goals/warp-ship-cad/files/Event_Horizon_Galactic_Carrier_first_image_v6_bays.webp
your_files/Event_Horizon_Galactic_Carrier_first_image_v2.webp
your_files/Event_Horizon_Galactic_Carrier_first_image_v3.webp
your_files/Event_Horizon_Galactic_Carrier_first_image_v4_merged.webp
your_files/Event_Horizon_Galactic_Carrier_first_image_v5_bunks.webp
your_files/Event_Horizon_Galactic_Carrier_first_image_v6_bays.webp
your_files/galactic_carrier_exterior_from_record.webp
your_files/galactic_carrier_stern_exterior.webp
your_files/galactic_carrier_stern_from_record.webp
your_files/rev4_carrier_layout.webp
your_files/rev4_carrier_layout_v2.webp

---

# APPENDIX — ADVANCED NEGATIVE-ENERGY SEARCH VERDICT (2026-12-19 evening)

[ADDED AT EXTRACTION — this appendix is not master text. It records the verdict of the advanced open-source search Brian ordered on 2026-12-19 evening, after the master text above was complete. Full report: `~/workspace/research_notes/negative-energy-source-advanced-search-20261220-0232/report.md`.]

**Question:** is there ANY published route to a sustained macroscopic negative energy density — the one open item in this file (requirement: sustained −1.7×10⁴⁰ J/m³ for the ~46 m shell)?

**Verdict: NO.** Nothing peer-reviewed or credibly preprint comes within 10 orders of magnitude of the requirement.

- Best sustained value remains Casimir: −535 J/m³ at a 30 nm gap — 37.5 orders short; −4.3×10⁴ J/m³ at an already-unphysical 10 nm gap — ~35.6 orders short.
- Ford–Roman quantum inequalities ration |ρ| × duration as τ⁻⁴: the target density is allowed for only ~10⁻²⁵ s, and quantum interest forbids accumulation.
- Squeezed vacuum: the only published QI-violation claim (Maclay & Davis, Found. Phys. 49, 797 (2019)) extracts no ⟨T00⟩ density and is unreplicated — flagged unestablished. Dynamic Casimir is real but delivers positive-energy photons. Quantum energy teleportation is real but E_A ≥ E_B always, transient, ~10⁻²⁴ J scale.
- Warp claims: Lentz (2021) refuted (Santiago–Schuster–Visser, PRD 105, 064038 (2022)). The one survivor, Fuchs et al. (CQG 41, 095013 (2024)), is a constant-velocity subluminal shell of +4.49×10²⁷ kg (2.365 Jupiter masses) of ordinary matter — mean POSITIVE density ~1.4×10⁴⁰ J/m³: right magnitude, wrong sign, no acceleration.
- Formula stack additions: twelve catalogued (curved-spacetime and null QEIs, interacting-field QEIs, ANEC, semiclassical backreaction, renormalised ⟨T_ab⟩ for named states, trace anomaly, QET formulae, dynamic-Casimir stress tensor, volume-integral quantifier / QWEC, self-sustained wormhole condition). ELEVEN only sharpen the bound. ONE is a candidate source: the non-minimally coupled scalar (ξ coupling, Barceló–Visser) — the only place a theorem genuinely fails (no state-independent QEI for 0 < ξ ≤ 1/4; achronal ANEC violated) — but its own literature prices it out: constructions require trans-Planckian field values, EFT control restores ANEC, and no self-consistent warp or wormhole solution sourced this way has been published. A hole in the proofs, not a route to a source.
- Unifying result: every genuine quantum source term scales as ħc/L⁴ with L the system's own scale — at 46 m that is ~10⁻³² J/m³ (~72 orders short); reaching 10⁴⁰ J/m³ forces L ~ 10⁻¹⁷ m, contradicting the macroscopic-shell premise.

**Standing after the search: balance closed, source OPEN. Nothing in this file's requirement moves.**

— End of the Event Horizon complete file —
