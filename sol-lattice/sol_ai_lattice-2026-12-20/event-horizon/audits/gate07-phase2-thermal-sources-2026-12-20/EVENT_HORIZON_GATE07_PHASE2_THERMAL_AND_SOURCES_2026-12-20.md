# EVENT HORIZON — GATE_07 Phase 2: Squeezed-Vacuum Source Selection & 30 nm Casimir Stack Thermal Budget

**Date:** 2026-12-20
**Credit:** Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
**Scope:** Two-ring Event Horizon core only — Gold X Ø42.86 m, Gold Y Ø36.61 m (15° offset), Copper Z Ø25.00 m silver-clad, 40-bay brass spine, 54.03375 GW ledger.

## 1. Executive Summary and Honest Status

| Item | Status |
| --- | --- |
| GATE_07_NEGATIVE_ENERGY_WALL | **OPEN_PHYSICAL_SOURCE_REQUIRED** (HOLD_SOURCE_OPEN) |
| 30 nm ideal Casimir density (Phase 1 baseline, reproduced exactly) | −535.03 J/m³ |
| Record requirement | 1.73 × 10⁴⁰ J/m³ |
| Shortfall | **37.51 orders of magnitude** |
| Does Phase 2 close the gap? | **No.** Phase 2 designs a real, thermally stable laboratory testbed for Phase 1 Experiments 7A (Casimir force / gap bench) and 7B (cryogenic squeezed-vacuum). It does not close the 37.51-order exotic-energy gap. |
| Physical hardware built or measured | None. All numbers are analytical / planning values. |

**Primary recommendation for Experiment 7B:** **S1 — 1064 nm PPKTP OPO** (highest optical single-mode negative-energy density, ≈0.60 J/m³ at 15 dB generated) **plus S4 — 4–8 GHz Josephson parametric amplifier at 10–20 mK** (narrowband, lowest pump power, thermal photon occupancy 5.6 × 10⁻⁷ at 20 mK, cleanest cryogenic low-noise microwave verification).

**Key thermal finding for Experiment 7A:** at 30 nm the gap is deep in the quantum Casimir regime at every temperature studied (a/λ_T = 0.0039 at 300 K), so cryogenic operation is justified by **gap thermal-drift stability** and **microwave thermal-noise suppression**, not by thermal photons erasing the Casimir pressure. Silicon and fused silica gap loops gain orders of magnitude in drift tolerance at 4 K.

## 2. Phase 1 Alignment (read-only source)

| Quantity | Phase 1 | Phase 2 |
| --- | --- | --- |
| ρ_C at 30 nm | −535.031182 J/m³ | −535.031182 J/m³ (match) |
| Orders short at 30 nm | 37.5097 | 37.5097 |
| Casimir pressure at 30 nm | 1605.09 Pa | 1605.09 Pa |
| Optical squeezed vacuum 15 dB, 1064 nm | 0.600364 J/m³ (40.46 orders short) | 0.600364 J/m³ (reproduced) |
| Microwave squeezed vacuum 15 dB, 5 GHz | 5.95 × 10⁻²⁰ J/m³ (59.46 orders short) | same formula used |
| Squeezing parameter r at 15 dB | 1.72694 | 1.72694 |

## 3. Squeezed-Vacuum Source Candidate Matrix

Physics used:

- Squeezing parameter: r = S_dB · ln(10) / 20; squeezed-quadrature variance V = e^(−2r) = 10^(−S_dB/10).
- Loss-degraded variance: **V_out = η·e^(−2r) + (1 − η)**, η = 1 − loss. Observed squeezing = −10·log10(V_out).
- Loss ceiling for infinitely strong squeezing: −10·log10(loss). **5 % loss caps any source at 13.01 dB; 10 % loss caps it at 10.00 dB.**
- Single-mode peak negative-energy density (Phase 1 convention): |ρ| = ½(1 − V)·ħω / (λ/2)³, with V the (loss-degraded) squeezed variance. This is negative only during part of each optical cycle and is bounded by quantum inequalities; it is a lab-scale single-mode scale, not an engine source.

### 3.1 Candidates

