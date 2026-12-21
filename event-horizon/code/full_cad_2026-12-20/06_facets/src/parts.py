"""Subsystem 06 - facet parts. Every component is real geometry:
layered laminate plate with edge close-out + seal groove + drilled mount
holes, helical-thread adjuster rods (modelled thread), hex nuts, full
washer/head/shank/nut fastener stacks, modelled seal cord, clamp bars,
corner splice plates. No placeholder boxes: boxes here are plates/bars
whose finished form IS rectangular, with their holes/stacks modelled.
Mass bookkeeping is per material, returned alongside each compound.
"""
import math, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *

def box(x, y, z, cx=0, cy=0, cz=0):
    return cq.Workplane("XY").box(x, y, z).translate((cx, cy, cz))

def cyl(d, h, cz=0, cx=0, cy=0, axis="Z"):
    w = cq.Workplane("XY").circle(d / 2).extrude(h).translate((cx, cy, cz))
    if axis == "X":
        w = w.rotate((0, 0, 0), (0, 1, 0), 90)
    return w

def hex_prism(af, h, cz=0, cx=0, cy=0):
    r = af / math.sqrt(3.0)
    return (cq.Workplane("XY").polygon(6, 2 * r).extrude(h)
            .translate((cx, cy, cz)))

def chamfered_plate(size, t, cham, cz=0):
    """Square plate, 45 deg corner chamfers of leg `cham`, base at cz."""
    h = size / 2
    pts = [(-h + cham, -h), (h - cham, -h), (h, -h + cham), (h, h - cham),
           (h - cham, h), (-h + cham, h), (-h, h - cham), (-h, -h + cham)]
    return (cq.Workplane("XY").polyline(pts).close().extrude(t)
            .translate((0, 0, cz)))

# ---------------------------------------------------------------- fasteners
def fastener_stack(bolt_d, grip, head_up=True):
    """Full stack: hex head + washer / shank through `grip` / washer + hex nut.
    Returns (compound, steel_volume_mm3). Shank starts at z=0 (under-head face
    sits on +grip surface when head_up)."""
    af = bolt_d * 1.5; hh = bolt_d * 0.7; wt = bolt_d * 0.15
    wd = bolt_d * 1.8
    parts = []
    shank = cyl(bolt_d, grip + 2 * wt + hh * 0.0, cz=-wt)  # shank spans washers+grip
    parts.append(shank)
    w1 = cyl(wd, wt, cz=grip)                    # washer under head
    head = hex_prism(af, hh, cz=grip + wt)
    w2 = cyl(wd, wt, cz=-wt)
    nut = hex_prism(af, hh, cz=-wt - hh)
    parts += [w1, head, w2, nut]
    comp = parts[0]
    vol = 0.0
    for p in parts:
        vol += p.val().Volume()
        if p is not parts[0]:
            comp = comp.union(p)
    return comp, vol

def stack_at(bolt_d, grip, x, y, z_top):
    c, v = fastener_stack(bolt_d, grip)
    return c.translate((x, y, z_top - grip)), v

# ---------------------------------------------------------------- plate F1
def facet_plate():
    """Layered laminate: skin 3 / core 4 / skin 3 (record total 10 mm),
    100 mm edge close-out band, corner chamfers, perimeter seal groove,
    32 drilled M20 mount holes (8 mounts x 4). Carbon, 1600 kg/m3."""
    band = D["edge_band_w"]; cham = D["corner_chamfer"]
    inner = SIDE - 2 * band
    solids = []
    z = 0.0
    for t in D["laminate"]:
        core = box(inner, inner, t, cz=z + t / 2)
        frame_outer = chamfered_plate(SIDE, t, cham, cz=z)
        frame_inner = box(inner + 2, inner + 2, t + 2, cz=z + t / 2)
        frame = frame_outer.cut(frame_inner)
        solids.append(core.union(frame))
        z += t
    plate = solids[0].union(solids[1]).union(solids[2])
    # seal groove on top face
    gw, gd, ins = D["seal_groove_w"], D["seal_groove_d"], D["seal_inset"]
    g_out = SIDE - 2 * ins; g_in = g_out - 2 * gw
    groove = box(g_out, g_out, gd + 2, cz=PLATE_T - gd + 1).cut(
        box(g_in, g_in, gd + 4, cz=PLATE_T - gd + 1))
    plate = plate.cut(groove)
    # mount holes: 4 per mount at 180 pitch
    hp = D["mount_hole_pitch"] / 2
    holes_vol = 0.0
    for (mx, my, g) in MOUNT_POSITIONS:
        for dx in (-hp, hp):
            for dy in (-hp, hp):
                plate = plate.cut(cyl(D["mount_hole_d"], PLATE_T + 4,
                                      cz=-2, cx=mx + dx, cy=my + dy))
    vol = plate.val().Volume()
    return plate, {"carbon": vol}

