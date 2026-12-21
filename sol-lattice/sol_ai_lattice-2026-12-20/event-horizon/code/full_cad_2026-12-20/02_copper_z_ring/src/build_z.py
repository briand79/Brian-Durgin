import math, os, sys, json
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params_z import *
import parts_z as Z

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PARTS = []
def reg(name, solids, desc, fleet):
    PARTS.append({"name": name, "solids": solids, "desc": desc, "fleet": fleet})

reg("Z1_CONDUCTOR_SEGMENT", Z.z1_segment(),
    "Layered arc segment 14.6 deg: composite former R11800-12700 x 1000 axial, "
    "copper conductor R12700-13000 x 1120 axial with 2 sealed coolant channels, "
    "silver cladding R13000-13040 + silver axial caps t40 + silver end plates t3", 24)
reg("Z2_SEGMENT_SPLICE_JOINT", Z.z2_splice(),
    "Splice joint: 2x copper end flanges t40 + silver shim t4, 8x M24 stacks, "
    "outer silver-clad bridge strap with braze beads + 8x M16, inner strap + beads + 6x M16", 24)
reg("Z3_TRACK_STRIP_SEGMENT", Z.z3_track_strip(),
    "Hardened track strip segment 600 arc x 80 wide x 12 thick (record) on segment "
    "inner face R11800, 3 keying tabs (mechanical keying of record)", 124)
reg("Z4_BEARING_CLIP_BALLS", Z.z4_clip_balls(),
    "Strip clip (face + 2 side plates, 2x M12 stacks) + 2x Si3N4 balls Dia120 "
    "seated on strip face, balls only - no race/housing", 24)
reg("Z5_WOBBLER_FLANGE", Z.z5_wobbler_flange(),
    "Wobbler connection flange: foot 1100x1100x40 + 8x M20 stacks, boss Dia720x90, "
    "braze bead a12 torus, flange disc Dia1100x45, bore Dia480 H7 + keyway, "
    "12x Dia33 on PCD Dia920 + 12x M30 stacks, 6 gusset ribs", 1)

results = []
all_sub = []
for p in PARTS:
    solids = [s for s, m in p["solids"]]
    comp = cq.Compound.makeCompound(solids)
    wp = cq.Workplane("XY").add(comp)
    step_p = os.path.join(ROOT, "step", p["name"] + ".step")
    stl_p = os.path.join(ROOT, "stl", p["name"] + ".stl")
    cq.exporters.export(wp, step_p)
    cq.exporters.export(wp, stl_p)
    back = cq.importers.importStep(step_p)
    bb = comp.BoundingBox(); bb2 = back.val().BoundingBox()
    delta = max(abs(bb2.xlen - bb.xlen), abs(bb2.ylen - bb.ylen), abs(bb2.zlen - bb.zlen))
    ok = delta <= 10.0   # compound bbox inflates curved-surface control points; STEP bbox authoritative (prior package: max delta 6.1 mm)
    per_mat = {}
    for s, m in p["solids"]:
        per_mat[m] = per_mat.get(m, 0.0) + s.Volume() * 1e-9 * RHO[m]
    mass = sum(per_mat.values())
    results.append({"name": p["name"], "desc": p["desc"], "fleet_count": p["fleet"],
                    "n_solids": len(solids),
                    "bbox_mm": [round(bb2.xlen, 1), round(bb2.ylen, 1), round(bb2.zlen, 1)],
                    "bbox_delta_mm": round(delta, 2),
                    "volume_m3": round(sum(s.Volume() for s in solids) * 1e-9, 5),
                    "mass_kg": round(mass, 2),
                    "mass_by_material_kg": {k: round(v, 2) for k, v in per_mat.items()},
                    "step_reopen_ok": bool(ok),
                    "step_bytes": os.path.getsize(step_p), "stl_bytes": os.path.getsize(stl_p)})
    print(p["name"], "solids", len(solids), "mass", round(mass, 1), "reopen", ok,
          "bbox", [round(v) for v in (bb.xlen, bb.ylen, bb.zlen)])

# ---- subassembly: one segment + splice at +end + track strip + clip/balls + wobbler flange ----
sub = []
sub += Z.z1_segment()
sub += Z.z2_placed(SEG_PITCH_DEG / 2 + (SEG_PITCH_DEG - D["seg_span_deg"]) / 2)  # joint centre at 7.5 deg
sub += Z.z3_track_strip()
sub += Z.z4_clip_balls()
for s, m in Z.z5_wobbler_flange():
    sub.append((s.translate(cq.Vector(R_CL, 0, D["axial_total"] / 2)), m))
solids = [s for s, m in sub]
comp = cq.Compound.makeCompound(solids)
wp = cq.Workplane("XY").add(comp)
sp = os.path.join(ROOT, "step", "Z_SUBASSEMBLY_SEGMENT_STATION.step")
cq.exporters.export(wp, sp)
cq.exporters.export(wp, os.path.join(ROOT, "stl", "Z_SUBASSEMBLY_SEGMENT_STATION.stl"))
back = cq.importers.importStep(sp)
bb = comp.BoundingBox(); bb2 = back.val().BoundingBox()
delta = max(abs(bb2.xlen - bb.xlen), abs(bb2.ylen - bb.ylen), abs(bb2.zlen - bb.zlen))
ok = delta <= 10.0
per_mat = {}
for s, m in sub:
    per_mat[m] = per_mat.get(m, 0.0) + s.Volume() * 1e-9 * RHO[m]
results.append({"name": "Z_SUBASSEMBLY_SEGMENT_STATION",
                "desc": "One full station: Z1 segment + Z2 splice at +7.5 deg + Z3 strip + Z4 clip/balls + Z5 wobbler flange on +axial face",
                "fleet_count": 1, "n_solids": len(solids),
                "bbox_mm": [round(bb2.xlen, 1), round(bb2.ylen, 1), round(bb2.zlen, 1)],
                "bbox_delta_mm": round(delta, 2),
                "volume_m3": round(sum(s.Volume() for s in solids) * 1e-9, 5),
                "mass_kg": round(sum(per_mat.values()), 2),
                "mass_by_material_kg": {k: round(v, 2) for k, v in per_mat.items()},
                "step_reopen_ok": bool(ok),
                "step_bytes": os.path.getsize(sp),
                "stl_bytes": os.path.getsize(os.path.join(ROOT, "stl", "Z_SUBASSEMBLY_SEGMENT_STATION.stl"))})
print("SUBASSEMBLY mass", round(sum(per_mat.values()), 1), "reopen", ok)

fleet_total = sum(r["mass_kg"] * r["fleet_count"] for r in results
                  if r["name"] != "Z_SUBASSEMBLY_SEGMENT_STATION")
json.dump({"parts": results, "fleet_total_kg": round(fleet_total, 1),
           "params": {"R_CL": R_CL, "R_OUT": R_OUT, "R_IN": D["r_in"],
                      "seg_span_deg": D["seg_span_deg"], "n_segments": D["n_segments"]}},
          open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print("FLEET TOTAL kg", round(fleet_total, 1))
print("DONE", len(results))
