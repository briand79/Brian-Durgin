# Event Horizon — GATE_07 Negative-Energy Wall Engineering & Experimental Research Package

**Date:** 2026-12-20  
**Credit:** Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok.  
**Scope:** Paper and analytical research plus a buildable Phase-1 lab plan. Event Horizon only, two-ring core.

## Executive status

| Item | Value |
|---|---|
| GATE_07_NEGATIVE_ENERGY_WALL | **OPEN_PHYSICAL_SOURCE_REQUIRED** |
| Sub-status | **HOLD_SOURCE_OPEN** |
| Record demand at v = c | 1.73e40 J/m³ |
| Ideal Casimir at 30 nm (record safe floor) | -535.03 J/m³ |
| Gap | **37.51 orders of magnitude** |
| Physical exotic source built? | No. None is claimed. |
| Gap closed? | No. |

Nothing in this package closes Gate 7. Standard quantum field theory gives real but tiny negative energy densities. Quantum inequalities limit how deep and how long negative energy can last. Metric-side ideas can lower the demand or, for subluminal positive-energy shells, remove the exotic requirement, but none of them produces a superluminal exotic wall.

## Two-ring core of record

| Item | Value |
|---|---|
| Gold X | Ø 42.86 m |
| Gold Y | Ø 36.61 m, 15° offset |
| Brass spine | 40-bay hollow, Ø 29.91 m |
| Copper Z | silver-clad, Ø 25.00 m |
| Crystals / bays | 20 crystals / 40 bays |
| Ledger | 54.03375 GW |
| Engine bubble | 46 m |
| Cone | 57.9° |

## 1. Audit of existing Gate 7 source files (read-only)

| File | Verified result |
|---|---|
| `10_Casimir_Negative/verify_002_casimir_squeezed_vacuum.py` | rho(100 nm) = -4.33375 J/m3, 39.6012 orders short |
| `10_Casimir_Negative/verify_002_exotic_term_hunt.py` | 18/18 PASS; 37.51 orders at 30 nm; gap needed 1.26e-17 m; QI duration at need 3.83e-26 s |
| `10_Casimir_Negative/verify_002_negative_energy_survey.py` | 14/14 PASS; 1 nm ideal 31.6 short; QI 1 fs 41.7 short; QI 1 s 101.7 short |
| `09_Tests_Verification/verify_002_casimir_engine_core_room.py` | 12/12 PASS; historical 16-crystal ledger line 34.7+15.467=50.167 GW |
| `09_Tests_Verification/verify_002_casimir_plates_nitrogen.py` | 16/16 PASS on a copy (script writes its own result files); shell R=25 m total -0.126 J at 30 nm; pressure 1605 Pa |
| `09_Tests_Verification/verify_002_measured_exotic_source_outside_planet.py` | 14/14 PASS; every listed off-planet measured density positive and far below need |
| `09_Tests_Verification/verify_002_vacuum.py` | ALL PASS when run with mpmath (module absent from system python; run via uv --with mpmath) |
| `negzero_search/TESLA_RINGS_NEGATIVE_ENERGY_CHECK.py` | 5/5 PASS; uses requirement 1.656e40 so 30 nm shortfall prints 37.49; classical EM densities positive |
| `12_Formulas_Studies/verify_002_smaller_engine_scaling.py` | 10/10 PASS; speed match Casimir 1.58e-20 c; wall factor 6.32e19 |
| `event_horizon_gate08_2026-12-20/gate08_results_2026-12-20.json` | GATE_07_NEGATIVE_ENERGY_WALL = OPEN_PHYSICAL_SOURCE_REQUIRED; HOLD_SOURCE_OPEN; 37.51 orders short at 30 nm (-535.03 J/m3 vs 1.73e40 J/m3) |

All original files were run from copies or read only; SHA-256 of the originals is unchanged before and after this work.

## 2. Baseline confirmation

Formula: ρ_C(a) = −π² ħ c / (720 a⁴). Orders short = log₁₀(1.73e40 / |ρ_C|).

