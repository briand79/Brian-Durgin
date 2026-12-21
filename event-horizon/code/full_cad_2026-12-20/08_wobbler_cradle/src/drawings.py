import os, sys, math, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrow
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "drawings")

def sheet(name, title, draw, dims):
    fig, ax = plt.subplots(figsize=(16, 11))
    ax.set_aspect("equal"); ax.axis("off")
    draw(ax)
    ax.set_title(title, fontsize=15, weight="bold", loc="left")
    ax.text(0.01, 0.01, "EVENT HORIZON 002 - SUBSYSTEM 8 WOBBLER + ASSEMBLY CRADLE - PAPER CAD ONLY\n"
            + "\n".join(dims) + "\nGeneral tolerance ISO 2768-mK (DEFAULT). All dims mm. (D)=DEFAULT, (R)=RECORD.",
            transform=ax.transAxes, fontsize=8.5, family="monospace", va="bottom")
    for ext in ("svg", "pdf"):
        fig.savefig(os.path.join(OUT, f"DRAWING_{name}.{ext}"), bbox_inches="tight")
    plt.close(fig)
    # DXF via ezdxf: title + dimension text block
    try:
        import ezdxf
        doc = ezdxf.new(); msp = doc.modelspace()
        msp.add_text(title, dxfattribs={"height": 500})
        for i, d in enumerate(dims):
            msp.add_text(d, dxfattribs={"height": 300}).set_placement((0, -600 - i * 450))
        doc.saveas(os.path.join(OUT, f"DRAWING_{name}.dxf"))
    except Exception as e:
        print("dxf skip", name, e)

def dim_h(ax, x1, x2, y, txt):
    ax.annotate("", xy=(x1, y), xytext=(x2, y), arrowprops=dict(arrowstyle="<->", lw=1))
    ax.text((x1 + x2) / 2, y, txt, ha="center", va="bottom", fontsize=9)

def d_w1(ax):
    for (od, idd) in [(3800, 3260), (3000, 2440)]:
        ax.add_patch(Circle((0, 0), od / 2, fill=False, lw=1.6)); ax.add_patch(Circle((0, 0), idd / 2, fill=False, lw=1.2))
    for i in range(40):
        a = math.radians(i * 9); ax.add_patch(Circle((1565 * math.cos(a), 1565 * math.sin(a)), 120, fill=False, lw=0.7))
    dim_h(ax, -1900, 1900, 2150, "OD 3800 (D) outer race"); dim_h(ax, -1500, 1500, -2250, "ID 2440 (D) inner race bore")
    ax.text(0, 0, "40x BALL\nDia240 (D)\nPITCH R1565", ha="center", fontsize=10)

def d_w2(ax):
    ax.add_patch(Circle((0, 0), 1800, fill=False, lw=1.8))
    for i in range(60):
        a = math.radians(i * 6); ax.add_patch(Rectangle((1750 * math.cos(a) - 80, 1750 * math.sin(a) - 150), 160, 300, fill=False, lw=0.6))
    ax.add_patch(Circle((2860, 0), 360, fill=False, lw=1.6))
    dim_h(ax, -1800, 1800, 2150, "TABLE Dia3600 x 200 (D)"); dim_h(ax, 2500, 3220, -700, "PINION Dia720, 12T (D)")
    ax.text(0, -2400, "RING GEAR 60T : PINION 12T = 5:1 SLEW STAGE (D) - feeds 3000:1 total gearing (R)", ha="center", fontsize=10)

def d_w3(ax):
    ax.add_patch(Rectangle((-2200, -880), 4400, 80, fill=False, lw=1.6))
    ax.add_patch(Rectangle((-2100, -800), 200, 800, fill=False, lw=1.4)); ax.add_patch(Rectangle((400, -800), 1700, 800, fill=False, lw=1.4))
    ax.text(1200, -400, "HOUSING OD4200/ID4000 x 800 (D)\n90 deg SECTION REMOVED", fontsize=10)
    for sx in (-1250, 1250):
        ax.add_patch(Rectangle((sx - 200, 500), 400, 1500, fill=False, lw=1.6))
    ax.add_patch(Rectangle((-1650, 1700), 3300, 600, fill=False, lw=1.8))
    dim_h(ax, -1650, 1650, 2500, "CROSS SHAFT Dia600 x 3300 (D), axis X, tilt centre z=2000")
    ax.text(0, 2900, "YOKE CHEEKS t400 (D), a12 WELD BEADS (R size) AT FEET - TILT BEARINGS: DRAWING W3A", ha="center", fontsize=10)

