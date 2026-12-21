import math, os, sys, json
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params4 import *
import parts4 as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIOR = os.environ.get(
    "EVENT_HORIZON_CAD_PRIOR",
    os.path.join(os.path.dirname(ROOT), "prior"),
)
PARTS = []

def reg(name, solids, material, desc):
    PARTS.append({"name": name, "solids": solids, "material": material, "desc": desc})

def S(wp):
    return [wp.val()]

shell = P.d1_core_shell()
reg("D1_CORE_SHELL", S(shell), "steel",
    "Proton core sphere shell: Dia22900 OF RECORD, hollow, wall 250 (DEFAULT), polar bosses + bores Dia360, fuel/exhaust/instrument bosses and through-bores")
b, f = P.d2_fuel_port()
reg("D2_FUEL_FEED_PORT", S(b) + f, "steel",
    "Fuel feed flange Dia600 t50, bore Dia300 (DEFAULT), seal groove Dia380/440x8, 12x M20 stacks on PCD500")
b, f = P.d3_exhaust_port()
reg("D3_EXHAUST_PORT", S(b) + f, "steel",
    "Exhaust take-off flange Dia900 t60, bore Dia500 (DEFAULT), seal groove Dia580/660x8, 16x M24 stacks on PCD780 - core exhaust to stern proton engines (record flow)")
b, f = P.d4_instrument_port()
reg("D4_INSTRUMENT_FEEDTHROUGH", S(b) + f, "steel",
    "Instrumentation feedthrough Dia260 t30, bore Dia100, plug disc with 4x Dia20 cable holes, groove Dia140/180x6, 6x M12 stacks PCD210 (x4 on shell)")
reg("D5_HUB_SHAFT", P.d5_hub_shaft(), "steel",
    "Polar hub shaft Dia360 (= B3 bore of record) x 2600, DIN6885 keyway + parallel key 90x45x900, retaining collar Dia520x80 + 2x M20 set screws, hex locknut AF520")
reg("D6_PORT_SEAL_RINGS", P.d6_port_seals(), "seal_metal",
    "Port face seals as modelled rings: fuel Dia410, exhaust Dia620, instrument Dia160 metal C-seal rings (round-section torus, C-section noted on drawing)")
reg("D7_HUB_SEAL_HOUSING", P.d7_seal_housing(), "steel",
    "Hub seal housing Dia620/372x150, 3 internal grooves, 3 split seal rings Dia356/380x18 modelled as rings, 8x M16 stacks PCD560")
b8 = P.d8_spine_adapter()
reg("D8_HUB_TO_SPINE_ADAPTER", b8, "steel",
    "Hub-to-spine adapter ring Dia1500/880x80, pilot recess Dia904x12 for B3 flange, 8 gusset ribs 240x130 t14, 16x M30 stacks PCD1300")
reg("D9_HUB_TO_RING_FLANGE", P.d9_ring_interface(), "steel",
    "Hub-to-ring interface flange Dia1200 t70 + boss Dia700x50, bore Dia360 + keyway 90x21 (matches B3), a12 weld torus at boss foot, 12x M27 stacks PCD1020")

# --- B3 reference: copied, NOT remodelled ---
import shutil
for ext in ("step", "stl"):
    shutil.copy(os.path.join(PRIOR, ext, "B3_HUB_BRACKET." + ext),
                os.path.join(ROOT, ext, "REF_B3_HUB_BRACKET." + ext))
b3 = cq.importers.importStep(os.path.join(PRIOR, "step", "B3_HUB_BRACKET.step")).val()

