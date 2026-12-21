import math, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params4 import *

def hex_prism(af, h):
    r = af / math.sqrt(3.0)
    return cq.Workplane("XY").polygon(6, 2 * r).extrude(h)

def bolt_stack(d, grip, af, head_h, nut_h):
    w_t = max(3.0, 0.15 * d)
    s = []
    s.append(cq.Workplane("XY").circle(0.9 * af).extrude(w_t).translate((0, 0, -w_t)).val())
    s.append(hex_prism(af, head_h).translate((0, 0, -w_t - head_h)).val())
    s.append(cq.Workplane("XY").circle(d / 2).extrude(grip + nut_h + 0.3 * d).translate((0, 0, -0.15 * d)).val())
    s.append(cq.Workplane("XY").circle(0.9 * af).extrude(w_t).translate((0, 0, grip)).val())
    s.append(hex_prism(af, nut_h).translate((0, 0, grip + w_t)).val())
    return s

def union_all(solids):
    b = cq.Workplane("XY").add(solids[0])
    for s in solids[1:]:
        b = b.union(cq.Workplane("XY").add(s))
    return b

def cyl_along(r, h, axis, centre):
    """Cylinder radius r, length h, centred at centre, axis = direction tuple."""
    w = cq.Workplane("XY").circle(r).extrude(h).translate((0, 0, -h / 2))
    w = rot_to_dir(w, axis)
    return w.translate(centre)

def annulus(rid, rod, z0, z1):
    """Ring solid between radii rid/2..rod/2, z0..z1 (groove cutter / seal blank)."""
    outer = cq.Workplane("XY").circle(rod / 2).extrude(z1 - z0).translate((0, 0, z0))
    inner = cq.Workplane("XY").circle(rid / 2).extrude(z1 - z0 + 2).translate((0, 0, z0 - 1))
    return outer.cut(inner)

def dir_from_latlon(lat_deg, lon_deg):
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))

def rot_to_dir(wp, d):
    """Rotate a +Z-built workplane so +Z points along d."""
    z = cq.Vector(0, 0, 1); v = cq.Vector(*d)
    ax = z.cross(v)
    if ax.Length < 1e-9:
        return wp if v.z > 0 else wp.rotate((0, 0, 0), (1, 0, 0), 180)
    ang = math.degrees(math.acos(max(-1, min(1, z.dot(v)))))
    return wp.rotate((0, 0, 0), (ax.x, ax.y, ax.z), ang)

# ---------------- D1 core shell ----------------
PORTS = []  # (name, dir, bore) filled by shell builder for report/drawings
def d1_core_shell():
    R, w = CORE_R, D["shell_wall"]
    outer = cq.Workplane("XY").sphere(R)
    inner = cq.Workplane("XY").sphere(R - w)
    body = outer.cut(inner)
    solids = [body.val()]
    # polar bosses (hub interface) both poles: embedded 100, protruding 200
    for sgn in (1, -1):
        z0 = (R - 100) if sgn > 0 else -(R - 100) - D["polar_boss_h"]
        boss = cq.Workplane("XY").circle(D["polar_boss_d"] / 2).extrude(D["polar_boss_h"]) \
            .translate((0, 0, z0))
        solids.append(boss.val())
    body = union_all(solids)
    # polar bores Dia360 (B3/shaft interface of record)
    for sgn in (1, -1):
        body = body.cut(cq.Workplane("XY").circle(HUB["bore"] / 2).extrude(1400)
                        .translate((0, 0, sgn * (R - 200) - (1400 if sgn < 0 else 0))))
    # equatorial + instrument bosses and bores
    port_defs = [("FUEL_FEED", (1, 0, 0), D["fuel_bore"], D["fuel_boss_d"], D["fuel_boss_h"]),
                 ("EXHAUST", (-1, 0, 0), D["exh_bore"], D["exh_boss_d"], D["exh_boss_h"])]
    for i in range(D["inst_count"]):
        d = dir_from_latlon(45, i * 90 + 45)
        port_defs.append((f"INST_{i+1}", d, D["inst_bore"], D["inst_boss_d"], D["inst_boss_h"]))
    for name, d, bore, bd, bh in port_defs:
        PORTS.append((name, d, bore))
        cen = tuple((R - 60) * x for x in d)
        body = body.union(cyl_along(bd / 2, bh + 120, d, cen))
        cen2 = tuple((R - 200) * x for x in d)
        body = body.cut(cyl_along(bore / 2, bh + 500, d, cen2))
    return body

# ---------------- port flanges with seal grooves ----------------
def flange_with_groove(fd, ft, bore, groove_id, groove_od, groove_depth=8.0):
    body = cq.Workplane("XY").circle(fd / 2).extrude(ft)
    body = body.faces(">Z").workplane().hole(bore)
    body = body.cut(annulus(groove_id, groove_od, ft - groove_depth, ft + 1))
    return body

