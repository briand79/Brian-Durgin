# Kerr Greybody Factors (EM + Gravitational) and Overtone Ringdown Fit

Event Horizon advanced paper/simulation layer, 2026-12-19.
Brian Durgin design record; code written under Brian's orders, open source
under his name. Paper/simulation only. No manufacture, flash, order,
deployment, video, or post. `MASTER_FILE_COMPLETE.md` was not edited here;
nothing was uploaded to Drive or GitHub in this layer (parent batches that).

WB-001 is Brian's and is untouched. This is standard Teukolsky / Leaver /
quasinormal-mode physics beside it. The negative-energy source remains
**open**. Superradiance is rotational-energy extraction; it is **not** a
negative-energy source and does not close that gap.

Units G = c = M = 1 throughout. Frequencies are omega M, spins are a/M,
times are t/M.

## 1. Kerr greybody factors

Modes: electromagnetic s = -1, l = m = 1 and gravitational s = -2,
l = m = 2, at a/M = 0, 0.6, 0.9, 0.99.

### Method

Radial Teukolsky equation with Delta = r^2 - 2r + a^2,
K = (r^2 + a^2) omega - a m, and
lambda = sA_lm + a^2 omega^2 - 2 a m omega, where sA_lm is the
spin-weighted spheroidal eigenvalue from a full angular basis
(cos-theta coupling l to l +/- 1, 32 basis states, no same-parity
truncation).

With Y = Delta^s R and Kerr tortoise coordinate x:

- horizon ingoing solution normalized Y ~ exp(-i k x),
  k = omega - m Omega_H, Omega_H = a / (2 r_+);
- at infinity Y ~ z_in r^(2s-1) exp(-i omega x)
  + z_out r^(-1) exp(+i omega x).

The horizon solution is integrated outward (RK4) from x = -50 to a match
point x = 20. Incoming/outgoing asymptotic basis solutions, with a
10-term 1/r series whose coefficients are solved sequentially from the
radial equation residual, are integrated inward from x = 160 to x = 20.
Matching gives z_in and z_out.

Gamma is computed from the Teukolsky-Starobinsky horizon/infinity energy
flux ratio. With epsilon = sqrt(1 - a^2) / (4 r_+):

EM: |B_E|^2 = lambda^2 + 4 m a omega - 4 a^2 omega^2,
alpha_E = 128 omega k r_+^3 (k^2 + 4 epsilon^2) / |B_E|^2.

Grav: |B_G|^2 = [(lambda + 2)^2 + 4 m a omega - 4 a^2 omega^2]
[lambda^2 + 36 m a omega - 36 a^2 omega^2]
+ (2 lambda + 3)(96 a^2 omega^2 - 48 m a omega)
+ 144 omega^2 (1 - a^2),
alpha_G = 256 (2 r_+)^5 k (k^2 + 4 epsilon^2)(k^2 + 16 epsilon^2)
omega^3 / |B_G|^2.

Flux ratio R = alpha / |z_out|^2, and

Gamma = R / (1 + R).

This gives Gamma < 0 exactly when k < 0 (superradiant band
omega < m Omega_H), Gamma = 0 at k = 0, and Gamma -> 1 at high omega.
An independent reflection-formula Gamma,
1 - F_out |z_out / z_in|^2 with F_out,EM = |B_E|^2 / (16 omega^4) and
F_out,grav = |B_G|^2 / (256 omega^8), is computed as a cross-check; it
agrees to better than 6e-6 for EM at a/M <= 0.9 and to about 1e-4 or
better for grav except at the most ill-conditioned low-omega / near-peak
points, where the reflection form suffers cancellation and the flux form
is the reported value.

### Results: EM l = m = 1

Gamma at omega = 0.05 / 0.1 / 0.2 / 0.3 / 0.4 / 0.5 / 0.7 / 1.0:

- a/M 0.00: 6.80240e-05, 0.00197585, 0.129974, 0.825858, 0.990983,
  0.999538, 0.999998, 1.000000
- a/M 0.60: -1.07344e-04, -6.59129e-04, 0.00792521, 0.389207, 0.959501,
  0.998632, 0.999998, 1.000000
- a/M 0.90: -1.67342e-04, -0.00117533, -0.00771794, -0.00961493,
  0.616404, 0.994198, 0.999999, 1.000000
- a/M 0.99: -1.83585e-04, -0.00128411, -0.00834116, -0.0232753,
  -0.0406518, 0.968253, 0.9999998, 1.000000

### Results: gravitational l = m = 2

Gamma at omega = 0.05 / 0.1 / 0.2 / 0.3 / 0.4 / 0.5 / 0.7 / 1.0:

- a/M 0.00: 2.68741e-08, 3.05523e-06, 0.000867594, 0.0547906, 0.689821,
  0.984515, 0.999969, 0.99999999
