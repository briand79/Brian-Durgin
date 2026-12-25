import json
import math
import sys

TAG = "COMPUTED_ESTIMATE_PENDING_VENDOR_QUOTE"
CREDIT = "Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok."

RHO_CU = 8960.0
RHO_COMPOSITE = 1600.0
RHO_SI3N4 = 3210.0
RHO_STEEL = 7850.0
RHO_BRASS = 8500.0
RHO_XLPE = 930.0
RHO_CC = 1700.0

GOLD_X_T = 1133.0
GOLD_Y_T = 967.8
GOLD_XY_T = GOLD_X_T + GOLD_Y_T
COPPER_Z_SOLID_T = 2105.8
COPPER_Z_SAVE_T = 864.9
BRASS_SOLID_T = 1080.8
SPINE_32_T = 162.1
SPINE_40_T = 162.6
RING_TOTAL_BASELINE_T = 3503.8
KNOWN_RECORD_RULED_T = 3504.3

D_COPPER_Z_M = 25.00
D_SPINE_M = 29.91
D_GOLD_Y_M = 36.61
D_GOLD_X_M = 42.86

P_RULED_GW = 54.03375
P_BASE_GW = 50.167
BUS_KV = 10.0
J_RECORD_A_PER_MM2 = 1.97
N_SEGMENTS = 20
N_CRYSTALS_RULED = 20
N_CRYSTALS_BASE = 16

FACET_AREA_M2 = 100.0
FACET_THK_M = 0.010
MOUNTS_PER_FACET = 8
MOUNT_KG = (5.0, 27.5, 50.0)

RAD_RADIATING_M2 = 51060.0
RAD_PANEL_M2 = RAD_RADIATING_M2 / 2.0
SIGMA = 5.670374419e-8
RAD_T_K = 1200.0
RAD_EPS = 0.90

SWASH_ACTUATORS = 12
SWASH_TILT_DEG_RULED = 15.0


def copper_z_retained_t(rho_former=RHO_COMPOSITE, copper_fraction=0.50):
    former_fraction = 1.0 - copper_fraction
    return COPPER_Z_SOLID_T * (copper_fraction + former_fraction * rho_former / RHO_CU)


def ring_z_cu():
    nom = copper_z_retained_t()
    low = copper_z_retained_t(rho_former=1400.0)
    high = copper_z_retained_t(rho_former=1800.0)
    clad_area = math.pi * D_COPPER_Z_M * math.pi * 1.0
    clad_nom_t = clad_area * 50e-6 * 10490.0 / 1000.0
    return {
        "id": "RING-Z-CU",
        "tag": "RECORD_DERIVED_FROM_LIGHTER_RULING_2026-12-16",
        "basis": "Lighter-machine ruling: copper Z on composite former. retained = 2105.8 t x (0.50 + 0.50 x rho_former/8960). Holes audit 2026-12-19: 1133.0 + 967.8 + 1240.9 + 162.1 = 3,503.8 t.",
        "formula": "m = 2105.8 * (f_cu + (1 - f_cu) * rho_former / rho_cu), f_cu = 0.50",
        "inputs": {"solid_copper_z_t": COPPER_Z_SOLID_T, "ruling_saving_t": COPPER_Z_SAVE_T, "copper_fraction": 0.50, "rho_former_kg_m3": [1400.0, 1600.0, 1800.0], "rho_cu_kg_m3": RHO_CU, "od_m": D_COPPER_Z_M},
        "low_t": round(low, 2),
        "nominal_t": round(nom, 2),
        "high_t": round(high, 2),
        "silver_clad_note": "Silver clad ~50 um over ~pi*25*pi*1.0 m2 adds ~%.2f t, inside the rounding of the record." % clad_nom_t,
        "vendor_certified": False,
    }