| ID | Architecture | Generated squeezing | r | e^(−2r) | Peak \|ρ\| generated (J/m³) | Orders short | Pump | Cold-stage heat | TRL | Cost band (USD, planning) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | 1064 nm CW PPKTP bow-tie / hemilithic OPO (AEI Hannover / LIGO-class) | 15 dB (measured record, Vahlbruch et al. PRL 117, 110801, 2016) | 1.7269 | 0.03162 | 0.6004 | 40.46 | 532 nm, 0.05–0.3 W | none (room temp) | 6–8 | 150k–500k |
| S2 | 1550 nm telecom fiber-coupled PPLN/PPKTP OPO | 10–12 dB (nominal 12) | 1.3816 | 0.06310 | 0.129 | 41.13 | 775 nm, 0.05–0.3 W | none (room temp) | 6–8 | 80k–300k |
| S3 | Integrated Si₃N₄ Kerr microresonator chip | 1–4 dB off-chip (nominal 3) | 0.3454 | 0.50119 | 0.0687 | 41.40 | 0.01–0.2 W on chip | none (room temp) | 3–5 | 50k–250k |
| S4 | Cryogenic 4–8 GHz JPA at 10–20 mK (modelled at 6 GHz) | 8–10 dB (nominal 10) | 1.1513 | 0.10000 | 1.15 × 10⁻¹⁹ | 59.18 | ≤ ~1 nW | 0.1–1 nW | 5–7 | 750k–2.5M (7B dilution fridge band) |
| S5 | Cryogenic 4–8 GHz JTWPA at 10–20 mK (modelled at 6 GHz) | 6–8 dB (nominal 8) | 0.9210 | 0.15849 | 1.07 × 10⁻¹⁹ | 59.21 | ~10–100 nW | 1–20 nW | 4–6 | 750k–2.5M (7B dilution fridge band) |

Cost bands, TRL and pump powers are planning estimates, not vendor quotes.

### 3.2 Loss-degraded squeezing

| Loss | Loss ceiling (infinite squeezing) | From 15 dB (S1) | From 12 dB (S2) | From 10 dB (S4) | From 8 dB (S5) | From 4 dB |
| --- | --- | --- | --- | --- | --- | --- |
| 1 % | 20.00 dB | 13.84 dB | 11.40 dB | 9.63 dB | 7.78 dB | 3.93 dB |
| 2 % | 16.99 dB | 12.93 dB | 10.87 dB | 9.28 dB | 7.56 dB | 3.87 dB |
| 3 % | 15.23 dB | 12.17 dB | 10.40 dB | 8.96 dB | 7.36 dB | 3.81 dB |
| 5 % | **13.01 dB** | **10.97 dB** | 9.59 dB | 8.39 dB | 6.98 dB | 3.68 dB |
| 10 % | **10.00 dB** | **8.91 dB** | 8.05 dB | 7.21 dB | 6.15 dB | 3.39 dB |
| 15 % | 8.24 dB | 7.52 dB | 6.91 dB | 6.29 dB | 5.46 dB | 3.11 dB |
| 20 % | 6.99 dB | 6.47 dB | 6.01 dB | 5.53 dB | 4.86 dB | 2.85 dB |

Reading the brief's "5 % optical loss caps observed squeezing to ~13 dB and 10 % caps it to ~10 dB": those are the ceilings for infinitely strong generated squeezing. A real 15 dB source observed through 5 % total loss shows **10.97 dB**, and through 10 % loss **8.91 dB**. To observe ~13 dB from a 15 dB source the total loss budget must be about 1 %.

Loss-degraded peak negative-energy density:

| Source | Loss | Observed | Peak \|ρ\| (J/m³) |
| --- | --- | --- | --- |
| S1 1064 nm | 5 % | 10.97 dB | 0.570 |
| S1 1064 nm | 10 % | 8.91 dB | 0.540 |
| S2 1550 nm | 10 % | 8.05 dB | 0.116 |
| S4 6 GHz JPA | 5 % | 8.39 dB | 1.09 × 10⁻¹⁹ |
| S5 6 GHz JTWPA | 10 % | 6.15 dB | 9.66 × 10⁻²⁰ |

Because |ρ| saturates toward ½ħω/(λ/2)³, loss hurts the observed dB far more than the density scale; even lossless, S1 stays 40.46 orders short of 1.73 × 10⁴⁰ J/m³.

