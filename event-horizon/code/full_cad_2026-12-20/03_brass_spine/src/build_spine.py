import math, os, sys, json
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from spine_params import *
import spine_parts as SP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = cq.Vector

def export(solids, name):
    comp = cq.Compound.makeCompound(list(solids))
    wp = cq.Workplane("XY").newObject([comp])
    cq.exporters.export(wp, os.path.join(ROOT, "step", name + ".step"))
    cq.exporters.export(wp, os.path.join(ROOT, "stl", name + ".stl"),
                        tolerance=0.5, angularTolerance=0.3)
    bb = comp.BoundingBox()
    return {"name": name, "bbox_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
            "volume_m3": comp.Volume() / 1e9}

def mass(vol_m3, rho):
    return round(vol_m3 * rho, 1)

results = {"parts": [], "rollup": {}}

# ---------- unique parts ----------
s1, L_long = SP.s1_longeron()
r = export([s1], "S1_LONGERON_SEGMENT"); r["mass_kg"] = mass(r["volume_m3"], RHO_BRASS)
r["desc"] = f"Hollow longeron chord segment, OD{LONG_OD:.0f} x ID{LONG_ID:.1f} (area 19730 mm2 of record), chord {L_long:.1f} mm"
results["parts"].append(r)

s2, L_diag = SP.s2_diagonal()
r = export([s2], "S2_DIAGONAL"); r["mass_kg"] = mass(r["volume_m3"], RHO_BRASS)
r["desc"] = f"Diagonal tube Dia{DIAG_OD:.0f} of record x 8 wall (DEFAULT), L {L_diag:.1f}, a12 fillet beads both ends (record)"
results["parts"].append(r)

s2b, L_hoop = SP.s2b_face_strut()
r = export([s2b], "S2B_FACE_STRUT"); r["mass_kg"] = mass(r["volume_m3"], RHO_BRASS)
r["desc"] = f"Face strut (station hoop) Dia{HOOP_OD:.0f} x 8 wall (DEFAULT), L {L_hoop:.1f}, a8 beads (DEFAULT)"
results["parts"].append(r)

s3 = SP.s3_node_hub()
r = export([s3], "S3_NODE_HUB"); r["mass_kg"] = mass(r["volume_m3"], RHO_BRASS)
r["desc"] = "Node hub block: octagonal sleeve AF340 x 200 (DEFAULT), bore Dia284 over longeron, a12 beads both faces"
results["parts"].append(r)

b1 = SP.b1_solid()
r = export([b1], "S3B_B1_NODE_GUSSET_REF"); r["mass_kg"] = mass(r["volume_m3"], RHO_BRASS)
r["desc"] = "B1 node gusset bracket OF RECORD - imported unchanged from EVENT_HORIZON_CAD_SOLIDS_2026-12-20 (not remodelled)"
results["parts"].append(r)

s5, s5_bolts = SP.s5_splice()
r = export([s5] + s5_bolts, "S5_LONGERON_SPLICE"); r["mass_kg"] = mass(r["volume_m3"], RHO_BRASS)
r["desc"] = "Longeron splice: full-pen butt groove weld of record + 2 half-shell sleeves t16 (DEFAULT) + 8x M20 full washer/head/shank/washer/nut stacks"
results["parts"].append(r)
results["splice_bolt_count"] = len(s5_bolts) // 5

s7, s7_bolts = SP.s7_pole_hub_fitting()
r = export([s7] + s7_bolts, "S7_POLE_HUB_FITTING"); r["mass_kg"] = mass(r["volume_m3"], RHO_BRASS)
r["desc"] = "Pole hub end fitting (x2, at +/-Z poles): 1600x1600x50 base, boss, Dia900 flange PCD720 matching B3 of record, 8x M24 stacks, 4 gusset ribs"
results["parts"].append(r)

s8, s8_bolts = SP.s8_copper_interface()
r = export([s8] + s8_bolts, "S8_COPPER_INTERFACE"); r["mass_kg"] = mass(r["volume_m3"], RHO_BRASS)
r["desc"] = "Copper interface end fitting (x2, at +/-X stations): spine pad 700x700x50, radial link arm 300x300x430 across the 0.555 m nominal gap, contact pad, 4x M20 stacks (interface type DEFAULT)"
results["parts"].append(r)

P = {p["name"]: p for p in results["parts"]}

