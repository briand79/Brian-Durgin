import math, os, sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params_z import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drawings")

# Sheet class reused from EVENT_HORIZON_CAD_SOLIDS_2026-12-20/src/drawings.py (same toolchain/conventions)
class Sheet:
    def __init__(self, title, subtitle):
        self.e = []
        self.title = title; self.sub = subtitle
    def line(self, x1, y1, x2, y2, w=1.4, c="#1a1a1a", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>')
    def rect(self, x, y, w, h, fill="none", c="#1a1a1a", lw=1.6):
        self.e.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{c}" stroke-width="{lw}"/>')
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
        body = "".join(self.e)
        notes_svg = ""
        for i, n in enumerate(notes):
            notes_svg += f'<text x="40" y="{H - 120 + i * 20}" font-size="14.5" fill="#1a1a1a" font-family="DejaVu Sans">{n}</text>'
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#fdfdf8"/>
<rect x="15" y="15" width="{W - 30}" height="{H - 30}" fill="none" stroke="#1a1a1a" stroke-width="2.5"/>
<text x="40" y="58" font-size="27" font-weight="bold" fill="#1a1a1a" font-family="DejaVu Sans">{self.title}</text>
<text x="40" y="84" font-size="16" fill="#444" font-family="DejaVu Sans">{self.sub}</text>
{body}{notes_svg}
<rect x="{W - 360}" y="{H - 78}" width="320" height="48" fill="none" stroke="#1a1a1a" stroke-width="1.5"/>
<text x="{W - 200}" y="{H - 56}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">EVENT HORIZON 002 - PAPER CAD - DO NOT FABRICATE</text>
<text x="{W - 200}" y="{H - 38}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">UNITS mm - GEN TOL ISO 2768-mK UNLESS NOTED - 2026-12-20</text>
</svg>'''
        open(os.path.join(OUT, name + ".svg"), "w").write(svg)
        try:
            import cairosvg
            cairosvg.svg2pdf(svg, write_to=os.path.join(OUT, name + ".pdf"))
        except Exception as ex:
            print("pdf skip", name, ex)

GEN = ["GENERAL TOLERANCE ISO 2768-mK. BREAK EDGES 0.5 MAX. FITS: BORES H7, SHAFTS k6 UNLESS NOTED.",
       "ITEMS MARKED (DEFAULT) ARE STATED ENGINEERING DEFAULTS - NOT IN THE RECORD - BRIAN MAY RULE."]

def z1():
    s = Sheet("Z1 COPPER Z CONDUCTOR SEGMENT - LAYERED",
              "Silver-clad copper Z ring segment (A7) - composite former - 1 of 24, pitch 15 deg, span 14.6 deg (DEFAULT)")
    # plan view: arc segment schematic (SVG y-down: +angle = bottom of ring)
    cx, cy, sc = 300, 440, 0.0115
    for r, lbl, ly in [(11800, "R11800 INNER (DEFAULT)", 150), (12500, "R12500 CENTRELINE (RECORD)", 175), (13040, "R13040 OUTER", 200)]:
        s.circ(cx, cy, r * sc, dash="6,4" if r == 12500 else None)
        s.txt(468, ly, lbl, 12.5, anchor="start")
        s.line(cx + r * sc * 0.72, cy - r * sc * 0.72, 460, ly - 4, 0.8, "#888")
    a1, a2 = math.radians(82.7), math.radians(97.3)
    s.line(cx + 11800 * sc * math.cos(a1), cy + 11800 * sc * math.sin(a1),
           cx + 13040 * sc * math.cos(a1), cy + 13040 * sc * math.sin(a1), 2.6, "#b00")
    s.line(cx + 11800 * sc * math.cos(a2), cy + 11800 * sc * math.sin(a2),
           cx + 13040 * sc * math.cos(a2), cy + 13040 * sc * math.sin(a2), 2.6, "#b00")
    s.txt(cx, cy + 185, "PLAN: SEGMENT WEDGE (RED) AT BOTTOM - SPAN 14.6 deg", 13.5)
    s.txt(cx, cy + 209, "ARC 3183 AT CENTRELINE - GAP 0.4 deg (87) TO SPLICE", 13.5)
    # SECTION A-A: radial stack (x = radial), axial vertical
    x0, y0, sx, sy = 700, 210, 0.36, 0.36   # radial 1240 -> 446 px, axial 1200 -> 432 px
    layers = [("COMPOSITE FORMER (DEFAULT rho 1600)", 900, 1000, "#8a8f98"),
              ("COPPER CONDUCTOR (RECORD PATH)", 300, 1120, "#b87333"),
              ("SILVER CLADDING t40 (RECORD A7)", 40, 1120, "#c0c0c0")]
    xx = x0
    for name, rt, ax, fill in layers:
        s.rect(xx, y0 + (1200 - ax) * sy / 2, rt * sx, ax * sy, fill=fill)
        xx += rt * sx
    for yy in (y0 + (1200 - 1120) * sy / 2, y0 + (1200 + 1120) * sy / 2 - 40 * sy):
        s.rect(x0 + 900 * sx, yy, 340 * sx, 40 * sy, fill="#c0c0c0")  # silver caps
    s.txt(x0 + 223, y0 - 26, "SECTION A-A - RADIAL STACK (INBOARD -> OUTBOARD)", 14.5, bold=True)
    s.dim_h(x0, x0 + 900 * sx, y0 + 470, "900 COMPOSITE (DEFAULT)")
    s.dim_h(x0 + 900 * sx, x0 + 1200 * sx, y0 + 470, "300 Cu")
    s.dim_h(x0 + 1200 * sx, x0 + 1240 * sx, y0 + 470, "40 Ag", y0 + 462)
    s.dim_v(y0, y0 + 1200 * sy, x0 + 1240 * sx + 46, "1200 AXIAL TOTAL (DEFAULT)")
    s.dim_v(y0 + 40 * sy, y0 + 1160 * sy, x0 - 30, "1120 Cu/Ag")
    s.txt(x0 + 223, y0 + 520, "SILVER CAPS t40 BOTH AXIAL FACES OVER Cu+Ag (DEFAULT). CHANNEL 180 WIDE x 45 DEEP", 13)
    s.txt(x0 + 223, y0 + 544, "IN EACH Cu AXIAL FACE, SEALED BY CAP (DEFAULT). END PLATES Ag t3 BOTH ENDS.", 13)
    s.save("DRAWING_Z1_CONDUCTOR_SEGMENT", GEN + [
        "RECORD: CENTRELINE R12500 / Dia25000; SILVER CLADDING A7 (Cu REMAINS CONDUCTOR PATH); COMPOSITE FORMER (LIGHTER RULING).",
        "MASS 16,383 kg PER SEGMENT (Cu 9,372 / Ag 2,516 / COMPOSITE 4,495 - SEE REPORT). FINISH: Ag OUTER Ra 1.6, FACES Ra 3.2."])

def z2():
    s = Sheet("Z2 SEGMENT SPLICE JOINT",
              "Bolted + brazed splice between Z1 segments - full fastener stacks modelled")
    # top view: tangent horizontal, radial vertical
    x0, y0 = 130, 200
    s.rect(x0, y0, 700, 300, fill="#e8ddc8")
    s.rect(x0 + 330, y0 + 20, 40, 260, fill="#c0c0c0")
    s.txt(x0 + 350, y0 - 16, "TOP VIEW: FLANGES t40 x2 + Ag SHIM t4 - JOINT AT CENTRE", 14)
    for fx in (x0 + 60, x0 + 640):
        s.rect(fx, y0 - 30, 90, 360, fill="#b87333")
    s.txt(x0 + 350, y0 + 356, "OUTER STRAP (TOP, RADIAL OUT): 520 LONG x 940 WIDE, Cu + Ag SKIN t8, BRAZE a12 ALL LONG EDGES", 13)
    s.dim_h(x0, x0 + 700, y0 + 400, "SECTION WIDTH 1240 RADIAL (R11800-R13040)")
    # side view: axial vertical
    sy0 = 560
    s.rect(x0, sy0, 700, 130)
    for i, fx in enumerate([x0 + 90, x0 + 250, x0 + 410, x0 + 570]):
        s.circ(fx, sy0 + 30, 13); s.circ(fx, sy0 + 100, 13)
    s.txt(x0 + 350, sy0 - 14, "SIDE: 8x M24 STACKS (4 RADIAL x 2 AXIAL AT +-400), GRIP 84, AF36", 14)
    s.txt(x0 + 350, sy0 + 168, "STRAP BOLTS: OUTER 8x M16 RADIAL - INNER STRAP 440x800 + 6x M16 RADIAL - BRAZE BEADS a12 MODELLED", 13)
    s.txt(950, 300, "JOINT COUNT: 24 (ONE PER SEGMENT PITCH)", 14.5, bold=True)
    s.txt(950, 340, "BRAZE SYMBOL: FILLET a12, ALL LONG EDGES, BOTH STRAPS", 13.5)
    s.txt(950, 380, "SHIM: Ag t4, CONDUCTOR ZONE 300 x 1120", 13.5)
    s.save("DRAWING_Z2_SEGMENT_SPLICE", GEN + [
        "FASTENERS: 8x M24 (GRIP 84) + 8x M16 OUTER + 6x M16 INNER = 22 FULL WASHER/HEAD/SHANK/WASHER/NUT STACKS PER JOINT.",
        "MASS 1,539 kg PER JOINT. FLANGES BRAZED TO SEGMENT ENDS (BEAD a12 PERIMETER, DEFAULT) - BOLTS CLAMP FLANGE-TO-FLANGE."])

def z3z4():
    s = Sheet("Z3 TRACK STRIP + Z4 BEARING CLIP / BALLS - COPPER Z",
              "Copper Z track/bearing interface (002: bearings X/Y/Z) - strip 12 of record - balls only, no race/housing")
    x0, y0 = 90, 260
    s.rect(x0, y0, 900, 64); s.txt(x0 + 450, y0 - 18, "DEVELOPED VIEW: STRIP ON SEGMENT INNER FACE R11800", 14.5)
    s.dim_h(x0, x0 + 900, y0 + 100, "600 ARC LENGTH")
    s.dim_v(y0, y0 + 64, x0 + 940, "80 WIDE (DEFAULT)")
    for fx in (150, 450, 750):
        s.rect(x0 + fx, y0 + 14, 26, 36, fill="#ddd")
    s.txt(x0 + 450, y0 + 150, "3 KEYING TABS 40x20x10 INTO SEGMENT FACE (MECHANICAL KEYING OF RECORD)", 14)
    sy = 540
    s.rect(x0, sy, 300, 26); s.txt(x0 + 150, sy - 14, "SECTION: STRIP t12 (RECORD), RUNNING FACE R11788", 14)
    s.dim_v(sy, sy + 26, x0 + 330, "12")
    s.circ(700, sy + 60, 60); s.circ(700, sy + 60, 4, fill="#b00")
    s.txt(700, sy + 160, "Si3N4 BALL Dia120 (DEFAULT) - TANGENT ON STRIP FACE, +4 EMBED", 14)
    s.txt(1010, sy + 30, "CLIP: FACE + 2 SIDE PLATES,", 14)
    s.txt(1010, sy + 54, "2x M12 STACKS (RECORD PATTERN)", 14)
    s.save("DRAWING_Z3_Z4_TRACK_BEARING", GEN + [
        "MATERIAL: HARDENED STEEL STRIP (RECORD FIX), BALLS Si3N4 (RECORD A30). FINISH: STRIP FACE Ra 0.4 GROUND.",
        "COUNTS: 124 STRIP SEGMENTS PER RING (600 ARC AT R11800, LAST TRIMMED); 24 CLIP+BALL SETS (DEFAULT 1/SEGMENT).",
        "NOTE: EARLIER GOLD-ONLY BEARING NOTE SUPERSEDED FOR 002 BY THE 002 BENCH RULING (BEARINGS X/Y/Z, Cu Z TO WOBBLER)."])

def z5():
    s = Sheet("Z5 WOBBLER CONNECTION FLANGE - COPPER Z",
              "Copper Z to 360 deg wobbler (002 of record) - joint geometry DEFAULT, connection of record")
    cx, cy = 360, 430
    s.circ(cx, cy, 220); s.circ(cx, cy, 184, dash="5,4"); s.circ(cx, cy, 96)
    for i in range(12):
        a = math.radians(i * 30)
        s.circ(cx + 184 * math.cos(a), cy + 184 * math.sin(a), 13.2)
    s.dim_h(cx - 220, cx + 220, cy + 256, "Dia1100 FLANGE DISC (DEFAULT)")
    s.txt(cx, cy + 296, "12x Dia33 ON PCD Dia920 (DEFAULT) - M30 STACKS", 14)
    sx, sy = 740, 250
    s.rect(sx, sy + 130, 320, 40); s.rect(sx + 55, sy + 40, 210, 90); s.rect(sx + 10, sy, 300, 40)
    s.txt(sx + 160, sy + 200, "SECTION: FOOT t40 / BOSS h90 / DISC t45", 14)
    s.dim_h(sx, sx + 320, sy + 236, "BORE Dia480 H7 + KEYWAY 110x26 (DEFAULT, DIN 6885)")
    s.txt(900, 560, "FOOT: 1100x1100x40, 8x M20 STACKS ON 760 PITCH", 14.5)
    s.txt(900, 590, "BOSS Dia720 - BRAZE BEAD a12 TORUS AT FOOT (MODELLED)", 14.5)
    s.txt(900, 620, "6 GUSSET RIBS 245x90 t16 FOOT->BOSS", 14.5)
    s.txt(900, 650, "MOUNTS ON Z1 AXIAL FACE AT SEGMENT CENTRE - 1 PER RING (DEFAULT COUNT)", 14.5)
    s.save("DRAWING_Z5_WOBBLER_FLANGE", GEN + [
        "MATERIAL: STEEL 7850 (DEFAULT). FINISH Ra 3.2, BORE Ra 1.6. MASS 846 kg.",
        "ENVELOPE: FOOT AT AXIAL +600, DISC TOP AT +775 - INSIDE COPPER ENVELOPE +-900 (RECORD)."])

def zsub():
    s = Sheet("Z SUBASSEMBLY - ONE SEGMENT STATION + FULL RING",
              "Z1 + Z2 splice at +7.5 deg + Z3 strip + Z4 clip/balls + Z5 wobbler flange on +axial face")
    cx, cy = 430, 450
    for r, lbl in [(290, "Cu Z OUTER R13040"), (272, "CENTRELINE R12500 (RECORD)"), (257, "INNER R11800")]:
        s.circ(cx, cy, r, dash="6,4" if "CENTRELINE" in lbl else None)
        s.txt(cx + r * 0.72, cy - r * 0.72 - 8, lbl, 12.5)
    s.circ(cx + 290, cy, 13, fill="#b87333"); s.txt(cx + 290, cy - 26, "Z2 SPLICE (AT 15 deg PITCH)", 12.5, bold=True)
    s.circ(cx, cy - 290, 12, fill="#b87333"); s.txt(cx + 34, cy - 290, "Z5 WOBBLER FLANGE STATION", 12.5, bold=True)
    s.txt(920, 280, "FULL RING: 24x Z1 SEGMENTS + 24x Z2 SPLICES", 14.5, bold=True)
    s.txt(920, 315, "124x Z3 STRIP SEGMENTS - 24x Z4 CLIP/BALL SETS - 1x Z5", 14)
    s.txt(920, 360, "RING Dia: OUTER 26080 / CENTRELINE 25000 (RECORD) / INNER 23600", 14)
    s.txt(920, 395, "ENVELOPE BAND R11600-R13400 (+-900 RECORD): ALL PARTS INSIDE", 14)
    s.txt(920, 440, "BALL INNER EXTENT R11672 - CLEAR OF ENVELOPE INNER R11600", 14)
    s.txt(920, 485, "SPIN OF RECORD: 0.50 RPM VIA 3000:1 (002) - Z AXIS 360 deg", 14)
    s.save("DRAWING_Z_SUBASSEMBLY", GEN + ["FLEET MASS 431,729 kg (SEE REPORT FOR PER-PART / PER-MATERIAL BREAKDOWN)."])

z1(); z2(); z3z4(); z5(); zsub()
print("drawings done:", sorted(os.listdir(OUT)))
