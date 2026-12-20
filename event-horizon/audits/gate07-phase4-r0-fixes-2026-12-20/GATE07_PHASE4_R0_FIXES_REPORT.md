# Event Horizon GATE_07 Phase 4: Superconducting-Mirror and Active-Gain Exact `R = 0` Fixes for the 30 nm Casimir Stack

**Date:** 2026-12-20  
**Credit:** Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.  
**Gate Status:** `GATE_07` remains `OPEN_PHYSICAL_SOURCE_REQUIRED` (`HOLD_SOURCE_OPEN`).  
**Baseline Anchors (Phase 2 & Phase 3):** `a = 30 nm`, Drude Au (`wp = 9.03 eV`, `gamma = 0.053 eV`), Au/Au NFRHT `440.818 W/m²` at `300 K` (`300.30 -> 299.70 K`, linearized `734.2 W/(m²·K)`) and `0.02483 W/m²` at `4 K`, `a / lambda_T(300 K) = 0.003930`, 4 K pulse-tube cooling budget `1.5 W`, 20 mK dilution-fridge budget `100 µW`, Phase 2 squeezed sources `1064 nm` PPKTP OPO (`15 dB`) and `4–8 GHz` JPA (`10 dB`).

---

## 1. Room-Temperature (300 K) Engineering Analysis — Solved First

### 1.1 Active-Gain CPA on 30 nm Drude Au at 300 K (`9.66 µm` Wien Peak vs `1064 nm` OPO Probe)

| 300 K Case (30 nm Drude Au) | Frequency / Wavelength | Dielectric CPA Root `n*`, `eps*` | Required Gain `g_0` (cm⁻¹) | Front Sheet `R_sq` (Ω/sq) | Pole `w_pole / w_0` & Stability | Lasing Ratio `|G_s|/G_lase` | Inversion Power (100 µm / 1 mm chip) | Caves Added Noise `n_add` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **300 K Wien Peak** | `31.04 THz` / `9.659 µm` | `48.573 - 2.477i`, `2353.17 - 240.60i` | **`+32,223 cm⁻¹`** | `-256.42 Ω/sq` (active) | `1.00226 - 0.03454i` (**Stable**) | `42.35%` (`57.65%` headroom) | `19.9 mW` / `1.99 W` | `0.298` ph/mode (`2.03 dB`) |
| **300 K OPO Probe** | `281.76 THz` / `1064 nm` | `5.482 + 0.648i`, `29.63 + 7.11i` | **`0` (Passive absorber!)** | **`+389.38 Ω/sq` (Passive!)** | `0.95509 - 0.30625i` (**Stable**) | `0%` (passive) | `0 W` / `0 W` | `0` ph/mode (`0 dB`) |

**Key 300 K Active-Gain Findings:**
1. **The `9.66 µm` 300 K thermal peak is physically unbuildable with bulk active gain on 30 nm Au:** Achieving exact `R = 0` (`R = 1.54×10⁻³⁰`) requires a material gain coefficient of **`g_0 = 32,223 cm⁻¹`** alongside an extreme index `Re(n*) = 48.57` (`Re(eps*) = 2353.17`). Compared against real room-temperature gain media:
   - Mid-IR Quantum Cascade Lasers (`9–10 µm`): `10–100 cm⁻¹` (**320× to 3,220× too small**).
   - III-V Semiconductor QW/QD (near-IR): `1,000–5,000 cm⁻¹` (**6.4× to 32× too small**).
   - Organic dyes: `10–100 cm⁻¹` (**320× to 3,220× too small**).
   - Doped crystals (Nd:YAG / Nd:YVO4): `0.1–10 cm⁻¹` (**3,220× to 322,000× too small**).
   Even an idealized inversion-maintenance pump floor requires `19.9 mW` on a `100 µm × 100 µm` chip and `1.99 W` on a `1 mm × 1 mm` chip (exceeding both the `1.5 W` 4 K budget and the `100 µW` 20 mK budget).
