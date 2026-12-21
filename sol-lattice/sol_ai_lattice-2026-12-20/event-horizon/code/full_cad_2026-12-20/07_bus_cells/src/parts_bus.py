import math, sys
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params_bus import *

def hex_prism(af, h):
    r = af / math.sqrt(3.0)
    return cq.Workplane("XY").polygon(6, 2 * r).extrude(h)

def bolt_stack(d, grip, af, head_h, nut_h):
    """Full fastener stack: washer/head below z=0, shank, washer/nut above grip. Returns solids."""
    w_t = max(3.0, 0.15 * d)
    s = []
    s.append(cq.Workplane("XY").circle(0.9 * af).extrude(w_t).translate((0, 0, -w_t)).val())
    s.append(hex_prism(af, head_h).translate((0, 0, -w_t - head_h)).val())
    s.append(cq.Workplane("XY").circle(d / 2).extrude(grip + nut_h + 0.3 * d).translate((0, 0, -0.15 * d)).val())
    s.append(cq.Workplane("XY").circle(0.9 * af).extrude(w_t).translate((0, 0, grip)).val())
    s.append(hex_prism(af, nut_h).translate((0, 0, grip + w_t)).val())
    return s

def box(x, y, z, cx=0, cy=0, cz=0):
    return cq.Workplane("XY").box(x, y, z).translate((cx, cy, cz)).val()

def cyl_x(r, ln, cx=0, cy=0, cz=0):
    return cq.Workplane("XY").circle(r).extrude(ln).rotate((0, 0, 0), (0, 1, 0), 90).translate((cx - ln / 2, cy, cz)).val()

def cyl_y(r, ln, cx=0, cy=0, cz=0):
    return cq.Workplane("XY").circle(r).extrude(ln).rotate((0, 0, 0), (1, 0, 0), -90).translate((cx, cy - ln / 2, cz)).val()

def T(solids, mat):
    return [(s, mat) for s in solids]

STACK_H = LAM_N * LAM_T + (LAM_N - 1) * LAM_GAP   # 375 mm

# ---------------- BUS1 segment bar stack (one polarity) ----------------
def bar_stack(length=BAR_LEN, with_fasteners=True):
    out = []
    z0 = -STACK_H / 2
    for i in range(LAM_N):
        out.append((box(length, LAM_W, LAM_T, 0, 0, z0 + LAM_T / 2 + i * (LAM_T + LAM_GAP)), "copper"))
    for xc in (-length / 2 + 400, 0, length / 2 - 400):   # clamp channels top+bottom
        out.append((box(200, LAM_W + 60, 15, xc, 0, STACK_H / 2 + 7.5), "steel"))
        out.append((box(200, LAM_W + 60, 15, xc, 0, -STACK_H / 2 - 7.5), "steel"))
        if with_fasteners:
            for (bx, by) in [(xc - 70, 140), (xc - 70, -140), (xc + 70, 140), (xc + 70, -140)]:
                for s in bolt_stack(16, STACK_H + 30, 24, 14, 14):
                    out.append((s.translate(cq.Vector(bx, by, -STACK_H / 2 - 15)), "steel"))
    return out

# ---------------- BUS2 segment joint splice kit ----------------
def joint_splice(stubs=True, with_fasteners=True):
    out = []
    if stubs:
        z0 = -STACK_H / 2
        for side in (-1, 1):
            for i in range(LAM_N):
                out.append((box(500, LAM_W, LAM_T, side * 270, 0, z0 + LAM_T / 2 + i * (LAM_T + LAM_GAP)), "copper"))
    # silver-faced contact plates top + bottom (copper, silver face noted on drawing)
    out.append((box(760, LAM_W + 20, 14, 0, 0, STACK_H / 2 + 7), "copper"))
    out.append((box(760, LAM_W + 20, 14, 0, 0, -STACK_H / 2 - 7), "copper"))
    for sy in (-1, 1):  # side fishplates
        out.append((box(760, 12, 300, 0, sy * (LAM_W / 2 + 6), 0), "copper"))
    if with_fasteners:
        for bx in (-300, -180, -60, 60, 180, 300):
            for by in (-90, 90):
                for s in bolt_stack(24, STACK_H + 28, 36, 21, 21):
                    out.append((s.translate(cq.Vector(bx, by, -STACK_H / 2 - 14)), "steel"))
    return out

