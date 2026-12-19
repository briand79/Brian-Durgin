import pathlib
from PIL import Image, ImageDraw, ImageFont
W, H = 1600, 1250
img = Image.new("RGB", (W, H), (8, 12, 32))
dr = ImageDraw.Draw(img)
for i in range(H):
    dr.line([(0, i), (W, i)], fill=(8 + i // 18, 12 + i // 22, 32 + i // 10))
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
title = ImageFont.truetype(bold, 52)
sub = ImageFont.truetype(reg, 29)
head = ImageFont.truetype(bold, 33)
body = ImageFont.truetype(reg, 30)
small = ImageFont.truetype(reg, 26)
dr.text((70, 42), "MASTER MERGE 2026-12-19", font=title, fill=(255, 215, 90))
dr.text((70, 114), "Overtones + EM s=\u00b11 + ringdown + excitation/greybody", font=sub, fill=(210, 225, 255))
dr.line([(70, 166), (1530, 166)], fill=(255, 215, 90), width=4)
rows = [
    ("OVERTONES n=1,2  17/17", ["scalar a=0 n=1 0.264449-0.306257i  n=2 0.229539-0.540133i", "grav a=0 n=1 0.346711-0.273915i  n=2 0.301053-0.478277i", "a/M=0.99 grav n=1 0.870645-0.088175i"]),
    ("EM TEUKOLSKY s=\u00b11  8/8", ["l=m=1 isospectral |\u0394\u03c9|<1e-9", "a=0 0.248263-0.092488i   0.99 0.463399-0.031292i"]),
    ("RINGDOWN  10/10", ["l=1 0.292800-0.097296i  err \u22640.37%", "l=2 0.482736-0.096435i  err \u22640.34%  Schwarzschild scalar"]),
    ("EXCITATION / GREYBODY  19/19", ["B grav l=2 +0.126902+0.020315i  |B|=0.128518", "\u0393=1/|A_in|\u00b2  \u03c3\u219216\u03c0M\u00b2 low \u03c9  \u219227\u03c0M\u00b2 high \u03c9", "Hawking scalar P=7.4382e-5/M\u00b2  peak \u03c9M=0.116"]),
]
y = 196
for title_row, lines in rows:
    dr.text((70, y), title_row, font=head, fill=(255, 215, 90))
    y += 48
    for line in lines:
        dr.text((90, y), line, font=body, fill=(235, 240, 255))
        y += 42
    y += 26
notes = ["Merged after WB-6, before Chapter 2. WB-001 untouched.", "Paper/simulation only. Source open. Manufacturing closed.", "No video. Nothing posted. Forks sensors only."]
for line in notes:
    dr.text((70, y), line, font=small, fill=(190, 210, 240))
    y += 38
img.save(pathlib.Path(__file__).resolve().parent / "CHEAT_SHEET_MASTER_MERGE_2026-12-19.png")
