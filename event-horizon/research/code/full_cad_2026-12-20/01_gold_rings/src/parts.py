import math, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *

# Fastener stack builder copied verbatim from the prior CAD package
# (EVENT_HORIZON_CAD_SOLIDS_2026-12-20/src/parts.py) - same washer/head/shank/nut stacks.
def hex_prism(af, h):
    r = af / math.sqrt(3.0)
    return cq.Workplane("XY").polygon(6, 2 * r).extrude(h)

def bolt_stack(d, grip, af, head_h, nut_h):
    """Washer/head/shank/washer/nut solids; grip = clamped thickness; head below z=0."""
    w_t = max(3.0, 0.15 * d)
    solids = []
    solids.append(cq.Workplane("XY").circle(0.9 * af).extrude(w_t).translate((0, 0, -w_t)).val())
    solids.append(hex_prism(af, head_h).translate((0, 0, -w_t - head_h)).val())
    solids.append(cq.Workplane("XY").circle(d / 2).extrude(grip + nut_h + 0.3 * d).translate((0, 0, -0.15 * d)).val())
    solids.append(cq.Workplane("XY").circle(0.9 * af).extrude(w_t).translate((0, 0, grip)).val())
    solids.append(hex_prism(af, nut_h).translate((0, 0, grip + w_t)).val())
    return solids

def rev_rect(r1, r2, y1, y2, ang_deg):
    """Rectangle profile (x=radius, y=axial) revolved about Y axis -> ring in XZ plane."""
    prof = (cq.Workplane("XY").moveTo(r1, y1).lineTo(r2, y1).lineTo(r2, y2)
            .lineTo(r1, y2).close())
    return prof.revolve(ang_deg, (0, 0, 0), (0, 1, 0)).val()

def rotY(shape, deg):
    return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), deg)

def cyl_radial(r, length, cx):
    """Cylinder with axis along X (radial at angle 0), centred at (cx,0,0)."""
    return cq.Workplane("XY").circle(r).extrude(length).rotate((0, 0, 0), (0, 1, 0), 90) \
        .translate((cx, 0, -length / 2 * 0)).val() if False else \
        cq.Solid.makeCylinder(r, length, cq.Vector(cx - length / 2, 0, 0), cq.Vector(1, 0, 0))

def cut_all(solid, cutters):
    s = solid
    for c in cutters:
        s = s.cut(c)
    return s

# ---------------- GR1 hollow ribbed band segment ----------------
def segment(ax):
    R = R_CL[ax]; ah = D["axial_half"]; t = D["skin_t"]; st = D["side_t"]
    ang = seg_angle(); solids = []
    # skins (revolved 36 deg, then centred on +X axis)
    outer = rev_rect(R + TUBE_R - t, R + TUBE_R, -ah, ah, ang)
    inner = rev_rect(R - TUBE_R, R - TUBE_R + t, -ah, ah, ang)
    side_p = rev_rect(R - TUBE_R, R + TUBE_R, ah - st, ah, ang)
    side_m = rev_rect(R - TUBE_R, R + TUBE_R, -ah, -ah + st, ang)
    # splice bolt holes: radial holes in outer/inner skins near both ends.
    # Plate bolts sit at arc offsets 300 / 900 mm either side of each joint (joint at +/-18 deg).
    holes_o, holes_i, holes_sp, holes_sm = [], [], [], []
    for sgn in (-1, 1):
        for off in (300.0, 900.0):
            a = math.radians(sgn * (18.0 - math.degrees(off / R)))
            for ay in (-533.0, 533.0):
                holes_o.append(cq.Solid.makeCylinder(13, 90,
                    cq.Vector((R + TUBE_R - 45) * math.cos(a), ay, -(R + TUBE_R - 45) * math.sin(a)),
                    cq.Vector(math.cos(a), 0, -math.sin(a))))
                holes_i.append(cq.Solid.makeCylinder(13, 90,
                    cq.Vector((R - TUBE_R - 45) * math.cos(a), ay, -(R - TUBE_R - 45) * math.sin(a)),
                    cq.Vector(math.cos(a), 0, -math.sin(a))))
        for off in (300.0, 650.0, 1000.0):
            a = math.radians(sgn * (18.0 - math.degrees(off / R)))
            for rr in (R - 700.0, R, R + 700.0):
                holes_sp.append(cq.Solid.makeCylinder(11, 90,
                    cq.Vector(rr * math.cos(a), ah - 45, -rr * math.sin(a)), cq.Vector(0, 1, 0)))
                holes_sm.append(cq.Solid.makeCylinder(11, 90,
                    cq.Vector(rr * math.cos(a), -ah - 45, -rr * math.sin(a)), cq.Vector(0, 1, 0)))
    portbore = cq.Solid.makeCylinder(BORE_MOUNT / 2, 2 * TUBE_R + 200,
                                     cq.Vector(R - TUBE_R - 100, 0, 0), cq.Vector(1, 0, 0))
    outer = outer.cut(portbore); inner = inner.cut(portbore)
    outer = cut_all(outer, holes_o); inner = cut_all(inner, holes_i)
    side_p = cut_all(side_p, holes_sp); side_m = cut_all(side_m, holes_sm)
    for s in (outer, inner, side_p, side_m):
        solids.append(rotY(s, -ang / 2))
    # transverse ribs every 6 deg (5 internal), full interior plates, + weld beads at feet
    leg = D["weld_leg"]
    for k in range(1, 6):
        a_deg = -18.0 + k * D["rib_pitch_deg"]
        a = math.radians(a_deg)
        rib = cq.Workplane("XY").box(2 * TUBE_R - 2 * t, 2 * ah - 2 * st, D["rib_t"]) \
            .translate((R, 0, 0)).rotate((0, 0, 0), (0, 1, 0), a_deg).val()
        solids.append(rib)
        # fillet weld beads: 45-deg bars (leg x leg) along rib faces at inner & outer skins
        for rr in (R - TUBE_R + t + leg / 2 - 2, R + TUBE_R - t - leg / 2 + 2):
            for sgn in (-1, 1):
                bead = cq.Solid.makeBox(leg, 2 * ah - 2 * st, leg,
                                        cq.Vector(rr - leg / 2, -(ah - st), sgn * (D["rib_t"] / 2 + leg / 2 - 2) - leg / 2))
                bead = bead.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a_deg)
                solids.append(bead)
    # crystal port sleeve at segment centre (through-wall, Amendment A2): OD sleeve, bore = B4 bore
    sleeve = cq.Solid.makeCylinder(D["sleeve_od"] / 2, 2 * TUBE_R,
                                   cq.Vector(R - TUBE_R, 0, 0), cq.Vector(1, 0, 0))
    bore = cq.Solid.makeCylinder(BORE_MOUNT / 2, 2 * TUBE_R + 40,
                                 cq.Vector(R - TUBE_R - 20, 0, 0), cq.Vector(1, 0, 0))
    solids.append(sleeve.cut(bore))
    # port bore through skins (clear passage either side of sleeve is inside hollow section;
    # cut bore through outer+inner skin solids already listed: apply by cutting sleeve bore from skins)
    return solids

