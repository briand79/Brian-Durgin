import math, os, sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from spine_params import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drawings")
os.makedirs(OUT, exist_ok=True)
DATA = json.load(open(os.path.join(ROOT, "build_results.json")))
GEO = DATA["geometry"]

class Sheet:
    def __init__(self, title, subtitle):
        self.e = []; self.title = title; self.sub = subtitle
    def line(self, x1, y1, x2, y2, w=1.4, c="#1a1a1a", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>')
    def rect(self, x, y, w, h, fill="none", c="#1a1a1a", lw=1.6):
        self.e.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{c}" stroke-width="{lw}"/>')
    def circ(self, x, y, r, fill="none", c="#1a1a1a", lw=1.6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{c}" stroke-width="{lw}"{dash and d or d}/>')
    def txt(self, x, y, s, size=15, anchor="middle", bold=False, c="#1a1a1a"):
        w = ' font-weight="bold"' if bold else ""
        self.e.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{c}"{w} font-family="DejaVu Sans">{s}</text>')
    def dim_h(self, x1, x2, y, label, ty=None):
        self.line(x1, y, x2, y, 1.0, "#b00"); self.line(x1, y-6, x1, y+6, 1.0, "#b00"); self.line(x2, y-6, x2, y+6, 1.0, "#b00")
        self.e.append(f'<path d="M {x1} {y} l 10 -3.5 v 7 z" fill="#b00"/><path d="M {x2} {y} l -10 -3.5 v 7 z" fill="#b00"/>')
        self.txt((x1+x2)/2, (ty or y-8), label, 14, c="#b00")
    def dim_v(self, y1, y2, x, label):
        self.line(x, y1, x, y2, 1.0, "#b00"); self.line(x-6, y1, x+6, y1, 1.0, "#b00"); self.line(x-6, y2, x+6, y2, 1.0, "#b00")
        self.e.append(f'<path d="M {x} {y1} l -3.5 10 h 7 z" fill="#b00"/><path d="M {x} {y2} l -3.5 -10 h 7 z" fill="#b00"/>')
        self.e.append(f'<text x="{x-8}" y="{(y1+y2)/2}" font-size="14" text-anchor="middle" fill="#b00" font-family="DejaVu Sans" transform="rotate(-90 {x-8} {(y1+y2)/2})">{label}</text>')
    def save(self, name, notes):
        W, H = 1240, 900
        body = "".join(self.e)
        notes_svg = ""
        for i, n in enumerate(notes):
            notes_svg += f'<text x="40" y="{H-140+i*20}" font-size="14.5" fill="#1a1a1a" font-family="DejaVu Sans">{n}</text>'
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#fdfdf8"/>
<rect x="15" y="15" width="{W-30}" height="{H-30}" fill="none" stroke="#1a1a1a" stroke-width="2.5"/>
<text x="40" y="58" font-size="27" font-weight="bold" fill="#1a1a1a" font-family="DejaVu Sans">{self.title}</text>
<text x="40" y="84" font-size="16" fill="#444" font-family="DejaVu Sans">{self.sub}</text>
{body}{notes_svg}
<rect x="{W-360}" y="{H-78}" width="320" height="48" fill="none" stroke="#1a1a1a" stroke-width="1.5"/>
<text x="{W-200}" y="{H-56}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">EVENT HORIZON 002 - SUBSYSTEM 03 BRASS SPINE - PAPER CAD</text>
<text x="{W-200}" y="{H-38}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">UNITS mm - GEN TOL ISO 2768-mK - DO NOT FABRICATE - 2026-12-20</text>
</svg>'''
        open(os.path.join(OUT, name + ".svg"), "w").write(svg)
        try:
            import cairosvg
            cairosvg.svg2pdf(svg, write_to=os.path.join(OUT, name + ".pdf"))
        except Exception as ex:
            print("pdf skip", name, ex)

GEN = ["GENERAL TOLERANCE ISO 2768-mK. BREAK EDGES 0.5 MAX. MATERIAL: BRASS (RHO 8500) UNLESS NOTED.",
       "ITEMS MARKED (DEFAULT) ARE STATED ENGINEERING DEFAULTS - NOT IN THE RECORD - BRIAN MAY RULE."]

def s1():
    s = Sheet("S1 LONGERON SEGMENT", "Hollow lattice longeron of record - one chord per bay, 8 lines x 32 bays = 256 off")
    x0, y0, sc = 180, 330, 0.26
    L = GEO["longeron_chord_mm"] * sc
    s.rect(x0, y0, L, LONG_OD * sc)
    s.rect(x0, y0 + (LONG_OD - LONG_ID) / 2 * sc, L, LONG_ID * sc, fill="#fdfdf8")
    s.line(x0 - 30, y0 + LONG_OD / 2 * sc, x0 + L + 30, y0 + LONG_OD / 2 * sc, 0.8, "#888", "10 6")
    s.dim_h(x0, x0 + L, y0 + 130, f"CHORD {GEO['longeron_chord_mm']:.1f}  (= BAY PITCH {GEO['bay_pitch_mm']:.2f} ARC, OF RECORD)")
    s.dim_v(y0, y0 + LONG_OD * sc, x0 + L + 70, "OD 280 (DEFAULT SECTION)")
    s.dim_v(y0 + (LONG_OD - LONG_ID) / 2 * sc, y0 + (LONG_OD + LONG_ID) / 2 * sc, x0 + L + 120, "ID 230.8")
    cx, cy = 300, 620
    s.circ(cx, cy, LONG_OD / 2 * 0.55); s.circ(cx, cy, LONG_ID / 2 * 0.55)
    s.txt(cx, cy + 130, "SECTION A-A: AREA 19 730 mm2 (OF RECORD) - SPLICE STRESS 98 MPa, MARGIN 1.43x (OF RECORD)", 14)
    s.save("DRAWING_S1_LONGERON", GEN + [
        "WALL 24.6. SECTION SIZED SO AREA EQUALS THE 2026-12-17 RECORD AREA 0.01973 m2 EXACTLY.",
        "ENDS SQUARE CUT FOR NODE HUB BORE Dia284; SPLICES PER S5. MASS PER SEGMENT ON REPORT."])

def s2():
    s = Sheet("S2 DIAGONAL + S2B FACE STRUT", "Diagonal Dia180 OF RECORD, a12 fillet of record - Warren zig-zag per bay (DEFAULT pattern)")
    x0, y0 = 150, 300
    dx, dy = 760, 150
    for wdt, yy in ((DIAG_OD * 0.42, y0),):
        s.line(x0, yy + wdt / 2, x0 + dx, yy + dy + wdt / 2, wdt, "#1a1a1a")
        s.line(x0, yy + wdt / 2, x0 + dx, yy + dy + wdt / 2, DIAG_ID * 0.42, "#fdfdf8")
    s.txt(x0 + dx / 2, y0 - 30, f"DIAGONAL: CENTRELINE LENGTH {GEO['diagonal_len_mm']:.1f}, RISE = FACE CHORD {GEO['face_strut_len_mm']:.1f}", 15, bold=True)
    s.dim_h(x0, x0 + dx, y0 + dy + 190, "BAY PITCH PROJECTION 2936.4")
    s.txt(x0 + 20, y0 + 60, "a12 FILLET BEAD, BOTH ENDS, ALL ROUND (OF RECORD)", 14, anchor="start")
    s.txt(x0 + 20, y0 + 84, "THROAT AREA 4 798 mm2 - DESIGN 0.483 MN - 101 MPa vs HAZ 140 - MARGIN 1.39x (ALL OF RECORD)", 14, anchor="start")
    y1 = 640
    s.rect(150, y1, GEO["face_strut_len_mm"] * 0.9, HOOP_OD * 0.9)
    s.rect(150, y1 + (HOOP_OD - HOOP_ID) / 2 * 0.9, GEO["face_strut_len_mm"] * 0.9, HOOP_ID * 0.9, fill="#fdfdf8")
    s.dim_h(150, 150 + GEO["face_strut_len_mm"] * 0.9, y1 + 150, f"S2B FACE STRUT {GEO['face_strut_len_mm']:.1f} - Dia120 x 8 (DEFAULT) - a8 BEADS (DEFAULT)")
    s.save("DRAWING_S2_DIAGONAL_STRUT", GEN + [
        "DIAGONALS: 8 PER BAY (ONE PER LATTICE FACE), DIRECTION ALTERNATES BAY TO BAY - 256 OFF.",
        "FACE STRUTS AT EVERY STATION JOIN ADJACENT LONGERONS - 256 OFF. DIAGONAL WALL 8 (DEFAULT)."])

def s3():
    s = Sheet("S3 NODE JOINT - HUB + B1 GUSSET (OF RECORD)", "256 nodes of record = 32 stations x 8 - B1 imported unchanged from CAD solids package")
    cx, cy, sc = 380, 420, 0.85
    s.rect(cx - 190 * sc, cy - 160 * sc, 380 * sc, 320 * sc)   # hub block front
    s.circ(cx, cy, 142 * sc); s.circ(cx, cy, 115 * sc)
    s.txt(cx, cy - 200 * sc, "NODE HUB: OCTAGON AF340 x 200 LONG (DEFAULT), BORE Dia284", 15, bold=True)
    s.txt(cx, cy + 215 * sc, "LONGERON PASSES THROUGH; a12 FILLET BEADS BOTH FACES", 14)
    x2 = 800
    s.rect(x2 - 200 * 0.62, cy - 200 * 0.62, 400 * 0.62, 400 * 0.62)
    s.circ(x2, cy, 80 * 0.62); s.circ(x2, cy, 62 * 0.62)
    for hx, hy in ((150, 150), (150, -150), (-150, 150), (-150, -150), (150, 0), (-150, 0), (0, 150), (0, -150)):
        s.circ(x2 + hx * 0.62, cy + hy * 0.62, 11 * 0.62)
    s.txt(x2, cy - 200 * 0.62 - 24, "B1 PLATE 400x400x12 (OF RECORD) - 8x M20 Dia22", 15, bold=True)
    s.txt(x2, cy + 200 * 0.62 + 34, "BOSS Dia160x30, PILOT Dia124, 4 RIBS, a12 BEADS - SEE B1 SHEET OF RECORD", 14)
    s.dim_h(cx - 190 * sc, cx + 190 * sc, cy + 260 * sc, "AF 380")
    s.save("DRAWING_S3_NODE_JOINT", GEN + [
        "B1 IS THE NODE GUSSET BRACKET OF RECORD (256 OFF) - REFERENCED, NOT REMODELLED.",
        "GUSSET ALLOWANCE OF RECORD 16.0 kg/NODE; B1 AS BUILT 25.0 kg INCL BOSS/RIBS/FASTENERS - DELTA IN REPORT."])

def s5():
    s = Sheet("S5 LONGERON SPLICE FITTING", "Full-pen butt weld OF RECORD + bolted half-shell sleeve (DEFAULT detailing) - 64 off")
    x0, y0, sc = 130, 330, 0.62
    L = 840 * sc
    s.rect(x0, y0, L, LONG_OD * sc); s.rect(x0, y0 + (LONG_OD - LONG_ID) / 2 * sc, L, LONG_ID * sc, fill="#fdfdf8")
    sx = x0 + (420 - SPLICE_LEN / 2) * sc
    s.rect(sx, y0 - 16 * sc, SPLICE_LEN * sc, (LONG_OD + 32) * sc)
    s.line(x0 + L / 2, y0 - 40, x0 + L / 2, y0 + LONG_OD * sc + 40, 1.0, "#b00", "8 5")
    s.txt(x0 + L / 2 + 12, y0 - 52, "BUTT JOINT - FULL-PEN GROOVE WELD, BEAD COLLAR +8 (OF RECORD JOINT)", 14, anchor="start", c="#b00")
    s.dim_h(sx, sx + SPLICE_LEN * sc, y0 + (LONG_OD + 32) * sc + 46, "SLEEVE 600 LONG, SHELL t16 (DEFAULT)")
    s.dim_h(x0, x0 + L, y0 - 66, "STUBS 420 + 420")
    for i, z in enumerate((-195, -65, 65, 195)):
        bx = x0 + L / 2 + z * sc
        s.circ(bx, y0 - 46 * sc, 9); s.txt(bx, y0 - 78 * sc, "M20", 12)
    s.txt(x0, y0 + 300, "8x M20 FULL STACKS (WASHER/HEAD/SHANK/WASHER/NUT) THROUGH SLEEVE EARS, GRIP 34, HOLES Dia22", 14, anchor="start")
    s.txt(x0, y0 + 326, "SPLICE DESIGN LOAD 1.932 MN - BUTT STRESS 98 MPa - MARGIN 1.43x vs HAZ (OF RECORD)", 14, anchor="start")
    s.save("DRAWING_S5_SPLICE", GEN + [
        "SPACING: ONE SPLICE PER LONGERON LINE PER 4 BAYS (DEFAULT) = 8 LINES x 8 = 64 OFF.",
        "PROCEDURE OF RECORD: WPS/PQR, DYE-PEN 100% + UT ON SPLICES, PROOF 1.25x FIRST ARTICLE."])

def s6():
    s = Sheet("S6 WELD DETAILS + SYMBOLS", "All weld sizes/symbols of record from the 2026-12-17 node/weld package")
    y = 200
    rows = [
        ("W1", "DIAGONAL TO NODE", "FILLET a12 ALL ROUND, LEG 17, THROAT 8.49", "THROAT AREA 4 798 mm2 - 101 MPa - MARGIN 1.39x"),
        ("W2", "LONGERON SPLICE", "FULL-PEN SINGLE-V GROOVE BUTT, BEAD +8", "STRESS 98 MPa - MARGIN 1.43x - UT 100%"),
        ("W3", "NODE HUB TO LONGERON", "FILLET a12 BOTH FACES OF HUB", "BEAD MODELLED AS CONE SHELL LEG 17"),
        ("W4", "FACE STRUT TO NODE", "FILLET a8 (DEFAULT)", "BEAD MODELLED, LEG 12"),
        ("W5", "B1 RIB FEET + BOSS", "FILLET a12 (OF RECORD, B1 PACKAGE)", "SEE B1 DRAWING OF RECORD"),
        ("W6", "S7/S8 FITTING RIBS + PADS", "FILLET a12 (DEFAULT)", "BEAD CONES MODELLED AT FEET"),
    ]
    s.line(60, 150, 1180, 150, 1.6)
    for i, (tag, joint, weld, note) in enumerate(rows):
        yy = y + i * 74
        s.txt(70, yy, tag, 17, anchor="start", bold=True)
        s.txt(150, yy, joint, 15, anchor="start")
        s.txt(480, yy, weld, 15, anchor="start")
        s.txt(480, yy + 24, note, 13.5, anchor="start", c="#444")
        # weld symbol: arrow line + triangle
        s.line(1090, yy - 12, 1160, yy - 12, 1.4)
        s.e.append(f'<path d="M 1112 {yy-12} l 14 0 l -7 -12 z" fill="#1a1a1a"/>')
        s.line(60, yy + 40, 1180, yy + 40, 0.7, "#bbb")
    s.txt(620, 690, "SYMBOL PER ISO 2553: ARROW SIDE FILLET, SIZE = THROAT a. HAZ ALLOWABLE 140 MPa = 0.70 x 200 (OF RECORD).", 14.5)
    s.txt(620, 716, "FATIGUE OF RECORD: MINER SUM 0.0005 (10 Y GYRO + THERMAL + 100 LIFTS) - GYRO AMPLITUDE 0.34 MPa - 262 800 CYCLES/YR.", 14.5)
    s.save("DRAWING_S6_WELD_DETAILS", GEN + [
        "THERMAL UPPER BOUND 55 MPa FULLY CONSTRAINED - RELIEVE BY DETAILING/SLIP AT SPLICES (OF RECORD NOTE).",
        "EVERY WELD ABOVE IS MODELLED AS SOLID BEAD GEOMETRY IN THE PART FILES, NOT JUST CALLED OUT."])

def s78():
    s = Sheet("S7 POLE HUB FITTING + S8 COPPER INTERFACE", "End fittings: brass spine to gold-pair polar hubs / to copper ring")
    cx, cy, sc = 330, 430, 0.30
    s.circ(cx, cy, HUB_FIT_FLANGE_D / 2 * sc); s.circ(cx, cy, 320 * sc)
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        s.circ(cx + HUB_FIT_PCD / 2 * sc * math.cos(a), cy + HUB_FIT_PCD / 2 * sc * math.sin(a), 13 * sc)
    s.txt(cx, cy - 190, "S7 FLANGE Dia900, PCD Dia720, 8x Dia26 / M24 STACKS", 15, bold=True)
    s.txt(cx, cy + 185, "MATCHES B3 HUB BRACKET OF RECORD - 2 OFF AT +/-Z POLES", 14)
    s.txt(cx, cy + 210, "BASE 1600x1600x50, BOSS Dia640x120, 4 RIBS", 14)
    x2, y2 = 760, 300
    s.rect(x2, y2, 700 * 0.55, 50 * 0.55 + 24)
    s.rect(x2 + 200 * 0.55, y2 + 40, 300 * 0.55, 430 * 0.55)
    s.rect(x2 + 50 * 0.55, y2 + 40 + 430 * 0.55, 600 * 0.55, 26)
    s.txt(x2 + 190, y2 - 24, "S8: PAD 700x700x50 - ARM 300x300x430 - PAD 600x600x30", 15, bold=True)
    s.txt(x2 + 190, y2 + 330, "2 OFF AT +/-X STATIONS - SPANS NOMINAL BRASS-COPPER GAP 0.555 m", 14)
    s.txt(x2 + 190, y2 + 356, "WORST-CASE GAP 0.429 m - ARM SHIMMED AT FIT (DEFAULT)", 14)
    s.txt(x2 + 190, y2 + 382, "4x M20 STACKS ON PAD", 14)
    s.save("DRAWING_S78_END_FITTINGS", GEN + [
        "S7 CARRIES THE GOLD PAIR'S POLAR HUBS - THE SPINE'S STRUCTURAL JOB OF RECORD.",
        "S8 INTERFACE TYPE IS A STATED DEFAULT: THE RECORD FIXES ONLY THE ENVELOPE GAP, NOT THE FITTING."])

def ga():
    s = Sheet("GA - BRASS SPINE, 32 BAYS, FULL RING", "Structural spine of record: Dia 29.91 m centreline, hollow lattice, 256 nodes")
    cx, cy, sc = 470, 460, 0.0115
    R = BRASS_R * sc
    s.circ(cx, cy, (BRASS_R + 1000) * sc, dash=None); s.circ(cx, cy, (BRASS_R - 1000) * sc)
    s.circ(cx, cy, R, c="#b00", lw=1.0, dash="10 6")
    for k in range(32):
        a = 2 * math.pi * k / 32
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        s.circ(x, y, 4.5, fill="#1a1a1a")
        if k % 4 == 0:
            s.line(cx, cy, x, y, 0.5, "#ccc")
    s.dim_h(cx - (BRASS_R + 1000) * sc, cx + (BRASS_R + 1000) * sc, cy - R - 46,
            "ENVELOPE Dia 31 910 (+/-1 000 OF RECORD)")
    s.txt(cx, cy + R + 66, "CENTRELINE Dia 29 910 - 32 BAYS x 11.25 DEG - BAY PITCH 2 936.36 ARC", 15, bold=True)
    # section detail
    sx, sy, ssc = 985, 400, 0.16
    for j in range(8):
        a = math.radians(45 * j)
        s.circ(sx + OCT_R * ssc * math.cos(a), sy + OCT_R * ssc * math.sin(a), LONG_OD / 2 * ssc)
    s.circ(sx, sy, OCT_R * ssc, c="#b00", lw=0.9, dash="8 5")
    s.txt(sx, sy - 190, "SECTION B-B: 8 LONGERONS ON OCTAGON R860", 14.5, bold=True)
    s.txt(sx, sy + 195, "OUTER FACE AT R1 000 = ENVELOPE OF RECORD", 13.5)
    s.save("DRAWING_GA_FULL_SPINE", GEN + [
        "STAGED ASSEMBLY: SUBASSY_FULL_SPINE_32_BAYS CARRIES STRUCTURE + NODE HUBS + S7 FITTINGS;",
        "B1 PLATES AND S5 SPLICES ARE INSTANCED IN THE ONE-BAY AND NODE SUBASSEMBLIES (SEE REPORT)."])

def bay():
    s = Sheet("SUBASSY - ONE BAY (BAY 0) COMPLETE", "Every member, joint, bead and fastener of one bay - generator builds all 32 from source")
    x0, y0 = 120, 260
    # schematic: two station octagons + longerons + diagonals
    for xx in (x0, x0 + 620):
        for j in range(8):
            a = math.radians(45 * j)
            s.circ(xx + 150 * math.cos(a) * 0.9, y0 + 170 + 150 * math.sin(a) * 0.9, 16)
    for j in range(8):
        a1 = math.radians(45 * j); a2 = math.radians(45 * ((j + 1) % 8))
        s.line(x0 + 150 * math.cos(a1) * 0.9, y0 + 170 + 150 * math.sin(a1) * 0.9,
               x0 + 620 + 150 * math.cos(a1) * 0.9, y0 + 170 + 150 * math.sin(a1) * 0.9, 5)
        s.line(x0 + 150 * math.cos(a1) * 0.9, y0 + 170 + 150 * math.sin(a1) * 0.9,
               x0 + 620 + 150 * math.cos(a2) * 0.9, y0 + 170 + 150 * math.sin(a2) * 0.9, 2.2, "#36c")
    s.dim_h(x0, x0 + 620, y0 + 420, "ONE BAY = 11.25 DEG = 2 936.36 ARC AT CENTRELINE")
    s.txt(880, 300, "PER BAY:", 16, anchor="start", bold=True)
    for i, t in enumerate(["8x S1 LONGERON SEGMENTS", "8x S2 DIAGONALS (ZIG-ZAG)", "8x S2B FACE STRUTS (STATION)", "8x S3 NODE HUBS",
                           "8x B1 GUSSETS (OF RECORD)", "a12 BEADS AT EVERY DIAGONAL END", "S5 SPLICE SHOWN ON LONGERON 0"]):
        s.txt(880, 336 + i * 30, t, 14.5, anchor="start")
    s.save("DRAWING_ONE_BAY", GEN + ["GENERATOR: build_bay(k) IN build_spine.py - SAME SOURCE BUILDS BAY 0 AND THE FULL 32-BAY SPINE."])

for fn in (s1, s2, s3, s5, s6, s78, ga, bay):
    fn()
print("drawings done")

# ---------- DXF (GA + S1) via ezdxf ----------
try:
    import ezdxf
    doc = ezdxf.new("R2010"); msp = doc.modelspace()
    R = BRASS_R
    msp.add_circle((0, 0), R + 1000); msp.add_circle((0, 0), R - 1000); msp.add_circle((0, 0), R)
    for k in range(32):
        a = 2 * math.pi * k / 32
        msp.add_circle((R * math.cos(a), R * math.sin(a)), 200)
    doc.saveas(os.path.join(OUT, "DRAWING_GA_FULL_SPINE.dxf"))
    doc2 = ezdxf.new("R2010"); m2 = doc2.modelspace()
    L = GEO["longeron_chord_mm"]
    m2.add_lwpolyline([(0, 0), (L, 0), (L, LONG_OD), (0, LONG_OD)], close=True)
    m2.add_lwpolyline([(0, (LONG_OD - LONG_ID) / 2), (L, (LONG_OD - LONG_ID) / 2),
                       (L, (LONG_OD + LONG_ID) / 2), (0, (LONG_OD + LONG_ID) / 2)], close=True)
    m2.add_circle((L + 600, LONG_OD / 2), LONG_OD / 2); m2.add_circle((L + 600, LONG_OD / 2), LONG_ID / 2)
    doc2.saveas(os.path.join(OUT, "DRAWING_S1_LONGERON.dxf"))
    print("dxf done")
except Exception as ex:
    print("dxf skip", ex)
