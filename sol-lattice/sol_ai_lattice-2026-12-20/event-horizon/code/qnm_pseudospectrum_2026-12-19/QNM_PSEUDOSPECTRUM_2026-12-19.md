# QNM Spectral Stability — Bounded Perturbation Study (Pseudospectrum Check)

Brian Durgin · 2026-12-19 · **Paper / simulation only.** Nothing posted, no video.
Negative-energy source remains **open (HOLD_SOURCE_OPEN)**; manufacturing remains **closed**.
Standard physics tooling; moves no formula or design.

## Question
The QNM tables (WB-001/WB-4/WB-5, overtones, EM) are only worth trusting if
small errors in the potential do not move them much. The QNM operator is
non-normal, and the literature (Jaramillo and others) shows overtones are
spectrally unstable while the fundamental is comparatively stable. This
package measures that **on our own numbers**, Schwarzschild scalar l=1, 2.

## Method — two independent probes
1. **Pole tracking (fundamental).** The validated shooting solver of
   `EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19`, with the
   Regge–Wheeler potential perturbed by δV = ε·V_peak·bump(x). Three bump
   families: peak (sech²(x/2) at the barrier), outer (sech²((x−8)/3)),
   ripple (sin(2x)·exp(−x²/50)). The pole is the zero of A_in(ω), found by
   secant; unperturbed poles recover the record values to < 2×10⁻⁵ with
   |A_in| < 6×10⁻¹¹.
2. **Time-domain fit sensitivity (overtones).** FDTD evolution of the
   perturbed potential (WB-001 solver form), then fixed-frequency
   three-mode + Price-tail fits (window t = 30–90, the overtone-fit
   machinery of record). Overtone **poles** are not re-tracked by shooting —
   see limits; what is measured is how much overtone content a fit can
   still assign under perturbation, plus the shallowness of the fit's
   RMS surface around the true overtone.

## Results — fundamental pole shifts
Shift is **linear** in ε (ε = 0.01 shift ≈ 5× the ε = 0.002 shift, ratio
3.5–6.5 across rows). Sensitivity κ = |Δω|/ε:

| l | bump | κ at ε=0.01 | shift at ε=0.05 |
|---|---|---|---|
| 1 | peak | 0.087 | 0.00433 |
| 1 | outer | 0.200 | 0.00915 |
| 1 | ripple | ~0.000 | 0.00001 |
| 2 | peak | 0.148 | 0.00739 |
| 2 | outer | 0.161 | 0.00869 |
| 2 | ripple | ~0.000 | 0.00002 |

Worst case: at ε = 0.01 (a 1%-of-peak potential error) the fundamental
moves ≤ 0.0021, under 1% of |ω|. **The fundamental is spectrally stable at
the level of our tables' quoted digits.**

## Results — overtone fit sensitivity (l=1, peak bump)
| ε | fit rel. RMS | \|A₀\| (n=0) | \|A₁\| (n=1) | \|A₂\| (n=2) |
|---|---|---|---|---|
| 0 | 0.0009 | 0.3175 | 0.3300 | 0.2308 |
| 0.01 | 0.0011 | — | 0.306 (−7%) | 0.193 (−17%) |
| 0.05 | 0.0061 | 0.3175 (0%) | 0.2188 (−34%) | 0.0918 (−60%) |

The fundamental amplitude is unchanged to four decimals while the overtone
amplitudes swing by tens of percent. Fit-quality profile: moving the
assumed n=1 overtone by ±0.02 in Re or Im changes the fit RMS by factors
0.49–2.04 — the minimum is **shallow and asymmetric**, so time-domain fits
pin the overtone only at the ±0.02–0.05 level even with no perturbation.

## Verdict
- **Fundamentals (all families' n=0 rows): trust them** — pole shifts under
  realistic potential errors are below the tables' precision.
- **Overtone frequencies** from the Leaver solver stand as computed, but
  **overtone amplitudes/excitation factors carry large systematic
  uncertainty**, growing with n. Any downstream use (fork overtone dials,
  early-ringdown fits) must carry that caveat.
- This is the known pseudospectrum instability, reproduced on our own
  pipeline; it changes no design and no headline fundamental number.

## Honest limits
- Bounded study, **not** a full ε-pseudospectrum contour computation:
  no resolvent-norm contours in the complex plane are claimed.
- Overtone poles were not re-tracked under perturbation: the shooting
  basis (asymptotic 1/r series) loses the deep overtones (|Im ω| ≳ 0.3),
  which is itself consistent with their fragility, but the overtone
  numbers above are fit-sensitivity measurements, not pole shifts.
- Bumps are smooth and localised; sharp or near-horizon perturbations
  can do worse. Scalar Schwarzschild only; Kerr/EM/grav not probed here.

## Files
- `qnm_pseudospectrum.py` — solver (actual commands, no placeholders)
- `test_qnm_pseudospectrum.py` — **tests 5/5 PASS**
- `make_cheat_sheet.py`, `CHEAT_SHEET_QNM_PSEUDOSPECTRUM_2026-12-19.png` (eye-checked)
- `MASTER_NOTE_QNM_PSEUDOSPECTRUM_2026-12-19.md` — note for master file (master not edited)