# ---------------- GR2 splice kit (one joint) ----------------
def splice_kit(ax):
    R = R_CL[ax]; pt = D["splice_plate_t"]; arc = D["splice_arc"]
    ang = math.degrees(arc / R); solids = []
    # outer + inner arc plates (centred on joint angle 0)
    op = rev_rect(R + TUBE_R, R + TUBE_R + pt, -800, 800, ang)
    ip = rev_rect(R - TUBE_R - pt, R - TUBE_R, -800, 800, ang)
    solids.append(rotY(op, -ang / 2)); solids.append(rotY(ip, -ang / 2))
    # side plates
    for sgn in (-1, 1):
        sp = rev_rect(R - 1100, R + 1100, sgn * D["axial_half"] if sgn > 0 else -D["axial_half"] - pt,
                      sgn * D["axial_half"] + pt if sgn > 0 else -D["axial_half"], ang)
        solids.append(rotY(sp, -ang / 2))
    # fastener stacks: radial M24 x8 per outer/inner plate
    for plate_r, flip in ((R + TUBE_R + pt, -90), (R - TUBE_R - pt, 90)):
        for off in (-900.0, -300.0, 300.0, 900.0):
            a = math.radians(math.degrees(off / R))
            for ay in (-533.0, 533.0):
                for s in bolt_stack(24, pt + D["skin_t"], 36, 21, 21):
                    v = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), flip)
                    v = v.translate(cq.Vector(plate_r * math.cos(a), ay, -plate_r * math.sin(a))) \
                        if False else v
                    # place: rotate stack (built along Z, head at -Z) so +Z -> radial, then move out
                    solids.append(v.translate(cq.Vector(0, 0, 0)))
    # NOTE: stacks above are re-built with explicit placement below (kept simple & verifiable):
    solids = solids[:4]
    def place_stack(d, grip, af, hh, nh, matrix_fn):
        out = []
        for s in bolt_stack(d, grip, af, hh, nh):
            out.append(matrix_fn(s))
        return out
    import cadquery as cq2
    def radial_stack(plate_r, a_deg, ay, outward):
        a = math.radians(a_deg)
        res = []
        for s in bolt_stack(24, pt + D["skin_t"], 36, 21, 21):
            # +Z -> +X radial when rotated -90 about Y (head ends outward)
            v = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -90 if outward else 90)
            v = v.translate(cq.Vector(plate_r, ay, 0))
            v = v.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a_deg)
            res.append(v)
        return res
    for off in (-900.0, -300.0, 300.0, 900.0):
        a_deg = math.degrees(off / R)
        for ay in (-533.0, 533.0):
            solids += radial_stack(R + TUBE_R + pt, a_deg, ay, True)
            solids += radial_stack(R - TUBE_R - pt, a_deg, ay, False)
    def axial_stack(rr, a_deg, side):
        res = []
        for s in bolt_stack(20, pt + D["side_t"], 30, 18, 18):
            v = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90 if side > 0 else -90)
            v = v.translate(cq.Vector(rr, side * (D["axial_half"] + pt), 0))
            v = v.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), a_deg)
            res.append(v)
        return res
    for off in (-1000.0, -650.0, -300.0, 300.0, 650.0, 1000.0):
        a_deg = math.degrees(off / R)
        for rr in (R - 700.0, R, R + 700.0):
            solids += axial_stack(rr, a_deg, 1)
            solids += axial_stack(rr, a_deg, -1)
    return solids

# ---------------- GR3 full track strip annulus (B2 geometry, bore-face seat) ----------------
def track_strip(ax):
    s = rev_rect(strip_R(ax), strip_R(ax) + STRIP_T, -STRIP_W / 2, STRIP_W / 2, 360.0)
    return [s]

# ---------------- GR4 bearing ball complement (Si3N4, balls only) ----------------
def ball_complement(ax):
    n = ball_count(ax); Rc = ball_centre_R(ax); solids = []
    for i in range(n):
        a = math.radians(i * 360.0 / n)
        solids.append(cq.Workplane("XY").sphere(BALL_D / 2)
                      .translate((Rc * math.cos(a), 0, -Rc * math.sin(a))).val())
    return solids, n