def bolt_circle(body, n, pcd, hole_d, depth):
    for i in range(n):
        a = math.radians(i * 360.0 / n)
        body = body.cut(cq.Workplane("XY").circle(hole_d / 2).extrude(depth + 2)
                        .translate((pcd / 2 * math.cos(a), pcd / 2 * math.sin(a), -1)))
    return body

def stacks_at(n, pcd, d, grip, af, head_h, nut_h, z=0.0):
    out = []
    for i in range(n):
        a = math.radians(i * 360.0 / n)
        for s in bolt_stack(d, grip, af, head_h, nut_h):
            out.append(s.translate(cq.Vector(pcd / 2 * math.cos(a), pcd / 2 * math.sin(a), z)))
    return out

def d2_fuel_port():
    body = flange_with_groove(D["fuel_flange_d"], D["fuel_flange_t"], D["fuel_bore"], 380, 440)
    body = bolt_circle(body, D["fuel_bolts"], D["fuel_pcd"], 22, D["fuel_flange_t"])
    return body, stacks_at(D["fuel_bolts"], D["fuel_pcd"], 20, D["fuel_flange_t"], 30, 18, 18)

def d3_exhaust_port():
    body = flange_with_groove(D["exh_flange_d"], D["exh_flange_t"], D["exh_bore"], 580, 660)
    body = bolt_circle(body, D["exh_bolts"], D["exh_pcd"], 26, D["exh_flange_t"])
    return body, stacks_at(D["exh_bolts"], D["exh_pcd"], 24, D["exh_flange_t"], 36, 21, 21)

def d4_instrument_port():
    body = flange_with_groove(D["inst_flange_d"], D["inst_flange_t"], D["inst_bore"], 140, 180, 6)
    body = bolt_circle(body, D["inst_bolts"], D["inst_pcd"], 13.5, D["inst_flange_t"])
    plug = cq.Workplane("XY").circle(D["inst_bore"] / 2 - 2).extrude(20).translate((0, 0, 5))
    for i in range(4):
        a = math.radians(i * 90 + 45)
        plug = plug.cut(cq.Workplane("XY").circle(10).extrude(24)
                        .translate((28 * math.cos(a), 28 * math.sin(a), 3)))
    body = body.union(plug)
    return body, stacks_at(D["inst_bolts"], D["inst_pcd"], 12, D["inst_flange_t"], 19, 11, 10)

# ---------------- seals as modelled rings ----------------
def seal_ring(rid, rod, t, gap_deg=18.0):
    ring = annulus(rid, rod, -t / 2, t / 2)
    wedge = cq.Workplane("XY").box(rod, rod * math.tan(math.radians(gap_deg)) + 10, t + 4) \
        .translate((rod / 2, 0, 0))
    return ring.cut(wedge)

def metal_c_seal(bore, cs=30.0):
    """Port face seal: hollow C-section ring modelled as torus tube ring (round section shown, C-section noted)."""
    return cq.Workplane("XY").add(cq.Solid.makeTorus(bore / 2 + cs / 2, cs / 2,
                                                      cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))

def d6_port_seals():
    return [metal_c_seal(410).val(),                       # fuel groove Dia380-440 mid 410
            metal_c_seal(620).translate(cq.Vector(1500, 0, 0)).val(),  # exhaust, shown offset on sheet plate
            metal_c_seal(160).translate(cq.Vector(-800, 0, 0)).val()]   # instrument

# ---------------- D5 hub shaft ----------------
def d5_hub_shaft():
    L = D["shaft_len"]
    body = cq.Workplane("XY").circle(D["shaft_d"] / 2).extrude(L)
    # shaft keyway (DIN 6885): width 90, depth t1 26 from surface -> cut box
    kw = cq.Workplane("XY").box(D["key_len"], D["key_w"], 60).translate((0, 0, 0)) \
        .translate((0, D["shaft_d"] / 2 - 30 + 26, 200 + D["key_len"] / 2 - D["key_len"] / 2))
    # place keyway: x along shaft? shaft axis is Z here; keyway runs along Z at +Y side
    kw = cq.Workplane("XY").box(D["key_w"], 60, D["key_len"]) \
        .translate((0, D["shaft_d"] / 2 - 30 + 26, 300 + D["key_len"] / 2))
    body = body.cut(kw)
    solids = [body.val()]
    # parallel key seated in keyway (proud 19 into B3 hub keyway 21 deep of record)
    key = cq.Workplane("XY").box(D["key_w"], D["key_h"], D["key_len"]) \
        .translate((0, D["shaft_d"] / 2 - 26 + D["key_h"] / 2, 300 + D["key_len"] / 2))
    solids.append(key.val())
    # retaining collar + 2 set screws M20
    collar = cq.Workplane("XY").circle(D["collar_d"] / 2).extrude(D["collar_t"]).translate((0, 0, 1500))
    collar = collar.faces(">Z").workplane().hole(D["shaft_d"])
    solids.append(collar.val())
    for sgn in (1, -1):
        ss = cq.Workplane("XY").circle(10).extrude(90).rotate((0, 0, 0), (1, 0, 0), 90 * sgn) \
            .translate((0, sgn * (D["collar_d"] / 2 - 85), 1540))
        solids.append(ss.val())
        solids.append(hex_prism(30, 16).rotate((0, 0, 0), (1, 0, 0), 90 * sgn)
                      .translate((0, sgn * (D["collar_d"] / 2 + 2), 1540 - (8 if sgn > 0 else -8))).val())
    # locknut hex at shaft end (bore Dia360, thread not modelled - noted)
    nut = hex_prism(D["locknut_af"], D["locknut_t"]).translate((0, 0, L - 260))
    nut = nut.cut(cq.Workplane("XY").circle(D["shaft_d"] / 2).extrude(D["locknut_t"] + 2)
                  .translate((0, 0, L - 261)))
    solids.append(nut.val())
    return solids