2. **Pole-Zero Stability Proof:** Both the active dielectric and active front sheet (`G_s = -3.900 mS`, `C_sq = 0.397 fF`) are **strictly stable** (`Im(w_pole) < 0` in the `e^{-iwt}` convention). Because CPA only cancels the *excess* Au loss above radiation coupling (`G_s = Y_0 - G_in`), the total resonant damping conductance remains positive: `G_total = Y_0 + G_in + G_s = 2 Y_0 > 0`. Lasing threshold requires `|G_s| = G_in + Y_0`, leaving `57.65%` stability headroom at `9.66 µm`.
3. **Surprise Room-Temperature Win at `1064 nm` (Phase 2 OPO Probe):** At `1064 nm`, `a = 30 nm` has `k_0 a = 0.177 rad` and Drude Au has `Re(Y_in) = 8.62×10⁻⁵ S << Y_0 = 2.654×10⁻³ S`. **No active gain is required at 1064 nm!** A purely passive front sheet (`R_sq = 389.38 Ω/sq`, `C_sq = 4.74 aF`) or passive high-index absorber (`n* = 5.48 + 0.65i`) hits exact `R = 0` (`R = 6.51×10⁻³²`) directly on 30 nm Au at 300 K with zero pump power and zero Caves noise.

### 1.2 Exact Passive 300 K Alternatives (Zero Gain Required)

1. **SiC Phonon-Polariton Back Mirror inside the `30 nm` Gap (`10.5–12.0 µm`):**  
   Replacing Drude Au with 6H-SiC inside its Reststrahlen band (`w_TO = 793 cm⁻¹`, `w_LO = 969 cm⁻¹`, `gamma = 4.76 cm⁻¹`, `eps_inf = 6.7`) provides a low-loss room-temperature negative-permittivity mirror that **preserves the exact 30 nm gap** and satisfies `Re(Y_in) < Y_0`:

| SiC 300 K Wavelength (30 nm gap) | `eps_SiC` | `Re(Y_in)` (S) | Passive `R_sq` (Ω/sq) | Loaded `Q` | Front-Sheet Absorption `eta_front` | Power Residual `R` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `10.5 µm` (`28.55 THz`) | `-0.77 + 0.12i` | `1.78×10⁻⁴` | `403.84 Ω/sq` | `3.64` | `93.29%` | `0.00` |
| **`11.0 µm` (`27.25 THz`)** | **`-3.81 + 0.23i`** | **`1.47×10⁻⁴`** | **`398.74 Ω/sq`** | **`4.91`** | **`94.48%`** | **`6.67×10⁻³³`** |
| `11.5 µm` (`26.07 THz`) | `-9.61 + 0.53i` | `2.06×10⁻⁴` | `408.36 Ω/sq` | `7.95` | `92.25%` | `0.00` |
| `12.0 µm` (`24.98 THz`) | `-24.86 + 1.91i` | `4.37×10⁻⁴` | `450.90 Ω/sq` | `8.29` | `83.55%` | `0.00` |

2. **Salisbury Quarter-Wave Au Cavity (`9.659 µm` Wien Peak):**  
   Opening the Au gap from `30 nm` to **`2.3925 µm`** (`79.75×` wider) cancels the cavity susceptance and achieves exact passive `R = 0` (`R = 6.67×10⁻³³`) with a standard Salisbury resistive sheet (`R_sq = 377.82 Ω/sq`), at the cost of leaving the 30 nm Casimir regime.

---

## 2. Fix 1 — Real Superconducting-Mirror Passive `R = 0` Prototype (Mattis-Bardeen / Two-Fluid)

For a vacuum gap `a = 30 nm` backed by a superconductor with surface impedance `Z_s = R_s - i X_s` (`X_s = w mu_0 lambda_L(T)`), the input conductance is `Re(Y_in) ≈ R_s / X_eff²` where `X_eff = w mu_0 (a + lambda_L(T))`. Passive `R = 0` (`Re(Y_in) < Y_0 = 2.6544 mS`) strictly requires:
> **`R_s < R_s,max = Y_0 · X_eff²`**

