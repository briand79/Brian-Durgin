# TF-002 Fork Tuning — EM s=±1 Mode Extension

Brian Durgin · 2026-12-19 · **Paper / simulation only.** Nothing posted, no video.
Negative-energy source remains **open (HOLD_SOURCE_OPEN)**; manufacturing remains **closed**.
Forks are **SENSORS ONLY** (Amendment S-1). No design change, no formula change.

## What this adds
The fork tuning tables of record cover WB-001 (scalar l=2), WB-4 (scalar
l=m=1) and WB-5 (grav l=m=2). This package adds the **EM s=±1, l=m=1** QNM
family (values from `EVENT_HORIZON_TEUKOLSKY_EM_2026-12-19`, Leaver,
isospectral s=±1) to the same dial law:

f = Re(ω)·32,311 / M(sun) Hz,   γ = |Im(ω)|·32,311 / M(sun),   Q = Re(ω) / 2|Im(ω)|

## Results — 440 Hz fork selects (EM)
| a/M | ωM | M (M sun) | γ (Hz) | Q | τ (ms) |
|---|---|---|---|---|---|
| 0.00 | 0.248263 − 0.092488i | 18.231 | 163.92 | 1.342 | 0.971 |
| 0.30 | 0.271885 − 0.090535i | 19.966 | 146.52 | 1.502 | 1.086 |
| 0.60 | 0.308545 − 0.085332i | 22.658 | 121.69 | 1.808 | 1.308 |
| 0.90 | 0.387581 − 0.065625i | 28.462 | 74.50 | 2.953 | 2.136 |
| 0.99 | 0.463399 − 0.031292i | 34.029 | 29.71 | 7.404 | 5.357 |

## Results — fixed mass 35.48 M(sun)
| a/M | f EM (Hz) | γ (Hz) | tine (mm) |
|---|---|---|---|
| 0.00 | 226.09 | 84.23 | 446.28 |
| 0.30 | 247.60 | 82.45 | 426.45 |
| 0.60 | 280.99 | 77.71 | 400.31 |
| 0.90 | 352.96 | 59.76 | 357.17 |
| 0.99 | 422.01 | 28.50 | 326.65 |

Tine law unchanged from the rerun of record: f₁ = 818.7·t/L², t = 55 mm
(319.93 mm at 440 Hz). Fork linewidth at Q_fork = 2000 is 0.22 Hz at
440 Hz — never the limiting factor.

## Three-mode reading (new)
- f(EM)/f(scalar WB-4) = 0.8475 / 0.8493 / 0.8564 / 0.8864 / 0.9392 at
  a/M = 0 / 0.3 / 0.6 / 0.9 / 0.99 — EM always below scalar, gap narrows
  with spin.
- f(EM)/f(grav WB-5) = 0.6644 → 0.5321 — EM always well below grav.
- At 35.48 M(sun): EM–grav separation 114–371 Hz **always exceeds** the EM
  linewidth γ (28–84 Hz) — cleanly resolvable.
- **Honest limit:** EM–scalar separation is only 27–47 Hz, **smaller than
  γ_EM at every spin except near a=0.99** (27.3 Hz vs 28.5 Hz — still
  comparable). Frequency alone does not cleanly separate the EM line from
  the scalar line; a sensor read needs amplitude/phase information too.
  The three-mode fork set helps, but it does not by itself break the
  EM/scalar overlap.

## Honest limits
Vacuum Kerr test-field EM QNMs only (fundamental n=0, l=m=1); no plasma,
no engine coupling. Dial law and fork constants are exactly those of the
fork tuning rerun of record — nothing re-derived, nothing redesigned.

## Files
- `fork_tuning_em.py` — tables (actual commands, no placeholders)
- `test_fork_tuning_em.py` — **tests 6/6 PASS**
- `make_cheat_sheet.py`, `CHEAT_SHEET_FORK_TUNING_EM_2026-12-19.png` (eye-checked)
- `MASTER_NOTE_FORK_TUNING_EM_2026-12-19.md` — note for master file (master not edited)
