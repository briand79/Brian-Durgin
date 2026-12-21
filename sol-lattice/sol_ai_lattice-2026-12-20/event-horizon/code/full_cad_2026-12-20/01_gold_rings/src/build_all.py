import math, os, sys, json, time
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
import parts as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "step"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "stl"), exist_ok=True)

def export(name, solids, stl_coarse=False):
    comp = cq.Compound.makeCompound(solids)
    wp = cq.Workplane("XY").add(comp)
    sp = os.path.join(ROOT, "step", name + ".step"); tp = os.path.join(ROOT, "stl", name + ".stl")
    cq.exporters.export(wp, sp)
    if stl_coarse:
        cq.exporters.export(wp, tp, exportType="STL", tolerance=8.0, angularTolerance=0.6)
    else:
        cq.exporters.export(wp, tp)
    back = cq.importers.importStep(sp).val().BoundingBox()
    bb = comp.BoundingBox()
    vol = sum(s.Volume() for s in solids)
    ok = abs(back.xlen - bb.xlen) < 2 and abs(back.ylen - bb.ylen) < 2 and abs(back.zlen - bb.zlen) < 2
    return {"name": name, "n_solids": len(solids),
            "bbox_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
            "volume_m3": vol * 1e-9, "step_reopen_ok": bool(ok),
            "step_bytes": os.path.getsize(sp), "stl_bytes": os.path.getsize(tp)}

def mass(solids, rho):
    return sum(s.Volume() for s in solids) * 1e-9 * rho

results = []
t0 = time.time()
cache = {}
for ax in ("X", "Y"):
    seg = P.segment(ax)
    cache[f"seg_{ax}"] = seg
    r = export(f"GR1_SEGMENT_{ax}", seg); r["material"] = "gold"; r["mass_kg"] = mass(seg, RHO["gold"])
    r["desc"] = f"Gold {ax} hollow ribbed band segment, 36 deg, skins t20, 5 ribs, port sleeve Dia560/bore Dia440, splice holes"
    results.append(r); print(r["name"], round(r["mass_kg"], 1), "kg", flush=True)
    kit = P.splice_kit(ax)
    cache[f"kit_{ax}"] = kit
    r = export(f"GR2_SPLICE_KIT_{ax}", kit); r["material"] = "steel"; r["mass_kg"] = mass(kit, RHO["steel"])
    r["desc"] = f"Gold {ax} joint splice kit: outer+inner arc plates, 2 side plates, 16x M24 radial + 36x M20 axial full stacks"
    results.append(r); print(r["name"], round(r["mass_kg"], 1), "kg", flush=True)
    strip = P.track_strip(ax)
    cache[f"strip_{ax}"] = strip
    r = export(f"GR3_TRACK_STRIP_FULL_{ax}", strip); r["material"] = "hardened_steel"; r["mass_kg"] = mass(strip, RHO["hardened_steel"])
    r["desc"] = f"Gold {ax} full hardened track strip annulus, B2 geometry 80 wide x 12 thick, bore-face seat"
    results.append(r); print(r["name"], round(r["mass_kg"], 1), "kg", flush=True)
    balls, n = P.ball_complement(ax)
    cache[f"balls_{ax}"] = balls; cache[f"nball_{ax}"] = n
    r = export(f"GR4_BALL_COMPLEMENT_{ax}", balls, stl_coarse=True); r["material"] = "si3n4"; r["mass_kg"] = mass(balls, RHO["si3n4"])
    r["desc"] = f"Gold {ax} Si3N4 bearing ball complement: {n} balls Dia120 at ~300 arc pitch, balls only, no race/housing"
    results.append(r); print(r["name"], n, "balls", round(r["mass_kg"], 1), "kg", flush=True)

def b4_mount():
    base = cq.Workplane("XY").circle(BORE_MOUNT / 2).extrude(40)
    boss = cq.Workplane("XY").circle(BORE_MOUNT * 0.75).extrude(120).translate((0, 0, 40))
    bore = cq.Workplane("XY").circle(BORE_MOUNT * 0.40).extrude(180).translate((0, 0, 0))
    solids = [base.val(), boss.val()]
    return [base.val(), boss.val(), bore.val()]

B4_MASS = 110.36
def b4_at(ax, ang_deg):
    R = R_CL[ax]
    mount = cq.Compound.makeCompound(b4_mount())
    wp = cq.Workplane("XY").add(mount)
    out = []
    for s in mount.Solids():
        v = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
        v = v.translate(cq.Vector(R, 0, 0))
        v = v.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ang_deg)
        out.append(v)
    return out

ring_mass = {}
for ax in ("X", "Y"):
    solids = []
    for k in range(SEGMENTS_PER_RING):
        a = k * seg_angle()
        solids += [s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a) for s in cache[f"seg_{ax}"]]
        solids += [s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a + 18.0) for s in cache[f"kit_{ax}"]]
        solids += b4_at(ax, a)
    solids += cache[f"strip_{ax}"] + cache[f"balls_{ax}"]
    r = export(f"RING_{ax}_ASSEMBLY", solids, stl_coarse=True)
    m = (mass(cache[f"seg_{ax}"], RHO["gold"]) * 10 + mass(cache[f"kit_{ax}"], RHO["steel"]) * 10
         + mass(cache[f"strip_{ax}"], RHO["hardened_steel"]) + mass(cache[f"balls_{ax}"], RHO["si3n4"])
         + B4_MASS * 10)
    r["material"] = "mixed (see report)"; r["mass_kg"] = m; ring_mass[ax] = m
    r["desc"] = f"Gold {ax} ring subassembly: 10 segments, 10 splice kits, full strip, {cache[f'nball_{ax}']} balls, 10x local crystal mounts"
    results.append(r); print(r["name"], round(m, 1), "kg", flush=True)

# pair assembly: X ring as built (XZ plane, axis Y); Y ring rotated 90 deg about X (plane XY, axis Z)
pair = []
for rname in ("RING_X_ASSEMBLY",):
    pass
x_solids = []
for k in range(SEGMENTS_PER_RING):
    a = k * seg_angle()
    x_solids += [s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a) for s in cache["seg_X"]]
    x_solids += [s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a + 18.0) for s in cache["kit_X"]]
    x_solids += b4_at("X", a)
x_solids += cache["strip_X"] + cache["balls_X"]
y_solids = []
for s in x_solids:
    pass
# build Y ring in its own plane then rotate whole ring 90 deg about X axis
y_ring = []
for k in range(SEGMENTS_PER_RING):
    a = k * seg_angle()
    y_ring += [s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a) for s in cache["seg_Y"]]
    y_ring += [s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a + 18.0) for s in cache["kit_Y"]]
    y_ring += b4_at("Y", a)
y_ring += cache["strip_Y"] + cache["balls_Y"]
y_rot = [s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90) for s in y_ring]
r = export("GOLD_PAIR_ASSEMBLY", x_solids + y_rot, stl_coarse=True)
r["material"] = "mixed (see report)"; r["mass_kg"] = ring_mass["X"] + ring_mass["Y"]
r["desc"] = "Gold pair: ring X (XZ plane) + ring Y (XY plane), perpendicular, shared centre, hub-locked pair geometry"
results.append(r); print(r["name"], round(r["mass_kg"], 1), "kg", flush=True)

out = {"parts": results, "ring_mass_kg": ring_mass,
       "subsystem_mass_kg": ring_mass["X"] + ring_mass["Y"],
       "ball_counts": {ax: cache[f"nball_{ax}"] for ax in ("X", "Y")},
       "build_s": round(time.time() - t0, 1)}
json.dump(out, open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print("DONE", out["subsystem_mass_kg"])
