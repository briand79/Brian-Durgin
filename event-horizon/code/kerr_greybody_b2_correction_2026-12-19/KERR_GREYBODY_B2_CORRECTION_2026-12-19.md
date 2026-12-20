# Event Horizon — Kerr Greybody b2 Correction Rerun (2026-12-19 evening)

Brian Durgin design record. Code written under Brian's orders, open
source under his name. Paper/simulation only. Negative-energy source
open. Manufacturing closed. Nothing posted.

## What was wrong

In EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19, the Kerr scalar
l=m=1 greybody extraction used the asymptotic-series coefficient

  b2 = (2 a^2 q - 2 a m omega - lambda) / (2 q),  q = +/- i omega

The checked coefficient (overtone-excitation package,
test_kerr_series_second_coefficient) is

  b2 = (-2 a m omega - lambda) / (2 q)

so the prior b2 was off by exactly +a^2. a=0 was unaffected.
This flag was recorded in the master fold-in but was not in the
17:29 delivery message to Brian; this rerun closes it.

## Correction rerun — Gamma, scalar l=m=1

| a/M | omega | prior Gamma | corrected Gamma | change |
|---|---|---|---|---|
| 0.0 | 0.05-0.5 | (all rows) | identical | 0 |
| 0.5 | 0.05 | -2.01049e-5 | -2.01118e-5 | +0.034% in magnitude |
| 0.5 | 0.1 | -8.85998e-5 | -8.86167e-5 | +0.019% |
| 0.5 | 0.2 | 0.00422831 | 0.00422845 | +0.003% |
| 0.5 | 0.3 | 0.163569 | 0.163569 | -0.0003% |
| 0.5 | 0.5 | 0.992515 | 0.992514 | -0.00005% |
| 0.9 | 0.05 | -3.87066e-5 | -3.87490e-5 | +0.110% in magnitude |
| 0.9 | 0.1 | -0.000249420 | -0.000249573 | +0.061% |
| 0.9 | 0.2 | -0.00134401 | -0.00134412 | +0.008% |
| 0.9 | 0.3 | -0.00134146 | -0.00134137 | -0.007% |
| 0.9 | 0.5 | 0.932797 | 0.932811 | +0.002% |

Largest shift: 0.11% (a/M=0.9, omega=0.05). No sign changes.
Gamma < 0 exactly in the superradiant band omega < m Omega_H still
holds; every conclusion in the prior package stands. Superradiance
is rotational-energy extraction, not a negative-energy source.

Corrected code: excitation_greybody_corrected.py (one-line change,
marked). Prior package not silently overwritten — filing this
correction to Drive EVENT HORIZON + GitHub is Brian's call.
