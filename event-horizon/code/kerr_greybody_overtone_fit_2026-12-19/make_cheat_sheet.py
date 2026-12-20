import numpy as np
from PIL import Image, ImageDraw, ImageFont

from kerr_greybody_overtone import (
    SPINS,
    fit_table,
    greybody_mode,
    superradiant_peak,
)

BG = (8, 18, 38)
PANEL = (14, 30, 58)
GRID = (52, 78, 116)
TEXT = (238, 244, 255)
MUTED = (174, 196, 226)
GOLD = (245, 197, 66)
CYAN = (64, 205, 255)
ORANGE = (255, 145, 64)
PINK = (255, 92, 168)
GREEN = (92, 230, 160)
RED = (255, 96, 96)
COLORS = (GOLD, CYAN, ORANGE, PINK)
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(FONT_DIR + name, size)


def draw_panel(draw, box, title, s, l, y_min, omegas, curves):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=18, fill=PANEL, outline=GRID, width=2)
    draw.text((x0 + 24, y0 + 16), title, font=font(30, True), fill=TEXT)
    px0, py0, px1, py1 = x0 + 78, y0 + 78, x1 - 28, y1 - 58
    w_min, w_max = 0.0, 1.05
    y_max = 1.05

    def map_x(w):
        return px0 + (w - w_min) / (w_max - w_min) * (px1 - px0)

    def map_y(g):
        return py1 - (g - y_min) / (y_max - y_min) * (py1 - py0)

    for g in np.linspace(y_min, 1.0, 6):
        yy = map_y(g)
        draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1)
        draw.text((x0 + 12, yy - 13), f"{g:.2f}", font=font(20), fill=MUTED)
    for w in (0.0, 0.25, 0.5, 0.75, 1.0):
        xx = map_x(w)
        draw.line([(xx, py0), (xx, py1)], fill=GRID, width=1)
        draw.text((xx - 18, py1 + 10), f"{w:.2f}", font=font(20), fill=MUTED)
    draw.line([(px0, map_y(0.0)), (px1, map_y(0.0))], fill=RED, width=2)
    draw.text((px1 - 150, py1 + 32), "omega M", font=font(20), fill=MUTED)
    draw.text((x0 + 16, y0 + 48), "Gamma", font=font(20), fill=MUTED)
    for spin, gamma, color in curves:
        points = []
        for w, g in zip(omegas, gamma):
            gg = min(max(g, y_min), y_max)
            points.append((map_x(w), map_y(gg)))
        draw.line(points, fill=color, width=4)
    lx, ly = px0 + 18, py0 + 14
    for spin, color in zip(SPINS, COLORS):
        draw.line([(lx, ly + 11), (lx + 42, ly + 11)], fill=color, width=5)
        draw.text((lx + 54, ly), f"a/M = {spin:.2f}", font=font(22), fill=TEXT)
        ly += 34
    red_y = map_y(0.0) - 34 if y_min > -0.1 else map_y(0.0) + 10
    draw.text((px0 + 18, red_y), "Gamma below 0: superradiant amplification",
              font=font(20), fill=RED)