def crystal_si3n4(n=N_CRYSTALS_RULED):
    plate_each = FACET_AREA_M2 * FACET_THK_M * RHO_COMPOSITE / 1000.0
    plates = plate_each * n
    mounts = [MOUNTS_PER_FACET * n * kg / 1000.0 for kg in MOUNT_KG]
    side = math.sqrt(FACET_AREA_M2)
    perim = 4.0 * side
    seat_sec = (0.10, 0.15, 0.20)
    seats = [perim * s * s * RHO_COMPOSITE * n / 1000.0 for s in seat_sec]
    gaps_per_ring = n / 2.0
    balls = [gaps_per_ring * 2 * 2 * 4 * nb for nb in (4, 6, 8)]
    ball_d = (0.05, 0.10, 0.15)
    ball_mass = [cnt * (4.0 / 3.0) * math.pi * (d / 2.0) ** 3 * RHO_SI3N4 / 1000.0 for cnt, d in zip(balls, ball_d)]
    track_len = 2.0 * 2.0 * (math.pi * D_GOLD_X_M + math.pi * D_GOLD_Y_M)
    strip = ((0.05, 0.005), (0.08, 0.008), (0.10, 0.010))
    strips = [track_len * w * t * RHO_STEEL / 1000.0 for w, t in strip]
    low = plates + mounts[0] + seats[0] + ball_mass[0] + strips[0]
    nom = plates + mounts[1] + seats[1] + ball_mass[1] + strips[1]
    high = plates + mounts[2] + seats[2] + ball_mass[2] + strips[2]
    return {
        "id": "CRYSTAL-SI3N4",
        "tag": TAG,
        "qty": n,
        "components_t": {
            "facet_plates_ruled_carbon_composite_10mm": round(plates, 3),
            "facet_mounts_8_per_facet_5_27p5_50kg": [round(x, 3) for x in mounts],
            "crystal_seats_perimeter_frame": [round(x, 3) for x in seats],
            "si3n4_bearing_balls": [round(x, 3) for x in ball_mass],
            "hardened_track_strips": [round(x, 3) for x in strips],
        },
        "geometry": {
            "facet_side_m": side,
            "seat_perimeter_m": perim,
            "seat_section_m": list(seat_sec),
            "ball_counts": balls,
            "ball_diameter_m": list(ball_d),
            "track_strip_total_length_m": round(track_len, 2),
            "track_strip_section_m": [list(s) for s in strip],
        },
        "formula": "plates = n*100*0.010*1600; mounts = 8*n*m_mount; seats = n*4*10*s^2*1600; balls = (n/2)*2 ringsides*2 tracks*4 loc*n_b*4/3*pi*r^3*3210; strips = 4*pi*(42.86+36.61)*w*t*7850",
        "assumptions": "Facet plate mass and 8 mounts/facet are Brian-ruled (facet+bus rulings 3 and 7). Seat section, ball count/diameter and strip section are engineering assumptions, not record.",
        "low_t": round(low, 2),
        "nominal_t": round(nom, 2),
        "high_t": round(high, 2),
        "vendor_certified": False,
    }


def swash_a56():
    od, idd = 20.0, 6.0
    area = math.pi / 4.0 * (od ** 2 - idd ** 2)
    thk = (0.15, 0.25, 0.40)
    plate = [area * t * RHO_COMPOSITE / 1000.0 for t in thk]
    sph_d = (1.5, 2.0, 2.5)
    fill = 0.5
    pivot = [fill * (4.0 / 3.0) * math.pi * (d / 2.0) ** 3 * RHO_STEEL / 1000.0 for d in sph_d]
    act_kn = (500.0, 1000.0, 2000.0)
    kg_per_kn = (0.5, 1.0, 1.5)
    acts = [SWASH_ACTUATORS * f * k / 1000.0 for f, k in zip(act_kn, kg_per_kn)]
    drives = (15.0, 30.0, 60.0)
    low = plate[0] + pivot[0] + acts[0] + drives[0]
    nom = plate[1] + pivot[1] + acts[1] + drives[1]
    high = plate[2] + pivot[2] + acts[2] + drives[2]
    return {
        "id": "SWASH-A56",
        "tag": TAG,
        "components_t": {
            "swashplate_annular_composite": [round(x, 3) for x in plate],
            "spherical_centre_pivot_steel_half_filled": [round(x, 3) for x in pivot],
            "actuators_12": [round(x, 3) for x in acts],
            "wobbler_drive_trains_3000_to_1": list(drives),
        },
        "geometry": {"plate_od_m": od, "plate_id_m": idd, "plate_area_m2": round(area, 2), "plate_thickness_m": list(thk), "pivot_od_m": list(sph_d), "actuator_rating_kn": list(act_kn), "actuator_kg_per_kn": list(kg_per_kn), "tilt_deg": SWASH_TILT_DEG_RULED},
        "formula": "plate = pi/4*(OD^2-ID^2)*t*1600; pivot = 0.5*4/3*pi*r^3*7850; actuators = 12*F_kN*kg_per_kN; drives = allowance",
        "assumptions": "Swashplate dimensions, pivot size, actuator rating and drive mass are NOT in the record; all are stated engineering assumptions sized to a ~3,500 t tilting machine. Vendor design required.",
        "low_t": round(low, 2),
        "nominal_t": round(nom, 2),
        "high_t": round(high, 2),
        "vendor_certified": False,
    }


