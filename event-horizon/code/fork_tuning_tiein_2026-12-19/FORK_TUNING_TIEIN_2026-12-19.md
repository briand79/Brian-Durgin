# TF-002 Fork Tuning Tie-In — WB-001 / WB-4 / WB-5

Brian Durgin, 2026-12-19. Paper/simulation only. Manufacturing closed.
Negative-energy source open. **TF-002 forks are sensors only** (Amendment
S-1): this tie-in moves information, not energy. No negative energy, no
power supply, no throat formation, no design change.

## Law

```
f = Re(ω) · c³/(2πGM) ,   c³/(2πGM☉) = 32,311 Hz
γ = |Im(ω)| · c³/(2πGM) ,   Q = Re(ω)/(2|Im(ω)|) ,   τ = 1/(2πγ)
M☉ selected by a fork = Re(ω) · 32,311 / f_fork
tine: f₁ = 818.7 · t/L²  (Ti-6Al-4V, SI; t = 55 mm → L = 320 mm at 440 Hz)
coupling: C(δ) = γ²/(δ²+γ²)
```

Inputs are the filed values: WB-001 scalar l=2 (Leaver precision),
WB-4 scalar l=m=1 Kerr (Leaver table), WB-5 gravitational s=±2 l=m=2
(Schwarzschild exact; a/M=0.9 ~4×10⁻³ off published, a/M=0.99 seeded —
those two rows are trend, not precision).

## One 440 Hz fork selects a different mass per mode and spin

| mode | a/M | M selected (M☉) | γ (Hz) | Q |
|---|---|---|---|---|
| WB-001 scalar l=2 | 0 | 35.516 | 88.03 | 2.499 |
| WB-4 scalar l=m=1 | 0 | 21.511 | 146.69 | 1.500 |
| WB-4 | 0.3 | 23.508 | 132.90 | 1.655 |
| WB-4 | 0.6 | 26.457 | 112.65 | 1.953 |
| WB-4 | 0.9 | 32.108 | 72.30 | 3.043 |
| WB-4 | 0.99 | 36.234 | 32.74 | 6.720 |
| WB-5 grav l=m=2 | 0 | 27.440 | 104.75 | 2.100 |
| WB-5 | 0.3 | 30.823 | 92.06 | 2.390 |
| WB-5 | 0.6 | 36.361 | 74.78 | 2.942 |
| WB-5 | 0.9 | 49.585 | 42.72 | 5.150 |
| WB-5 | 0.99 | 64.213 | 14.92 | 14.742 |

Spec check: WB-001 at 440 Hz gives 35.516 M☉, γ = 88.0 Hz, τ = 1.81 ms,
Q = 2.50 — the Rev C design point (35.48 M☉ from WKB-3) reproduced; the
0.1% shift is the Leaver precision upgrade, not a redesign.

## At fixed mass 35.48 M☉ the modes separate

WB-001 rings 440.5 Hz; WB-4 rings 266.8 Hz (a=0) rising to 449.4 Hz
(a/M=0.99); WB-5 rings 340.3 Hz rising to 796.3 Hz. One fork at one
frequency cannot tell mass from spin — that degeneracy is exact in the
dial law. **Two modes break it:** the ratio f(WB-5)/f(WB-4) cancels mass
and reads spin alone: 1.2756 (a=0), 1.3112 (0.3), 1.3743 (0.6),
1.5443 (0.9), 1.7722 (0.99). Twin forks, one per mode, are a spin meter;
either fork alone is only a mass-spin dial. That is the sensor job.

## Lock budget, generalised

Fork Q ≥ 2000 → linewidth 0.22 Hz at 440 Hz, at least 68× narrower than
every γ in the table (narrowest: WB-5 a/M=0.99, γ = 14.9 Hz). The fork
is never the precision limit. C ≥ 0.99 needs |δ| ≤ 0.1005γ: ±8.9 Hz at
the WB-001 design point (spec servo ±5 Hz, C = 0.9968, holds), tightening
to ±1.5 Hz at WB-5 a/M=0.99 — inside tip-mass shuttle authority (±5.8 Hz)
but the tightest row sets the servo spec if near-extremal sensing is wanted.

## Honest limits

Sensors only. QNM tones select mass/spin on paper; no coupling channel,
energy transfer, or lock-on to a real hole is claimed or priced here
(lock-on study: information, not energy). WB-5 high-spin rows carry
their filed errors. Fork geometry unchanged from Rev C; trim absorbs
Timoshenko correction as specified. Tests 8/8 PASS.