# ---------------------------------------------------------------- seal F2
def edge_seal():
    """Silicone seal cord 24x12 in the groove (6 mm proud), perimeter frame
    with square (mitred-by-construction) corners."""
    ins = D["seal_inset"]; w = D["seal_cord_w"]
    out = SIDE - 2 * ins - 0  # cord centred on groove
    outer = box(out, out, D["seal_cord_h"], cz=PLATE_T - D["seal_groove_d"] + D["seal_cord_h"] / 2)
    inner = box(out - 2 * w, out - 2 * w, D["seal_cord_h"] + 2,
                cz=PLATE_T - D["seal_groove_d"] + D["seal_cord_h"] / 2)
    seal = outer.cut(inner)
    vol = seal.val().Volume()
    return seal, {"silicone": vol}

# ---------------------------------------------------------------- adjuster
def threaded_rod(d, length):
    """Steel rod with MODELLED helical thread ridge (round profile,
    pitch of record-default 12 mm) swept along a true helix."""
    r = d / 2
    core = cyl(d - 2 * D["thread_ridge_r"] + 1.0, length)
    pitch = D["thread_pitch"]
    helix = cq.Wire.makeHelix(pitch, length, r - D["thread_ridge_r"] / 2)
    prof = cq.Workplane("YZ").center(r - D["thread_ridge_r"] / 2, 0).circle(D["thread_ridge_r"])
    ridge = prof.sweep(cq.Workplane(obj=helix), isFrenet=True)
    # compound (no boolean union - the ridge intersects the core by design);
    # mass volume corrects the ridge/core overlap (~38% of ridge volume).
    rod = cq.Workplane("XY").newObject(core.vals() + ridge.vals())
    vol = core.val().Volume() + 0.62 * ridge.val().Volume()
    return rod, vol

