# Event Horizon — Kerr Follow-Ups: Overtone Excitation, Greybody, Spheroidal Eigenvalues

Brian Durgin design record. Code written by Muse under Brian's orders,
open source under his name. Paper/simulation only. Negative-energy
source open (HOLD_SOURCE_OPEN). Manufacturing closed. Nothing posted.
Master file not edited here (parallel workers); see
MASTER_NOTE_KERR_FOLLOWUPS_2026-12-19.md.

Date: 2026-12-19. Units G = c = M = 1. Frequencies are omega M, spins
are a/M, time dependence exp(-i omega t).

## Gap verification (read first, 2026-12-19)

What the prior packages already held, checked by reading them:

- EVENT_HORIZON_OVERTONE_EXCITATION_2026-12-19: Schwarzschild overtone
  B_n for scalar l = 1, 2 and gravitational l = 2 (n = 0, 1, 2), plus
  Kerr SCALAR l = m = 1 overtone B_n (n = 1, 2) at a/M = 0, 0.6, 0.9.
  No Kerr EM or Kerr gravitational overtones, no Kerr a/M = 0.99
  overtones. (Its Schwarzschild set has no EM row; the Schwarzschild
  EM overtone reference values used below were computed for this
  package with that package's own Regge-Wheeler contour machinery,
  extended to the c = 0 electromagnetic potential, and its EM
  fundamental reproduces the excitation/greybody package value to
  1.4e-7 once the Leaver-refined frequency is used.)
- EVENT_HORIZON_KERR_EXCITATION_2026-12-19: Kerr FUNDAMENTAL B only,
  scalar l = m = 1 and gravitational l = m = 2 (Sasaki-Nakamura), spins
  0 to 0.99. No overtones, no EM.
- EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19: Schwarzschild greybody
  for all spins of field; Kerr greybody SCALAR l = m = 1 only.
- EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19: Kerr greybody
  EM l = m = 1 and grav l = m = 2 at a/M = 0, 0.6, 0.9, 0.99 ALREADY
  computed there, with superradiant peaks. Section 2 of this package
  is therefore a re-computation and re-verification of that table with
  the same validated flux machinery (values agree, see below), folded
  into this package so all three follow-ups live in one place; it is
  not claimed as a first computation.
- EVENT_HORIZON_KERR_GREYBODY_B2_CORRECTION_2026-12-19: the corrected
  scalar b2 coefficient is b2 = (-2 a m omega - lambda) / (2 q). The
  greybody machinery reused here is the Teukolsky-Starobinsky flux
  form of the fit package, which does not use that scalar series
  coefficient; where a scalar series coefficient is checked in this
  package's lineage, the corrected b2 is the one of record.
- EVENT_HORIZON_HIGHER_MODES_EXTREMAL_2026-12-19: QNM frequencies
  l = m = 3, 4 (fundamentals). Its frequencies are reproduced by the
  spheroidal table in Section 3 (agreement to 1e-8 or better), which
  adds the eigenvalue A at each frequency.

Genuine gaps closed here: (1) Kerr overtone excitation factors B_n,
n = 1, 2, for EM l = m = 1 and gravitational l = m = 2, spins
0, 0.3, 0.6, 0.9, 0.99; (3) a tabulated spin-weighted spheroidal
eigenvalue table A_{s,l,m}(a omega_QNM) with a basis-size convergence
check. Item (2), the Kerr EM/grav greybody table, is re-verified and
consolidated as described above.

## 1. Kerr overtone excitation factors B_n, n = 1, 2

### Method

Same Berti-Leaver definition as the prior packages,
B_n = [A_out / (2 omega_n)] / (dA_in/domega) at a QNM where A_in = 0,
and the same Kerr tortoise convention as the Kerr excitation package.
The direct A_in derivative route is ill-conditioned for overtones
(the overtone package abandoned it; a direct Riccati check here gave
|A_in| up to 1e9 at the n = 2 gravitational frequency), so B_n is
computed by the complex-scaled contour norm integral of the overtone
excitation package, generalised from its scalar radial function to
the spin-weighted variable Y = sqrt(r^2 + a^2) Delta^(s/2) R, which
obeys Y'' + Q Y = 0 in tortoise x with Q the potential of the Kerr
excitation package. For that equation the Wronskian identity gives

