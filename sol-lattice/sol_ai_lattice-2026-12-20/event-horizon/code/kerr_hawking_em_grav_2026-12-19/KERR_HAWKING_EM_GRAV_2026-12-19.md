# Kerr Hawking Emission Power — EM s=±1 and Gravitational s=±2

Brian Durgin · 2026-12-19 · **Paper / simulation only.** Nothing posted, no video.
Negative-energy source remains **open (HOLD_SOURCE_OPEN)**; manufacturing remains **closed**.
Standard physics tooling; moves no Event Horizon formula or design, and is
**not** a negative-energy source — Hawking emission carries energy away from
the hole, it does not supply the negative-energy density the bubble needs.

## Method
Greybody factors Γ(ω) from the existing validated solvers, reused unchanged:
the Teukolsky amplitude machinery of
`EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19` (spin-weighted
spheroidal eigenvalues, Sasaki–Nakamura-style flux factors) for Kerr, and the
Regge–Wheeler shooting solver of
`EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19` for Schwarzschild.
Power per mode family, M = 1:

P = (1/2π) ∫ Γ(ω) · ω / (exp((ω − mΩ_H)/T_H) − 1) dω,
T_H = √(1−a²) / (4π r₊),  Ω_H = a / (2 r₊).

Schwarzschild totals sum l to 6 with (2l+1) m-degeneracy. Kerr values are
the **dominant corotating mode only** (EM l=m=1, grav l=m=2) — see limits.

## Validation
- Kerr solver at a=0 reproduces the Schwarzschild Γ for EM l=1 and grav l=2
  to < 2×10⁻³ at ω = 0.1, 0.3, 0.5 (most points agree to 4 decimals).
- Schwarzschild scalar total from this pipeline: **7.4380×10⁻⁵ /M²**,
  reproducing the record one-scalar value 7.4382×10⁻⁵ /M² to 0.002%.
- Zero-spin mode share: the EM l=m=1 mode alone is 33% of the EM total and
  the grav l=m=2 mode 20% of the grav total — matching the 1/(2l+1)
  m-degeneracy share once higher-l contributions are counted.

## Results — Schwarzschild totals (all l, all m), P in 1/M²
| family | total P |
|---|---|
| scalar s=0 (one field) | 7.4380e-5 |
| EM s=±1 | 1.6819e-5 |
| grav s=±2 | 1.9184e-6 |

Ordering scalar > EM > grav is the standard Page hierarchy.

## Results — Kerr dominant corotating mode, P in 1/M²
| a/M | T_H | EM l=m=1 | grav l=m=2 |
|---|---|---|---|
| 0.00 | 0.03979 | 5.5157e-6 | 3.7867e-7 |
| 0.50 | 0.03693 | 4.6682e-5 | 3.0198e-5 |
| 0.90 | 0.02416 | 2.5133e-4 | 1.7233e-3 |
| 0.99 | 0.00984 | 4.5750e-4 | 1.3387e-2 |

Reading: T_H falls with spin, yet the corotating-mode power **rises** —
EM ×83 and grav ×35,353 from a=0 to a=0.99 for the mode alone — because the
occupation factor is shifted by mΩ_H and Γ goes negative (superradiant
amplification) inside 0 < ω < mΩ_H. At a=0.99 the single grav corotating
mode alone emits ~7× the **entire** Schwarzschild grav total. Spectrum
peaks move up with spin (EM 0.24 → 0.42; grav 0.38 → 0.86).

## Honest limits
- Kerr numbers are dominant-mode values, **not Kerr totals**: m<l and
  counter-rotating modes and higher l are not summed. A full Kerr total
  needs the m-resolved greybody grid — named as a follow-on, not claimed.
- Near-extremal values are the most model-sensitive (T_H → 0 while the
  mΩ_H shift stays finite); treat the a=0.99 row as order-of-magnitude
  robust, digits as computed.
- Vacuum Kerr test fields only; no plasma, no back-reaction, no coupling
  to the engine, rings or crystals.

## Files
- `kerr_hawking_em_grav.py` — solver (actual commands, no placeholders)
- `test_kerr_hawking_em_grav.py` — **tests 6/6 PASS**
- `make_cheat_sheet.py`, `CHEAT_SHEET_KERR_HAWKING_EM_GRAV_2026-12-19.png` (eye-checked)
- `MASTER_NOTE_KERR_HAWKING_EM_GRAV_2026-12-19.md` — note for master file (master not edited)
