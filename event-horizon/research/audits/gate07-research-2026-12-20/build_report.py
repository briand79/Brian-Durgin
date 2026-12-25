import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CREDIT = "Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok."


def e(x, n=3):
    return ("%." + str(n) + "e") % x


def main():
    with open(os.path.join(HERE, "gate07_results_2026-12-20.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    b = d["baseline"]
    s = d["source_side"]
    m = d["metric_side"]
    lp = d["lab_plan_phase1"]
    L = []
    A = L.append
    A("# Event Horizon — GATE_07 Negative-Energy Wall Engineering & Experimental Research Package")
    A("")
    A("**Date:** 2026-12-20  ")
    A("**Credit:** " + CREDIT + "  ")
    A("**Scope:** Paper and analytical research plus a buildable Phase-1 lab plan. Event Horizon only, two-ring core.")
    A("")
    A("## Executive status")
    A("")
    A("| Item | Value |")
    A("|---|---|")
    A("| GATE_07_NEGATIVE_ENERGY_WALL | **OPEN_PHYSICAL_SOURCE_REQUIRED** |")
    A("| Sub-status | **HOLD_SOURCE_OPEN** |")
    A("| Record demand at v = c | 1.73e40 J/m³ |")
    A("| Ideal Casimir at 30 nm (record safe floor) | %.2f J/m³ |" % b["rho_30nm_j_m3"])
    A("| Gap | **%.2f orders of magnitude** |" % b["orders_short_30nm"])
    A("| Physical exotic source built? | No. None is claimed. |")
    A("| Gap closed? | No. |")
    A("")
    A("Nothing in this package closes Gate 7. Standard quantum field theory gives real but tiny negative energy densities. Quantum inequalities limit how deep and how long negative energy can last. Metric-side ideas can lower the demand or, for subluminal positive-energy shells, remove the exotic requirement, but none of them produces a superluminal exotic wall.")
    A("")
    A("## Two-ring core of record")
    A("")
    A("| Item | Value |")
    A("|---|---|")
    A("| Gold X | Ø 42.86 m |")
    A("| Gold Y | Ø 36.61 m, 15° offset |")
    A("| Brass spine | 40-bay hollow, Ø 29.91 m |")
    A("| Copper Z | silver-clad, Ø 25.00 m |")
    A("| Crystals / bays | 20 crystals / 40 bays |")
    A("| Ledger | 54.03375 GW |")
    A("| Engine bubble | 46 m |")
    A("| Cone | 57.9° |")
    A("")
    A("## 1. Audit of existing Gate 7 source files (read-only)")
    A("")
    A("| File | Verified result |")
    A("|---|---|")
    for a in d["existing_source_audit"]:
        A("| " + chr(96) + a["file"] + chr(96) + " | %s |" % a["result"])
    A("")
    A("All original files were run from copies or read only; SHA-256 of the originals is unchanged before and after this work.")
    A("")
    A("## 2. Baseline confirmation")
    A("")
    A("Formula: ρ_C(a) = −π² ħ c / (720 a⁴). Orders short = log₁₀(1.73e40 / |ρ_C|).")
    A("")
    A("| Gap (nm) | Ideal ρ (J/m³) | Orders short (ideal) | Plasma-model factor (Au) | Orders short (plasma model) | Regime |")
    A("|---:|---:|---:|---:|---:|---|")
    for r in b["rows"]:
        A("| %g | %s | %.2f | %.3f | %.2f | %s |" % (r["gap_nm"], e(r["ideal_rho_j_m3"]), r["orders_short_ideal"], r["plasma_model_factor_au"], r["orders_short_plasma_model_au"], r["regime"]))
    A("")
    A("- Casimir gap that would reach 1.73e40 J/m³ by the ideal formula: %s m." % e(b["gap_needed_for_need_m"]))
    A(("- Au/Ag plasma wavelength ≈ %.1f nm. " % b["au_plasma_wavelength_nm"]) + b["floor_note"])
    A("- " + b["real_gold_record_note"])
    A("- The plasma-model factor is an illustrative interpolation, not a Lifshitz computation; it shows finite conductivity makes the shortfall larger.")
    A("")
    A("## 3. Source-side mechanisms trade study")
    A("")
    A("Ford-Roman quantum inequality (massless scalar): the sampled negative density obeys ∫ ρ(t) w(t) dt ≥ −3 ħ / (32 π² c³ τ⁴). Electromagnetic form: coefficient 3/(16 π²).")
    A("")
    A("| Mechanism | Magnitude (J/m³) | Sign | Orders short of 1.73e40 | Basis / status |")
    A("|---|---:|---|---:|---|")
    for x in s["entries"]:
        basis = x["basis"].replace("|", "\\|")
        A("| %s | %s | %s | %.2f | %s / %s |" % (x["mechanism"], e(x["magnitude_j_m3"]), x["sign"], x["orders_short_of_need"], basis, x["status"]))
    A("")
    A("- Best physically valid static-gap value: %s, %s J/m³, **%.2f orders short**." % (s["best_physically_valid_gap_entry"], e(s["best_physically_valid_gap_j_m3"]), s["best_physically_valid_gap_orders_short"]))
    A("- Quantum-inequality sampling time at the required density: %s s (scalar), %s s (EM); length c·τ ≈ %s m." % (e(s["qi_scalar_duration_at_need_s"]), e(s["qi_em_duration_at_need_s"]), e(s["qi_length_scalar_at_need_m"])))
    A("- " + s["conclusion"])
    A("")
    A("## 4. Metric-demand-side reduction trade study")
    A("")
    A("Alcubierre equatorial energy density: ρ = −(c⁴ / 32πG) (v_s/c)² (df/dr_s)², f = [tanh σ(r_s+R) − tanh σ(r_s−R)] / [2 tanh σR]. Peak |ρ| scales as (v/c)² σ² ≈ (v/c)² / Δ².")
    A("The integrated energy below is the Eulerian-observer energy density integrated over a constant-time spatial slice, not the ADM mass. Its spherical angular factor is ∫sin²θ dΩ = 8π/3. Earlier versions used 4π/3 and understated this integral and its mass-equivalent columns by a factor of two.")
    A("")
    A(m["record_need_over_sigma1_peak_note"])
    A("")
    A("### 4.1 Wall-thickness scaling, 46 m bubble (R = 23 m), v = c")
    A("")
    A("| σ (1/m) | Wall 10–90 thickness (m) | Peak \\|ρ\\| (J/m³) | Orders above Casimir 30 nm | Integrated Eulerian energy (J) | Mass equivalent (solar) |")
    A("|---:|---:|---:|---:|---:|---:|")
    for r in m["wall_rows"]:
        A("| %.4g | %.4g | %s | %.2f | %s | %s |" % (r["sigma_per_m"], r["wall_thickness_10_90_m"], e(r["peak_density_magnitude_j_m3_v_c"]), r["orders_short_vs_casimir_30nm"], e(r["total_negative_energy_j_v_c"]), e(r["total_negative_mass_solar"])))
    A("")
    A("Widening the wall lowers peak density only as 1/Δ², and very wide walls raise the total negative energy again. Reaching the 30 nm Casimir density by widening alone needs a wall about %.2e times thicker than the record wall." % m["wall_widening_factor_to_reach_casimir_30nm"])
    A("")
    A("### 4.2 Speed scaling (record demand × (v/c)²)")
    A("")
    A("| v/c | Required density (J/m³) | Orders above Casimir 30 nm |")
    A("|---:|---:|---:|")
    for r in m["speed_rows"]:
        A("| %s | %s | %.2f |" % (e(r["v_over_c"], 3), e(r["required_density_j_m3"]), r["orders_short_vs_casimir_30nm"]))
    A("")
    A("Casimir at 30 nm matches the demand only at v/c ≈ %s, i.e. effectively at rest." % e(m["speed_to_reach_casimir_30nm_v_over_c"]))
    A("")
    A("### 4.3 Van Den Broeck (1999) pocket geometry")
    A("")
    vd = m["van_den_broeck"]
    A(vd["scaling"] + ".")
    A("")
    A("| Expansion α | Outer-shell energy scale (J) | Mass scale (kg) | Reduction vs α = 1 |")
    A("|---:|---:|---:|---:|")
    for r in vd["rows"]:
        A("| %s | %s | %s | %s |" % (e(r["expansion_alpha"], 0), e(r["outer_shell_energy_scale_j"]), e(r["outer_shell_mass_scale_kg"]), e(r["reduction_factor_vs_alpha_1"], 0)))
    A("")
    px = vd["published_example"]
    A("Published example: %s" % px["note"])
    A("")
    A("### 4.4 Bobrick-Martire (2021) positive-energy subluminal warp shell")
    A("")
    bm = m["bobrick_martire"]
    A("%s. Exotic negative energy required: **0 J/m³**, exotic gap **0 orders**." % bm["classification"])
    A("")
    A("Interior clock rate for a positive shell: N_in = √(1 − 2GM/(c²R)); slowing fraction = 1 − N_in. Paper check: Earth-mass shell at 10 m gives %.2e vs paper \"small fraction of 4·10⁻⁴\"." % bm["paper_check_earth_mass_10m_clock_slowing"])
    A("")
    A("Positive energy budget for the 46 m bubble (R = 23 m):")
    A("")
    A("| Case | Shell mass (kg) | Earth masses | Solar masses | Clock slowing | Mass-energy (J) | Years of 54.03375 GW output |")
    A("|---|---:|---:|---:|---:|---:|---:|")
    for r in bm["rows_R23"]:
        A("| %s | %s | %.3g | %s | %.3g | %s | %s |" % (r["case"], e(r["shell_mass_kg"]), r["shell_mass_earth"], e(r["shell_mass_solar"]), r["interior_clock_slowing_fraction"], e(r["mass_energy_j"]), e(r["years_of_54_03375_GW_output"])))
    A("")
    A("Schwarzschild limit mass for R = 23 m: %s solar masses." % e(bm["schwarzschild_limit_mass_solar_R23"]))
    A("")
    A("Limitations:")
    for x in bm["limitations"]:
        A("- " + x)
    A("")
    A("### 4.5 Lentz (2021) hyperbolic-shift soliton")
    A("")
    A("- " + m["lentz"]["claim"])
    A("- " + m["lentz"]["critique"])
    A("- Status: **%s**." % m["lentz"]["status"])
    A("")
    A("## 5. Decision matrix for Brian")
    A("")
    A("| Path | Concept | Negative-energy requirement | Status | Gap | Needs | What the lab can do |")
    A("|---|---|---|---|---|---|---|")
    for x in d["decision_matrix"]:
        A("| **%s** | %s | %s | %s | %s | %s | %s |" % (x["path"], x["name"], x["negative_energy_requirement"], x["status"], x["gap"], x["needs"], x["what_lab_can_do"]))
    A("")
    A("Choosing Path B would be a design ruling by Brian. This package does not change the Event Horizon design and does not close Gate 7.")
    A("")
    A("## 6. Buildable Phase-1 benchtop GATE_07 lab test plan")
    A("")
    A(lp["note"])
    for key in ("experiment_7A", "experiment_7B", "experiment_7C"):
        x = lp[key]
        A("")
        A("### %s — %s" % (key.replace("experiment_", "Experiment "), x["title"]))
        A("")
        for k, v in x.items():
            if k == "title":
                continue
            if isinstance(v, list):
                v = "; ".join(str(i) for i in v)
            elif isinstance(v, dict):
                v = "; ".join("%s: %s" % (kk, ("%.4g" % vv)) for kk, vv in v.items())
            elif isinstance(v, float):
                v = "%.4g" % v
            A("- **%s:** %s" % (k.replace("_", " "), v))
    A("")
    A("## 7. Verification")
    A("")
    A("- " + chr(96) + "eh_gate07_study.py" + chr(96) + " writes " + chr(96) + "gate07_results_2026-12-20.json" + chr(96) + " deterministically.")
    A("- " + chr(96) + "test_eh_gate07.py" + chr(96) + " checks formulas, baseline reproduction, Ford-Roman bounds, Bobrick-Martire zero exotic energy, honest HOLD_SOURCE_OPEN status, credit, determinism and separation. " + chr(96) + "test_output.txt" + chr(96) + " is a historical run, not the output of the current tests.")
    A("- " + chr(96) + "SHA256SUMS" + chr(96) + " covers every package file.")
    A("")
    A("## Honesty statement")
    A("")
    A("No physical exotic negative-energy source has been built. The 37.51-order gap is not closed. GATE_07 remains OPEN_PHYSICAL_SOURCE_REQUIRED / HOLD_SOURCE_OPEN.")
    A("")
    A(CREDIT)
    A("")
    with open(os.path.join(HERE, "EVENT_HORIZON_GATE07_RESEARCH_PACKAGE_2026-12-20.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("report written")


if __name__ == "__main__":
    main()