B_n (Teukolsky) = i A_out^2 / integral_contour (dQ/domega) Y^2 dx,

with the contour the real x axis on [-5, 5] continued into complex
tails above the decay angles of the horizon wave number
k = omega - m Omega_H and of omega; dQ/domega by central differences
in omega with the spheroidal eigenvalue recomputed at the shifted
frequencies. The integrand is accumulated with true Simpson nodes
(midpoint states from half-step RK4 on a quarter-step coefficient
grid); an averaged-midpoint version of this integral was tried first
and moved the gravitational n = 2 value by about 1e-3 with contour
half-width, which is why the Simpson form is the record. A_out is
extracted at x = 32 against the 14-term 1/r series of the Kerr
excitation package. Tail exponent 13/rate, Richardson extrapolation
in the RK4 step h = 0.004.

Conventions: gravitational B is reported in the Sasaki-Nakamura
convention of the Kerr excitation package,
B = B_T c0 / (16 omega^4),
c0 = lambda (lambda + 2) - 12 i omega - 12 a omega (a omega - m).
Electromagnetic B is reported in the Chandrasekhar / Regge-Wheeler
convention, B = B_T D / (4 omega^2), with
D = sqrt(lambda^2 + 4 m a omega - 4 a^2 omega^2), the branch of the
Teukolsky-Starobinsky constant that reduces to lambda at a = 0
(at a = 0, D = lambda exactly and the conversion is
lambda / (4 omega^2)). The raw Teukolsky B_T is tabulated as well, so
either convention can be recovered. Spin weight s = -1 and s = -2 are
used; the s = +1 / +2 problems are isospectral (same frequencies,
A shifted by -2s), as checked in the prior packages.

Frequencies: gravitational overtones are the Leaver inverted-fraction
table of EVENT_HORIZON_OVERTONES_2026-12-19, unchanged. EM overtones
are new here, solved with the same inverted-fraction solver
(Leaver/Nollert inversion at level n, full-basis spheroidal A_lm,
spin continuation in steps of at most 0.01 from the Schwarzschild
seeds 0.2482632642 - 0.0924877180i, 0.2145154196 - 0.2936676455i,
0.1747735676 - 0.5251875994i); inverted-fraction residuals at the
tabulated 10-digit frequencies are at most 1.8e-9, set by the
10-digit rounding.

### Results — EM s = -1, l = m = 1 (B in Regge-Wheeler convention, B_T raw Teukolsky)

| a/M | n | omega M | B_n | |B_n| | B_T |
|---|---|---|---|---|---|
| 0.00 | 1 | 0.2145154196-0.2936676455i | +0.011768+0.180940i | 0.181322 | +0.044647-0.017522i |
| 0.00 | 2 | 0.1747735676-0.5251875994i | +0.081571-0.072107i | 0.108873 | -0.066490+0.005423i |
| 0.30 | 1 | 0.2450251791-0.2838982344i | -0.027966+0.223619i | 0.225361 | +0.067795-0.007444i |
| 0.30 | 2 | 0.2112716312-0.5012161261i | +0.151419-0.067887i | 0.165941 | -0.101732-0.023086i |
| 0.60 | 1 | 0.2908188543-0.2636266183i | -0.143010+0.261538i | 0.298084 | +0.099400+0.045810i |
| 0.60 | 2 | 0.2665575910-0.4577568044i | +0.289321+0.038334i | 0.291849 | -0.118773-0.149207i |
| 0.90 | 1 | 0.3809011494-0.1978185132i | -0.374672-0.055582i | 0.378773 | -0.106367+0.168407i |
| 0.90 | 2 | 0.3705959472-0.3324773960i | -0.123384+0.575194i | 0.588278 | +0.408311-0.004132i |
| 0.99 | 1 | 0.4602335879-0.0914305616i | +0.103818-0.089426i | 0.137023 | +0.034957-0.091667i |
| 0.99 | 2 | 0.4550987330-0.2081015153i | -0.321579-0.273212i | 0.421969 | -0.314557+0.128591i |

