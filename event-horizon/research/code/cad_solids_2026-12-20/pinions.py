import math, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
from parts import hex_prism

def involute_points(rb, r, n=8):
    """Involute points from base circle rb out to radius r."""
    pts = []
    t_max = math.sqrt(max((r / rb) ** 2 - 1.0, 0.0))
    for i in range(n + 1):
        t = t_max * i / n
        x = rb * (math.cos(t) + t * math.sin(t))
        y = rb * (math.sin(t) - t * math.cos(t))
        pts.append((x, y))
    return pts

def gear_outline(m, z):
    """Full 2D outline (list of XY points) of a true-involute spur gear, 20 deg PA."""
    rp = m * z / 2.0
    rb = rp * math.cos(math.radians(20))
    ra = rp + m
    rf = rp - 1.25 * m
    # angular half tooth thickness at pitch circle = pi/(2z); involute angle at pitch:
    inv_a = math.tan(math.radians(20)) - math.radians(20)
    def inv_at(r):
        a = math.acos(min(rb / r, 1.0))
        return math.tan(a) - a
    half_tooth_pitch = math.pi / (2 * z) + inv_a  # angle from tooth centre to flank at base
    pts = []
    pitch_ang = 2 * math.pi / z
    for k in range(z):
        c = k * pitch_ang
        # right flank: involute from rf (or rb) to ra, angle decreases from centre
        flank = []
        r_start = max(rf, rb)
        for (x, y) in involute_points(rb, ra, 7):
            r = math.hypot(x, y)
            if r < r_start - 1e-9:
                continue
            ang = c - (half_tooth_pitch - (inv_at(r) - inv_a)) - inv_a + inv_a  # simplified below
            flank.append((r, ang))
        # recompute cleanly: flank angle at radius r = c - [pi/(2z) + inv_a - inv_at(r)]
        flank = []
        steps = 8
        for i in range(steps + 1):
            r = r_start + (ra - r_start) * i / steps
            ang = c - (math.pi / (2 * z) + inv_a - inv_at(r))
            flank.append((r * math.cos(ang), r * math.sin(ang)))
        # root arc point before tooth
        a_root0 = c - pitch_ang / 2 + (math.pi / (2 * z) + inv_a - inv_at(r_start)) * 0 + \
            ( (c - (math.pi / (2 * z) + inv_a - inv_at(r_start))) - (c - pitch_ang / 2) )
        pts.append((rf * math.cos(c - pitch_ang / 2), rf * math.sin(c - pitch_ang / 2)))
        pts.append((rf * math.cos(c - (math.pi / (2 * z) + inv_a - inv_at(r_start))),
                    rf * math.sin(c - (math.pi / (2 * z) + inv_a - inv_at(r_start)))))
        pts.extend(flank)
        # tip arc to mirrored flank start
        tip_ang = math.pi / (2 * z) + inv_a - inv_at(ra)
        pts.append((ra * math.cos(c + tip_ang), ra * math.sin(c + tip_ang)))
        # left flank descending
        for i in range(steps, -1, -1):
            r = r_start + (ra - r_start) * i / steps
            ang = c + (math.pi / (2 * z) + inv_a - inv_at(r))
            pts.append((r * math.cos(ang), r * math.sin(ang)))
        pts.append((rf * math.cos(c + (math.pi / (2 * z) + inv_a - inv_at(r_start))),
                    rf * math.sin(c + (math.pi / (2 * z) + inv_a - inv_at(r_start)))))
    return pts, rp, ra, rf

def pinion(axis):
    g = GEAR[axis]; m, z = g["m"], g["z"]
    fw = D["face_width"]; bore = D["pinion_bore"][axis]
    pts, rp, ra, rf = gear_outline(m, z)
    clean = []
    for pt in pts:
        if not clean or math.hypot(pt[0] - clean[-1][0], pt[1] - clean[-1][1]) > 0.05:
            clean.append(pt)
    if math.hypot(clean[0][0] - clean[-1][0], clean[0][1] - clean[-1][1]) < 0.05:
        clean.pop()
    body = cq.Workplane("XY").polyline(clean).close().extrude(fw)
    # hub: raised boss one face
    hub = cq.Workplane("XY").circle(bore / 2 + 90).extrude(60).translate((0, 0, fw))
    body = body.union(hub)
    # retaining ring groove near tip face
    groove = cq.Workplane("XY").add(cq.Solid.makeTorus(rp - 1.9 * m, 6, cq.Vector(0, 0, 24)))
    body = body.cut(groove)
    body = body.faces(">Z").workplane().hole(bore)
    kw_w = D["keyway_w"][axis]; kw_t = D["keyway_t2"][axis]
    kw = cq.Workplane("XY").box(kw_w, kw_t + 6, fw + 62).translate((0, bore / 2 + kw_t / 2 - 3, (fw + 60) / 2 - 1))
    body = body.cut(kw)
    dims = {"module": m, "teeth": z, "pitch_d": 2 * rp, "tip_d": 2 * ra, "root_d": 2 * rf,
            "face": fw, "bore": bore, "keyway_w": kw_w, "keyway_t2": kw_t,
            "setscrew": D["setscrew"][axis], "ring_teeth": g["zring"]}
    return body, dims

def pinion_setscrew(axis):
    """Set screw solid sitting in a radial tapped hole over the keyway (assembly extra)."""
    g = GEAR[axis]; m, z = g["m"], g["z"]
    rp = m * z / 2.0; fw = D["face_width"]
    d = D["setscrew"][axis]
    screw = cq.Workplane("XY").circle(d / 2 - 1).extrude(50).rotate((0, 0, 0), (1, 0, 0), 90)
    screw = screw.translate((0, rp - 1.9 * m - 40, fw / 2))
    socket = hex_prism(d * 0.55, 10).rotate((0, 0, 0), (1, 0, 0), -90).translate((0, rp - 1.9 * m + 8, fw / 2))
    return [screw.val(), socket.val()]
