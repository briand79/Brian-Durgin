# Event Horizon Engine — Advanced Runover Test & Fixes Report
**Date:** Saturday, December 19, 2026 (America/Chicago, UTC-6)  
**Prepared for:** Brian Joseph Durgin  
**Scope:** Event Horizon Engine ONLY (strictly separated from Quantum 9; zero original local or Google Drive files modified or deleted)  
**Local Workspace:** `/workspace/event_horizon_advanced_test_2026-12-19/`

---

## 1. Executive Summary — Before vs. After Test Counts

A complete 73-test automated Advanced Runover Suite (`tests/run_advanced_test.py`) was executed against Brian Durgin's Event Horizon codebase pulled from Google Drive (`AI SYSTEM-COMPLETE / EVENT HORIZON`) and local workspace (`/workspace/negzero_search/`). Every software, C safety-logic, numerical, physics, portability, and cross-file discrepancy was fixed in isolated copies under `fixes/` and re-verified with **0 regressions**.

| Test Category | Before (Original) | After (Fixed) | Net Fixed |
|---|---:|---:|---:|
| **1. Code & Build Integrity** (syntax, C ASan/UBSan, stdlib portability, unit tests) | 11 / 19 PASS (8 FAIL) | **19 / 19 PASS** (0 FAIL) | +8 |
| **2. Physics, Torque, Precession & Wave Math** (Casimir, gearing, Tesla, ledger, Regge-Wheeler, struts) | 13 / 14 PASS (1 FAIL) | **14 / 14 PASS** (0 FAIL) | +1 |
| **3. Numerical Stability & Boundary Stress Tests** (0, negative, huge/tiny, NaN, Inf, underflow) | 2 / 29 PASS (27 FAIL) | **29 / 29 PASS** (0 FAIL) | +27 |
| **4. Hostile / Negative / Fuzz Input Testing** (C safety harness, CLI fuzzing, bool/float injection) | 0 / 6 PASS (6 FAIL) | **6 / 6 PASS** (0 FAIL) | +6 |
| **5. Cross-File Consistency Audit** (BOM mass, C vs. Python ledger parity, diameters, RPM/gearing) | 2 / 5 PASS (3 FAIL) | **5 / 5 PASS** (0 FAIL) | +3 |
| **TOTAL** | **28 / 73 PASS (45 FAIL)** | **73 / 73 PASS (0 FAIL)** | **+45** |

---

## 2. Inventory of Event Horizon Files Audited

### Google Drive (`AI SYSTEM-COMPLETE / EVENT HORIZON`, folder ID `1K1_UrrAIA8FDXqHis3f3tl2Mqysz0pqs`)
Pulled **63 files** (43 Python scripts, 3 C programs, 10 Markdown rulings/audits, 7 JSON reports) into `source_pull/` across:
- `01_Core_Rulings/`: `TWO_RING_CORE_RULING_ADDENDUM_2026-12-16.md`, `SIX_RING_REMOVED_RULING_2026-12-16.md`, `LIGHTER_MACHINE_RULING_ADDENDUM_2026-12-16.md`, `EVENT_HORIZON_002_PROJECT_2026-12-16.md`
- `02_Crystals_Facets/`: `verify_002_16_crystals.py`, `verify_002_crystal_shaping.py`, `verify_002_gearing.py`, `verify_002_min_crystals.py`, gearing & 16-crystal rulings
- `05_GATE05_Structure/`: `eh_002g_bom_mass_rollup.py`, `eh_002g_hv_bus_and_propulsion.py`, `eh_002g_prefab_gate_audit.py`, `test_eh_002g_prefab.py`, `eh_002h_runner.py`, `event_horizon_002_merged_bcdef_v2.py`, `EVENT_HORIZON_HOLES_AUDIT_2026-12-19.md`, and 002F/002G JSON reports
- `09_Tests_Verification/`: `test_event_horizon_002.py`, `verify_lighter.py`, `verify_002_vacuum.py`, `verify_002_casimir_engine_core_room.py`, `verify_002_casimir_plates_nitrogen.py`, `verify_002_measured_exotic_source_outside_planet.py`, `verify_002g_followup.py`
- `10_Casimir_Negative/`: `verify_002_casimir_squeezed_vacuum.py`, `verify_002_exotic_term_hunt.py`, `verify_002_negative_energy_survey.py`
- `11_Master_Computer_Code/`: `event_horizon_002_all.py` (Omega-clean), `test_event_horizon_002_all.py`, `event_horizon_002.py`, `master_computer_solver.c/.py`, `test_master_computer_solver.py`, `sensor_actuator_sim.c/.py`, `test_sensor_actuator_sim.py`, `startup_shutdown_sim.c/.py`, `test_startup_shutdown_sim.py`, `eh_008_replay_audit_cli.py`, `verify_002_master_computer.py`
- `12_Formulas_Studies/`: `tesla_motor_event_horizon.py`, `test_tesla_motor_event_horizon.py`, `wave_master.py`, `test_wave_master.py`, `verify_002_curvature_er_tesla.py`, `verify_002_fork_pathway.py`, `verify_002_forks.py`, `verify_002_resistors_capacitors.py`, `verify_002_room_layers.py`, `verify_002_smaller_engine_scaling.py`, `verify_002_sound.py`, `verify_002_unified_formula.py`, and WB001 Wave parameter/formula JSONs

