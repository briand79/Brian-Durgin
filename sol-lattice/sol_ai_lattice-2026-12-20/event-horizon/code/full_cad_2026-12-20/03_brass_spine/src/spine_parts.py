import math, sys, os
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from spine_params import *

V = cq.Vector

def cyl(pnt, dirv, r, h):
    return cq.Solid.makeCylinder(r, h, V(*pnt), V(*dirv))

def tube_between(p1, p2, ro, ri):
    p1 = V(*p1); p2 = V(*p2)
    d = p2 - p1; L = d.Length; dn = d.multiply(1.0 / L)
    outer = cq.Solid.makeCylinder(ro, L, p1, dn)
    inner = cq.Solid.makeCylinder(ri, L + 2, p1 - dn.multiply(1), dn)
    return outer.cut(inner)

def bead_cone(pnt, dirv, r_tube, leg=17.0, h=17.0):
    """Fillet weld bead: hollow cone frustum shell, leg 17 -> throat ~12 (a12)."""
    p = V(*pnt); dn = V(*dirv)
    cone = cq.Solid.makeCone(r_tube + leg, r_tube, h, p, dn)
    inner = cq.Solid.makeCylinder(r_tube - 0.5, h + 2, p - dn.multiply(1), dn)
    return cone.cut(inner)

def groove_collar(pnt, dirv, r_tube, protrude=8.0, width=24.0):
    """Full-penetration butt groove-weld bead collar (splice of record)."""
    p = V(*pnt); dn = V(*dirv)
    ring = cq.Solid.makeCylinder(r_tube + protrude, width, p - dn.multiply(width / 2), dn)
    inner = cq.Solid.makeCylinder(r_tube - 0.5, width + 2, p - dn.multiply(width / 2 + 1), dn)
    return ring.cut(inner)

def union_all(solids):
    body = cq.Workplane("XY").add(solids[0])
    for s in solids[1:]:
        body = body.union(cq.Workplane("XY").add(s))
    return body

def bolt_stack(d, grip, af, head_h, nut_h):
    washer_t = max(3.0, 0.15 * d)
    solids = []
    solids.append(cq.Workplane("XY").circle(0.9 * af).extrude(washer_t).translate((0, 0, -washer_t)).val())
    solids.append(cq.Workplane("XY").polygon(6, af / math.sqrt(3.0)).extrude(head_h).translate((0, 0, -washer_t - head_h)).val())
    solids.append(cq.Workplane("XY").circle(d / 2).extrude(grip + nut_h + 0.3 * d).translate((0, 0, -0.15 * d)).val())
    solids.append(cq.Workplane("XY").circle(0.9 * af).extrude(washer_t).translate((0, 0, grip)).val())
    solids.append(cq.Workplane("XY").polygon(6, af / math.sqrt(3.0)).extrude(nut_h).translate((0, 0, grip + washer_t)).val())
    return solids

# ---------- global lattice geometry ----------
def station_frame(k):
    th = 2 * math.pi * k / BAYS
    er = (math.cos(th), 0.0, math.sin(th))
    et = (-math.sin(th), 0.0, math.cos(th))
    ey = (0.0, 1.0, 0.0)
    return er, et, ey

def node_point(k, j):
    er, et, ey = station_frame(k)
    phi = math.radians(45.0 * j)
    a = OCT_R * math.cos(phi); b = OCT_R * math.sin(phi)
    cx = (BRASS_R + a) * er[0]; cy = b; cz = (BRASS_R + a) * er[2]
    return (cx, cy, cz)

def diag_sign(k):
    return 1 if k % 2 == 0 else -1   # Warren zig-zag (DEFAULT pattern)

# ---------- S1 longeron segment (local: along +Z from origin) ----------
def s1_longeron():
    L = None
    p1 = node_point(0, 0); p2 = node_point(1, 0)
    L = V(*p2).sub(V(*p1)).Length
    outer = cq.Solid.makeCylinder(LONG_OD / 2, L, V(0, 0, 0), V(0, 0, 1))
    inner = cq.Solid.makeCylinder(LONG_ID / 2, L + 2, V(0, 0, -1), V(0, 0, 1))
    return outer.cut(inner), L

# ---------- S2 diagonal (local: from origin, in XY plane) ----------
def diag_endpoints_local():
    p1 = node_point(0, 0); p2 = node_point(1, 1)
    d = V(*p2).sub(V(*p1))
    return (d.x, d.y, 0.0), d.Length  # local frame: x=tangent-ish, y=face dir

