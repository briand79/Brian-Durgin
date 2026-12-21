import math, os, sys
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params_gt import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP = os.path.join(ROOT, "step")
def load(name): return cq.importers.importStep(os.path.join(STEP, name + ".step"))
def place(obj, x, y, z, rotz=0.0):
    s = obj.val()
    if rotz: s = s.rotate(cq.Vector(0,0,0), cq.Vector(0,0,1), rotz)
    return s.translate(cq.Vector(x, y, z))
solids = []
for i in range(4):
    x, y = SHAFT_XY[i]; solids.append(place(load(f"SHAFT_{i}"), x, y, 0))
for idx, (sn, zp, zw, m, face, bp, bw) in enumerate(STAGES):
    z0 = STATION_Z[sn]
    solids.append(place(load(f"S{idx+1}_PINION_{zp}T"), *SHAFT_XY[idx], z0))
    solids.append(place(load(f"S{idx+1}_WHEEL_{zw}T"), *SHAFT_XY[idx+1], z0, rotz=180.0/zw))
x3, y3 = SHAFT_XY[3]
for ax in ("X", "Y", "BRASS"):
    solids.append(place(load(f"P_{ax}_PINION_FINAL_STAGE_REF"), x3, y3, FINAL_Z[ax]))
for i, d in enumerate(SHAFT_DIA):
    x, y = SHAFT_XY[i]
    solids.append(place(load(f"BEARING_FOR_SHAFT_D{int(d)}"), x, y, -95))
    solids.append(place(load(f"BEARING_FOR_SHAFT_D{int(d)}"), x, y, 330))
comp = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))
cq.exporters.export(comp, os.path.join(ROOT, "stl", "GEAR_TRAIN_OPEN_NO_HOUSING.stl"))
print("open train solids:", len(solids))