# ---------- bay generator ----------
def build_bay(k, with_hubs=True):
    solids = []
    sgn = SP.diag_sign(k)
    for j in range(8):
        solids.append(SP.tube_between(SP.node_point(k, j), SP.node_point(k + 1, j),
                                      LONG_OD / 2, LONG_ID / 2))
        p1 = SP.node_point(k, j); p2 = SP.node_point(k + 1, (j + sgn) % 8)
        d = V(*p2).sub(V(*p1)); dn = d.multiply(1 / d.Length)
        solids.append(SP.tube_between(p1, p2, DIAG_OD / 2, DIAG_ID / 2))
        solids.append(SP.bead_cone(p1, (dn.x, dn.y, dn.z), DIAG_OD / 2))
        solids.append(SP.bead_cone(p2, (-dn.x, -dn.y, -dn.z), DIAG_OD / 2))
        solids.append(SP.tube_between(SP.node_point(k, j), SP.node_point(k, (j + 1) % 8),
                                      HOOP_OD / 2, HOOP_ID / 2))
        if with_hubs:
            solids.append(node_hub_global(k, j))
    return solids

def node_hub_global(k, j):
    er, et, ey = SP.station_frame(k)
    c = V(*SP.node_point(k, j))
    pl = cq.Plane(origin=tuple(c - V(*et).multiply(HUB_LEN / 2)), xDir=er, normal=et)
    r = (HUB_AF / 2) / math.cos(math.radians(22.5))
    prism = (cq.Workplane(pl).polygon(8, 2 * r).extrude(HUB_LEN)
             .rotate(tuple(c), tuple(c + V(*et)), 22.5))
    bore = cq.Solid.makeCylinder(LONG_OD / 2 + 2, HUB_LEN + 40,
                                 c - V(*et).multiply(HUB_LEN / 2 + 20), V(*et))
    body = prism.val().cut(bore)
    b1s = [body,
           SP.bead_cone(tuple(c - V(*et).multiply(HUB_LEN / 2)),
                        tuple(-V(*et).x, -V(*et).y, -V(*et).z) if False else
                        (-et[0], -et[1], -et[2]), LONG_OD / 2),
           SP.bead_cone(tuple(c + V(*et).multiply(HUB_LEN / 2)), et, LONG_OD / 2)]
    out = b1s[0]
    for s in b1s[1:]:
        out = out.fuse(s)
    return out

def b1_global(k, j):
    er, et, ey = SP.station_frame(k)
    phi = math.radians(45.0 * j)
    a, b = math.cos(phi), math.sin(phi)
    o = V(er[0] * a, b, er[2] * a)  # outward dir of this node in cross-section plane
    c = V(*SP.node_point(k, j)) + o.multiply(215.0)
    pl = cq.Plane(origin=tuple(c), xDir=et, normal=tuple(o))
    return SP.b1_solid().located(cq.Location(pl))

# ---------- one-bay subassembly ----------
bay0 = build_bay(0)
for j in range(8):
    bay0.append(b1_global(0, j))
# splice at mid-bay on longeron j=0
pm = V(*SP.node_point(0, 0)).add(V(*SP.node_point(1, 0))).multiply(0.5)
seg = V(*SP.node_point(1, 0)).sub(V(*SP.node_point(0, 0)))
pl = cq.Plane(origin=tuple(pm), xDir=(0, 1, 0), normal=tuple(seg.multiply(1 / seg.Length)))
s5g = cq.Compound.makeCompound([s5] + s5_bolts).located(cq.Location(pl))
bay0.append(s5g)
r = export(bay0, "SUBASSY_ONE_BAY")
r["desc"] = "One complete bay (bay 0): 8 longerons, 8 diagonals + beads, 8 face struts, 8 node hubs, 8x B1 of record, 1x S5 splice"
results["parts"].append(r)

# ---------- full spine subassembly (structural, all 32 bays) ----------
full = []
for k in range(BAYS):
    full += build_bay(k)
for k in (8, 24):  # +/-Z pole stations: hub fittings, flange facing radially out (+Z world at k=8)
    er, et, ey = SP.station_frame(k)
    c = V(*SP.node_point(k, 0))
    pl = cq.Plane(origin=tuple(c + V(*er).multiply(860 * 0 + 140)), xDir=et, normal=er)
    full.append(cq.Compound.makeCompound([s7] + s7_bolts).located(cq.Location(pl)))
