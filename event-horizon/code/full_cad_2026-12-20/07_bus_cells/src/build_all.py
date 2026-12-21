import os, sys, json, math
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params_bus import *
import parts_bus as PB
from parts_bus import STACK_H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def mass_of(tagged):
    m, v = {}, 0.0
    for s, mat in tagged:
        vol = s.Volume() * 1e-9
        v += vol
        m[mat] = m.get(mat, 0.0) + vol * RHO[mat]
    return m, v

def export(tagged, name, stl_tol=None):
    solids = [s for s, _ in tagged]
    comp = cq.Compound.makeCompound(solids)
    wp = cq.Workplane("XY").add(comp)
    sp = os.path.join(ROOT, "step", name + ".step"); tp = os.path.join(ROOT, "stl", name + ".stl")
    cq.exporters.export(wp, sp)
    if stl_tol:
        cq.exporters.export(wp, tp, opt={"tolerance": stl_tol, "angularTolerance": 0.4})
    else:
        cq.exporters.export(wp, tp)
    back = cq.importers.importStep(sp); bb = comp.BoundingBox(); bb2 = back.val().BoundingBox()
    ok = abs(bb2.xlen - bb.xlen) < 1.0 and abs(bb2.ylen - bb.ylen) < 1.0 and abs(bb2.zlen - bb.zlen) < 1.0
    masses, vol = mass_of(tagged)
    return {"name": name, "n_solids": len(solids), "bbox_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
            "volume_m3": round(vol, 5), "mass_kg": round(sum(masses.values()), 2),
            "mass_by_material_kg": {k: round(x, 2) for k, x in masses.items()},
            "step_reopen_ok": bool(ok), "step_bytes": os.path.getsize(sp), "stl_bytes": os.path.getsize(tp)}

def move(tagged, dx=0, dy=0, dz=0, rotz=None):
    out = []
    for s, m in tagged:
        s2 = s.translate(cq.Vector(dx, dy, dz))
        if rotz:
            s2 = s2.rotate(cq.Vector(dx, dy, dz), cq.Vector(dx, dy, dz + 1), rotz)
        out.append((s2, m))
    return out

PART_BUILDERS = [
    ("BUS1_SEGMENT_BAR_STACK", lambda: PB.bar_stack(), "Laminated copper bar stack, one polarity, one segment: 6x 260x60 laminae = 93,600 mm2, 3 clamp channels with M16 stacks"),
    ("BUS2_JOINT_SPLICE_KIT", lambda: PB.joint_splice(), "Segment joint: silver-faced contact plates top/bottom, 2 side fishplates, 12x M24 stacks, bar stubs both sides"),
    ("BUS3_STANDOFF_INSULATOR", lambda: PB.standoff_insulator(), "Ribbed shed-profile standoff insulator h240 (revolved single profile), steel saddle plate, M20 stud, 4x M16 stacks"),
    ("BUS4_TERMINAL_LUG", lambda: PB.terminal_lug(), "Twin-palm terminal lug clamped over bar end, 2x Dia26 connection holes per palm, 8x M24 clamp stacks"),
    ("BUS5_DUMP_RESISTOR", lambda: PB.dump_resistor(), "Dump resistor R=1.851 mOhm of record: 30 stainless plates, 3 tie rods + epoxy spacers, serpentine straps, 20-tap terminal plates, vented guards"),
    ("BUS6_CELL_ENCLOSURE", lambda: PB.cell_enclosure(), "Sealed segmented arc cell: floor/walls/lid flange, closed gasket ring, lid with 26x M16 stacks, arc vent duct + flanges + scored rupture disc"),
    ("BUS7_BREAKER_INTERFACE", lambda: PB.breaker_interface(), "Clear-time interface: 6 parallel vacuum bottles with shed rings, Cu terminals, push rods, common drive shaft, spring housing, 2 main palms"),
    ("BUS8_CONTROL_UNIT", lambda: PB.control_unit(), "Control unit - FLAGGED DEFAULT D7-08: enclosure + board outline + connector faces only, stated-default detail"),
]

results = []
builders = {}
for name, fn, desc in PART_BUILDERS:
    tagged = fn(); builders[name] = tagged
    r = export(tagged, name); r["desc"] = desc; results.append(r)
    print(name, r["bbox_mm"], "mass", r["mass_kg"], "reopen", r["step_reopen_ok"], flush=True)

# ---------- one-segment assembly ----------
def segment_assembly(lite=False):
    wf = not lite
    out = []
    out += PB.cell_enclosure(with_fasteners=wf)
    zc = 265 + STACK_H / 2   # bar centre height: insulator 240 + saddle 25 = support at 265
    for sy in (-280, 280):
        out += move(PB.bar_stack(1400, with_fasteners=wf), -750, sy, zc)
        out += move(PB.bar_stack(1400, with_fasteners=wf), 750, sy, zc)
        out += move(PB.joint_splice(stubs=False, with_fasteners=wf), 0, sy, zc)
        for xs in (-1, 1):
            lug = PB.terminal_lug(with_fasteners=wf)
            if xs < 0:
                lug = [(s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180), m) for s, m in lug]
            out += move(lug, xs * 1560, sy, zc)
        for xi in (-1200, -400, 400, 1200):
            out += move(PB.standoff_insulator(with_fasteners=wf), xi, sy, 12)
    out += move(PB.breaker_interface(), 2350, 0, 60)   # breaker skid outside +X end wall
    out += move(PB.control_unit(), 0, 760, 260, rotz=0)
    return out

seg = segment_assembly()
r = export(seg, "ASM_ONE_SEGMENT", stl_tol=1.5); r["desc"] = "One complete bus segment: sealed cell, +/- bar stacks, centre joint, 4 lugs, 8 insulators, breaker interface, control unit"
results.append(r); print("ASM_ONE_SEGMENT", r["bbox_mm"], r["mass_kg"], r["step_reopen_ok"], flush=True)

# ---------- 20-segment roll-up (fastener stacks omitted, noted in report) ----------
roll = []
for i in range(N_SEG):
    roll += move(segment_assembly(lite=True), i * 4600, 0, 0)
roll += move(PB.dump_resistor(), -4500, 0, 140)
r = export(roll, "ASM_20_SEGMENT_ROLLUP", stl_tol=3.0); r["desc"] = "20 segment cells in a row at 4600 pitch + fleet dump resistor at the feed end; repeated small fastener stacks omitted (they are in ASM_ONE_SEGMENT)"
results.append(r); print("ASM_20_SEGMENT_ROLLUP", r["bbox_mm"], r["mass_kg"], r["step_reopen_ok"], flush=True)

json.dump({"parts": results}, open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print("DONE", len(results))
