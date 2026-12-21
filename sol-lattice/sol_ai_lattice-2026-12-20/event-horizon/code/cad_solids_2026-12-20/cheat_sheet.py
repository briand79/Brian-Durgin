import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = 1600
def font(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz)

lines = [
    ("title", "EVENT HORIZON 002 — CAD SOLIDS"),
    ("sub", "Brackets · Cables · Pinions — every line, every joint, no boxes"),
    ("h", "WHAT WAS BUILT (CadQuery parametric, STEP + STL + source)"),
    ("t", "B1 Node gusset bracket — 400×400×12 plate of record, boss, 4 gusset ribs,"),
    ("t", "   12 mm fillet weld beads, 8× M20 bolt/washer/nut stacks — 25.0 kg brass"),
    ("t", "B2 Track strip segment — 600 mm arc × 80 × 12 of record, 3 keying tabs — 4.7 kg"),
    ("t", "B2A Clip + 2× Si₃N₄ balls Ø120 — clip with 2× M12 stacks — 15.1 kg"),
    ("t", "B3 Polar hub bracket — Ø900 flange, Ø360 H7 bore + keyway, 8× M24 — 223.4 kg"),
    ("t", "B4 Crystal mount — 700×700 flange, bezel + retaining ring, M16×4 + M12×8 — 110.4 kg"),
    ("t", "C1 Spine cable — one bay 2936, Ø64, connectors + 3 P-clamps — 65.3 kg"),
    ("t", "C2 Crystal feed cable — 36° station arc R20580, Ø40, connectors — 80.6 kg"),
    ("t", "C3 Pinion drive cable — bent run, R300 elbows ×2, Ø50 — 45.1 kg"),
    ("h", "PINIONS — TRUE INVOLUTE, FINAL STAGE 30:1 OF RECORD"),
    ("t", "X: 28T × module 51.02 → pitch Ø1428.6 — 4,777 kg"),
    ("t", "Y: 24T × module 50.85 → pitch Ø1220.4 — 3,424 kg"),
    ("t", "Brass/wobbler: 20T × module 49.85 → pitch Ø997.0 — 2,287 kg"),
    ("t", "Each: hub boss, bore H7 + DIN keyway, set screw over keyway, retaining groove"),
    ("h", "CLEARANCE RE-RUN WITH THE REAL SOLIDS IN PLACE"),
    ("t", "Every bracket/cable inside its paper envelope band — worst gaps HOLD:"),
    ("big", "0.499 m   ·   1.025 m   ·   0.429 m"),
    ("t", "X–Y · Y–Brass · Brass–Copper — all above the 0.40 m floor ✔"),
    ("t", "Pinion cross-checks: smallest free gap P-Y vs Gold X = 0.554 m ✔"),
    ("h", "TESTS — THIS PACKAGE ONLY"),
    ("big", "75 / 75 PASS"),
    ("t", "Every STEP re-opened and measured. Drawings: 9 sheets, SVG + PDF."),
    ("foot", "Paper CAD only — nothing ordered, fabricated or quoted. Defaults flagged in the report."),
    ("foot", "Negative-energy source untouched — OPEN. Brian Durgin — 2026-12-20"),
]
H = 190 + sum(96 if k == "title" else 54 if k == "sub" else 62 if k == "h" else 66 if k == "big" else 44 if k == "t" else 40 for k, _ in lines)
img = Image.new("RGB", (W, H), (13, 15, 26))
dr = ImageDraw.Draw(img)
dr.rectangle([18, 18, W - 18, H - 18], outline=(201, 162, 39), width=4)
y = 58
for k, txt in lines:
    if k == "title":
        dr.text((W / 2, y), txt, font=font(62, True), fill=(232, 201, 106), anchor="ma"); y += 96
    elif k == "sub":
        dr.text((W / 2, y), txt, font=font(34), fill=(170, 180, 200), anchor="ma"); y += 62
    elif k == "h":
        dr.rectangle([60, y + 6, W - 60, y + 52], fill=(38, 34, 18))
        dr.text((80, y + 12), txt, font=font(33, True), fill=(232, 201, 106)); y += 66
    elif k == "big":
        dr.text((W / 2, y), txt, font=font(52, True), fill=(120, 230, 160), anchor="ma"); y += 70
    elif k == "foot":
        dr.text((W / 2, y), txt, font=font(27), fill=(150, 155, 170), anchor="ma"); y += 40
    else:
        dr.text((80, y), txt, font=font(31), fill=(228, 230, 238)); y += 44
out = os.path.join(ROOT, "CHEAT_SHEET_CAD_SOLIDS_2026-12-20.png")
img.save(out)
print(out, img.size)