| Material (`T_c`, `2Δ_0/h`, `lambda_L0`, `R_res`) | `T` | Frequency | Sub-Gap? | `R_s` (Ω) vs `R_s,max` (Ω) | Passive `R = 0`? | `R_sq` (Ω/sq) | `C_sq` (F) | Loaded `Q` | `-10 dB` / `-40 dB` Frac. BW | `eta_front` / `eta_mirror` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **NbTiN** (`15 K`, `1.15 THz`, `200 nm`, `50 nΩ`) | **`20 mK`** | **`6.0 GHz`** | **Yes** | `5.00e-8` < `3.15e-7` | **YES (WINNER)** | **`447.77`** | `2.43 nF` | `1.73×10⁴` | `1.93e-5` / `5.79e-7` | **`84.13%` / `15.87%`** |
| **NbTiN** | **`20 mK`** | **`413.8 GHz`** | **Yes** | `5.00e-8` < `1.50e-3` | **YES (WINNER)** | **`376.74`** | `0.512 pF` | `2.51×10²` | `1.33e-3` / `3.99e-5` | **`99.997%` / `0.003%`** |
| **NbTiN** | **`4.0 K`** | **`413.8 GHz`** | **Yes** | `6.21e-4` < `1.51e-3` | **YES (4 K WIN)** | **`641.45`** | `0.511 pF` | `2.50×10²` | `1.33e-3` / `4.00e-5` | **`58.73%` / `41.27%`** |
| **NbTiN** | `4.0 K` | `6.0 GHz` | Yes | `5.75e-7` > `3.17e-7` | No (over-damped) | — | — | — | — | — |
| **Nb** (`9.25 K`, `725 GHz`, `39 nm`, `20 nΩ`) | **`20 mK`** | **`6.0 GHz`** | **Yes** | `2.00e-8` < `2.84e-8` | **YES** | **`1277.69`** | `8.12 nF` | `5.76×10⁴` | `5.79e-6` / `1.74e-7` | `29.49%` / `70.51%` |
| **Nb** | **`20 mK`** | **`413.8 GHz`** | **Yes** | `2.00e-8` < `1.35e-4` | **YES** | **`376.79`** | `1.71 pF` | `8.35×10²` | `3.99e-4` / `1.20e-5` | **`99.985%` / `0.015%`** |
| **Nb** | `4.0 K` | `6.0 & 413.8 GHz` | Yes | `R_BCS > R_s,max` | No (over-damped) | — | — | — | — | — |
| **YBCO** (`92 K`, `10 THz`, `150 nm`, `50 µΩ`) | **`20 mK & 4 K`** | **`413.8 GHz`** | **Yes** | `5.00e-5` < `9.19e-4` | **YES** | **`398.43`** | `0.654 pF` | `3.20×10²` | `1.04e-3` / `3.12e-5` | **`94.55%` / `5.45%`** |
| **YBCO** | `20 mK & 4 K` | `6.0 GHz` | Yes | `5.00e-5` > `1.93e-7` | No (`R_res` 259× too high) | — | — | — | — | — |
| **Nb, NbTiN, YBCO** | `20 mK & 4 K` | **`31.04 THz` (300 K)** | **NO** | **`f > 2Δ/h` (Cooper pairs broken)** | **NO (normal metal)** | — | — | — | — | — |

All 7 passive superconducting roots achieve exact `R = 0.00` (`< 10⁻²⁴`) and have strictly stable complex-frequency poles (`Im(w_pole) < 0`).

---

## 3. Fix 2 — Cryogenic Active-Gain / Parametric CPA on 30 nm Drude Au

| Cryo Active Au Case (30 nm) | Dielectric `g_0` (cm⁻¹) | Front Sheet `R_sq` (Ω/sq) | Pole `w_pole/w_0` & Stability | Lasing Ratio `|G_s|/G_lase` | Caves Added Noise (Phase-Insens. vs Parametric) | Pump Power vs Cryo Budget |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`413.8 GHz` (4 K peak)** | `+112,175 cm⁻¹` | `-0.81 Ω/sq` | `1.00059 - 1.83e-3i` (Stable) | **`99.57%`** (`0.43%` headroom) | `0.499` ph (`3.00 dB`) vs `0` ph | `92.3 µW` (100 µm) / `9.23 mW` (1 mm) |
| **`6.0 GHz` (JPA band)** | `+43,432 cm⁻¹` | `-0.071 Ω/sq` | `1.00007 - 2.16e-4i` (Stable) | **`99.96%`** (`0.04%` headroom) | `0.500` ph (`3.01 dB`) vs **`0` ph (squeezed)** | **`~1 nW` JPA pump** (fits `100 µW` 20 mK!) |

**Verdict on Active Cryo Au:** Although a degenerate phase-sensitive JPA at `6 GHz` avoids the `3 dB` Caves noise penalty in the squeezed quadrature and easily fits inside the `100 µW` 20 mK budget (`~1 nW` pump), compensating Drude Au at `6 GHz` requires operating at **`99.96%` of lasing threshold** (`0.04%` headroom) — any minor drift triggers spontaneous self-oscillation. Replacing Au with **NbTiN** eliminates active gain entirely.

---

## 4. Nitrogen Engineering Analysis (LN2 77 K Stage & 300 K Dry N2 Purge)