| Gap (nm) | Ideal ρ (J/m³) | Orders short (ideal) | Plasma-model factor (Au) | Orders short (plasma model) | Regime |
|---:|---:|---:|---:|---:|---|
| 100 | -4.334e+00 | 39.60 | 0.820 | 39.69 | finite_conductivity_correction_required |
| 50 | -6.934e+01 | 38.40 | 0.695 | 38.55 | finite_conductivity_correction_required |
| 30 | -5.350e+02 | 37.51 | 0.578 | 37.75 | finite_conductivity_correction_required |
| 20 | -2.709e+03 | 36.81 | 0.477 | 37.13 | below_record_30nm_safe_floor_ideal_formula_unreliable |
| 10 | -4.334e+04 | 35.60 | 0.313 | 36.11 | below_record_30nm_safe_floor_ideal_formula_unreliable |
| 5 | -6.934e+05 | 34.40 | 0.186 | 35.13 | near_atomic_scale_continuum_model_breaks_down |
| 2 | -2.709e+07 | 32.81 | 0.084 | 33.88 | near_atomic_scale_continuum_model_breaks_down |
| 1 | -4.334e+08 | 31.60 | 0.044 | 32.96 | near_atomic_scale_continuum_model_breaks_down |

- Casimir gap that would reach 1.73e40 J/m³ by the ideal formula: 1.258e-17 m.
- Au/Ag plasma wavelength ≈ 137.8 nm. Record safe floor 30 nm. Below about the plasma wavelength (~138 nm for Au/Ag) finite conductivity lowers the magnitude; below ~10 nm roughness, patch potentials and nonlocal response dominate; at ~1 nm the gap is a few atomic spacings (Au lattice constant 0.408 nm) and the continuum ideal formula is not physical.
- Holes audit 2026-12-19: real gold about 0.44x ideal at 100 nm, which makes the shortfall larger, not smaller.
- The plasma-model factor is an illustrative interpolation, not a Lifshitz computation; it shows finite conductivity makes the shortfall larger.

## 3. Source-side mechanisms trade study

Ford-Roman quantum inequality (massless scalar): the sampled negative density obeys ∫ ρ(t) w(t) dt ≥ −3 ħ / (32 π² c³ τ⁴). Electromagnetic form: coefficient 3/(16 π²).

| Mechanism | Magnitude (J/m³) | Sign | Orders short of 1.73e40 | Basis / status |
|---|---:|---|---:|---|
| Static Casimir Au/Au ideal, 30 nm (record safe floor) | 5.350e+02 | negative | 37.51 | ideal conductor formula / MODEL_IDEAL |
| Static Casimir Au/Au real gold, 100 nm (record factor 0.44) | 1.907e+00 | negative | 39.96 | holes audit record factor 0.44 x ideal / RECORD_ESTIMATE |
| Static Casimir Au/Au, 30 nm, plasma-model finite conductivity | 3.091e+02 | negative | 37.75 | illustrative interpolation factor x/(1+x), x = 2 pi a / lambda_p; not a Lifshitz computation / ILLUSTRATIVE_MODEL |
| Static Casimir Nb/Nb superconducting, 30 nm, plasma-model | 3.215e+02 | negative | 37.73 | Nb plasma energy ~9.9 eV; superconductivity removes dissipation but not the plasma cutoff / ILLUSTRATIVE_MODEL |
| Static Casimir ideal formula extrapolated to 1 nm (not physical) | 4.334e+08 | negative | 31.60 | ideal formula only; continuum model invalid at atomic scale / EXTRAPOLATION_NOT_PHYSICAL |
| Static Casimir ideal formula extrapolated to 10 nm | 4.334e+04 | negative | 35.60 | below record 30 nm safe floor / EXTRAPOLATION_BELOW_FLOOR |
| Dynamical Casimir effect, SQUID coplanar waveguide (Wilson et al. 2011 regime, ~10 GHz) | 1.967e-18 | net positive radiated photon pairs; negative excursions only within quantum-inequality limits | 57.94 | one quantum hbar omega per (lambda/2)^3 mode volume; optimistic upper scale, not a measurement / THEORETICAL_SCALE |
| Microwave squeezed vacuum, 15 dB, 5 GHz | 5.954e-20 | negative during part of each cycle | 59.46 | peak magnitude ~ sinh(r) e^-r hbar omega / V_mode, V_mode = (lambda/2)^3; squeezing record class ~15 dB / THEORETICAL_SCALE |
| Optical squeezed vacuum, 15 dB, 1064 nm | 6.004e-01 | negative during part of each cycle | 40.46 | same single-mode scale, V_mode = (lambda/2)^3 / THEORETICAL_SCALE |
| Hyperbolic / metamaterial Casimir cavity (x100 generous enhancement of 10 nm ideal) | 4.334e+06 | negative | 33.60 | existing exotic-term-hunt record check: x100 variant still 33.60 orders short; realistic enhancements are order-unity / HYPOTHETICAL_ENHANCEMENT |
| Ford-Roman QI ceiling for 1 fs sampling (massless scalar) | 3.718e-02 | negative magnitude ceiling | 41.67 | \|rho\| <= 3 hbar / (32 pi^2 c^3 tau^4) averaged over sampling time tau / BOUND |
| Ford-Roman QI ceiling for 1 s sampling (massless scalar) | 3.718e-62 | negative magnitude ceiling | 101.67 | longer negative pulses must be weaker / BOUND |