- a/M 0.60: -1.89384e-07, -5.37667e-06, -1.41672e-04, -5.94526e-04,
  0.0203436, 0.533584, 0.999314, 0.99999996
- a/M 0.90: -4.88427e-07, -1.44626e-05, -4.21599e-04, -0.00304762,
  -0.0124513, -0.0367771, 0.755285, 0.9999996
- a/M 0.99: -6.23317e-07, -1.86514e-05, -5.54606e-04, -0.00408030,
  -0.0169180, -0.0508214, -0.258757, 0.999997

### Superradiant band sign check and peaks

Band edges m Omega_H: EM 0.166667 / 0.313395 / 0.433804 and
grav 0.333333 / 0.626789 / 0.867609 at a/M = 0.6 / 0.9 / 0.99.
On the whole grid Gamma is negative at every point with
omega < m Omega_H and positive at every point above it, and Gamma
evaluated at the band edge is zero to < 1e-12. This is a test, not just
an observation.

Most negative Gamma in the band (coarse + fine scan):

- EM a/M 0.60: Gamma_min -0.001046 at omega 0.136 (edge 0.167)
- EM a/M 0.90: Gamma_min -0.014451 at omega 0.273 (edge 0.313)
- EM a/M 0.99: Gamma_min -0.040652 at omega 0.400 (edge 0.434),
  i.e. 4.07 percent amplification
- Grav a/M 0.60: Gamma_min -0.000597 at omega 0.297 (edge 0.333)
- Grav a/M 0.90: Gamma_min -0.064201 at omega 0.582 (edge 0.627)
- Grav a/M 0.99: Gamma_min -0.547555 at omega 0.834 (edge 0.868),
  i.e. 54.8 percent amplification

The transition above the band is sharp at high spin: grav a/M 0.99 goes
from Gamma -0.259 at omega 0.7 to 0.999997 at omega 1.0.

### Validation

- a = 0 against the Schwarzschild Regge-Wheeler greybody values from the
  excitation/greybody layer: max absolute difference < 2e-5 on the grid
  for both modes (EM about 3e-6, grav about 1e-6 at the tabulated
  points), with the exact bound Gamma <= 1 respected.
- RK4 step halving changes Gamma by < 5e-6 at the hardest checked point
  (grav a/M 0.99, omega 0.834: 2.0e-6); moving the outer boundary
  x_out 160 -> 220 changes Gamma by < 2e-6; 10 -> 14 asymptotic series
  terms changes Gamma by < 1e-9; angular basis 16 vs 48 changes the
  eigenvalue by < 1e-9.
- Low-omega scaling: EM Gamma(0.05)/Gamma(0.025) = 20.3 at a = 0
  (omega^4 leading behaviour with corrections); grav
  Gamma(0.1)/Gamma(0.05) = 113.7 (omega^6 leading behaviour with
  corrections).
- High omega: Gamma(1.0) > 0.99999 for every spin and mode.

Honest limits: double precision only; one (l, m) per spin weight, not a
mode sum; no Hawking spectrum integration for Kerr in this layer; peak
locations are from a scan with 0.001 omega resolution near the minimum,
so Gamma_min is quoted to about 1e-5, not more.

## 2. Overtone-inclusive ringdown fit

### Setup

Schwarzschild scalar l = 1 FDTD waveform (same setup as the ringdown
layer): potential V = (1 - 2/r)(2/r^2 + 2/r^3), Gaussian initial data
centred at r_* = 5, width 1.5, zero initial velocity, observer
r_* = 25, dx = 0.05, Courant 0.9, Mur boundaries. Waveform peak
|psi| about 0.367 near t = 19.6.

Fixed QNM frequencies (Leaver/overtone record, not freely fitted):
n = 0: 0.2929361333 - 0.0976599889 i;
n = 1: 0.2644486506 - 0.3062573916 i;
n = 2: 0.2295393349 - 0.5401334250 i.
Linear least squares for complex amplitudes C_n in
Re[C_n exp(-i omega_n (t - t0))], fit window t0 to 90, with an optional
empirical Price-tail column (t/50)^(-5). Relative RMS is residual RMS
divided by waveform RMS in the window. Amplitudes below are extrapolated
to the common reference time t = 30.

### Results: relative RMS residual

- t0 = 30: n=0 only 0.1587; n=0+1 0.03305; n=0+1+2 0.001989;
  n=0+1+2+tail 0.000851
- t0 = 35: n=0 only 0.05555; n=0+1 0.006132; n=0+1+2 0.000957;
  n=0+1+2+tail 0.000138
- t0 = 40: n=0 only 0.05808; n=0+1 0.002343; n=0+1+2 0.001138;
  n=0+1+2+tail 0.000200

