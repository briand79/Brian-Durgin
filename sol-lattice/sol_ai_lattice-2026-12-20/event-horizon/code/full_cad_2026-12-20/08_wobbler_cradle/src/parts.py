import math, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *

def hex_prism(af, h):
    r = af / math.sqrt(3.0)
    return cq.Workplane("XY").polygon(6, 2 * r).extrude(h)

def bolt_stack(d, grip, af=None, head_h=None, nut_h=None):
    """Full washer/head/shank/washer/nut stack; head below z=0, grip above."""
    af = af or 1.5 * d; head_h = head_h or 0.9 * d; nut_h = nut_h or 0.9 * d
    w_t = max(3.0, 0.15 * d); out = []
    out.append(cq.Workplane("XY").circle(0.9 * af).extrude(w_t).translate((0, 0, -w_t)).val())
    out.append(hex_prism(af, head_h).translate((0, 0, -w_t - head_h)).val())
    out.append(cq.Workplane("XY").circle(d / 2).extrude(grip + nut_h + 0.3 * d).translate((0, 0, -0.15 * d)).val())
    out.append(cq.Workplane("XY").circle(0.9 * af).extrude(w_t).translate((0, 0, grip)).val())
    out.append(hex_prism(af, nut_h).translate((0, 0, grip + w_t)).val())
    return out

def annulus(od, idd, h, z=0.0):
    w = cq.Workplane("XY").circle(od / 2).extrude(h).translate((0, 0, z))
    if idd > 0:
        w = w.faces(">Z").workplane(offset=-h).hole(idd) if False else w.cut(
            cq.Workplane("XY").circle(idd / 2).extrude(h + 2).translate((0, 0, z - 1)))
    return w.val()

def bearing(pitch_R, ball_d, n, outer, inner, z=0.0):
    """Races + balls. outer/inner = (OD, ID, h). Returns solids list."""
    solids = [annulus(*outer, z=z), annulus(*inner, z=z + (outer[2] - inner[2]) / 2)]
    # ball groove tori (visual groove lines on race faces)
    solids.append(cq.Solid.makeTorus(pitch_R, ball_d * 0.06, cq.Vector(0, 0, z + outer[2] / 2)))
    for i in range(n):
        a = math.radians(i * 360.0 / n)
        solids.append(cq.Workplane("XY").sphere(ball_d / 2).translate(
            (pitch_R * math.cos(a), pitch_R * math.sin(a), z + outer[2] / 2)).val())
    return solids

def weld_bead(length, leg=17.0):
    """Triangular fillet bead (leg 17 -> throat ~12, of record)."""
    return (cq.Workplane("XY").polyline([(0, 0), (leg, 0), (0, leg)]).close()
            .extrude(length)).val()

# ============ W1 slew bearing (races + balls, hardened steel / Si3N4 balls) ====
def w1_slew_bearing():
    return bearing(D["slew_pitch_R"], D["slew_ball_d"], D["slew_balls"],
                   D["slew_outer"], D["slew_inner"])

# ============ W2 rotating table + ring gear + drive pinion ====================
def w2_table_drive():
    solids = [cq.Workplane("XY").circle(D["table_d"] / 2).extrude(D["table_t"]).translate((0, 0, 300)).val(),
              annulus(3400, 2400, 120, z=180)]  # table skirt ring
    # ring gear teeth: 60 modelled teeth boxes on rim OD
    for i in range(D["ring_teeth"]):
        a = math.radians(i * 360.0 / D["ring_teeth"])
        t = (cq.Workplane("XY").box(160, 300, 160).translate((D["table_d"] / 2 + 60, 0, 380))
             .rotate((0, 0, 0), (0, 0, 1), math.degrees(a)))
        solids.append(t.val())
    # drive pinion: shaft + hub + 12 teeth, axis vertical, meshing rim at +X
    px = D["table_d"] / 2 + 140 + D["pinion_d"] / 2 - 160
    solids.append(cq.Workplane("XY").circle(D["pinion_d"] / 2).extrude(220).translate((px, 0, 290)).val())
    solids.append(cq.Workplane("XY").circle(110).extrude(560).translate((px, 0, 120)).val())
    for i in range(D["pinion_teeth"]):
        a = math.radians(i * 360.0 / D["pinion_teeth"])
        t = (cq.Workplane("XY").box(120, 150, 200).translate((px + D["pinion_d"] / 2 + 40, 0, 400))
             .rotate((px, 0, 0), (0, 0, 1), math.degrees(a)))
        solids.append(t.val())
    # 12x M30 table bolt stacks on PCD 3200
    for i in range(12):
        a = math.radians(i * 30)
        for s in bolt_stack(30, 200, 46, 27, 27):
            solids.append(s.translate(cq.Vector(1600 * math.cos(a), 1600 * math.sin(a), 300)))
    return solids