- Best physically valid static-gap value: Static Casimir Au/Au ideal, 30 nm (record safe floor), 5.350e+02 J/m³, **37.51 orders short**.
- Quantum-inequality sampling time at the required density: 3.829e-26 s (scalar), 4.553e-26 s (EM); length c·τ ≈ 1.148e-17 m.
- No real laboratory mechanism produces sustained macroscopic negative energy density anywhere near 1.73e40 J/m3. Quantum inequalities force any deeper negative excursion to be shorter-lived, with payback by neighbouring positive energy.

## 4. Metric-demand-side reduction trade study

Alcubierre equatorial energy density: ρ = −(c⁴ / 32πG) (v_s/c)² (df/dr_s)², f = [tanh σ(r_s+R) − tanh σ(r_s−R)] / [2 tanh σR]. Peak |ρ| scales as (v/c)² σ² ≈ (v/c)² / Δ².
The integrated energy below is the Eulerian-observer energy density integrated over a constant-time spatial slice, not the ADM mass. Its spherical angular factor is ∫sin²θ dΩ = 8π/3. Earlier versions used 4π/3 and understated this integral and its mass-equivalent columns by a factor of two.

The recorded 1.73e40 J/m3 equals the Alcubierre equatorial peak for R = 23 m at sigma about 0.24 /m (wall 10-90 thickness about 9.16 m); at sigma = 1 /m the peak would be 3.010e+41 J/m3.

### 4.1 Wall-thickness scaling, 46 m bubble (R = 23 m), v = c

| σ (1/m) | Wall 10–90 thickness (m) | Peak \|ρ\| (J/m³) | Orders above Casimir 30 nm | Integrated Eulerian energy (J) | Mass equivalent (solar) |
|---:|---:|---:|---:|---:|---:|
| 10 | 0.2197 | 3.010e+43 | 40.75 | -1.778e+46 | -9.951e-02 |
| 1 | 2.197 | 3.010e+41 | 38.75 | -1.779e+45 | -9.957e-03 |
| 0.2397 | 9.164 | 1.730e+40 | 37.51 | -4.309e+44 | -2.411e-03 |
| 0.1 | 21.2 | 3.131e+39 | 36.77 | -1.962e+44 | -1.098e-03 |
| 0.01 | 150.8 | 6.892e+37 | 35.11 | -4.547e+44 | -2.544e-03 |
| 0.001 | 1491 | 7.131e+35 | 33.12 | -4.425e+45 | -2.476e-02 |
| 0.0001 | 1.491e+04 | 7.134e+33 | 31.12 | -4.424e+46 | -2.475e-01 |

Widening the wall lowers peak density only as 1/Δ², and very wide walls raise the total negative energy again. Reaching the 30 nm Casimir density by widening alone needs a wall about 5.69e+18 times thicker than the record wall.

### 4.2 Speed scaling (record demand × (v/c)²)

| v/c | Required density (J/m³) | Orders above Casimir 30 nm |
|---:|---:|---:|
| 1.000e+00 | 1.730e+40 | 37.51 |
| 1.000e-01 | 1.730e+38 | 35.51 |
| 1.000e-02 | 1.730e+36 | 33.51 |
| 1.000e-03 | 1.730e+34 | 31.51 |
| 1.000e-10 | 1.730e+20 | 17.51 |
| 1.759e-19 | 5.350e+02 | 0.00 |

Casimir at 30 nm matches the demand only at v/c ≈ 1.759e-19, i.e. effectively at rest.

### 4.3 Van Den Broeck (1999) pocket geometry

