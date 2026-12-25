# Event Horizon — QNM Excitation Factors and Greybody Factors

Brian Durgin design record. Code written under Brian's orders, open source under his name.
Paper/simulation only. Negative-energy source open. Manufacturing closed.

Date: 2026-12-19. Units G = c = M = 1. Parallel to the overtones / s = ±1 /
ringdown work; master file not edited here to avoid collision.
Master note: MASTER_NOTE_EXCITATION_GREYBODY_2026-12-19.md in this package.

## Definitions

Radial equation in tortoise coordinate x = r + 2 ln(r/2 - 1):

psi'' + [omega^2 - V_l(r)] psi = 0,
V_l = (1 - 2/r) [ l(l+1)/r^2 + c/r^3 ]

c = +2 scalar, c = 0 electromagnetic, c = -6 gravitational (Regge-Wheeler).
Horizon-normalized solution psi ~ exp(-i omega x) at the horizon;
at infinity psi ~ A_in exp(-i omega x) + A_out exp(+i omega x).
Amplitudes are extracted by Wronskians against up/down basis solutions
carrying a 14-term asymptotic 1/r series, integrated by RK4.

Excitation factor (standard Berti-Leaver definition), at a QNM omega_n
where A_in(omega_n) = 0:

B = [ A_out / (2 omega) ] / (dA_in/domega)   evaluated at omega = omega_n

B is the intrinsic, source-independent part of a mode's ringdown
amplitude; the source overlap multiplies it. Phase of B depends on the
tortoise-coordinate convention stated above.

Greybody factor (real omega): Gamma_l(omega) = 1 / |A_in|^2, the
transmission probability through the potential barrier, with flux
identity |A_in|^2 - |A_out|^2 = 1. Extraction radius scales as
max(90, 45/omega) so low frequencies stay resolved.

## Excitation factors, Schwarzschild fundamental modes

Frequencies from the WB-4 / Leaver / WB-5 packages (a = 0 rows).

| mode | omega M | B | |B| |
|---|---|---|---|
| scalar l=1 | 0.2929361333 - 0.0976599889i | -0.15067047 + 0.02281444i | 0.15238796 |
| scalar l=2 | 0.4836438722 - 0.0967587760i | +0.11935476 + 0.01342845i | 0.12010779 |
| em l=1 | 0.2482633439 - 0.0924879783i | -0.16140234 + 0.01185967i | 0.16183747 |
| grav l=2 | 0.3736716844 - 0.0889623157i | +0.12690236 + 0.02031510i | 0.12851814 |

Checks: |A_in(omega_n)| <= 3.5e-6 at the tabulated frequencies (the em
row carries the largest value, from its rounded input frequency);
halving the RK4 step changes grav l=2 B by < 5e-7; derivative by
Richardson-extrapolated central differences.

## Greybody factors, Schwarzschild

Gamma at omega = 0.01 / 0.05 / 0.1 / 0.2 / 0.3 / 0.5 / 1.0
(from greybody_table()):

- scalar_l0: 0.0017143, 0.0593172, 0.324493, 0.908938, 0.993557, 0.999967, 1.00002
- scalar_l1: 1.90263e-8, 1.68963e-5, 0.000485591, 0.0343701, 0.522644, 0.997875, 1.00002
- scalar_l2: 3.37969e-14, 7.41801e-10, 8.33325e-8, 2.30086e-5, 0.00148985, 0.609508, 1.00002
- em_l1: 7.61394e-8, 6.80240e-5, 0.00197585, 0.129974, 0.825858, 0.999538, 1.00002
- grav_l2: 1.2172e-12, 2.68741e-8, 3.05524e-6, 0.000867594, 0.0547906, 0.984516, 1.00002

Gamma(1.0) = 1.00002 is a 1.6e-5 numerical overshoot above the exact
bound Gamma <= 1; reported as computed, not clipped.

Validation:
- Flux identity |A_in|^2 - |A_out|^2 = 1 to < 2e-3 across the table.
- Scalar l=0 low omega: Gamma/omega^2 = 16.26 at omega=0.0025,
  approaching the analytic 16 (absorption cross section -> horizon
  area 16 pi M^2). sigma_abs(0.005) = 51.96 vs 16 pi = 50.27.
- Scalar l=2 low omega: Gamma(0.025)/Gamma(0.0125) = 70.5,
  approaching the analytic 2^6 = 64 from above (log corrections).
- High omega: sigma_abs(1.5) = 86.59 vs geometric limit 27 pi = 84.82
  (l summed to 14), within 2.1%.

## Hawking scalar emission

dP/domega = sum_l (2l+1) Gamma_l(omega) omega / [2 pi (exp(8 pi omega) - 1)],
T_H = 1/(8 pi M). Integrated power for one massless scalar:

P = 7.4382e-5 / M^2, spectrum peak at omega M = 0.116.

## Kerr greybody, scalar l = m = 1 (superradiance)

Teukolsky s=0 radial equation integrated in Kerr tortoise coordinate,
lambda = A_lm + a^2 omega^2 - 2 a m omega, horizon wave number
k = omega - m Omega_H, Omega_H = a/(2 r_+). Gamma = 1 - |A_out/A_in|^2.

| a/M | Gamma(0.05) | Gamma(0.1) | Gamma(0.2) | Gamma(0.3) | Gamma(0.5) |
|---|---|---|---|---|---|
| 0.0 | 1.68913e-5 | 0.000485586 | 0.0343706 | 0.522647 | 0.997875 |
| 0.5 | -2.01049e-5 | -8.85998e-5 | 0.00422831 | 0.163569 | 0.992515 |
| 0.9 | -3.87066e-5 | -0.000249420 | -0.00134401 | -0.00134146 | 0.932797 |

Checks: a=0 row matches the Schwarzschild scalar l=1 greybody to
< 1e-4 (independent radial equation and extraction). Gamma < 0 exactly
in the superradiant band omega < m Omega_H (Omega_H = 0.134/M at
a/M=0.5, 0.313/M at a/M=0.9): reflected wave amplified, net absorption
negative. Above the band Gamma returns to positive and approaches 1.

## Honest limits

- Excitation factors: Schwarzschild fundamental modes only, in the
  stated tortoise convention; Kerr excitation factors and overtones
  are not computed here (parallel tasks cover overtones/ringdown).
- Kerr greybody: scalar s=0, l=m=1 only; asymptotic extraction carries
  the first 1/r^2 series term, validated against Schwarzschild at a=0.
- Greybody Gamma(1.0) overshoots 1 by 1.6e-5 numerically.
- Moves no Event Horizon formula or design. Solver tooling only.
  Negative-energy source remains open; manufacturing closed.

Tests 19/19 PASS (test_excitation_greybody.py).
