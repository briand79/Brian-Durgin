import math, os, sys, json
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params_gt import *
# Rebuild solids by importing STEPs is slow for gears; instead re-run builders via exec of build module functions is heavy.
# Assembly is built from the exported STEP files using cq.importers (single compound).
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP = os.path.join(ROOT, "step")
def load(name):
    return cq.importers.importStep(os.path.join(STEP, name + ".step"))
def place(obj, x, y, z, rotz=0.0):
    s = obj.val()
    if rotz:
        s = s.rotate(cq.Vector(0,0,0), cq.Vector(0,0,1), rotz)
    return s.translate(cq.Vector(x, y, z))

solids = []
# shafts
for i in range(4):
    x, y = SHAFT_XY[i]
    solids.append(place(load(f"SHAFT_{i}"), x, y, 0))
# gears A-C at stations, wheels phase-shifted half pitch for mesh
for idx, (sn, zp, zw, m, face, bp, bw) in enumerate(STAGES):
    z0 = STATION_Z[sn]
    xp, yp = SHAFT_XY[idx]; xw, yw = SHAFT_XY[idx+1]
    solids.append(place(load(f"S{idx+1}_PINION_{zp}T"), xp, yp, z0))
    solids.append(place(load(f"S{idx+1}_WHEEL_{zw}T"), xw, yw, z0, rotz=180.0/zw))
# final pinions on shaft 3
x3, y3 = SHAFT_XY[3]
for ax in ("X", "Y", "BRASS"):
    solids.append(place(load(f"P_{ax}_PINION_FINAL_STAGE_REF"), x3, y3, FINAL_Z[ax]))
# bearings: two per shaft (back seat z=-95ish, front seat in cover zone z=330)
for i, d in enumerate(SHAFT_DIA):
    x, y = SHAFT_XY[i]; OD, W, nb = BEARING[d]
    solids.append(place(load(f"BEARING_FOR_SHAFT_D{int(d)}"), x, y, -95))
    if i < 3:
        solids.append(place(load(f"BEARING_FOR_SHAFT_D{int(d)}"), x, y, 330))
    else:
        solids.append(place(load(f"BEARING_FOR_SHAFT_D{int(d)}"), x, y, 330))
# housing case (full, so the train reads assembled) + cover raised 0 (in place)
solids.append(place(load("HOUSING_CASE_FULL"), 0, 0, 0))
solids.append(place(load("HOUSING_COVER_SECTIONED"), 0, 0, 0))
# seals
solids.append(place(load("LIP_SEAL_INPUT_D80"), SHAFT_XY[0][0], SHAFT_XY[0][1], -125))
solids.append(place(load("LIP_SEAL_OUTPUT_D300"), x3, y3, 395))
comp = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))
cq.exporters.export(comp, os.path.join(STEP, "GEAR_TRAIN_SUBASSEMBLY.step"))
cq.exporters.export(comp, os.path.join(ROOT, "stl", "GEAR_TRAIN_SUBASSEMBLY.stl"))
bb = comp.val().BoundingBox()
print("assembly solids:", len(solids), "bbox:", round(bb.xlen,1), round(bb.ylen,1), round(bb.zlen,1))
json.dump({"n_solids": len(solids), "bbox_mm": [round(bb.xlen,1), round(bb.ylen,1), round(bb.zlen,1)]},
          open(os.path.join(ROOT, "assembly_results.json"), "w"), indent=1)
