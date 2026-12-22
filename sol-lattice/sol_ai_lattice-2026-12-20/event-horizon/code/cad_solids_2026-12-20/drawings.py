import io
import math, os, sys, json
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drawings")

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
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as output:
            output.write(svg)
        drawing = svg2rlg(io.BytesIO(svg.encode("utf-8")))
        if drawing is None:
            raise ValueError("could not convert drawing to PDF: " + name)
        renderPDF.drawToFile(drawing, os.path.join(OUT, name + ".pdf"))

GEN = ["GENERAL TOLERANCE ISO 2768-mK. BREAK EDGES 0.5 MAX. FITS: BORES H7, SHAFTS k6 UNLESS NOTED.",
       "ITEMS MARKED (DEFAULT) ARE STATED ENGINEERING DEFAULTS - NOT IN THE RECORD - BRIAN MAY RULE."]

def b1():
    s = Sheet("B1 NODE GUSSET BRACKET", "Brass spine node plate - of record 400x400x12 - weld 12 mm fillet of record")
    cx, cy, sc = 330, 420, 0.72
    s.rect(cx - 200 * sc, cy - 200 * sc, 400 * sc, 400 * sc)
    for (x, y) in [(150, 150), (150, -150), (-150, 150), (-150, -150), (150, 0), (-150, 0), (0, 150), (0, -150)]:
        s.circ(cx + x * sc, cy - y * sc, 11 * sc)
    s.circ(cx, cy, 80 * sc); s.circ(cx, cy, 62 * sc, dash="5,4")
    s.dim_h(cx - 200 * sc, cx + 200 * sc, cy + 200 * sc + 34, "400")
    s.dim_h(cx - 150 * sc, cx + 150 * sc, cy - 200 * sc - 26, "300 PITCH (8x Dia22 / M20)", cy - 200 * sc - 34)
    s.dim_v(cy - 200 * sc, cy + 200 * sc, cx - 200 * sc - 34, "400")
    sx, sy = 760, 300
    s.rect(sx, sy, 288, 12 * 3); s.rect(sx + 94, sy - 90, 100, 90)
    s.txt(sx + 144, sy + 70, "SIDE: plate t12, boss h30, bore Dia124 (DEFAULT pilot)", 14)
    s.dim_h(sx, sx + 288, sy + 40, "400")
    s.txt(330, 130, "TOP VIEW - 4 gusset ribs 180x120 t10 at 45 deg diagonals, 12 fillet beads both feet", 14.5)
    s.save("DRAWING_B1_NODE_GUSSET_BRACKET", GEN + [
        "MATERIAL: BRASS 8500 kg/m3. FINISH: Ra 3.2. FASTENERS: 8x M20 (AF30) WASHER+NUT STACKS, GRIP 12.",
        "WELD: 12 mm FILLET (RECORD) AT RIB FEET + BOSS, SYMBOL: FILLET a12 ALL ROUND BOSS. MASS 25.0 kg."])
def b2():
    s = Sheet("B2 TRACK STRIP SEGMENT + CLIP + BEARING BALLS", "Gold ring bore - strip 12 thick of record - mechanical keying of record")
    x0, y0 = 90, 300
    s.rect(x0, y0, 900, 64); s.txt(x0 + 450, y0 - 18, "DEVELOPED VIEW (ARC R20430 bore, DEFAULT)", 14.5)
    s.dim_h(x0, x0 + 900, y0 + 100, "600 ARC LENGTH")
    s.dim_v(y0, y0 + 64, x0 + 940, "80 WIDE (DEFAULT)")
    for fx in (150, 450, 750):
        s.rect(x0 + fx, y0 + 14, 26, 36, fill="#ddd")
    s.txt(x0 + 450, y0 + 150, "3 KEYING TABS 40x20x10 ON OUTER FACE", 14)
    sy = 560
    s.rect(x0, sy, 300, 26); s.txt(x0 + 150, sy - 14, "SECTION: strip t12 (RECORD)", 14)
    s.dim_v(sy, sy + 26, x0 + 330, "12")
    s.circ(700, sy + 60, 60); s.circ(700, sy + 60, 4, fill="#b00")
    s.txt(700, sy + 160, "Si3N4 BALL Dia120 (DEFAULT) - CONTACT ON STRIP FACE, TANGENT +4 EMBED", 14)
    s.txt(1000, sy + 40, "CLIP: U 110 WIDE, 2x M12", 14)
    s.save("DRAWING_B2_TRACK_STRIP", GEN + [
        "MATERIAL: HARDENED STEEL STRIP (RECORD FIX), BALLS Si3N4 (RECORD A30). FINISH: STRIP FACE Ra 0.4 GROUND.",
        "MASS: STRIP SEGMENT 4.7 kg; CLIP+BALLS SET 15.1 kg. BALLS ONLY - NO RACE/HOUSING (RECORD)."])