### 3.3 Thermal photon occupancy n_th = 1/(exp(hf/k_B T) − 1)

| Source frequency | 300 K | 77 K | 4 K | 20 mK |
| --- | --- | --- | --- | --- |
| 1064 nm (S1) | 2.7 × 10⁻²⁰ | ~0 | ~0 | ~0 |
| 1550 nm (S2, S3) | 3.7 × 10⁻¹⁴ | ~0 | ~0 | ~0 |
| 6 GHz (S4, S5) | 1041 | 267 | 13.4 | **5.6 × 10⁻⁷** |

Microwave squeezed vacuum is only clean at millikelvin temperatures; optical squeezing is thermal-noise free at room temperature.

### 3.4 Selection

| Rank | Source | Role |
| --- | --- | --- |
| Primary | S1 1064 nm PPKTP OPO | Highest optical negative-energy density; room temperature; mature (LIGO-class) |
| Primary | S4 4–8 GHz JPA, 10–20 mK | Cleanest cryogenic microwave verification; nW-class pump; narrowband |
| Secondary | S2 1550 nm fiber squeezer | Compact telecom alternative, lower thermal lensing |
| Secondary | S5 JTWPA | Broadband GHz squeezing; higher pump (10–100 nW) and insertion loss |
| Not primary | S3 Si₃N₄ chip | Lowest SWaP, but 1–4 dB off-chip today |

## 4. 30 nm Casimir Stack — Thermal and Mechanical Budget

### 4.1 Near-field radiative heat transfer at 30 nm

Model: fluctuational electrodynamics (Polder–van Hove) between two parallel half-spaces, propagating + evanescent, s and p. Gold: local Drude (ħω_p = 9.03 eV, ħγ = 0.053 eV, room-temperature parameters held at all T; no nonlocal correction). SiO₂: three-oscillator Lorentz model (Palik-type). Far-field reference: same model at 1 mm. ΔT ≈ 0.2 % of T around each temperature. Local Drude can overestimate metal near-field transfer at the smallest gaps and lowest T; treat cryogenic Au/Au ratios as model upper-scale values.

| Pair | T | Blackbody flux (W/m²) | Near-field 30 nm (W/m²) | NF / blackbody | NF / far-field (same pair) | NF conductance (W/m²·K) |
| --- | --- | --- | --- | --- | --- | --- |
| Au/Au | 300 K | 3.68 | 440.8 | 120 | 1.6 × 10⁴ | 734 |
| SiO₂/SiO₂ | 300 K | 3.68 | 1134 | 308 | 438 | 1888 |
| SiO₂/Au | 300 K | 3.68 | 1.57 | 0.43 | 30 | 2.61 |
| Au/Au | 77 K | 0.0160 | 41.0 | 2566 | 3.8 × 10⁵ | 266 |
| SiO₂/SiO₂ | 77 K | 0.0160 | 0.160 | 10.0 | 13.3 | 1.04 |
| SiO₂/Au | 77 K | 0.0160 | 1.97 × 10⁻³ | 0.12 | 10.4 | 0.0128 |
| Au/Au | 4 K | 1.22 × 10⁻⁷ | 0.0248 | 2.0 × 10⁵ | 1.4 × 10⁸ | 2.96 |
| SiO₂/SiO₂ | 4 K | 1.22 × 10⁻⁷ | 4.70 × 10⁻⁷ | 3.85 | 4.9 | 5.6 × 10⁻⁵ |
| SiO₂/Au | 4 K | 1.22 × 10⁻⁷ | 3.85 × 10⁻⁹ | 0.032 | 8.5 | 4.6 × 10⁻⁷ |
| Au/Au | 20 mK | 7.99 × 10⁻¹⁶ | 4.78 × 10⁻⁸ | 6.0 × 10⁷ | 4.7 × 10⁸ | 1.1 × 10⁻⁴ |
| SiO₂/SiO₂ | 20 mK | 7.99 × 10⁻¹⁶ | 3.07 × 10⁻¹⁵ | 3.85 | 1.08 | 7.0 × 10⁻¹² |
| SiO₂/Au | 20 mK | 7.99 × 10⁻¹⁶ | 6.09 × 10⁻¹⁸ | 0.0076 | 5.0 | 1.4 × 10⁻¹⁴ |

