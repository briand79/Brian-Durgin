# Kerr Greybody Factors — Electromagnetic and Gravitational Modes

Brian Durgin · 2026-12-26 · **Paper / simulation only.** Nothing posted, no video.
Negative-energy source remains **open (HOLD_SOURCE_OPEN)**; manufacturing remains **closed**.
Standard physics tooling; moves no Event Horizon formula or design, and is
**not** a negative-energy source.

## What this closes
The 2026-12-19 record's Kerr greybody coverage was scalar s=0, l=m=1
only. This package tabulates Kerr greybody factors Γ(ω) for the
electromagnetic modes **l=m=1** and **l=m=2** (s=−1) and the
gravitational mode **l=m=2** (s=−2), at a/M = 0, 0.5, 0.9, 0.99 and
ω M = 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, using the record's validated
Teukolsky machinery of `EVENT_HORIZON_KERR_HAWKING_TOTALS_2026-12-19`
(Γ = flux_ratio / (1 + flux_ratio)) without modification.

## Controls (before any new number)
- a=0 rows reproduce the published Schwarzschild greybody table of the
  record: max abs error 2.0e-5 for both EM l=1 and grav l=2 over
  ω = 0.05…1.0 (the largest point is the record's own Γ(1.0) = 1.00002
  numerical overshoot); against the Regge–Wheeler solver directly the
  agreement is < 2e-3 everywhere (test tolerance; typical ≪).
- Schwarzschild absorption limits reproduced with the record's solver:
  σ_abs(0.005) = 51.96 against the low-ω limit 16πM² = 50.27
  (Γ_l0/ω² = 16.26 at ω = 0.0025, approaching 16);
  σ_abs(1.5) = 86.59 against the geometric limit 27πM² = 84.82.
  Per family at ω = 0.005: σ_abs(EM) = 1.7e-3 and σ_abs(grav) = 1.2e-8 —
  both vanish at low ω; only the scalar l=0 mode feeds the 16π limit.
- Internal cross-check: the flux-form Γ and the reflection-form
  Γ = 1 − (β²/256ω⁸)|Z_out/Z_in|² (grav) / (β²/16ω⁴) (EM) agree to
  ≤ 3.3e-4 for a/M ≤ 0.9 and ≤ 2.2e-3 at a/M = 0.99 (worst point:
  grav l=m=2, ω = 0.7, deep in the superradiant band, |Γ| ≈ 0.26, so
  ~0.8% relative). That spread is the near-extremal extraction
  uncertainty of this machinery and is carried as the error scale.

## Results — Γ(ω), EM s=−1, l=m=1
| a/M | 0.05 | 0.1 | 0.2 | 0.3 | 0.5 | 0.7 |
|---|---|---|---|---|---|---|
| 0.00 | 6.80240e-5 | 0.00197585 | 0.129974 | 0.825858 | 0.999538 | 0.999998 |
| 0.50 | −8.41451e-5 | −3.90187e-4 | 0.0204577 | 0.519708 | 0.998940 | 0.999998 |
| 0.90 | −1.67342e-4 | −0.00117533 | −0.00771794 | −0.00961493 | 0.994198 | 0.999999 |
| 0.99 | −1.83585e-4 | −0.00128411 | −0.00834116 | −0.0232753 | 0.968253 | 1.000000 |

## Results — Γ(ω), EM s=−1, l=m=2
| a/M | 0.05 | 0.1 | 0.2 | 0.3 | 0.5 | 0.7 |
|---|---|---|---|---|---|---|
| 0.00 | 1.67147e-9 | 1.88325e-7 | 5.24149e-5 | 0.00341939 | 0.785509 | 0.999451 |
| 0.50 | −7.77957e-9 | −2.05231e-7 | −4.11476e-6 | 4.00850e-5 | 0.119472 | 0.991926 |
| 0.90 | −2.81698e-8 | −7.66369e-7 | −1.88419e-5 | −1.15828e-4 | −0.00106378 | 0.079659 |
| 0.99 | −3.56767e-8 | −9.73048e-7 | −2.40067e-5 | −1.47729e-4 | −0.00135283 | −0.00539797 |

## Results — Γ(ω), grav s=−2, l=m=2
| a/M | 0.05 | 0.1 | 0.2 | 0.3 | 0.5 | 0.7 |
|---|---|---|---|---|---|---|
| 0.00 | 2.68741e-8 | 3.05523e-6 | 0.000867594 | 0.0547906 | 0.984515 | 0.999969 |
| 0.50 | −1.30410e-7 | −3.61828e-6 | −8.03018e-5 | 0.000859392 | 0.771683 | 0.999696 |
| 0.90 | −4.88427e-7 | −1.44626e-5 | −4.21599e-4 | −0.00304762 | −0.0367771 | 0.755285 |
| 0.99 | −6.23317e-7 | −1.86514e-5 | −5.54606e-4 | −0.00408030 | −0.0508214 | −0.258757 |

Reading: Γ < 0 exactly inside the superradiant band ω < mΩ_H and
positive outside it, at every spin (Ω_H = 0.134, 0.313, 0.434 per M at
a/M = 0.5, 0.9, 0.99). The l=m=2 modes stay superradiant across the
whole tabulated ω range at a/M = 0.99 (band edge mΩ_H = 0.868), and the
gravitational amplification deepens to Γ = −0.259 at ω = 0.7. Above the
band Γ recovers toward 1 as in Schwarzschild.

## Honest limits
- Corotating m = l modes only (EM l=m=1, l=m=2; grav l=m=2); no
  counter-rotating or m < l Kerr tables here, a/M > 0.99 not computed.
- Near-extremal digits carry the form-spread uncertainty above
  (≤ 2.2e-3 absolute at a/M = 0.99); signs and band structure are exact
  in the tests, magnitudes are as computed.
- Vacuum Kerr test fields only; no plasma, no back-reaction.

## Files
- `kerr_greybody_tables.py` — solver (actual commands, no placeholders)
- `compute_results.py` — builds `RESULTS_2026-12-26.json` (Γ in both
  flux and reflection forms, per-row form spread, a=0 controls)
- `test_kerr_greybody_tables.py` — **tests 6/6 PASS**, this build only
- Master file not edited; no GitHub push, no Drive upload.
