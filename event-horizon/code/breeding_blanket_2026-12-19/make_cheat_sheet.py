from PIL import Image, ImageDraw, ImageFont

W = 1800
BG = (10, 16, 32)
PANEL = (18, 28, 52)
PANEL_EDGE = (212, 175, 55)
TEXT = (240, 244, 255)
MUTED = (170, 185, 215)
ACCENT = (120, 220, 255)
WARN = (255, 190, 90)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


TITLE = font("DejaVuSans-Bold.ttf", 62)
SUB = font("DejaVuSans.ttf", 34)
HEAD = font("DejaVuSans-Bold.ttf", 42)
BODY = font("DejaVuSans.ttf", 33)
BODYB = font("DejaVuSans-Bold.ttf", 33)
SMALL = font("DejaVuSans.ttf", 29)

PANELS = [
    ("THE RULING (Brian, 2026-12-19 20:09 CST)", [
        ("Ship ADOPTS a tritium breeding blanket — carry-as-stores reversed", "bold"),
        ("002 bench blanket stays illustrative/out of the bench record", "body"),
        ("Paper/simulation only · nothing fabricated or ordered", "body"),
    ]),
    ("DESIGN POINT — PbLi SHELL AROUND THE CORE", [
        ("Inner radius 5.0 m · thickness 0.8 m · outer 5.8 m · 293.68 m3", "body"),
        ("PbLi 2,790.0 t + 15% structure 418.5 t = system 3,208.5 t", "bold"),
        ("Lithium inventory 16.74 t · 90% Li-6 enrichment = 15,066 kg Li-6", "body"),
        ("Prior illustrative shell (5 m, 0.5 m) reproduced exactly: 1,646.5 t", "small"),
    ]),
    ("TBR — ESTIMATE ONLY, NOT PROVEN", [
        ("Paper model: TBR = coverage x [ f7 + (1 + Pb mult) x p6 ]", "body"),
        ("Design point: local 1.185 · EFFECTIVE TBR = 1.07 (estimate)", "bold"),
        ("Plausible band 0.68 - 1.34 CROSSES 1.0 — margin is thin", "warn"),
        ("Drivers: capture prob. p6, coverage 0.90, Pb mult 0.30, f7 0.08", "body"),
        ("Enrichment: 30% Li-6 -> 0.90 · 60% -> 1.01 · 90% -> 1.07", "body"),
    ]),
    ("FUEL BALANCE AT DESIGN POINT", [
        ("Bred 5.679 kg/day vs burn 5.325 kg/day (neutron power 27.799 GW)", "body"),
        ("Less extraction loss 0.057 + decay 0.072 -> NET +0.225 kg/day", "bold"),
        ("Breakeven TBR = 1.024 · at TBR 1.00 inventory still declines", "warn"),
        ("Deuterium is NOT bred — still carried, 1,297.9 kg/yr", "body"),
    ]),
    ("STARTUP INVENTORY + DOUBLING", [
        ("Carried to first ignition: 479.2 kg (90 days of burn, assumption)", "bold"),
        ("vs carry-as-stores: 1,943.6 kg for EVERY year of full power", "body"),
        ("Doubling time at design surplus: 2,125 days = 5.8 years", "body"),
        ("Li-6 endurance upper bound: 3.9 years at 10.56 kg/day burnup", "body"),
    ]),
    ("ONE NEUTRON BUDGET — NO DOUBLE COUNTING", [
        ("Per source neutron: 0.10 gap-stream · 0.9945 bred via Li-6", "body"),
        ("0.072 bred via Li-7 · 0.1755 escapes slowed · balance closes", "body"),
        ("Shield still needs 12.89 orders at 100 m — NO blanket credit", "bold"),
        ("Blanket count credit would be 0.56 orders: unclaimed margin", "body"),
    ]),
    ("SHIP MASS + HONEST STATUS", [
        ("Ship record total 151,696 t UNCHANGED by this study", "bold"),
        ("Beside-total if blanket folded in later: 154,904.5 t (+2.12%)", "body"),
        ("Tests 23/23 PASS (this package) · TBR estimated, not proven", "body"),
        ("Negative-energy source OPEN (HOLD_SOURCE_OPEN)", "warn"),
    ]),
]

LINE_H = 46
H = 245 + sum(78 + LINE_H * len(lines) + 22 + 28 for _, lines in PANELS) + 20

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.rectangle([0, 0, W, 210], fill=(14, 22, 44))
d.line([0, 210, W, 210], fill=PANEL_EDGE, width=5)
d.text((60, 38), "EVENT HORIZON — BREEDING BLANKET", font=TITLE, fill=TEXT)
d.text((60, 122), "Brian Durgin · 2026-12-19 · paper only · negative-energy source OPEN",
       font=SUB, fill=ACCENT)

y = 245
for title, lines in PANELS:
    height = 78 + LINE_H * len(lines) + 22
    d.rounded_rectangle([45, y, W - 45, y + height], radius=22,
                        fill=PANEL, outline=PANEL_EDGE, width=3)
    d.text((80, y + 20), title, font=HEAD, fill=PANEL_EDGE)
    ly = y + 86
    for text, kind in lines:
        f, c = {"body": (BODY, TEXT), "bold": (BODYB, TEXT),
                "warn": (BODYB, WARN), "small": (SMALL, MUTED)}[kind]
        d.text((80, ly), text, font=f, fill=c)
        ly += LINE_H
    y += height + 28

img.save("CHEAT_SHEET_BREEDING_BLANKET_2026-12-19.png")
print("saved", img.size)