results = []
for p in PARTS:
    comp = cq.Compound.makeCompound(p["solids"])
    wp = cq.Workplane("XY").add(comp)
    sp = os.path.join(ROOT, "step", p["name"] + ".step")
    tp = os.path.join(ROOT, "stl", p["name"] + ".stl")
    cq.exporters.export(wp, sp)
    cq.exporters.export(wp, tp)
    back = cq.importers.importStep(sp)
    bb, bb2 = comp.BoundingBox(), back.val().BoundingBox()
    vol = sum(s.Volume() for s in p["solids"])
    ok = abs(bb2.xlen - bb.xlen) < 1.0 and abs(bb2.zlen - bb.zlen) < 1.0
    results.append({"name": p["name"], "desc": p["desc"], "material": p["material"],
                    "n_solids": len(p["solids"]),
                    "bbox_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                    "volume_m3": round(vol * 1e-9, 5),
                    "mass_kg": round(vol * 1e-9 * RHO[p["material"]], 2),
                    "step_reopen_ok": bool(ok),
                    "step_bytes": os.path.getsize(sp), "stl_bytes": os.path.getsize(tp)})
    print(p["name"], "mass", results[-1]["mass_kg"], "reopen", ok)

# ---------------- subassembly ----------------
def place(solids, rot=None, trans=(0, 0, 0)):
    out = []
    for s in solids:
        w = cq.Workplane("XY").add(s)
        if rot:
            w = w.rotate((0, 0, 0), rot[0], rot[1])
        out.append(w.translate(trans).val())
    return out

ASM = []
ASM += S(shell)
# fuel port at +X boss face x=11530, exhaust at -X face -11550
fuel = cq.Compound.makeCompound([r for r in PARTS if r["name"] == "D2_FUEL_FEED_PORT"] and
        [s for p in PARTS if p["name"] == "D2_FUEL_FEED_PORT" for s in p["solids"]])
ASM += place([fuel], rot=((0, 1, 0), 90), trans=(11530, 0, 0))
exh_solids = [s for p in PARTS if p["name"] == "D3_EXHAUST_PORT" for s in p["solids"]]
ASM += place([cq.Compound.makeCompound(exh_solids)], rot=((0, 1, 0), -90), trans=(-11550, 0, 0))
inst_solids = [s for p in PARTS if p["name"] == "D4_INSTRUMENT_FEEDTHROUGH" for s in p["solids"]]
for i in range(D["inst_count"]):
    d = P.dir_from_latlon(45, i * 90 + 45)
    w = cq.Workplane("XY").add(cq.Compound.makeCompound(inst_solids))
    w = P.rot_to_dir(w, d).translate(tuple(11515 * x for x in d))
    ASM.append(w.val())
shaft_solids = [s for p in PARTS if p["name"] == "D5_HUB_SHAFT" for s in p["solids"]]
seal_solids = [s for p in PARTS if p["name"] == "D7_HUB_SEAL_HOUSING" for s in p["solids"]]
adapt_solids = [s for p in PARTS if p["name"] == "D8_HUB_TO_SPINE_ADAPTER" for s in p["solids"]]
ring_solids = [s for p in PARTS if p["name"] == "D9_HUB_TO_RING_FLANGE" for s in p["solids"]]
for sgn in (1, -1):
    mir = []  # (solids, z)
    mir.append(([b3], 11650))
    mir.append((shaft_solids, 10950))
    mir.append((seal_solids, 11750))
    mir.append((adapt_solids, 11750))
    mir.append((ring_solids, 13480))
    for solids, z in mir:
        if sgn > 0:
            ASM += place(solids, trans=(0, 0, z))
        else:
            ASM += place(solids, rot=((1, 0, 0), 180), trans=(0, 0, -z))
comp = cq.Compound.makeCompound(ASM)
wp = cq.Workplane("XY").add(comp)
sp = os.path.join(ROOT, "step", "SUBASSEMBLY_CORE_HUBS.step")
tp = os.path.join(ROOT, "stl", "SUBASSEMBLY_CORE_HUBS.stl")
cq.exporters.export(wp, sp)
cq.exporters.export(wp, tp)
back = cq.importers.importStep(sp)
bb, bb2 = comp.BoundingBox(), back.val().BoundingBox()
asm = {"name": "SUBASSEMBLY_CORE_HUBS", "n_solids": len(ASM),
       "bbox_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
       "step_reopen_ok": bool(abs(bb2.zlen - bb.zlen) < 1.0),
       "step_bytes": os.path.getsize(sp), "stl_bytes": os.path.getsize(tp)}
print("ASSEMBLY", asm)
json.dump({"parts": results, "assembly": asm}, open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print("DONE", len(results))