# ---------------- BUS3 standoff insulator (single revolved shed profile + caps) ----------------
def standoff_insulator(with_fasteners=True):
    # shed profile built from primitives, unioned to one solid: base Dia116, core Dia68,
    # 3 shed tori (outer Dia172), neck Dia104 -- profile of record on drawing BUS3
    body = cq.Workplane("XY").circle(58).extrude(16)
    body = body.union(cq.Workplane("XY").circle(34).extrude(199).translate((0, 0, 16)))
    for zz in (64, 112, 160):
        body = body.union(cq.Workplane("XY").add(cq.Solid.makeTorus(60, 26, cq.Vector(0, 0, zz))))
    body = body.union(cq.Workplane("XY").circle(52).extrude(13).translate((0, 0, 202)))
    out = [(body.val(), "epoxy")]
    out.append((box(320, 360, 25, 0, 0, 227.5), "steel"))            # saddle / cap plate
    out.append((cq.Workplane("XY").circle(10).extrude(45).translate((0, 0, 240)).val(), "steel"))  # M20 stud
    if with_fasteners:
        for (bx, by) in [(140, 150), (140, -150), (-140, 150), (-140, -150)]:  # saddle M16 stacks
            for s in bolt_stack(16, 25, 24, 14, 14):
                out.append((s.translate(cq.Vector(bx, by, 215)), "steel"))
    return out

# ---------------- BUS4 terminal lug (twin palm, clamped to bar end) ----------------
def terminal_lug(with_fasteners=True):
    out = []
    for sgn in (1, -1):
        palm = cq.Workplane("XY").box(560, LAM_W + 20, 25).translate((0, 0, sgn * (STACK_H / 2 + 12.5)))
        for by in (-90, 90):  # external connection holes Dia26 at x=+215 (beyond bar end)
            palm = palm.cut(cq.Workplane("XY").circle(13).extrude(30)
                            .translate((215, by, sgn * (STACK_H / 2 + 12.5) - 15)))
        out.append((palm.val(), "copper"))
    # palm connection holes (through both palms, beyond bar end zone x +180..+250)
    body_top = None
    if with_fasteners:
        for bx in (-180, -60, 60, 180):
            for by in (-90, 90):
                for s in bolt_stack(24, STACK_H + 50, 36, 21, 21):
                    out.append((s.translate(cq.Vector(bx, by, -STACK_H / 2 - 25)), "steel"))
    return out

def lug_holes_cutter():
    cuts = []
    for bx in (215,):
        for by in (-90, 90):
            cuts.append(cq.Workplane("XY").circle(13).extrude(STACK_H + 120).translate((bx, by, -STACK_H / 2 - 60)).val())
    return cuts

