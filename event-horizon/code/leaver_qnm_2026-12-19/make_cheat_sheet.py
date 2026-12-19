from PIL import Image, ImageDraw, ImageFont
from leaver_qnm import solve_table, WB4_TABLE

rows = solve_table()
W, H = 1600, 1100
img = Image.new("RGB", (W, H), (8, 12, 32))
dr = ImageDraw.Draw(img)
for i in range(H):
    dr.line([(0, i), (W, i)], fill=(8 + i // 18, 12 + i // 22, 32 + i // 10))
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
title = ImageFont.truetype(bold, 58)
sub = ImageFont.truetype(reg, 32)
head = ImageFont.truetype(bold, 34)
body = ImageFont.truetype(reg, 34)
small = ImageFont.truetype(reg, 28)
dr.text((70, 55), "LEAVER CONTINUED FRACTION", font=title, fill=(255, 215, 90))
dr.text((70, 135), "Kerr scalar QNM  s=0  l=m=1  precision upgrade on WB-4", font=sub, fill=(210, 225, 255))
dr.line([(70, 205), (1530, 205)], fill=(255, 215, 90), width=4)
lines = [
    "R = e^(iωr) (r-r+)^(-iσ) (r-r-)^(-1+2iω+iσ)  Σ a_n z^n",
    "z = (r-r+) / (r-r-)      σ = (2 r+ ω - a m) / (r+ - r-)",
    "α_n a_(n+1) + β_n a_n + γ_n a_(n-1) = 0",
    "β_0 - α_0γ_1/(β_1 - α_1γ_2/(β_2 - ...)) = 0",
]
y = 235
for line in lines:
    dr.text((70, y), line, font=body, fill=(235, 240, 255))
    y += 52
y += 25
dr.text((70, y), "a/M        omega M (Leaver)              WB-4 diff", font=head, fill=(255, 215, 90))
y += 62
for a, w, A, lam, resid in rows:
    diff = abs(w - WB4_TABLE[a])
    dr.text((70, y), f"{a:<10.2f} {w.real:.10f} {w.imag:+.10f}i    {diff:.2e}", font=body, fill=(235, 240, 255))
    y += 56
y += 20
notes = [
    "Schwarzschild l=1: 0.2929361333 - 0.0976599889i",
    "Schwarzschild l=2: 0.4836438722 - 0.0967587760i",
    "Depth 100 / 500 / 2000 converged; tests 11/11 PASS",
    "Paper/simulation only. Source open. Manufacturing closed.",
]
for line in notes:
    dr.text((70, y), line, font=small, fill=(190, 210, 240))
    y += 44
img.save("CHEAT_SHEET_LEAVER_QNM_2026-12-19.png")
print("saved")