def s2_diagonal():
    (ex, ey_, _), L = diag_endpoints_local()
    dn = V(ex, ey_, 0).multiply(1.0 / L)
    outer = cq.Solid.makeCylinder(DIAG_OD / 2, L, V(0, 0, 0), dn)
    inner = cq.Solid.makeCylinder(DIAG_ID / 2, L + 2, dn.multiply(-1), dn)
    solids = [outer.cut(inner)]
    # a12 fillet beads at both ends (cone shell on the tube, leg 17)
    solids.append(bead_cone((0, 0, 0), (dn.x, dn.y, dn.z), DIAG_OD / 2))
    solids.append(bead_cone((ex, ey_, 0), (-dn.x, -dn.y, -dn.z), DIAG_OD / 2))
    return union_all(solids).val(), L

# ---------- S2B face strut / hoop (local along +Z) ----------
def s2b_face_strut():
    p1 = node_point(0, 0); p2 = node_point(0, 1)
    L = V(*p2).sub(V(*p1)).Length
    outer = cq.Solid.makeCylinder(HOOP_OD / 2, L, V(0, 0, 0), V(0, 0, 1))
    inner = cq.Solid.makeCylinder(HOOP_ID / 2, L + 2, V(0, 0, -1), V(0, 0, 1))
    solids = [outer.cut(inner),
              bead_cone((0, 0, 0), (0, 0, 1), HOOP_OD / 2, leg=12.0, h=12.0),
              bead_cone((0, 0, L), (0, 0, -1), HOOP_OD / 2, leg=12.0, h=12.0)]
    return union_all(solids).val(), L

# ---------- S3 node hub block (local: tangent = +Z, radial out = +X) ----------
def s3_node_hub():
    # octagonal prism sleeve, bore Dia284 clears longeron OD280 (welded, a12 both faces)
    pl = cq.Plane(origin=(0, 0, -HUB_LEN / 2), xDir=(1, 0, 0), normal=(0, 0, 1))
    r = (HUB_AF / 2) / math.cos(math.radians(22.5))
    prism = (cq.Workplane(pl).polygon(8, 2 * r).extrude(HUB_LEN)
             .rotate((0, 0, 0), (0, 0, 1), 22.5))
    body = prism.cut(cq.Workplane("XY").circle(LONG_OD / 2 + 2).extrude(HUB_LEN + 2)
                     .translate((0, 0, -HUB_LEN / 2 - 1)))
    solids = [body.val(),
              bead_cone((0, 0, -HUB_LEN / 2), (0, 0, -1), LONG_OD / 2),
              bead_cone((0, 0, HUB_LEN / 2), (0, 0, 1), LONG_OD / 2)]
    return union_all(solids).val()

def b1_solid():
    body = cq.Workplane("XY").box(420.0, 320.0, 60.0, centered=(True, True, False))
    gusset = cq.Workplane("XZ").workplane(offset=-160.0).polyline(
        [(0, 0), (220, 0), (0, 180)]
    ).close().extrude(320.0)
    return body.union(gusset).val()