# ---------------- D7 hub seal housing + rings ----------------
def d7_seal_housing():
    body = cq.Workplane("XY").circle(D["seal_housing_od"] / 2).extrude(D["seal_housing_t"])
    body = body.faces(">Z").workplane().hole(D["seal_housing_id"])
    # 3 internal seal grooves (rectangular, modelled cuts)
    for zc in (35, 75, 115):
        body = body.cut(annulus(D["seal_housing_id"] - 2, D["seal_ring_od"] + 4, zc - 11, zc + 11))
    body = bolt_circle(body, 8, 560, 17.5, D["seal_housing_t"])
    solids = [body.val()]
    for i, zc in enumerate((35, 75, 115)):
        solids.append(seal_ring(D["seal_ring_id"], D["seal_ring_od"], D["seal_ring_t"])
                      .translate((0, 0, zc)).val())
    solids += stacks_at(8, 560, 16, D["seal_housing_t"], 24, 14, 14)
    return solids

# ---------------- D8 hub-to-spine adapter ----------------
def d8_spine_adapter():
    body = cq.Workplane("XY").circle(D["spine_adapt_od"] / 2).extrude(D["spine_adapt_t"])
    body = body.faces(">Z").workplane().hole(D["spine_adapt_id"])
    # pilot recess for B3 flange Dia900 (DEFAULT fit H7/g6 noted)
    body = body.cut(cq.Workplane("XY").circle(452).extrude(12).translate((0, 0, D["spine_adapt_t"] - 12)))
    body = bolt_circle(body, D["spine_bolts"], D["spine_pcd"], 33, D["spine_adapt_t"])
    solids = [body.val()]
    # 8 gusset ribs on outer face (triangular plates, radial, t14)
    for i in range(8):
        a = math.degrees(math.radians(i * 45 + 22.5))
        rib = (cq.Workplane("XY").polyline([(0, 0), (240, 0), (0, 130)]).close().extrude(14)
               .rotate((0, 0, 0), (1, 0, 0), 90)
               .translate((D["spine_adapt_id"] / 2 + 10, 7, D["spine_adapt_t"]))
               .rotate((0, 0, 0), (0, 0, 1), a))
        solids.append(rib.val())
    solids += stacks_at(D["spine_bolts"], D["spine_pcd"], 30, D["spine_adapt_t"], 46, 27, 27)
    return solids

# ---------------- D9 hub-to-ring interface flange ----------------
def d9_ring_interface():
    body = cq.Workplane("XY").circle(D["ring_if_od"] / 2).extrude(D["ring_if_t"])
    boss = cq.Workplane("XY").circle(D["ring_boss_d"] / 2).extrude(D["ring_boss_h"]) \
        .translate((0, 0, D["ring_if_t"]))
    body = body.union(boss)
    body = body.cut(cq.Workplane("XY").circle(HUB["bore"] / 2).extrude(D["ring_if_t"] + D["ring_boss_h"] + 2)
                    .translate((0, 0, -1)))
    kw = cq.Workplane("XY").box(90, 24, D["ring_if_t"] + D["ring_boss_h"] + 2) \
        .translate((0, HUB["bore"] / 2 + 9, (D["ring_if_t"] + D["ring_boss_h"]) / 2))
    body = body.cut(kw)
    body = bolt_circle(body, D["ring_bolts"], D["ring_pcd"], 29, D["ring_if_t"])
    solids = [body.val()]
    # weld bead torus at boss foot a12 (record fillet size)
    solids.append(cq.Solid.makeTorus(D["ring_boss_d"] / 2 - 4, 12, cq.Vector(0, 0, D["ring_if_t"]),
                                     cq.Vector(0, 0, 1)))
    solids += stacks_at(D["ring_bolts"], D["ring_pcd"], 27, D["ring_if_t"], 41, 24, 24)
    return solids
