# TF-002 Fork Tuning Rerun — fixed WB-5 values

Brian Durgin, 2026-12-19. Paper/simulation only. Manufacturing closed.
Negative-energy source open. **TF-002 forks are sensors only** (Amendment
S-1). This rerun supersedes the WB-5 rows of
EVENT_HORIZON_FORK_TUNING_TIEIN_2026-12-19, which used the pre-fix WB-5
solver values. WB-001 and WB-4 rows are unchanged.

## What changed

WB-5 inputs are now the high-spin-fix Leaver values
(EVENT_HORIZON_WB5_HIGH_SPIN_FIX_2026-12-19), matching the published
table to <6e-7 at every spin. Stale values are kept in code as
WB5_STALE for the supersession test only.

| a/M | ωM fixed | M at 440 Hz (M☉) | stale M | shift |
|---|---|---|---|---|
| 0.00 | 0.3736716844 − 0.0889623157i | 27.440 | 27.440 | 0.000 |
| 0.30 | 0.4195266818 − 0.0877292719i | 30.808 | 30.823 | −0.015 |
| 0.60 | 0.4940447818 − 0.0837652022i | 36.280 | 36.361 | −0.082 |
| 0.90 | 0.6716142721 − 0.0648692359i | 49.319 | 49.585 | −0.266 |
| 0.99 | 0.8708926587 − 0.0293904242i | 63.953 | 64.213 | −0.259 |

## Law

```
f = Re(ω) · 32,311/M☉ Hz ,  γ = |Im(ω)| · 32,311/M☉ Hz
Q = Re(ω)/(2|Im(ω)|) ,  M selected = Re(ω) · 32,311/f_fork
tine f1 = 818.7 t/L² ,  coupling C(δ) = γ²/(δ²+γ²)
```

## One 440 Hz fork selects

| mode | a/M | M (M☉) | γ (Hz) | Q |
|---|---|---|---|---|
| WB-001 scalar l=2 | 0 | 35.516 | 88.03 | 2.499 |
| WB-4 scalar l=m=1 | 0 | 21.511 | 146.69 | 1.500 |
| WB-4 | 0.3 | 23.508 | 132.90 | 1.655 |
| WB-4 | 0.6 | 26.457 | 112.65 | 1.953 |
| WB-4 | 0.9 | 32.108 | 72.30 | 3.043 |
| WB-4 | 0.99 | 36.234 | 32.74 | 6.720 |
| WB-5 grav l=m=2 | 0 | 27.440 | 104.75 | 2.100 |
| WB-5 | 0.3 | 30.808 | 92.01 | 2.391 |
| WB-5 | 0.6 | 36.280 | 74.60 | 2.949 |
| WB-5 | 0.9 | 49.319 | 42.50 | 5.177 |
| WB-5 | 0.99 | 63.953 | 14.85 | 14.816 |

At fixed 35.48 M☉, WB-5 rings 340.3 Hz (a=0) rising to 793.1 Hz
(a/M=0.99; stale 796.3 Hz). Ratio f(WB-5)/f(WB-4) cancels mass, reads
spin alone: 1.2756, 1.3105, 1.3713, 1.5361, 1.7650 (stale high-spin
1.5443, 1.7722). Twin forks = spin meter; one fork = mass-spin dial.

## Lock budget

Fork linewidth 0.22 Hz at 440 Hz is at least 67× narrower than every γ
(narrowest WB-5 a/M=0.99, γ=14.85 Hz) — never the limit. C≥0.99 needs
|δ|≤0.1005γ: ±8.9 Hz at WB-001 design point, tightening to ±1.5 Hz at
WB-5 a/M=0.99, inside shuttle authority.

## Honest limits

Sensors only, no energy transfer or lock-on claimed. Fundamental modes
only. No formula/design change. Tests 9/9 PASS, including a
supersession test pinning fixed WB-5 masses and ratios against stale.
