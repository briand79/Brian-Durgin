import math, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *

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

def union_all(solids):
    body = cq.Workplane("XY").add(solids[0])
    for s in solids[1:]:
        body = body.union(cq.Workplane("XY").add(s))
    return body

# ---------------- B1 node gusset bracket (brass) ----------------
B1_HOLES = [(150, 150), (150, -150), (-150, 150), (-150, -150),
            (150, 0), (-150, 0), (0, 150), (0, -150)]

def b1_node_gusset():
    L, W, T = NODE_PLATE
    solids = [cq.Workplane("XY").box(L, W, T, centered=(True, True, False)).val()]
    boss = cq.Workplane("XY").circle(80).extrude(30).translate((0, 0, T))
    boss = boss.faces(">Z").workplane().hole(124)
    solids.append(boss.val())
    for ang in (45, 135, 225, 315):
        rib = (cq.Workplane("XY").polyline([(0, 0), (180, 0), (0, 120)]).close()
               .extrude(10).translate((-5, 0, T)).rotate((0, 0, 0), (0, 0, 1), ang))
        solids.append(rib.val())
        # 12 mm fillet weld bead: triangular prism (leg 17 -> throat 12) along rib foot, outer side
        bead = (cq.Workplane("XY").polyline([(6, -22), (6, -5), (23, -5)]).close()
                .extrude(175).rotate((0, 0, 0), (1, 0, 0), -90)
                .translate((0, 0, T)).rotate((0, 0, 0), (0, 0, 1), ang))
        solids.append(bead.val())
    body = union_all(solids)
    for (x, y) in B1_HOLES:
        body = body.cut(cq.Workplane("XY").circle(11).extrude(T + 32).translate((x, y, -1)))
    return body

def b1_fasteners():
    out = []
    for (x, y) in B1_HOLES:
        for s in bolt_stack(20, 12, 30, 18, 18):
            out.append(s.translate(cq.Vector(x, y, 0)))
    return out

# ---------------- B2 track strip segment (hardened steel) ----------------
def b2_track_strip():
    Rb = D["gold_bore_R"]; t = STRIP_T; w = D["strip_w"]
    ang = math.degrees(600.0 / Rb)  # 600 mm arc segment, ring in XZ plane (axis Y)
    prof = (cq.Workplane("XY").moveTo(Rb, -w / 2).lineTo(Rb + t, -w / 2)
            .lineTo(Rb + t, w / 2).lineTo(Rb, w / 2).close())
    strip = prof.revolve(ang, (0, 0, 0), (0, 1, 0))
    body = cq.Workplane("XY").add(strip.val())
    for frac in (-0.33, 0.0, 0.33):  # keying tabs on outer face (mechanical keying of record)
        tab = (cq.Workplane("XY").box(10, 40, 20).translate((Rb + t + 5, 0, 0))
               .rotate((0, 0, 0), (0, 1, 0), ang * frac))
        body = body.union(tab)
    return body

def b2_clip_and_balls():
    Rb = D["gold_bore_R"]
    # U-clip over strip inner edge at segment centre: face plate + 2 side plates, 2x M12 stacks (axis X)
    solids = [cq.Workplane("XY").box(8, 110, 34).translate((Rb - 8, 0, 0)).val(),
              cq.Workplane("XY").box(34, 110, 8).translate((Rb + 3, 0, 21)).val(),
              cq.Workplane("XY").box(34, 110, 8).translate((Rb + 3, 0, -21)).val()]
    for sy in (-35, 35):
        for s in bolt_stack(12, 8, 19, 11, 10):
            solids.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
                          .translate(cq.Vector(Rb - 8, sy, 0)))
    balls = []
    bd = D["ball_d"]
    for frac in (-0.25, 0.25):
        a = math.radians(math.degrees(600.0 / Rb) * frac)
        cx, cz = (Rb - bd / 2 + 4) * math.cos(a), -(Rb - bd / 2 + 4) * math.sin(a)
        balls.append(cq.Workplane("XY").sphere(bd / 2).translate((cx, 0, cz)).val())
    return solids, balls

# ---------------- B3 hub bracket (steel) ----------------
def b3_hub_bracket():
    body = cq.Workplane("XY").circle(D["hub_od"] / 2).extrude(40)
    boss = cq.Workplane("XY").circle(260).extrude(60).translate((0, 0, 40))
    body = body.union(boss)
    body = body.union(cq.Workplane("XY").add(cq.Solid.makeTorus(252, 9, cq.Vector(0, 0, 40))))
    body = body.faces(">Z").workplane().hole(D["hub_bore"])
    kw = cq.Workplane("XY").box(90, 24, 102).translate((0, D["hub_bore"] / 2 + 9, 50))
    body = body.cut(kw)
    for i in range(8):
        a = math.radians(i * 45)
        x, y = 360 * math.cos(a), 360 * math.sin(a)
        body = body.cut(cq.Workplane("XY").circle(13).extrude(102).translate((x, y, -1)))
    return body

def b3_fasteners():
    out = []
    for i in range(8):
        a = math.radians(i * 45)
        x, y = 360 * math.cos(a), 360 * math.sin(a)
        for s in bolt_stack(24, 40, 36, 21, 21):
            out.append(s.translate(cq.Vector(x, y, 0)))
    return out

# ---------------- B4 crystal mount (brass flange, steel bezel) ----------------
B4_HOLES = [(-310, -310), (-310, 310), (310, -310), (310, 310)]

def b4_crystal_mount():
    body = cq.Workplane("XY").box(700, 700, 25, centered=(True, True, False))
    body = body.faces(">Z").workplane().hole(440)
    bezel = cq.Workplane("XY").circle(280).extrude(30).translate((0, 0, 25))
    bezel = bezel.faces(">Z").workplane().hole(D["crystal_d"])
    body = body.union(bezel)
    ring = cq.Workplane("XY").circle(270).extrude(12).translate((0, 0, 55))
    ring = ring.faces(">Z").workplane().hole(430)
    body = body.union(ring)
    for (sx, sy) in B4_HOLES:
        body = body.cut(cq.Workplane("XY").circle(9).extrude(27).translate((sx, sy, -1)))
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        x, y = 250 * math.cos(a), 250 * math.sin(a)
        body = body.cut(cq.Workplane("XY").circle(6.5).extrude(44).translate((x, y, 24)))
    for ang in (45, 135, 225, 315):
        rib = (cq.Workplane("XY").polyline([(0, 0), (130, 0), (0, 90)]).close()
               .extrude(8).translate((240, -4, 25)).rotate((0, 0, 0), (0, 0, 1), ang - 45))
        body = body.union(rib)
    return body

def b4_fasteners():
    out = []
    for (sx, sy) in B4_HOLES:
        for s in bolt_stack(16, 25, 24, 14, 14):
            out.append(s.translate(cq.Vector(sx, sy, 0)))
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        x, y = 250 * math.cos(a), 250 * math.sin(a)
        for s in bolt_stack(12, 42, 19, 11, 10):
            out.append(s.translate(cq.Vector(x, y, 25)))
    return out