def conductor_area_m2(current_a, j_a_mm2=J_RECORD_A_PER_MM2):
    return current_a / (j_a_mm2 * 1e6)


def bus_currents(p_gw=P_RULED_GW, kv=BUS_KV, n_cry=N_CRYSTALS_RULED):
    i_total = p_gw * 1e9 / (kv * 1e3)
    i_crystal_total = 19.33375e9 / (kv * 1e3) if n_cry == 20 else 15.467e9 / (kv * 1e3)
    i_copper_z = 34.7e9 / (kv * 1e3)
    return {"i_total_a": i_total, "i_per_crystal_a": i_crystal_total / n_cry, "i_crystals_total_a": i_crystal_total, "i_copper_z_a": i_copper_z}


def bus_10kv():
    c = bus_currents()
    a_main = conductor_area_m2(c["i_total_a"])
    a_feed = conductor_area_m2(c["i_per_crystal_a"])
    a_cz = conductor_area_m2(c["i_copper_z_a"])
    kgm_main = a_main * RHO_CU
    kgm_feed = a_feed * RHO_CU
    kgm_cz = a_cz * RHO_CU
    l_main = (150.0, 200.0, 300.0)
    l_feed = (10.0, 15.0, 25.0)
    l_cz = (20.0, 30.0, 50.0)
    poles = 2
    cond = [poles * (lm * kgm_main + N_SEGMENTS * lf * kgm_feed + lc * kgm_cz) / 1000.0 for lm, lf, lc in zip(l_main, l_feed, l_cz)]
    ins_t = (0.025, 0.040, 0.060)
    def ins_vol(a, t):
        r = math.sqrt(a / math.pi)
        return math.pi * ((r + t) ** 2 - r ** 2)
    ins = [poles * (lm * ins_vol(a_main, t) + N_SEGMENTS * lf * ins_vol(a_feed, t) + lc * ins_vol(a_cz, t)) * RHO_XLPE / 1000.0 for lm, lf, lc, t in zip(l_main, l_feed, l_cz, ins_t)]
    seg_sw = (3.0, 6.0, 12.0)
    sw = [N_SEGMENTS * s for s in seg_sw]
    cells = (20.0, 40.0, 80.0)
    dump = (5.0, 10.0, 20.0)
    low = cond[0] + ins[0] + sw[0] + cells[0] + dump[0]
    nom = cond[1] + ins[1] + sw[1] + cells[1] + dump[1]
    high = cond[2] + ins[2] + sw[2] + cells[2] + dump[2]
    rec_kgm_50 = conductor_area_m2(P_BASE_GW * 1e9 / 10e3) * RHO_CU
    return {
        "id": "BUS-10KV",
        "legacy_label": "BUS-100KV",
        "label_note": "Historical BOM label BUS-100KV kept as legacy reference only; Brian ruled the bus at 10 kV on 2026-12-19. All sizing here is at 10 kV.",
        "tag": TAG,
        "currents_ka": {k: round(v / 1e3, 3) for k, v in c.items()},
        "conductor_area_m2": {"main": round(a_main, 4), "per_crystal_feeder": round(a_feed, 5), "copper_z_feed": round(a_cz, 4)},
        "conductor_kg_per_m": {"main": round(kgm_main, 1), "per_crystal_feeder": round(kgm_feed, 1), "copper_z_feed": round(kgm_cz, 1)},
        "record_cross_check_main_kg_per_m_at_50p167GW": round(rec_kgm_50, 1),
        "record_main_kg_per_m": 22820.0,
        "components_t": {
            "copper_conductors_two_pole": [round(x, 2) for x in cond],
            "xlpe_insulation": [round(x, 2) for x in ins],
            "segment_switchgear_20": sw,
            "sealed_containment_cells_20": list(cells),
            "dump_resistor_and_limiters": list(dump),
        },
        "geometry": {"main_route_m": list(l_main), "feeder_route_m_each": list(l_feed), "copper_z_feed_route_m": list(l_cz), "insulation_thickness_m": list(ins_t), "poles": poles},
        "formula": "A = I/(J*1e6), J = 1.97 A/mm2 record; m = 2 poles * (L_main*A_main + 20*L_feed*A_feed + L_cz*A_cz) * 8960; insulation annulus pi*((r+t)^2-r^2)",
        "assumptions": "Route lengths, insulation thickness, switchgear, cell and dump masses are assumptions; current density is the record value.",
        "low_t": round(low, 2),
        "nominal_t": round(nom, 2),
        "high_t": round(high, 2),
        "vendor_certified": False,
    }


