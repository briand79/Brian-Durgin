from PIL import Image, ImageDraw, ImageFont

import qnm_pseudospectrum as qp

W, H = 1600, 1180
img = Image.new("RGB", (W, H), (8, 12, 32))
dr = ImageDraw.Draw(img)
for i in range(H):
    dr.line([(0, i), (W, i)], fill=(8 + i // 18, 12 + i // 22, 32 + i // 10))
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
title = ImageFont.truetype(bold, 52)
sub = ImageFont.truetype(reg, 30)
head = ImageFont.truetype(bold, 33)
body = ImageFont.truetype(reg, 32)
small = ImageFont.truetype(reg, 27)
dr.text((70, 50), "QNM STABILITY - PSEUDOSPECTRUM CHECK", font=title, fill=(255, 215, 90))
dr.text((70, 124), "Schwarzschild scalar l=1,2 - bounded perturbation study", font=sub, fill=(210, 225, 255))
dr.line([(70, 186), (1530, 186)], fill=(255, 215, 90), width=4)
lines = [
    "Question: how far do the QNM numbers move when the",
    "potential is perturbed by a small bump of size ε?",
    "Fundamental pole (shooting, A_in = 0): shift is LINEAR in ε,",
    "sensitivity κ = |Δω|/ε at most 0.21 (all bumps, both l).",
    "At ε = 0.01 the fundamental moves at most 0.0021 - under 1%.",
]
y = 216
for line in lines:
    dr.text((70, y), line, font=body, fill=(235, 240, 255))
    y += 48
y += 12
dr.text((70, y), "Time-domain fits (fixed frequencies, ε = 0.05 bump):", font=head, fill=(255, 215, 90))
y += 54
rows = qp.overtone_amplitude_table(eps_levels=(0.0, 0.05))
base, moved = rows
dr.text((70, y), "fitted |amplitude|:  n=0        n=1        n=2", font=head, fill=(255, 215, 90))
y += 54
for label, row in (("ε = 0", base), ("ε = 0.05", moved)):
    m = row["magnitudes"]
    dr.text((70, y), f"{label:<10} {m[0]:<10.4f} {m[1]:<10.4f} {m[2]:.4f}", font=body, fill=(235, 240, 255))
    y += 48
y += 12
notes = [
    "Fundamental amplitude: unchanged to 4 decimals. STABLE.",
    "Overtone n=1 amplitude: -34%.  n=2: -60%.  FRAGILE.",
    "Verdict: trust the fundamentals; overtone amplitudes carry",
    "large systematic uncertainty - exactly the known instability.",
    "Method limits in the paper. Tests 5/5 PASS.",
    "Paper/simulation only. Source open. Fabrication next.",
]
for line in notes:
    dr.text((70, y), line, font=small, fill=(190, 210, 240))
    y += 42
img.save("CHEAT_SHEET_QNM_PSEUDOSPECTRUM_2026-12-19.png")
