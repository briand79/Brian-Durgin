import math, os, sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params4 import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drawings")
DXF = []
try:
    import ezdxf
    _doc = ezdxf.new("R2010"); _msp = _doc.modelspace()
except Exception:
    _doc = None

class Sheet:
    def __init__(self, title, subtitle):
        self.e = []; self.title = title; self.sub = subtitle; self.name = title
    def line(self, x1, y1, x2, y2, w=1.4, c="#1a1a1a", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>')
        if _doc: _msp.add_line((x1, -y1), (x2, -y2))
    def rect(self, x, y, w, h, fill="none", c="#1a1a1a", lw=1.6):
        self.e.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{c}" stroke-width="{lw}"/>')
        if _doc:
            for a, b in [((x, -y), (x + w, -y)), ((x + w, -y), (x + w, -y - h)), ((x + w, -y - h), (x, -y - h)), ((x, -y - h), (x, -y))]:
                _msp.add_line(a, b)
    def circ(self, x, y, r, fill="none", c="#1a1a1a", lw=1.6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.e.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{c}" stroke-width="{lw}"{d}/>')
        if _doc: _msp.add_circle((x, -y), r)
    def txt(self, x, y, s, size=15, anchor="middle", bold=False, c="#1a1a1a"):
        w = ' font-weight="bold"' if bold else ""
        self.e.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{c}"{w} font-family="DejaVu Sans">{s}</text>')
        if _doc: _msp.add_text(s, dxfattribs={"height": size * 0.7}).set_placement((x, -y))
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
<text x="{W - 200}" y="{H - 56}" font-size="13.5" text-anchor="middle" font-family="DejaVu Sans">EVENT HORIZON - SUBSYSTEM 4 CORE+HUBS - PAPER CAD</text>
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

def d1():
    s = Sheet("D1 PROTON CORE SPHERE SHELL", "Dia 22.9 m OF RECORD - hollow shell - core feeds crystals, exhaust to stern proton engines (record)")
    cx, cy, sc = 380, 440, 0.026
    s.circ(cx, cy, 11450 * sc); s.circ(cx, cy, 11200 * sc)
    s.circ(cx, cy - 11450 * sc, 550 * sc); s.circ(cx, cy + 11450 * sc, 550 * sc)
    s.dim_h(cx - 11450 * sc, cx + 11450 * sc, cy + 11450 * sc + 40, "Dia22900 (RECORD)")
    s.dim_v(cy - 11200 * sc, cy - 11450 * sc, cx + 11450 * sc + 46, "WALL 250 (DEFAULT)")
    s.txt(cx, cy - 340, "POLAR BOSSES Dia1100 x 300 (DEFAULT) BOTH POLES - BORE Dia360 = B3 INTERFACE", 14)
    s.txt(cx, cy, "SECTION A-A (EQUATORIAL PORTS AT 0/180 deg, INSTR x4 AT LAT 45)", 13.5)
    s.txt(930, 300, "PORTS (ALL DEFAULT SIZES):", 15, bold=True)
    s.txt(930, 335, "FUEL FEED +X: BOSS Dia620, BORE Dia300", 14)
    s.txt(930, 365, "EXHAUST -X: BOSS Dia940, BORE Dia500", 14)
    s.txt(930, 395, "INSTRUMENT x4: BOSS Dia300, BORE Dia100", 14)
    s.txt(930, 440, "CONTEXT (RECORD, NOT GEOMETRY):", 15, bold=True)
    s.txt(930, 475, "MHD POINT B=5 T, n=1e20 m-3, T=10 keV D-T", 14)
    s.txt(930, 505, "FUEL: D 3.556 / T 5.325 kg/day AT 34.7 GW FUSION", 14)
    s.txt(930, 535, "LEDGER 54.03375 GW = 34.7 + 19.33375 CRYSTALS", 14)
    s.save("DRAWING_D1_CORE_SHELL", GEN + [
        "MATERIAL: STEEL 7850 kg/m3 (DEFAULT). SHELL MASS FROM CAD SOLID - SEE REPORT; RECORD CORE LINE 5,030.3 t IS A MEAN-DENSITY ESTIMATE.",
        "NO NEGATIVE-ENERGY MECHANISM MODELLED OR CLAIMED - SOURCE OPEN, UNTOUCHED."])
def ports():
    s = Sheet("D2 FUEL FEED + D3 EXHAUST PORT FLANGES", "Seal grooves modelled - seals are separate modelled rings (D6), never boxes")
    for cx, fd, ft, bore, pcd, n, bd, gid, god, lbl in [
            (300, 600, 50, 300, 500, 12, 20, 380, 440, "D2 FUEL: Dia600 t50, 12x M20 PCD500"),
            (880, 900, 60, 500, 780, 16, 24, 580, 660, "D3 EXHAUST: Dia900 t60, 16x M24 PCD780")]:
        sc = 0.42 if fd == 600 else 0.30
        cy = 400
        s.circ(cx, cy, fd / 2 * sc); s.circ(cx, cy, bore / 2 * sc); s.circ(cx, cy, pcd / 2 * sc, dash="5,4")
        s.circ(cx, cy, gid / 2 * sc, c="#080"); s.circ(cx, cy, god / 2 * sc, c="#080")
        for i in range(n):
            a = math.radians(i * 360 / n)
            s.circ(cx + pcd / 2 * sc * math.cos(a), cy + pcd / 2 * sc * math.sin(a), (bd + 2) / 2 * sc)
        s.dim_h(cx - fd / 2 * sc, cx + fd / 2 * sc, cy + fd / 2 * sc + 30, f"Dia{fd:.0f} (DEFAULT)")
        s.txt(cx, cy + fd / 2 * sc + 62, lbl, 13.5)
        s.txt(cx, cy + fd / 2 * sc + 88, f"BORE Dia{bore:.0f} - GROOVE Dia{gid:.0f}/{god:.0f} x 8 DEEP", 13.5)
    s.txt(620, 640, "FACE SEAL: METAL C-SEAL RING (D6) SEATED IN GROOVE - GROOVE + RING BOTH MODELLED IN 3D", 14.5, bold=True)
    s.save("DRAWING_D2_D3_PORTS", GEN + [
        "FASTENER STACKS MODELLED IN FULL (WASHER/HEAD/SHANK/WASHER/NUT) IN EVERY STEP FILE.",
        "MATERIAL: STEEL. FINISH: FACE Ra 1.6, GROOVE Ra 0.8. EXHAUST FLOW: CORE EXHAUST -> STERN PROTON ENGINES (RECORD)."])
def d4():
    s = Sheet("D4 INSTRUMENTATION FEEDTHROUGH (x4 ON SHELL)", "Flange + plug disc - 4 cable pass holes")
    cx, cy, sc = 380, 420, 1.1
    s.circ(cx, cy, 130 * sc); s.circ(cx, cy, 105 * sc, dash="5,4"); s.circ(cx, cy, 50 * sc)
    s.circ(cx, cy, 70 * sc, c="#080"); s.circ(cx, cy, 90 * sc, c="#080")
    for i in range(6):
        a = math.radians(i * 60)
        s.circ(cx + 105 * sc * math.cos(a), cy + 105 * sc * math.sin(a), 6.75 * sc)
    for i in range(4):
        a = math.radians(i * 90 + 45)
        s.circ(cx + 28 * sc * math.cos(a), cy + 28 * sc * math.sin(a), 10 * sc)
    s.dim_h(cx - 130 * sc, cx + 130 * sc, cy + 130 * sc + 30, "Dia260 (DEFAULT)")
    s.txt(cx, cy + 130 * sc + 64, "6x Dia13.5 PCD210 M12 - PLUG 4x Dia20 - GROOVE Dia140/180x6", 14)
    s.txt(900, 380, "SIDE STACK: flange t30 / plug t20 at z5", 14.5)
    s.rect(790, 420, 286 * 0.8, 30); s.rect(830, 398, 96 * 0.8, 20, fill="#ddd")
    s.save("DRAWING_D4_INSTRUMENT_FEEDTHROUGH", GEN + [
        "MATERIAL: STEEL. SEAL: D6 INSTRUMENT RING Dia160 IN GROOVE. MASS PER UNIT IN REPORT; SHELL CARRIES 4."])
def d5():
    s = Sheet("D5 POLAR HUB SHAFT (x2, ONE PER POLE)", "Dia360 = B3 bore of record - key + collar + locknut retaining stack")
    x0, y0, sc = 90, 330, 0.42
    s.rect(x0, y0, 2600 * sc, 360 * sc)
    s.rect(x0 + 300 * sc, y0 - 19 * sc, 900 * sc, 45 * sc, fill="#c9a227")
    s.rect(x0 + 1500 * sc, y0 - 80 * sc, 80 * sc, 520 * sc)
    s.rect(x0 + 2340 * sc, y0 - 80 * sc, 90 * sc, 520 * sc)
    s.dim_h(x0, x0 + 2600 * sc, y0 + 360 * sc + 46, "2600 (DEFAULT)")
    s.dim_v(y0, y0 + 360 * sc, x0 - 34, "Dia360")
    s.txt(620, y0 - 90, "KEY 90 x 45 x 900 (DIN 6885) IN KEYWAY t1 26 - PROUD 19 INTO B3 KEYWAY 21 DEEP", 14)
    s.txt(620, y0 + 360 * sc + 96, "COLLAR Dia520x80 + 2x M20 SET SCREWS - HEX LOCKNUT AF520 x 90 (THREAD NOT MODELLED)", 14)
    s.save("DRAWING_D5_HUB_SHAFT", GEN + [
        "MATERIAL: STEEL. FINISH: JOURNAL Ra 0.8 GROUND, KEYWAY Ra 3.2. FIT IN B3 BORE: H7/k6 (DEFAULT CALLOUT)."])
def d7():
    s = Sheet("D7 HUB SEAL HOUSING + SEAL RINGS / D6 PORT SEALS", "Seals modelled as rings with split gaps - grooves modelled - no seal is a box")
    cx, cy, sc = 340, 410, 0.62
    s.circ(cx, cy, 310 * sc); s.circ(cx, cy, 186 * sc); s.circ(cx, cy, 280 * sc, dash="5,4")
    for i in range(8):
        a = math.radians(i * 45)
        s.circ(cx + 280 * sc * math.cos(a), cy + 280 * sc * math.sin(a), 8.75 * sc)
    s.dim_h(cx - 310 * sc, cx + 310 * sc, cy + 310 * sc + 30, "Dia620 OD / Dia372 BORE (DEFAULT)")
    s.txt(cx, cy + 310 * sc + 64, "8x Dia17.5 PCD560 M16 - t150 - 3 GROOVES AT z35/75/115", 14)
    sx, sy = 720, 300
    for i, zc in enumerate((0, 60, 120)):
        s.rect(sx, sy + zc, 190, 18, fill="#c9a227")
    s.txt(sx + 95, sy - 26, "3 SPLIT SEAL RINGS Dia356/380 x 18, GAP 18 deg", 14)
    s.txt(sx + 95, sy + 190, "RING ID 356 ON SHAFT Dia360 = INTERFERENCE (DEFAULT)", 13.5)
    s.txt(900, 560, "D6 PORT C-SEALS: Dia410 / 620 / 160 RINGS, CS Dia30/30/20", 14)
    s.save("DRAWING_D7_SEALS", GEN + [
        "MATERIAL: HOUSING STEEL; RINGS SEAL METAL 8900 kg/m3 (DEFAULT). FINISH: BORE Ra 0.8, RING FACES Ra 1.6."])
def d8d9():
    s = Sheet("D8 HUB-TO-SPINE ADAPTER + D9 HUB-TO-RING FLANGE", "Interfaces: hub -> brass spine, hub -> gold ring pair")
    cx, cy, sc = 320, 420, 0.30
    s.circ(cx, cy, 750 * sc); s.circ(cx, cy, 440 * sc); s.circ(cx, cy, 650 * sc, dash="5,4")
    for i in range(16):
        a = math.radians(i * 22.5)
        s.circ(cx + 650 * sc * math.cos(a), cy + 650 * sc * math.sin(a), 16.5 * sc)
    s.dim_h(cx - 750 * sc, cx + 750 * sc, cy + 750 * sc + 30, "D8: Dia1500/880 x 80 (DEFAULT)")
    s.txt(cx, cy + 750 * sc + 64, "16x Dia33 PCD1300 M30 - PILOT RECESS Dia904x12 FOR B3 Dia900 - 8 RIBS 240x130 t14", 13.5)
    cx2, sc2 = 920, 0.36
    s.circ(cx2, cy, 600 * sc2); s.circ(cx2, cy, 180 * sc2); s.circ(cx2, cy, 510 * sc2, dash="5,4")
    for i in range(12):
        a = math.radians(i * 30)
        s.circ(cx2 + 510 * sc2 * math.cos(a), cy + 510 * sc2 * math.sin(a), 14.5 * sc2)
    s.dim_h(cx2 - 600 * sc2, cx2 + 600 * sc2, cy + 600 * sc2 + 30, "D9: Dia1200 (DEFAULT)")
    s.txt(cx2, cy + 600 * sc2 + 64, "t70 + BOSS Dia700x50 - BORE Dia360 + KEYWAY 90x21 - 12x M27 PCD1020 - WELD a12 TORUS", 13)
    s.save("DRAWING_D8_D9_INTERFACES", GEN + [
        "MATERIAL: STEEL. WELD D9 BOSS FOOT: FILLET a12 (RECORD SIZE) MODELLED AS TORUS BEAD.",
        "B3 HUB BRACKET (PRIOR PACKAGE) IS REFERENCED, NOT REMODELLED: Dia900 FLANGE, Dia360 H7 BORE + KEYWAY, 8x M24."])
def asm():
    s = Sheet("SUBASSEMBLY - PROTON CORE + POLAR HUBS", "Both poles fitted - B3 referenced from prior package - ports at equator / lat 45")
    cx, cy, sc = 430, 450, 0.030
    s.circ(cx, cy, 11450 * sc); s.circ(cx, cy, 11200 * sc, dash="5,4")
    s.rect(cx - 40, cy - 13600 * sc, 80, 27200 * sc)
    s.txt(cx + 500, cy - 330, "NORTH STACK: B3 (REF) / SEAL HOUSING / SPINE ADAPTER / SHAFT / RING FLANGE", 13.5)
    s.txt(cx + 500, cy + 330, "SOUTH STACK MIRRORED", 13.5)
    s.txt(950, 300, "JOINTS: K1 B3->polar boss 8x M24 - K2 shaft->B3 key + H7/k6", 14)
    s.txt(950, 332, "K3 collar + locknut retain shaft - K4 seal housing 8x M16", 14)
    s.txt(950, 364, "K5 adapter->spine 16x M30 - K6 ring flange 12x M27", 14)
    s.txt(950, 396, "K7 fuel 12x M20 - K8 exhaust 16x M24 - K9 instr 6x M12 x4", 14)
    s.txt(950, 460, "CORE Dia22.9 m RECORD - COPPER RING CENTRELINE R12.50 m CLEARS SHELL R11.45 m", 14, bold=True)
    s.save("DRAWING_SUBASSEMBLY_CORE_HUBS", GEN + ["SEE REPORT FOR MASS TABLE, DEFAULTS REGISTER AND THIS-SUBSYSTEM TEST COUNT."])
d1(); ports(); d4(); d5(); d7(); d8d9(); asm()
if _doc:
    _doc.saveas(os.path.join(OUT, "DRAWINGS_CORE_HUBS.dxf"))
    print("dxf written")
print("drawings done:", sorted(os.listdir(OUT)))