outer-shell energy scale E_IV = -(1/12) v_s^2 [ (R+Delta)^2/Delta + Delta/12 ] c^2/G shrinks linearly with 1/alpha when R and Delta are divided by alpha.

| Expansion α | Outer-shell energy scale (J) | Mass scale (kg) | Reduction vs α = 1 |
|---:|---:|---:|---:|
| 1e+00 | -1.146e+45 | -1.275e+28 | 1e+00 |
| 1e+03 | -1.146e+42 | -1.275e+25 | 1e+03 |
| 1e+06 | -1.146e+39 | -1.275e+22 | 1e+06 |
| 1e+17 | -1.146e+28 | -1.275e+11 | 1e+17 |

Published example: Van Den Broeck (1999) reduces TOTAL negative energy to a few solar masses by shrinking the outer surface, but the local negative energy density inside the transition region stays enormous (published peak -4.9e21 c^4/(G Delta_tilde^2)); negative energy is still required.

### 4.4 Bobrick-Martire (2021) positive-energy subluminal warp shell

Bobrick-Martire (2021) Class I: subluminal, spherically symmetric, positive-energy warp shell. Exotic negative energy required: **0 J/m³**, exotic gap **0 orders**.

Interior clock rate for a positive shell: N_in = √(1 − 2GM/(c²R)); slowing fraction = 1 − N_in. Paper check: Earth-mass shell at 10 m gives 4.44e-04 vs paper "small fraction of 4·10⁻⁴".

Positive energy budget for the 46 m bubble (R = 23 m):

| Case | Shell mass (kg) | Earth masses | Solar masses | Clock slowing | Mass-energy (J) | Years of 54.03375 GW output |
|---|---:|---:|---:|---:|---:|---:|
| Earth mass | 5.972e+24 | 1 | 3.003e-06 | 0.000193 | 5.368e+41 | 3.148e+23 |
| clock slowing 4e-4 (paper scale) | 1.239e+25 | 2.07 | 6.229e-06 | 0.0004 | 1.113e+42 | 6.528e+23 |
| clock slowing 1% | 3.082e+26 | 51.6 | 1.550e-04 | 0.01 | 2.770e+43 | 1.624e+25 |
| clock slowing 10% | 2.942e+27 | 493 | 1.480e-03 | 0.1 | 2.644e+44 | 1.551e+26 |
| clock slowing 50% | 1.161e+28 | 1.94e+03 | 5.841e-03 | 0.5 | 1.044e+45 | 6.122e+26 |

Schwarzschild limit mass for R = 23 m: 7.788e-03 solar masses.

Limitations:
- Always subluminal: no faster-than-light travel.
- Inside the shell clocks run slower than outside for positive-energy shells; the interior stays flat.
- The shell moves inertially; Bobrick-Martire state any warp drive requires external propulsion to accelerate.
- Spherically symmetric shells cannot enclose objects larger than the shell as seen from outside, so the 343 m ship-class bubble question stays separate.
- Energy budget is positive but still planetary-to-stellar mass scale for appreciable interior effects.

### 4.5 Lentz (2021) hyperbolic-shift soliton

- Lentz (2021, Class. Quantum Grav. 38 075015) proposed hyper-fast solitons sourced by purely positive energy density.
- Celmaster & Rubin, arXiv:2511.18251, report regions of negative Eulerian energy density in the Lentz geometry, identify derivation errors, and find a modified geometry still violates the weak energy condition. Superluminal drives are also subject to horizon and averaged-null-energy-condition no-go results.
- Status: **CONTESTED_NOT_USABLE_AS_POSITIVE_ENERGY_SOURCE**.

## 5. Decision matrix for Brian

| Path | Concept | Negative-energy requirement | Status | Gap | Needs | What the lab can do |
|---|---|---|---|---|---|---|
| **Path A** | Stay on superluminal exotic-wall track | 1.73e40 J/m3 at v = c (record) | OPEN_PHYSICAL_SOURCE_REQUIRED / HOLD_SOURCE_OPEN | 37.51 orders at 30 nm ideal Casimir | new physics beyond Standard Model quantum field theory; no known mechanism | measure Casimir / squeezed-vacuum negative energy at lab scale and verify quantum-inequality limits |
| **Path B** | Adopt subluminal positive-energy Bobrick-Martire-type shell around the two-ring core | none (0 J/m3 exotic) | CONCEPT_STUDY_ONLY_NOT_A_GATE_CLOSURE | 0 orders of exotic gap; replaced by positive mass-energy budget of planetary scale | Brian ruling to change the propulsion concept; subluminal only; external propulsion still required | scaled two-ring electromagnetic / gyroscopic precession and field-coupling telemetry (Experiment 7C) |

