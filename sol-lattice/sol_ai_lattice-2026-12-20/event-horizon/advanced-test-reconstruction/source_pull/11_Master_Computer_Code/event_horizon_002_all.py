import argparse
import hashlib
import json
import math
import sys
HBAR = 1.054571817e-34
C_LIGHT = 299792458.0
G0 = 9.80665
SIGMA_SB = 5.670374419e-8
PI = math.pi
BASELINE = {
    "status": "paper_only_no_design_change",
    "manufacturing_gate": "CLOSED",
    "negative_source": "HOLD_SOURCE_OPEN",
    "ring_x_m": 42.86,
    "ring_y_m": 36.61,
    "brass_spine_m": 29.91,
    "copper_z_m": 25.0,
    "phase_offset_deg": 15.0,
    "ring_rpm": 0.5,
    "motor_rpm": 1500.0,
    "gear_stages": (10, 10, 30),
    "rings_gw": 34.7,
    "per_crystal_gw_exact": 23.2 / 24.0,
    "crystals_baseline": 16,
    "crystals_fallback": 20,
    "cone_trigger_deg": 45.0,
    "cone_modeled_deg": 47.11,
    "bubble_need_jm3": 1.73e40,
    "gap_orders_30nm": 37.51,
    "bus_kv": 100.0,
    "tf002_role": "SENSORS_ONLY",
    "tf002_hz": 440.0,
    "tf002_q": 100.0,
    "waste_heat_frac": 0.01,
    "radiator_temp_k": 1200.0,
    "radiator_eps": 0.9,
    "radiator_limit_m2": 10000.0,
    "exhaust_v_over_c": 0.01,
    "bubble_target_m": 343.0,
    "bubble_ref_m": 46.0,
    "ship_rev1_dims_m": (324.1, 94.5, 61.1),
    "ship_rev1_mass_t": 151696.0,
    "ring_mass_pair_t": 2100.8,
    "brass_rho_kgm3": 8500.0,
    "brass_e_gpa": 97.0,
    "brass_sy_mpa": 200.0,
    "brass_bays_locked": 32,
    "brass_truss_diam_m": 2.0,
    "brass_nodes_t": 4.1,
    "weld_knockdown": 0.85,
    "register_weld_margin": 1.39,
    "worst_gaps_m": (0.499, 1.025, 0.429),
    "gap_floor_m": 0.4,
    "wobbler": "A56_360_swashplate_spherical_pivot",
}
def canonical(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
def sha256_json(v):
    return hashlib.sha256(canonical(v)).hexdigest()
def chain_entries(rows):
    prev = "0" * 64
    out = []
    for i, row in enumerate(rows):
        e = {"seq": i, "prev_hash": prev}
        e.update(row)
        e["entry_hash"] = sha256_json(e)
        prev = e["entry_hash"]
        out.append(e)
    return out, prev
def _fin(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError("finite_required")
    return float(x)
def _pos(x):
    v = _fin(x)
    if v <= 0.0:
        raise ValueError("positive_required")
    return v
def _nonneg(x):
    v = _fin(x)
    if v < 0.0:
        raise ValueError("nonnegative_required")
    return v
def rotating_field_amplitude(bm):
    return 1.5 * _fin(bm)
def synchronous_rpm(freq_hz, poles):
    f = _nonneg(freq_hz)
    if isinstance(poles, bool) or not isinstance(poles, int) or poles <= 0 or poles % 2:
        raise ValueError("even_poles_required")
    return 120.0 * f / poles
def frequency_for_rpm(rpm, poles):
    r = _nonneg(rpm)
    if isinstance(poles, bool) or not isinstance(poles, int) or poles <= 0 or poles % 2:
        raise ValueError("even_poles_required")
    return r * poles / 120.0
def angular_speed(rpm):
    return 2.0 * PI * _fin(rpm) / 60.0
def slip(ns_rpm, nr_rpm):
    ns = _fin(ns_rpm)
    nr = _fin(nr_rpm)
    if ns == 0.0:
        raise ValueError("nonzero_sync_rpm")
    return (ns - nr) / ns
def rotor_frequency_hz(freq_hz, s):
    return s * freq_hz
def power_from_torque(torque_nm, rpm):
    return torque_nm * angular_speed(rpm)
def torque_from_power(power_w, rpm):
    w = angular_speed(rpm)
    if w == 0.0:
        raise ValueError("nonzero_rpm")
    return _fin(power_w) / w
def airgap_power_split(pg_w, s):
    return ((1.0 - s) * pg_w, s * pg_w)
def resonant_frequency_hz(inductance_h, capacitance_f):
    d = 2.0 * PI * math.sqrt(_pos(inductance_h)) * math.sqrt(_pos(capacitance_f))
    if d == 0.0 or not math.isfinite(1.0 / d):
        raise ValueError("resonant_overflow")
    return 1.0 / d
def quality_factor(f0_hz, bw_hz):
    return _pos(f0_hz) / _pos(bw_hz)
def casimir_density(d_m):
    d = _pos(d_m)
    return -(PI ** 2) * HBAR * C_LIGHT / (720.0 * d ** 4)
def casimir_pressure(d_m):
    return 3.0 * casimir_density(d_m)
def casimir_orders_short(d_m, need_jm3=BASELINE["bubble_need_jm3"]):
    return math.log10(_pos(need_jm3) / abs(casimir_density(d_m)))
def solve_crystal_mode(cone_deg=BASELINE["cone_modeled_deg"]):
    fallback = cone_deg < BASELINE["cone_trigger_deg"]
    count = BASELINE["crystals_fallback"] if fallback else BASELINE["crystals_baseline"]
    per_ring = count // 2
    spacing_deg = 360.0 / per_ring
    overlap_deg = cone_deg - spacing_deg
    crystals_gw = round(count * BASELINE["per_crystal_gw_exact"], 3)
    total_gw = round(BASELINE["rings_gw"] + crystals_gw, 3)
    bays_per_station = BASELINE["brass_bays_locked"] / per_ring
    return {
        "mode": "FALLBACK_20" if fallback else "BASELINE_16",
        "cone_deg": cone_deg,
        "crystals_total": count,
        "crystals_per_ring": per_ring,
        "spacing_deg": spacing_deg,
        "overlap_deg": round(overlap_deg, 2),
        "rings_gw": BASELINE["rings_gw"],
        "crystals_gw": crystals_gw,
        "total_gw": total_gw,
        "bays_per_station_32bay": bays_per_station,
        "bay_aligned": abs(bays_per_station - round(bays_per_station)) < 1e-9,
    }
def bus_and_thermal(total_gw):
    total_w = _nonneg(total_gw) * 1e9
    current_a = total_w / (BASELINE["bus_kv"] * 1e3)
    waste_w = total_w * BASELINE["waste_heat_frac"]
    rad_m2 = waste_w / (BASELINE["radiator_eps"] * SIGMA_SB * BASELINE["radiator_temp_k"] ** 4)
    thrust_n_per_gw = 2e9 / (BASELINE["exhaust_v_over_c"] * C_LIGHT)
    return {
        "bus_kv": BASELINE["bus_kv"],
        "current_ka": round(current_a / 1e3, 2),
        "waste_mw": round(waste_w / 1e6, 2),
        "radiator_m2": round(rad_m2, 1),
        "radiator_pass": rad_m2 < BASELINE["radiator_limit_m2"],
        "thrust_n_per_gw": round(thrust_n_per_gw, 1),
    }
def tube_props(d_m, t_m):
    d_m = _pos(d_m)
    t_m = _pos(t_m)
    if 2.0 * t_m >= d_m:
        raise ValueError("wall_exceeds_radius")
    di = d_m - 2.0 * t_m
    area = PI * (d_m ** 2 - di ** 2) / 4.0
    inertia = PI * (d_m ** 4 - di ** 4) / 64.0
    r_gyr = math.sqrt(inertia / area)
    return area, r_gyr, d_m / t_m
def johnson_euler_pcr(length_m, d_m, t_m, k=1.0, e_pa=97e9, sy_pa=200e6):
    area, r_gyr, d_over_t = tube_props(d_m, t_m)
    slender = k * length_m / r_gyr
    crit_slender = math.sqrt(2.0 * PI ** 2 * e_pa / sy_pa)
    if slender <= crit_slender:
        scr = sy_pa * (1.0 - sy_pa * slender ** 2 / (4.0 * PI ** 2 * e_pa))
    else:
        scr = PI ** 2 * e_pa / slender ** 2
    return scr * area, slender, scr, d_over_t
def brass_strut_check(bays=32, k=1.0):
    if isinstance(bays, bool) or not isinstance(bays, int) or bays <= 0:
        raise ValueError("positive_int_bays")
    k = _pos(k)
    circ = PI * BASELINE["brass_spine_m"]
    bay_pitch = circ / bays
    chord = 2.0 * BASELINE["brass_truss_diam_m"] / 2.0 * math.sin(PI / 8.0)
    diag_len = math.sqrt(bay_pitch ** 2 + chord ** 2)
    f_hub = BASELINE["ring_mass_pair_t"] * 1e3 * G0 / 2.0
    f_long_des = 1.5 * (f_hub / 8.0)
    f_diag_des = 0.25 * f_long_des
    pcr_long, klr_long, _, dt_long = johnson_euler_pcr(bay_pitch, 0.320, 0.021, k=k)
    pcr_diag, klr_diag, _, dt_diag = johnson_euler_pcr(diag_len, 0.180, 0.009, k=k)
    m_long = pcr_long / f_long_des
    m_diag = pcr_diag / f_diag_des
    a_long, _, _ = tube_props(0.320, 0.021)
    a_diag, _, _ = tube_props(0.180, 0.009)
    mass_long_t = 8 * circ * a_long * BASELINE["brass_rho_kgm3"] / 1e3
    mass_diag_t = 8 * bays * diag_len * a_diag * BASELINE["brass_rho_kgm3"] / 1e3
    return {
        "bays": bays,
        "k": k,
        "bay_pitch_m": round(bay_pitch, 3),
        "diag_len_m": round(diag_len, 3),
        "hub_mn": round(f_hub / 1e6, 2),
        "long_margin": round(m_long, 2),
        "long_weld_margin": round(m_long * BASELINE["weld_knockdown"], 2),
        "long_klr": round(klr_long, 1),
        "long_dt": round(dt_long, 1),
        "diag_margin": round(m_diag, 2),
        "diag_weld_margin": round(m_diag * BASELINE["weld_knockdown"], 2),
        "diag_klr": round(klr_diag, 1),
        "diag_dt": round(dt_diag, 1),
        "mass_total_t": round(mass_long_t + mass_diag_t + BASELINE["brass_nodes_t"], 1),
        "pass": m_long > 1.2 and m_diag > 1.2,
    }
def bay_alignment_solver(crystals_per_ring, candidates=(32, 36, 40, 48)):
    results = []
    for bays in candidates:
        bps = bays / crystals_per_ring
        aligned = abs(bps - round(bps)) < 1e-9
        strut = brass_strut_check(bays, 1.0)
        results.append({
            "bays": bays,
            "bays_per_station": round(bps, 3),
            "aligned": aligned,
            "drift_bays": round(bps - math.floor(bps), 3),
            "mass_total_t": strut["mass_total_t"],
            "diag_margin": strut["diag_margin"],
            "long_margin": strut["long_margin"],
            "strut_pass": strut["pass"],
        })
    return results
def weld_margin_reconciliation():
    b_k1 = brass_strut_check(32, 1.0)
    b_k12 = brass_strut_check(32, 1.2)
    reg = BASELINE["register_weld_margin"]
    implied_kd_diag_k1 = round(reg / b_k1["diag_margin"], 3)
    implied_kd_diag_k12 = round(reg / b_k12["diag_margin"], 3)
    return {
        "knockdown_baseline": BASELINE["weld_knockdown"],
        "k1_long_weld": b_k1["long_weld_margin"],
        "k1_diag_weld": b_k1["diag_weld_margin"],
        "k12_long_weld": b_k12["long_weld_margin"],
        "k12_diag_weld": b_k12["diag_weld_margin"],
        "register_weld_entry": reg,
        "implied_knockdown_k1_diag": implied_kd_diag_k1,
        "implied_knockdown_k12_diag": implied_kd_diag_k12,
        "reconciled": b_k1["diag_weld_margin"] >= reg and b_k12["diag_weld_margin"] >= reg - 0.02,
        "governing_conservative": reg if reg < b_k12["diag_weld_margin"] else b_k12["diag_weld_margin"],
    }
def tf002_sensor_model(f0_hz=BASELINE["tf002_hz"], q=BASELINE["tf002_q"], drive_v=1.0):
    bw_hz = f0_hz / q
    gain_db = 20.0 * math.log10(q)
    return {
        "role": BASELINE["tf002_role"],
        "f0_hz": f0_hz,
        "q": q,
        "bw_hz": round(bw_hz, 3),
        "gain_db": round(gain_db, 2),
        "v_peak": round(q * drive_v, 3),
        "power_created_w": 0.0,
        "negative_energy_role": False,
    }
def crystal_sweep_schedule(cone_deg=BASELINE["cone_modeled_deg"], rpm=BASELINE["ring_rpm"], steps=360):
    cm = solve_crystal_mode(cone_deg)
    per_ring = cm["crystals_per_ring"]
    half = cone_deg / 2.0
    centers = [i * 360.0 / per_ring for i in range(per_ring)]
    covered = 0
    for deg in (s * (360.0 / steps) for s in range(steps)):
        if any(min(abs(deg - c), 360.0 - abs(deg - c)) <= half for c in centers):
            covered += 1
    period_s = 60.0 / rpm
    pass_interval_s = period_s / per_ring
    return {
        "mode": cm["mode"],
        "per_ring": per_ring,
        "static_ring_coverage_frac": round(covered / steps, 4),
        "full_sweep_period_s": round(period_s, 2),
        "crystal_pass_interval_s": round(pass_interval_s, 2),
        "contiguous": covered == steps,
    }
class SafetyGuard:
    def __init__(self):
        self.state = "GUARD"
        self.auto_restart = False
        self.negative_source = BASELINE["negative_source"]
        self.manufacturing_gate = BASELINE["manufacturing_gate"]
        self.log = []
    def phase_gate(self, phase_ok, cone_deg):
        if self.state in ("SCRAM", "ALL_STOP"):
            self.log.append("BLOCKED_" + self.state)
            return False
        if not phase_ok:
            self.state = "SCRAM"
            self.log.append("SCRAM_PHASE_LOSS")
            return False
        cm = solve_crystal_mode(cone_deg)
        self.log.append("PHASE_OK_" + cm["mode"])
        return True
    def all_stop(self):
        self.state = "ALL_STOP"
        self.log.append("ALL_STOP_LATCHED")
    def request_fabrication(self):
        if self.manufacturing_gate != "OPEN":
            self.log.append("BLOCKED_MANUFACTURING_CLOSED")
            return False
        return True
    def request_bubble_ready(self):
        if self.negative_source != "CLOSED":
            self.log.append("BLOCKED_HOLD_SOURCE_OPEN")
            return False
        return True
def clearance_check():
    worst = min(BASELINE["worst_gaps_m"])
    return {
        "gaps_m": BASELINE["worst_gaps_m"],
        "min_gap_m": worst,
        "floor_m": BASELINE["gap_floor_m"],
        "pass": worst > BASELINE["gap_floor_m"],
    }
def build_rollup_and_audit(cone_deg=BASELINE["cone_modeled_deg"]):
    cm = solve_crystal_mode(cone_deg)
    bt = bus_and_thermal(cm["total_gw"])
    events, head = chain_entries([
        {"action": "set_governance", "value": {"status": BASELINE["status"], "manufacturing_gate": BASELINE["manufacturing_gate"]}},
        {"action": "set_rings_gw", "value": cm["rings_gw"]},
        {"action": "set_crystals", "value": {"mode": cm["mode"], "cone_deg": cone_deg, "crystals_total": cm["crystals_total"], "crystals_per_ring": cm["crystals_per_ring"], "crystals_gw": cm["crystals_gw"]}},
        {"action": "set_baselines", "value": {"bus_kv": bt["bus_kv"], "tf002_role": BASELINE["tf002_role"], "radiator_m2": bt["radiator_m2"], "exhaust_v_over_c": BASELINE["exhaust_v_over_c"], "bubble_target_m": BASELINE["bubble_target_m"], "bubble_ref_m": BASELINE["bubble_ref_m"]}},
        {"action": "set_negative_source", "value": {"state": BASELINE["negative_source"], "gap_orders_30nm": BASELINE["gap_orders_30nm"]}},
        {"action": "close_ledger", "value": cm["total_gw"]},
    ])
    prev = "0" * 64
    for i, ev in enumerate(events):
        assert ev["seq"] == i
        assert ev["prev_hash"] == prev
        body = {k: v for k, v in ev.items() if k != "entry_hash"}
        assert ev["entry_hash"] == sha256_json(body)
        prev = ev["entry_hash"]
    assert prev == head
    assert bt["radiator_pass"]
    return {"events": len(events), "head_hash": head, "crystal_mode": cm, "bus_thermal": bt}
def run_all_checks():
    assert math.isclose(synchronous_rpm(60, 2), 3600.0)
    assert math.isclose(synchronous_rpm(60, 4), 1800.0)
    assert math.isclose(synchronous_rpm(60, 6), 1200.0)
    assert math.isclose(frequency_for_rpm(0.5, 12), 0.05)
    assert math.isclose(angular_speed(0.5), 0.05235987755982988)
    assert math.isclose(slip(0.5263157894736842, 0.5), 0.05)
    assert math.isclose(rotor_frequency_hz(0.05263157894736842, 0.05), 0.002631578947368421)
    assert math.isclose(power_from_torque(6.03, 0.5), 0.3157300616857742)
    assert math.isclose(torque_from_power(0.3157300616857742, 0.5), 6.03)
    mech, loss = airgap_power_split(1000.0, 0.05)
    assert math.isclose(mech, 950.0) and math.isclose(loss, 50.0)
    assert math.isclose(rotating_field_amplitude(2.0), 3.0)
    assert math.isclose(resonant_frequency_hz(1e-6, 1e-6), 159154.94309189535)
    assert math.isclose(quality_factor(1000.0, 10.0), 100.0)
    assert math.isclose(BASELINE["gear_stages"][0] * BASELINE["gear_stages"][1] * BASELINE["gear_stages"][2], 3000.0)
    assert math.isclose(BASELINE["motor_rpm"] / 3000.0, BASELINE["ring_rpm"])
    assert math.isclose(casimir_density(100e-9), -4.334, abs_tol=0.01)
    assert math.isclose(casimir_density(30e-9), -535.03, abs_tol=0.1)
    assert math.isclose(casimir_orders_short(100e-9), 39.6, abs_tol=0.05)
    assert math.isclose(casimir_orders_short(30e-9), 37.51, abs_tol=0.05)
    base_audit = build_rollup_and_audit(47.11)
    fb_audit = build_rollup_and_audit(42.5)
    assert base_audit["crystal_mode"]["crystals_total"] == 16
    assert base_audit["crystal_mode"]["total_gw"] == 50.167
    assert base_audit["crystal_mode"]["bay_aligned"] is True
    assert fb_audit["crystal_mode"]["crystals_total"] == 20
    assert fb_audit["crystal_mode"]["total_gw"] == 54.033
    assert fb_audit["crystal_mode"]["bay_aligned"] is False
    b32 = brass_strut_check(32, 1.0)
    b32_k12 = brass_strut_check(32, 1.2)
    b16 = brass_strut_check(16, 1.0)
    assert b32["pass"] is True
    assert b32_k12["pass"] is True
    assert b16["pass"] is False
    align_16 = bay_alignment_solver(8)
    align_20 = bay_alignment_solver(10)
    assert any(r["bays"] == 32 and r["aligned"] and r["strut_pass"] for r in align_16)
    assert any(r["bays"] == 40 and r["aligned"] and r["strut_pass"] for r in align_20)
    weld = weld_margin_reconciliation()
    assert weld["reconciled"] is True
    tf = tf002_sensor_model()
    assert tf["bw_hz"] == 4.4 and tf["gain_db"] == 40.0 and tf["power_created_w"] == 0.0
    sw16 = crystal_sweep_schedule(47.11)
    sw20 = crystal_sweep_schedule(42.5)
    assert sw16["contiguous"] is True and sw16["crystal_pass_interval_s"] == 15.0
    assert sw20["contiguous"] is True and sw20["crystal_pass_interval_s"] == 12.0
    guard = SafetyGuard()
    assert guard.request_fabrication() is False
    assert guard.request_bubble_ready() is False
    assert guard.phase_gate(True, 47.11) is True
    assert guard.phase_gate(False, 47.11) is False
    assert guard.state == "SCRAM"
    assert guard.phase_gate(True, 47.11) is False
    guard.all_stop()
    assert guard.state == "ALL_STOP" and guard.auto_restart is False
    clr = clearance_check()
    assert clr["pass"] is True
    summary = {
        "status": "ALL_CHECKS_PASS",
        "governance": BASELINE["status"],
        "manufacturing_gate": BASELINE["manufacturing_gate"],
        "negative_source": BASELINE["negative_source"],
        "casimir_100nm_jm3": round(casimir_density(100e-9), 3),
        "casimir_30nm_jm3": round(casimir_density(30e-9), 2),
        "gap_orders_30nm": round(casimir_orders_short(30e-9), 2),
        "baseline_16": base_audit["crystal_mode"],
        "fallback_20": fb_audit["crystal_mode"],
        "bus_thermal_16": base_audit["bus_thermal"],
        "brass_32_k1": b32,
        "brass_32_k12": b32_k12,
        "brass_16_fail": b16,
        "bay_alignment_20": align_20,
        "weld_reconciliation": weld,
        "tf002_sensor": tf,
        "sweep_16": sw16,
        "sweep_20": sw20,
        "guard_log": guard.log,
        "clearance": clr,
        "rollup_head_16": base_audit["head_hash"],
        "rollup_head_20": fb_audit["head_hash"],
    }
    sys.stdout.write(json.dumps(summary, indent=2) + "\n")
    return 0
def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--cone", type=float, default=None)
    parser.add_argument("--bays", type=int, default=32)
    parser.add_argument("--k", type=float, default=1.0)
    parser.add_argument("--d-nm", type=float, default=30.0)
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args(argv)
    if args.cone is None and not args.audit_only and args.bays == 32 and args.k == 1.0 and args.d_nm == 30.0:
        return run_all_checks()
    cone = BASELINE["cone_modeled_deg"] if args.cone is None else args.cone
    try:
        d_m = _pos(args.d_nm) * 1e-9
        _pos(args.k)
        if args.bays <= 0:
            raise ValueError("positive_bays")
        _pos(cone)
    except ValueError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2
    audit = build_rollup_and_audit(cone)
    result = {
        "status": "CLI_EVAL_OK",
        "governance": BASELINE["status"],
        "manufacturing_gate": BASELINE["manufacturing_gate"],
        "negative_source": BASELINE["negative_source"],
        "d_nm": args.d_nm,
        "casimir_jm3": round(casimir_density(d_m), 3),
        "casimir_pa": round(casimir_pressure(d_m), 3),
        "orders_short": round(casimir_orders_short(d_m), 2),
        "crystal_mode": audit["crystal_mode"],
        "bus_thermal": audit["bus_thermal"],
        "brass_strut": brass_strut_check(args.bays, args.k),
        "sweep": crystal_sweep_schedule(cone),
        "clearance": clearance_check(),
        "rollup_head": audit["head_hash"],
    }
    sys.stdout.write(json.dumps(result, indent=2) + "\n")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())