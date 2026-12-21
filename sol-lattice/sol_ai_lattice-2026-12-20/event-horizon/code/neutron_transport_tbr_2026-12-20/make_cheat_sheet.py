import os

from PIL import Image, ImageDraw, ImageFont

W = 1600
H = 2140
BG = (10, 16, 34)
PANEL = (20, 30, 58)
GOLD = (232, 184, 75)
CYAN = (110, 220, 235)
WHITE = (238, 242, 248)
MUTED = (165, 178, 198)
GREEN = (120, 230, 150)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)


def font(size, bold=False):
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(path, size)


def text(x, y, s, size, color, bold=False, anchor=None):
    d.text((x, y), s, font=font(size, bold), fill=color, anchor=anchor)


def panel(y, h):
    d.rounded_rectangle([60, y, W - 60, y + h], radius=28, fill=PANEL, outline=(52, 72, 110), width=3)


text(W // 2, 70, "EVENT HORIZON", 44, GOLD, True, "ma")
text(W // 2, 135, "Neutron Transport — Tritium Breeding Ratio", 52, WHITE, True, "ma")
text(W // 2, 205, "Monte Carlo transport of the PbLi breeding blanket  ·  20 December 2026", 30, CYAN, False, "ma")
text(W // 2, 250, "Paper / simulation only — nothing fabricated, ordered or deployed", 26, MUTED, False, "ma")

panel(320, 330)
text(110, 350, "THE ANSWER", 30, GOLD, True)
text(W // 2, 400, "TBR = 1.30 ± 0.05", 92, GREEN, True, "ma")
text(W // 2, 510, "effective, at 90% lithium-6 enrichment, coverage 0.90 applied", 30, WHITE, False, "ma")
text(W // 2, 555, "Breakeven is 1.024 — the blanket CLEARS it", 34, CYAN, True, "ma")
text(W // 2, 605, "Transport result MOVES the old paper estimate of 1.07 up to 1.30", 28, MUTED, False, "ma")

panel(690, 300)
text(110, 720, "ENRICHMENT SWEEP  (effective TBR)", 30, GOLD, True)
rows = [("30% lithium-6", "1.00", "below breakeven 1.024 — does not clear"),
        ("60% lithium-6", "1.20", "clears breakeven"),
        ("90% lithium-6  (design)", "1.30", "clears breakeven")]
y = 785
for label, val, note in rows:
    text(130, y, label, 34, WHITE, label.endswith("(design)"))
    text(760, y, val, 40, CYAN, True)
    text(900, y, note, 27, MUTED)
    y += 68

panel(1030, 380)
text(110, 1060, "WHERE THE NEUTRONS GO  (per source neutron, design point)", 28, GOLD, True)
fates = [("Bred via lithium-6 (n, alpha)", "1.439"),
         ("Bred via lithium-7 (n, n' alpha)", "0.006"),
         ("Created by lead (n, 2n)", "+0.738"),
         ("Lost to parasitic absorption", "0.140"),
         ("Leaked out of the blanket", "0.160"),
         ("Local TBR before coverage", "1.445")]
y = 1125
for label, val in fates:
    text(130, y, label, 32, WHITE)
    text(W - 130, y, val, 36, CYAN, True, "ra")
    y += 40

panel(1450, 270)
text(110, 1480, "FUEL BALANCE AT THE NEW TBR", 30, GOLD, True)
text(130, 1545, "Bred 6.923 kg/day  ·  Burned 5.325 kg/day", 34, WHITE)
text(130, 1600, "Net surplus +1.457 kg/day after extraction and decay losses", 30, WHITE)
text(130, 1650, "Startup load of 479.2 kg doubles in about 329 days (0.90 yr)", 30, WHITE)

panel(1760, 280)
text(110, 1790, "HONEST LIMITS", 30, GOLD, True)
text(130, 1850, "Approximate cross sections in the style of ENDF/B-VIII, not the full library.", 27, MUTED)
text(130, 1905, "No first wall or structure in the shell; scattering treated as isotropic.", 27, MUTED)
text(130, 1960, "Uncertainty: ±0.004 statistical, ±0.045 systematic. Negative-energy source: OPEN.", 27, MUTED)

here = os.path.dirname(os.path.abspath(__file__))
img.save(os.path.join(here, "CHEAT_SHEET_NEUTRON_TRANSPORT_TBR_2026-12-20.png"))
