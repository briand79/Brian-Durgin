import math, os, sys, json
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
import parts as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = []
def reg(name, solids, material, desc):
    PARTS.append({"name": name, "solids": solids, "material": material, "desc": desc})

reg("W1_SLEW_BEARING", P.w1_slew_bearing(), "hardened_steel",
    "Wobbler slew bearing: outer race OD3800/ID3260x300, inner race OD3000/ID2440x280, 40x balls Dia240 at pitch R3130 (defaults)")
reg("W2_TABLE_DRIVE", P.w2_table_drive(), "steel",
    "Rotating table Dia3600x200 + skirt ring + 60-tooth ring gear + 12-tooth drive pinion (5:1 slew stage, default) + 12x M30 stacks")
reg("W3_YOKE_HOUSING", P.w3_yoke_housing(), "steel",
    "Sectioned housing OD4200/ID4000x800 (90 deg section removed) + base flange 16x M24 + yoke cheeks + cross shaft Dia600; tilt bearings separate W3A")
_tb = []
for sx in (-1250, 1250):
    for s in P.w3_tilt_bearings():
        _tb.append(s.translate(cq.Vector(sx, 0, 2000)))
reg("W3A_TILT_BEARINGS", _tb, "hardened_steel",
    "Tilt bearings at yoke cheeks (z=2000, shaft axis X): races OD1280/ID1080 + OD920/ID620, 24x balls Dia110 each side (defaults)")
reg("W4_TOP_FLANGE_COPPER_Z_INTERFACE", P.w4_top_flange(), "copper",
    "Copper Z drive interface flange Dia2200x120, bore Dia1200, pilot ring, a12 weld torus, 24x M36 stacks")
reg("C1_CRADLE_BASE_FRAME", P.c1_base_frame(), "steel",
    "Assembly cradle base frame 48000x48000 of record: hollow box beams 800x800 wall 40, perimeter + 6 cross beams, 9 gusset plates 400x400x12 of record + a12 weld beads")
_sad, _headz = P.c2_saddle()
reg("C2_SADDLE_LOADCELL_JACK", _sad, "steel",
    "Saddle station: base plate, levelling jack (screw Dia130, pad Dia650, handwheel), post 650x650x1800 + 4 ribs, modelled load cell (body Dia320x220 + button Dia130 + hex cable gland + cable), conforming head R1350 cut, 4x M24 anchors")
reg("C3_LEVELLING_FOOT", P.c3_levelling_foot(), "steel",
    "Levelling foot: pad Dia650x60, swivel boss + ball, screw Dia130x700, hex nut AF190, handwheel, 4x M20 stacks")

results = []
def export(name, solids, material, desc):
    comp = cq.Compound.makeCompound(solids)
    wp = cq.Workplane("XY").add(comp)
    sp = os.path.join(ROOT, "step", name + ".step"); tp = os.path.join(ROOT, "stl", name + ".stl")
    cq.exporters.export(wp, sp); cq.exporters.export(wp, tp)
    back = cq.importers.importStep(sp); bb = comp.BoundingBox(); bb2 = back.val().BoundingBox()
    vol = sum(s.Volume() for s in solids); mass = vol * 1e-9 * RHO[material]
    ok = abs(bb2.xlen - bb.xlen) < 1.0 and abs(bb2.zlen - bb.zlen) < 1.0
    r = {"name": name, "desc": desc, "material": material, "n_solids": len(solids),
         "bbox_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
         "volume_m3": round(vol * 1e-9, 5), "mass_kg": round(mass, 1), "step_reopen_ok": bool(ok),
         "step_bytes": os.path.getsize(sp), "stl_bytes": os.path.getsize(tp)}
    results.append(r); print(name, "mass", round(mass, 1), "reopen", ok); return r

for p in PARTS:
    export(p["name"], p["solids"], p["material"], p["desc"])

# ---- WOBBLER subassembly: housing/bearing/table/yoke/flange stacked ----
wob = []
wob += [s.translate(cq.Vector(0, 0, -880)) for s in []]  # placeholder no-op
for s in P.w3_yoke_housing(): wob.append(s.translate(cq.Vector(0, 0, 880)))
for s in P.w1_slew_bearing(): wob.append(s.translate(cq.Vector(0, 0, 80)))
for s in P.w2_table_drive(): wob.append(s.translate(cq.Vector(0, 0, 80)))
for sx in (-1250, 1250):
    for s in P.w3_tilt_bearings(): wob.append(s.translate(cq.Vector(sx, 0, 2880)))
for s in P.w4_top_flange(): wob.append(s.translate(cq.Vector(0, 0, 2880)))
export("WOBBLER_SUBASSEMBLY", wob, "steel",
       "Wobbler subassembly: sectioned housing + slew bearing + table/drive + yoke/cross-shaft + tilt bearings + copper-Z top flange")

# ---- CRADLE subassembly: frame + feet + 16 saddles/ring x 3 rings ----
crad = list(P.c1_base_frame())
saddle_solids, headz = P.c2_saddle()
saddle_top = headz - 120.0  # conforming contact datum approx (head top centre)
H = D["ring_centre_H"] + D["beam"]
n_saddles = 0; n_cells = 0
for ring, R in RING_RADII.items():
    tubeR = D["tube_R"][ring]
    for i in range(SADDLES_PER_RING):
        # lower arc stations: -80..+80 deg from bottom, in ring plane.
        # Ring planes: X ring in XZ? Use horizontal footprint: saddles around
        # circle radius R in plan, head top touching ring underside.
        a = math.radians(-80 + i * (160.0 / (SADDLES_PER_RING - 1)))
        x = R * math.sin(a); y = 0.0
        # place rings side by side along Y: X at y=-16000, Y at y=0, COPPER at y=+16000 offsets in plan
        yoff = {"X": -15000.0, "Y": 0.0, "COPPER": 15000.0}[ring]
        zcontact = H - R * math.cos(a) - 0  # underside follows circle (centre H, bottom at H-R)
        zoff = zcontact - saddle_top + 360  # jack/foot datum: saddle origin sits on frame top via jack ext
        for s in saddle_solids:
            crad.append(s.translate(cq.Vector(x, yoff, D["beam"] + zoff - 360)))
        n_saddles += 1; n_cells += 1
for (fx, fy) in [(22000, 22000), (22000, -22000), (-22000, 22000), (-22000, -22000),
                 (22000, 0), (-22000, 0), (0, 22000), (0, -22000)]:
    for s in P.c3_levelling_foot():
        crad.append(s.translate(cq.Vector(fx, fy, -910)))
export("CRADLE_SUBASSEMBLY", crad, "steel",
       f"Cradle subassembly: 48 m base frame + 8 levelling feet + {n_saddles} saddle stations (16/ring x 3 rings) each with modelled load cell")

json.dump({"parts": results, "n_saddles_total": n_saddles, "n_loadcells": n_cells},
          open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print("DONE", len(results))