def d_w3a(ax):
    for (od, idd) in [(1280, 1080), (920, 620)]:
        ax.add_patch(Circle((0, 0), od / 2, fill=False, lw=1.6)); ax.add_patch(Circle((0, 0), idd / 2, fill=False, lw=1.2))
    for i in range(24):
        a = math.radians(i * 15); ax.add_patch(Circle((500 * math.cos(a), 500 * math.sin(a)), 55, fill=False, lw=0.7))
    dim_h(ax, -640, 640, 800, "OUTER RACE OD1280 (D)"); ax.text(0, -950, "24x BALL Dia110 (D) PITCH R500 - ONE PER CHEEK, SHAFT Dia600 BORE", ha="center", fontsize=10)

def d_w4(ax):
    ax.add_patch(Circle((0, 0), 1100, fill=False, lw=1.8)); ax.add_patch(Circle((0, 0), 600, fill=False, lw=1.4))
    ax.add_patch(Circle((0, 0), 950, fill=False, lw=0.7, linestyle="--"))
    for i in range(24):
        a = math.radians(i * 15); ax.add_patch(Circle((950 * math.cos(a), 950 * math.sin(a)), 18, fill=False, lw=0.8))
    dim_h(ax, -1100, 1100, 1350, "FLANGE Dia2200 x 120 (D) - COPPER Z INTERFACE (R connection)")
    ax.text(0, -1500, "24x M36 FULL STACKS ON PCD 1900 (D) - BORE Dia1200 - a12 WELD TORUS (R size)", ha="center", fontsize=10)

def d_c1(ax):
    B = 48000
    ax.add_patch(Rectangle((-B / 2, -B / 2), B, B, fill=False, lw=2))
    ax.add_patch(Rectangle((-B / 2 + 800, -B / 2 + 800), B - 1600, B - 1600, fill=False, lw=0.8))
    for f in (-0.5, 0, 0.5):
        ax.plot([f * (B - 1600), f * (B - 1600)], [-B / 2 + 800, B / 2 - 800], lw=1)
        ax.plot([-B / 2 + 800, B / 2 - 800], [f * (B - 1600), f * (B - 1600)], lw=1)
    ax.set_xlim(-27000, 27000); ax.set_ylim(-27000, 27000)
    dim_h(ax, -24000, 24000, 25500, "48000 = 48 m CRADLE BASE (R)")
    ax.text(0, -26200, "HOLLOW BOX BEAMS 800x800 WALL 40 (D) - GUSSETS 400x400x12 (R) - a12 WELDS (R)", ha="center", fontsize=10)

def d_c2(ax):
    ax.add_patch(Rectangle((-700, -360), 1400, 60, fill=False, lw=1.4))
    ax.add_patch(Rectangle((-325, 60), 650, 1800, fill=False, lw=1.6))
    ax.add_patch(Circle((0, 1978), 160, fill=False, lw=1.8)); ax.add_patch(Circle((0, 2080), 65, fill=False, lw=1.4))
    ax.add_patch(Rectangle((-900, 2198), 1800, 450, fill=False, lw=1.8))
    ax.plot([-900, 900], [2528, 2528], lw=0.8, linestyle="--")
    ax.text(1150, 2100, "LOAD CELL (D): BODY Dia320x220\nBUTTON Dia130 + GLAND + CABLE", fontsize=10)
    ax.text(1150, 800, "POST 650x650x1800 (D)\n4 RIBS + JACK Dia130\nPAD Dia650, HANDWHEEL", fontsize=10)
    dim_h(ax, -900, 900, 2850, "HEAD 1800 WIDE, CONFORMING CUT R1350 (D: gold tube R1300 (R env) + 50)")
    ax.set_xlim(-1600, 3200); ax.set_ylim(-700, 3100)

