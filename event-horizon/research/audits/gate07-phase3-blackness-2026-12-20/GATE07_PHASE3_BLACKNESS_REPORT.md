# Event Horizon GATE_07 Phase 3: Getting to Blackness — Exact Zero-Reflectance Condition R(w) = 0 for the 30 nm Casimir Stack

**Date:** 2026-12-20  
**Credit:** Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.  
**Gate Status:** `OPEN_PHYSICAL_SOURCE_REQUIRED` / `HOLD_SOURCE_OPEN`  
**Anchor:** Phase 2 baseline (`a = 30 nm`, Au/Au local Drude `hbar*w_p = 9.03 eV`, `hbar*gamma = 0.053 eV`, `a / lambda_T = 0.003930` at `300 K`, near-field exchange `440.8180 W/m^2` at `300 K` and `0.024828 W/m^2` at `4 K`).

---

## Executive Answer: Does Gate 7 Reach Exact `R = 0` Blackness or Only Asymptote?

**Direct engineering verdict:**

1. **Exact `R(w) = 0` IS mathematically achievable at discrete single frequencies and angles** (not merely asymptotic) — verified numerically below to power-reflectance residuals `R < 10^-24` — via impedance matching (`mu(w) = eps(w)`), Coherent Perfect Absorption (CPA) / critical coupling in a 30 nm cavity, or tuned front-sheet admittance.
2. **However, on a 30 nm cavity backed by Drude gold (Au), passive exact `R = 0` does NOT exist even at a single thermal frequency.** Because room-temperature and 4 K Drude Au have finite Ohmic loss, transforming the Au mirror across a `30 nm` gap (`k_0 a << 1`) yields an input conductance `Re(Y_in) > 1/Z_0 = 2.6544e-3 S`. The 30 nm Au-backed cavity is **over-damped**: hitting exact `R = 0` requires **active gain** (`Im(eps*) < 0` or `Re(Y_s*) < 0`). Replacing the back mirror with a lossless **PEC / superconducting mirror** (`Re(Y_in) = 0`) restores an exact **passive** `R = 0` root (`Im(n*) = 2/pi = 0.63662`), but requires extreme high-index permittivity (`eps* = 6479.64 + 102.49i` at `9.66 um`, `eps* = 3.645e7 + 7686.6i` at `724.4 um`).
3. **Exact broadband `R(w) === 0` across the continuous thermal spectrum is strictly forbidden by causality (Rozanov 2000 / Kramers-Kronig) for ANY passive, linear, time-invariant 30 nm stack.** For total thickness `d = 30 nm` (`mu_s = 1`), the exact Rozanov power-reflectance integral cap is `4*pi^2*d = 1.1844 um`. Across the `300 K` thermal band (`3-50 um`), average reflectance cannot drop below **`R_min >= 0.9751` (`-0.109 dB`)**; across the `4 K` thermal band (`200-3000 um`), **`R_min >= 0.99958` (`-0.0018 dB`)**. At `-40 dB` (`R <= 10^-4`), the maximum causal bandwidth is only **`128.6 nm`**; at `-60 dB`, only **`85.7 nm`**.
4. **Squeezed-vacuum injection (1064 nm PPKTP OPO at 15 dB; 4-8 GHz JPA at 10 dB) CANNOT supply the missing broadband thermal mode depletion.** Both sources have negligible spectral overlap with the thermal blackbody bath (`< 6e-20` for the 1064 nm OPO at 300 K; `3.8e-5` even for a full 4 GHz JPA band at 4 K), and squeezing actually **adds** mean photons per mode (`<n_sq> = sinh^2(r) = 7.414` at 15 dB, `2.025` at 10 dB) because anti-squeezing amplifies the orthogonal quadrature by `e^{+2r}`. Squeezed injection can suppress *one* quadrature's reflected noise floor below vacuum inside its narrow passband (phase-sensitive homodyne / CPA channel), not erase broadband thermal reflectance.

---

## Section A — Phase 2 Baseline Anchor & Bare Au/Au Reflectance

Using the exact Phase 2 Polder-van Hove model (`nw = 400, nu = 250`, Au Drude `hbar*w_p = 9.03 eV`, `hbar*gamma = 0.053 eV`, `a = 30 nm`):

| Quantity | 300 K (`dT = 0.6004 K`) | 4 K (`dT = 0.0084 K`) |
| --- | --- | --- |
| Thermal wavelength `lambda_T = hbar*c/(k_B*T)` | `7.6329 um` | `572.47 um` |
| Gap ratio `a / lambda_T` | `0.003930` (`0.0039`) | `5.240e-5` |
| Total Au/Au near-field flux (30 nm) | **`440.8180 W/m^2`** | **`0.024828 W/m^2`** |
| Evanescent `s`-pol fraction (eddy-current) | **`99.515%`** (`438.68 W/m^2`) | **`99.996%`** (`0.024827 W/m^2`) |
| Evanescent `p`-pol fraction | `0.456%` (`2.011 W/m^2`) | `0.0037%` (`9.19e-7 W/m^2`) |
| Propagating (`s+p`) fraction | `0.028%` (`0.125 W/m^2`) | `0.00021%` (`5.22e-8 W/m^2`) |
| Flux fraction with `tau > 0.9` | `0.101%` | `0.0010%` |
| Max evanescent `tau_s` / `tau_p` | `0.399` / `1.000000` | `0.489` / `1.000000` |