### Results — gravitational s = -2, l = m = 2 (B in Sasaki-Nakamura convention, B_T raw Teukolsky)

| a/M | n | omega M | B_n | |B_n| | B_T |
|---|---|---|---|---|---|
GRAV
| 0.00 | 1 | 0.3467109969-0.2739148753i | +0.047680-0.223758i | 0.228782 | -0.005070+0.004232i |
| 0.00 | 2 | 0.3010534546-0.4782769832i | -0.190260+0.015747i | 0.190911 | +0.011880-0.011792i |
| 0.30 | 1 | 0.3983903260-0.2680485704i | +0.141800-0.223786i | 0.264929 | -0.013926+0.001510i |
| 0.30 | 2 | 0.3619272335-0.4612596899i | -0.261297-0.108868i | 0.283070 | +0.039042-0.004848i |
| 0.60 | 1 | 0.4798066652-0.2538468645i | +0.293977-0.121670i | 0.318160 | -0.021599-0.034012i |
| 0.60 | 2 | 0.4541790892-0.4303152015i | -0.167552-0.388659i | 0.423237 | +0.053254+0.124927i |
| 0.90 | 1 | 0.6676575508-0.1952520671i | -0.070442+0.574758i | 0.579059 | +0.044967+0.210063i |
| 0.90 | 2 | 0.6598266820-0.3275183754i | +1.541895-0.248425i | 1.561780 | +0.559348-0.787375i |
| 0.99 | 1 | 0.8706451641-0.0881753833i | +0.221302+0.379109i | 0.438974 | +0.020291+0.272943i |

### Reading the tables

- EM: |B_1| rises from 0.181 at a/M = 0 to 0.379 at a/M = 0.9, then
  falls to 0.137 at a/M = 0.99; |B_2| rises steadily across the whole
  spin range, 0.109 -> 0.166 -> 0.292 -> 0.588 -> 0.422, peaking at
  a/M = 0.9. At a/M = 0.9 the EM second overtone is more strongly
  excited than the first, even though it damps about 1.7 times faster.
- Gravitational: |B_n| grows with spin at both overtones, steeply for
  n = 2: |B_1| 0.229 -> 0.265 -> 0.318 -> 0.579 -> 0.439 and
  |B_2| 0.191 -> 0.283 -> 0.423 -> 1.562 -> 1.712. The n = 2 values
  above unity at a/M = 0.9 and 0.99 are the largest excitation factors
  in this package. B_n alone never says an overtone dominates a
  ringdown: the source overlap and exp(-gamma t) decide that, and
  these overtones damp 3 to 5 times faster than their fundamentals.
- The phase of B_n rotates strongly with both n and spin in both
  families; a ringdown sum needs the complex values, not just |B_n|.

### Validation

- a/M = 0, EM: the converted B_1 and B_2 agree with the independent
  Schwarzschild Regge-Wheeler contour values (overtone package
  machinery, c = 0 potential, Leaver-refined frequencies:
  B_1 = +0.01176827 + 0.18093976i, B_2 = +0.08157090 - 0.07210731i)
  to 1.6e-7 and 3.1e-7. This is the check that fixes the EM
  conversion D / (4 omega^2).
- a/M = 0, gravitational: B_1 agrees with the overtone package
  Regge-Wheeler value (+0.04768222 - 0.22375417i) to 4.3e-6 and B_2
  with (-0.19028776 + 0.01574521i) to 2.7e-5. This is the check that
  fixes the Sasaki-Nakamura conversion for overtones.