Choosing Path B would be a design ruling by Brian. This package does not change the Event Horizon design and does not close Gate 7.

## 6. Buildable Phase-1 benchtop GATE_07 lab test plan

Planning estimates only. No experiment has been built, commissioned or measured. Cost ranges are order-of-magnitude planning bands, not vendor quotes.

### Experiment 7A — Precision MEMS / piezo-actuated Au-coated Casimir cavity force and gap-stability bench

- **gap range nm:** 50.0; 500.0
- **vacuum:** < 1e-6 Torr
- **readout:** fibre or free-space optical interferometer for gap; capacitive or optical-lever force readout
- **actuation:** closed-loop piezoelectric stage plus MEMS cantilever/sphere-plate geometry
- **predicted pressure pa:** 100nm: -13; 500nm: -0.0208
- **predicted force magnitude 100um radius plate 100nm N:** 1.021e-07
- **predicted energy density 100nm j m3:** -4.334
- **observables:** force vs gap exponent (ideal -4, reduced by finite conductivity); gap stability over 1 hour; residual electrostatic patch potential
- **pass fail:** PASS if measured force matches Lifshitz finite-conductivity prediction within stated uncertainty across 50-500 nm and gap drift stays below 0.1 nm/hour; this validates the negative-energy baseline only and does not close Gate 7.
- **equipment:** vacuum chamber with turbopump; piezo nanopositioner with controller; interferometric displacement sensor; low-noise force readout; Au-coated sphere/plate samples; vibration isolation
- **cost band usd:** 150000; 600000

### Experiment 7B — Cryogenic microwave squeezed-vacuum and SQUID dynamical-Casimir cavity test (in-house or university/national-lab partner)

- **temperature:** dilution refrigerator, ~10-20 mK
- **frequency band ghz:** 4.0; 8.0
- **instrumentation:** dilution refrigerator; Josephson parametric amplifier / squeezer; SQUID-terminated coplanar waveguide; vector network analyser; microwave signal generators and IQ mixers; cryogenic HEMT amplifier chain; homodyne tomography readout
- **observables:** squeezing level in dB below vacuum noise; two-mode photon correlations of dynamical Casimir radiation; time-resolved quadrature variance
- **pass fail:** PASS if squeezing >= 10 dB below vacuum and dynamical-Casimir two-mode correlations are reproduced; confirms quantum negative-energy physics at the single-quantum scale only.
- **cost band usd:** 750000; 2500000
- **partner option:** collaborative run at a university superconducting-circuit lab reduces capital cost to access/fees

### Experiment 7C — Two-ring core scaled electromagnetic / gyroscopic precession and field-coupling verification rig

- **scaled geometry:** Gold X 42.86 : Gold Y 36.61 : brass spine 29.91 : Copper Z 25.00 at a fixed scale factor, 15 degree offset
- **bus reference:** 54.03375 GW full-scale ledger; 10 kV ruled bus; lab rig uses low-voltage scaled drive
- **instrumentation:** precision rotary encoders; 3-axis fluxgate / Hall magnetometer array; torque and load cells; high-speed DAQ; laser alignment
- **observables:** precession rate vs spin rate; torque coupling between X and Y rings at 15 degree offset; field map vs predicted geometry
- **pass fail:** PASS if measured precession and coupling match the analytical two-ring model within uncertainty; this characterises field shaping only. The rings shape and sense; they do not create negative energy.
- **cost band usd:** 50000; 250000

## 7. Verification

- `eh_gate07_study.py` writes `gate07_results_2026-12-20.json` deterministically.
- `test_eh_gate07.py` checks formulas, baseline reproduction, Ford-Roman bounds, Bobrick-Martire zero exotic energy, honest HOLD_SOURCE_OPEN status, credit, determinism and separation. `test_output.txt` is a historical run, not the output of the current tests.
- `SHA256SUMS` covers every package file.

## Honesty statement

No physical exotic negative-energy source has been built. The 37.51-order gap is not closed. GATE_07 remains OPEN_PHYSICAL_SOURCE_REQUIRED / HOLD_SOURCE_OPEN.

Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok.
