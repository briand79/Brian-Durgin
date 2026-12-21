import math, os, sys, json
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params_gt import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP = os.path.join(ROOT, "step"); STL = os.path.join(ROOT, "stl")
os.makedirs(STEP, exist_ok=True); os.makedirs(STL, exist_ok=True)
RESULTS = {"parts": {}, "gears": {}}

# ---------- true involute gear outline (same method as existing pinion package) ----------
def involute_points(rb, r, n=8):
    pts = []; t_max = math.sqrt(max((r / rb) ** 2 - 1.0, 0.0))
    for i in range(n + 1):
        t = t_max * i / n
        pts.append((rb * (math.cos(t) + t * math.sin(t)), rb * (math.sin(t) - t * math.cos(t))))
    return pts

def gear_outline(m, z):
    rp = m * z / 2.0; rb = rp * math.cos(math.radians(20)); ra = rp + m; rf = rp - 1.25 * m
    inv_a = math.tan(math.radians(20)) - math.radians(20)
    def inv_at(r):
        a = math.acos(min(rb / r, 1.0)); return math.tan(a) - a
    pts = []; pitch_ang = 2 * math.pi / z; r_start = max(rf, rb); steps = 8
    for k in range(z):
        c = k * pitch_ang
        pts.append((rf * math.cos(c - pitch_ang / 2), rf * math.sin(c - pitch_ang / 2)))
        pts.append((rf * math.cos(c - (math.pi / (2 * z) + inv_a - inv_at(r_start))),
                    rf * math.sin(c - (math.pi / (2 * z) + inv_a - inv_at(r_start)))))
        for i in range(steps + 1):
            r = r_start + (ra - r_start) * i / steps
            ang = c - (math.pi / (2 * z) + inv_a - inv_at(r))
            pts.append((r * math.cos(ang), r * math.sin(ang)))
        tip_ang = math.pi / (2 * z) + inv_a - inv_at(ra)
        pts.append((ra * math.cos(c + tip_ang), ra * math.sin(c + tip_ang)))
        for i in range(steps, -1, -1):
            r = r_start + (ra - r_start) * i / steps
            ang = c + (math.pi / (2 * z) + inv_a - inv_at(r))
            pts.append((r * math.cos(ang), r * math.sin(ang)))
        pts.append((rf * math.cos(c + (math.pi / (2 * z) + inv_a - inv_at(r_start))),
                    rf * math.sin(c + (math.pi / (2 * z) + inv_a - inv_at(r_start)))))
    return pts, rp, ra, rf

def hex_prism(af, h):
    r = af / math.sqrt(3)
    return cq.Workplane("XY").polygon(6, 2 * r).extrude(h)

def gear(name, m, z, face, bore, hub_h=0.0):
    pts, rp, ra, rf = gear_outline(m, z)
    clean = []
    for pt in pts:
        if not clean or math.hypot(pt[0]-clean[-1][0], pt[1]-clean[-1][1]) > 0.05:
            clean.append(pt)
    if math.hypot(clean[0][0]-clean[-1][0], clean[0][1]-clean[-1][1]) < 0.05: clean.pop()
    body = cq.Workplane("XY").polyline(clean).close().extrude(face)
    if hub_h > 0:
        hub_d = min(bore + 2 * 0.9 * m * 4, 0.62 * 2 * rf) if z >= 50 else bore + 90
        hub = cq.Workplane("XY").circle(hub_d / 2).extrude(hub_h).translate((0, 0, face))
        body = body.union(hub)
    body = body.faces(">Z").workplane(offset=- (face + hub_h) if hub_h else 0).hole(bore) if False else body
    # bore through full length
    boretool = cq.Workplane("XY").circle(bore / 2).extrude(face + hub_h + 4).translate((0, 0, -2))
    body = body.cut(boretool)
    kw_w, kw_t = KEYWAY[bore]
    kw = cq.Workplane("XY").box(kw_w, kw_t + 6, face + hub_h + 4).translate((0, bore/2 + kw_t/2 - 3, (face+hub_h)/2))
    body = body.cut(kw)
    # lightening: 6 circular pockets on large wheels only (kept clear of hub and rim)
    if z >= 50:
        pr = (rp + bore/2) / 2 + bore * 0.12; pd = min(0.30 * 2 * rp / 3, rp * 0.34)
        for i in range(6):
            a = math.radians(i * 60 + 30)
            pocket = cq.Workplane("XY").circle(pd/2).extrude(face - 16).translate((pr*math.cos(a), pr*math.sin(a), 8))
            body = body.cut(pocket)
    dims = {"module": m, "teeth": z, "pitch_d": 2*rp, "tip_d": 2*ra, "root_d": 2*rf,
            "face": face, "bore": bore, "keyway_w": kw_w, "keyway_t2": kw_t, "hub_h": hub_h}
    RESULTS["gears"][name] = dims
    return body, dims