Findings:

- At 300 K the 30 nm enhancement over blackbody is ~120× (Au/Au) and ~310× (SiO₂/SiO₂). Relative to the far-field exchange of the same pair, Au/Au reaches ~1.6 × 10⁴× because gold has very low far-field emissivity. This brackets the 100×–10,000× band in the Phase 2 scope.
- SiO₂/Au at 30 nm is **below** blackbody (0.43×) at 300 K: the mixed pair does not couple surface modes efficiently. The Casimir plates themselves are Au/Au.
- For a 100 µm × 100 µm Au/Au plate with ΔT ≈ 0.6 K at 300 K, near-field power is ~4.4 µW; at 4 K (ΔT ≈ 8 mK) ~0.25 nW. This is plate-to-plate exchange that equalizes plate temperatures; it is not a cryostat load unless one plate is thermally anchored differently.
- Au/Au near-field conductance stays large down to 4 K in the local Drude model, which helps thermal equilibration of the two plates.

### 4.2 Thermal Casimir correction

λ_T = ħc / (k_B T). Ideal-metal low-temperature pressure correction: P(T)/P(0) = 1 + (1/3)(2a k_B T / ħc)⁴ for a k_B T / ħc ≪ 1.

| T | λ_T | a/λ_T (a = 30 nm) | Ideal-metal relative pressure correction | 6 GHz n_th |
| --- | --- | --- | --- | --- |
| 300 K | 7.633 µm | 3.93 × 10⁻³ | 1.27 × 10⁻⁹ | 1041 |
| 77 K | 29.74 µm | 1.01 × 10⁻³ | 5.5 × 10⁻¹² | 267 |
| 4 K | 572.5 µm | 5.24 × 10⁻⁵ | 4.0 × 10⁻¹⁷ | 13.4 |
| 20 mK | 0.1145 m | 2.62 × 10⁻⁷ | 2.5 × 10⁻²⁶ | 5.6 × 10⁻⁷ |

**30 nm stays deep in the quantum regime even at 300 K (a ≪ λ_T).** Cryogenic operation (4 K / 20 mK) is required for **thermal-drift stability** and **microwave squeezed-vacuum noise suppression**, not because thermal photons erase the 30 nm Casimir pressure. The finite-conductivity pressure correction is quantified separately below. Phase 1's 0.578 screening factor is an illustrative energy-density factor; it is a different observable and must not be directly replaced by the pressure ratios below.

#### 4.2.1 Zero-temperature Lifshitz finite-conductivity correction

A new numerical solver evaluates the zero-temperature Lifshitz pressure for identical, planar, semi-infinite Au half-spaces. It uses local Drude and plasma dielectric responses, Gauss-Legendre quadrature in dimensionless frequency and angle (order 96 per dimension, frequency cutoff 50), and an analytic perfect-reflector control. Reduction factors are the magnitudes relative to the ideal-metal pressure; the listed sensitivity range spans model choices and damping parameters, **not a statistical confidence interval**.

| Gap | Ideal pressure (Pa) | Drude γ = 34.5 meV | Drude γ = 53 meV | Plasma |
| --- | ---: | ---: | ---: | ---: |
| 30 nm | 1605.09 | 0.195775 | 0.195205 | 0.196988 |
| 100 nm | 13.0013 | 0.437477 | 0.435012 | 0.443279 |
| 300 nm | 0.160509 | 0.698615 | 0.693503 | 0.711149 |
| 500 nm | 0.0208020 | 0.791658 | 0.785791 | 0.806294 |
| 1000 nm | 0.00130013 | 0.878258 | 0.872103 | 0.894059 |

At 30 nm the calculated Au/Au pressure magnitude is about 314 Pa, compared with the 1605 Pa ideal-metal baseline. These are pressure ratios for the stated planar optical models; the Phase 1 factor of 0.578 applies to an approximate energy-density estimate and is not directly comparable. No corrected energy density is inferred from this pressure calculation. The results do not change the Phase 1 ideal-Casimir baseline or close the Gate 07 source requirement. The pressure reduction factors agree with previously recorded project theory factors at the tabulated precision. This is a theory-code cross-check, **not** a fit to experimental measurements.