# ============ W3 tilt yoke + cross shaft + sectioned housing ==================
def w3_yoke_housing():
    solids = []
    # sectioned housing: shell with 90 deg wedge removed (section view built in)
    shell = annulus(D["housing_od"], D["housing_id"], D["housing_h"], z=-800)
    wedge = (cq.Workplane("XY").box(5000, 5000, 900).translate((2500, 2500, -850))).val()
    solids.append(cq.Workplane("XY").add(shell).cut(cq.Workplane("XY").add(wedge)).val())
    # housing base flange ring + 16x M24 stacks
    solids.append(annulus(4400, 4000, 80, z=-880))
    for i in range(16):
        a = math.radians(i * 22.5)
        for s in bolt_stack(24, 80, 36, 21, 21):
            solids.append(s.translate(cq.Vector(2100 * math.cos(a), 2100 * math.sin(a), -880)))
    # yoke cheeks (2) astride cross shaft, axis X at z=+500 above table
    for sx in (-1250, 1250):
        solids.append(cq.Workplane("XY").box(D["yoke_cheek_t"], 1600, 1500)
                      .translate((sx, 0, 1250)).val())
        # a12 weld beads at cheek feet (both sides)
        for sy in (-820, 820):
            b = weld_bead(360)
            solids.append(b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90 if sy > 0 else -90)
                          .translate(cq.Vector(sx - 180, sy, 500)))
    # cross shaft Dia600 along X + tilt bearings (races+balls) at each cheek
    solids.append(cq.Workplane("XY").circle(D["yoke_shaft_d"] / 2).extrude(3300)
                  .rotate((0, 0, 0), (0, 1, 0), 90).translate((-1650, 0, 2000)).val())
    return solids

def w3_tilt_bearings():
    """Tilt bearings modelled in shaft-axis (X) orientation, centred at origin."""
    out = []
    for s in bearing(D["tilt_pitch_R"], D["tilt_ball_d"], D["tilt_balls"],
                     (1280, 1080, 200), (920, 620, 180)):
        out.append(s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90).translate(cq.Vector(-100, 0, 0)))
    return out

# ============ W4 top flange — copper Z drive interface ========================
def w4_top_flange():
    solids = [annulus(D["top_flange_d"], D["top_bore_d"], D["top_flange_t"], z=0)]
    solids.append(annulus(1800, 1200, 160, z=120))  # pilot boss ring
    solids.append(cq.Solid.makeTorus(880, 12, cq.Vector(0, 0, 120)))  # a12 weld bead torus (record size)
    for i in range(D["top_bolts"]):
        a = math.radians(i * 360.0 / D["top_bolts"])
        for s in bolt_stack(D["top_bolt_d"], 120, 54, 32, 32):
            solids.append(s.translate(cq.Vector(950 * math.cos(a), 950 * math.sin(a), 0)))
    return solids

# ============ C1 cradle base frame, 48 m ======================================
def c1_base_frame():
    B = CRADLE_BASE; s = D["beam"]; w = D["beam_wall"]; solids = []
    def beam_x(length, y, z=0.0):  # hollow box beam along X
        outer = cq.Workplane("XY").box(length, s, s).translate((0, y, z + s / 2)).val()
        inner = cq.Workplane("XY").box(length - 2 * w, s - 2 * w, s - 2 * w).translate((0, y, z + s / 2)).val()
        return cq.Workplane("XY").add(outer).cut(cq.Workplane("XY").add(inner)).val()
    def beam_y(length, x, z=0.0):
        outer = cq.Workplane("XY").box(s, length, s).translate((x, 0, z + s / 2)).val()
        inner = cq.Workplane("XY").box(s - 2 * w, length - 2 * w, s - 2 * w).translate((x, 0, z + s / 2)).val()
        return cq.Workplane("XY").add(outer).cut(cq.Workplane("XY").add(inner)).val()
    off = B / 2 - s / 2
    solids += [beam_x(B, off), beam_x(B, -off), beam_y(B, off), beam_y(B, -off)]
    for f in (-0.5, 0.0, 0.5):  # cross beams through centre + at ring radii lines
        solids.append(beam_x(B - 2 * s, f * (B - 2 * s)))
        solids.append(beam_y(B - 2 * s, f * (B - 2 * s)))
    # corner + joint gusset plates 400x400x12 (of record plate) with a12 weld beads
    for (gx, gy) in [(off, off), (off, -off), (-off, off), (-off, -off), (0, 0),
                     (off, 0), (-off, 0), (0, off), (0, -off)]:
        solids.append(cq.Workplane("XY").box(400, 400, 12).translate((gx, gy, s + 6)).val())
        solids.append(weld_bead(380).translate(cq.Vector(gx - 190, gy - 200, s + 12)))
    return solids