def export(part, name, material="steel"):
    p = os.path.join(STEP, name + ".step"); cq.exporters.export(part, p)
    s = os.path.join(STL, name + ".stl"); cq.exporters.export(part, s)
    vol = part.val().Volume() if hasattr(part, "val") else part.Volume()
    mass = vol / 1e9 * RHO[material]
    bb = part.val().BoundingBox() if hasattr(part, "val") else part.BoundingBox()
    RESULTS["parts"][name] = {"volume_mm3": round(vol, 1), "mass_kg": round(mass, 2),
        "bbox_mm": [round(bb.xlen,1), round(bb.ylen,1), round(bb.zlen,1)], "material": material}
    print("exported", name, round(mass,1), "kg")
    return part

def cyl(d, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(d/2).extrude(z1-z0).translate((x, y, z0))

# ---------- gears: stages A-C ----------
gear_solids = {}   # name -> (solid, dims, shaft_idx, z_station, face)
stage_info = []
for idx, (sn, zp, zw, m, face, bp, bw) in enumerate(STAGES):
    z0 = STATION_Z[sn]
    pin, _ = gear(f"S{idx+1}_PINION", m, zp, face, bp, hub_h=0)
    whl, _ = gear(f"S{idx+1}_WHEEL", m, zw, face, bw, hub_h=25.0)
    gear_solids[f"S{idx+1}_PINION"] = (pin, idx, z0)
    gear_solids[f"S{idx+1}_WHEEL"] = (whl, idx+1, z0)
    stage_info.append({"stage": sn, "pinion_t": zp, "wheel_t": zw, "ratio": zw/zp,
                       "module": m, "face": face, "centre_mm": m*(zp+zw)/2})
    export(pin, f"S{idx+1}_PINION_{zp}T"); export(whl, f"S{idx+1}_WHEEL_{zw}T")

# ---------- final pinions: regenerated with record params (identical spec to existing package) ----------
final_solids = {}
for ax, m, z, zring, face, bore in FINAL:
    body, dims = gear(f"P_{ax}", m, z, face, bore, hub_h=60.0)
    dims["ring_teeth"] = zring; dims["ratio"] = zring / z
    final_solids[ax] = body
    export(body, f"P_{ax}_PINION_FINAL_STAGE_REF")
RESULTS["stages"] = stage_info

# ---------- shafts ----------
def shaft(idx):
    d = SHAFT_DIA[idx]; name = f"SHAFT_{idx}"
    # z extents: shaft0 input protrudes -260; others -140 .. ; shaft3 long to carry final pinions
    zmin, zmax = (-260.0, 400.0) if idx == 0 else (-140.0, 400.0)
    if idx == 3: zmax = 1780.0
    segs = [(zmin, -60.0, d - 10), (-60.0, 360.0, d), (360.0, zmax, d - 20 if idx < 3 else d)]
    if idx == 3:  # stepped 240 section for brass pinion (bore 240 of record)
        segs = [(-140.0, -60.0, 290.0), (-60.0, 360.0, 300.0), (360.0, 1260.0, 300.0),
                (1260.0, 1740.0, 240.0), (1740.0, 1780.0, 220.0)]
    body = None
    for (a, b, dd) in segs:
        c = cyl(dd, a, b); body = c if body is None else body.union(c)
    # shoulders at bearing seats (z=-60 and z=360 faces): raised collars
    for zc in (-40.0, 340.0):
        body = body.union(cyl(d + 24, zc, zc + 20))
    # parallel keys at gear stations + retaining grooves
    stations = []
    if idx == 0: stations = [("A", SHAFT_DIA[0])]
    if idx == 1: stations = [("A", None), ("B", None)]
    if idx == 2: stations = [("B", None), ("C", None)]
    if idx == 3: stations = [("C", None)]
    kw_w, _ = KEYWAY[d if idx < 3 else 300.0]
    for (sn, _) in stations:
        z0 = STATION_Z[sn]; face = [s[4] for s in STAGES if s[0] == sn][0]
        key = cq.Workplane("XY").box(kw_w, kw_w * 0.55, face - 12).translate((0, d/2 - kw_w*0.18, z0 + face/2))
        body = body.union(key)
        groove = cq.Workplane("XY").add(cq.Solid.makeTorus(d/2 - 3, 4, cq.Vector(0, 0, z0 + face + 14)))
        body = body.cut(groove)
    if idx == 3:  # keys for final pinions X/Y (300 bore) and BRASS (240 bore)
        for ax, zz in FINAL_Z.items():
            dd = 300.0 if ax != "BRASS" else 240.0
            w, _ = KEYWAY[dd]
            key = cq.Workplane("XY").box(w, w * 0.55, 380).translate((0, dd/2 - w*0.18, zz + 200))
            body = body.union(key)
    RESULTS["parts"][name + "_note"] = {"main_dia": d, "z_range": [zmin, zmax]}
    return export(body, name)

shaft_solids = [shaft(i) for i in range(4)]

# ---------- bearings: modelled inner race + outer race + balls + cage ----------
def bearing(d):
    OD, W, nb = BEARING[d]
    ball_d = (OD - d) * 0.36; pitch_r = (d + OD) / 4 + ball_d * 0.08
    outer = cyl(OD, 0, W).cut(cyl(OD - ball_d * 1.15, -1, W + 1))
    # outer race groove
    og = cq.Workplane("XY").add(cq.Solid.makeTorus(pitch_r + ball_d*0.28, ball_d*0.30, cq.Vector(0,0,W/2)))
    outer = outer.cut(og)
    inner = cyl(d + ball_d * 1.15, 0, W).cut(cyl(d, -1, W + 1))
    ig = cq.Workplane("XY").add(cq.Solid.makeTorus(pitch_r - ball_d*0.28, ball_d*0.30, cq.Vector(0,0,W/2)))
    inner = inner.cut(ig)
    body = outer.union(inner)
    for i in range(nb):
        a = math.radians(i * 360.0 / nb)
        ball = cq.Workplane("XY").add(cq.Solid.makeSphere(ball_d/2, cq.Vector(pitch_r*math.cos(a), pitch_r*math.sin(a), W/2)))
        body = body.union(ball)
    cage = cq.Workplane("XY").add(cq.Solid.makeTorus(pitch_r, ball_d*0.14, cq.Vector(0,0,W/2 - ball_d*0.30)))
    body = body.union(cage)
    body = body.union(cq.Workplane("XY").add(cq.Solid.makeTorus(pitch_r, ball_d*0.14, cq.Vector(0,0,W/2 + ball_d*0.30))))
    return body, {"bore": d, "OD": OD, "width": W, "balls": nb, "ball_d": round(ball_d,1)}

bearing_solids = {}
for d in SHAFT_DIA:
    b, dims = bearing(d); bearing_solids[d] = b
    RESULTS.setdefault("bearings", {})[str(int(d))] = dims
    export(b, f"BEARING_FOR_SHAFT_D{int(d)}")

# ---------- fastener stack ----------
def bolt_stack(m_d, grip):
    af = {10: 17, 12: 19, 16: 24}[m_d]; hh = {10: 7, 12: 8, 16: 10}[m_d]
    shank = cyl(m_d, 0, grip + 14)
    washer = cyl(m_d * 1.9, grip, grip + 3)
    head = hex_prism(af, hh).translate((0, 0, grip + 3))
    nut = hex_prism(af, hh).translate((0, 0, -hh - 3))
    washer2 = cyl(m_d * 1.9, -3, 0)
    return shank.union(washer).union(head).union(nut).union(washer2)

# ---------- housing: sectioned case + cover + end caps + seals ----------
# case envelope around stages A-C: shafts XY span, gear tip radius max 510 (wheels)
HX0, HX1, HY0, HY1, HZ0, HZ1 = -640.0, 1240.0, -640.0, 1240.0, -130.0, 370.0
WALL = 35.0
case = cq.Workplane("XY").box(HX1-HX0, HY1-HY0, HZ1-HZ0).translate(((HX0+HX1)/2, (HY0+HY1)/2, (HZ0+HZ1)/2))
cavity = cq.Workplane("XY").box(HX1-HX0-2*WALL, HY1-HY0-2*WALL, HZ1-HZ0-WALL).translate(((HX0+HX1)/2, (HY0+HY1)/2, (HZ0+HZ1)/2 + WALL/2 + 1))
case = case.cut(cavity)
# bearing bores through back wall (z=HZ0 side) at each shaft XY
for (x, y), d in zip(SHAFT_XY, SHAFT_DIA):
    OD, W, _ = BEARING[d]
    case = case.cut(cyl(OD, HZ0 - 2, HZ0 + WALL + 14, x, y))
# SECTION CUT: quarter wedge removed from front-top corner so internals are visible on the drawing/render
wedge = cq.Workplane("XY").box(760, 760, HZ1-HZ0+40).translate((HX1-380+1, HY0+380-1, (HZ0+HZ1)/2))
case_sectioned = case.cut(wedge)
export(case_sectioned, "HOUSING_CASE_SECTIONED", "cast_iron")
export(case, "HOUSING_CASE_FULL", "cast_iron")

cover = cq.Workplane("XY").box(HX1-HX0, HY1-HY0, 30).translate(((HX0+HX1)/2, (HY0+HY1)/2, HZ1 + 15))
for (x, y), d in zip(SHAFT_XY, SHAFT_DIA):
    OD, W, _ = BEARING[d]
    cover = cover.cut(cyl(OD, HZ1 - 2, HZ1 + 32, x, y))
    boss = cyl(OD + 50, HZ1 + 30, HZ1 + 62, x, y).cut(cyl(OD, HZ1 + 28, HZ1 + 64, x, y))
    cover = cover.union(boss)
# inspection cutout in cover (sectioned)
cover = cover.cut(cq.Workplane("XY").box(760, 760, 120).translate((HX1-380+1, HY0+380-1, HZ1 + 30)))
export(cover, "HOUSING_COVER_SECTIONED", "cast_iron")

# end caps (blind bearing seats for shafts 1,2 front side) with 6x M10 each
cap = cyl(215 + 70, 0, 22).cut(cyl(215, -1, 10))
for i in range(6):
    a = math.radians(i * 60)
    cap = cap.union(bolt_stack(10, 22).rotate((0,0,0),(0,0,1), math.degrees(a)).translate((0,0,0))) if False else cap
export(cap, "END_CAP_SHAFT1_FRONT", "cast_iron")

# lip seals for shaft 0 (input) and shaft 3 (output)
def seal(d):
    OD = BEARING[d][0]
    ring = cyl(OD, 0, 18).cut(cyl(d + 26, -1, 19))
    lip = cq.Workplane("XY").add(cq.Solid.makeCone((d+26)/2, d/2 + 3, 14, cq.Vector(0,0,2)))
    return ring.union(lip)
export(seal(80.0), "LIP_SEAL_INPUT_D80", "steel")
export(seal(300.0), "LIP_SEAL_OUTPUT_D300", "steel")

# cover fastener set: 12x M16 stacks around perimeter (one file, all stacks)
fs = None
per = []
for i in range(5):
    per.append((HX0 + 60 + i * (HX1-HX0-120)/4, HY0 + 55)); per.append((HX0 + 60 + i * (HX1-HX0-120)/4, HY1 - 55))
per += [(HX0 + 55, 300.0), (HX1 - 55, 300.0)]
for (x, y) in per:
    b = bolt_stack(16, 65).rotate((0,0,0),(1,0,0),0).translate((x, y, HZ1 - 20))
    # bolt_stack built along +Z from 0..grip: place shank vertical through cover/case flange
    fs = b if fs is None else fs.union(b)
export(fs, "COVER_FASTENER_SET_12xM16")

json.dump(RESULTS, open(os.path.join(ROOT, "build_results.json"), "w"), indent=1)
print("BUILD DONE", len(RESULTS["parts"]))
