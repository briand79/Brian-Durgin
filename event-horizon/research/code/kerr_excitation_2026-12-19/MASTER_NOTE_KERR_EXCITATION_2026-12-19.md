# Master note — Kerr excitation factors B (2026-12-19)

For insertion after the excitation/greybody block in
MASTER_FILE_COMPLETE.md on Brian's order. Master file not edited in
this package to avoid collision with parallel work.

Kerr excitation factors B = [A_out/(2 omega)]/(dA_in/domega),
fundamental modes, a/M = 0, 0.3, 0.6, 0.9, 0.99, tests 26/26 PASS.
Tortoise x = r + (2 r_+/(r_+ - r_-)) ln((r - r_+)/2)
- (2 r_-/(r_+ - r_-)) ln((r - r_-)/2), reducing to the Schwarzschild
package convention at a = 0.

- Scalar s = 0, l = m = 1: B = -0.150670 + 0.022814i (a/M = 0),
  -0.151822 - 0.002976i (0.3), -0.138212 - 0.048256i (0.6),
  -0.036237 - 0.103802i (0.9), +0.029255 - 0.027549i (0.99).
  |B| falls 0.152387 to 0.040184.
- Gravitational s = -2, l = m = 2, Sasaki-Nakamura convention
  B = B_Teukolsky c0/(16 omega^4),
  c0 = lambda(lambda + 2) - 12 i omega - 12 a omega (a omega - m):
  B = +0.126902 + 0.020315i (a/M = 0), +0.105901 + 0.055368i (0.3),
  +0.049685 + 0.096747i (0.6), -0.098707 - 0.021696i (0.9),
  -0.048050 + 0.032944i (0.99). |B| falls 0.128518 to 0.058259.
  Raw Teukolsky B_T tabulated in the paper for conversion.
- a/M = 0 rows reproduce the Schwarzschild excitation package to
  9e-7 (scalar) and 7e-7 (gravitational). Accuracy about 1e-5.
  Fundamental modes only; no overtones or EM.
Paper/simulation only, source open, manufacturing closed.
Package: EVENT_HORIZON_KERR_EXCITATION_2026-12-19.