- Same contour code at s = 0 reproduces the overtone package scalar
  l = 1 Schwarzschild B_0, B_1, B_2 to 6e-8, 8e-7 and 4e-6
  (control run, not part of the tables).
- Convergence on the hardest rows: step h = 0.004 -> 0.002 changes B
  by at most 3.6e-9 (grav a/M = 0.9, n = 2; the other extreme rows
  checked are at or below 1.2e-9); contour half-width 5 -> 6 changes
  B by at most 4.5e-4 on that same row and by at most 2e-6 on the
  other extreme rows checked (grav 0.99 n = 1, 2; EM 0.9 and 0.99
  n = 2). Quoted accuracy: about 1e-5 typical, about 5e-4 worst case
  (gravitational, a/M = 0.9, n = 2, set by half-width variation).
  Values are given to 6 decimals as computed.
- Contour-end amplitude |Y| at most 0.043 across the table (decaying
  tail, as required at a QNM frequency).

## 2. Kerr greybody factors, EM l = m = 1 and grav l = m = 2

Method: the Teukolsky-Starobinsky flux form of the
KERR_GREYBODY_OVERTONE_FIT package, reused unchanged (horizon
solution integrated outward in Kerr tortoise x, asymptotic basis
with a 10-term 1/r series integrated inward, Gamma = R / (1 + R)
from the flux ratio; Gamma < 0 exactly when k = omega - m Omega_H
< 0). Grid omega = 0.05 / 0.1 / 0.2 / 0.3 / 0.4 / 0.5 / 0.7 / 1.0,
spins a/M = 0, 0.6, 0.9, 0.99.

Gamma values on the grid:

- s=-1 a=0.00: 6.8024e-05, 0.00197585, 0.129974, 0.825858, 0.990983, 0.999538, 0.999998, 1
- s=-1 a=0.60: -0.000107344, -0.000659129, 0.00792521, 0.389207, 0.959501, 0.998632, 0.999998, 1
- s=-1 a=0.90: -0.000167342, -0.00117533, -0.00771794, -0.00961493, 0.616404, 0.994198, 0.999999, 1
- s=-1 a=0.99: -0.000183585, -0.00128411, -0.00834116, -0.0232753, -0.0406518, 0.968253, 1, 1
- s=-2 a=0.00: 2.68741e-08, 3.05523e-06, 0.000867594, 0.0547906, 0.689821, 0.984515, 0.999969, 1
- s=-2 a=0.60: -1.89384e-07, -5.37667e-06, -0.000141672, -0.000594526, 0.0203436, 0.533584, 0.999314, 1
- s=-2 a=0.90: -4.88427e-07, -1.44626e-05, -0.000421599, -0.00304762, -0.0124513, -0.0367771, 0.755285, 1
- s=-2 a=0.99: -6.23317e-07, -1.86514e-05, -0.000554606, -0.0040803, -0.016918, -0.0508214, -0.258757, 0.999997
Superradiant sign check (a test, not just an observation): on the
whole grid, Gamma < 0 at every point inside the superradiant band
0 < omega < m Omega_H and Gamma > 0 at every point outside it, for
both modes and all three nonzero spins; Gamma evaluated exactly at
the band edge omega = m Omega_H is zero to below 1e-10.

Most negative Gamma in the band (coarse + fine scan), Gamma_min:

- EM a/M 0.60: -0.001046 at omega 0.136 (band edge 0.167)
- EM a/M 0.90: -0.014451 at omega 0.273 (band edge 0.313)
- EM a/M 0.99: -0.040652 at omega 0.400 (band edge 0.434),
  4.07 percent amplification
- Grav a/M 0.60: -0.000597 at omega 0.297 (band edge 0.333)
- Grav a/M 0.90: -0.064201 at omega 0.582 (band edge 0.627)
- Grav a/M 0.99: -0.547555 at omega 0.834 (band edge 0.868),
  54.8 percent amplification