def b3():
    s = Sheet("B3 POLAR HUB BRACKET", "Shared polar hub, gold pair - steel")
    cx, cy = 360, 430
    s.circ(cx, cy, 225); s.circ(cx, cy, 130); s.circ(cx, cy, 180, dash="5,4"); s.circ(cx, cy, 180 * 0 + 90)
    for i in range(8):
        a = math.radians(i * 45)
        s.circ(cx + 180 * math.cos(a), cy + 180 * math.sin(a), 13)
    s.dim_h(cx - 225, cx + 225, cy + 262, "Dia900 (DEFAULT)")
    s.txt(cx, cy + 300, "8x Dia26 ON PCD Dia720 (DEFAULT) - M24 STACKS", 14)
    sx, sy = 760, 260
    s.rect(sx, sy, 200, 40); s.rect(sx + 30, sy - 60, 140, 60)
    s.txt(sx + 100, sy + 80, "SECTION: flange t40 + boss h60", 14)
    s.dim_h(sx, sx + 200, sy + 110, "BORE Dia360 H7, KEYWAY 90 WIDE x 21 (DEFAULT, DIN 6885)")
    s.save("DRAWING_B3_HUB_BRACKET", GEN + [
        "MATERIAL: STEEL 7850. WELD: BOSS FILLET RING a9 MODELLED AS TORUS BEAD. FINISH Ra 3.2, BORE Ra 1.6.",
        "MASS 223.4 kg (BRACKET ONLY, INCL 8x M24 STACKS IN STEP ASSEMBLY FILE)."])
def b4():
    s = Sheet("B4 CRYSTAL THROUGH-MOUNT", "Gold ring wall mount - brass flange, steel bezel + retaining ring")
    cx, cy, sc = 350, 430, 0.55
    s.rect(cx - 350 * sc, cy - 350 * sc, 700 * sc, 700 * sc)
    s.circ(cx, cy, 280 * sc); s.circ(cx, cy, 220 * sc); s.circ(cx, cy, 210 * sc, dash="5,4")
    for (x, y) in [(-310, -310), (-310, 310), (310, -310), (310, 310)]:
        s.circ(cx + x * sc, cy + y * sc, 9 * sc)
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        s.circ(cx + 250 * sc * math.cos(a), cy + 250 * sc * math.sin(a), 6.5 * sc)
    s.dim_h(cx - 350 * sc, cx + 350 * sc, cy + 350 * sc + 30, "700")
    s.dim_v(cy - 350 * sc, cy + 350 * sc, cx - 350 * sc - 30, "700")
    s.txt(cx, cy + 350 * sc + 66, "FLANGE t25 - BORE Dia440 - CRYSTAL Dia420 (DEFAULT) THROUGH-MOUNT (RECORD A2)", 14)
    s.txt(900, 300, "SIDE STACK: flange 25 / bezel 30 / ret ring 12", 14.5)
    s.dim_h(790, 1010, 340, "TOTAL 67")
    s.save("DRAWING_B4_CRYSTAL_MOUNT", GEN + [
        "FASTENERS: 4x M16 (FLANGE) + 8x M12 (BEZEL, PCD Dia500). 4 GUSSET RIBS 130x90 t8.",
        "MATERIAL: FLANGE BRASS, BEZEL STEEL. FINISH Ra 3.2, SEAT FACE Ra 1.6. MASS 110.4 kg."])
def cables_sheet():
    s = Sheet("C1 / C2 / C3 CABLE RUNS", "Every run modelled: path, bend radii, clamps, end connectors - no tube labelled cable")
    s.txt(620, 130, "C1 SPINE RUN (ONE BAY, REPEATS x32)", 16, bold=True)
    s.line(90, 190, 1014, 190, 5); s.circ(90, 190, 30); s.circ(1014, 190, 30)
    s.dim_h(90, 1014, 240, "BAY PITCH 2936 (RECORD) - CABLE Dia64 (DEFAULT)")
    s.txt(620, 268, "CONNECTORS BOTH ENDS: BODY Dia110x180, HEX AF101, GLAND TAPER 40, 2 COUPLING RINGS - CLAMPS AT 500/1468/2436", 13.5)
    s.txt(620, 330, "C2 CRYSTAL FEED (ONE STATION, REPEATS x10 PER RING)", 16, bold=True)
    s.e.append('<path d="M 200 470 A 20580 20580 0 0 1 260 380" fill="none" stroke="#1a1a1a" stroke-width="5" transform="translate(0,-60) scale(1)"/>')
    s.txt(620, 420, "ARC R20580 (BORE ROUTE, DEFAULT) - 36 deg STATION ARC 12940 LONG - Dia40 - CONNECTORS Dia70x120 - CLAMPS AT 1/4 1/2 3/4", 13.5)
    s.txt(620, 500, "C3 PINION DRIVE RUN", 16, bold=True)
    s.line(120, 560, 470, 560, 5); s.line(470, 560, 470, 720, 5); s.line(470, 720, 760, 720, 5)
    s.dim_h(120, 470, 600, "900"); s.dim_v(560, 720, 510, "1000 DROP")
    s.txt(760, 770, "BENDS R300 (=6x Dia50) x2 - CONNECTORS Dia84x140 BOTH ENDS - CLAMPS x2", 13.5)
    s.save("DRAWING_CABLES_C1_C2_C3", GEN + [
        "CABLE COMPOSITE DENSITY 4500 kg/m3 (DEFAULT). P-CLAMP: BAND t7, LEG, M12 BOLT+NUT - EVERY CLAMP MODELLED.",
        "MASSES: C1 65.3 kg/BAY - C2 80.6 kg/STATION - C3 45.1 kg/RUN (FITTINGS AT STEEL, CABLE AT COMPOSITE)."])