For propagating thermal waves, bare Au is a near-perfect mirror across both thermal spectra:

| Spectral Point | Wavelength (`um`) | Frequency (`THz`) | Bare Au Normal `R` | Bare Au Hemispherical `R` |
| --- | --- | --- | --- | --- |
| 300 K Wien wavelength peak | `9.6592` | `31.0369` | `0.988559` | `0.985180` |
| 300 K 10 um reference | `10.0000` | `29.9792` | `0.988575` | `0.985193` |
| 300 K Wien frequency peak | `16.9981` | `17.6368` | `0.988959` | `0.985620` |
| 4 K Wien wavelength peak | `724.4430` | `0.4138` | `0.997069` | `0.996127` |
| 4 K Wien frequency peak | `1274.8607` | `0.2352` | `0.997774` | `0.997058` |

---

## Section B — Exact Zero-Reflectance (`R = 0`) Conditions & Causal Limits

### B1. Bulk Impedance Matching
- **Normal incidence:** `R(w) = |(Z(w) - Z_0)/(Z(w) + Z_0)|^2 = 0` **if and only if** `Z(w) = Z_0`, i.e., **`mu(w) = eps(w)`** (Veselago-Pendry matched magnetodielectric absorber with `Im(n) > 0`). Numerically verified for `eps = mu = 2.5 + 1.2i` with residual `R = 0.0`.
- **All oblique angles simultaneously:** Requires `eps(w) = mu(w) = 1` (vacuum, zero absorption). For non-magnetic dielectrics (`mu = 1`), `R_p = 0` holds at the exact Brewster angle `tan(theta_B) = sqrt(eps)` (for `eps = 4`, `theta_B = 63.435 deg`, `R_p < 10^-30`), while `s`-polarization remains strongly reflective (`R_s = ((1 - eps)/(1 + eps))^2 = 0.36`).

### B2. Exact 30 nm Casimir Cavity Zero (`R_stack(w) = 0`) — CPA / Critical Coupling
For a 30 nm layer of refractive index `n_1 = sqrt(eps_1)` backed by a mirror `n_2`, the exact Airy reflectance
`r_stack = (r_01 + r_12 * exp(2 i n_1 k_0 a)) / (1 + r_01 * r_12 * exp(2 i n_1 k_0 a)) = 0`
holds **exactly** iff `r_01 + r_12 * exp(2 i n_1 k_0 a) = 0`.

| Spectral Point | PEC / Superconductor-Backed `eps*` (Passive, `Im > 0`) | PEC `R` Residual | Drude Au-Backed `eps*` (Active Gain, `Im < 0`) | Au `R` Residual |
| --- | --- | --- | --- | --- |
| 300 K Wien peak (`9.659 um`) | `6479.64 + 102.49i` | `1.29e-28` | `2353.17 - 240.60i` | `3.37e-30` |
| 300 K `10.00 um` | `6944.85 + 106.10i` | `7.16e-29` | `2517.04 - 270.66i` | `7.82e-30` |
| 300 K freq peak (`17.00 um`) | `20065.46 + 180.36i` | `2.26e-29` | `6912.76 - 1389.50i` | `4.54e-29` |
| 4 K Wien peak (`724.44 um`) | `3.6446e7 + 7686.58i` | `5.11e-25` | `2.5954e6 - 2.2452e6i` | `1.15e-26` |
| 4 K freq peak (`1274.86 um`) | `1.1287e8 + 13526.69i` | `2.04e-24` | `6.0431e6 - 5.4439e6i` | `1.60e-27` |

**Key analytic laws discovered:**
- For a lossless PEC / superconducting back-mirror in the deep sub-wavelength limit `k_0 a << 1`, the exact passive zero-reflectance index satisfies **`Re(n*) = pi / (2 k_0 a)`** and the universal imaginary part **`Im(n*) = 2 / pi = 0.63662`**.
- For a **30 nm vacuum Casimir gap** with an ultrathin front sheet `Y_s` backed by a mirror:
  - **PEC / superconducting back mirror:** `Y_s* = 1/Z_0 - i * cot(k_0 a) / Z_0` — exact passive sheet conductance `Re(Y_s*) = +2.6544e-3 S` (`376.73 Ohm/sq`) plus large capacitive susceptance (`-0.1360 S` at `9.66 um`, `-10.20 S` at `724.4 um`).
  - **Drude Au back mirror:** `Re(Y_in) > 1/Z_0`, forcing `Re(Y_s*) = -3.900e-3 S < 0` at `9.66 um` and `-1.234 S < 0` at `724.4 um` (**active gain required**).
- **Optimal passive Salisbury gap on Au (`a*(w) ~ lambda/4`):** Restoring a passive `R = 0` sheet on Drude Au requires opening the gap to **`2.3925 um`** at `9.66 um` (`79.7x` wider than 30 nm) and **`181.02 um`** at `724.4 um` (`6,034x` wider than 30 nm).

