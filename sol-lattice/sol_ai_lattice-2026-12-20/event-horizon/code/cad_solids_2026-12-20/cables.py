import math, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
from parts import hex_prism

def connector(d_cable, body_d, body_l):
    """End fitting solids, axis +X, origin at cable entry face.
    Gland taper 40, body, hex nut, 2 coupling rings, contact face."""
    solids = []
    solids.append(cq.Solid.makeCone(d_cable / 2 + 6, body_d / 2, 40,
                                    cq.Vector(0, 0, 0), cq.Vector(1, 0, 0)))
    solids.append(cq.Workplane("YZ").circle(body_d / 2).extrude(body_l).translate((40, 0, 0)).val())
    solids.append(hex_prism(body_d * 0.92, 30).rotate((0, 0, 0), (0, 1, 0), 90).translate((55, 0, 0)).val())
    for gx in (40 + body_l - 38, 40 + body_l - 16):
        solids.append(cq.Workplane("YZ").circle(body_d / 2 + 4).extrude(8).translate((gx, 0, 0)).val())
    solids.append(cq.Workplane("YZ").circle(body_d / 2 - 6).extrude(4).translate((40 + body_l, 0, 0)).val())
    return solids

def p_clamp(d_cable, foot_h=26):
    """P-clamp solids: band shell on cable (axis +X), strap leg plate on -Y side,
    M12 bolt + nut through the leg end. foot_h = cable surface to mount face."""
    solids = []
    band = cq.Workplane("YZ").circle(d_cable / 2 + 7).extrude(24).translate((-12, 0, 0))
    band = band.cut(cq.Workplane("YZ").circle(d_cable / 2 + 1).extrude(26).translate((-13, 0, 0)))
    solids.append(band.val())
    leg_len = foot_h + 14
    solids.append(cq.Workplane("XY").box(24, leg_len, 8)
                  .translate((0, -(d_cable / 2 + 1) - leg_len / 2 + 8, 0)).val())
    by = -(d_cable / 2 + 1) - leg_len + 16
    solids.append(cq.Workplane("XY").circle(6).extrude(20).translate((0, by, -14)).val())
    solids.append(hex_prism(19, 11).translate((0, by, 4)).val())
    solids.append(hex_prism(19, 10).translate((0, by, -24)).val())
    return solids

# ---------------- C1 spine cable, one bay run (axis +X) ----------------
def c1_spine_cable():
    d = D["cable_d_spine"]; L = BAY_PITCH
    solids = [cq.Workplane("YZ").circle(d / 2).extrude(L).val()]
    for s in connector(d, 110, 180):
        solids.append(s.translate(cq.Vector(-220, 0, 0)))
    for s in connector(d, 110, 180):
        solids.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 180).translate(cq.Vector(L + 220, 0, 0)))
    for fx in (500, 1468, 2436):
        for s in p_clamp(d):
            solids.append(s.translate(cq.Vector(fx, 0, 0)))
    return solids

# ---------------- C2 gold ring crystal feed cable, one 36 deg station arc ----------------
def c2_feed_cable():
    d = D["cable_d_feed"]; R = 20580.0
    prof = cq.Workplane("XY").moveTo(R, 0).circle(d / 2)
    cable = prof.revolve(36, (0, 0, 0), (0, 1, 0))
    solids = [cable.val()]
    # start connector: tangent at start point (R,0,0) is -Z; rotate +X axis to -Z (rotY +90), place entry at (R,0,0)
    for s in connector(d, 70, 120):
        solids.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90).translate(cq.Vector(R, 0, 0)))
    a = math.radians(36)
    ex, ez = R * math.cos(a), -R * math.sin(a)
    for s in connector(d, 70, 120):
        solids.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 126)
                      .translate(cq.Vector(ex, 0, ez)))
    for frac in (0.25, 0.5, 0.75):
        aa = 36 * frac
        ar = math.radians(aa)
        cx, cz = R * math.cos(ar), -R * math.sin(ar)
        for s in p_clamp(d, foot_h=18):
            solids.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)
                          .rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90 + aa)
                          .translate(cq.Vector(cx, 0, cz)))
    return solids

# ---------------- C3 pinion drive cable, bent run R300 elbows ----------------
def c3_drive_cable():
    d = D["cable_d_drive"]; Rb = D["bend_R_drive"]
    solids = []
    solids.append(cq.Solid.makeCylinder(d / 2, 900, cq.Vector(0, 0, 0), cq.Vector(1, 0, 0)))
    elb1 = cq.Workplane("XY").moveTo(900, 0).circle(d / 2).revolve(90, (900, 0, -Rb), (900, 1, -Rb))
    solids.append(elb1.val())
    solids.append(cq.Solid.makeCylinder(d / 2, 700, cq.Vector(1200, 0, -Rb), cq.Vector(0, 0, -1)))
    elb2 = cq.Workplane(cq.Plane(origin=(1200, 0, -1000), xDir=(0, 1, 0), normal=(1, 0, 0))).moveTo(0, 0).circle(d / 2).revolve(-90, (1200, -Rb, -1000), (1300, -Rb, -1000))
    solids.append(elb2.val())
    solids.append(cq.Solid.makeCylinder(d / 2, 800, cq.Vector(1200, -Rb, -1300), cq.Vector(0, -1, 0)))
    for s in connector(d, 84, 140):
        solids.append(s.translate(cq.Vector(-180, 0, 0)))
    for s in connector(d, 84, 140):
        solids.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90)
                      .rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)
                      .translate(cq.Vector(1200, -Rb - 800, -1300)))
    for s in p_clamp(d):
        solids.append(s.translate(cq.Vector(450, 0, 0)))
    for s in p_clamp(d):
        solids.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -90).translate(cq.Vector(1200, 0, -650)))
    return solids
