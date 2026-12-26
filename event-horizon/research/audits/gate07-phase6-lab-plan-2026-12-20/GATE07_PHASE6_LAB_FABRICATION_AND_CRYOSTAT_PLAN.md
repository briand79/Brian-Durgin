# Event Horizon GATE_07 Phase 6: Lab Fabrication and Cryostat Measurement Plan

**Date:** 2026-12-20  
**Credit:** Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.  
**Gate Status:** `GATE_07` remains `OPEN_PHYSICAL_SOURCE_REQUIRED` (`HOLD_SOURCE_OPEN`). This plan is a laboratory run-sheet. No hardware has been built or measured yet, so every acceptance gate below is `planned` until real data exist.  
**Anchors:** Phase 5 `gate07_nbtin_cfrp_results_2026-12-20.json`, `GATE07_PHASE5_NBTIN_CFRP_SPEC.md`, `gate07_nbtin_cfrp_stack.py` (read-only), and the Phase 4 UHV/N2 rule.

---

## 1. Purpose and Scope

Phase 6 turns the verified Phase 5 five-layer NbTiN-on-fused-silica-on-carbon-fiber 30 nm Casimir stack into a buildable and measurable laboratory campaign. It defines the fabrication traveller, the pre-assembly and cryogenic metrology, the UHV and purge protocol, and the cooldown, calibration and measurement procedures for two benches:

- **Bench A:** 6.0 GHz at 20 mK in a dilution refrigerator (cryogenic JPA band).
- **Bench B:** 413.8 GHz (4 K Wien peak, lambda = 724.4 um) at 4.0 K in a liquid-helium or pulse-tube cryostat.
- **Negative control:** the same stack and the same 6 GHz sheet measured at 6.0 GHz and 4 K, where Phase 5 shows passive R = 0 is impossible because of BCS quasiparticle loss.

All quantitative values come from `gate07_phase6_lab_plan.py`, which imports the Phase 5 solver directly and re-uses its exact transfer-matrix equations. The solver reproduces the Phase 5 nominal sheet values and -20 dB bandwidths.

## 2. Baseline Stack and Phase 5 Targets

| Layer | Material | Thickness | Key requirement |
|---:|---|---|---|
| 5 | Quasi-isotropic M55J / cyanate-ester CFRP | 5.0 mm | E = 180 GPa, near-zero cryo CTE, structural backing only |
| 4 | CMP fused-silica buffer (alt. CVD SiC) | 50 um | R_q = 0.20 nm RMS (SiC 0.25 nm) |
| 3 | Sputtered NbTiN mirror | 1000 nm | T_c = 15.0 K, lambda_L0 = 200 nm |
| 2 | UHV Casimir gap | 30.0 nm | P_C = 1,605 Pa, k_crit/A = 2.14e11 N/m^3 |
| 1 | Passive patterned front resonator sheet (Al/TiN or NbTiN) | patterned | impedance-matched capacitive sheet |

| Target | Bench A: 6.0 GHz, 20 mK | Bench B: 413.8 GHz, 4.0 K | Negative control: 6.0 GHz, 4.0 K |
|---|---:|---:|---|
| Passive R = 0 | Yes | Yes | No (over-damped) |
| R_sq (Ohm/sq) | 449.99 | 641.85 | n/a (required sheet conductance negative) |
| C_sq | 2.434 nF | 0.5106 pF | n/a |
| Loaded Q | 17,286 | 250.1 | 17,248 |
| -20 dB bandwidth | 34.88 kHz | 166.3 MHz | 34.96 kHz |
| eta_front | 83.72% | 58.69% | -82.1% (negative: active sheet would be required) |
| eta_CFRP | 0.40% | 0.0017% | 0.41% |

At 1000 nm the CFRP power fraction at 6 GHz / 20 mK is 0.40%. Phase 5 shows eta_CFRP < 1e-4 requires t_sc >= 1,369 nm; that thicker option is allowed, but the front sheet must then be tuned for the actual thickness.

## 3. Fabrication Traveller (End to End)

