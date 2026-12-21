import math, os, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params_z import *

def bolt_stack(d, grip, af, head_h, nut_h):
    washer_t = max(3.0, 0.15 * d)
    solids = []
    solids.append(cq.Workplane("XY").circle(0.9 * af).extrude(washer_t).translate((0, 0, -washer_t)).val())
    solids.append(cq.Workplane("XY").polygon(6, af / math.sqrt(3.0)).extrude(head_h).translate((0, 0, -washer_t - head_h)).val())
    solids.append(cq.Workplane("XY").circle(d / 2).extrude(grip + nut_h + 0.3 * d).translate((0, 0, -0.15 * d)).val())
    solids.append(cq.Workplane("XY").circle(0.9 * af).extrude(washer_t).translate((0, 0, grip)).val())
    solids.append(cq.Workplane("XY").polygon(6, af / math.sqrt(3.0)).extrude(nut_h).translate((0, 0, grip + washer_t)).val())
    return solids

def arc_layer(r0, r1, axial, span_deg):
    """Arc segment layer: profile (r, axial-y) revolved about Y axis, centred on +X
    (revolve -span/2..+span/2), then rotated so ring axis Y -> Z (ring in XY plane)."""
    prof = (cq.Workplane("XY").moveTo(r0, -axial / 2).lineTo(r1, -axial / 2)
            .lineTo(r1, axial / 2).lineTo(r0, axial / 2).close())
    body = prof.revolve(span_deg, (0, 0, 0), (0, 1, 0))
    body = body.rotate((0, 0, 0), (0, 1, 0), -span_deg / 2)
    body = body.rotate((0, 0, 0), (1, 0, 0), 90)
    return body.val()

def rot_stack(solids, axis, ang, loc):
    out = []
    for s in solids:
        out.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(*axis), ang).translate(cq.Vector(*loc)))
    return out

# ---------------- Z1 conductor segment (layered) ----------------
def z1_segment():
    sp = D["seg_span_deg"]
    solids = []  # (solid, material)
    solids.append((arc_layer(*D["composite_r"], D["composite_axial"], sp), "composite"))
    solids.append((arc_layer(*D["copper_r"], D["copper_axial"], sp), "copper"))
    solids.append((arc_layer(D["copper_r"][1], R_OUT, D["copper_axial"], sp), "silver"))
    # silver axial cap plates (wrap conductor+clad on both axial faces)
    for sgn in (1, -1):
        cap = arc_layer(D["copper_r"][0], R_OUT, D["silver_cap_t"], sp)
        cap = cap.translate(cq.Vector(0, 0, sgn * (D["copper_axial"] / 2 + D["silver_cap_t"] / 2)))
        solids.append((cap, "silver"))
    # coolant channel: circumferential groove cut into both copper axial faces,
    # sealed by the silver caps (DEFAULT feature, drawn on section)
    seg = cq.Workplane("XY").add(solids[1][0])
    for sgn in (1, -1):
        ch_r0 = (D["copper_r"][0] + D["copper_r"][1]) / 2 - D["channel_w"] / 2
        ch = arc_layer(ch_r0, ch_r0 + D["channel_w"], D["channel_depth"] + 2, sp + 0.2)
        ch = ch.translate(cq.Vector(0, 0, sgn * (D["copper_axial"] / 2 - D["channel_depth"] / 2)))
        seg = seg.cut(cq.Workplane("XY").add(ch))
    solids[1] = (seg.val(), "copper")
    # silver end contact plates on both segment end faces (splice prep, DEFAULT t3)
    for sgn in (1, -1):
        a = math.radians(sgn * sp / 2)
        rm = (D["copper_r"][0] + D["copper_r"][1]) / 2
        cx, cy = rm * math.cos(a), rm * math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)   # tangent dir
        plate = (cq.Workplane("XY").box(D["copper_r"][1] - D["copper_r"][0], D["end_plate_t"],
                                        D["copper_axial"])
                 .translate((rm, 0, 0)).rotate((0, 0, 0), (0, 0, 1), math.degrees(a)))
        # box axes: x=radial width, y=thickness(tangent), z=axial - rotated into place
        solids.append((plate.val(), "silver"))
    return solids

def bead_prism(length, dx, dz, leg=12):
    """Triangular braze/fillet bead: right-triangle cross-section in the X-Z
    plane with legs dx*leg (radial) and dz*leg (axial), length along Y (tangent),
    centred on Y=0, corner at local origin."""
    p = (cq.Workplane("XY").polyline([(0, 0), (dx * leg, 0), (0, -dz * leg)]).close()
         .extrude(length).rotate((0, 0, 0), (1, 0, 0), -90).translate((0, -length / 2, 0)))
    return p.val()

