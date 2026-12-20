# Event Horizon GATE_07 Phase 5 — Advanced NbTiN-on-Carbon-Fiber 30 nm Casimir Stack Engineering Specification

**Date:** 2026-12-20  
**Credit:** Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.  
**Gate Status:** `GATE_07` — `OPEN_PHYSICAL_SOURCE_REQUIRED` (`HOLD_SOURCE_OPEN`)  
**Anchors:** Phase 2 (`a = 30 nm`, `P_C = 1,605 Pa`, `k_crit/A = 2.14e11 N/m^3`, 4 K pulse-tube `1.5 W`, 20 mK dilution fridge `100 uW`, 4–8 GHz JPA at `20 mK`), Phase 3 (`gate07_blackness_results_2026-12-20.json`), and Phase 4 (`gate07_r0_fixes_results_2026-12-20.json`).

---

## 1. Executive Verdict

Replacing solid gold with **quasi-isotropic M55J / cyanate-ester carbon fiber (CFRP)** as the structural backing behind a **CMP-polished 50 um fused-silica planarization buffer** and a **thick NbTiN superconducting mirror (`t_sc >= 800–1000 nm`)** delivers a buildable, ultra-stiff, ultra-light, cryo-flat 30 nm Casimir benchtop cavity:

1. **Electromagnetic Role Separation:** Carbon fiber is *strictly mechanical*, never an exposed optical surface. The NbTiN film shields the lossy CFRP backing (`sigma = 3e4 S/m`) by the exact London factor `exp(-2 t_sc / lambda_L)`:
   - At `t_sc = 800 nm` (`4.0 lambda_L`): `exp(-2 t_sc / lambda_L) = 3.35e-4` (20 mK) and `3.42e-4` (4 K).
   - At `t_sc = 1000 nm` (`5.0 lambda_L`): `exp(-2 t_sc / lambda_L) = 4.54e-5 < 10^-4` (20 mK) and `4.66e-5 < 10^-4` (4 K).
   - Thin NbTiN (`t_sc <= 400 nm`) **fails** passive `R = 0` at `6.0 GHz, 20 mK` because CFRP leakage over-damps the high-Q 30 nm cavity. Passive `R = 0` turns on at `t_sc >= 600 nm` and converges to the Phase 4 bulk NbTiN limit by `t_sc = 1000 nm` (`|r_stack|^2 < 10^-24`).
   - At `6.0 GHz, 4 K`, BCS quasiparticle loss in NbTiN (`R_bcs = 525 nOhm > R_s,lim = 317 nOhm`) over-damps the 30 nm gap regardless of thickness—confirming the Phase 4 result that `6.0 GHz` passive `R = 0` requires the `20 mK` dilution stage, while `413.8 GHz` (4 K Wien peak) achieves passive `R = 0` directly at `4 K`.
2. **Cryo Thermo-Mechanical Flatness (`300 K -> 4 K -> 20 mK`):**
   - **CMP-polished Fused Silica (`50 um`, `R_q = 0.20 nm` RMS)** is the primary buffer: its cryogenic strain mismatch against M55J CFRP is only `32 ppm`, giving **10 single-sided `(h_cfrp, L)` combinations with bow `< 1.0 nm`** (e.g., `0.044 nm` at `h = 5 mm, L = 1 mm`; `0.178 nm` at `h = 5 mm, L = 2 mm`; `0.276 nm` at `h = 10 mm, L = 5 mm`).
   - **CVD SiC (`50 um`, `R_q = 0.25 nm` RMS)** offers 600x higher 4 K thermal conductivity (`60 W/m-K` vs `0.10 W/m-K`), but its larger cryo strain (`-360 ppm`) and stiffness (`410 GPa`) produce ~22x larger single-sided bow (`3.95 nm` at `h = 5 mm, L = 2 mm`), requiring symmetric double-sided SiC cladding (`0.218 nm` balanced bow) for apertures `L >= 2 mm`.
