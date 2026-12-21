import os, sys, json, math
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
import parts as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("step", "stl"):
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)

def kg(vols):
    return {m: v * RHO[m] / 1e9 for m, v in vols.items()}  # mm3 * kg/m3 -> kg

def export(w, name):
    cq.exporters.export(w, os.path.join(ROOT, "step", name + ".step"))
    cq.exporters.export(w, os.path.join(ROOT, "stl", name + ".stl"),
                        tolerance=2.0, angularTolerance=0.5)
    bb = w.val().BoundingBox() if len(w.vals()) == 1 else None
    print("exported", name)

def compound_of(workplanes):
    solids = []
    for w in workplanes:
        solids += w.vals()
    return cq.Workplane("XY").newObject(solids)

results = {}

plate, pv = P.facet_plate(); export(plate, "F1_FACET_PLATE_LAMINATE")
results["F1_FACET_PLATE_LAMINATE"] = kg(pv)

seal, sv = P.edge_seal(); export(seal, "F2_EDGE_SEAL")
results["F2_EDGE_SEAL"] = kg(sv)

adj = {}
for grade in ("EDGE", "CORNER"):
    a, av, L = P.adjuster(grade)
    export(a, f"F3_ADJUSTER_{grade}")
    adj[grade] = (a, av, L)
    results[f"F3_ADJUSTER_{grade}"] = kg(av)
    results[f"F3_ADJUSTER_{grade}"]["standoff_mm"] = L

stack, stv = P.fastener_stack(20.0, 26.0)
stw = cq.Workplane("XY").newObject(stack.vals()); export(stw, "F5_FASTENER_STACK_M20")
results["F5_FASTENER_STACK_M20"] = {"steel": stv * RHO["steel"] / 1e9}

clamp, cv = P.seam_clamp_bar(); export(clamp, "F6_SEAM_CLAMP_BAR")
results["F6_SEAM_CLAMP_BAR"] = kg(cv)

splice, spv = P.corner_splice(); export(splice, "F7_CORNER_SPLICE_PLATE")
results["F7_CORNER_SPLICE_PLATE"] = kg(spv)

# ---------------- one-facet assembly ----------------
asm_parts = [plate, seal]
for (mx, my, g) in MOUNT_POSITIONS:
    a = adj[g][0]
    asm_parts.append(a.translate((mx, my, 0)))
# seam clamp bars: 2 per edge, centred on the seam line
for sgn in (-1, 1):
    for c in (-2500.0, 2500.0):
        asm_parts.append(clamp.translate((c, sgn * (SIDE / 2 - 45), 0)))
        asm_parts.append(clamp.rotate((0, 0, 0), (0, 0, 1), 90)
                         .translate((sgn * (SIDE / 2 - 45), c, 0)))
# corner splices at the 4 corners
for sx in (-1, 1):
    for sy in (-1, 1):
        asm_parts.append(splice.translate((sx * SIDE / 2, sy * SIDE / 2, 0)))
asm = compound_of(asm_parts)
export(asm, "ASSEMBLY_ONE_FACET")

per_facet = {}
def add_kg(dst, src, n=1):
    for m, v in src.items():
        if m in RHO and isinstance(v, (int, float)):
            dst[m] = dst.get(m, 0.0) + v * n
add_kg(per_facet, results["F1_FACET_PLATE_LAMINATE"])
add_kg(per_facet, results["F2_EDGE_SEAL"])
add_kg(per_facet, results["F3_ADJUSTER_EDGE"], 4)
add_kg(per_facet, results["F3_ADJUSTER_CORNER"], 4)
add_kg(per_facet, results["F6_SEAM_CLAMP_BAR"], 8)
add_kg(per_facet, results["F7_CORNER_SPLICE_PLATE"], 4)
results["PER_FACET_TOTAL_KG"] = per_facet
results["PER_FACET_TOTAL_KG"]["TOTAL"] = sum(per_facet.values())
results["FLEET_X20_KG"] = {m: v * N_FACETS for m, v in per_facet.items()}
results["FLEET_X20_KG"]["TOTAL"] = per_facet["TOTAL"] * N_FACETS
plate_fleet_t = results["F1_FACET_PLATE_LAMINATE"]["carbon"] * N_FACETS / 1000
mount_fleet_t = (results["F3_ADJUSTER_EDGE"]["steel"] + results["F3_ADJUSTER_EDGE"]["alu"]
                 + results["F3_ADJUSTER_CORNER"]["steel"] + results["F3_ADJUSTER_CORNER"]["alu"]) * 4 * N_FACETS / 1000
results["ROLLUP"] = {
    "plate_fleet_t": plate_fleet_t,
    "plate_record_t": PLATE_RECORD_T_FLEET,
    "plate_delta_t": plate_fleet_t - PLATE_RECORD_T_FLEET,
    "mount_unit_edge_kg": results["F3_ADJUSTER_EDGE"]["steel"] + results["F3_ADJUSTER_EDGE"]["alu"],
    "mount_unit_corner_kg": results["F3_ADJUSTER_CORNER"]["steel"] + results["F3_ADJUSTER_CORNER"]["alu"],
    "mount_fleet_t": mount_fleet_t,
    "mount_fleet_parametric_range_t": [MOUNT_UNIT_PARAMETRIC_KG[0] * 160 / 1000,
                                       MOUNT_UNIT_PARAMETRIC_KG[1] * 160 / 1000],
    "system_fleet_t": results["FLEET_X20_KG"]["TOTAL"] / 1000,
    "system_record_range_t": [32.8, 40.0],
}
print(json.dumps(results["ROLLUP"], indent=1))

# ---------------- fleet placement (10 X-ring + 10 Y-ring, plates+seals) ----
fleet_parts = []
for k in range(10):
    a = math.radians(k * 36.0)
    # X ring R21.43 m, ring plane XZ: radial dir (sin a, 0, cos a)
    loc = cq.Location(cq.Vector(math.sin(a) * 21430.0, 0, math.cos(a) * 21430.0),
                      cq.Vector(0, 1, 0), math.degrees(a))
    fleet_parts.append(plate.val().located(loc))
    fleet_parts.append(seal.val().located(loc))
for k in range(10):
    a = math.radians(k * 36.0 + 18.0)
    loc = cq.Location(cq.Vector(0, math.sin(a) * 18305.0, math.cos(a) * 18305.0),
                      cq.Vector(1, 0, 0), -math.degrees(a))
    fleet_parts.append(plate.val().located(loc))
    fleet_parts.append(seal.val().located(loc))
fleet = cq.Workplane("XY").newObject(fleet_parts)
cq.exporters.export(fleet, os.path.join(ROOT, "step", "FLEET_PLACEMENT_X20.step"))
print("exported FLEET_PLACEMENT_X20 (plates+seals only)")

json.dump(results, open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print("DONE")