### Local Workspace
- `/workspace/negzero_search/`: `steering_spin.py`, `TESLA_RINGS_NEGATIVE_ENERGY_CHECK.py`, `MASTER_FORMULAS_1752.py`, `MASTER_FORMULAS_2054.py`
- `/workspace/event_horizon_video/`: verified metadata and scripts (strictly keeping Event Horizon video assets untouched)

---

## 3. Software, Code, Math & Cross-File Issues Found, Fixed & Verified

All **18 fixed files** are saved in `/workspace/event_horizon_advanced_test_2026-12-19/fixes/`. Original files were never overwritten.

| # | File | Severity | Issue & Root Cause | Fix Applied | Verification |
|---|---|---|---|---|---|
| 1 | `11_Master_Computer_Code/master_computer_solver.c` | **CRITICAL (Safety)** | Out-of-range `speed_fraction_c` (`> 1.0c` or `< 0`) returned `rho_need = 0.0`, and `NaN` inputs caused IEEE-754 `rho_gap > 0.0` to evaluate `false`, causing `solve_startup()` to return **`SOLVE_READY`** on superluminal, negative, or `NaN` inputs. Also used rounded `15.467 / 16.0` (333 kW drift vs Python). | Added strict `isfinite()` and domain checks on `gap_m`, `speed_fraction_c`, `extra_negative_rho`, and `crystals_alive`; any invalid input now forces `SOLVE_HOLD_REFUSED` (or `SOLVE_SCRAM` if e-stop/all-stop). Updated `ledger_gw()` to exact `34.7 + crystals * (23.2 / 24.0)`. | Compiled with `gcc -Wall -Wextra -Werror -fsanitize=address,undefined`; all 6 hostile C safety cases + self-test **PASS**. |
| 2 | `11_Master_Computer_Code/sensor_actuator_sim.c` | **HIGH (Safety/CLI)** | Silently ignored unknown CLI flags (exit 0 nominal run instead of rejecting); `clampd()` returned `NaN` if fed `NaN`; used rounded `15.467 / 16.0`. | Added strict CLI argument validation (exits 2 with error on unknown flags or extra args), `!isfinite()` safe clamp in `clampd()`, and exact `23.2 / 24.0` ledger math. | ASan/UBSan build + CLI fuzz test **PASS**. |
| 3 | `11_Master_Computer_Code/startup_shutdown_sim.c` | **MEDIUM (Parity)** | Used rounded `15.467 / 16.0` instead of exact `23.2 / 24.0` per-crystal power. | Updated to exact `23.2 / 24.0` for full C/Python ledger parity. | ASan/UBSan build + run **PASS**. |
| 4 | `12_Formulas_Studies/wave_master.py` | **HIGH (Physics/Math)** | `radius_from_tortoise(r_star)` hardcoded `low = RS + 1e-12` (`r* = -54.648`), failing to bracket `r* ∈ [-60, -54.65]` right inside the default `[-60, +60]` simulation grid (5.35 error at `r* = -60`). Also lacked finite/positive guards on `run_wave`, `tortoise`, `qnm`, and `mass_for_frequency`, causing `ZeroDivisionError` on `sigma=0` and infinite loop on `r_star=inf`. | Rewrote `radius_from_tortoise()` in log-space `u = ln(r/r_s - 1)` where `r* = r_s(1 + e^u + u)` is strictly monotonic and accurate down to `r* = -60` (error reduced by >11,700× to float64 floor `4.6e-4`). Added finite/positive/CFL validation across all functions. | Tortoise inversion at `-60, 0, +60`, analytic barrier peak `r0 = 2.9517`, all 18 unit tests + 6 boundary tests **PASS**. |
| 5 | `05_GATE05_Structure/eh_002g_bom_mass_rollup.py` & `test_eh_002g_prefab.py` | **HIGH (Cross-File Bug)** | Double-counted mass: assigned the entire 3-component lighter-machine total (`3,503.8 t`, which includes Gold X/Y + Brass Spine + Copper Z per `LIGHTER_MACHINE_RULING_ADDENDUM`) to `RING-XY-COMP` alone (whose actual pair mass is `2,100.8 t` per `event_horizon_002_all.py`), then added `SPINE-BRASS-32` (`162.1 t`) on top for `3,665.9 t`. | Corrected `RING-XY-COMP` mass to `2,100.8 t`, yielding accurate known mass totals of `2,262.9 t` (baseline 16-crystal) and `2,263.4 t` (fallback 20-crystal). Updated `test_eh_002g_prefab.py` assertions accordingly. | Cross-file BOM check + `test_eh_002g_prefab.py` **PASS**. |
| 6 | `11_Master_Computer_Code/event_horizon_002_all.py` (**Omega-Clean**) | **HIGH (Stability)** | Zero input validation across physics/structural/CLI functions: `ZeroDivisionError` on `casimir_density(0)`, `brass_strut_check(0)`, `torque_from_power(P, 0)`, `--bays 0`; accepted negative `--d-nm -5` (exit 0); accepted negative `total_gw` (reporting `radiator_pass: True` for `-945 m²`!); accepted degenerate tube walls `2*t >= d`; accepted `NaN`/`Inf`. | Added strict finite/domain guards (`_fin`, `_pos`, `_nonneg`) and CLI error exit 2 while **strictly preserving Brian's Omega-clean rules** (automated AST check verified **0 comments, 0 docstrings, 0 `$`**, no filler). | All 8 boundary/CLI tests + existing `test_event_horizon_002_all.py` + Omega-clean AST audit **PASS**. |
| 7 | `11_Master_Computer_Code/event_horizon_002.py` | **MEDIUM (Validation)** | `NaN`/`Inf` bypassed `<= 0` checks (`balance(inf)` crashed with `ZeroDivisionError`); `gear_ratio(())` accepted empty stages; negative `output_rpm`; `ledger()` accepted `bool` and `float`. | Added `_fin()` finite checks, non-empty `gear_ratio` check, non-negative `output_rpm` check, and strict `int` (non-bool) check in `ledger()`. | All 10 boundary/hostile tests + `test_event_horizon_002.py` **PASS**. |
| 8 | `11_Master_Computer_Code/master_computer_solver.py` & `12_Formulas_Studies/test_wave_master.py` | **MEDIUM (Parity/NaN)** | Used rounded `CRYSTAL_TOTAL_GW = 15.467` (333 kW drift vs `event_horizon_002.py`'s exact `16 * 23.2 / 24.0`); `NaN` bypassed `casimir_rho` and `rho_need` guards. | Updated to exact `16.0 * (23.2 / 24.0)` and added `_fin()` guards. Updated `test_wave_master.py` line 62 to assert exact formula parity. | Parity check + NaN tests + 30/30 `test_master_computer_solver.py` + 18/18 `test_wave_master.py` **PASS**. |
| 9 | `12_Formulas_Studies/tesla_motor_event_horizon.py` | **MEDIUM (Numerical)** | `resonant_frequency_hz(1e-300, 1e-300)` underflowed `L * C` to `0.0` and crashed with `ZeroDivisionError`; `quality_factor()` accepted negative frequency; `NaN`/`Inf` bypassed guards. | Replaced `sqrt(L * C)` with `sqrt(L) * sqrt(C)` (computes exact `1.59155e299 Hz` without crashing!), required positive `resonant_frequency` in `quality_factor()`, and added `_finite()` guards on all 11 functions. | All 5 numerical tests + `test_tesla_motor_event_horizon.py` **PASS**. |
| 10 | `02_Crystals_Facets/verify_002_16_crystals.py`, `verify_002_min_crystals.py`, `09_Tests_Verification/verify_002_vacuum.py`, `12_Formulas_Studies/verify_002_room_layers.py` | **MEDIUM (Portability)** | All 4 failed with `ModuleNotFoundError: No module named 'mpmath'`. | Rewrote using Python stdlib `math` and 30-digit `decimal.Decimal` with zero external dependencies, preserving all assertions verbatim. | All 4 scripts execute cleanly and **PASS**. |
| 11 | `05_GATE05_Structure/eh_002g_prefab_gate_audit.py`, `09_Tests_Verification/verify_002_casimir_plates_nitrogen.py`, `local/steering_spin.py` | **MEDIUM (Portability)** | Hardcoded machine-specific paths (`../002e/EH_002E_THERMAL_REPORT.json`, `~/workspace/your_files/EVENT_HORIZON_002`, `/home/hatch/workspace/your_files/`) caused `FileNotFoundError`. | Added portable path resolution with `EH_OUT_DIR` / `EH_002E_DIR` environment overrides, automatic `os.makedirs(..., exist_ok=True)`, and direct Stefan-Boltzmann radiator fallback in `eh_002g_prefab_gate_audit.py`. | All 3 scripts execute cleanly and **PASS**. |

---

## 4. Open Physical, Mechanical & Spec Decisions for Brian (Not Modified in Code)

These items are **design-level or physical hardware realities** that require Brian's explicit ruling or bench testing — we did not alter any design specs:

1. **Waste Heat Fraction Spec Discrepancy (1% vs. 10%):**
   - `event_horizon_002_all.py` and `eh_002g_prefab_gate_audit.py` calculate radiator area using `waste_heat_frac = 0.01` (1% → `501.67 MW` → `4,740.7 m²`, PASS under the `10,000 m²` limit).
   - `TWO_RING_CORE_RULING_ADDENDUM_2026-12-16.md` and `03_Bus_Waste_Radiator/EVENT_HORIZON_WASTE_10PCT_2026-12-19.zip` evaluate **10% waste heat** (`5.017 GW` → `47,407 m²`, nearly 5× over the `10,000 m²` radiator ceiling).
   - **Action needed:** Brian's ruling on whether 1% or 10% is the governing thermal rejection budget (and if 10%, whether radiator area/temperature limit changes).
2. **GATE_05 Strut Weld Knockdown (HOLD):**
   - 32-bay brass spine at `K = 1.2, weld = 0.85` yields `1.377×` diagonal buckling margin vs. the `1.39×` floor. The 40-bay fallback reaches `1.556×` and aligns 20 crystals to `4.0` bays/station, but remains an un-adopted paper fallback.
3. **GATE_07 Negative-Energy Source (BLOCKED / `HOLD_SOURCE_OPEN`):**
   - Casimir density is `−4.334 J/m³` at 100 nm (`39.60` orders short of `1.73×10⁴⁰ J/m³`) and `−535.03 J/m³` at 30 nm (`37.51` orders short). Balance equations are closed; physical exotic source remains open.
4. **GATE_08 Fabrication Sign-Off & BOM Mass TBDs (BLOCKED):**
   - Six BOM items remain `mass_t: null` (`RING-Z-CU`, `CRYSTAL-SI3N4`, `SWASH-A56`, `BUS-100KV`, `RAD-1200K`, `TF002-SENS`). Requires full FEA, arc-flash study, vendor certification, and physical bench tests before manufacturing opens.
5. **Historical Quantum 9 Helper Inside `startup_shutdown_sim.py`:**
   - The Dec 16, 2026 file `11_Master_Computer_Code/startup_shutdown_sim.py` still contains historical `q9_grover_matrix()` and `q9_advisory()` functions. Per Brian's strict separation rule (Event Horizon completely separate from Quantum 9), no Quantum 9 files were mixed into this audit; Brian may want to rule whether to strip those legacy helper functions from `startup_shutdown_sim.py`.