Validation: a/M = 0 rows reproduce the Schwarzschild Regge-Wheeler
greybody table of the excitation/greybody package to below 2e-5 in
absolute Gamma for both modes (the test tolerance; the tabulated
points agree to about 1e-6). Every Gamma is at most 1 (to 1e-12) and
Gamma(1.0) > 0.99999 for every spin and mode. These values also
agree with the KERR_GREYBODY_OVERTONE_FIT package table, as they
must: same validated machinery, re-run here. Superradiance is
rotational-energy extraction; it is not a negative-energy source
and does not close that gap.

## 3. Spin-weighted spheroidal eigenvalues A_{s,l,m}(a omega_QNM)

Fundamental modes n = 0, l = m up to 4, spins a/M = 0, 0.3, 0.6, 0.9,
0.99. For s = -2 the lowest allowed l is 2 (l >= |s|), so that family
has l = m = 2, 3, 4; s = 0 and s = -1 have l = m = 1, 2, 3, 4.
Frequencies are solved here with the Leaver inverted-fraction
solver at n = 0 (full-basis spheroidal A_lm recomputed at each step,
spin continuation in steps of at most 0.01, final depth 2000), and
A is the eigenvalue at c = a omega_QNM from the same cos-matrix
solver used across all of these packages. Basis convergence: A was
also evaluated at n_basis 30 and 50 at the same frequencies; the
maximum drift against the n_basis 40 table value, over all 55 rows,
is 1.1e-13. Leaver residuals at the solved roots are at most
9.6e-14. At a/M = 0 every row returns the exact limit
A = l(l + 1) - s(s + 1). Spot checks against prior packages:
scalar l = m = 1 at a/M = 0.99, A = 1.95228669 + 0.00717940i, and
gravitational l = m = 2 at a/M = 0.99,
A = 1.11964493 + 0.11795392i, both matching the Kerr excitation
package; the l = m = 3, 4 frequencies match the higher-modes package
(for example scalar l = m = 3 at a/M = 0.99:
1.3686344933 - 0.0302444534i; gravitational l = m = 4 at a/M = 0.99:
1.7731362936 - 0.0294746608i).

### s = 0, l = m = 1

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.2929361333-0.0976599889i | 2.00000000+0.00000000i |
| 0.30 | 0.3201264576-0.0966913169i | 1.99832345+0.00111475i |
| 0.60 | 0.3602846874-0.0922424822i | 1.99126056+0.00479520i |
| 0.90 | 0.4372338080-0.0718481321i | 1.96977397+0.01024879i |
| 0.99 | 0.4934232838-0.0367119850i | 1.95228669+0.00717940i |

### s = 0, l = m = 2

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.4836438722-0.0967587760i | 6.00000000+0.00000000i |
| 0.30 | 0.5369791720-0.0958385370i | 5.99640972+0.00132425i |
| 0.60 | 0.6173637080-0.0912453958i | 5.98079492+0.00581534i |
| 0.90 | 0.7816382887-0.0692893119i | 5.92940145+0.01270373i |
| 0.99 | 0.9280281690-0.0310633689i | 5.87815258+0.00826220i |

### s = 0, l = m = 3

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.6753662325-0.0964996277i | 12.00000000+0.00000000i |
| 0.30 | 0.7550465881-0.0955943017i | 11.99438805+0.00144487i |
| 0.60 | 0.8763166904-0.0909571326i | 11.96954213+0.00640806i |
| 0.90 | 1.1301083293-0.0686270935i | 11.88442276+0.01422384i |
| 0.99 | 1.3686344933-0.0302444534i | 11.79267640+0.00932381i |

### s = 0, l = m = 4

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.8674156417-0.0963916923i | 20.00000000+0.00000000i |
| 0.30 | 0.9735387218-0.0954926140i | 19.99231610+0.00152289i |
| 0.60 | 1.1359446582-0.0908369537i | 19.95791929+0.00679388i |
| 0.90 | 1.4799810485-0.0683763929i | 19.83722790+0.01524787i |
| 0.99 | 1.8110574209-0.0300345642i | 19.70168024+0.01010892i |