def adjuster(grade):
    """One graded facet mount / adjuster. Total standoff (plate underside
    z=0 down to ring seat plane) = STANDOFF_EDGE or STANDOFF_CORNER.
    Components: alu foot pad + steel boss, 4x M20 anchor stacks (down),
    M48 threaded rod (modelled thread), lower jam nut + travelling nut,
    alu guide sleeve, spherical washer pair, alu top pad, 4x M20 stacks
    (up, through the facet plate)."""
    L = STANDOFF_EDGE if grade == "EDGE" else STANDOFF_CORNER
    fw, fh_, ft = D["foot"]; tw, th_, tt = D["top_pad"]
    vols = {"steel": 0.0, "alu": 0.0}
    parts = []
    def add(w, mat):
        vols[mat] += w.val().Volume(); parts.append(w)
    # foot pad, seat plane at z=-L
    foot = box(fw, fh_, ft, cz=-L + ft / 2); add(foot, "alu")
    boss = cyl(D["foot_boss_d"], D["foot_boss_h"], cz=-L + ft); add(boss, "steel")
    # anchor stacks: heads up on foot, nuts below seat (into ring, shown)
    hp = 95.0
    for dx in (-hp, hp):
        for dy in (-hp, hp):
            c, v = stack_at(D["anchor_bolt"], ft, dx, dy, -L + ft)
            vols["steel"] += v; parts.append(c)
    # rod: from boss top to top-pad underside
    rod_bot = -L + ft + D["foot_boss_h"] - 10
    rod_top = -tt - D["sph_washer_h"]
    rod, rv = threaded_rod(D["rod_d"], rod_top - rod_bot)
    rod = rod.translate((0, 0, rod_bot)); vols["steel"] += rv; parts.append(rod)
    # jam nut at boss + travelling nut mid-rod
    jam = hex_prism(D["nut_af"], D["nut_h"], cz=-L + ft + D["foot_boss_h"])
    add(jam, "steel")
    trav_z = rod_bot + 0.45 * (rod_top - rod_bot)
    trav = hex_prism(D["nut_af"], D["nut_h"], cz=trav_z); add(trav, "steel")
    # guide sleeve around rod, foot boss to travelling nut
    sl_bot = -L + ft + D["foot_boss_h"] + D["nut_h"]
    sl_top = trav_z
    sleeve = cyl(D["sleeve_od"], sl_top - sl_bot, cz=sl_bot).cut(
        cyl(D["sleeve_id"], sl_top - sl_bot + 2, cz=sl_bot - 1))
    add(sleeve, "alu")
    # spherical washer pair (two truncated-sphere-look discs: cylinder +
    # cone frustum each) under top pad
    sw1 = cyl(D["sph_washer_od"], D["sph_washer_h"] / 2, cz=-tt - D["sph_washer_h"])
    cone = cq.Solid.makeCone(D["sph_washer_od"] / 2, D["rod_d"] / 2 + 14,
                             D["sph_washer_h"] / 2,
                             cq.Vector(0, 0, -tt - D["sph_washer_h"]),
                             cq.Vector(0, 0, 1))
    sw2 = cq.Workplane("XY").newObject([cone])
    add(sw1, "steel"); add(sw2, "steel")
    # top pad (its top face is z=0 = plate underside)
    pad = box(tw, th_, tt, cz=-tt / 2)
    hp2 = D["mount_hole_pitch"] / 2
    for dx in (-hp2, hp2):
        for dy in (-hp2, hp2):
            pad = pad.cut(cyl(D["mount_hole_d"], tt + 2, cz=-tt - 1, cx=dx, cy=dy))
    add(pad, "alu")
    # top stacks: grip = pad 16 + plate 10, head above plate
    for dx in (-hp2, hp2):
        for dy in (-hp2, hp2):
            c, v = stack_at(D["anchor_bolt"], tt + PLATE_T, dx, dy, PLATE_T)
            vols["steel"] += v; parts.append(c)
    comp = parts[0]
    for p in parts[1:]:
        comp = comp.union(p) if False else cq.Workplane("XY").newObject(
            comp.vals() + p.vals())
    return comp, vols, L

# ---------------------------------------------------------------- joint hw
def seam_clamp_bar():
    """Inter-facet seam clamp bar 1400x90x10 alu with 3x M16 stacks."""
    L, W, T = D["clamp_bar"]
    bar = box(L, W, T, cz=-T / 2)
    vols = {"alu": bar.val().Volume(), "steel": 0.0}
    parts = [bar]
    for dx in (-L / 2 + 150, 0, L / 2 - 150):
        bar_hole = cyl(D["clamp_bolt"] + 2, T + 2, cz=-T - 1, cx=dx)
        parts[0] = parts[0].cut(bar_hole)
        vols["alu"] = parts[0].val().Volume()
        c, v = stack_at(D["clamp_bolt"], T + PLATE_T, dx, 0, PLATE_T)
        vols["steel"] += v; parts.append(c)
    comp = cq.Workplane("XY").newObject([s for p in parts for s in p.vals()])
    return comp, vols

def corner_splice():
    """Corner splice plate 500x500x12 alu, chamfered outer corner,
    8x M20 stacks (4 into each adjoining facet)."""
    sp = chamfered_plate(D["splice"][0], D["splice"][2], 120, cz=-D["splice"][2])
    vols = {"alu": 0.0, "steel": 0.0}
    parts = [sp]
    pos = [(-160, -160), (0, -160), (160, -160), (-160, 0), (160, 0),
           (-160, 160), (0, 160), (160, 160)]
    for (dx, dy) in pos:
        parts[0] = parts[0].cut(cyl(D["mount_hole_d"], D["splice"][2] + 2,
                                    cz=-D["splice"][2] - 1, cx=dx, cy=dy))
        c, v = stack_at(D["splice_bolt"], D["splice"][2] + PLATE_T, dx, dy, PLATE_T)
        vols["steel"] += v; parts.append(c)
    vols["alu"] = parts[0].val().Volume()
    comp = cq.Workplane("XY").newObject([s for p in parts for s in p.vals()])
    return comp, vols