# ---------------- BUS5 dump resistor (fleet single) ----------------
def dump_resistor():
    out = []
    PX, PY, PZ, PT = 1350.0, DUMP_PLATE[0], DUMP_PLATE[1], DUMP_PLATE[2]  # stack length X, plate Y, Z, thick
    for (px, py) in [(-PX / 2, -PY / 2), (-PX / 2, PY / 2), (PX / 2, -PY / 2), (PX / 2, PY / 2)]:
        out.append((box(60, 60, PZ + 240, px, py, (PZ + 240) / 2 - 120), "steel"))  # corner posts
    out.append((box(PX + 200, PY + 200, 40, 0, 0, -140), "steel"))                 # base frame
    for i in range(DUMP_PLATES):
        x = -PX / 2 + 22.5 + i * 45.0
        out.append((box(PT, PY, PZ, x, 0, PZ / 2), "stainless"))                   # resistive plate
    for rz in (250, 550, 850):  # 3 tie rods with epoxy spacer sleeves between plates
        out.append((cyl_x(14, PX + 120, 0, 0, rz), "steel"))
        for i in range(DUMP_PLATES - 1):
            x = -PX / 2 + 45 + i * 45.0
            out.append((cyl_x(30, 34, x + 17 - 17, 0, rz) if False else
                        cq.Workplane("XY").circle(30).extrude(34).rotate((0, 0, 0), (0, 1, 0), 90)
                        .translate((x + 5, 0, rz)).val(), "epoxy"))
    for i in range(DUMP_PLATES - 1):  # serpentine straps alternating ends
        x = -PX / 2 + 22.5 + i * 45.0 + 22.5
        sy = 1 if i % 2 == 0 else -1
        out.append((box(37, 120, 20, x, sy * (PY / 2 - 60), PZ + 10), "copper"))
    for sx in (-1, 1):  # terminal end plates, 20-tap array (2 rows x 10)
        plate = cq.Workplane("XY").box(35, PY + 120, PZ + 120).translate((sx * (PX / 2 + 60), 0, PZ / 2))
        for r in range(2):
            for c in range(10):
                hx, hy = sx * (PX / 2 + 60), -PY / 2 + 80 + c * (PY - 160) / 9
                hz = 300 if r == 0 else 700
                plate = plate.cut(cq.Workplane("XY").circle(13).extrude(37)
                                  .rotate((0, 0, 0), (0, 1, 0), 90).translate((hx - 18, hy, hz)))
        out.append((plate.val(), "copper"))
    for sy in (-1, 1):  # guard panels with vent slots
        panel = cq.Workplane("XY").box(PX + 160, 8, PZ + 160).translate((0, sy * (PY / 2 + 90), PZ / 2))
        for k in range(12):
            panel = panel.cut(cq.Workplane("XY").box(80, 10, PZ - 100)
                              .translate((-PX / 2 + 60 + k * (PX - 40) / 11, sy * (PY / 2 + 90), PZ / 2)))
        out.append((panel.val(), "steel"))
    return out

# ---------------- BUS6 sealed segment cell enclosure ----------------
def cell_enclosure(with_fasteners=True):
    L, W, H = CELL
    out = []
    out.append((box(L, W, 12, 0, 0, 6), "steel"))                                # floor
    for sy in (-1, 1):
        out.append((box(L, 12, 876, 0, sy * (W / 2 - 6), 450), "steel"))       # side walls
    for sx in (-1, 1):
        out.append((box(12, W - 24, 876, sx * (L / 2 - 6), 0, 450), "steel"))  # end walls
    for sy in (-1, 1):  # lid flange bars
        out.append((box(L + 80, 90, 16, 0, sy * (W / 2 + 15), 896), "steel"))
    for sx in (-1, 1):
        out.append((box(90, W - 60, 16, sx * (L / 2 + 15), 0, 896), "steel"))
    for (gx, gy, gl, gw) in [(0, W / 2 + 15, L + 60, 34), (0, -(W / 2 + 15), L + 60, 34),
                             (L / 2 + 15, 0, 34, W - 40), (-(L / 2 + 15), 0, 34, W - 40)]:
        out.append((box(gl, gw, 8, gx, gy, 908), "rubber"))                     # gasket ring (4 legs, closed)
    out.append((box(L + 80, W + 120, 14, 0, 0, 919), "steel"))                  # lid
    # arc vent on +X end wall: duct + flanges + rupture disc
    out.append((cyl_x(200, 260, L / 2 + 130, 0, 560), "steel"))
    out.append((cq.Workplane("XY").add(cq.Solid.makeTorus(232, 18, cq.Vector(L / 2 + 20, 0, 560), cq.Vector(1, 0, 0))).val(), "steel"))
    out.append((cq.Workplane("XY").add(cq.Solid.makeTorus(232, 18, cq.Vector(L / 2 + 250, 0, 560), cq.Vector(1, 0, 0))).val(), "steel"))
    disc = cq.Workplane("XY").circle(196).extrude(4).rotate((0, 0, 0), (0, 1, 0), 90).translate((L / 2 + 130, 0, 560))
    disc = disc.cut(cq.Workplane("XY").box(6, 380, 1.5).translate((L / 2 + 130, 0, 560)))   # score cross
    disc = disc.cut(cq.Workplane("XY").box(6, 1.5, 380).translate((L / 2 + 130, 0, 560)))
    out.append((disc.val(), "stainless"))
    if with_fasteners:  # lid bolts M16 around flange
        pts = []
        for k in range(9):
            pts.append((-L / 2 + 100 + k * (L - 200) / 8, W / 2 + 15)); pts.append((-L / 2 + 100 + k * (L - 200) / 8, -(W / 2 + 15)))
        for k in range(4):
            pts.append((L / 2 + 15, -W / 2 + 200 + k * (W - 400) / 3)); pts.append((-(L / 2 + 15), -W / 2 + 200 + k * (W - 400) / 3))
        for (bx, by) in pts:
            for s in bolt_stack(16, 30, 24, 14, 14):
                out.append((s.translate(cq.Vector(bx, by, 890)), "steel"))
    return out