# ---------------- Z2 segment splice joint ----------------
# Local frame: X = radial (origin at ring centreline R12500 -> x_local = R-12500),
#              Y = tangent, Z = axial. Joint centred at splice plane.
def z2_splice():
    solids = []
    rm_loc = (D["r_in"] + R_OUT) / 2 - R_CL      # -80 : radial centre of section
    sec_r, sec_a = R_OUT - D["r_in"], D["axial_total"]   # 1240 x 1200 section
    # silver contact shim between flange faces (conductor zone)
    shim = cq.Workplane("XY").box(D["copper_r"][1] - D["copper_r"][0], 4,
                                  D["copper_axial"]).translate(((D["copper_r"][0] + D["copper_r"][1]) / 2 - R_CL, 0, 0))
    solids.append((shim.val(), "silver"))
    # two copper end-flange plates, brazed to segment ends
    for sgn in (1, -1):
        fl = cq.Workplane("XY").box(sec_r, 40, sec_a).translate((rm_loc, sgn * 22, 0))
        solids.append((fl.val(), "copper"))
    # 8x M24 stacks along tangent (Y) through both flanges + shim, grip 84
    for ry in (-450, -150, 150, 450):
        for zz in (-400, 400):
            for s in rot_stack(bolt_stack(24, 84, 36, 21, 21), (1, 0, 0), -90,
                               (ry - 80, -42, zz)):
                solids.append((s, "steel"))
    # outer bridge strap (silver-clad copper): plate + silver skin + braze beads + 8x M16 radial
    strap_x = R_OUT - R_CL                        # 540 local (outer face)
    strap = cq.Workplane("XY").box(56, 520, 940).translate((strap_x + 28, 0, 0))
    solids.append((strap.val(), "copper"))
    skin = cq.Workplane("XY").box(8, 520, 940).translate((strap_x + 56 + 4, 0, 0))
    solids.append((skin.val(), "silver"))
    for sgn in (1, -1):  # braze beads a12 at all four long strap corners
        solids.append((bead_prism(520, 1, -sgn).translate(cq.Vector(strap_x, 0, sgn * 470)), "silver"))
        solids.append((bead_prism(520, -1, -sgn).translate(cq.Vector(strap_x + 56, 0, sgn * 470)), "silver"))
    for yy in (-180, 180):
        for zz in (-300, -100, 100, 300):
            for s in rot_stack(bolt_stack(16, 56, 24, 14, 14), (0, 1, 0), 90,
                               (strap_x - 6, yy, zz)):
                solids.append((s, "steel"))
    # inner bridge strap + beads + 6x M16 radial (inward)
    istrap_x = D["r_in"] - R_CL                   # -700 local (inner face)
    istrap = cq.Workplane("XY").box(50, 440, 800).translate((istrap_x - 25, 0, 0))
    solids.append((istrap.val(), "copper"))
    for sgn in (1, -1):  # braze beads a12 at inner strap long corners
        solids.append((bead_prism(440, -1, -sgn).translate(cq.Vector(istrap_x, 0, sgn * 400)), "silver"))
        solids.append((bead_prism(440, 1, -sgn).translate(cq.Vector(istrap_x - 50, 0, sgn * 400)), "silver"))
    for yy in (-150, 150):
        for zz in (-250, 0, 250):
            for s in rot_stack(bolt_stack(16, 50, 24, 14, 14), (0, 1, 0), -90,
                               (istrap_x + 6, yy, zz)):
                solids.append((s, "steel"))
    return solids

def z2_placed(angle_deg):
    """Splice placed at ring angle angle_deg: local origin -> centreline point,
    local X stays radial after rotation about Z."""
    out = []
    for s, m in z2_splice():
        placed = s.translate(cq.Vector(R_CL, 0, 0)).rotate(
            cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), angle_deg)
        out.append((placed, m))
    return out

# ---------------- Z3 track strip segment ----------------
def z3_track_strip():
    Rb = D["r_in"]                      # strip sits on inner face, extends inboard
    t, w = STRIP_T, D["strip_w"]
    ang = math.degrees(600.0 / Rb)
    prof = (cq.Workplane("XY").moveTo(Rb - t, -w / 2).lineTo(Rb, -w / 2)
            .lineTo(Rb, w / 2).lineTo(Rb - t, w / 2).close())
    strip = prof.revolve(ang, (0, 0, 0), (0, 1, 0))
    strip = strip.rotate((0, 0, 0), (0, 1, 0), -ang / 2).rotate((0, 0, 0), (1, 0, 0), 90)
    body = cq.Workplane("XY").add(strip.val())
    solids = [(strip.val(), "hardened_steel")]
    for frac in (-0.33, 0.0, 0.33):     # keying tabs into segment inner face (record: mechanical keying)
        tab = (cq.Workplane("XY").box(10, 40, 20)
               .translate((Rb + 5, 0, 0))
               .rotate((0, 0, 0), (0, 0, 1), ang * frac))
        solids.append((tab.val(), "hardened_steel"))
    return solids