def main():
    image = Image.new("RGB", (1600, 1420), BG)
    draw = ImageDraw.Draw(image)
    draw.text((48, 34), "KERR GREYBODY + OVERTONE RINGDOWN FIT",
              font=font(44, True), fill=GOLD)
    draw.text((48, 92),
              "Event Horizon advanced layer 2026-12-19 | Brian Durgin | paper / simulation only",
              font=font(25), fill=MUTED)
    omegas = np.linspace(0.02, 1.05, 104)
    em_curves = []
    grav_curves = []
    for spin in SPINS:
        em_curves.append((spin, greybody_mode(-1, 1, spin, omegas)["gamma"]))
        grav_curves.append((spin, greybody_mode(-2, 2, spin, omegas)["gamma"]))
    em_curves = [(spin, gamma, color)
                 for (spin, gamma), color in zip(em_curves, COLORS)]
    grav_curves = [(spin, gamma, color)
                   for (spin, gamma), color in zip(grav_curves, COLORS)]
    draw_panel(draw, (40, 140, 785, 690),
               "Electromagnetic l = m = 1", -1, 1, -0.06, omegas, em_curves)
    draw_panel(draw, (815, 140, 1560, 690),
               "Gravitational l = m = 2", -2, 2, -0.65, omegas, grav_curves)
    draw.rounded_rectangle((40, 720, 785, 1160), radius=18, fill=PANEL,
                           outline=GRID, width=2)
    draw.text((64, 740), "Superradiant peaks", font=font(32, True), fill=TEXT)
    draw.text((64, 788), "Gamma negative only for omega < m Omega_H; zero at edge",
              font=font(22), fill=MUTED)
    yy = 842
    for label, s, l in (("EM l=m=1", -1, 1), ("Grav l=m=2", -2, 2)):
        for spin in SPINS[1:]:
            peak = superradiant_peak(s, l, spin)
            line = (f"{label} a/M {spin:.2f}: Gamma_min {peak['gamma']:.4f} "
                    f"at {peak['omega']:.3f} (edge {peak['band_edge']:.3f})")
            draw.text((64, yy), line, font=font(21), fill=TEXT)
            yy += 42
        yy += 10
    draw.text((64, yy + 6),
              "a = 0 matches Schwarzschild Regge-Wheeler to about 1e-6",
              font=font(23), fill=GREEN)
    draw.rounded_rectangle((815, 720, 1560, 1160), radius=18, fill=PANEL,
                           outline=GRID, width=2)
    draw.text((839, 740), "Overtone ringdown fit", font=font(32, True), fill=TEXT)
    draw.text((839, 788), "FDTD scalar l=1, fixed QNM frequencies, fit to t = 90 M",
              font=font(22), fill=MUTED)
    rows = fit_table()
    yy = 842
    draw.text((839, yy), "start     n=0 only     n=0+1     n=0+1+2+tail",
              font=font(24, True), fill=GOLD)
    yy += 44
    for start in (30.0, 35.0, 40.0):
        picked = [row for row in rows if row["start"] == start]
        vals = [picked[0]["relative_rms"], picked[1]["relative_rms"],
                picked[3]["relative_rms"]]
        line = f"t0={start:.0f}     {vals[0]:.4f}      {vals[1]:.5f}      {vals[2]:.6f}"
        draw.text((839, yy), line, font=font(26), fill=TEXT)
        yy += 46
    draw.text((839, yy + 8), "Relative RMS residual; overtones cut early-time error",
              font=font(23), fill=MUTED)
    draw.text((839, yy + 46), "by about 100x or more in these windows.",
              font=font(23), fill=MUTED)
    draw.text((839, yy + 96),
              "Amplitudes at t=30 M: |C0| 0.317, |C1| 0.32-0.34, |C2| 0.23-0.28",
              font=font(22), fill=GREEN)
    draw.rounded_rectangle((40, 1190, 1560, 1378), radius=18, fill=PANEL,
                           outline=GOLD, width=2)
    draw.text((64, 1212), "Honest status", font=font(30, True), fill=GOLD)
    draw.text((64, 1258),
              "Standard Teukolsky / Leaver physics beside WB-001. Superradiance extracts rotation;",
              font=font(24), fill=TEXT)
    draw.text((64, 1298),
              "it is NOT a negative-energy source. Negative-energy source remains open.",
              font=font(24), fill=TEXT)
    draw.text((64, 1338),
              "Paper / simulation only. No manufacture, flash, deployment, video, or post.",
              font=font(24), fill=MUTED)
    image.save("CHEAT_SHEET_KERR_GREYBODY_OVERTONE_FIT_2026-12-19.png")


if __name__ == "__main__":
    main()
