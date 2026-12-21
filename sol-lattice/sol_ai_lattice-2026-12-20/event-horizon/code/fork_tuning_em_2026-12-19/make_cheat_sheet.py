from PIL import Image, ImageDraw, ImageFont

import fork_tuning_em as ft

W, H = 1600, 1180
img = Image.new("RGB", (W, H), (8, 12, 32))
dr = ImageDraw.Draw(img)
for i in range(H):
    dr.line([(0, i), (W, i)], fill=(8 + i // 18, 12 + i // 22, 32 + i // 10))
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
title = ImageFont.truetype(bold, 54)
sub = ImageFont.truetype(reg, 30)
head = ImageFont.truetype(bold, 33)
body = ImageFont.truetype(reg, 33)
small = ImageFont.truetype(reg, 27)
dr.text((70, 50), "TF-002 FORK TUNING - EM MODE ADDED", font=title, fill=(255, 215, 90))
dr.text((70, 126), "EM s=±1, l=m=1 QNM dial - forks SENSORS ONLY", font=sub, fill=(210, 225, 255))
dr.line([(70, 188), (1530, 188)], fill=(255, 215, 90), width=4)
lines = [
    "f = Re(ω) x 32,311 / M(sun) Hz      γ = |Im(ω)| x 32,311 / M(sun)",
    "EM sits below scalar at every spin: f(EM)/f(scalar) 0.85 to 0.94",
    "EM sits well below grav: f(EM)/f(grav) 0.66 down to 0.53",
]
y = 218
for line in lines:
    dr.text((70, y), line, font=body, fill=(235, 240, 255))
    y += 50
y += 14
dr.text((70, y), "440 Hz fork selects (EM):", font=head, fill=(255, 215, 90))
y += 54
dr.text((70, y), "a/M      M(sun)     γ Hz       Q", font=head, fill=(255, 215, 90))
y += 56
for row in ft.table_at_freq():
    dr.text((70, y), f"{row['spin']:<8.2f} {row['mass_sun']:<10.3f} {row['gamma_hz']:<10.2f} {row['quality']:.3f}", font=body, fill=(235, 240, 255))
    y += 50
y += 14
notes = [
    "Honest limit: at 35.48 M(sun) the EM-scalar gap (27-47 Hz) is",
    "smaller than the EM linewidth γ (28-84 Hz) except near a=0.99 -",
    "EM and scalar lines overlap; EM-grav gap always clears γ.",
    "Three modes help, but EM vs scalar needs amplitude/phase too.",
    "Fork linewidth 0.22 Hz never the limit. Tests 6/6 PASS.",
    "Paper/simulation only. Sensors only. No design change.",
]
for line in notes:
    dr.text((70, y), line, font=small, fill=(190, 210, 240))
    y += 42
img.save("CHEAT_SHEET_FORK_TUNING_EM_2026-12-19.png")
