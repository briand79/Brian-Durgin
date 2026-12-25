import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

base = Path(__file__).resolve().parent
data = json.loads((base / "cheat_sheet_data.json").read_text(encoding="utf-8"))
W = 1600
H = 1960
img = Image.new("RGB", (W, H), (10, 14, 26))
d = ImageDraw.Draw(img)
fd = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
fr = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
title = ImageFont.truetype(fd, 64)
h2 = ImageFont.truetype(fd, 40)
body = ImageFont.truetype(fr, 34)
small = ImageFont.truetype(fr, 29)
gold = (232, 184, 75)
white = (240, 244, 250)
mut = (170, 182, 200)
cyan = (110, 200, 235)
green = (120, 220, 150)
y = 56
d.text((60, y), data["title"], font=title, fill=gold)
y += 92
d.text((60, y), data["subtitle"], font=small, fill=mut)
y += 78
for sec in data["sections"]:
    d.rounded_rectangle([48, y, W - 48, y + sec["h"]], radius=18, outline=(70, 90, 120), width=3, fill=(16, 24, 42))
    d.text((76, y + 22), sec["head"], font=h2, fill=cyan)
    yy = y + 84
    for line in sec["lines"]:
        d.text((76, yy), line[0], font=body, fill=white)
        d.text((1050, yy), line[1], font=body, fill=green)
        yy += 52
    y += sec["h"] + 28
d.text((60, y + 6), data["footer"], font=small, fill=mut)
img.save(base / data["out"])