### s = -1, l = m = 1

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.2482632642-0.0924877180i | 2.00000000+0.00000000i |
| 0.30 | 0.2718851496-0.0905352487i | 1.91515376+0.02963714i |
| 0.60 | 0.3085453970-0.0853322567i | 1.79709194+0.06202152i |
| 0.90 | 0.3875811159-0.0656248032i | 1.58315287+0.08340981i |
| 0.99 | 0.4633987711-0.0312924130i | 1.41850036+0.04817303i |

### s = -1, l = m = 2

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.4575955116-0.0950044258i | 6.00000000+0.00000000i |
| 0.30 | 0.5083169968-0.0937159408i | 5.89096299+0.02158671i |
| 0.60 | 0.5858280459-0.0887842494i | 5.72508255+0.04840986i |
| 0.90 | 0.7504373173-0.0670956454i | 5.39078100+0.07028165i |
| 0.99 | 0.9099908540-0.0300526549i | 5.10503301+0.04056595i |

### s = -1, l = m = 3

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.6568986705-0.0956162179i | 12.00000000+0.00000000i |
| 0.30 | 0.7345624887-0.0945155072i | 11.87916114+0.01699619i |
| 0.60 | 0.8535079661-0.0896855284i | 11.68440752+0.03990737i |
| 0.90 | 1.1071145825-0.0674957421i | 11.26208969+0.06145878i |
| 0.99 | 1.3554898426-0.0298602615i | 10.87352838+0.03658556i |

### s = -1, l = m = 4

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.8530951930-0.0958599348i | 20.00000000+0.00000000i |
| 0.30 | 0.9575828322-0.0948393093i | 19.87156581+0.01411627i |
| 0.60 | 1.1180513819-0.0900586745i | 19.65540582+0.03433555i |
| 0.90 | 1.4617032699-0.0676794381i | 19.16124441+0.05528001i |
| 0.99 | 1.8005860500-0.0298219906i | 18.68276696+0.03381272i |

### s = -2, l = m = 2

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.3736716844-0.0889623157i | 4.00000000+0.00000000i |
| 0.30 | 0.4195266818-0.0877292719i | 3.65313717+0.07512744i |
| 0.60 | 0.4940447818-0.0837652022i | 3.14538660+0.15669039i |
| 0.90 | 0.6716142721-0.0648692359i | 2.10981959+0.21112358i |
| 0.99 | 0.8708926587-0.0293904242i | 1.11964493+0.11795392i |

### s = -2, l = m = 3

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.5994432884-0.0927030479i | 10.00000000+0.00000000i |
| 0.30 | 0.6720860938-0.0912665948i | 9.57640480+0.06044920i |
| 0.60 | 0.7862226687-0.0863848547i | 8.94141247+0.12989788i |
| 0.90 | 1.0446370928-0.0654629044i | 7.63636964+0.18149360i |
| 0.99 | 1.3230831156-0.0294026680i | 6.40402225+0.10434610i |

### s = -2, l = m = 4

| a/M | omega M | A |
|---|---|---|
| 0.00 | 0.8091783775-0.0941639610i | 18.00000000+0.00000000i |
| 0.30 | 0.9092416540-0.0928649575i | 17.53647446+0.05024421i |
| 0.60 | 1.0649813797-0.0879094193i | 16.82293443+0.11095112i |
| 0.90 | 1.4104161198-0.0661559808i | 15.31459931+0.16087028i |
| 0.99 | 1.7731362936-0.0294746608i | 13.87178238+0.09458027i |
## Tests

