import math, os, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params_bus import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drawings")

class Sheet:
    def __init__(self, title, subtitle):
        self.e = []; self.title = title; self.sub = subtitle
    def line(self, x1, y1, x2, y2, w=1.4, c="#1a1a1a", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>')
    def rect(self, x, y, w, h, fill="none", c="#1a1a1a", lw=1.6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{c}" stroke-width="{lw}"{d}/>')
    def circ(self, x, y, r, fill="none", c="#1a1a1a", lw=1.6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{c}" stroke-width="{lw}"{d}/>')
    def txt(self, x, y, s, size=15, anchor="middle", bold=False, c="#1a1a1a"):
        w = ' font-weight="bold"' if bold else ""
        self.e.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{c}"{w} font-family="DejaVu Sans">{s}</text>')
    def dim_h(self, x1, x2, y, label, ty=None):
        self.line(x1, y, x2, y, 1.0, "#b00"); self.line(x1, y - 6, x1, y + 6, 1.0, "#b00"); self.line(x2, y - 6, x2, y + 6, 1.0, "#b00")
        self.e.append(f'<path d="M {x1} {y} l 10 -3.5 v 7 z" fill="#b00"/><path d="M {x2} {y} l -10 -3.5 v 7 z" fill="#b00"/>')
        self.txt((x1 + x2) / 2, (ty or y - 8), label, 14, c="#b00")
    def dim_v(self, y1, y2, x, label):
        self.line(x, y1, x, y2, 1.0, "#b00"); self.line(x - 6, y1, x + 6, y1, 1.0, "#b00"); self.line(x - 6, y2, x + 6, y2, 1.0, "#b00")
        self.e.append(f'<path d="M {x} {y1} l -3.5 10 h 7 z" fill="#b00"/><path d="M {x} {y2} l -3.5 -10 h 7 z" fill="#b00"/>')
        self.e.append(f'<text x="{x - 8}" y="{(y1 + y2) / 2}" font-size="14" text-anchor="middle" fill="#b00" font-family="DejaVu Sans" transform="rotate(-90 {x - 8} {(y1 + y2) / 2})">{label}</text>')
    def save(self, name, notes):
        W, H = 1240, 900
        body = "".join(self.e); notes_svg = ""
        for i, n in enumerate(notes):
            notes_svg += f'<text x="40" y="{H - 120 + i * 20}" font-size="14.5" fill="#1a1a1a" font-family="DejaVu Sans">{n}</text>'
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#fdfdf8"/>
<rect x="15" y="15" width="{W - 30}" height="{H - 30}" fill="none" stroke="#1a1a1a" stroke-width="2.5"/>
<text x="40" y="58" font-size="27" font-weight="bold" fill="#1a1a1a" font-family="DejaVu Sans">{self.title}</text>
<text x="40" y="84" font-size="16" fill="#444" font-family="DejaVu Sans">{self.sub}</text>
{body}{notes_svg}
<rect x="{W - 360}" y="{H - 78}" width="320" height="48" fill="none" stroke="#1a1a1a" stroke-width="1.5"/>
<text x="{W - 200}" y="{H - 56}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">EVENT HORIZON - SUBSYSTEM 07 BUS - PAPER CAD - DO NOT FABRICATE</text>
<text x="{W - 200}" y="{H - 38}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">UNITS mm - GEN TOL ISO 2768-mK UNLESS NOTED - 2026-12-20</text>
</svg>'''
        open(os.path.join(OUT, name + ".svg"), "w").write(svg)
        try:
            import cairosvg; cairosvg.svg2pdf(svg, write_to=os.path.join(OUT, name + ".pdf"))
        except Exception as ex:
            print("pdf skip", name, ex)

GEN = ["GENERAL TOLERANCE ISO 2768-mK. BREAK EDGES 0.5 MAX. RECORD VALUES MARKED (RECORD); STATED DEFAULTS MARKED (DEFAULT).",
       "BUS OF RECORD: 10 kV, TOTAL 5,403.3 kA, 20 SEGMENTS, PER-SEGMENT 270.165 kA, CLEAR 1 ms, DUMP R 1.851 mOhm."]

def bus1():
    s = Sheet("BUS1 SEGMENT BAR STACK", "One polarity, one segment - laminated copper - 270.165 kA per segment (RECORD split)")
    x0, y0, sc = 120, 330, 0.30
    s.rect(x0, y0, 3000 * sc, 260 * sc)
    s.dim_h(x0, x0 + 3000 * sc, y0 + 260 * sc + 36, "3000 RUN LENGTH (DEFAULT D7-03)")
    s.dim_v(y0, y0 + 260 * sc, x0 + 3000 * sc + 34, "260 LAMINA WIDTH")
    for xc in (400, 1500, 2600):
        s.rect(x0 + (xc - 100) * sc, y0 - 14, 200 * sc, 260 * sc + 28, fill="#ddd")
    s.txt(620, y0 - 30, "TOP VIEW - 3 CLAMP CHANNELS AT 400 / 1500 / 2600, EACH 4x M16 STACKS", 14.5)
    sy = 560
    for i in range(6):
        s.rect(200, sy + i * 21, 500, 18)
    s.dim_v(sy, sy + 6 * 21 - 3, 160, "STACK 375 = 6x60 + 5x3 GAP")
    s.txt(450, sy - 18, "END VIEW: 6 LAMINAE 260x60, AREA 93,600 mm2, J = 2.886 A/mm2 (DEFAULT D7-01/02)", 14.5)
    s.txt(950, sy + 60, "PAIR LOSS 80.5 kW/SEGMENT", 14); s.txt(950, sy + 84, "AT rho Cu 1.72e-8, L 3.0 m", 14)
    s.save("DRAWING_BUS1_SEGMENT_BAR_STACK", GEN + ["MATERIAL: COPPER LAMINAE 8960 kg/m3; CLAMPS STEEL. FINISH: CONTACT FACES SILVER PLATE 5 um (DEFAULT)."])
def bus2():
    s = Sheet("BUS2 SEGMENT JOINT SPLICE KIT", "Mid-segment joint - contact plates + fishplates + 12x M24")
    cx, cy, sc = 620, 380, 0.55
    s.rect(cx - 380 * sc, cy - 140 * sc, 760 * sc, 280 * sc)
    s.rect(cx - 250 * sc, cy - 130 * sc, 500 * sc, 260 * sc, fill="#eee")
    for bx in (-300, -180, -60, 60, 180, 300):
        for by in (-90, 90):
            s.circ(cx + bx * sc, cy + by * sc, 12 * sc)
    s.dim_h(cx - 380 * sc, cx + 380 * sc, cy + 140 * sc + 34, "760 CONTACT PLATE")
    s.txt(cx, cy - 140 * sc - 24, "TOP VIEW - CONTACT PLATES 760x280x14 TOP + BOTTOM, SILVER FACE TO BAR", 14.5)
    s.txt(cx, 620, "SIDE FISHPLATES 760x300x12 BOTH SIDES. 12x M24 (AF36) FULL STACKS, GRIP 403.", 14.5)
    s.txt(cx, 648, "JOINT RESISTANCE BUDGET: PLATE PAIR + INTERFACE - SEE REPORT SIZING TABLE.", 14.5)
    s.save("DRAWING_BUS2_JOINT_SPLICE_KIT", GEN + ["MATERIAL: COPPER PLATES; FASTENERS STEEL. TORQUE M24 TO VDI 2230 PRACTICE (DEFAULT)."])
def bus3():
    s = Sheet("BUS3 STANDOFF INSULATOR", "Ribbed shed profile - revolved single solid - supports bar stack at 265 mm")
    cx = 420
    s.rect(cx - 29, 560, 58, -340)
    for i, zz in enumerate((500, 404, 308)):
        s.rect(cx - 86, zz, 172, 12, fill="#ddd")
    s.rect(cx - 160, 196, 320, 25, fill="#bbb")
    s.dim_v(220, 560, cx - 190, "240 TOTAL (DEFAULT D7-05)")
    s.txt(cx, 160, "PROFILE: CORE Dia68, SHEDS Dia172 x3, BASE Dia116", 14.5)
    s.txt(cx, 640, "CREEPAGE ALONG PROFILE approx 640 mm AT 10 kV (RECORD VOLTAGE). M20 STUD ON TOP.", 14.5)
    s.txt(880, 300, "SADDLE PLATE 320x360x25 STEEL", 14); s.txt(880, 328, "4x M16 STACKS IN SADDLE", 14)
    s.txt(880, 356, "BASE: MECHANICAL FOOT ON CELL FLOOR", 14)
    s.save("DRAWING_BUS3_STANDOFF_INSULATOR", GEN + ["MATERIAL: GLASS-EPOXY 2200 kg/m3 (DEFAULT D7-05); CAPS/SADDLE STEEL. FINISH: SHEDS AS-MOULDED."])
def bus4():
    s = Sheet("BUS4 TERMINAL LUG", "Twin-palm lug clamped over bar end - connection holes beyond bar end")
    cx, cy, sc = 560, 400, 0.8
    s.rect(cx - 280 * sc, cy - 140 * sc, 560 * sc, 280 * sc)
    s.rect(cx - 160 * sc, cy - 130 * sc, 320 * sc, 260 * sc, fill="#eee")
    for by in (-90, 90):
        s.circ(cx + 215 * sc, cy + by * sc, 13 * sc)
    for bx in (-180, -60, 60, 180):
        for by in (-90, 90):
            s.circ(cx + bx * sc, cy + by * sc, 5, fill="#888")
    s.dim_h(cx - 280 * sc, cx + 280 * sc, cy + 140 * sc + 34, "560 PALM")
    s.txt(cx, cy - 140 * sc - 26, "TOP VIEW - PALMS 560x280x25 TOP + BOTTOM, 2x Dia26 HOLES AT x+215", 14.5)
    s.txt(cx, 640, "8x M24 CLAMP STACKS GRIP 425. BAR END SEATS BETWEEN PALMS, CLAMP ZONE x -160..+160.", 14.5)
    s.save("DRAWING_BUS4_TERMINAL_LUG", GEN + ["MATERIAL: COPPER PALMS; FASTENERS STEEL. CONTACT FACES SILVER PLATE 5 um (DEFAULT)."])
def bus5():
    s = Sheet("BUS5 DUMP RESISTOR", "Fleet single - R = 1.851 mOhm (RECORD) - absorbs 300.27-365.89 MJ fault event (RECORD)")
    x0, y0, sc = 130, 260, 0.62
    s.rect(x0, y0, 1590 * sc, 1120 * sc)
    for i in range(30):
        s.line(x0 + (60 + i * 45) * sc, y0 + 30, x0 + (60 + i * 45) * sc, y0 + 1090 * sc, 2.2)
    s.dim_h(x0, x0 + 1590 * sc, y0 + 1120 * sc + 34, "1590 OVER TERMINAL PLATES")
    s.dim_v(y0, y0 + 1120 * sc, x0 + 1590 * sc + 34, "1740 OVER GUARDS")
    s.txt(620, y0 - 26, "TOP VIEW - 30 STAINLESS PLATES 1500x1000x8 AT 45 PITCH, SERPENTINE STRAPS ALTERNATING", 14.5)
    s.txt(620, 700, "3 TIE RODS + EPOXY SPACERS. TERMINAL PLATES: 20-TAP ARRAY (2 ROWS x 10, Dia26) EACH END.", 14.5)
    s.txt(620, 728, "PLATE MASS 2,844 kg -&gt; DeltaT 257 K AT 365.89 MJ, cp 500. PEAK 54.03 GW AT 10 kV (RECORD).", 14.5)
    s.save("DRAWING_BUS5_DUMP_RESISTOR", GEN + ["MATERIAL: PLATES STAINLESS 7900; FRAME/GUARDS STEEL; STRAPS + TERMINALS COPPER; SPACERS EPOXY."])
def bus6():
    s = Sheet("BUS6 SEALED SEGMENT CELL ENCLOSURE", "Sealed segmented arc containment (RECORD concept) - one cell per segment, N=20 (RECORD)")
    x0, y0, sc = 110, 250, 0.27
    s.rect(x0, y0, 3560 * sc, 1540 * sc)
    s.rect(x0 + 30, y0 + 30, 3500 * sc, 1480 * sc, dash="6,4")
    s.dim_h(x0, x0 + 3560 * sc, y0 + 1540 * sc + 34, "3560 OVER LID (CELL BODY 3400)")
    s.dim_v(y0, y0 + 1540 * sc, x0 + 3560 * sc + 30, "1540 OVER LID (BODY 1300)")
    s.txt(620, y0 - 26, "TOP VIEW - LID + FLANGE, GASKET RING (DASHED) CLOSED 4-LEG, 26x M16 LID STACKS", 14.5)
    sy = 560
    s.rect(140, sy, 918, 200); s.circ(140 + 918 + 90, sy + 130, 62)
    s.txt(620, sy - 22, "END VIEW - ARC VENT Dia400 DUCT ON +X WALL, SCORED RUPTURE DISC Dia392, VENTED OUTWARD (RECORD DIRECTION)", 14.5)
    s.txt(620, sy + 250, "WALLS t12, FLOOR t12, LID t14, FLANGE 90 WIDE x16. HEIGHT OVER LID 926.", 14.5)
    s.save("DRAWING_BUS6_CELL_ENCLOSURE", GEN + ["MATERIAL: STEEL SHELL; GASKET EPDM-TYPE RUBBER 1200 (DEFAULT D7-04); DISC STAINLESS."])
def bus7():
    s = Sheet("BUS7 BREAKER / CLEAR-TIME INTERFACE", "Per segment - clears at 1 ms target (RECORD) - 6 parallel bottles (DEFAULT D7-07)")
    x0, y0 = 170, 300
    for i in range(6):
        x = x0 + i * 150
        s.rect(x, y0, 92, 280); s.circ(x + 46, y0 - 24, 30); s.circ(x + 46, y0 + 304, 30)
    s.dim_h(x0, x0 + 6 * 150 - 58, y0 + 360, "1500 SKID, BOTTLES AT 250 PITCH")
    s.txt(620, y0 - 70, "FRONT VIEW - BOTTLES Dia184 x560, 3 SHED RINGS EACH, Cu TERMINALS 130x130x45", 14.5)
    s.txt(620, 730, "COMMON DRIVE SHAFT Dia44 + PUSH RODS Dia32 + SPRING HOUSING 220x160x200.", 14.5)
    s.txt(620, 758, "MAIN PALMS 300x300x30 AT z775. PER-BOTTLE SHARE 45.03 kA AT SEGMENT CURRENT.", 14.5)
    s.save("DRAWING_BUS7_BREAKER_INTERFACE", GEN + ["MATERIAL: BOTTLE EPOXY SHELL; TERMINALS COPPER; FRAME/SHAFT STEEL. INTERRUPTER INTERNALS NOT MODELLED - INTERFACE GEOMETRY."])
def bus8():
    s = Sheet("BUS8 CONTROL UNIT - FLAGGED DEFAULT", "Stated-default detail ONLY (D7-08): enclosure + board outline + connector faces")
    cx, cy = 500, 400
    s.rect(cx - 300, cy - 200, 600, 400); s.rect(cx - 260, cy - 160, 520, 320, dash="6,4")
    for (x, y) in [(-180, -100), (-180, 100)]:
        s.circ(cx + x, cy + y, 28)
    for y in (-100, 0, 100):
        s.rect(cx + 0, cy + y - 30, 120, 60)
    s.dim_h(cx - 300, cx + 300, cy + 236, "600")
    s.dim_v(cy - 200, cy + 200, cx - 336, "400")
    s.txt(cx, cy - 250, "FRONT VIEW - BOARD OUTLINE DASHED 520x320x3, NO COMPONENTS MODELLED", 14.5)
    s.txt(cx, 720, "CONNECTORS: 2x CIRCULAR Dia56 FACES + 3x RECTANGULAR 120x60 FACES. DEPTH 180.", 14.5)
    s.txt(cx, 748, "THIS UNIT IS A STATED DEFAULT, NOT OF RECORD - FLAGGED IN DEFAULTS REGISTER D7-08.", 14.5, c="#b00")
    s.save("DRAWING_BUS8_CONTROL_UNIT", GEN + ["MATERIAL: ENCLOSURE ALUMINIUM; BOARD PCB OUTLINE; CONNECTOR FACES STEEL."])
def asm():
    s = Sheet("ASM ONE SEGMENT ASSEMBLY", "Cell + bar pair + joint + lugs + insulators + breaker + control unit")
    x0, y0, sc = 80, 300, 0.24
    s.rect(x0, y0, 3560 * sc, 1540 * sc)
    for yy in (y0 + 470 * sc, y0 + 1070 * sc):
        s.rect(x0 + 60, yy, 3000 * sc, 260 * sc, fill="#e8d9a0")
    s.txt(620, y0 - 30, "PLAN - BARS AT y +/-280 INSIDE CELL, JOINT AT CENTRE, LUGS AT BOTH ENDS", 14.5)
    s.txt(620, 700, "BREAKER SKID OUTSIDE +X WALL (x 1600..3100 LOCAL), CONTROL UNIT ON +Y WALL.", 14.5)
    s.txt(620, 728, "8 INSULATORS (4 PER BAR AT x -1200/-400/+400/+1200). DUMP RESISTOR IS FLEET-SINGLE - SEE BUS5 + ROLL-UP.", 14.5)
    s.save("DRAWING_ASM_ONE_SEGMENT", GEN + ["ASSEMBLY STEP: ASM_ONE_SEGMENT.step. 20-SEGMENT ROLL-UP: ASM_20_SEGMENT_ROLLUP.step (FASTENER STACKS OMITTED THERE)."])

for fn in (bus1, bus2, bus3, bus4, bus5, bus6, bus7, bus8, asm):
    fn()
print("drawings done")

# ---- DXF (ezdxf): top-view outlines per part ----
try:
    import ezdxf
    outlines = {
        "BUS1_SEGMENT_BAR_STACK": ("rect", 3000, 260), "BUS2_JOINT_SPLICE_KIT": ("rect", 1260, 292),
        "BUS3_STANDOFF_INSULATOR": ("circ", 360, 0), "BUS4_TERMINAL_LUG": ("rect", 560, 280),
        "BUS5_DUMP_RESISTOR": ("rect", 1590, 1740), "BUS6_CELL_ENCLOSURE": ("rect", 3560, 1540),
        "BUS7_BREAKER_INTERFACE": ("rect", 1640, 560), "BUS8_CONTROL_UNIT": ("rect", 600, 400),
        "ASM_ONE_SEGMENT": ("rect", 4800, 1750)}
    for name, (kind, a, b) in outlines.items():
        doc = ezdxf.new(); msp = doc.modelspace()
        if kind == "rect":
            msp.add_lwpolyline([(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)], close=True)
        else:
            msp.add_circle((0, 0), a / 2)
        msp.add_text(f"{name} - EVENT HORIZON SUBSYSTEM 07 - PAPER CAD - TOP VIEW OUTLINE mm", dxfattribs={"height": 40}).set_placement((0, a / 2))
        doc.saveas(os.path.join(OUT, "DRAWING_" + name + ".dxf"))
    print("dxf done")
except Exception as ex:
    print("dxf skip", ex)
