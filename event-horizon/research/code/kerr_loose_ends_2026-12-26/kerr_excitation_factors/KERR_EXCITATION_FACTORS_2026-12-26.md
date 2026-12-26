# Kerr Excitation Factors — Completion of the Four Record Modes

Brian Durgin · 2026-12-26 · **Paper / simulation only.** Nothing posted, no video.
Negative-energy source remains **open (HOLD_SOURCE_OPEN)**; manufacturing remains **closed**.
Standard physics tooling; moves no Event Horizon formula or design, and is
**not** a negative-energy source.

## What this closes
The 2026-12-19 Kerr excitation package
(`EVENT_HORIZON_KERR_EXCITATION_2026-12-19`) computed Kerr excitation
factors for two of the four Schwarzschild record modes — scalar l=m=1 and
gravitational l=m=2 — and named the rest as not computed. This package
completes the set: **scalar l=m=2** and **electromagnetic l=m=1** are new,
and scalar l=m=1 / grav l=m=2 are recomputed through the same pipeline as
controls. All four fundamental modes now have B at
a/M = 0, 0.3, 0.6, 0.9, 0.99.

## Method
Built directly on the 2026-12-19 machinery (`kerr_excitation.py`,
unmodified): Teukolsky amplitudes by Riccati integration with horizon and
infinity series boundary data. Frequencies are not taken from tables here;
each QNM frequency is **solved** as the root A_in(ω) = 0 by secant
continuation in spin from the Schwarzschild root (path steps of 0.1,
refined to 0.94 / 0.97 / 0.985 near extremality, where the gravitational
fundamental's damping falls steeply and a coarse step jumps branches).
B = [A_out / (2ω)] / (dA_in/dω), Richardson-extrapolated central
differences, as in the record.

Conventions (identical to the record):
- Scalar s=0: B reported directly; at a=0 the code variable is exactly
  the Regge–Wheeler ψ of the Schwarzschild package.
- Gravitational s=−2: Sasaki–Nakamura B, B = B_T · c0/(16ω⁴),
  c0 = λ(λ+2) − 12iω − 12aω(aω−m); raw B_T tabulated in the JSON.
- Electromagnetic s=−1: **new conversion**, B = B_T · β/(4ω²) with the
  Teukolsky–Starobinsky constant β² = λ² + 4amω − 4a²ω² (β → +2 at a=0,
  where the factor reduces to 1/(2ω²)). Its modulus is the same β that
  enters the record's s=−1 flux factor, |conversion|² = β²/(16ω⁴);
  raw B_T is tabulated in the JSON so either convention can be recovered.

## Controls (before any new number)
- a=0 frequencies: secant-solved roots match the record's tabulated
  Schwarzschild frequencies to ≤ 1.2e-7 (grav) and ≤ 7e-8 (scalar l=1).
- a=0 factors reproduce the Schwarzschild record: scalar l=1
  −0.15067047 + 0.02281444i, scalar l=2 +0.11935476 + 0.01342845i,
  grav l=2 +0.12690236 + 0.02031510i to < 1e-5; EM l=1
  −0.16140234 + 0.01185967i to 1.2e-5 after conversion.
- Scalar l=m=1 and grav l=m=2 at every spin reproduce the 2026-12-19
  Kerr package (frequencies to < 1e-6, B to < 1e-4; typical 4e-6).
- |A_in| at the solved roots ≤ 5e-7 (grav a=0; ≤ 5e-10 elsewhere).

## Results — excitation factors B (fundamental modes)
Scalar s=0, l=m=1:
| a/M | ω M | B | |B| |
|---|---|---|---|
| 0.00 | 0.2929362040 − 0.0976599915i | −0.150670 + 0.022813i | 0.152387 |
| 0.30 | 0.3201264434 − 0.0966912957i | −0.151822 − 0.002976i | 0.151852 |
| 0.60 | 0.3602846908 − 0.0922424857i | −0.138212 − 0.048256i | 0.146394 |
| 0.90 | 0.4372338081 − 0.0718481321i | −0.036237 − 0.103802i | 0.109945 |
| 0.99 | 0.4934232838 − 0.0367119850i | +0.029255 − 0.027549i | 0.040184 |

Scalar s=0, l=m=2 (new):
| a/M | ω M | B | |B| |
|---|---|---|---|
| 0.00 | 0.4836438718 − 0.0967587761i | +0.119355 + 0.013428i | 0.120108 |
| 0.30 | 0.5369791720 − 0.0958385369i | +0.107021 + 0.052948i | 0.119403 |
| 0.60 | 0.6173637080 − 0.0912453958i | +0.050205 + 0.102894i | 0.114489 |
| 0.90 | 0.7816382887 − 0.0692893119i | −0.083776 − 0.000236i | 0.083777 |
| 0.99 | 0.9280281690 − 0.0310633689i | +0.026273 + 0.011139i | 0.028536 |

Electromagnetic s=−1, l=m=1 (new; converted convention, B_T in JSON):
| a/M | ω M | B | |B| |
|---|---|---|---|
| 0.00 | 0.2482636973 − 0.0924883588i | −0.161407 + 0.011849i | 0.161841 |
| 0.30 | 0.2718853374 − 0.0905350237i | −0.160316 − 0.017251i | 0.161242 |
| 0.60 | 0.3085453520 − 0.0853322957i | −0.140846 − 0.068706i | 0.156710 |
| 0.90 | 0.3875811156 − 0.0656248043i | −0.002475 − 0.122957i | 0.122982 |
| 0.99 | 0.4633987711 − 0.0312924130i | +0.042473 + 0.016723i | 0.045646 |

Gravitational s=−2, l=m=2 (Sasaki–Nakamura; control mode):
| a/M | ω M | B | |B| |
|---|---|---|---|
| 0.00 | 0.3736717953 − 0.0889623586i | +0.126901 + 0.020315i | 0.128517 |
| 0.30 | 0.4195266494 − 0.0877292936i | +0.105900 + 0.055366i | 0.119499 |
| 0.60 | 0.4940447669 − 0.0837652058i | +0.049688 + 0.096742i | 0.108756 |
| 0.90 | 0.6716142636 − 0.0648692250i | −0.098710 − 0.021699i | 0.101067 |
| 0.99 | 0.8708926594 − 0.0293904235i | −0.048050 + 0.032943i | 0.058259 |

Reading: for all four fundamental modes |B| falls monotonically with
spin — by ×3.8 (scalar l=1), ×4.2 (scalar l=2), ×3.5 (EM l=1) and ×2.2
(grav l=2) between a/M = 0 and 0.99 — while the phase rotates steadily.
The fundamental modes become intrinsically harder to excite toward
extremality. B is source-independent; any source overlap multiplies it.

## Honest limits
- Fundamental modes only, corotating m = l only; no overtones, no
  counter-rotating modes, a/M > 0.99 not computed.
- Accuracy ~1e-5 in B (the record's own convergence spread for this
  machinery); EM a=0 conversion anchor agrees to 1.2e-5. The EM
  conversion's spin dependence follows the Teukolsky–Starobinsky form
  stated above — anchored exactly at a=0, not independently benchmarked
  at a > 0; B_T is tabulated so the raw convention is recoverable.
- Phase of B follows the record's tortoise convention; shifting x by a
  constant δ multiplies B by exp(−2iωδ).

## Files
- `kerr_excitation_extended.py` — solver (actual commands, no placeholders)
- `compute_results.py` — builds `RESULTS_2026-12-26.json`
- `test_kerr_excitation_extended.py` — **tests 5/5 PASS**, this build only
- Master file not edited; no GitHub push, no Drive upload.