3. **Casimir Pull-In Stiffness (`P_C = 1,605 Pa`, `k_crit/A = 2.14e11 N/m^3`):**
   - M55J CFRP achieves **`26.65x` higher specific stiffness (`E/rho = 109.09 MJ/kg`)** than solid gold (`4.09 MJ/kg`) and `1.54x` higher than single-crystal Si (`70.85 MJ/kg`).
   - At equal thickness `h = 5.0 mm`, M55J CFRP delivers **`2.02x` higher pull-in safety factor** than solid gold at **`11.7x` lower mass**: `SF = 9.86e6x` at `L = 1 mm`, `15,775x` at `L = 5 mm`, and `985.9x` at `L = 10 mm` (center Casimir sag `w_max = 7.61 pm` at `10 mm`).
   - Minimum CFRP thickness for `SF > 100x`: `h_min = 0.108 mm` (`L = 1 mm`), `0.925 mm` (`L = 5 mm`), and `2.332 mm` (`L = 10 mm`) — saving `14.8x` mass vs solid gold at equal pull-in margin.
4. **Honest Gate Status:** This stack solves the narrowband passive `R = 0` benchtop mirror, sub-nm cryo flatness, and Casimir pull-in stability for `a = 30 nm`. It does **not** bypass the Rozanov broadband causality bound or close the `37.51`-order-of-magnitude Casimir negative-energy deficit; `GATE_07` remains `OPEN_PHYSICAL_SOURCE_REQUIRED` (`HOLD_SOURCE_OPEN`).

---

## 2. Baseline 5-Layer Hardware Bill of Materials (BOM)

| Layer | Role | Material Specification | Nominal Thickness | Key Requirement / Target |
|---:|---|---|---|---|
| **1** | Front patterned resonator sheet | Capacitive impedance-matched metasurface (Al/TiN or NbTiN) | Ultra-thin sheet (`t << lambda`) | `R_sq = 449.99 Ohm/sq, C_sq = 2.434 nF` (6 GHz, 20 mK, 1000 nm) or `R_sq = 641.85 Ohm/sq, C_sq = 0.511 pF` (413.8 GHz, 4 K, 1000 nm) |
| **2** | Casimir vacuum cavity | UHV Vacuum Gap | `30.0 nm` | `P_C = 1,605 Pa`, `k_crit/A = 2.14e11 N/m^3` |
| **3** | Superconducting back mirror | Sputtered NbTiN (`T_c = 15.0 K`, `2Delta_0/h = 1.15 THz`, `lambda_L0 = 200 nm`) | `1000 nm` (800 nm min; 1400 nm for `eta_CFRP < 1e-4` at 6 GHz) | Sub-gap passive `R = 0`, `exp(-2t/lambda_L) = 4.54e-5` at 1000 nm |
| **4** | Optically flat planarization buffer | CMP-polished Fused Silica (primary) or balanced CVD SiC (high-kappa alt) | `50 um` | `R_q < 0.3 nm` RMS (`0.20 nm` Fused Silica), eliminates CFRP weave print-through |
| **5** | Cryo-stiff structural backing | Quasi-isotropic M55J / Cyanate-Ester CFRP (`[0/45/90/-45]_ns`) | `5.0 mm` (10.0 mm for 5 mm sub-nm bow) | `E = 180 GPa`, `nu = 0.30`, `rho = 1650 kg/m^3`, `sigma = 3e4 S/m`, near-zero cryo CTE |

---

## 3. Exact 5-Layer Transfer-Matrix EM Performance

Exact normal-incidence `2x2` ABCD cascade in `e^{-i w t}` convention, with Fused Silica (`50 um`, `eps_r = 3.82`, `tan delta = 1e-4`) buffer. Every row achieves `|r_stack|^2 < 10^-24` and exact Poynting flux conservation `eta_front + eta_NbTiN + eta_buffer + eta_CFRP = 1.0`.

### 3.1 Operating Point A: `6.0 GHz` at `20 mK` (Cryogenic JPA Band, `lambda_L = 200.00 nm`)

