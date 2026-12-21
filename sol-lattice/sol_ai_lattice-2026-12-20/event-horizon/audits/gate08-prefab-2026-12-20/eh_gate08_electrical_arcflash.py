import json
import math
import sys

CREDIT = "Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok."

P_RULED_W = 54.03375e9
P_BASE_W = 50.167e9
KV_RULED = 10.0
KV_LEGACY = 100.0
N_SEGMENTS = 20
T_CLEAR_S = 0.001
J_RECORD = 1.97
RHO_CU_20C = 1.724e-8
ALPHA_CU = 0.00393
STORED_MJ = (246.24, 311.86)
BUS_L_UH = (16.87, 21.36)
DUMP_R_OHM = 1.851e-3
IEEE1584_MAX_KA = 106.0
IEEE1584_MAX_KV = 15.0
SECOND_DEGREE_BURN_J_CM2 = 5.0
PPE_MAX_CAL_CM2 = 40.0
WORKING_DISTANCES_MM = (610.0, 910.0, 1000.0)


def bus_current_a(p_w, kv):
    if p_w <= 0 or kv <= 0:
        raise ValueError("power and voltage must be positive")
    return p_w / (kv * 1e3)


def conductor_area_m2(i_a, j=J_RECORD):
    return i_a / (j * 1e6)


def resistance_ohm(length_m, area_m2, temp_c=20.0):
    rho = RHO_CU_20C * (1.0 + ALPHA_CU * (temp_c - 20.0))
    return rho * length_m / area_m2


def i2r_w(i_a, r_ohm):
    return i_a * i_a * r_ohm


def ralph_lee_j_cm2(kv, i_ka, t_s, d_mm):
    return 2.142e6 * kv * i_ka * t_s / (d_mm * d_mm)


def spherical_j_cm2(energy_j, d_m):
    return energy_j / (4.0 * math.pi * d_m * d_m) / 1e4


def stored_energy_j(i_a, l_h):
    return 0.5 * l_h * i_a * i_a


def fault_case(kv, t_clear_s=T_CLEAR_S, segments=1, full_feed=False):
    i_total = bus_current_a(P_RULED_W, kv)
    i_seg = i_total if full_feed else i_total / segments
    p_seg = P_RULED_W if full_feed else P_RULED_W / segments
    a_main = conductor_area_m2(i_total)
    stored = tuple(stored_energy_j(i_total, l * 1e-6) for l in BUS_L_UH)
    feed_j = p_seg * t_clear_s
    stored_seg = tuple(s / segments for s in stored)
    event = tuple(s + feed_j for s in stored_seg)
    out = {
        "bus_kv": kv,
        "segments_in_fault": segments,
        "feed_model": "full_bus_feed_into_segment_record_model" if full_feed else "segment_own_feed_only",
        "bus_current_ka": round(i_total / 1e3, 3),
        "faulted_circuit_current_ka": round(i_seg / 1e3, 3),
        "faulted_circuit_power_gw": round(p_seg / 1e9, 6),
        "main_conductor_area_m2_at_1p97": round(a_main, 4),
        "clearing_time_ms": t_clear_s * 1e3,
        "feed_energy_mj": round(feed_j / 1e6, 3),
        "stored_energy_share_mj": [round(s / 1e6, 3) for s in stored_seg],
        "fault_event_energy_mj": [round(e / 1e6, 3) for e in event],
        "whole_bus_stored_energy_mj_computed": [round(s / 1e6, 3) for s in stored],
    }
    rl = {}
    sph = {}
    for d in WORKING_DISTANCES_MM:
        rl[str(int(d))] = round(ralph_lee_j_cm2(kv, i_seg / 1e3, t_clear_s, d), 1)
        sph[str(int(d))] = [round(spherical_j_cm2(e, d / 1e3), 1) for e in event]
    out["ralph_lee_open_air_j_cm2_by_distance_mm"] = rl
    out["spherical_spread_of_event_energy_j_cm2_by_distance_mm"] = sph
    out["ralph_lee_cal_cm2_at_610mm"] = round(rl["610"] / 4.184, 1)
    d_burn_mm = math.sqrt(2.142e6 * kv * (i_seg / 1e3) * t_clear_s / SECOND_DEGREE_BURN_J_CM2)
    out["ralph_lee_second_degree_burn_distance_m"] = round(d_burn_mm / 1e3, 2)
    ok_i = (i_seg / 1e3) <= IEEE1584_MAX_KA
    ok_v = kv <= IEEE1584_MAX_KV
    out["ieee_1584_applicable"] = ok_i and ok_v
    why = []
    if not ok_i:
        why.append("faulted-circuit current %.1f kA exceeds the %.0f kA limit" % (i_seg / 1e3, IEEE1584_MAX_KA))
    if not ok_v:
        why.append("%.0f kV exceeds the %.0f kV limit" % (kv, IEEE1584_MAX_KV))
    out["ieee_1584_note"] = ("IEEE 1584 empirical model not applied: " + "; ".join(why) + ". ") if why else "Within IEEE 1584 voltage/current envelope, but IEEE 1584 is an AC open-air equipment model and is not applied to this DC bus. "
    out["ieee_1584_note"] += "Ralph Lee theoretical (NFPA 70E Annex D.4.4) used as open-air analytical bound."
    return out


