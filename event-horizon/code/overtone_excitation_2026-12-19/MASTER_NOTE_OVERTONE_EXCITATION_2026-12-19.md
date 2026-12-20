# Master note — overtone excitation factors (2026-12-19)

For fold-in to MASTER_FILE_COMPLETE.md by the parent batch. Master file
not edited in this package; nothing uploaded to Drive/GitHub here.

New: excitation factors B_n for overtones n = 1, 2 (fundamental n = 0
recomputed as validation), same Berti-Leaver normalization and tortoise
phase convention as EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19.
Method: complex-scaled contour norm integral,
B_n = i A_out^2 / integral_contour mu (dQ/domega) R^2 dx, because
direct A_in extraction is exponentially ill-conditioned for overtones
(double-precision direct attempt gave A_in ~ 1e32 instead of 0 for
scalar l = 1, n = 2; abandoned, not reported).

Schwarzschild (omega M from overtones package; scalar l = 2 overtones
refined with same Leaver solver):

- scalar l = 1: B_0 = -0.15067047 + 0.02281448i (|B| 0.15238796),
  B_1 = +0.02896600 + 0.18882132i (0.19103015),
  B_2 = +0.09351452 - 0.08773398i (0.12822721)
- scalar l = 2: B_0 = +0.11935472 + 0.01342848i (0.12010776),
  B_1 = +0.03552015 - 0.26427171i (0.26664811),
  B_2 = -0.28608203 + 0.04591831i (0.28974371)
- grav l = 2: B_0 = +0.12690238 + 0.02031510i (0.12851816),
  B_1 = +0.04768222 - 0.22375417i (0.22877832),
  B_2 = -0.19028776 + 0.01574521i (0.19093806)

Kerr scalar l = m = 1, n = 1, 2 (fundamental is a separate package,
not touched):

- a/M = 0.0: B_1 = +0.02896590 + 0.18882127i (0.19103009),
  B_2 = +0.09351444 - 0.08773495i (0.12822782)
- a/M = 0.6: B_1 = -0.10941140 + 0.26917574i (0.29056227),
  B_2 = +0.29959512 + 0.01522204i (0.29998158)
- a/M = 0.9: B_1 = -0.29896111 + 0.03434370i (0.30092729),
  B_2 = -0.03492190 + 0.43284719i (0.43425364)

Trend: |B_1| > |B_0| in every Schwarzschild family; n = 2 turns down
for scalar l = 1 and grav l = 2, keeps growing for scalar l = 2; no
monotonic low-n explosion. Kerr scalar |B_n| grows with spin at both
overtones; a/M = 0.9, n = 2 is the largest in the table (0.434).

Validation: n = 0 vs fundamental package <= 5e-8; Kerr a = 0 vs
Schwarzschild scalar l = 1 <= 1e-6; convergence in h / contour width /
tail / theta <= 1.8e-5 worst case, typically a few e-6. Tests 15/15
PASS. Limits: n <= 2, Kerr scalar only, a/M <= 0.9 validated,
double precision. Paper/simulation only; negative-energy source open;
manufacturing closed; WB-001 untouched; forks sensors only.