### B3. Near-Field Evanescent Mode Unity Transmission (`tau = 1`)
For symmetric plates (`r_1 = r_2 = r`) and evanescent wavevector `kappa = sqrt(k_par^2 - k_0^2)`, we prove the exact algebraic identity:
`|1 - r^2 exp(-2 kappa a)|^2 - 4 (Im r)^2 exp(-2 kappa a) === (1 - |r|^2 exp(-2 kappa a))^2 >= 0`.
Therefore, **`tau(w, k_par) = 1` holds if and only if `|r(w, k_par)|^2 * exp(-2 kappa a) = 1`** (with `Im(r) != 0`).
- In the 30 nm Au/Au stack, `p`-polarized evanescent modes **do** hit exact `tau_p = 1.000000` (at `k_par / k_0 = 1.577` for `9.66 um` and `2.612` for `724.4 um`).
- Yet those `tau_p = 1` resonances carry only **`0.456%`** of the 300 K near-field flux and **`0.0037%`** of the 4 K flux; `>99.5%` (300 K) and `>99.996%` (4 K) of the Phase 2 heat exchange is `s`-polarized eddy-current tunneling, which never reaches `tau_s = 1` (`max tau_s <= 0.49`).

### B4. Fundamental Broadband No-Go — Rozanov (2000) Causal Bound
For any passive, linear, causal, time-invariant, non-magnetic (`mu_s = 1`) slab of thickness `d` backed by a reflector:
`integral_0^inf (-ln R_power(lambda)) d(lambda) <= 4 * pi^2 * mu_s * d`.

| Stack Thickness `d` | Power Integral Cap `4*pi^2*d` | 300 K (`3-50 um`) `R_min_avg` | 4 K (`200-3000 um`) `R_min_avg` | Max BW at `-40 dB` | Max BW at `-60 dB` |
| --- | --- | --- | --- | --- | --- |
| **`30 nm` (Gate 7)** | **`1.1844 um`** | **`0.9751` (`-0.109 dB`)** | **`0.99958` (`-0.0018 dB`)** | **`0.1286 um` (`128.6 nm`)** | **`0.0857 um` (`85.7 nm`)** |
| `1.0 um` | `39.4784 um` | `0.4317` (`-3.648 dB`) | `0.98600` (`-0.061 dB`) | `4.286 um` | `2.858 um` |
| `10.0 um` | `394.784 um` | `0.000225` (`-36.48 dB`) | `0.86849` (`-0.612 dB`) | `42.86 um` | `28.58 um` |

---

## Section C — Squeezed-Vacuum Mode Depletion Analysis

| Source (Phase 2) | Center Freq / Band | Squeezing `r` | `V_- = e^{-2r}` | `V_+ = e^{+2r}` | Added Photons `sinh^2(r)` | Thermal Energy Overlap (300 K) | Thermal Energy Overlap (4 K) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **1064 nm CW PPKTP OPO** | `281.76 THz` (`50 MHz - 1 GHz`) | `15 dB` (`r = 1.7269`) | `0.03162` | `31.623` | **`7.414 / mode`** | `3.0e-21` to `6.0e-20` | `0` (underflow) |
| **4-8 GHz Cryo JPA (20 mK)** | `6.0 GHz` (`100 MHz - 4 GHz`) | `10 dB` (`r = 1.1513`) | `0.1000` | `10.000` | **`2.025 / mode`** | `2.3e-12` to `9.4e-11` | `9.2e-7` to `3.82e-5` |

**Depletion verdict:**
- **Spectral mismatch:** The 1064 nm OPO sits in the near-IR optical tail (`h f / k_B T = 45.1` at 300 K, `3380` at 4 K); the 4-8 GHz JPA sits in the microwave Rayleigh-Jeans tail (`4-8 GHz` vs 4 K Wien peak at `235-414 GHz`). Neither covers even `0.01%` of the thermal blackbody spectrum.
- **Unitarity & energy balance:** Squeezing preserves `V_- * V_+ = 1` and **increases** total mode energy by `<n_sq> = sinh^2(r) > 0`. It does not drain thermal energy across modes or cancel broadband passive reflectance.
- **What squeezed vacuum CAN do:** Inside its narrow passband, phase-locked squeezed injection reduces **one** quadrature's reflected noise floor below vacuum (`13.84 dB` at `eta = 0.99` or `10.17 dB` at `eta = 0.95` for the 15 dB OPO; `8.39 dB` at `eta = 0.95` or `7.21 dB` at `eta = 0.90` for the 10 dB JPA) in a phase-sensitive homodyne / two-port CPA readout.

---

## Gate 7 Status

`GATE_07` remains **`OPEN_PHYSICAL_SOURCE_REQUIRED` / `HOLD_SOURCE_OPEN`**. Reaching exact `R = 0` in Gate 7 is strictly a narrowband single-frequency / phase-locked CPA condition (requiring a superconducting/PEC back mirror or active gain at `a = 30 nm`, or a thicker `~lambda/4` gap on Au), never a passive broadband 30 nm thermal blackbody.
