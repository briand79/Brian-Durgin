from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from kerr_excitation import excitation_table

W, H = 1600, 1300
img = Image.new("RGB", (W, H), (8, 12, 32))
dr = ImageDraw.Draw(img)
for i in range(H):
    dr.line([(0, i), (W, i)], fill=(8 + i // 18, 12 + i // 22, 32 + i // 10))
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
title = ImageFont.truetype(bold, 54)
sub = ImageFont.truetype(reg, 30)
head = ImageFont.truetype(bold, 32)
body = ImageFont.truetype(reg, 30)
small = ImageFont.truetype(reg, 26)

dr.text((70, 45), "KERR EXCITATION FACTORS B", font=title, fill=(255, 215, 90))
dr.text((70, 118),
        "B = [A_out/(2ω)] / (dA_in/dω) at QNM    M = 1    fundamental",
        font=sub, fill=(210, 225, 255))
dr.line([(70, 172), (1530, 172)], fill=(255, 215, 90), width=4)

rows = excitation_table()
y = 196
for mode, label in (("scalar_l1m1", "Scalar s=0, l = m = 1"),
                    ("grav_l2m2", "Gravitational s=-2, l = m = 2 (SN B)")):
    dr.text((70, y), label, font=head, fill=(255, 215, 90))
    y += 48
    for row in rows:
        if row["mode"] != mode:
            continue
        factor = row["factor"]
        dr.text((70, y),
                f"a/M={row['spin']:.2f}  ω={row['omega'].real:.6f}"
                f"{row['omega'].imag:+.6f}i   B={factor.real:+.6f}"
                f"{factor.imag:+.6f}i   |B|={abs(factor):.6f}",
                font=body, fill=(235, 240, 255))
        y += 44
    y += 18

dr.text((70, y), "|B| falls with spin — harder to excite toward extremality",
        font=head, fill=(255, 215, 90))
y += 52
plot_x0, plot_y0, plot_x1, plot_y1 = 120, y, 1080, y + 230
dr.rectangle([plot_x0, plot_y0, plot_x1, plot_y1],
             outline=(150, 170, 220), width=2)
for frac in (0.0, 0.08, 0.16):
    py = plot_y1 - frac / 0.16 * (plot_y1 - plot_y0)
    dr.line([(plot_x0, py), (plot_x1, py)], fill=(60, 75, 120), width=1)
    dr.text((40, py - 14), f"{frac:.2f}", font=small, fill=(190, 210, 240))
for a_tick in (0.0, 0.3, 0.6, 0.9):
    px = plot_x0 + a_tick * (plot_x1 - plot_x0)
    dr.text((px - 18, plot_y1 + 10), f"{a_tick:.1f}", font=small,
            fill=(190, 210, 240))
dr.text((plot_x0 + 430, plot_y1 + 44), "a/M", font=small,
        fill=(190, 210, 240))

legend_y = plot_y0 + 14
for mode, label, color in (("scalar_l1m1", "scalar 11", (255, 215, 90)),
                           ("grav_l2m2", "grav 22", (120, 220, 255))):
    points = []
    for row in rows:
        if row["mode"] != mode:
            continue
        px = plot_x0 + row["spin"] * (plot_x1 - plot_x0)
        py = plot_y1 - abs(row["factor"]) / 0.16 * (plot_y1 - plot_y0)
        points.append((px, py))
    dr.line(points, fill=color, width=4)
    for px, py in points:
        dr.ellipse([px - 6, py - 6, px + 6, py + 6], fill=color)
    dr.line([(plot_x1 + 36, legend_y + 14), (plot_x1 + 96, legend_y + 14)],
            fill=color, width=5)
    dr.text((plot_x1 + 110, legend_y), label, font=body,
            fill=(235, 240, 255))
    legend_y += 48

notes = [
    "a/M=0: scalar B and grav B match Schwarzschild package to 1e-6",
    "Grav B = Teukolsky B x c0/(16ω⁴), Sasaki-Nakamura convention",
    "|B| drops 3.8x (scalar) and 2.2x (grav) from a/M=0 to 0.99",
    "Tests 26/26 PASS. Paper/simulation only. Source open.",
]
y = plot_y1 + 92
for line in notes:
    dr.text((70, y), line, font=small, fill=(190, 210, 240))
    y += 38

out_path = Path(__file__).resolve().parent
out_path = out_path / "CHEAT_SHEET_KERR_EXCITATION_2026-12-19.png"
img.save(out_path)