def radiator_flux_w_m2(t_k=RAD_T_K, eps=RAD_EPS):
    return eps * SIGMA * t_k ** 4


def rad_1200k():
    q_w = 0.10 * P_RULED_GW * 1e9
    radiating = q_w / radiator_flux_w_m2()
    panel = radiating / 2.0
    areal = (3.0, 6.0, 10.0)
    base = [panel * a / 1000.0 for a in areal]
    struct = (0.10, 0.20, 0.30)
    tot = [b * (1 + s) for b, s in zip(base, struct)]
    return {
        "id": "RAD-1200K",
        "tag": TAG,
        "waste_allowance_gw": round(q_w / 1e9, 6),
        "flux_w_m2": round(radiator_flux_w_m2(), 1),
        "radiating_area_m2_computed": round(radiating, 1),
        "radiating_area_m2_record": RAD_RADIATING_M2,
        "physical_panel_area_m2": round(panel, 1),
        "areal_density_kg_m2_panel": list(areal),
        "structure_manifold_deploy_fraction": list(struct),
        "components_t": {"panels_heatpipes_cc": [round(x, 2) for x in base]},
        "formula": "A_rad = 0.10*P/(eps*sigma*T^4); A_panel = A_rad/2 (R3 two-face ruling); m = A_panel*rho_A*(1+f_struct)",
        "assumptions": "Areal density is NOT ruled (waste ruling gives parametric 1-10 kg/m2). Values are carbon-carbon / refractory heat-pipe class assumptions.",
        "low_t": round(tot[0], 2),
        "nominal_t": round(tot[1], 2),
        "high_t": round(tot[2], 2),
        "vendor_certified": False,
    }


def tf002_sens(n_cry=N_CRYSTALS_RULED):
    per_station = 6
    structural = 40
    bus = N_SEGMENTS * 2
    swash = SWASH_ACTUATORS
    nodes = n_cry * per_station + structural + bus + swash
    redundancy = 2
    channels = nodes * redundancy
    node_kg = (0.5, 1.5, 4.0)
    harness_m = (5.0, 10.0, 20.0)
    harness_kg_m = 0.10
    daq = (0.5, 1.5, 4.0)
    node_t = [channels * k / 1000.0 for k in node_kg]
    harn_t = [channels * L * harness_kg_m / 1000.0 for L in harness_m]
    tot = [a + b + c for a, b, c in zip(node_t, harn_t, daq)]
    return {
        "id": "TF002-SENS",
        "tag": TAG,
        "role": "SENSORS_ONLY, actuation_permitted=false",
        "nodes": nodes,
        "redundant_channels": channels,
        "node_breakdown": {"per_crystal_station": per_station, "crystal_stations": n_cry, "structural_rings_spine_copper_z": structural, "bus_segments": bus, "swash_actuators": swash},
        "components_t": {"sensor_nodes": [round(x, 3) for x in node_t], "harness": [round(x, 3) for x in harn_t], "redundant_daq_cabinets": list(daq)},
        "formula": "channels = 2 * (6*n + 40 + 2*20 + 12); m = channels*(m_node + L*0.10 kg/m) + DAQ",
        "assumptions": "Sensor count, node mass, harness length are assumptions; no sensor suite design is of record.",
        "low_t": round(tot[0], 2),
        "nominal_t": round(tot[1], 2),
        "high_t": round(tot[2], 2),
        "vendor_certified": False,
    }