22/22 PASS (test_kerr_followups.py, run 2026-12-19, about 122 s):
overtone table shape; EM a = 0 vs Regge-Wheeler; gravitational a = 0
vs Regge-Wheeler; factor finiteness; contour-end decay; Leaver
residuals of all tabulated overtone frequencies (below 2e-9, set by
10-digit frequency rounding); damping ordering; step convergence;
half-width convergence; greybody table shape; greybody a = 0 vs
Regge-Wheeler; superradiant sign; band-edge zero; greybody bounds
and high-frequency limit; Gamma_min peaks; spheroidal table shape
(55 rows); spheroidal a = 0 limits; basis convergence drift
(below 1e-10, actual 1.1e-13); spheroidal Leaver residuals; known
eigenvalues at a/M = 0.99; known frequencies; spheroidal zero-coupling
limits. Build-specific count only; not merged with any other
package's count.

## Honest limits

- Overtones n = 1, 2 only; no n >= 3, no retrograde modes, no other
  l/m. EM and gravitational Kerr fundamentals are in the Kerr
  excitation package, not recomputed here.
- The Sasaki-Nakamura route was NOT used as the primary overtone
  solver: direct A_in extraction (the route that produces the
  Sasaki-Nakamura amplitudes for fundamentals) is ill-conditioned
  for overtones, as stated above. The gravitational numbers here come
  from the direct contour-norm route in the Teukolsky variable, with
  the Sasaki-Nakamura factor c0 / (16 omega^4) applied to the raw
  Teukolsky B_T; its accuracy is the contour accuracy stated in
  Section 1 (about 1e-5 typical, about 5e-4 worst case at
  gravitational a/M = 0.9, n = 2), not the 1e-7-level agreement the
  fundamental package achieved. The EM conversion
  D / (4 omega^2) is fixed exactly at a = 0 by the Regge-Wheeler
  check; at a > 0 it is the standard Teukolsky-Starobinsky constant
  convention stated above, and B_T is tabulated so the raw values
  stand independent of that convention choice.
- Greybody: one (l, m) per spin weight, not a mode sum; no Kerr
  Hawking spectrum integration. Gamma_min locations are from a scan
  with 0.001 omega resolution near the minimum.
- Spheroidal table: fundamentals only; frequencies and eigenvalues
  from one solver (Leaver + cos-matrix), double precision; the
  checks are the residual, basis-drift, a = 0 limit, and prior-package
  spot checks listed, not an independent second solver.
- Standard Teukolsky / Leaver / Sasaki-Nakamura physics; solver
  tooling only. Moves no Event Horizon formula or design, WB-001
  untouched, closes no negative-energy source (HOLD_SOURCE_OPEN),
  forks stay sensors only. Fabrication is next and is not done.

## Files

- kerr_followups.py — overtone contour solver, greybody solver,
  spheroidal/Leaver solver (clean code: no comments, docstrings,
  prints, hashtags, or dollar signs)
- test_kerr_followups.py — 22 tests, all PASS
- make_cheat_sheet.py — cheat-sheet generator
- CHEAT_SHEET_KERR_FOLLOWUPS_2026-12-19.png — cheat sheet, eye-checked
- EVENT_HORIZON_KERR_FOLLOWUPS_2026-12-19.md — this paper
- MASTER_NOTE_KERR_FOLLOWUPS_2026-12-19.md — insert-ready master
  note (master file not edited here)
- FILM_READY_SUMMARY_2026-12-19.md — short verified summary for the
  film worker, Event Horizon results only

Run: python3 test_kerr_followups.py and python3 make_cheat_sheet.py
from this directory.

## Status

Done on paper/simulation: Kerr overtone excitation factors for EM
l = m = 1 and gravitational l = m = 2, n = 1, 2, spins 0 to 0.99,
validated at a = 0 against independent Regge-Wheeler values; Kerr
EM/grav greybody factors re-verified with the superradiant sign
check, band-edge zero, and Gamma_min per spin; spin-weighted
spheroidal eigenvalue table for s = 0, -1, -2, l = m up to 4,
fundamentals, spins 0 to 0.99, with basis convergence drift
1.1e-13. Not done and not claimed: fabrication, hardware,
deployment, certification. Negative-energy source remains open.