| Step | Operation | Traveller check | Hold point |
|---:|---|---|---|
| T1 | Lay up quasi-isotropic M55J / cyanate-ester prepreg [0/45/90/-45]_ns to 5.0 mm; autoclave cure per vendor cycle; post-cure | Thickness 5.0 +/- 0.1 mm; ultrasonic C-scan void content < 1%; witness coupon CTE | FAB-01 |
| T2 | Machine blanks to coupon size; lap the bonding face flat; clean | Optical flatness of bonding face; no weave pull-out | FAB-01 |
| T3 | Bond 50 um fused-silica buffer (optical contact or thin cryo-rated adhesive); alternatively deposit CVD SiC | Bond-line voids; buffer 50 +/- 5 um | FAB-02 |
| T4 | CMP the buffer to super-polish | AFM R_q <= 0.20 nm RMS (SiC <= 0.25 nm) on 1 um and 10 um scans; WLI over full aperture | FAB-02, MET-01 |
| T5 | Reactive magnetron sputter NbTiN (NbTi target, Ar/N2) to 1000 nm on the buffer; co-sputter witness coupon | Thickness by profilometry / XRR within the FAB-03 window; witness T_c >= 14.0 K; RRR recorded | FAB-03, FAB-04 |
| T6 | Define optical aperture L <= 2 mm for sub-1 nm cryo bow (Phase 5: 0.044 nm at L = 1 mm, 0.178 nm at L = 2 mm on 5 mm CFRP) | WLI aperture map | MET-02 |
| T7 | Form the 30 nm gap: sacrificial layer (e.g. 30 nm amorphous Si released after bonding) or three-point piezo / differential-screw aligned assembly with spacer posts outside the aperture | Capacitive gap readout on three pads; tilt <= 0.1 nm | FAB-07, MET-03 |
| T8 | Front metasurface: deposit and pattern Al/TiN or NbTiN sheet on its carrier, with co-processed R_sq witness coupon; prepare a bracketed set of C_sq trims | Four-point-probe R_sq on witness; SEM/AFM of pattern pitch that sets C_sq | FAB-05, FAB-06 |
| T9 | Assemble front sheet over the gap under clean conditions; record gap and tilt | Gap log, photographs, witness coupon IDs | FAB-07 |
| T10 | Pre-cool metrology at 300 K, then mount into UHV insert | Checklist signed before pump-down | MET-01 to MET-04 |

## 4. Fabrication Tolerance Sensitivity

The solver perturbs R_sq, the gap d, and t_sc, then reports |S11|^2 at the design frequency, the depth of the reflection dip wherever it lands, the dip frequency shift, and the result after re-trimming the sheet capacitance C_sq so the dip returns to the design frequency.

### 4.1 Bench A (6.0 GHz, 20 mK)