### 4.1 Liquid Nitrogen (LN2, `77 K`) Stage
- **YBCO (`T_c = 92 K`) at `77 K`:** Reduced superconducting gap is **`2Δ(77 K)/h = 6.458 THz`** (`T/T_c = 0.837`), with expanded London depth `lambda_L(77 K) = 210.2 nm`.
  - **`77 K` Wien wavelength peak (`37.63 µm` / `7.967 THz`):** Exceeds `6.458 THz` — **breaks Cooper pairs** (normal-state metal, `Re(Y_in) = 64.0 mS >> Y_0`, passive `R = 0` impossible).
  - **`77 K` Wien frequency peak (`66.22 µm` / `4.527 THz`):** Sub-gap (`4.527 < 6.458 THz`), but thermal quasiparticles at `0.837 T_c` yield `R_s = 3.19 Ω` and `Re(Y_in) = 38.0 mS > Y_0` (still over-damped).
  - **`6.0 GHz` & `413.8 GHz` at `77 K`:** Both sub-gap, yet over-damped (`Re(Y_in) = 0.688 S` and `0.118 S > Y_0`) due to `R_res` and thermal quasiparticles.
- **Au/Au `30 nm` Near-Field Radiative Heat Transfer at `77 K`:**
  - Linearized conductance (`77 -> 76 K`): **`264.21 W/(m²·K)`** (compared to `734.2 W/(m²·K)` at 300 K).
  - Total radiative flux across a `30 nm` Au/Au gap from an LN2 `77 K` shield to a `4 K` stage: **`9,236.3 W/m²`**.

### 4.2 Dry N2 Gas Purge at `300 K`, `1 atm`
- **Optical Impact:** N2 is homonuclear (zero IR dipole absorption, `n = 1.000298`). Inside a `30 nm` gap at `9.66 µm`, the relative shift in `Y_in` is only **`2.14×10⁻⁷`** — virtually zero optical shift to `R = 0`.
- **Thermal Impact (Free-Molecular Ballistic Regime):** At `300 K` and `1 atm`, N2 mean free path is `lambda_mfp = 69.44 nm`, giving Knudsen number **`Kn = 2.31 > 1`** (ballistic regime, `v_bar = 476.2 m/s`). Free-molecular ballistic gas thermal conductance across the `30 nm` gap is:
  - **`80,414 W/(m²·K)`** for Au–N2 accommodation `alpha = 0.8` (**`109.5×`** larger than 300 K Au/Au NFRHT!).
  - **`120,621 W/(m²·K)`** upper bound for `alpha = 1.0` (**`164.3×`** larger than 300 K Au/Au NFRHT!).
- **Engineering Rule:** Use dry N2 purge for the **outer room-temperature optical bench enclosure** (prevents oxidation and condensation), but maintain **high vacuum (`< 10⁻⁵ Torr`) inside the `30 nm` Casimir cavity** itself so ballistic gas conduction does not swamp near-field thermal exchange.

---

## 5. Fix 3 — Ranked Buildable Benchtop Recommendation

1. **#1 Overall Winner (Cryogenic, 30 nm Gap Preserved):** **NbTiN superconducting back mirror + passive capacitive-resistive front sheet** at **`6.0 GHz` (`20 mK`, `R_sq = 447.77 Ω/sq`, `84.13%` front absorption)** or **`413.8 GHz` (`20 mK` & `4 K`, `R_sq = 376.74–641.45 Ω/sq`, up to `99.997%` front absorption)**. Zero gain, zero Caves noise, strictly stable, pairs directly with the Phase 2 `4–8 GHz` JPA.
2. **#2 Room-Temperature Passive Winner (30 nm Gap Preserved):** **300 K SiC phonon-polariton back mirror + passive front sheet at `11.0 µm`** (`R_sq = 398.74 Ω/sq`, `Q = 4.91`, `94.48%` front absorption), paired with the **300 K passive `1064 nm` OPO probe on 30 nm Au** (`R_sq = 389.38 Ω/sq`).
3. **#3 Room-Temperature Wide-Gap Fallback:** **Salisbury quarter-wave Au cavity (`2.3925 µm` gap)** at `9.66 µm` (`R_sq = 377.82 Ω/sq`).
4. **Ruled Out / Fragile:** Cryogenic active CPA on 30 nm Au (`99.96%` lasing threshold) and 300 K active bulk gain on 30 nm Au (`g_0 = 32,223 cm⁻¹`, unbuildable).