# ---------------- BUS7 breaker / clear-time interface (per segment) ----------------
def breaker_interface(detail=True):
    out = []
    out.append((box(1500, 560, 30, 0, 0, 15), "steel"))            # skid plate
    for sx in (-640, 640):
        out.append((box(40, 560, 120, sx, 0, 90), "steel"))       # end frames
    for i in range(BREAKER_BOTTLES):
        x = -625 + i * 250
        out.append((cq.Workplane("XY").circle(92).extrude(560).translate((x, 0, 150)).val(), "epoxy"))  # bottle body
        for k in range(3):  # shed rings on bottle
            out.append((cq.Workplane("XY").add(cq.Solid.makeTorus(104, 13, cq.Vector(x, 0, 260 + k * 150))).val(), "epoxy"))
        out.append((box(130, 130, 45, x, 0, 732), "copper"))      # top terminal
        out.append((box(130, 130, 45, x, 0, 128), "copper"))      # bottom terminal
        out.append((cq.Workplane("XY").circle(16).extrude(120).translate((x, 90, 30)).val(), "steel"))  # push rod
    out.append((cyl_x(22, 1400, 0, 150, 60), "steel"))            # common drive shaft
    out.append((box(220, 160, 200, -820, 0, 130), "steel"))       # spring drive housing
    out.append((box(300, 300, 30, -450, 0, 775), "copper"))       # main terminal palm A
    out.append((box(300, 300, 30, 450, 0, 775), "copper"))        # main terminal palm B
    return out

# ---------------- BUS8 control unit (FLAGGED DEFAULT D7-08) ----------------
def control_unit():
    out = []
    body = cq.Workplane("XY").box(600, 180, 400).translate((0, 0, 200))
    body = body.cut(cq.Workplane("XY").box(560, 150, 360).translate((0, -8, 200)))  # hollow enclosure
    out.append((body.val(), "aluminium"))
    out.append((box(600, 14, 400, 0, 97, 200), "aluminium"))      # lid / door plate
    out.append((box(520, 3, 320, 0, -40, 200), "pcb"))            # board outline only (flagged default)
    for (cx, cz, r) in [(-180, 300, 28), (-180, 120, 28)]:       # circular connector faces
        out.append((cyl_y(r, 30, cx, 112, cz), "steel"))
    for (cx, cz) in [(60, 300), (60, 200), (60, 100)]:            # rectangular connector faces
        out.append((box(120, 26, 60, cx, 112, cz), "steel"))
    for (fx, fz) in [(-260, 30), (260, 30), (-260, 370), (260, 370)]:
        out.append((box(80, 200, 20, fx, 0, fz), "steel"))        # mounting feet
    return out