| Parameter | Change | S11^2 at design f0 (dB) | Dip depth (dB) | Dip shift (ppm) | Dip shift | C_sq re-trim | S11^2 at f0 after C_sq re-trim (dB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| R_sq | -5.0 % | -33.33 | -33.33 | +0.0 | 0.00 kHz | +0.000% | -33.3 |
| R_sq | -2.0 % | -41.44 | -41.44 | +0.0 | 0.00 kHz | +0.000% | -41.4 |
| R_sq | -1.0 % | -47.51 | -47.51 | +0.0 | 0.00 kHz | +0.000% | -47.5 |
| R_sq | +1.0 % | -47.61 | -47.61 | +0.0 | 0.00 kHz | +0.000% | -47.6 |
| R_sq | +2.0 % | -41.64 | -41.64 | +0.0 | 0.00 kHz | +0.000% | -41.6 |
| R_sq | +5.0 % | -33.83 | -33.83 | +0.0 | 0.00 kHz | +0.000% | -33.8 |
| gap_d | -1.0 nm | -0.00 | -68.90 | +2180.9 | 13085.14 kHz | +0.437% | -63.0 |
| gap_d | -0.5 nm | -0.00 | -74.94 | +1088.6 | 6531.88 kHz | +0.218% | -69.0 |
| gap_d | +0.5 nm | -0.00 | -74.97 | -1085.1 | -6510.61 kHz | -0.217% | -69.0 |
| gap_d | +1.0 nm | -0.00 | -68.97 | -2166.7 | -13000.08 kHz | -0.433% | -63.1 |
| t_sc | -100.0 nm | -0.74 | -49.02 | -67.5 | -404.81 kHz | -0.013% | -49.1 |
| t_sc | +100.0 nm | -3.72 | -57.64 | +24.8 | 148.92 kHz | +0.005% | -57.7 |

### 4.2 Bench B (413.8 GHz, 4.0 K)

| Parameter | Change | S11^2 at design f0 (dB) | Dip depth (dB) | Dip shift (ppm) | Dip shift | C_sq re-trim | S11^2 at f0 after C_sq re-trim (dB) |
|---|---:|---:|---:|---:|---:|---:|---:|
| R_sq | -5.0 % | -36.36 | -36.36 | +0.0 | 0.0 MHz | +0.000% | -36.4 |
| R_sq | -2.0 % | -44.50 | -44.50 | +0.0 | 0.0 MHz | +0.000% | -44.5 |
| R_sq | -1.0 % | -50.59 | -50.59 | +0.0 | 0.0 MHz | +0.000% | -50.6 |
| R_sq | +1.0 % | -50.71 | -50.71 | +0.0 | 0.0 MHz | +0.000% | -50.7 |
| R_sq | +2.0 % | -44.75 | -44.75 | +0.0 | 0.0 MHz | +0.000% | -44.7 |
| R_sq | +5.0 % | -36.97 | -36.97 | +0.0 | 0.0 MHz | +0.000% | -37.0 |
| gap_d | -1.0 nm | -2.66 | -54.89 | +2176.0 | 900.5 MHz | +0.436% | -54.9 |
| gap_d | -0.5 nm | -6.42 | -60.93 | +1086.2 | 449.5 MHz | +0.217% | -60.9 |
| gap_d | +0.5 nm | -6.44 | -60.98 | -1082.7 | -448.1 MHz | -0.216% | -61.0 |
| gap_d | +1.0 nm | -2.68 | -54.98 | -2161.9 | -894.7 MHz | -0.432% | -55.0 |
| t_sc | -100.0 nm | -29.26 | -71.54 | -68.9 | -28.5 MHz | -0.014% | -71.5 |
| t_sc | +100.0 nm | -37.91 | -79.19 | +25.4 | 10.5 MHz | +0.005% | -79.2 |

**Reading the tables:**

- R_sq errors of +/-1%, +/-2% and +/-5% do not move the dip frequency, and even +/-5% keeps |S11|^2 below -30 dB on both benches (-33.33 dB on Bench A and -36.36 dB on Bench B at -5%).
- Gap errors of +/-0.5 nm and +/-1.0 nm move the dip by about 2,170 ppm per nm (about 13.00 MHz per nm at 6 GHz, about 0.89 GHz per nm at 413.8 GHz). The dip itself stays deep (-68.9 dB or better for +/-1 nm), but at the fixed design frequency the reflectance rises to about -0.00 dB on Bench A.
- Re-trimming C_sq by only about 0.22% per 0.5 nm of gap error brings the match back to the design frequency, with |S11|^2 at f0 of -33.3 dB or deeper for every listed gap and thickness error.
- t_sc +/-100 nm shifts the Bench A dip by +25 ppm (+100 nm) and -67 ppm (-100 nm). On Bench A the fixed-sheet value at 6.000 GHz rises above -20 dB; on Bench B it stays below -20 dB.

### 4.3 Hard Fabrication Limits (Fixed Sheet, Measured at the Design Frequency)

| Bench | Level | R_sq low side | R_sq high side | Gap low side | Gap high side | t_sc low side | t_sc high side |
|---|---|---:|---:|---:|---:|---:|---:|
| Bench A | -20 dB | -20.98% | +27.74% | -0.0013 nm | +0.0013 nm | -7.1 nm | +7.69 nm |
| Bench A | -30 dB | -7.24% | +7.90% | -0.0004 nm | +0.0004 nm | -2.3 nm | +2.36 nm |
| Bench B | -20 dB | -27.46% | +44.88% | -0.0926 nm | +0.0927 nm | -179.5 nm | no limit up to +4000 nm |
| Bench B | -30 dB | -10.01% | +11.66% | -0.0292 nm | +0.0292 nm | -94.7 nm | no limit up to +4000 nm |

The gap limits at the design frequency are extremely tight on Bench A (picometre scale) because Q = 17,286 makes the -20 dB bandwidth only 34.88 kHz. Two compliant routes are therefore written into the run-sheet:

1. **Design-frequency route:** after assembly and cooldown, measure the gap capacitively, then trim C_sq (swap to the nearest pre-patterned sheet from the bracketed C_sq set) so the dip sits at 6.000 GHz or 413.8 GHz. The limits in the table then apply.
2. **Shifted-dip route:** keep the sheet as built and report the dip depth and dip frequency. The dip depth stays at or below -30 dB for gap errors up to about 9.5 nm on Bench A and 9.5 nm on Bench B. Accepting a shifted dip in place of a design-frequency match is a decision for Brian Joseph Durgin; the default gates BA-01 and BB-01 require the dip within the recorded tolerance window.

### 4.4 NbTiN Thickness and CFRP Leakage

| t_sc (nm) | Bench | London factor exp(-2t/lambda_L) | eta_CFRP | eta_front | S11^2 at design f0, nominal sheet (dB) | Dip depth (dB) | Dip shift (ppm) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 900.0 | A | 1.234e-04 | 1.090e-02 | 0.8301 | -0.74 | -49.02 | -67.5 |
| 1000.0 | A | 4.540e-05 | 4.011e-03 | 0.8372 | -231.45 | -231.45 | +0.0 |
| 1100.0 | A | 1.670e-05 | 1.476e-03 | 0.8398 | -3.72 | -57.64 | +24.8 |
| 1369.2 | A | 1.131e-06 | 9.996e-05 | 0.8412 | -1.95 | -53.85 | +38.3 |
| 1500.0 | A | 3.059e-07 | 2.703e-05 | 0.8413 | -1.90 | -53.69 | +39.0 |
| 900.0 | B | 1.263e-04 | 4.730e-05 | 0.5864 | -29.26 | -71.54 | -68.9 |
| 1000.0 | B | 4.656e-05 | 1.745e-05 | 0.5869 | -3000.00 | -3000.00 | +0.0 |
| 1100.0 | B | 1.717e-05 | 6.435e-06 | 0.5872 | -37.91 | -79.19 | +25.4 |
| 1369.2 | B | 1.171e-06 | 4.389e-07 | 0.5873 | -34.14 | -74.96 | +39.3 |
| 1500.0 | B | 3.177e-07 | 1.191e-07 | 0.5873 | -33.98 | -74.74 | +40.0 |

## 5. Casimir Gap Metrology and Mechanical Interlocks

Gap capacitance follows C_gap = eps0 * A / d, so dC/C = -dd/d. At 30 nm, a 0.01 nm change is 0.0333% of C.

| Sensing area | C_gap at 30 nm | dC for 0.001 nm | dC for 0.01 nm | dC for 0.1 nm | dC for 0.5 nm |
|---|---:|---:|---:|---:|---:|
| 1 mm x 1 mm | 295.1 pF | 9.84 fF | 98.4 fF | 983.8 fF | 4919.0 fF |
| 2 mm x 2 mm | 1180.6 pF | 39.35 fF | 393.5 fF | 3935.2 fF | 19676.0 fF |
| 5 mm diameter circle | 5795.1 pF | 193.17 fF | 1931.7 fF | 19316.8 fF | 96584.2 fF |

- Absolute gap needs fringe-field and pad-stray calibration against an interferometric reference; differential tracking resolves sub-picometre changes.
- Keep the capacitive-sensing excitation at or below 57.1 mV so the electrostatic pressure stays below 1% of the 1,605 Pa Casimir pressure.
- Pre-assembly flatness: AFM plus white-light / phase-shifting interferometry, R_q <= 0.25 nm RMS (primary fused silica 0.20 nm).
- Cryogenic bow on 5 mm CFRP with fused silica (Phase 5 CLT): 0.011 nm at L = 0.5 mm, 0.044 nm at L = 1.0 mm, 0.178 nm at L = 2.0 mm, 1.110 nm at L = 5.0 mm, 4.440 nm at L = 10.0 mm. Apertures of 5 mm and above exceed the 1.0 nm bow limit, so the optical aperture is limited to L <= 2 mm.

| Aperture L (mm) | Phase 5 pull-in safety factor | Casimir sag w_max (nm) | SF >= 100x |
|---:|---:|---:|---|
| 0.5 | 1.577e+08 | 4.75e-08 | Yes |
| 1.0 | 9.859e+06 | 7.61e-07 | Yes |
| 2.0 | 6.162e+05 | 1.22e-05 | Yes |
| 5.0 | 1.577e+04 | 0.000475 | Yes |
| 10.0 | 985.9 | 0.00761 | Yes |

**Mechanical interlocks:**

- three-point piezo or differential-screw gap actuators with capacitive feedback on three pads
- hard mechanical stop set at 20 nm minimum gap during approach
- approach rate <= 0.1 nm/s inside 100 nm, stop if any pad gap < 25 nm or tilt-induced gap difference > 1 nm
- passive spacer posts or bonded SU-8/SiO2 pillars outside the optical aperture sized to 30 nm after cryo contraction witness
- cryo contraction compensation: re-trim gap at base temperature using capacitive readout

### 5.1 UHV and Dry N2 Rule

Phase 4 rule: purge ONLY the outer transfer/load-lock chamber with dry N2; keep the 30 nm Casimir cavity under vacuum. At 300 K and 1 atm, N2 is ballistic across the 30 nm gap (Kn = 2.31) with conductance 80,414 W/(m^2 K). Phase 6 tightens the cavity requirement from Phase 4's < 1e-5 Torr to < 1e-9 Torr.

| Gas temperature (K) | Pressure (Torr) | Ballistic conductance W/(m^2 K) | Ratio to 300 K Au/Au near-field conductance (734.2 W/(m^2 K)) |
|---:|---:|---:|---:|
| 300 | 760 | 8.041e+04 | 1.095e+02 |
| 300 | 1e-05 | 1.058e-03 | 1.441e-06 |
| 300 | 1e-09 | 1.058e-07 | 1.441e-10 |
| 77 | 760 | 1.587e+05 | 2.162e+02 |
| 77 | 1e-05 | 2.088e-03 | 2.845e-06 |
| 77 | 1e-09 | 2.088e-07 | 2.845e-10 |
| 4 | 760 | 6.964e+05 | 9.485e+02 |
| 4 | 1e-05 | 9.163e-03 | 1.248e-05 |
| 4 | 1e-09 | 9.163e-07 | 1.248e-09 |

Pressure at which residual-gas ballistic conduction reaches 1e-4 of the near-field reference: 6.94e-04 Torr at 300 K (margin 693899x at 1e-9 Torr); 3.52e-04 Torr at 77 K (margin 351545x at 1e-9 Torr); 8.01e-05 Torr at 4 K (margin 80125x at 1e-9 Torr). The conductance is scaled as 1/sqrt(T) at fixed pressure.

## 6. Bench A: Dilution Refrigerator, 6.0 GHz, 20 mK

**Readout chain:** VNA -> cold attenuator stack (20 dB @ 4 K, 10 dB @ 0.8 K, 10 dB @ 100 mK, 20 dB @ 20 mK) -> directional coupler / circulator -> sample -> circulators -> JPA at 20 mK -> cryo HEMT at 4 K -> room-temperature VNA receiver.

### 6.1 Cold attenuation and thermal photons

| Stage | T (K) | Attenuation (dB) | n_th after stage |
|---|---:|---:|---:|
| source | 300.00 | 0 | 1.041e+03 |
| attenuator | 50.00 | 0 | 1.041e+03 |
| attenuator | 4.00 | 20 | 2.368e+01 |
| attenuator | 0.80 | 10 | 4.445e+00 |
| attenuator | 0.10 | 10 | 4.980e-01 |
| attenuator | 0.02 | 20 | 4.981e-03 |

With 60 dB of cold attenuation the thermal occupation at the sample is n_th = 4.98e-03, well below 1. A 30 dB stack leaves n_th = 1.24, which is not acceptable. The sample itself at 20 mK has n_th = 5.59e-07; hf/k = 0.288 K at 6 GHz.

### 6.2 Probe power ceiling

P_incident <= 1 nW keeps dissipated power <= 1 nW; recommended operating probe P_incident = 100 pW (10x margin). At 100 pW incident, the room-temperature source port before 60 dB of attenuation is -10 dBm.

| Dissipated power | Sample-to-MXC conductance | Delta T | Within 1 mK |
|---:|---:|---:|---|
| 1e-09 W | 1e-06 W/K | 1 mK | Yes |
| 1e-09 W | 1e-07 W/K | 10 mK | No |
| 1e-10 W | 1e-06 W/K | 0.1 mK | Yes |
| 1e-10 W | 1e-07 W/K | 1 mK | Yes |
| 1e-11 W | 1e-06 W/K | 0.01 mK | Yes |
| 1e-11 W | 1e-07 W/K | 0.1 mK | Yes |

The conductance values are engineering assumptions for the sample mount; the 100 pW operating point keeps the rise at or below 1 mK even for the weaker 1e-7 W/K link.

### 6.3 SNR and averaging for 40 dB SNR

| Amplifier | P incident | Return loss | Max noise bandwidth for 40 dB SNR | Averaging time at IFBW 100 Hz |
|---|---:|---:|---:|---:|
| JPA phase preserving quantum limited | 1e-10 W | -20 dB | 2.52e+07 Hz | 0.01 s |
| JPA phase preserving quantum limited | 1e-10 W | -30 dB | 2.52e+06 Hz | 0.01 s |
| JPA phase preserving quantum limited | 1e-12 W | -20 dB | 2.52e+05 Hz | 0.01 s |
| JPA phase preserving quantum limited | 1e-12 W | -30 dB | 2.52e+04 Hz | 0.01 s |
| cryo HEMT typical | 1e-10 W | -20 dB | 3.38e+06 Hz | 0.01 s |
| cryo HEMT typical | 1e-10 W | -30 dB | 3.38e+05 Hz | 0.01 s |
| cryo HEMT typical | 1e-12 W | -20 dB | 3.38e+04 Hz | 0.01 s |
| cryo HEMT typical | 1e-12 W | -30 dB | 3.38e+03 Hz | 0.01 s |

### 6.4 Bench A procedure

1. Mount the stack on the gold-plated copper sample holder at the mixing chamber with a thermal strap; install a RuOx thermometer on the holder.
2. Pump the insert and cavity to UHV at room temperature; leak-check; confirm the cavity pressure trend toward < 1e-9 Torr (cold surfaces cryopump further).
3. Purge ONLY the outer transfer / load-lock chamber with dry N2 during insertion. Never backfill the cavity with N2.
4. Pre-cool with the pulse tube to 4 K. Record the capacitive gap on three pads and re-trim to 30 nm if needed.
5. At 4 K, run the 6.0 GHz negative control sweep (Section 8) before starting dilution circulation.
6. Condense and circulate the mixture; reach <= 20 mK and hold for at least 2 hours. Verify holder temperature stability +/- 1 mK.
7. Calibrate the VNA reference plane with a cryogenic switch and co-mounted short / open / load standards, or normalize to a through-reference trace at 4 K and 20 mK.
8. Set probe power so the incident power at the sample is 100 pW (ceiling 1 nW). Confirm with the known line attenuation.
9. Sweep 6.0 GHz +/- 20 MHz with fine step <= 1 kHz across the dip; IFBW 100 Hz; average as needed for SNR >= 40 dB at -30 dB.
10. Record dip depth, dip centre, -20 dB bandwidth, loaded Q from the 3 dB width, and gap readings. Repeat three times for repeatability.
11. Run a probe-power dependence check (10 pW, 100 pW, 1 nW) to confirm no self-heating.
12. Warm up slowly under vacuum; backfill the outer chamber only, with dry N2, after the cryostat is above the dew point.

## 7. Bench B: LHe / Pulse-Tube Cryostat, 413.8 GHz, 4.0 K

**Instrument:** VNA-driven VDI sub-THz extender (WR2.2, 325-500 GHz) with quasi-optical off-axis ellipsoidal or parabolic mirrors, HDPE vacuum window, cold Zitex/HDPE IR filters, and cryogenic bolometer or extender receiver.

Thermal occupation at 413.8 GHz: n_th = 7.026e-03 at 4 K and 14.61 at 300 K; hf/k = 19.86 K.

### 7.1 Source power at the sample

| Source | Optics + window loss | P at sample | P reflected at -30 dB | Fraction of 1 W |
|---|---:|---:|---:|---:|
| VDI WR2.2AMC-style multiplier chain, conservative 100 uW | 10 dB | 1.0e-05 W | 1.0e-08 W | 1.0e-05 |
| VDI WR2.2AMC-style multiplier chain, conservative 100 uW | 20 dB | 1.0e-06 W | 1.0e-09 W | 1.0e-06 |
| VDI high-power 1 mW class | 10 dB | 1.0e-04 W | 1.0e-07 W | 1.0e-04 |
| VDI high-power 1 mW class | 20 dB | 1.0e-05 W | 1.0e-08 W | 1.0e-05 |

### 7.2 Detector dynamic range

| Detector | NEP | P at sample | Max ENBW for 40 dB SNR at -30 dB |
|---|---:|---:|---:|
| cryogenic Si bolometer at 4 K (typical NEP 1e-13 W/rtHz) | 1e-13 W/rtHz | 1e-05 W | 1e+06 Hz |
| cryogenic Si bolometer at 4 K (typical NEP 1e-13 W/rtHz) | 1e-13 W/rtHz | 1e-06 W | 1e+04 Hz |
| 4 K composite bolometer conservative | 1e-12 W/rtHz | 1e-05 W | 1e+04 Hz |
| 4 K composite bolometer conservative | 1e-12 W/rtHz | 1e-06 W | 100 Hz |
| room-temperature Schottky subharmonic mixer (NEP-equivalent) | 3e-12 W/rtHz | 1e-05 W | 1.11e+03 Hz |
| room-temperature Schottky subharmonic mixer (NEP-equivalent) | 3e-12 W/rtHz | 1e-06 W | 11.1 Hz |

### 7.3 Thermal load on the 4 K stage

| Window | Unfiltered 300 K load | Filter | Filtered IR load |
|---|---:|---|---:|
| 10 mm | 0.0361 W | single Zitex G108 + HDPE | 3.607e-05 W |
| 10 mm | 0.0361 W | Zitex G108 + Zitex G104 + HDPE stack, cold | 3.607e-08 W |
| 25 mm | 0.2255 W | single Zitex G108 + HDPE | 2.255e-04 W |
| 25 mm | 0.2255 W | Zitex G108 + Zitex G104 + HDPE stack, cold | 2.255e-07 W |

Support and line conduction estimate: G10 CR thin wall support 1.0e-05 W; stainless steel coax or waveguide wall 4.0e-06 W. Total estimated 4 K load 2.42e-05 W, margin 41279x against the ~1 W GM / pulse-tube stage (Phase 2 anchor 1.5 W).

### 7.4 Calibration standards

| Standard | Implementation | Expected |
|---|---|---|
| short | polished gold-coated flat mirror at the sample plane | magnitude of S11 = 1 (0 dB), reference phase plane |
| load | cryogenic absorbing wedge / Eccosorb-equivalent tilted load behind the same optics | residual reflection floor sets dynamic-range floor, target <= -40 dB |
| offset short | gold mirror displaced by lambda/8 at 413.8 GHz = 90.6 um using piezo stage | phase quadrature check of calibration |
| empty cavity reference | back mirror + gap without patterned front sheet (bare NbTiN mirror) | magnitude of S11 near 0 dB across 350-500 GHz; divides out window and filter ripple |
| room temperature verification | repeat short/load at 300 K before cooldown | drift < 0.2 dB |

### 7.5 Bench B procedure

1. Align the quasi-optical path at 300 K with the gold-mirror short; verify Gaussian coupling and standing-wave ripple.
2. Record room-temperature short and load references.
3. Install cold HDPE / Zitex IR filters at 50 K and 4 K; pump the cryostat and cavity to UHV; purge ONLY the outer load-lock with dry N2.
4. Cool to 4.0 K and hold; confirm stage load within budget and T = 4.0 +/- 0.1 K.
5. Re-measure the gap capacitively at 4 K and re-trim if needed.
6. Calibrate in situ: cold gold-mirror short, offset short (90.6 um displacement), load, and empty-cavity reference (bare NbTiN mirror without front sheet).
7. Sweep 350-500 GHz, step <= 5 MHz near 413.8 GHz (dip -20 dB bandwidth 166.3 MHz), wider step elsewhere.
8. Normalize the sample spectrum to the empty-cavity reference to remove window and filter ripple.
9. Record dip depth, dip centre, -20 dB bandwidth and Q; repeat three times; swap in the load to confirm the floor is <= -40 dB.
10. Warm up under vacuum; dry-N2 backfill of the outer chamber only.

## 8. Negative Control: 6.0 GHz at 4 K

6.0 GHz sweep versus temperature with the 20 mK sheet held fixed; passive R = 0 must disappear as BCS quasiparticle loss grows toward 4 K.

| T (K) | Dip depth (dB) | Dip shift (ppm) | Re(Y_in) (S) | R_bcs (Ohm) | lambda_L (nm) |
|---:|---:|---:|---:|---:|---:|
| 0.02 | -231.45 | +0.0 | 4.321e-04 | 0.000e+00 | 200.000 |
| 0.50 | -143.83 | -0.3 | 4.321e-04 | 2.061e-27 | 200.000 |
| 1.00 | -126.74 | -4.3 | 4.321e-04 | 1.351e-15 | 200.002 |
| 2.00 | -57.54 | -68.8 | 4.391e-04 | 8.417e-10 | 200.032 |
| 3.00 | -20.78 | -348.4 | 9.659e-04 | 6.346e-08 | 200.160 |
| 4.00 | -6.87 | -1102.7 | 4.835e-03 | 5.248e-07 | 200.508 |

Pass rule: dip at 4 K shallower than -10 dB and at least 10 dB shallower than the 20 mK dip. The dip shallows monotonically as temperature rises, which is the diagnostic signature that the 20 mK result is governed by superconducting loss rather than by a calibration artefact.

## 9. Expected Results and Diagnostic Signatures

| Measurement | Expected result | Diagnostic signature of a problem |
|---|---|---|
| Bench A dip at 20 mK | dip <= -20 dB (target <= -30 dB), Q about 17,286, -20 dB BW about 34.88 kHz | shallow dip with correct centre: R_sq mismatch or loss; shifted centre: gap or C_sq error |
| Bench A negative control at 4 K | dip about -6.87 dB, shifted about -1103 ppm | deep dip at 4 K: temperature reading wrong or sample not thermalized |
| Bench B dip at 4 K | dip <= -20 dB (target <= -30 dB), Q about 250, -20 dB BW about 166 MHz | periodic ripple: standing waves, fix by empty-cavity normalization |
| Gap readout | 30 nm, tilt <= 0.1 nm | drift during cooldown: spacer contraction, re-trim |
| Cavity pressure | < 1e-9 Torr | pressure bursts on valve operations: leak or outgassing |

## 10. Failure Modes and Mitigations

| Failure mode | Signature | Mitigation |
|---|---|---|
| Gap off by >= 0.5 nm | dip shifted by about 1,085 ppm per 0.5 nm; design-frequency reflectance high | capacitive re-trim of the gap at base temperature; C_sq re-trim by sheet swap; or record shifted dip |
| R_sq outside window | dip depth limited, centre unchanged | measure witness coupon; select sheet from bracketed R_sq set |
| NbTiN thickness off by 100 nm | Bench A dip shifted tens of ppm | XRR thickness on witness; C_sq re-trim |
| Low NbTiN T_c or poor film | dip shallow even at 20 mK | witness T_c >= 14 K; re-sputter with optimized N2 flow and substrate temperature |
| CFRP leakage from thin NbTiN | excess loss, eta_CFRP high | keep t_sc >= 1000 nm; 1369 nm option for eta_CFRP < 1e-4 |
| Cryo bow or roughness | gap non-uniform, broadened or split dip | limit aperture to L <= 2 mm; AFM/WLI screening |
| N2 or air in the cavity | thermal load and contamination, frost on warm-up | purge only outer chamber; cavity stays UHV |
| Pull-in or stiction during approach | sudden gap collapse | hard stop at 20 nm, slow approach, three-pad monitoring |
| Sample self-heating at 20 mK | dip depth degrades with probe power | keep incident power <= 100 pW; power-dependence check |
| Standing waves in Bench B optics | periodic ripple | empty-cavity normalization, tilted load |
| Calibration drift | short repeatability > 0.2 dB | repeat standards before and after each sample |

## 11. GATE_07 Acceptance Gates (Pass / Fail)

| Gate | Category | Criterion | Pass condition | Status |
|---|---|---|---|---|
| FAB-01 | Fabrication | M55J/cyanate-ester CFRP backing thickness | 5.0 mm +/- 0.1 mm, quasi-isotropic layup, void content < 1% | planned |
| FAB-02 | Fabrication | Fused-silica buffer thickness and polish | 50 um +/- 5 um, AFM R_q <= 0.20 nm RMS (alt CVD SiC <= 0.25 nm) | planned |
| FAB-03 | Fabrication | NbTiN mirror thickness | t_sc = 1000 nm -7.1/+7.7 nm if the sheet is fixed and tuned for 1000 nm at 6.000 GHz (-20 dB); otherwise 1000 nm +/- 100 nm with C_sq re-trim to the measured thickness; 1369 nm option for eta_CFRP < 1e-4 requires its own sheet tune | planned |
| FAB-04 | Fabrication | NbTiN witness T_c | T_c >= 14.0 K (design 15.0 K) on co-sputtered witness coupon | planned |
| FAB-05 | Fabrication | Front sheet R_sq, Bench A | 449.99 Ohm/sq within -7.24% / +7.90% for -30 dB, within -20.98% / +27.74% for -20 dB | planned |
| FAB-06 | Fabrication | Front sheet R_sq, Bench B | 641.85 Ohm/sq within -10.01% / +11.66% for -30 dB, within -27.46% / +44.88% for -20 dB | planned |
| FAB-07 | Fabrication | 30 nm gap as assembled, fixed sheet, at design frequency | Bench A d - 30 nm <= 0.0013 nm for -20 dB (0.0004 nm for -30 dB); Bench B <= 0.093 nm for -20 dB (0.029 nm for -30 dB); otherwise re-trim C_sq or record dip at shifted frequency | planned |
| MET-01 | Metrology | Pre-assembly flatness | AFM/WLI R_q <= 0.25 nm RMS on buffer and mirror surfaces | planned |
| MET-02 | Metrology | Cryogenic bow | bow < 1.0 nm over the aperture at base temperature (Phase 5: 0.044 nm at L = 1 mm, 0.178 nm at L = 2 mm) | planned |
| MET-03 | Metrology | Capacitive gap readout | three-pad C_gap = eps0 A / d resolves <= 0.01 nm differential gap change; tilt <= 0.1 nm across aperture | planned |
| MET-04 | Metrology | Pull-in safety margin | SF >= 100x for every aperture (Phase 5: 9.86e6x at L = 1 mm, 6.16e5x at L = 2 mm) | planned |
| UHV-01 | UHV/Cryo | Casimir cavity pressure | P < 1e-9 Torr at cold gauge or inferred from cryopump; residual ballistic conduction < 1e-4 of near-field reference | planned |
| UHV-02 | UHV/Cryo | Dry N2 purge scope | dry N2 only in outer transfer / load-lock chamber; cavity never backfilled with N2 | planned |
| UHV-03 | UHV/Cryo | Bench A base temperature | mixing-chamber T <= 20 mK stable within +/- 1 mK during sweep | planned |
| UHV-04 | UHV/Cryo | Bench B base temperature | 4 K stage T = 4.0 K +/- 0.1 K, stage load <= 1.0 W | planned |
| BA-01 | Bench A | 6.0 GHz at 20 mK return loss | dip S11^2 <= -20 dB (target <= -30 dB) with dip centre within the recorded tolerance window | planned |
| BA-02 | Bench A | Loaded Q and -20 dB bandwidth | Q = 17,286 +/- 10%; -20 dB BW = 34.88 kHz +/- 10% | planned |
| BA-03 | Bench A | Probe power and SNR | dissipated power < 1 nW; SNR >= 40 dB at -30 dB return loss | planned |
| BA-04 | Bench A | Input thermal photon occupation | n_th at sample << 1 with 60 dB cold attenuation (computed 4.98e-03) | planned |
| BA-05 | Bench A negative control | 6.0 GHz at 4 K | dip shallower than -10 dB (computed -6.87 dB), confirming over-damped BCS regime | planned |
| BB-01 | Bench B | 413.8 GHz at 4 K return loss | dip S11^2 <= -20 dB (target <= -30 dB) | planned |
| BB-02 | Bench B | Loaded Q and -20 dB bandwidth | Q = 250.1 +/- 10%; -20 dB BW = 166.3 MHz +/- 10% | planned |
| BB-03 | Bench B | Calibration dynamic range | load standard floor <= -40 dB; short repeatability <= 0.2 dB | planned |
| BB-04 | Bench B | Thermal load | total 4 K stage load <= 1.0 W (computed estimate 2.42e-05 W) | planned |
| GATE-07 | Gate status | GATE_07 transition | GATE_07 stays OPEN_PHYSICAL_SOURCE_REQUIRED (HOLD_SOURCE_OPEN); a lab pass verifies the passive R = 0 mirror only and does not supply the physical negative-energy source | open |

## 12. Honest Gate Status

Even if every laboratory gate above passes, the result verifies only the passive R = 0 narrowband mirror, the 30 nm gap metrology, UHV integrity and cryogenic flatness of the Phase 5 stack. It does not provide the physical negative-energy source, does not bypass the Rozanov broadband causality bound, and does not close the Casimir negative-energy deficit identified in earlier phases. GATE_07 therefore remains OPEN_PHYSICAL_SOURCE_REQUIRED (HOLD_SOURCE_OPEN).

---

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.