# ---------------- Z4 bearing clip + balls ----------------
def z4_clip_balls():
    Rb = D["r_in"] - STRIP_T            # strip running face radius 11788
    solids = []
    # clip frame: X radial, Y tangent, Z axial (strip width 80 runs axially)
    face = cq.Workplane("XY").box(8, 34, 110).translate((Rb - 12, 0, 0))
    side1 = cq.Workplane("XY").box(40, 8, 110).translate((Rb - 12 + 16, 21, 0))
    side2 = cq.Workplane("XY").box(40, 8, 110).translate((Rb - 12 + 16, -21, 0))
    for s in (face, side1, side2):
        solids.append((s.val(), "steel"))
    for sz in (-35, 35):
        for s in rot_stack(bolt_stack(12, 8, 19, 11, 10), (0, 1, 0), 90, (Rb - 12, 0, sz)):
            solids.append((s, "steel"))
    bd = D["ball_d"]
    for frac in (-0.25, 0.25):
        a = math.radians(math.degrees(600.0 / D["r_in"]) * frac)
        rr = Rb - bd / 2 + 4
        ball = cq.Workplane("XY").sphere(bd / 2).translate((rr * math.cos(a), rr * math.sin(a), 0))
        solids.append((ball.val(), "si3n4"))
    return solids

# ---------------- Z5 wobbler connection flange ----------------
def z5_wobbler_flange():
    """Local frame: foot plate underside at z=0 (bolts to segment axial face),
    flange axis = +Z (ring axial direction). All sizes DEFAULT except the
    wobbler connection itself, which is of record (002: copper Z to wobbler)."""
    solids = []
    foot = cq.Workplane("XY").box(1100, 1100, 40, centered=(True, True, False))
    solids.append((foot.val(), "steel"))
    for (x, y) in [(380, 380), (380, -380), (-380, 380), (-380, -380),
                   (380, 0), (-380, 0), (0, 380), (0, -380)]:
        for s in bolt_stack(20, 40, 30, 18, 18):
            solids.append((s.translate(cq.Vector(x, y, 0)), "steel"))
    bore = cq.Workplane("XY").circle(D["flange_bore"] / 2).extrude(150).translate((0, 0, 35)).val()
    kw = cq.Workplane("XY").box(110, 26, 150).translate((0, D["flange_bore"] / 2 + 11, 35)).val()
    boss = cq.Workplane("XY").circle(360).extrude(90).translate((0, 0, 40))
    boss = boss.cut(cq.Workplane("XY").add(bore)).cut(cq.Workplane("XY").add(kw))
    solids.append((boss.val(), "steel"))
    bead = cq.Solid.makeTorus(348, 12, cq.Vector(0, 0, 40))   # braze bead a12 at boss foot
    solids.append((bead, "steel"))
    disc = cq.Workplane("XY").circle(D["flange_od"] / 2).extrude(45).translate((0, 0, 130))
    disc = disc.cut(cq.Workplane("XY").add(bore)).cut(cq.Workplane("XY").add(kw))
    for i in range(12):
        a = math.radians(i * 30)
        x, y = (D["flange_pcd"] / 2) * math.cos(a), (D["flange_pcd"] / 2) * math.sin(a)
        disc = disc.cut(cq.Workplane("XY").circle(16.5).extrude(50).translate((x, y, 128)))
    solids.append((disc.val(), "steel"))
    for k in range(6):   # gusset ribs foot -> boss
        rib = (cq.Workplane("XY").polyline([(300, 0), (545, 0), (300, 90)]).close()
               .extrude(16).translate((0, -8, 40)).rotate((0, 0, 0), (0, 0, 1), k * 60))
        solids.append((rib.val(), "steel"))
    for i in range(12):
        a = math.radians(i * 30)
        x, y = (D["flange_pcd"] / 2) * math.cos(a), (D["flange_pcd"] / 2) * math.sin(a)
        for s in bolt_stack(30, 45, 46, 27, 27):
            solids.append((s.translate(cq.Vector(x, y, 130)), "steel"))
    return solids