Adding n = 1 cuts the early-time residual by about 5x at t0 = 30 and
about 9-25x at t0 = 35-40. Adding n = 2 plus the tail column cuts it by
about 190x at t0 = 30, 400x at t0 = 35, and 290x at t0 = 40 versus
n = 0 only. The n = 2 term is what makes the early window (t0 = 30)
fit at all: n = 0+1 still leaves 3.3 percent relative RMS there.

### Amplitudes

Magnitudes at reference t = 30, model n = 0+1+2+tail:

- t0 = 30: |C0| 0.3175, |C1| 0.3300, |C2| 0.2308
- t0 = 35: |C0| 0.3177, |C1| 0.3421, |C2| 0.2658
- t0 = 40: |C0| 0.3175, |C1| 0.3158, |C2| 0.2814

Complex amplitudes at t0 = 35, reference t = 30:
C0 = -0.184280 + 0.258814 i, C1 = 0.337163 - 0.058174 i,
C2 = -0.203782 - 0.170606 i. Tail coefficient about -1.4e-4 to -2.1e-4
across windows.

|C0| is stable to < 0.01 and |C1| to < 0.03 across t0 = 30-40.
|C2| moves more (0.23-0.28) and is not claimed stable at later starts:
tau_2 = 1/0.540 = 1.85, so by t0 = 45 the n = 2 amplitude extrapolated
back to t = 30 is ill-conditioned. Without the tail column the t0 = 40
n = 2 magnitude blows up to 2.12, which is exactly the tail/prompt
contamination the tail column absorbs; that number is a warning, not a
result.

### Synthetic control

A synthetic three-mode waveform (true C0 = 0.32 + 0.05 i,
C1 = -0.20 + 0.27 i, C2 = 0.18 - 0.19 i, Gaussian noise
sigma = 2e-4, seed 20261219) fit from t = 0 to 60 recovers
C0 = 0.319759 + 0.049758 i, C1 = -0.198096 + 0.271830 i,
C2 = 0.178422 - 0.194267 i, max amplitude error < 0.01, relative RMS
0.00279 versus 0.05335 for n = 0 only. The fitter recovers known
amplitudes before it is trusted on the FDTD waveform.

### Honest limits

Frequencies are fixed from the Leaver/overtone record, not fitted.
Amplitudes depend on start time, reference time, initial data, observer
position, tail/prompt contamination, and FDTD discretization
(dx = 0.1 vs 0.05 changes magnitudes by < 0.03 at t0 = 35, tested).
The tail column is the empirical Price-tail form, not a full branch-cut
calculation. n = 2 is useful early, roughly t0 = 30-40 in this setup,
not late. This validates solver/fit methodology; it does not move the
Event Horizon design or formulas and does not close the negative-energy
source.

## 3. Tests

15 tests, all PASS, run 2026-12-19
(`python3 test_kerr_greybody_overtone.py`, exit 0, about 42 s):
tortoise roundtrip; spheroidal limits and basis convergence;
Schwarzschild EM and grav vs Regge-Wheeler; superradiant sign and
band-edge zero; Gamma bounds and high-frequency limit; reflection
cross-check; RK4 step convergence; extraction convergence (x_out,
series terms); superradiant peak ranges; low-frequency scaling;
synthetic overtone recovery; FDTD overtone improvement at
t0 = 30/35/40; FDTD amplitude stability; FDTD resolution.

## 4. Files

- `kerr_greybody_overtone.py` - greybody solver, peaks, FDTD, fitter
- `test_kerr_greybody_overtone.py` - 15 tests
- `make_cheat_sheet.py` - cheat-sheet generator
- `CHEAT_SHEET_KERR_GREYBODY_OVERTONE_FIT_2026-12-19.png` - cheat sheet,
  eye-checked
- `KERR_GREYBODY_OVERTONE_FIT_2026-12-19.md` - this paper
- `MASTER_NOTE_KERR_GREYBODY_OVERTONE_FIT_2026-12-19.md` - insert-ready
  master note (master file not edited here)

Run: `python3 test_kerr_greybody_overtone.py` and
`python3 make_cheat_sheet.py` from this directory.

## 5. Status

Done on paper/simulation: Kerr EM l=m=1 and grav l=m=2 greybody factors
at a/M = 0, 0.6, 0.9, 0.99 with superradiant sign check, band-edge zero,
peaks, and a = 0 Regge-Wheeler agreement; overtone-inclusive ringdown
fit with n = 0+1+2 amplitudes, early-time improvement quantified, and
synthetic recovery control. Not done and not claimed: Kerr Hawking
spectrum mode sum, freely fitted QNM frequencies, fabrication,
hardware, deployment. Negative-energy source remains open;
superradiance is not a negative-energy source. Manufacturing closed.