Model references: Lambrecht & Reynaud, *Eur. Phys. J. D* 8, 309–318 (2000), [doi:10.1007/s100530050041](https://doi.org/10.1007/s100530050041); Genet, Lambrecht & Reynaud, *Phys. Rev. A* 62, 012110 (2000), [doi:10.1103/PhysRevA.62.012110](https://doi.org/10.1103/PhysRevA.62.012110). Decca et al., *Phys. Rev. D* 75, 077101 (2007), [doi:10.1103/PhysRevD.75.077101](https://doi.org/10.1103/PhysRevD.75.077101), is a measurement reference, but machine-readable measurement data are not included here; no point-by-point data validation was performed.

Limitations: zero temperature, identical planar half-spaces, local Drude/plasma response, and no tabulated optical spectrum, roughness, patch-potential, or finite-size corrections. The 30 ± 0.5 nm pressure sensitivity is reported by the generated results JSON as a gap-tolerance calculation, not as model uncertainty.

### 4.3 Gap stability and thermal-expansion drift

Δa = α(T) · L_spacer · ΔT; allowable ΔT = 0.5 nm / (|α| · L_spacer) to hold **30 nm ± 0.5 nm** (±1.667 % gap, which is −6.40 % / +6.95 % in pressure because P ∝ a⁻⁴).

Data sources: Si — NIST cryogenic fit (0–600 K); Invar M93 — JPL cryo-dilatometer polynomial (35–305 K), below 35 K modelled as α(35 K)·(T/35 K)³; fused silica — Okaji et al., Cryogenics 35 (1995) 889 (NIST SRM 739, 6–273 K, 300 K by extension); Zerodur — SCHOTT class 0 tolerance 0 ± 0.020 ppm/K (0–50 °C), TAILORED Cryo < 0 ± 0.1 ppm/K to ~90 K, below 90 K the 0.1 ppm/K bound is a conservative assumption.

| Material | α 300 K (1/K) | α 77 K | α 4 K | \|α\| 300 K / \|α\| 4 K |
| --- | --- | --- | --- | --- |
| Si | +2.614 × 10⁻⁶ | −4.757 × 10⁻⁷ | +3.07 × 10⁻¹¹ | 8.5 × 10⁴ |
| Invar-36 (M93) | +1.259 × 10⁻⁶ | +8.29 × 10⁻⁷ | −2.65 × 10⁻⁹ (model) | 475 |
| Zerodur (bound) | 0.020 × 10⁻⁶ | 0.10 × 10⁻⁶ (bound) | 0.10 × 10⁻⁶ (assumed bound) | 0.2 (bound ratio) |
| Fused silica | +4.53 × 10⁻⁷ | −7.14 × 10⁻⁷ | −1.23 × 10⁻⁹ | 370 |

Allowable ΔT to hold ±0.5 nm:

| Material | Loop 1 mm, 300 K | Loop 1 mm, 4 K | Loop 10 mm, 300 K | Loop 10 mm, 4 K | Loop 30 nm, 300 K |
| --- | --- | --- | --- | --- | --- |
| Si | **0.191 K** | **1.63 × 10⁴ K** | 0.0191 K | 1628 K | 6375 K |
| Invar-36 | 0.397 K | 188 K (model) | 0.0397 K | 18.8 K | 1.3 × 10⁴ K |
| Zerodur | 25 K | ≥ 5 K (bound) | 2.5 K | ≥ 0.5 K (bound) | 8.3 × 10⁵ K |
| Fused silica | 1.10 K | 408 K | 0.110 K | 40.8 K | 3.7 × 10⁴ K |

Findings:

- With a realistic 1 mm metrology loop at 300 K, silicon needs temperature held to **0.19 K**, fused silica to 1.1 K, Invar to 0.40 K, Zerodur class 0 to ~25 K.
- At 4 K, silicon's CTE drops by ~8.5 × 10⁴, so the same 1 mm silicon loop tolerates far more than any realistic temperature swing; fused silica gains ~370×.
- Zerodur is the best room-temperature choice, but it does not gain at cryogenic temperature the way silicon and fused silica do.
- Design rule: keep the gap-setting mechanical loop as short as possible and use a closed-loop gap servo.

### 4.4 Heat-load rollup and cryostat sizing (planning estimates)

**4 K pulse-tube stage (capacity 0.5–1.5 W):**

| Load | Low (W) | High (W) |
| --- | --- | --- |
| Piezo / MEMS actuator dissipation | 1 × 10⁻⁶ | 1 × 10⁻⁴ |
| Laser interferometer readout absorption | 1 × 10⁻⁵ | 1 × 10⁻³ |
| Electrostatic patch / contact-resistance heating | 1 × 10⁻⁹ | 1 × 10⁻⁶ |
| Radiation from 50 K shield (0.05–0.10 m², ε 0.05–0.10) | 8.9 × 10⁻⁴ | 3.5 × 10⁻³ |
| Harness conduction from 50 K | 1 × 10⁻³ | 2 × 10⁻² |
| Mechanical support conduction | 1 × 10⁻³ | 1 × 10⁻² |
| **Total** | **2.9 × 10⁻³** | **3.46 × 10⁻²** |

Margin: 0.5 W / 34.6 mW = **14.4×** worst case; 1.5 W / 34.6 mW = 43×. **Fits.**

**20 mK dilution mixing chamber (capacity 10–100 µW), low-power readout (≤ 1 µW):**

| Load | Low (W) | High (W) |
| --- | --- | --- |
| Piezo / MEMS dissipation | 1 × 10⁻⁹ | 1 × 10⁻⁶ |
| Readout absorption (low power) | 1 × 10⁻⁷ | 1 × 10⁻⁶ |
| Patch / contact heating | 1 × 10⁻¹² | 1 × 10⁻⁹ |
| JPA pump dissipation (S4) | 1 × 10⁻¹⁰ | 1 × 10⁻⁹ |
| JTWPA pump dissipation (S5) | 1 × 10⁻⁹ | 2 × 10⁻⁸ |
| Radiation through shield apertures | 1 × 10⁻⁹ | 1 × 10⁻⁷ |
| Harness conduction | 5 × 10⁻⁷ | 5 × 10⁻⁶ |
| Support conduction | 5 × 10⁻⁷ | 3 × 10⁻⁶ |
| **Total** | **1.10 × 10⁻⁶** | **1.01 × 10⁻⁵** |

Margin: 100 µW / 10.1 µW = **9.9×** for a large fridge; 10 µW / 10.1 µW = **0.99×** for a small fridge — **marginal, no margin** at the worst-case high loads. Use a dilution fridge with ≥ 100 µW at the mixing chamber, or cut harness and support conduction.

**20 mK with the full 10 µW–1 mW interferometer band brought to the mixing chamber:** total high ≈ 1.01 mW, margin 0.10× (100 µW fridge) to 0.01× — **does not fit**. Rule: keep optical readout absorption at the mixing chamber ≤ ~1 µW, dump interferometer heat at 4 K, or use a low-power cryogenic capacitive / microwave-cavity gap sensor.

### 4.5 Pull-in / stiction and maximum stable plate size at 30 nm

- Casimir pressure: P_C = π²ħc / (240 a⁴) = **1605.09 Pa** at 30 nm.
- Pressure gradient: dP_C/da = −4 P_C / a = −2.140 × 10¹¹ Pa/m.
- Stability against snap-in: **k/A > 4 P_C / a = 2.140 × 10¹¹ N/m³**.
- Reference Phase 1 plate (100 µm radius): force 50.4 µN; minimum stiffness 6723 N/m.
- Gravity loading of a 10 µm silicon plate is 0.228 Pa, only 0.014 % of the Casimir pressure.

Silicon cantilever (k = E w t³ / (4 L³), k/A = E t³ / (4 L⁴), E = 169 GPa):

| Thickness | Max stable length | Tip deflection under Casimir load at limit | Root stress at limit |
| --- | --- | --- | --- |
| 1 µm | 21.1 µm | 2.81 nm | 4.28 MPa |
| 5 µm | 70.5 µm | 2.81 nm | 1.91 MPa |
| 10 µm | **118.5 µm** | 2.81 nm | 1.35 MPa |
| 20 µm | 199.4 µm | 2.81 nm | 0.96 MPa |
| 50 µm | 396.3 µm | 2.81 nm | 0.61 MPa |
| 100 µm | 666.6 µm | 2.81 nm | 0.43 MPa |

Clamped circular silicon plate (centre stiffness k = 16πD/R², ν = 0.28; conservative):

| Thickness | Max stable radius | Max stable area |
| --- | --- | --- |
| 1 µm | 32.7 µm | 3358 µm² |
| 5 µm | 109.3 µm | 3.75 × 10⁴ µm² |
| 10 µm | 183.8 µm | 1.06 × 10⁵ µm² |
| 20 µm | 309.2 µm | 3.00 × 10⁵ µm² |
| 50 µm | 614.7 µm | 1.19 × 10⁶ µm² |
| 100 µm | 1033.9 µm | 3.36 × 10⁶ µm² |

Gap dependence (10 µm cantilever):

| Gap | P_C (Pa) | k_min/A (N/m³) | Max cantilever length |
| --- | --- | --- | --- |
| 30 nm | 1605.1 | 2.140 × 10¹¹ | 118.5 µm |
| 50 nm | 208.0 | 1.664 × 10¹⁰ | 224.5 µm |
| 100 nm | 13.0 | 5.201 × 10⁸ | 533.9 µm |
| 200 nm | 0.813 | 1.625 × 10⁷ | 1270 µm |
| 500 nm | 0.0208 | 1.664 × 10⁵ | 3992 µm |

Stiction: once contact occurs, Casimir + van der Waals adhesion and capillary forces make release difficult. Use hard stops / anti-stiction bumps, approach from the Phase 1 50–500 nm range, and keep the closed-loop servo engaged.

## 5. Recommended Phase 2 Lab Hardware Stack and Thermal Layout

**Experiment 7A — 30 nm Casimir gap bench**

1. Gap-setting loop: silicon (cryogenic) or Zerodur class 0 (room temperature), loop length ≤ 1 mm where possible.
2. Au-coated plates / sphere-plate, hard stops and anti-stiction bumps; plate compliance sized to k/A > 2.14 × 10¹¹ N/m³ at 30 nm (e.g., 10 µm silicon cantilever ≤ ~118 µm long, with safety factor ≥ 3 on stiffness).
3. Closed-loop piezo nanopositioner; low-power gap readout (interferometric at 4 K stage, capacitive / microwave cavity at 20 mK).
4. Thermal stages: 300 K → 50 K shield → 4 K pulse tube (0.5–1.5 W) → optional 20 mK mixing chamber (≥ 100 µW recommended).
5. Vibration isolation and vacuum < 10⁻⁶ Torr (Phase 1 spec).

**Experiment 7B — squeezed-vacuum sources**

1. Optical arm: 1064 nm PPKTP OPO + SHG pump + balanced homodyne; total loss budget target ≤ 3 % to observe ≥ 12 dB.
2. Microwave arm: 4–8 GHz JPA at the mixing chamber, JTWPA optional for broadband; cryogenic circulators, HEMT chain, homodyne tomography.
3. Telecom arm (secondary): 1550 nm fiber-coupled PPLN/PPKTP squeezer.

## 6. Verification

- Test suite: 37 unit tests, **37 PASS, 0 FAIL, 0 ERROR** (see test_output.txt).
- `SHA256SUMS` records hashes of the exact Git blob bytes used in the download archives. A Windows checkout may use different line endings, so raw checkout hashes can differ.
- Checks include Phase 1 baseline match, loss-degraded squeezing, loss ceilings, thermal wavelength, NFRHT enhancement, CTE at 300 K vs 4 K, drift tolerance, pull-in stiffness, heat-load rollup, honest HOLD_SOURCE_OPEN, exact Muse credit line, absence of the previous coder name, zero references to other projects or to any other ring count, and Omega-clean Python (0 comments, 0 docstrings, 0 dollar signs).

## 7. Status Statement

GATE_07_NEGATIVE_ENERGY_WALL = **OPEN_PHYSICAL_SOURCE_REQUIRED** (HOLD_SOURCE_OPEN). Phase 2 provides source selection and a thermally stable testbed design for Experiments 7A and 7B. It does **not** close the 37.51-order gap between −535.03 J/m³ (30 nm ideal Casimir) and 1.73 × 10⁴⁰ J/m³.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