def d_c3(ax):
    ax.add_patch(Circle((0, 30), 325, fill=False, lw=1.6)); ax.add_patch(Circle((0, 105), 100, fill=False, lw=1.4))
    ax.add_patch(Rectangle((-65, 150), 130, 700, fill=False, lw=1.6))
    ax.add_patch(Circle((0, 700), 230, fill=False, lw=1.2))
    dim_h(ax, -325, 325, -250, "PAD Dia650 x 60 (D)")
    ax.text(600, 400, "SCREW Dia130 (D), HEX AF190,\nHANDWHEEL Dia460, SWIVEL BALL,\n4x M20 STACKS PCD 520", fontsize=10)
    ax.set_xlim(-800, 2400); ax.set_ylim(-500, 1100)

def d_seq(ax):
    stages = ["1 CRADLE", "2 BRASS", "3 COPPER", "4 GOLD X/Y HUBS", "5 BEARINGS",
              "6 CRYSTALS", "7 GEARING 3000:1", "8 PROTON CORE LAST", "9 CAGE/ROOM/FORKS/\nMASTER COMPUTER", "10 DRY SPIN 0.50 RPM"]
    ax.set_xlim(0, 10); ax.set_ylim(0, 4)
    for i, s in enumerate(stages):
        x = i % 5; y = 2.6 - (i // 5) * 1.6
        ax.add_patch(Rectangle((x * 2 + 0.1, y), 1.8, 1.1, fill=False, lw=1.6))
        ax.text(x * 2 + 1.0, y + 0.55, s, ha="center", va="center", fontsize=9)
        if i % 5 < 4: ax.annotate("", xy=(x * 2 + 2.0, y + 0.55), xytext=(x * 2 + 1.95, y + 0.55), arrowprops=dict(arrowstyle="->"))
    ax.text(5, 0.2, "ASSEMBLY SEQUENCE OF RECORD - CRADLE NEVER TWO-POINT: 16 SADDLES/RING WITH LOAD CELLS LIVE FROM STAGE 2", ha="center", fontsize=10)

sheet("W1_SLEW_BEARING", "W1 - WOBBLER SLEW BEARING (races + balls)", d_w1,
      ["Outer race OD3800/ID3260x300 (D)", "Inner race OD3000/ID2440x280 (D)", "Balls 40x Dia240 Si3N4-class pitch R1565 (D)", "Spin 0.50 RPM / precession 0.50 RPM (R)"])
sheet("W2_TABLE_DRIVE", "W2 - ROTATING TABLE + DRIVE INTERFACE", d_w2,
      ["Table Dia3600x200 (D)", "Ring gear 60T, pinion 12T Dia720 (D) = 5:1", "12x M30 stacks PCD3200 (D)"])
sheet("W3_YOKE_HOUSING", "W3 - TILT YOKE + SECTIONED HOUSING", d_w3,
      ["Housing OD4200/ID4000x800, 90deg section (D)", "Cross shaft Dia600 (D)", "16x M24 base stacks (D)"])
sheet("W3A_TILT_BEARINGS", "W3A - TILT BEARINGS (per cheek)", d_w3a,
      ["Races OD1280/ID1080, OD920/ID620 (D)", "24x balls Dia110 pitch R500 (D)"])
sheet("W4_TOP_FLANGE", "W4 - COPPER Z TOP FLANGE INTERFACE", d_w4,
      ["Flange Dia2200x120, bore Dia1200 (D)", "24x M36 stacks PCD1900 (D)", "Copper Z connects to wobbler (R)"])
sheet("C1_CRADLE_BASE_FRAME", "C1 - ASSEMBLY CRADLE BASE FRAME 48 m", d_c1,
      ["Base 48000x48000 (R)", "Beams 800x800 wall 40 hollow box (D)", "Gusset plates 400x400x12 (R), welds a12 (R)"])
sheet("C2_SADDLE_LOADCELL_JACK", "C2 - SADDLE STATION (16 PER RING, R)", d_c2,
      ["Head conforming R1350 (D)", "Load cell body Dia320x220, button Dia130 (D)", "16 saddles/ring x 3 rings = 48 stations (R count)"])
sheet("C3_LEVELLING_FOOT", "C3 - LEVELLING FOOT ASSEMBLY", d_c3,
      ["Pad Dia650x60 (D)", "Screw Dia130, travel by handwheel (D)", "4x M20 stacks (D)"])
sheet("ASSEMBLY_SEQUENCE", "STAGED ASSEMBLY STATES - SEQUENCE OF RECORD", d_seq,
      ["Sequence of record (task/MEMORY)", "Proton core LAST", "Dry spin 0.50 RPM (R)"])
print("drawings done")