def rollup(mode):
    if mode == "ruled_20":
        n, spine, spine_id, p = 20, SPINE_40_T, "SPINE-BRASS-40", P_RULED_GW
    elif mode == "baseline_16":
        n, spine, spine_id, p = 16, SPINE_32_T, "SPINE-BRASS-32", P_BASE_GW
    else:
        raise ValueError("unknown mode")
    known = [
        {"id": "RING-XY-COMP", "mass_t": round(GOLD_XY_T, 2), "basis": "gold X 1133.0 + gold Y 967.8 (holes audit 2026-12-19)"},
        {"id": spine_id, "mass_t": spine, "basis": "002G BOM"},
    ]
    z = ring_z_cu()
    est = [z, crystal_si3n4(n)]
    sw = swash_a56()
    est.append(sw)
    if mode == "ruled_20":
        est += [bus_10kv(), rad_1200k(), tf002_sens(20)]
    else:
        b = bus_10kv()
        scale = P_BASE_GW / P_RULED_GW
        b = dict(b, low_t=round(b["low_t"] * scale, 2), nominal_t=round(b["nominal_t"] * scale, 2), high_t=round(b["high_t"] * scale, 2), note="scaled from ruled 20-crystal by power ratio %.5f; segment count held at 20" % scale)
        r = rad_1200k()
        rr = dict(r, low_t=round(r["low_t"] * scale, 2), nominal_t=round(r["nominal_t"] * scale, 2), high_t=round(r["high_t"] * scale, 2), note="scaled by power ratio (10%% of 50.167 GW)")
        est += [b, rr, tf002_sens(16)]
    known_sum = round(sum(k["mass_t"] for k in known), 2)
    out = {"mode": mode, "crystals": n, "total_gw": p, "known_items": known, "known_gold_plus_spine_t": known_sum, "estimates": est}
    for key in ("low_t", "nominal_t", "high_t"):
        six = sum(e[key] for e in est)
        out["six_estimates_" + key] = round(six, 2)
        out["engine_dry_" + key] = round(known_sum + six, 2)
    out["record_known_mass_t"] = KNOWN_RECORD_RULED_T if mode == "ruled_20" else RING_TOTAL_BASELINE_T
    out["known_plus_copper_z_nominal_t"] = round(known_sum + z["nominal_t"], 2)
    return out


def build_report():
    ruled = rollup("ruled_20")
    base = rollup("baseline_16")
    legacy = {"baseline_16_known_mass_t": 3665.9, "fallback_20_known_mass_t": 3666.4, "finding": "002G BOM lists RING-XY-COMP = 3503.8 t, which is the whole lighter ring total (golds 2100.8 + copper Z 1240.9 + brass 162.1), and adds the brass spine again, double counting 162.1 t (162.6 t fallback). Correct known golds+spine = 2262.9 t baseline / 2263.4 t ruled; with copper Z 1240.9 t the record totals 3503.8 / 3504.3 t are recovered."}
    return {
        "credit": CREDIT,
        "status": "paper_only_computed_estimates_no_vendor_certification",
        "manufacturing_gate": "CLOSED",
        "ready_to_fabricate": False,
        "orders_placed": 0,
        "ruled_20": ruled,
        "baseline_16": base,
        "legacy_002g_bom_finding": legacy,
        "excluded_beside_record": ["ship 151,696 t", "ship breeding blanket system 3,208.5 t (ship-side)", "shadow shield layers 2/3 (parametric)", "static cage (not a BOM line)"],
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(build_report(), indent=2) + "\n")
