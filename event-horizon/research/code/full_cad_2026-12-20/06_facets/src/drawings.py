import os, sys, json, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drawings"); os.makedirs(OUT, exist_ok=True)
RES = json.load(open(os.path.join(ROOT, "build_results.json")))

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
<text x="{W - 200}" y="{H - 56}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">EVENT HORIZON 002 - PAPER CAD - DO NOT FABRICATE</text>
<text x="{W - 200}" y="{H - 38}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">UNITS mm - PRECISION TOLS PER FACET PACKAGE - 2026-12-20</text>
</svg>'''
        open(os.path.join(OUT, name + ".svg"), "w").write(svg)
        try:
            import cairosvg; cairosvg.svg2pdf(svg, write_to=os.path.join(OUT, name + ".pdf"))
        except Exception as ex:
            print("pdf skip", name, ex)

GEN = ["PRECISION TOLERANCES OF RECORD: MOUNT +/-0.5, FLATNESS 0.3, SEAT +/-0.5, THERMAL +/-0.4 mm; GAP SIGMA 0.50 mm.",
       "ITEMS MARKED (DEFAULT) ARE STATED ENGINEERING DEFAULTS - NOT IN THE RECORD - BRIAN MAY RULE."]

def f1():
    s = Sheet("F1 FACET PLATE - LAMINATE", "Facet C of record: 10000 x 10000 flat, carbon composite t10 (RECORD) - skin 3 / core 4 / skin 3 (DEFAULT split)")
    cx, cy, sc = 330, 430, 0.052
    s.rect(cx - 5000 * sc, cy - 5000 * sc, 10000 * sc, 10000 * sc)
    s.rect(cx - 4940 * sc, cy - 4940 * sc, 9880 * sc, 9880 * sc, c="#888", lw=1.0)  # seal groove
    for (mx, my, g) in MOUNT_POSITIONS:
        for dx in (-90, 90):
            for dy in (-90, 90):
                s.circ(cx + (mx + dx) * sc, cy - (my + dy) * sc, 2.2)
        s.circ(cx + mx * sc, cy - my * sc, 9, c="#b00", lw=1.0)
    s.dim_h(cx - 5000 * sc, cx + 5000 * sc, cy + 5000 * sc + 36, "10000 (RECORD)")
    s.dim_h(cx - 4600 * sc, cx + 4600 * sc, cy - 5000 * sc - 30, "9200 MOUNT PITCH - INSET 400 (DEFAULT)", cy - 5000 * sc - 38)
    s.dim_v(cy - 5000 * sc, cy + 5000 * sc, cx - 5000 * sc - 36, "10000 (RECORD)")
    s.txt(cx, cy + 5000 * sc + 78, "PLAN: 8 MOUNT GROUPS (CORNERS + EDGE MIDPOINTS, RECORD LAYOUT) - 4x Dia22 EACH = 32 HOLES", 13.5)
    # laminate section
    x0, y0 = 700, 300
    for i, (t, lab) in enumerate([(3, "SKIN 3"), (4, "CORE 4"), (3, "SKIN 3")]):
        s.rect(x0, y0 + i * 26, 380, 26, fill=["#cfd8dc", "#90a4ae", "#cfd8dc"][i])
        s.txt(x0 + 430, y0 + i * 26 + 18, lab, 13, anchor="start")
    s.rect(x0 - 14, y0, 14, 78, fill="#78909c")
    s.txt(x0 + 190, y0 - 16, "SECTION A-A: LAMINATE + 100 EDGE CLOSE-OUT BAND (DEFAULT)", 13.5)
    s.dim_v(y0, y0 + 78, x0 + 350, "10 TOTAL (RECORD)")
    s.txt(930, 470, "SEAL GROOVE 26 WIDE x 6 DEEP, INSET 60 (DEFAULT)", 13.5)
    s.txt(930, 496, "CORNER CHAMFER 150 x 45 DEG (DEFAULT)", 13.5)
    s.txt(930, 522, f"MASS {RES['F1_FACET_PLATE_LAMINATE']['carbon']:.1f} kg - CARBON 1600 kg/m3 (RECORD)", 13.5)
    s.save("DRAWING_F1_FACET_PLATE", GEN + ["FLAT FACET OF RECORD - DO NOT CURVE. EDGE BAND IS INTEGRAL LAMINATE, NOT A FRAME."])

def adjusters():
    s = Sheet("F3 GRADED ADJUSTER / FACET MOUNT", "Graded standoffs of record principle: flat facet vs R23000 bubble - edge 714.7 / corner 1189.2 (formula in notes)")
    # two side elevations
    for i, (grade, L) in enumerate([("EDGE", STANDOFF_EDGE), ("CORNER", STANDOFF_CORNER)]):
        x = 200 + i * 480; top = 180; sc = 0.42
        bot = top + L * sc
        s.line(x - 160, top, x + 160, top, 2.2)                       # plate underside
        s.rect(x - 160, top, 320, 16)                                  # top pad
        s.rect(x - 52, top + 16, 104, (L - 90) * sc, c="#666")         # sleeve/rod zone
        s.circ(x, top + 30, 26, c="#666")
        s.rect(x - 140, bot - 14, 280, 14)                              # foot
        s.line(x - 200, bot, x + 200, bot, 2.2)                        # seat plane
        for dx in (-90, 90):
            s.circ(x + dx, top - 8, 5)
        s.dim_v(top, bot, x + 230, f"{L:.1f}")
        s.txt(x, bot + 34, f"{grade} MOUNT - STANDOFF {L:.1f}", 14, bold=True)
        s.txt(x, top - 18, "PLATE UNDERSIDE z=0", 12.5)
    s.txt(620, 700, "STACK (TOP-DOWN): TOP PAD 320x320x16 ALU - SPHERICAL WASHER PAIR Dia96 - M48 ROD, MODELLED", 13.5)
    s.txt(620, 724, "HELICAL THREAD PITCH 12 (DEFAULT) - TRAVELLING HEX NUT AF75 - ALU SLEEVE Dia104/92 - JAM NUT AF75", 13.5)
    s.txt(620, 748, "- FOOT BOSS Dia130x26 STEEL - FOOT PAD 280x280x14 ALU - 4x M20 ANCHOR STACKS + 4x M20 TOP STACKS", 13.5)
    s.save("DRAWING_F3_ADJUSTERS", GEN + [
        "GRADE FORMULA: STANDOFF = 250 BASE (DEFAULT) + R - SQRT(R^2 - r^2), R=23000 (RECORD BUBBLE),",
        f"r=4600 EDGE -> +{sag(R_EDGE):.1f}; r=6505.4 CORNER -> +{sag(R_CORNER):.1f}. ROD LENGTH SETS PER GRADE; NUTS GIVE +/- TRAVEL."])

def stack():
    s = Sheet("F5 FASTENER STACK M20 - FULL STACK", "Hex head + washer / shank / washer + hex nut - modelled on every joint (no symbolic bolts)")
    x, y = 300, 250
    s.rect(x - 15, y, 30, 120)                       # shank
    s.rect(x - 27, y - 14, 54, 14)                   # washer top
    pts = [(x - 26, y - 56), (x + 26, y - 56), (x + 30, y - 35), (x + 30, y - 21), (x - 30, y - 21), (x - 30, y - 35)]
    s.e.append('<polygon points="' + " ".join(f"{a},{b}" for a, b in pts) + '" fill="none" stroke="#1a1a1a" stroke-width="1.6"/>')
    s.rect(x - 27, y + 120, 54, 14)
    s.e.append(f'<rect x="{x - 30}" y="{y + 134}" width="60" height="42" fill="none" stroke="#1a1a1a" stroke-width="1.6"/>')
    s.dim_v(y - 56, y + 176, x - 90, "STACK: HEAD 14 / WASHER 3 / GRIP VARIES / WASHER 3 / NUT 14")
    s.txt(x, y - 84, "M20: SHANK Dia20, WASHER Dia36x3, HEAD+NUT AF30x14 (DEFAULT RATIOS)", 13.5)
    s.txt(800, 300, "COUNTS PER FACET:", 15, bold=True)
    s.txt(800, 330, "ADJUSTER TOP STACKS 8 MOUNTS x 4 = 32", 13.5)
    s.txt(800, 356, "ADJUSTER ANCHOR STACKS 8 x 4 = 32 (M20)", 13.5)
    s.txt(800, 382, "SEAM CLAMPS 8 BARS x 3 = 24 (M16)", 13.5)
    s.txt(800, 408, "CORNER SPLICES 4 x 8 = 32 (M20)", 13.5)
    s.txt(800, 434, "TOTAL STACKS / FACET = 120 - FLEET 2400", 13.5, bold=True)
    s.save("DRAWING_F5_FASTENER_STACK", GEN + ["GRIPS: TOP STACK 26 (PAD 16 + PLATE 10); ANCHOR 14 (FOOT); CLAMP 20; SPLICE 22."])

def joints():
    s = Sheet("F2 SEAL + F6 CLAMP + F7 SPLICE - JOINT HARDWARE", "Facet-to-facet and facet-to-ring joints - all geometry modelled")
    x0, y0 = 90, 260
    s.rect(x0, y0, 500, 26, fill="#a5d6a7"); s.txt(x0 + 250, y0 - 14, "F2 SEAL CORD 24x12 SILICONE, 6 PROUD OF 26x6 GROOVE (DEFAULT)", 13)
    s.rect(x0, y0 + 90, 500, 14, fill="#b0bec5"); s.txt(x0 + 250, y0 + 76, "F6 SEAM CLAMP BAR 1400x90x10 ALU, 3x M16 STACKS (DEFAULT)", 13)
    s.rect(x0, y0 + 180, 260, 120, fill="#b0bec5"); s.txt(x0 + 380, y0 + 246, "F7 CORNER SPLICE 500x500x12, CHAMFER 120, 8x M20 (DEFAULT)", 13)
    s.txt(850, 300, "FACET-TO-RING JOINT = F3 FOOT PAD +", 14)
    s.txt(850, 326, "4x M20 ANCHOR STACKS PER MOUNT.", 14)
    s.txt(850, 360, "SEAT TOLERANCE +/-0.5 (RECORD).", 14)
    s.save("DRAWING_F2_F6_F7_JOINTS", GEN + ["SEAM CLAMPS: 8 PER FACET (2 PER EDGE). SPLICES: 4 PER FACET (1 PER CORNER, SHARED WITH NEIGHBOURS)."])

def assembly():
    s = Sheet("ASSEMBLY - ONE FACET", "Plate + seal + 8 graded adjusters + 8 seam clamps + 4 corner splices")
    cx, cy, sc = 330, 430, 0.052
    s.rect(cx - 5000 * sc, cy - 5000 * sc, 10000 * sc, 10000 * sc)
    for (mx, my, g) in MOUNT_POSITIONS:
        s.circ(cx + mx * sc, cy - my * sc, 11, c="#b00" if g == "CORNER" else "#06c")
        s.txt(cx + mx * sc, cy - my * sc - 20, g[0], 12, c="#b00" if g == "CORNER" else "#06c")
    s.dim_h(cx - 5000 * sc, cx + 5000 * sc, cy + 5000 * sc + 36, "10000")
    s.txt(cx, cy + 5000 * sc + 76, "PLAN: C = CORNER GRADE 1189.2 - E = EDGE GRADE 714.7", 13.5)
    x0, y0 = 720, 300
    s.line(x0, y0, x0 + 420, y0, 2.4); s.txt(x0 + 210, y0 - 14, "SECTION: PLATE t10", 13)
    s.line(x0 + 30, y0 + 300, x0 + 30, y0, 1.6); s.line(x0 + 390, y0 + 498, x0 + 390, y0, 1.6)
    s.line(x0, y0 + 498, x0 + 420, y0 + 498, 1.2, dash="6,4")
    s.dim_v(y0, y0 + 300, x0 + 452, "714.7 EDGE")
    s.txt(x0 + 210, y0 + 540, "SEAT PLANE CURVES WITH R23000 BUBBLE - GRADES DIFFER BY 474.5", 12.5)
    s.save("DRAWING_ASSEMBLY_ONE_FACET", GEN + [
        f"PER-FACET MASS {RES['PER_FACET_TOTAL_KG']['TOTAL']:.1f} kg. FLEET x20 = {RES['FLEET_X20_KG']['TOTAL']/1000:.2f} t (RECORD RANGE 32.8-40.0 t)."])

def fleet():
    s = Sheet("FLEET ROLL-UP x20", "20 facets: 10 X-ring + 10 Y-ring (RECORD) - 2000 m2 total (RECORD)")
    rows = [("Facet plates F1", "20", f"{RES['ROLLUP']['plate_fleet_t']:.2f} t"),
            ("Edge seals F2", "20", f"{RES['F2_EDGE_SEAL']['silicone']*20/1000:.2f} t"),
            ("Adjusters EDGE", "80", f"{(RES['F3_ADJUSTER_EDGE']['steel']+RES['F3_ADJUSTER_EDGE']['alu'])*80/1000:.2f} t"),
            ("Adjusters CORNER", "80", f"{(RES['F3_ADJUSTER_CORNER']['steel']+RES['F3_ADJUSTER_CORNER']['alu'])*80/1000:.2f} t"),
            ("Seam clamp bars F6", "160", f"{(RES['F6_SEAM_CLAMP_BAR']['alu']+RES['F6_SEAM_CLAMP_BAR']['steel'])*160/1000:.2f} t"),
            ("Corner splices F7", "80", f"{(RES['F7_CORNER_SPLICE_PLATE']['alu']+RES['F7_CORNER_SPLICE_PLATE']['steel'])*80/1000:.2f} t"),
            ("Fastener stacks (all)", "2400", "incl. above"),
            ("SYSTEM TOTAL", "20 facets", f"{RES['FLEET_X20_KG']['TOTAL']/1000:.2f} t")]
    y = 220
    for name, n, m in rows:
        s.txt(120, y, name, 16, anchor="start"); s.txt(760, y, n, 16); s.txt(1010, y, m, 16)
        s.line(110, y + 10, 1100, y + 10, 0.7, "#999"); y += 52
    s.txt(620, y + 30, "PLATE RECORD 32.00 t - MODELLED DELTA IN REPORT. MOUNT UNIT MASS STAYS PARAMETRIC 5-50 kg (RECORD).", 13.5)
    s.save("DRAWING_FLEET_ROLLUP", GEN + ["PLACEMENT STEP: FLEET_PLACEMENT_X20 (PLATES+SEALS ON R21430 X-RING / R18305 Y-RING)."])

f1(); adjusters(); stack(); joints(); assembly(); fleet()

# DXF: plate plan
try:
    import ezdxf
    doc = ezdxf.new("R2010"); msp = doc.modelspace()
    h = SIDE / 2; ch = D["corner_chamfer"]
    pts = [(-h + ch, -h), (h - ch, -h), (h, -h + ch), (h, h - ch), (h - ch, h),
           (-h + ch, h), (-h, h - ch), (-h, -h + ch), (-h + ch, -h)]
    msp.add_lwpolyline(pts)
    hp = D["mount_hole_pitch"] / 2
    for (mx, my, g) in MOUNT_POSITIONS:
        for dx in (-hp, hp):
            for dy in (-hp, hp):
                msp.add_circle((mx + dx, my + dy), D["mount_hole_d"] / 2)
    g = SIDE / 2 - D["seal_inset"] - D["seal_groove_w"] / 2
    msp.add_lwpolyline([(-g, -g), (g, -g), (g, g), (-g, g), (-g, -g)])
    doc.saveas(os.path.join(OUT, "DRAWING_F1_FACET_PLATE.dxf"))
    print("dxf ok")
except Exception as ex:
    print("dxf skip", ex)
print("drawings done")