| `t_sc` (nm) | Passive `R=0` | `|r|^2` | `R_sq` (Ohm/sq) | `C_sq` (nF) | Loaded `Q` | `-20 dB` BW (kHz) | `eta_front` | `eta_NbTiN` | `eta_CFRP` | `exp(-2t/lambda_L)` |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 200 | No (over-damped) | `6.01e-32` | Active req | 1.916 | 13,607 | 44.32 | -9.090 | 0.199 | 9.891 | `1.35e-1` |
| 400 | No (over-damped) | `0.00e+00` | Active req | 2.358 | 16,749 | 36.01 | -0.752 | 0.177 | 1.576 | `1.83e-2` |
| 600 | **Yes** | `0.00e+00` | 608.56 | 2.424 | 17,214 | 35.03 | 0.6191 | 0.163 | `2.18e-1` | `2.48e-3` |
| 800 | **Yes** | `0.00e+00` | 464.55 | 2.433 | 17,277 | 34.90 | 0.8110 | 0.159 | `2.96e-2` | `3.35e-4` |
| 1000 | **Yes** | `0.00e+00` | 449.99 | 2.434 | 17,286 | 34.88 | 0.8372 | 0.159 | `4.01e-3` | `4.54e-5` |

- **Exact `< 10^-4` thresholds at 6.0 GHz, 20 mK:** `exp(-2 t_sc / lambda_L) < 10^-4` for `t_sc > 921.0 nm`; total cavity power fraction in CFRP `eta_CFRP < 10^-4` for `t_sc > 1,369.2 nm` (because the high-Q `1.73e4` cavity amplifies the tiny `nOhm` CFRP tail relative to the `315 nOhm` passive limit).
- **Bulk convergence check:** At `t_sc = 1000 nm`, `R_sq = 449.99 Ohm/sq` and `Q = 17,286`, converging monotonically to Phase 4's semi-infinite NbTiN result (`R_sq = 447.77 Ohm/sq`, `Q = 17,287.5`).

### 3.2 Operating Point B: `6.0 GHz` at `4.0 K` (JPA Band at Pulse-Tube Stage)
- **Verdict:** Passive `R = 0` is **not possible** at any `t_sc` (`eta_NbTiN = 1.82 > 1.0`) because thermal BCS quasiparticles (`R_bcs = 525 nOhm`) exceed the `317 nOhm` passive stability ceiling at `6.0 GHz`. Matches Phase 4 identically.

### 3.3 Operating Point C: `413.8 GHz` at `4.0 K` (4 K Wien Peak, `lambda = 724.4 um`, `lambda_L = 200.51 nm`)

| `t_sc` (nm) | Passive `R=0` | `|r|^2` | `R_sq` (Ohm/sq) | `C_sq` (pF) | Loaded `Q` | `-20 dB` BW (MHz) | `eta_front` | `eta_NbTiN` | `eta_CFRP` | `exp(-2t/lambda_L)` |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 200 | **Yes** | `0.00e+00` | 857.13 | 0.4014 | 196.7 | 211.4 | 0.4395 | 0.518 | `4.21e-2` | `1.36e-1` |
| 400 | **Yes** | `0.00e+00` | 707.06 | 0.4945 | 242.2 | 171.7 | 0.5328 | 0.460 | `6.75e-3` | `1.85e-2` |
| 600 | **Yes** | `0.00e+00` | 654.51 | 0.5084 | 249.0 | 167.0 | 0.5756 | 0.423 | `9.40e-4` | `2.52e-3` |
| 800 | **Yes** | `0.00e+00` | 643.82 | 0.5103 | 249.9 | 166.4 | 0.5852 | 0.415 | `1.28e-4` | `3.42e-4` |
| 1000 | **Yes** | `0.00e+00` | 641.85 | 0.5106 | 250.1 | 166.3 | 0.5869 | 0.413 | `1.74e-5` | `4.66e-5` |

- **Exact `< 10^-4` thresholds at 413.8 GHz, 4 K:** `eta_CFRP < 10^-4` for `t_sc > 824.9 nm` (Fused Silica) and `869.9 nm` (CVD SiC); `exp(-2 t_sc / lambda_L) < 10^-4` for `t_sc > 923.4 nm`.

---

## 4. Cryo Thermo-Mechanical Bowing (`300 K -> 4 K -> 20 mK`)

Computed with both Classical Lamination Theory (exact multi-layer neutral-axis & bending-moment solution) and Stoney's thin-film formula for `t_buf = 50 um` and `t_sc = 800 nm`. Thermal strain freezes out below `4 K`, so `300 K -> 4 K` and `300 K -> 20 mK` yields are identical to within `< 0.1%`.

### 4.1 Sub-Nanometer Single-Sided Combinations (`bow_CLT < 1.0 nm`, `300 K -> 20 mK`)