def conductor_losses(kv):
    i = bus_current_a(P_RULED_W, kv)
    a = conductor_area_m2(i)
    res = {}
    for length in (100.0, 200.0, 300.0):
        loop = 2.0 * length
        r20 = resistance_ohm(loop, a, 20.0)
        r90 = resistance_ohm(loop, a, 90.0)
        res[str(int(length))] = {
            "loop_length_m": loop,
            "r_20c_uohm": round(r20 * 1e6, 3),
            "loss_20c_mw": round(i2r_w(i, r20) / 1e6, 3),
            "loss_90c_mw": round(i2r_w(i, r90) / 1e6, 3),
            "loss_90c_fraction_of_ledger": round(i2r_w(i, r90) / P_RULED_W, 8),
        }
    return {"bus_kv": kv, "current_ka": round(i / 1e3, 3), "conductor_area_m2": round(a, 4), "by_one_way_route_m": res}


def clearing_sweep(kv=KV_RULED):
    rows = []
    for t_ms in (0.5, 1.0, 5.0, 10.0, 100.0):
        t = t_ms / 1e3
        feed = P_RULED_W * t
        tot = tuple(s * 1e6 + feed for s in STORED_MJ)
        rows.append({"clearing_ms": t_ms, "whole_bus_feed_mj": round(feed / 1e6, 3), "whole_bus_fault_energy_mj": [round(x / 1e6, 2) for x in tot]})
    return rows


def required_architecture():
    return [
        "Ruled 10 kV bus, N = 20 sealed segments (one per crystal feed), sealed segmented arc containment venting outward (facet+bus rulings 4 and 6).",
        "Ruled 1 ms clearing target: needs solid-state / hybrid DC breakers or fast-acting fuses plus pyro-disconnects rated for ~96.7 kA per crystal feeder and ~3,470 kA on the copper Z feed at 10 kV; no catalog device is claimed qualified.",
        "Ruled resistive dump R = 1.851 mOhm, tau = L/R = 9.11-11.54 ms, peak dump power 54.03 GW.",
        "Per-segment fault-current limiting (series reactors or solid-state limiters) to keep each segment's prospective fault inside its breaker rating; ratings are vendor items.",
        "Segment isolation so a fault in one segment cannot draw the stored energy of the other 19 segments.",
        "Arc behaviour in vacuum/space differs from open-air arcs; arc behaviour in vacuum/space is untested for this bus and needs a physical arc test.",
    ]


def build_report():
    ruled_seg = fault_case(KV_RULED, segments=N_SEGMENTS, full_feed=True)
    ruled_seg_iso = fault_case(KV_RULED, segments=N_SEGMENTS, full_feed=False)
    ruled_whole = fault_case(KV_RULED, segments=1)
    legacy_whole = fault_case(KV_LEGACY, segments=1)
    legacy_seg = fault_case(KV_LEGACY, segments=N_SEGMENTS, full_feed=True)
    tau_ms = [BUS_L_UH[0] * 1e-6 / DUMP_R_OHM * 1e3, BUS_L_UH[1] * 1e-6 / DUMP_R_OHM * 1e3]
    return {
        "credit": CREDIT,
        "status": "analytical_paper_study_no_physical_arc_flash_test",
        "physical_arc_flash_test": "NOT_RUN_REQUIRES_LAB",
        "ledger_gw": P_RULED_W / 1e9,
        "ruled_10kv": {
            "per_segment_n20_record_model": ruled_seg,
            "per_segment_n20_isolated_feed": ruled_seg_iso,
            "crystal_feeder_current_ka": round(19.33375e9 / (KV_RULED * 1e3) / 20 / 1e3, 3),
            "copper_z_feed_current_ka": round(34.7e9 / (KV_RULED * 1e3) / 1e3, 3),
            "whole_bus": ruled_whole,
            "conductor_losses": conductor_losses(KV_RULED),
        },
        "legacy_100kv": {
            "per_segment_n20_record_model": legacy_seg,
            "whole_bus": legacy_whole,
            "conductor_losses": conductor_losses(KV_LEGACY),
            "note": "Legacy 100 kV shown for comparison only; Brian ruled 10 kV.",
        },
        "comparison_10kv_vs_100kv": {
            "current_ratio": 10.0,
            "conductor_area_ratio_same_J": 10.0,
            "i2r_ratio_same_length_same_J": 10.0,
            "stored_energy_note": "Record stored energy 246.24-311.86 MJ is a bus-energy figure; at fixed inductance it scales with I^2 (x100 at 10x current), at fixed stored energy L scales as 1/I^2.",
            "open_air_incident_energy_ratio_ralph_lee": 1.0,
            "open_air_note": "Ralph Lee E ~ V*I*t = P*t, so open-air incident energy depends on power and time, not on the voltage split.",
        },
        "clearing_time_sweep_whole_bus_10kv": clearing_sweep(),
        "dump_tau_ms_computed": [round(x, 3) for x in tau_ms],
        "dump_tau_ms_record": [9.11, 11.54],
        "required_protection_architecture": required_architecture(),
        "record_cross_checks": {
            "per_segment_fault_event_mj_record": [66.35, 69.63],
            "whole_bus_fault_energy_1ms_mj_record": [300.27, 365.89],
            "stored_mj_record": list(STORED_MJ),
        },
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(build_report(), indent=2) + "\n")