def pinion_sheet(ax):
    d = json.load(open(os.path.join(ROOT, "build_results.json")))["pinion_dims"][ax]
    s = Sheet(f"P-{ax} DRIVE PINION - {d['teeth']} TEETH", f"Final stage 30:1 of record - ring {d['ring_teeth']}T - true involute 20 deg PA")
    cx, cy = 350, 430
    s.circ(cx, cy, 200); s.circ(cx, cy, 200 * d["pitch_d"] / d["tip_d"], dash="5,4"); s.circ(cx, cy, 200 * d["root_d"] / d["tip_d"])
    s.circ(cx, cy, 200 * d["bore"] / d["tip_d"])
    s.dim_h(cx - 200, cx + 200, cy + 240, f"TIP Dia{d['tip_d']:.1f}")
    s.txt(cx, cy + 285, f"PITCH Dia{d['pitch_d']:.2f} (MODULE {d['module']} x {d['teeth']}T, RECORD) - ROOT Dia{d['root_d']:.1f}", 14)
    sx, sy = 740, 250
    s.rect(sx, sy, 400 * 0.55, 130); s.rect(sx + 40, sy + 130, 320 * 0.55, 40)
    s.txt(sx + 110, sy + 210, "SIDE: face 400 (DEFAULT), hub boss 60", 14)
    s.dim_h(sx, sx + 220, sy - 26, "FACE 400 (DEFAULT)", sy - 34)
    s.txt(900, 560, f"BORE Dia{d['bore']:.0f} H7 (DEFAULT)", 14.5)
    s.txt(900, 590, f"KEYWAY {d['keyway_w']:.0f} WIDE x t2 {d['keyway_t2']:.0f} (DIN 6885)", 14.5)
    s.txt(900, 620, f"SET SCREW M{d['setscrew']:.0f} OVER KEYWAY + RETAINING GROOVE", 14.5)
    s.txt(900, 650, "TOOTH: ADDENDUM 1.00m - DEDENDUM 1.25m", 14.5)
    s.save(f"DRAWING_P_{ax}_PINION", GEN + [
        "MATERIAL: STEEL 7850. FINISH: FLANKS Ra 0.8 GROUND, BORE Ra 1.6. BACKLASH 0.5 AT RIM (RECORD DEFAULT).",
        f"LEWIS CHECK OF RECORD: ~35 MPa AT 200 FACE / 14 MPa AT 500 - 400 FACE SITS BETWEEN, RE-CHECKED IN REPORT."])
def assembly_sheet():
    s = Sheet("ASSEMBLY - BRACKETS / CABLES / PINIONS IN PLACE", "Joint-by-joint list in report - hub/pole contact intended, as in the 2026-12-17 sweep")
    cx, cy = 480, 450
    for r, lbl in [(300, "GOLD X R21.43"), (257, "GOLD Y R18.305 (proj)"), (210, "BRASS R14.955 (proj)"), (176, "COPPER R12.50 (proj)")]:
        s.circ(cx, cy, r, dash="6,4" if "proj" in lbl else None)
        s.txt(cx + r * 0.72, cy - r * 0.72 - 8, lbl, 13)
    s.circ(cx + 300, cy, 14, fill="#c9a227"); s.txt(cx + 300, cy - 26, "B4", 13, bold=True)
    s.circ(cx - 310, cy - 60, 12, fill="#c9a227"); s.txt(cx - 310, cy - 86, "P-X MESH", 13, bold=True)
    s.circ(cx, cy - 300, 12, fill="#c9a227"); s.txt(cx + 30, cy - 300, "B3 HUB (POLE)", 13, bold=True)
    s.txt(950, 300, "JOINTS: J1 node bolts M20 x8/node - J2 strip keying tabs x3/segment", 14)
    s.txt(950, 330, "J3 clip M12 x2 - J4 hub bolts M24 x8 - J5 mount M16 x4 + M12 x8", 14)
    s.txt(950, 360, "J6 cable connectors (threaded coupling) - J7 clamps M12", 14)
    s.txt(950, 390, "J8 pinion bore H7/k6 + key + M24/M20 set screw - J9 gear mesh 30:1", 14)
    s.txt(950, 450, "CLEARANCE RE-RUN: WORST GAPS 0.499 / 1.025 / 0.429 m - ALL > 0.40 FLOOR", 14.5, bold=True)
    s.save("DRAWING_ASSEMBLY", GEN + ["SEE REPORT FOR THE FULL JOINT-BY-JOINT ASSEMBLY LIST AND CLEARANCE TABLE."])

b1(); b2(); b3(); b4(); cables_sheet()
for ax in ("X", "Y", "BRASS"):
    pinion_sheet(ax)
assembly_sheet()
print("drawings done:", sorted(os.listdir(OUT)))
