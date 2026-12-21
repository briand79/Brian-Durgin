import math, os, sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drawings"); os.makedirs(OUT, exist_ok=True)
BR = json.load(open(os.path.join(ROOT, "build_results.json")))
MASS = {p["name"]: p["mass_kg"] for p in BR["parts"]}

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
    def weld(self, x, y, label):
        # ISO 2553-style fillet symbol: triangle on reference line with size text
        self.e.append(f'<path d="M {x} {y} l 16 0 l -8 -13 z" fill="none" stroke="#1a1a1a" stroke-width="1.4"/>')
        self.line(x - 26, y, x + 42, y, 1.2)
        self.txt(x + 58, y + 5, label, 13.5, anchor="start")
    def save(self, name, notes):
        W, H = 1240, 900; body = "".join(self.e); ns = ""
        for i, n in enumerate(notes):
            ns += f'<text x="40" y="{H - 128 + i * 20}" font-size="14.5" fill="#1a1a1a" font-family="DejaVu Sans">{n}</text>'
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#fdfdf8"/>
<rect x="15" y="15" width="{W - 30}" height="{H - 30}" fill="none" stroke="#1a1a1a" stroke-width="2.5"/>
<text x="40" y="58" font-size="27" font-weight="bold" fill="#1a1a1a" font-family="DejaVu Sans">{self.title}</text>
<text x="40" y="84" font-size="16" fill="#444" font-family="DejaVu Sans">{self.sub}</text>
{body}{ns}
<rect x="{W - 360}" y="{H - 78}" width="320" height="48" fill="none" stroke="#1a1a1a" stroke-width="1.5"/>
<text x="{W - 200}" y="{H - 56}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">EVENT HORIZON 002 - PAPER CAD - DO NOT FABRICATE</text>
<text x="{W - 200}" y="{H - 38}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">UNITS mm - GEN TOL ISO 2768-mK (DEFAULT) - 2026-12-20</text>
</svg>'''
        open(os.path.join(OUT, name + ".svg"), "w").write(svg)
        import cairosvg; cairosvg.svg2pdf(svg, write_to=os.path.join(OUT, name + ".pdf"))
        print("sheet", name)

GEN = ["GENERAL TOLERANCE ISO 2768-mK (DEFAULT). BREAK EDGES 0.5 MAX. ITEMS MARKED (DEFAULT) ARE STATED DEFAULTS - NOT IN THE RECORD.",
       "RECORD: TWO GOLD RINGS, PURE GOLD, SPIN 0.50 RPM, 10 CRYSTALS/RING AT 36 DEG, COVERAGE SHIP 1.0000 / BENCH 0.9703."]

def segment_sheet(ax):
    R = R_CL[ax]; dia = 2 * R / 1000
    s = Sheet(f"GR1 GOLD RING {ax} - HOLLOW RIBBED BAND SEGMENT (1 OF 10)",
              f"Centreline Dia {2*R:.0f} (RECORD) - 36 deg segment - pure gold hollow ribbed composite")
    cx, cy, sc = 330, 420, 0.0115
    # developed section view: radial (vertical) x axial (horizontal)
    x0, y0 = 700, 180
    s.rect(x0, y0, 400, 530)                       # outer boundary of section (axial 2000 x radial 2648, scaled)
    s.rect(x0 + 8, y0 + 8, 384, 514, fill="#f3e5b8")  # hollow interior
    s.rect(x0, y0, 400, 8, fill="#c9a227"); s.rect(x0, y0 + 522, 400, 8, fill="#c9a227")
    s.rect(x0, y0, 8, 530, fill="#c9a227"); s.rect(x0 + 392, y0, 8, 530, fill="#c9a227")
    s.txt(x0 + 200, y0 - 16, "SECTION A-A (RADIAL x AXIAL)", 14.5)
    s.dim_h(x0, x0 + 400, y0 + 566, "2000 AXIAL WIDTH (DEFAULT, INSIDE +/-1324 ENVELOPE)")
    s.dim_v(y0, y0 + 530, x0 - 26, "2648 = 2 x TUBE R 1324 (RECORD)")
    s.txt(x0 + 200, y0 + 285, "HOLLOW INTERIOR", 14)
    s.txt(x0 + 200, y0 + 310, "SKINS t20 (DEFAULT) PURE GOLD", 13)
    s.circ(x0 + 200, y0 + 265, 44); s.circ(x0 + 200, y0 + 265, 56, dash="5,4")
    s.txt(x0 + 200, y0 + 360, "PORT SLEEVE OD560 / BORE Dia440 AT SEGMENT CENTRE", 12.5)
    # plan arc view
    for rr, dash in ((R + TUBE_R, None), (R, "5,4"), (R - TUBE_R, None)):
        s.circ(cx, cy, rr * sc, dash=dash)
    for k in range(7):
        a = math.radians(-18 + k * 6)
        s.line(cx + (R - TUBE_R) * sc * math.cos(a), cy + (R - TUBE_R) * sc * math.sin(a),
               cx + (R + TUBE_R) * sc * math.cos(a), cy + (R + TUBE_R) * sc * math.sin(a), 1.0, "#888")
    s.txt(cx, cy - (R + TUBE_R) * sc - 18, f"ARC VIEW - Dia {2*R:.0f} CENTRELINE, SEGMENT +/-18 DEG", 14.5)
    s.txt(cx, 700, "RIBS t15 (DEFAULT) EVERY 6 DEG - 5 INTERNAL RIBS PER SEGMENT, MODELLED FULL PLATES", 13.5)
    s.weld(120, 730, "FILLET a6 RIB-TO-SKIN (DEFAULT SIZE), BEADS MODELLED AT EVERY RIB FOOT")
    s.save(f"DRAWING_GR1_SEGMENT_{ax}", GEN + [
        f"MATERIAL: PURE GOLD 19320 kg/m3 (RECORD). MASS PER SEGMENT {MASS[f'GR1_SEGMENT_{ax}']:.1f} kg; x10 PER RING.",
        "SPLICE HOLES: OUTER/INNER SKINS 8x Dia26 RADIAL PER END ZONE; SIDE SKINS 6x Dia22 AXIAL PER END ZONE - SEE GR2."])

def splice_sheet(ax):
    R = R_CL[ax]
    s = Sheet(f"GR2 GOLD RING {ax} - BOLTED SPLICE JOINT KIT (1 PER JOINT, 10 PER RING)",
              "Arc splice plates + full washer/head/shank/nut stacks - no placeholder fasteners")
    x0, y0 = 120, 200
    s.rect(x0, y0, 1000, 60, fill="#bbb"); s.txt(x0 + 500, y0 - 14, "OUTER ARC PLATE 1600 ARC x 1600 WIDE x t25 (DEFAULT t/ARC)", 14)
    s.rect(x0, y0 + 90, 1000, 40, fill="#c9a227"); s.txt(x0 + 500, y0 + 118, "GOLD SKIN t20", 13)
    for fx in (190, 420, 680, 910):
        s.rect(x0 + fx, y0 - 30, 16, 150, fill="#666"); s.circ(x0 + fx + 8, y0 - 38, 13, fill="#888"); s.circ(x0 + fx + 8, y0 + 128, 13, fill="#888")
    s.txt(x0 + 500, y0 + 175, "8x M24 RADIAL STACKS PER PLATE (4 ARC POSITIONS x 2 AXIAL) - WASHER+HEX HEAD+SHANK+WASHER+HEX NUT MODELLED", 13)
    y1 = 470
    s.rect(x0, y1, 1000, 60, fill="#bbb"); s.txt(x0 + 500, y1 - 14, "SIDE PLATES (x2): 1600 ARC x 2200 RADIAL x t25, 18x M20 AXIAL STACKS EACH (6 ARC x 3 RADIAL)", 14)
    s.rect(x0, y1 + 90, 1000, 40, fill="#c9a227")
    for fx in (90, 250, 410, 660, 820, 950):
        s.rect(x0 + fx, y1 - 26, 14, 140, fill="#666")
    s.dim_h(x0, x0 + 1000, y1 + 190, "1600 ARC LENGTH AT CENTRELINE (DEFAULT)")
    s.save(f"DRAWING_GR2_SPLICE_KIT_{ax}", GEN + [
        f"MATERIAL: STEEL 7850 kg/m3 (DEFAULT - SPLICE MATERIAL NOT IN RECORD). MASS PER KIT {MASS[f'GR2_SPLICE_KIT_{ax}']:.1f} kg; x10 PER RING.",
        "STACKS PER KIT: 16x M24 RADIAL (OUTER+INNER PLATES) + 36x M20 AXIAL (SIDE PLATES) = 52 FULL STACKS. GRIP: PLATE 25 + SKIN 20 (RADIAL) / 25 + 20 (AXIAL)."])

def strip_balls_sheet(ax):
    s = Sheet(f"GR3/GR4 GOLD RING {ax} - TRACK STRIP + BEARING BALL COMPLEMENT",
              "Hardened strip of record (B2 geometry) + Si3N4 balls only - no race, no housing (RECORD)")
    x0, y0 = 110, 210
    s.rect(x0, y0, 1020, 26, fill="#999"); s.txt(x0 + 510, y0 - 16, "DEVELOPED STRIP: FULL ANNULUS, 80 WIDE (B2) x 12 THICK (RECORD)", 14.5)
    s.dim_v(y0, y0 + 26, x0 + 1060, "12")
    for i in range(7):
        s.circ(x0 + 80 + i * 145, y0 + 95, 42); s.circ(x0 + 80 + i * 145, y0 + 95, 3, fill="#b00")
    s.txt(x0 + 510, y0 + 165, f"Si3N4 BALLS Dia120 (B2A) AT ~300 ARC PITCH (DEFAULT INFERENCE FROM B2A) - {BR['ball_counts'][ax]} BALLS THIS RING", 13.5)
    s.txt(x0 + 510, y0 + 195, "BALLS SEATED ON STRIP INNER FACE, +4 EMBED (B2A), IN GAPS BETWEEN CRYSTALS, NEVER OVER A CRYSTAL (RECORD)", 13)
    s.txt(x0 + 510, y0 + 250, f"STRIP SEAT: BORE FACE OF HOLLOW SECTION R{bore_face_R(ax):.0f} - SEE REPORT NOTE vs PRIOR R20430 PLACEMENT", 13)
    s.txt(x0 + 510, y0 + 300, "RETENTION: MECHANICAL KEYING OF RECORD (B2 SEGMENT TABS 40x20x10, 3 PER 600 SEGMENT - REFERENCED, NOT REMODELLED)", 13)
    s.save(f"DRAWING_GR3_GR4_STRIP_BALLS_{ax}", GEN + [
        f"MASSES: STRIP {MASS[f'GR3_TRACK_STRIP_FULL_{ax}']:.1f} kg HARDENED STEEL; BALLS {MASS[f'GR4_BALL_COMPLEMENT_{ax}']:.1f} kg Si3N4 3200 kg/m3.",
        "CRYSTAL BAYS: 10 PER RING AT 36 DEG (RECORD) - B4 MOUNT REFERENCED FROM PRIOR PACKAGE, NOT REMODELLED."])

def assembly_sheet():
    s = Sheet("GOLD PAIR ASSEMBLY - RINGS X + Y", "Perpendicular hub-locked pair (RECORD) - shared centre - hubs are subsystem 3 (B3 referenced)")
    cx, cy = 400, 430
    s.circ(cx, cy, 300); s.circ(cx, cy, 262, dash="5,4")
    s.txt(cx, cy - 330, "RING X Dia42860 CENTRELINE - PLANE OF PAGE", 14.5)
    s.rect(760, 180, 60, 500); s.rect(760, 180, 60, 500, fill="#f3e5b8")
    s.txt(790, 160, "RING Y Dia36610 - EDGE VIEW", 14.5)
    s.txt(790, 710, "AXIS PERPENDICULAR TO PAGE RING", 13)
    for i in range(10):
        a = math.radians(i * 36)
        s.circ(cx + 281 * math.cos(a), cy + 281 * math.sin(a), 9, fill="#c9a227")
    s.txt(cx, 720, "10 CRYSTAL BAYS PER RING AT 36 DEG (RECORD) - B4 MOUNTS SHOWN AS DOTS AT THIS SCALE", 13.5)
    s.save("DRAWING_GOLD_PAIR_ASSEMBLY", GEN + [
        f"SUBSYSTEM MASS (CAD, THIS PACKAGE): X {BR['ring_mass_kg']['X']/1000:.1f} t + Y {BR['ring_mass_kg']['Y']/1000:.1f} t = {BR['subsystem_mass_kg']/1000:.1f} t.",
        "SPIN 0.50 RPM / PRECESSION 0.50 RPM (RECORD). LEDGER 54.03375 GW = 34.7 RINGS + 19.334 CRYSTALS (RECORD, UNCHANGED)."])

segment_sheet("X"); segment_sheet("Y")
splice_sheet("X"); splice_sheet("Y")
strip_balls_sheet("X"); strip_balls_sheet("Y")
assembly_sheet()
print("drawings done")