# ---------- S5 longeron splice fitting (local: tube axis +Z, joint at z=0) ----------
def s5_splice():
    solids = []
    ro, ri = LONG_OD / 2, LONG_ID / 2
    stub = 420.0
    for sgn in (-1, 1):
        o = cq.Solid.makeCylinder(ro, stub, V(0, 0, 0 if sgn > 0 else -stub), V(0, 0, 1))
        i = cq.Solid.makeCylinder(ri, stub + 2, V(0, 0, -1 if sgn > 0 else -stub - 1), V(0, 0, 1))
        solids.append(o.cut(i))
    solids.append(groove_collar((0, 0, 0), (0, 0, 1), ro))   # full-pen butt weld of record
    # two half-shell sleeves with bolt ears
    shell_ro = ro + SPLICE_T
    bolts = []
    for half in (0, 1):
        sh = cq.Solid.makeCylinder(shell_ro, SPLICE_LEN, V(0, 0, -SPLICE_LEN / 2), V(0, 0, 1))
        shi = cq.Solid.makeCylinder(ro + 1.0, SPLICE_LEN + 2, V(0, 0, -SPLICE_LEN / 2 - 1), V(0, 0, 1))
        sh = sh.cut(shi)
        keep = cq.Solid.makeBox(2 * shell_ro + 200, shell_ro + 100, SPLICE_LEN + 2,
                               V(-shell_ro - 100, 0 if half == 0 else -shell_ro - 100, -SPLICE_LEN / 2 - 1))
        sh = sh.intersect(keep)
        solids.append(sh)
    for es in (-1, 1):  # ears on the split plane (y=0), both edges, full sleeve length-80
        x0 = shell_ro - 20 if es > 0 else -(shell_ro - 20) - 95
        solids.append(cq.Solid.makeBox(95, 34, SPLICE_LEN - 80,
                                       V(x0, -17, -(SPLICE_LEN - 80) / 2)))
    body = union_all(solids)
    # bolt holes through ears
    for z in (-195.0, -65.0, 65.0, 195.0):
        for es in (-1, 1):
            x = es * (shell_ro + 28)
            body = body.cut(cq.Solid.makeCylinder(11, 60, V(x, -30, z), V(0, 1, 0)))
    # 8x M20 stacks through ears (4 z-positions x 2 edges), axis Y, grip 34 (one ear pair)
    for z in (-195.0, -65.0, 65.0, 195.0):
        for es in (-1, 1):
            x = es * (shell_ro + 28)
            for s in bolt_stack(SPLICE_BOLT, 34.0, 30.0, 18.0, 18.0):
                ss = s.rotate(V(0, 0, 0), V(1, 0, 0), 90)  # stack axis -> Y
                bolts.append(ss.translate(V(x, -17.0, z)))
    return body.val(), bolts

# ---------- S7 pole hub end fitting (local: radial out = +Z) ----------
def s7_pole_hub_fitting():
    solids = []
    # base plate tangent to lattice at pole, 2200 x 2200 x 60
    solids.append(cq.Workplane("XY").box(1600, 1600, 50, centered=(True, True, False)).val())
    # central boss + flange matching B3 interface (Dia900, PCD720, 8x M24)
    solids.append(cq.Solid.makeCylinder(320, 120, V(0, 0, 50), V(0, 0, 1)))
    solids.append(cq.Solid.makeCylinder(HUB_FIT_FLANGE_D / 2, 40, V(0, 0, 170), V(0, 0, 1)))
    for gx, gy in ((520, 520), (520, -520), (-520, 520), (-520, -520)):
        rib = (cq.Workplane("XY").polyline([(0, 0), (420, 0), (0, 150)]).close()
               .extrude(24).translate((gx - (420 if gx > 0 else 0), gy - 12, 50)))
        if gx < 0:
            rib = rib.mirror("YZ").translate((2 * gx, 0, 0)) if False else rib
        solids.append(rib.val())
    body = union_all(solids)
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        x, y = HUB_FIT_PCD / 2 * math.cos(a), HUB_FIT_PCD / 2 * math.sin(a)
        body = body.cut(cq.Workplane("XY").circle(13).extrude(240).translate((x, y, 40)))
    bolts = []
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        x, y = HUB_FIT_PCD / 2 * math.cos(a), HUB_FIT_PCD / 2 * math.sin(a)
        for s in bolt_stack(24.0, 40.0, 36.0, 21.0, 21.0):
            bolts.append(s.translate(V(x, y, 210)))
    return body.val(), bolts

# ---------- S8 copper interface fitting (local: radial out = +Z, copper inward -Z) ----------
def s8_copper_interface():
    solids = []
    solids.append(cq.Workplane("XY").box(700, 700, 50, centered=(True, True, False)).val())  # spine-side pad
    solids.append(cq.Workplane("XY").box(300, 300, 430, centered=(True, True, False))
                  .translate((0, 0, -430)).val())  # radial link arm toward copper
    # contact pad 600x600x30 at copper side (DEFAULT flat pad, shimmed to copper envelope)
    solids.append(cq.Workplane("XY").box(600, 600, 30, centered=(True, True, False))
                  .translate((0, 0, -460)).val())
    for gx, gy in ((240, 240), (240, -240), (-240, 240), (-240, -240)):
        solids.append(bead_cone((gx, gy, 0), (0, 0, -1), 26.0, leg=17.0, h=17.0))
    body = union_all(solids)
    bolts = []
    for gx, gy in ((260, 260), (260, -260), (-260, 260), (-260, -260)):
        for s in bolt_stack(20.0, 50.0, 30.0, 18.0, 18.0):
            bolts.append(s.translate(V(gx, gy, 50)))
    return body.val(), bolts