| Buffer (50 um) | `h_cfrp` (mm) | Aperture `L` (mm) | CLT Bow (nm) | Stoney Bow (nm) |
|---|---:|---:|---:|---:|
| **Fused Silica CMP** | 1.0 | 0.5 | 0.285 | 0.275 |
| **Fused Silica CMP** | 2.0 | 0.5 | 0.070 | 0.069 |
| **Fused Silica CMP** | 2.0 | 1.0 | 0.281 | 0.275 |
| **Fused Silica CMP** | 5.0 | 0.5 | 0.011 | 0.011 |
| **Fused Silica CMP** | 5.0 | 1.0 | **0.044** | 0.044 |
| **Fused Silica CMP** | 5.0 | 2.0 | **0.178** | 0.176 |
| **Fused Silica CMP** | 10.0 | 0.5 | 0.003 | 0.003 |
| **Fused Silica CMP** | 10.0 | 1.0 | 0.011 | 0.011 |
| **Fused Silica CMP** | 10.0 | 2.0 | 0.044 | 0.044 |
| **Fused Silica CMP** | 10.0 | 5.0 | **0.276** | 0.275 |
| CVD SiC CMP | 5.0 | 0.5 | 0.247 | 0.264 |
| CVD SiC CMP | 5.0 | 1.0 | 0.988 | 1.055 |
| CVD SiC CMP | 10.0 | 0.5 | 0.064 | 0.066 |
| CVD SiC CMP | 10.0 | 1.0 | 0.255 | 0.264 |

- **Thermal-stress note:** Symmetric double-sided SiC cladding reduces `h = 5 mm, L = 2 mm` bow from `3.95 nm` down to `0.218 nm`, making balanced CVD SiC a viable high-thermal-conductivity option for `4 K` pulse-tube operation.

---

## 5. Casimir Pull-In Stiffness (`P_C = 1,605 Pa`, `k_crit/A = 2.14e11 N/m^3`)

### 5.1 Specific-Stiffness Comparison

| Material | `E` (GPa) | `nu` | `rho` (kg/m^3) | `E/rho` (MJ/kg) | Ratio vs Au | `D` at 1 mm (N-m) | Mass at 1 mm (kg/m^2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **M55J / Cyanate-Ester CFRP** | 180 | 0.30 | 1,650 | **109.09** | **26.65x** | **16.48** | **1.65** |
| Single-Crystal Si (100) | 165 | 0.22 | 2,329 | 70.85 | 17.31x | 14.45 | 2.33 |
| Solid Bulk Au | 79 | 0.44 | 19,300 | 4.09 | 1.00x | 8.16 | 19.30 |

### 5.2 Minimum Thickness `h_min` for `> 100x` Pull-In Safety Factor (Clamped Circular Aperture)

| Aperture `L` (mm) | M55J CFRP `h_min` (mm) | CFRP Mass (kg/m^2) | Si `h_min` (mm) | Solid Au `h_min` (mm) | Au Mass (kg/m^2) |
|---:|---:|---:|---:|---:|---:|
| 1.0 | **0.108** | **0.179** | 0.113 | 0.137 | 2.640 |
| 5.0 | **0.925** | **1.527** | 0.967 | 1.170 | 22.573 |
| 10.0 | **2.332** | **3.847** | 2.436 | 2.947 | 56.881 |

### 5.3 Nominal `h = 5.0 mm` Pull-In Margin Comparison

| Aperture `L` (mm) | M55J CFRP `w_max` (nm) | M55J CFRP SF | Si SF | Solid Au SF |
|---:|---:|---:|---:|---:|
| 1.0 | `7.61e-7` | **9,859,300x** | 8,642,601x | 4,883,054x |
| 5.0 | `4.75e-4` | **15,775x** | 13,828x | 7,813x |
| 10.0 | `7.61e-3` | **985.9x** | 864.3x | 488.3x |

---

## 6. Verification & Hygiene Summary

- **Automated Test Suite (`test_gate07_nbtin_cfrp.py`):** 28/28 tests passing.
- **Omega Hygiene:** 0 `#` comments, 0 docstrings, 0 `$` characters in all `.py` files.
- **Strict Separation:** 0 forbidden references across all code, data, and documentation files.
