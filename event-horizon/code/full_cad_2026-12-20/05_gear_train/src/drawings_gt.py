import math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params_gt import *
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
        self.line(x1, y, x2, y, 1.0, "#b00"); self.line(x1, y-6, x1, y+6, 1.0, "#b00"); self.line(x2, y-6, x2, y+6, 1.0, "#b00")
        self.e.append(f'<path d="M {x1} {y} l 10 -3.5 v 7 z" fill="#b00"/><path d="M {x2} {y} l -10 -3.5 v 7 z" fill="#b00"/>')
        self.txt((x1+x2)/2, (ty or y-8), label, 14, c="#b00")
    def dim_v(self, y1, y2, x, label):
        self.line(x, y1, x, y2, 1.0, "#b00"); self.line(x-6, y1, x+6, y1, 1.0, "#b00"); self.line(x-6, y2, x+6, y2, 1.0, "#b00")
        self.e.append(f'<path d="M {x} {y1} l -3.5 10 h 7 z" fill="#b00"/><path d="M {x} {y2} l -3.5 -10 h 7 z" fill="#b00"/>')
        self.e.append(f'<text x="{x-8}" y="{(y1+y2)/2}" font-size="14" text-anchor="middle" fill="#b00" font-family="DejaVu Sans" transform="rotate(-90 {x-8} {(y1+y2)/2})">{label}</text>')
    def save(self, name, notes):
        W, H = 1240, 900; body = "".join(self.e); ns = ""
        for i, n in enumerate(notes):
            ns += f'<text x="40" y="{H-120+i*20}" font-size="14.5" fill="#1a1a1a" font-family="DejaVu Sans">{n}</text>'
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#fdfdf8"/>
<rect x="15" y="15" width="{W-30}" height="{H-30}" fill="none" stroke="#1a1a1a" stroke-width="2.5"/>
<text x="40" y="58" font-size="27" font-weight="bold" fill="#1a1a1a" font-family="DejaVu Sans">{self.title}</text>
<text x="40" y="84" font-size="16" fill="#444" font-family="DejaVu Sans">{self.sub}</text>
{body}{ns}
<rect x="{W-360}" y="{H-78}" width="320" height="48" fill="none" stroke="#1a1a1a" stroke-width="1.5"/>
<text x="{W-200}" y="{H-56}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">EVENT HORIZON 002 - GEAR TRAIN - PAPER CAD - DO NOT FABRICATE</text>
<text x="{W-200}" y="{H-38}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">UNITS mm - GEN TOL ISO 2768-mK UNLESS NOTED - 2026-12-20</text>
</svg>'''
        open(os.path.join(OUT, name + ".svg"), "w").write(svg)
        try:
            import cairosvg; cairosvg.svg2pdf(svg, write_to=os.path.join(OUT, name + ".pdf"))
        except Exception as ex: print("pdf skip", name, ex)
        try:
            import cairosvg; cairosvg.svg2dxf(svg, write_to=os.path.join(OUT, name + ".dxf"))
        except Exception: pass

GEN = ["GENERAL TOLERANCE ISO 2768-mK. BREAK EDGES 0.5 MAX. BORES H7, SHAFTS k6 UNLESS NOTED.",
       "ITEMS MARKED (DEFAULT) ARE STATED ENGINEERING DEFAULTS - NOT IN THE RECORD - BRIAN MAY RULE."]

def gear_sheet(name):
    g = RES["gears"][name]
    s = Sheet(f"{name.replace('_',' ')} - {g['teeth']} TEETH", "True involute spur gear, 20 deg pressure angle, computed point-by-point")
    cx, cy = 350, 430; R = 200
    s.circ(cx, cy, R); s.circ(cx, cy, R*g["pitch_d"]/g["tip_d"], dash="5,4"); s.circ(cx, cy, R*g["root_d"]/g["tip_d"])
    s.circ(cx, cy, R*g["bore"]/g["tip_d"])
    s.dim_h(cx-R, cx+R, cy+R+34, f"TIP Dia{g['tip_d']:.1f}")
    s.txt(cx, cy+R+78, f"PITCH Dia{g['pitch_d']:.1f} = MODULE {g['module']} x {g['teeth']}T - ROOT Dia{g['root_d']:.1f}", 14)
    s.txt(900, 300, f"FACE WIDTH {g['face']:.0f} (DEFAULT)", 15)
    s.txt(900, 335, f"BORE Dia{g['bore']:.0f} H7 (DEFAULT)", 15)
    s.txt(900, 370, f"KEYWAY {g['keyway_w']:.0f} WIDE x t2 {g['keyway_t2']:.0f} (DEFAULT, DIN 6885 STYLE)", 15)
    s.txt(900, 405, "ADDENDUM 1.00m - DEDENDUM 1.25m", 15)
    s.txt(900, 440, "HUB BOSS +" + f"{g['hub_h']:.0f}" if g["hub_h"] else "NO HUB BOSS (PINION)", 15)
    if g["teeth"] >= 50: s.txt(900, 475, "6 LIGHTENING POCKETS, DEPTH FACE-16, CLEAR OF HUB/RIM", 15)
    s.txt(900, 540, "SIDE VIEW:", 15, bold=True)
    s.rect(790, 560, 220, max(18, g["face"]*0.35))
    s.save("DRAWING_" + name, GEN + ["MATERIAL: STEEL 7850 kg/m3. FINISH: FLANKS Ra 0.8 GROUND, BORE Ra 1.6, FACES Ra 3.2."])

for n in ("S1_PINION","S2_PINION","S3_PINION","S1_WHEEL","S2_WHEEL","S3_WHEEL","P_X","P_Y","P_BRASS"):
    gear_sheet(n)

def shaft_sheet(i):
    d = SHAFT_DIA[i]
    s = Sheet(f"SHAFT {i} - MAIN Dia{d:.0f}", "Stepped shaft: shoulders, collars, parallel keys, retaining-ring grooves - all modelled")
    s.line(90, 430, 1150, 430, 1.0, "#888", "8,5")
    x0, x1 = 110, 1130; sc = (x1-x0)/ (760 if i<3 else 2040)
    zmin = -260 if i==0 else -140; zmax = 400 if i<3 else 1780
    s.rect(x0, 430-d*0.22, (zmax-zmin)*sc, d*0.44)
    s.dim_h(x0, x0+(zmax-zmin)*sc, 640, f"LENGTH {zmax-zmin:.0f}  (z {zmin:.0f} .. +{zmax:.0f})")
    s.txt(620, 300, f"MAIN Dia{d:.0f} k6 (DEFAULT) - BEARING SEATS AT z=-60.. AND z=+360 SHOULDERS", 15)
    s.txt(620, 335, "COLLARS Dia" + f"{d+24:.0f} x 20 WIDE AT z=-40 AND z=+340", 15)
    kw = KEYWAY[d][0]
    s.txt(620, 370, f"PARALLEL KEY {kw:.0f} WIDE AT EACH GEAR STATION - RETAINING GROOVE Dia{d-6:.0f} PAST EACH GEAR", 15)
    if i == 3: s.txt(620, 405, "STEPPED: Dia300 TO z=+1260, Dia240 SECTION z=+1260..+1740 FOR P-BRASS (BORE 240 OF RECORD), Dia220 TIP", 14.5)
    if i == 0: s.txt(620, 405, "INPUT END Dia70 FROM z=-260 (MOTOR COUPLING END, DEFAULT)", 15)
    s.save(f"DRAWING_SHAFT_{i}", GEN + ["MATERIAL: STEEL 7850. FINISH: BEARING SEATS Ra 0.8, GEAR SEATS Ra 1.6, ELSE Ra 3.2."])
for i in range(4): shaft_sheet(i)

def bearing_sheet():
    s = Sheet("ROLLING BEARINGS - MODELLED RACES + BALLS", "Single-row ball bearings: inner race, outer race, balls, cage rings - NOT a labelled ring")
    y = 250
    for d in SHAFT_DIA:
        OD, W, nb = BEARING[d]; bd = RES["bearings"][str(int(d))]["ball_d"]
        cx = 200 + SHAFT_DIA.index(d)*270
        sc = 90.0/ (OD/2)
        s.circ(cx, 420, OD/2*sc); s.circ(cx, 420, d/2*sc)
        for i in range(nb):
            a = math.radians(i*360/nb); pr = (d+OD)/4
            s.circ(cx+pr*sc*math.cos(a), 420+pr*sc*math.sin(a), bd/2*sc, fill="#ccc")
        s.txt(cx, 560, f"SHAFT Dia{d:.0f}: OD {OD:.0f} x W {W:.0f}", 13.5)
        s.txt(cx, 582, f"{nb} BALLS Dia{bd:.1f}", 13.5)
    s.txt(620, 640, "RACE GROOVES CUT IN BOTH RACES - CAGE = 2 TORUS RINGS AT BALL PITCH CIRCLE", 15)
    s.save("DRAWING_BEARINGS", GEN + ["MATERIAL: BEARING STEEL 7850. QUANTITY: 2 PER SHAFT x 4 SHAFTS = 8 BEARINGS. SIZES (DEFAULT)."])
bearing_sheet()

def housing_sheet():
    s = Sheet("GEARBOX HOUSING - SECTIONED CASE + COVER", "Stages A-C enclosed; shaft 3 exits through lip seal carrying the final pinions outboard")
    s.rect(90, 200, 900, 470)
    s.rect(125, 235, 830, 400, c="#888")
    s.e.append('<path d="M 990 200 L 990 670 L 700 670 L 700 440 L 990 440" fill="#e8e0c8" stroke="#b00" stroke-width="1.5"/>')
    s.txt(845, 560, "SECTIONED QUARTER REMOVED", 14, c="#b00")
    for (x, y), d in zip(SHAFT_XY, SHAFT_DIA):
        px = 125 + (x+605)/1880*830; py = 235 + (y+605)/1880*400
        s.circ(px, py, BEARING[d][0]/1880*830/2*2*0.5 + 8)
        s.txt(px, py-26, f"S{[SHAFT_DIA.index(d)]}", 12.5, bold=True)
    s.dim_h(90, 990, 710, "1880 (x -640 .. +1240)")
    s.dim_v(200, 670, 55, "1880")
    s.txt(620, 130, "WALL 35 (DEFAULT) - BACK WALL BEARING BORES AT EVERY SHAFT - COVER: 30 PLATE + BEARING BOSSES, SECTIONED CUTOUT", 14)
    s.txt(620, 152, "COVER FASTENERS: 12x M16 FULL STACKS ON PERIMETER - END CAPS ON BLIND SEATS - LIP SEALS INPUT Dia80 / OUTPUT Dia300", 14)
    s.save("DRAWING_HOUSING", GEN + ["MATERIAL: CAST IRON 7200 kg/m3. CASE ALSO EXPORTED UNSECTIONED (HOUSING_CASE_FULL)."])
housing_sheet()

def assembly_sheet():
    s = Sheet("GEAR TRAIN SUBASSEMBLY - 3000:1", "1500 RPM in - 0.50 RPM out - stages A 5:1, B 5:1, C 4:1, final 30:1 of record")
    y = 240
    labels = [("INPUT SHAFT 0", "1500 RPM"), ("SHAFT 1", "300 RPM"), ("SHAFT 2", "60 RPM"), ("SHAFT 3", "15 RPM"), ("RINGS X/Y/BRASS", "0.50 RPM")]
    for i, (a, b) in enumerate(labels):
        x = 90 + i*225
        s.circ(x+80, 400, 62); s.txt(x+80, 310, a, 13.5, bold=True); s.txt(x+80, 492, b, 14, c="#b00")
        if i < 4: s.txt(x+190, 400, ">", 22, bold=True)
    s.txt(620, 560, "RATIOS: (100/20) x (100/20) x (100/25) x (840/28) = 5 x 5 x 4 x 30 = 3000 EXACT", 16, bold=True)
    s.txt(620, 600, "MESH: EACH PAIR AT CENTRE DISTANCE = SUM OF PITCH RADII (600 / 600 / 625 mm); WHEELS PHASED HALF-PITCH", 14.5)
    s.txt(620, 635, "FINAL PINIONS P-X / P-Y / P-BRASS STACKED ON SHAFT 3 OUTBOARD OF CASE (z 420 / 860 / 1300, FACE 400 EACH)", 14.5)
    s.save("DRAWING_ASSEMBLY_GEAR_TRAIN", GEN + ["FULL TRAIN STEP: step/GEAR_TRAIN_SUBASSEMBLY.step - HOUSING SHOWN WITH FULL CASE; SECTIONED CASE/COVER ARE SEPARATE PARTS."])
assembly_sheet()
print("drawings done:", len(os.listdir(OUT)))