r = export(full, "SUBASSY_FULL_SPINE_32_BAYS")
r["desc"] = ("Full 32-bay spine primary structure: 256 longeron segments, 256 diagonals + a12 beads, "
             "256 face struts, 256 node hubs, 2x S7 pole hub fittings. STAGED: B1 plates/fasteners and S5 "
             "splices are in the one-bay and node subassemblies, not instanced 256x in this file.")
results["parts"].append(r)
results["full_spine_solid_count"] = len(full)

# ---------- node joint subassembly ----------
node_asm = [SP.s3_node_hub(), SP.b1_solid().located(
    cq.Location(cq.Plane(origin=(0, 215.0, 0), xDir=(0, 0, 1), normal=(0, 1, 0))))]
r = export(node_asm, "SUBASSY_NODE_JOINT")
r["desc"] = "Node joint: S3 hub + B1 gusset bracket of record mounted on hub outer face (B1 local +Z re-aimed to node outward +Y in this subassembly frame)"
results["parts"].append(r)

# ---------- mass roll-up x32 bays (per-line volumes: chord length varies by line radius) ----------
def tube_vol(p1, p2, ro, ri):
    return SP.tube_between(p1, p2, ro, ri).Volume() / 1e9

long_vol = sum(tube_vol(SP.node_point(0, j), SP.node_point(1, j), LONG_OD / 2, LONG_ID / 2)
               for j in range(8)) * BAYS
diag_vol = sum(tube_vol(SP.node_point(0, j), SP.node_point(1, (j + 1) % 8), DIAG_OD / 2, DIAG_ID / 2)
               for j in range(8)) * BAYS
bead_vol_one = SP.bead_cone((0, 0, 0), (0, 0, 1), DIAG_OD / 2).Volume() / 1e9
diag_vol += bead_vol_one * 2 * 256
strut_vol = sum(tube_vol(SP.node_point(0, j), SP.node_point(0, (j + 1) % 8), HOOP_OD / 2, HOOP_ID / 2)
                for j in range(8)) * BAYS
stub_vol = tube_vol((0, 0, 0), (0, 0, 840), LONG_OD / 2, LONG_ID / 2)  # splice stubs = longeron length, already counted
splice_net_kg = P["S5_LONGERON_SPLICE"]["mass_kg"] - stub_vol * RHO_BRASS
results["rollup_basis"] = {
    "longeron_total_m3": round(long_vol, 3), "diagonal_total_m3": round(diag_vol, 3),
    "strut_total_m3": round(strut_vol, 3), "splice_net_kg_each": round(splice_net_kg, 1)}
roll = {
    "S1 longeron segments x256": long_vol * RHO_BRASS,
    "S2 diagonals x256 (incl a12 beads)": diag_vol * RHO_BRASS,
    "S2B face struts x256": strut_vol * RHO_BRASS,
    "S3 node hubs x256": 256 * P["S3_NODE_HUB"]["mass_kg"],
    "B1 gusset brackets x256 (of record part)": 256 * P["S3B_B1_NODE_GUSSET_REF"]["mass_kg"],
    "S5 splices x64 net of stubs (1 per longeron line per 4 bays, DEFAULT spacing)": 64 * splice_net_kg,
    "S7 pole hub fittings x2": 2 * P["S7_POLE_HUB_FITTING"]["mass_kg"],
    "S8 copper interfaces x2": 2 * P["S8_COPPER_INTERFACE"]["mass_kg"],
}
roll = {k: round(v, 1) for k, v in roll.items()}
total = round(sum(roll.values()), 1)
results["rollup"] = roll
results["total_kg"] = total
results["total_t"] = round(total / 1000, 2)
results["record_t"] = 162.1
results["delta_t"] = round(total / 1000 - 162.1, 2)
results["geometry"] = {"bay_pitch_mm": round(BAY_PITCH, 2), "longeron_chord_mm": round(L_long, 1),
                       "diagonal_len_mm": round(L_diag, 1), "face_strut_len_mm": round(L_hoop, 1),
                       "nodes_total": 256, "bays": 32}
json.dump(results, open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print(json.dumps(results["rollup"], indent=1))
print("TOTAL t:", results["total_t"], "record 162.1  delta:", results["delta_t"])
print("full spine solids:", len(full))
