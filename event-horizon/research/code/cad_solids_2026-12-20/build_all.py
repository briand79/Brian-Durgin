import math, os, sys, json
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
import parts as P
import cables as C
import pinions as G
from geometry_bounds import geometry_dimensions

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PARTS = []  # name, builder solids list, material, host ring, desc

def reg(name, solids, material, host, desc):
    PARTS.append({"name": name, "solids": solids, "material": material,
                  "host": host, "desc": desc})

def S(wp):
    return [wp.val()]

# brackets
reg("B1_NODE_GUSSET_BRACKET", S(P.b1_node_gusset()) + P.b1_fasteners(), "brass", "BRASS",
    "Spine node gusset bracket: 400x400x12 plate of record, boss, 4 gusset ribs, 12 mm fillet weld beads, 8x M20 bolt stacks")
reg("B2_TRACK_STRIP_SEGMENT", S(P.b2_track_strip()), "hardened_steel", "X",
    "Hardened track strip segment 600 mm arc x 80 wide x 12 thick of record, 3 keying tabs")
_clip, _balls = P.b2_clip_and_balls()
reg("B2A_TRACK_STRIP_CLIP_BALLS", _clip + _balls, "steel", "X",
    "Strip edge clip with 2x M12 stacks + 2x Si3N4 bearing balls Dia120 (default) at contact")
reg("B3_HUB_BRACKET", S(P.b3_hub_bracket()) + P.b3_fasteners(), "steel", "X",
    "Polar hub bracket: Dia900 flange, boss, weld torus, Dia360 H7 bore + keyway, 8x M24 stacks")
reg("B4_CRYSTAL_MOUNT", S(P.b4_crystal_mount()) + P.b4_fasteners(), "brass", "X",
    "Crystal through-mount: 700x700 flange, steel bezel + retaining ring, 4x M16 + 8x M12 stacks")
# cables (fittings steel, cable composite: mass uses cable_cu for cable, steel approx overall -> report per-solid below)
reg("C1_SPINE_CABLE_BAY_RUN", C.c1_spine_cable(), "cable_cu", "BRASS",
    "Spine power cable one bay 2936 mm, Dia64, 2 end connectors, 3 P-clamps")
reg("C2_CRYSTAL_FEED_CABLE_ARC", C.c2_feed_cable(), "cable_cu", "X",
    "Gold X crystal feed cable, 36 deg station arc at R20580, Dia40, 2 connectors, 3 P-clamps")
reg("C3_PINION_DRIVE_CABLE", C.c3_drive_cable(), "cable_cu", "BRASS",
    "Pinion drive cable bent run, Dia50, bend R300 x2, 2 connectors, 2 P-clamps")
# pinions
PIN_DIMS = {}
for ax in ("X", "Y", "BRASS"):
    body, dims = G.pinion(ax)
    PIN_DIMS[ax] = dims
    reg(f"P_{ax}_PINION", S(body) + G.pinion_setscrew(ax), "steel", ax,
        f"Drive pinion {ax}: {dims['teeth']}T involute module {dims['module']} (record), face {dims['face']:.0f} (default)")

results = []
for p in PARTS:
    solids = p["solids"]
    comp = cq.Compound.makeCompound(solids)
    wp = cq.Workplane("XY").add(comp)
    step_p = os.path.join(ROOT, "step", p["name"] + ".step")
    stl_p = os.path.join(ROOT, "stl", p["name"] + ".stl")
    cq.exporters.export(wp, step_p)
    cq.exporters.export(wp, stl_p)
    # verify re-open
    back = cq.importers.importStep(step_p)
    bbox = geometry_dimensions(comp)
    vol = sum(s.Volume() for s in solids)
    rho = RHO[p["material"]]
    mass = vol * 1e-9 * rho  # mm3 -> m3 * kg/m3
    reopened_bbox = geometry_dimensions(back.val())
    max_delta = max(abs(a - b) for a, b in zip(bbox, reopened_bbox))
    ok = max_delta <= 0.1
    results.append({"name": p["name"], "desc": p["desc"], "material": p["material"],
                    "host": p["host"], "n_solids": len(solids),
                    "bbox_mm": [round(d, 1) for d in bbox],
                    "volume_m3": round(vol * 1e-9, 5), "mass_kg": round(mass, 2),
                    "step_reopen_ok": bool(ok),
                    "step_reopen_max_delta_mm": round(max_delta, 6),
                    "step_bytes": os.path.getsize(step_p), "stl_bytes": os.path.getsize(stl_p)})
    print(p["name"], "vol", round(vol * 1e-9, 4), "mass", round(mass, 1), "reopen", ok)

json.dump({"parts": results, "pinion_dims": PIN_DIMS},
          open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print("DONE", len(results))
if not all(result["step_reopen_ok"] for result in results):
    sys.exit(1)