# ============ C2 saddle assembly: post + load cell + conforming head + jack ===
def load_cell():
    """Modelled load cell: body + button + cable gland + cable stub."""
    out = [annulus(D["loadcell_body_d"], 0, D["loadcell_body_h"], z=0),
           cq.Workplane("XY").circle(D["loadcell_button_d"] / 2).extrude(45).translate((0, 0, D["loadcell_body_h"])).val(),
           cq.Workplane("XY").circle(90).extrude(18).translate((0, 0, -18)).val()]  # base flange
    # cable gland: hex + barrel on body side (+X), cable stub bent down
    out.append(hex_prism(46, 30).rotate((0, 0, 0), (0, 1, 0), 90)
               .translate((D["loadcell_body_d"] / 2, 0, 110)).val())
    out.append(cq.Workplane("XY").circle(11).extrude(260).rotate((0, 0, 0), (0, 1, 0), 90)
               .translate((D["loadcell_body_d"] / 2 + 28, 0, 110)).val())
    out.append(cq.Workplane("XY").circle(11).extrude(180).translate(
        (D["loadcell_body_d"] / 2 + 288, 0, -70)).val())
    return out

def c2_saddle():
    solids = []
    pw, pd, ph = D["post"]
    solids.append(cq.Workplane("XY").box(1400, 1400, 60, centered=(True, True, False)).val())  # base plate
    # levelling jack under post: screw + foot pad + handwheel (see also C3 foot)
    solids.append(cq.Workplane("XY").circle(D["jack_screw_d"] / 2).extrude(300).translate((0, 0, -300)).val())
    solids.append(cq.Workplane("XY").circle(D["foot_pad_d"] / 2).extrude(D["foot_pad_t"]).translate((0, 0, -360)).val())
    solids.append(cq.Solid.makeTorus(210, 28, cq.Vector(0, 0, -120)))  # handwheel
    for i in range(4):  # handwheel spokes
        a = math.radians(i * 90)
        solids.append(cq.Workplane("XY").box(400, 36, 36).rotate((0, 0, 0), (0, 0, 1), math.degrees(a)).translate((0, 0, -120)).val())
    solids.append(cq.Workplane("XY").box(pw, pd, ph, centered=(True, True, False)).translate((0, 0, 60)).val())  # post
    # post gusset ribs x4 + a12 weld beads
    for ang in (0, 90, 180, 270):
        rib = (cq.Workplane("XY").polyline([(0, 0), (420, 0), (0, 700)]).close().extrude(24)
               .translate((pw / 2 - 12, -12, 60)).rotate((0, 0, 0), (0, 0, 1), ang))
        solids.append(rib.val())
    zc = 60 + ph
    for s in load_cell():
        solids.append(s.translate(cq.Vector(0, 0, zc + 18)))
    zh = zc + 18 + D["loadcell_body_h"] + 45
    hw, hd, hh = D["saddle_head"]
    head = cq.Workplane("XY").box(hw, hd, hh, centered=(True, True, False)).translate((0, 0, zh))
    # concave conforming cut: cylinder axis Y, radius saddle_head_R, top of head
    cut = (cq.Workplane("XY").circle(D["saddle_head_R"]).extrude(hw + 200)
           .rotate((0, 0, 0), (0, 0, 1), 90).rotate((0, 0, 0), (1, 0, 0), 0)
           .translate((-hw / 2 - 100, 0, zh + hh - 120 + D["saddle_head_R"])))
    # rebuild cut properly: cylinder along X axis
    cut = cq.Workplane("XY").add(cq.Solid.makeCylinder(D["saddle_head_R"], hw + 400,
           cq.Vector(-hw / 2 - 200, 0, zh + hh - 120 + D["saddle_head_R"]), cq.Vector(1, 0, 0)))
    head = head.cut(cut)
    solids.append(head.val())
    # 4x M24 anchor stacks through base plate corners
    for (ax, ay) in [(550, 550), (550, -550), (-550, 550), (-550, -550)]:
        for s in bolt_stack(24, 60, 36, 21, 21):
            solids.append(s.translate(cq.Vector(ax, ay, 0)))
    return solids, zh + hh  # solids, head top z (before conforming cut datum)

# ============ C3 levelling foot assembly ======================================
def c3_levelling_foot():
    solids = [cq.Workplane("XY").circle(D["foot_pad_d"] / 2).extrude(D["foot_pad_t"]).val(),
              cq.Workplane("XY").circle(200).extrude(90).translate((0, 0, 60)).val(),  # swivel boss
              cq.Workplane("XY").sphere(95).translate((0, 0, 150)).val(),              # ball swivel
              cq.Workplane("XY").circle(D["jack_screw_d"] / 2).extrude(700).translate((0, 0, 150)).val(),
              hex_prism(190, 110).translate((0, 0, 420)).val(),                        # adjusting hex nut
              cq.Solid.makeTorus(230, 30, cq.Vector(0, 0, 700))]                       # handwheel
    for i in range(4):
        a = math.radians(i * 90)
        solids.append(cq.Workplane("XY").box(440, 38, 38).rotate((0, 0, 0), (0, 0, 1), math.degrees(a)).translate((0, 0, 700)).val())
    for i in range(4):  # 4x M20 anchor stacks on pad PCD 520
        a = math.radians(i * 90 + 45)
        for s in bolt_stack(20, 60, 30, 18, 18):
            solids.append(s.translate(cq.Vector(260 * math.cos(a), 260 * math.sin(a), 0)))
    return solids
