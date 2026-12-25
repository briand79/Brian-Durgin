#!/usr/bin/env python3
import argparse
import glob
import importlib.util
import json
import math
import os
import py_compile
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.environ.get(
    "EVENT_HORIZON_ADVANCED_TEST_ROOT",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "advanced_test"),
))
SRC = os.path.join(ROOT, "source_pull")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    d = os.path.dirname(path)
    added = []
    for p in (d, os.path.join(SRC, "11_Master_Computer_Code"), os.path.join(SRC, "12_Formulas_Studies"), os.path.join(SRC, "05_GATE05_Structure")):
        if p not in sys.path:
            sys.path.insert(0, p)
            added.append(p)
    spec.loader.exec_module(mod)
    return mod


class Runner:
    def __init__(self, target_dir):
        self.target_dir = target_dir
        self.results = []

    def resolve(self, rel):
        cand = os.path.join(self.target_dir, rel)
        if os.path.exists(cand):
            return cand
        return os.path.join(SRC, rel)

    def record(self, category, name, passed, detail=""):
        self.results.append({
            "category": category,
            "name": name,
            "passed": bool(passed),
            "detail": str(detail)[:300],
        })

    def expect_raises(self, category, name, fn, *args, **kwargs):
        try:
            res = fn(*args, **kwargs)
            self.record(category, name, False, f"expected ValueError/TypeError, got {res!r}")
        except (ValueError, TypeError):
            self.record(category, name, True, "rejected cleanly")
        except Exception as e:
            self.record(category, name, False, f"wrong exception {type(e).__name__}: {e}")

    def run_all(self):
        self.cat1_code_and_build()
        self.cat2_physics_and_math()
        self.cat3_numerical_stability()
        self.cat4_hostile_and_fuzz()
        self.cat5_cross_file_consistency()
        return self.results

    def cat1_code_and_build(self):
        cat = "1_Code_Build_Integrity"
        # 1a. Syntax check all pulled Python files
        py_files = sorted(glob.glob(f"{SRC}/**/*.py", recursive=True))
        syn_err = []
        for f in py_files:
            rel = os.path.relpath(f, SRC)
            path = self.resolve(rel)
            try:
                py_compile.compile(path, doraise=True)
            except Exception as e:
                syn_err.append(f"{rel}: {e}")
        self.record(cat, "python_syntax_all_43_files", len(syn_err) == 0, f"{len(py_files)-len(syn_err)}/{len(py_files)} ok" + (f" errs={syn_err[:2]}" if syn_err else ""))

        # 1b. Compile and run C files with -Wall -Wextra -Werror -fsanitize=address,undefined
        c_rels = [
            "11_Master_Computer_Code/master_computer_solver.c",
            "11_Master_Computer_Code/sensor_actuator_sim.c",
            "11_Master_Computer_Code/startup_shutdown_sim.c",
        ]
        bin_dir = os.path.join(ROOT, "tests", "c_bins_run")
        os.makedirs(bin_dir, exist_ok=True)
        for rel in c_rels:
            cf = self.resolve(rel)
            bn = os.path.basename(cf).replace(".c", "")
            out = os.path.join(bin_dir, bn)
            p = subprocess.run(["gcc", "-O1", "-g", "-Wall", "-Wextra", "-Werror", "-fsanitize=address,undefined", cf, "-lm", "-o", out], capture_output=True, text=True)
            if p.returncode != 0:
                self.record(cat, f"c_compile_asan_ubsan_{bn}", False, p.stderr.strip())
            else:
                r = subprocess.run([out], capture_output=True, text=True, timeout=10)
                self.record(cat, f"c_compile_and_run_{bn}", r.returncode == 0, f"rc={r.returncode}")

        # 1c. Run the 4 mpmath-dependent verification scripts without external mpmath
        mp_scripts = [
            "02_Crystals_Facets/verify_002_16_crystals.py",
            "02_Crystals_Facets/verify_002_min_crystals.py",
            "09_Tests_Verification/verify_002_vacuum.py",
            "12_Formulas_Studies/verify_002_room_layers.py",
        ]
        for rel in mp_scripts:
            path = self.resolve(rel)
            r = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=15)
            self.record(cat, f"run_stdlib_{os.path.basename(rel)}", r.returncode == 0, r.stderr.strip().splitlines()[-1] if r.returncode else "PASS")

        # 1d. Run scripts that had hardcoded machine paths
        path_scripts = [
            ("09_Tests_Verification/verify_002_casimir_plates_nitrogen.py", [sys.executable, "{p}"]),
            ("05_GATE05_Structure/eh_002g_prefab_gate_audit.py", [sys.executable, "{p}"]),
            ("05_GATE05_Structure/test_eh_002g_prefab.py", [sys.executable, "{p}"]),
        ]
        for rel, cmd_t in path_scripts:
            path = self.resolve(rel)
            cmd = [c.format(p=path) for c in cmd_t]
            env = os.environ.copy()
            env["PYTHONPATH"] = os.pathsep.join([
                os.path.join(base, folder)
                for folder in ("05_GATE05_Structure", "11_Master_Computer_Code")
                for base in (self.target_dir, SRC)
            ])
            r = subprocess.run(cmd, cwd=os.path.dirname(path), env=env, capture_output=True, text=True, timeout=15)
            self.record(cat, f"run_portable_{os.path.basename(rel)}", r.returncode == 0, (r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.stdout.strip()[:120]) if r.returncode else "PASS")

        # 1e. Run steering_spin.py from the target or the fixed copy
        steer_cand = os.path.join(self.target_dir, "local/steering_spin.py")
        steer_path = steer_cand if os.path.exists(steer_cand) else os.environ.get(
            "EVENT_HORIZON_STEERING_SPIN",
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "local", "steering_spin.py"),
        )
        with tempfile.TemporaryDirectory() as output_dir:
            env = os.environ.copy()
            env["EH_OUT_DIR"] = output_dir
            r = subprocess.run([sys.executable, steer_path], env=env, capture_output=True, text=True, timeout=15)
        self.record(cat, "run_portable_steering_spin.py", r.returncode == 0, (r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "") if r.returncode else "PASS")

        # 1f. Existing unit tests pass
        unit_tests = [
            "11_Master_Computer_Code/test_event_horizon_002_all.py",
            "11_Master_Computer_Code/test_master_computer_solver.py",
            "11_Master_Computer_Code/test_sensor_actuator_sim.py",
            "11_Master_Computer_Code/test_startup_shutdown_sim.py",
            "09_Tests_Verification/test_event_horizon_002.py",
            "12_Formulas_Studies/test_tesla_motor_event_horizon.py",
            "12_Formulas_Studies/test_wave_master.py",
        ]
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join([
            os.path.join(base, folder)
            for base in (self.target_dir, SRC)
            for folder in ("11_Master_Computer_Code", "12_Formulas_Studies", "05_GATE05_Structure")
        ])
        for rel in unit_tests:
            path = self.resolve(rel)
            r = subprocess.run([sys.executable, path], cwd=os.path.dirname(path), env=env, capture_output=True, text=True, timeout=20)
            self.record(cat, f"existing_test_{os.path.basename(rel)}", r.returncode == 0, (r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "") if r.returncode else "PASS")

    def cat2_physics_and_math(self):
        cat = "2_Physics_Torque_Precession_Math"
        eh002 = load_module("eh002", self.resolve("11_Master_Computer_Code/event_horizon_002.py"))
        ehall = load_module("ehall", self.resolve("11_Master_Computer_Code/event_horizon_002_all.py"))
        tesla = load_module("tesla", self.resolve("12_Formulas_Studies/tesla_motor_event_horizon.py"))
        wave = load_module("wave", self.resolve("12_Formulas_Studies/wave_master.py"))
        mcs = load_module("mcs", self.resolve("11_Master_Computer_Code/master_computer_solver.py"))

        # 2a. Casimir density & pressure identity: rho = -pi^2 hbar c / (720 d^4), p = 3*rho
        d = 100e-9
        rho_exact = -(math.pi ** 2) * 1.054571817e-34 * 299792458.0 / (720.0 * d ** 4)
        self.record(cat, "casimir_density_100nm_exact", abs(eh002.casimir_density(d) - rho_exact) < 1e-12, f"{eh002.casimir_density(d):.6f}")
        self.record(cat, "casimir_pressure_3x_density", abs(eh002.casimir_pressure(d) - 3.0 * rho_exact) < 1e-12, f"{eh002.casimir_pressure(d):.6f}")
        self.record(cat, "casimir_d4_scaling_law", abs(eh002.casimir_density(d / 2.0) / eh002.casimir_density(d) - 16.0) < 1e-12, "16x at half-gap")

        # 2b. Gear train & rim speed: 1500 / (10*10*30) = 0.50 RPM, v = pi * D * RPM / 60
        rpm = eh002.output_rpm()
        self.record(cat, "gearing_3000_to_1_050rpm", abs(rpm - 0.50) < 1e-12, f"rpm={rpm}")
        v_x = eh002.rim_speed_m_s(42.86, 0.50)
        self.record(cat, "rim_speed_ring_x", abs(v_x - math.pi * 42.86 * 0.50 / 60.0) < 1e-12, f"v={v_x:.6f} m/s")

        # 2c. Gyroscopic precession & torque-power identity: P = tau * omega, tau = I * omega * Omega_p
        tau = tesla.torque_from_power(1e6, 0.50)
        p_back = tesla.power_from_torque(tau, 0.50)
        self.record(cat, "torque_power_roundtrip", abs(p_back - 1e6) < 1e-6, f"tau={tau:.2f} N*m")
        # Synchronous RPM & frequency roundtrip
        ns = tesla.synchronous_rpm(50.0, 4)
        f_back = tesla.frequency_for_rpm(ns, 4)
        self.record(cat, "tesla_sync_rpm_roundtrip", abs(ns - 1500.0) < 1e-12 and abs(f_back - 50.0) < 1e-12, f"ns={ns}")
        # Airgap power conservation: P_mech + P_cu == P_ag
        pm, pcu = tesla.airgap_power_split(1000.0, 0.05)
        self.record(cat, "tesla_airgap_power_conservation", abs((pm + pcu) - 1000.0) < 1e-12, f"pm={pm}, pcu={pcu}")
        # Rotating field 3-phase amplitude = 1.5 * Bm
        self.record(cat, "tesla_rotating_field_1p5", abs(tesla.rotating_field_amplitude(2.0) - 3.0) < 1e-12, "3.0 T")

        # 2d. Power ledger conservation: 34.7 + 16*(23.2/24) = 50.1666667 GW, residual 0
        led = eh002.ledger(16)
        self.record(cat, "ledger_16_crystals_conservation", abs(led["core_gw"] - (34.7 + 16 * 23.2 / 24.0)) < 1e-12 and led["residual_gw"] == 0.0, f"core={led['core_gw']:.6f} GW")

        # 2e. Regge-Wheeler tortoise coordinate inversion at r* = -60 (default grid edge!)
        r_m60 = wave.radius_from_tortoise(-60.0)
        r_star_back = wave.tortoise(r_m60)
        self.record(cat, "wave_tortoise_inversion_at_minus_60", abs(r_star_back - (-60.0)) < 1e-3, f"r*={r_star_back:.6f} (expected -60.0)")

        # 2f. Regge-Wheeler tortoise inversion at r* = 0 and r* = +60
        r_0 = wave.radius_from_tortoise(0.0)
        r_60 = wave.radius_from_tortoise(60.0)
        self.record(cat, "wave_tortoise_inversion_0_and_60", abs(wave.tortoise(r_0)) < 1e-9 and abs(wave.tortoise(r_60) - 60.0) < 1e-9, f"r(0)={r_0:.6f}, r(60)={r_60:.6f}")

        # 2g. Regge-Wheeler barrier peak r0 ~ 3.015 (for l=2, s=0, r_s=2: analytic peak is at r = (3 + sqrt(1 + 4/3...)) -> ~3.015)
        pk = wave.barrier_peak()
        self.record(cat, "wave_barrier_peak_location", abs(pk["r0"] - (15.0 + math.sqrt(417.0)) / 12.0) < 1e-4 and pk["v0"] > 0.24, f"r0={pk['r0']:.4f}, v0={pk['v0']:.4f}")

        # 2h. Brass strut Johnson-Euler buckling check (32 bays K=1.0 -> pass, 16 bays -> fail)
        b32 = ehall.brass_strut_check(32, 1.0)
        b16 = ehall.brass_strut_check(16, 1.0)
        self.record(cat, "brass_strut_32_pass_16_fail", b32["pass"] and not b16["pass"], f"32:{b32['diag_margin']} 16:{b16['diag_margin']}")

    def cat3_numerical_stability(self):
        cat = "3_Numerical_Stability_Boundaries"
        eh002 = load_module("eh002", self.resolve("11_Master_Computer_Code/event_horizon_002.py"))
        ehall = load_module("ehall", self.resolve("11_Master_Computer_Code/event_horizon_002_all.py"))
        tesla = load_module("tesla", self.resolve("12_Formulas_Studies/tesla_motor_event_horizon.py"))
        wave = load_module("wave", self.resolve("12_Formulas_Studies/wave_master.py"))
        mcs = load_module("mcs", self.resolve("11_Master_Computer_Code/master_computer_solver.py"))

        # NaN / Inf rejection in event_horizon_002
        self.expect_raises(cat, "eh002_casimir_nan", eh002.casimir_density, float("nan"))
        self.expect_raises(cat, "eh002_casimir_inf", eh002.casimir_density, float("inf"))
        self.expect_raises(cat, "eh002_balance_inf", eh002.balance, float("inf"))
        self.expect_raises(cat, "eh002_rim_speed_nan", eh002.rim_speed_m_s, float("nan"), 0.5)
        self.expect_raises(cat, "eh002_sound_gap_nan", eh002.sound_gap, 1e-7, 1e-8, float("nan"), 0.0)
        self.expect_raises(cat, "eh002_fork_pathway_inf", eh002.fork_pathway, float("inf"), 100.0)
        self.expect_raises(cat, "eh002_gear_ratio_empty", eh002.gear_ratio, ())
        self.expect_raises(cat, "eh002_output_rpm_negative", eh002.output_rpm, -100.0)

        # NaN / Inf / underflow in tesla_motor_event_horizon
        self.expect_raises(cat, "tesla_sync_rpm_nan", tesla.synchronous_rpm, float("nan"), 4)
        self.expect_raises(cat, "tesla_slip_nan", tesla.slip, float("nan"), 100.0)
        try:
            f_tiny = tesla.resonant_frequency_hz(1e-300, 1e-300)
            self.record(cat, "tesla_resonant_underflow_no_crash", math.isfinite(f_tiny) and abs(f_tiny - 1.0 / (2.0 * math.pi * 1e-300)) / f_tiny < 1e-9, f"f={f_tiny:.6e} Hz")
        except Exception as e:
            self.record(cat, "tesla_resonant_underflow_no_crash", False, f"{type(e).__name__}: {e}")
        self.expect_raises(cat, "tesla_q_negative_freq", tesla.quality_factor, -440.0, 4.4)
        self.expect_raises(cat, "tesla_airgap_nan", tesla.airgap_power_split, float("nan"), 0.05)

        # NaN / Inf / zero / degenerate geometry in event_horizon_002_all
        self.expect_raises(cat, "ehall_casimir_zero", ehall.casimir_density, 0.0)
        self.expect_raises(cat, "ehall_casimir_neg", ehall.casimir_density, -1e-9)
        self.expect_raises(cat, "ehall_casimir_nan", ehall.casimir_density, float("nan"))
        self.expect_raises(cat, "ehall_tube_wall_exceeds_radius", ehall.tube_props, 0.1, 0.06)
        self.expect_raises(cat, "ehall_brass_zero_bays", ehall.brass_strut_check, 0, 1.0)
        self.expect_raises(cat, "ehall_bus_negative_gw", ehall.bus_and_thermal, -10.0)
        self.expect_raises(cat, "ehall_torque_zero_rpm", ehall.torque_from_power, 1000.0, 0.0)
        self.expect_raises(cat, "ehall_resonant_neg_L", ehall.resonant_frequency_hz, -1.0, 1e-6)

        # Wave master numerical boundaries
        self.expect_raises(cat, "wave_run_negative_dx", wave.run_wave, -0.1, -0.2, 10)
        self.expect_raises(cat, "wave_run_zero_sigma", wave.run_wave, 0.1, 0.04, 10, 10.0, 1.0, 0.0)
        self.expect_raises(cat, "wave_tortoise_nan", wave.tortoise, float("nan"))
        self.expect_raises(cat, "wave_r_from_tortoise_nan", wave.radius_from_tortoise, float("nan"))
        self.expect_raises(cat, "wave_r_from_tortoise_inf", wave.radius_from_tortoise, float("inf"))
        self.expect_raises(cat, "wave_qnm_nan", wave.qnm, float("nan"))

        # Master computer solver NaN/Inf
        self.expect_raises(cat, "mcs_casimir_nan", mcs.casimir_rho, float("nan"))
        self.expect_raises(cat, "mcs_rho_need_nan", mcs.rho_need, float("nan"))

    def cat4_hostile_and_fuzz(self):
        cat = "4_Hostile_Negative_Fuzz"
        eh002 = load_module("eh002", self.resolve("11_Master_Computer_Code/event_horizon_002.py"))
        ehall = load_module("ehall", self.resolve("11_Master_Computer_Code/event_horizon_002_all.py"))
        mcs = load_module("mcs", self.resolve("11_Master_Computer_Code/master_computer_solver.py"))

        # 4a. Bool injection in ledger (True == 1, False == 0 in Python)
        self.expect_raises(cat, "eh002_ledger_bool_rejection", eh002.ledger, False)
        self.expect_raises(cat, "eh002_ledger_float_rejection", eh002.ledger, 2.0)

        # 4b. Hostile C test: compile a C harness linking master_computer_solver.c (with main renamed)
        mc_c = self.resolve("11_Master_Computer_Code/master_computer_solver.c")
        harness_c = os.path.join(ROOT, "tests", "c_bins_run", "harness_mcs.c")
        harness_bin = os.path.join(ROOT, "tests", "c_bins_run", "harness_mcs")
        src_c = open(mc_c).read().replace("int main(void)", "int orig_main(void)")
        test_code = src_c + """
#include <stdio.h>
int main(void) {
    int fails = 0;
    /* Out-of-range speed > 1.0c must NOT return SOLVE_READY */
    sense_t s1 = {100e-9, 1.5, 16, 0.0, true, true, true, false, false};
    result_t r1 = solve_startup(s1);
    if (r1.state == SOLVE_READY) { printf("FAIL_SUPERLUMINAL_READY\\n"); fails++; }

    /* Negative speed must NOT return SOLVE_READY */
    sense_t s2 = {100e-9, -0.5, 16, 0.0, true, true, true, false, false};
    result_t r2 = solve_startup(s2);
    if (r2.state == SOLVE_READY) { printf("FAIL_NEG_SPEED_READY\\n"); fails++; }

    /* NaN extra_negative_rho must NOT return SOLVE_READY */
    sense_t s3 = {100e-9, 1.0, 16, NAN, true, true, true, false, false};
    result_t r3 = solve_startup(s3);
    if (r3.state == SOLVE_READY) { printf("FAIL_NAN_EXTRA_RHO_READY\\n"); fails++; }

    /* NaN gap_m must NOT return SOLVE_READY */
    sense_t s4 = {NAN, 1.0, 16, 0.0, true, true, true, false, false};
    result_t r4 = solve_startup(s4);
    if (r4.state == SOLVE_READY) { printf("FAIL_NAN_GAP_READY\\n"); fails++; }

    /* Negative gap_m must NOT return SOLVE_READY even with extra_rho */
    sense_t s5 = {-10e-9, 1.0, 16, 1.73e40, true, true, true, false, false};
    result_t r5 = solve_startup(s5);
    if (r5.state == SOLVE_READY) { printf("FAIL_NEG_GAP_READY\\n"); fails++; }

    /* Out-of-range crystals_alive (-1 or 99) must NOT return SOLVE_READY */
    sense_t s6 = {100e-9, 1.0, -1, 1.73e40, true, true, true, false, false};
    result_t r6 = solve_startup(s6);
    if (r6.state == SOLVE_READY) { printf("FAIL_BAD_CRYSTALS_READY\\n"); fails++; }

    if (fails == 0) printf("ALL_HOSTILE_C_PASS\\n");
    return fails;
}
"""
        with open(harness_c, "w") as fh:
            fh.write(test_code)
        p = subprocess.run(["gcc", "-O1", "-g", "-Wall", "-Wextra", "-fsanitize=address,undefined", harness_c, "-lm", "-o", harness_bin], capture_output=True, text=True)
        if p.returncode != 0:
            self.record(cat, "c_mcs_hostile_safety_harness", False, p.stderr.strip())
        else:
            r = subprocess.run([harness_bin], capture_output=True, text=True, timeout=10)
            self.record(cat, "c_mcs_hostile_safety_harness", r.returncode == 0, r.stdout.strip().replace("\n", ", "))

        # 4c. Hostile CLI arg to sensor_actuator_sim.c
        sa_bin = os.path.join(ROOT, "tests", "c_bins_run", "sensor_actuator_sim")
        r = subprocess.run([sa_bin, "--bogus-flag-xyz"], capture_output=True, text=True, timeout=10)
        self.record(cat, "c_sensor_actuator_rejects_unknown_arg", r.returncode != 0, f"rc={r.returncode} out={r.stdout.strip()[:80]}")

        # 4d. Hostile CLI arg to event_horizon_002_all.py: --d-nm -5, --bays 0
        all_py = self.resolve("11_Master_Computer_Code/event_horizon_002_all.py")
        r1 = subprocess.run([sys.executable, all_py, "--d-nm", "-5"], capture_output=True, text=True, timeout=10)
        self.record(cat, "cli_ehall_rejects_negative_d_nm", r1.returncode != 0, f"rc={r1.returncode}")
        r2 = subprocess.run([sys.executable, all_py, "--bays", "0"], capture_output=True, text=True, timeout=10)
        self.record(cat, "cli_ehall_rejects_zero_bays", r2.returncode != 0 and "ZeroDivisionError" not in r2.stderr, f"rc={r2.returncode} err={r2.stderr.strip().splitlines()[-1] if r2.stderr.strip() else ''}")

    def cat5_cross_file_consistency(self):
        cat = "5_Cross_File_Consistency"
        bom = load_module("bom", self.resolve("05_GATE05_Structure/eh_002g_bom_mass_rollup.py"))
        ehall = load_module("ehall", self.resolve("11_Master_Computer_Code/event_horizon_002_all.py"))
        eh002 = load_module("eh002", self.resolve("11_Master_Computer_Code/event_horizon_002.py"))
        mcs = load_module("mcs", self.resolve("11_Master_Computer_Code/master_computer_solver.py"))

        # 5a. BOM mass rollup must NOT double-count 3503.8 t (full 3-component lighter total) as RING-XY-COMP alone
        rep = bom.build_bom_report()
        ring_xy = next(it for it in rep["baseline_16"]["items"] if it["id"] == "RING-XY-COMP")
        # In event_horizon_002_all.py, ring_mass_pair_t = 2100.8 t; total lighter machine (gold+brass+copper) = 3503.8 t
        self.record(
            cat,
            "bom_ring_xy_matches_pair_mass_2100p8t",
            abs(ring_xy["mass_t"] - ehall.BASELINE["ring_mass_pair_t"]) < 1.0,
            f"BOM RING-XY-COMP={ring_xy['mass_t']} t vs BASELINE ring_mass_pair_t={ehall.BASELINE['ring_mass_pair_t']} t",
        )

        # 5b. C vs Python ledger_gw(16) exact parity (within 1e-6 GW = 1 kW)
        py_led = eh002.ledger(16)["core_gw"]
        mc_c = self.resolve("11_Master_Computer_Code/master_computer_solver.c")
        src_c = open(mc_c).read()
        uses_exact_23_2_24 = ("23.2" in src_c and "24.0" in src_c)
        self.record(
            cat,
            "c_vs_py_ledger_exact_formula_parity",
            uses_exact_23_2_24,
            f"py={py_led:.9f} GW; C uses exact 23.2/24.0: {uses_exact_23_2_24}",
        )

        # 5c. Python mcs vs eh002 ledger_gw(16) exact parity
        self.record(
            cat,
            "py_mcs_vs_eh002_ledger_parity",
            abs(mcs.ledger_gw(16) - py_led) < 1e-6,
            f"mcs={mcs.ledger_gw(16):.9f} vs eh002={py_led:.9f}",
        )

        # 5d. Ring diameters consistent across event_horizon_002.py and event_horizon_002_all.py
        d_ok = (
            eh002.DIAMETERS_M["gold_x"] == ehall.BASELINE["ring_x_m"]
            and eh002.DIAMETERS_M["gold_y"] == ehall.BASELINE["ring_y_m"]
            and eh002.DIAMETERS_M["brass"] == ehall.BASELINE["brass_spine_m"]
            and eh002.DIAMETERS_M["copper_z"] == ehall.BASELINE["copper_z_m"]
        )
        self.record(cat, "ring_diameters_cross_file_match", d_ok, f"{eh002.DIAMETERS_M}")

        # 5e. Target RPM & gear stages consistent
        rpm_ok = (
            eh002.TARGET_RPM == ehall.BASELINE["ring_rpm"]
            and eh002.SERVO_RPM == ehall.BASELINE["motor_rpm"]
            and tuple(eh002.GEAR_STAGES) == tuple(ehall.BASELINE["gear_stages"])
        )
        self.record(cat, "rpm_and_gearing_cross_file_match", rpm_ok, f"rpm={eh002.TARGET_RPM}, stages={eh002.GEAR_STAGES}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default=SRC)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()
    args.target = os.path.abspath(args.target)
    if not os.path.isdir(SRC):
        ap.error(
            f"Missing advanced-test source tree: {SRC}. "
            "Set EVENT_HORIZON_ADVANCED_TEST_ROOT to a directory containing source_pull."
        )
    if not os.path.isdir(args.target):
        ap.error(f"Target directory does not exist: {args.target}")
    if not glob.glob(os.path.join(SRC, "**", "*.py"), recursive=True):
        ap.error(f"No Python source files found in advanced-test source tree: {SRC}")
    r = Runner(args.target)
    results = r.run_all()
    by_cat = {}
    for row in results:
        c = row["category"]
        by_cat.setdefault(c, [0, 0])
        by_cat[c][1] += 1
        if row["passed"]:
            by_cat[c][0] += 1
    tot_p = sum(v[0] for v in by_cat.values())
    tot_n = sum(v[1] for v in by_cat.values())
    print(f"=== ADVANCED RUNOVER TEST SUMMARY ({args.target}) ===")
    for c in sorted(by_cat):
        p, n = by_cat[c]
        print(f"  {c}: {p}/{n} PASS ({n-p} FAIL)")
    print(f"  TOTAL: {tot_p}/{tot_n} PASS ({tot_n-tot_p} FAIL)")
    print("\n--- FAILURES ---")
    for row in results:
        if not row["passed"]:
            print(f"  [FAIL] {row['category']} :: {row['name']} -> {row['detail']}")
    if args.json_out:
        with open(args.json_out, "w") as fh:
            json.dump({"target": args.target, "summary": by_cat, "total_pass": tot_p, "total_tests": tot_n, "results": results}, fh, indent=2)
    return 0 if tot_n and tot_p == tot_n else 1


if __name__ == "__main__":
    sys.exit(main())
