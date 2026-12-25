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
    ("THE LOST ADDENDUM — FOUND IN DRIVE TRASH", [
        ("Gemini-era original recovered 2026-12-19 (3,874 B, byte-identical copy in package)", "bold"),
        ("Live Drive holds only the pickup package — original was trashed 12:17 CST", "body"),
        ("This addendum is a REBUILD reconciled to the record — not the lost original", "body"),
        ("Paper/simulation only · nothing fabricated or ordered", "body"),
    ]),
    ("RECONCILIATION — PREMISE SUPERSEDED SAME DAY", [
        ("Original treated whole 54.033 GW ledger as fusion — ruling 1 replaced it", "body"),
        ("34.7 GW = fusion + 19.334 crystals · all fuel figures rescale x 0.64220", "bold"),
        ("Original T burn 8.29 -> RECORD 5.325 kg/day · neutron 43.28 -> 27.799 GW", "body"),
        ("Original eta = 0.50 column: MOOT — 34.7 GW is fusion, not electrical", "body"),
    ]),
    ("FUEL BURN AT THE RECORD (34.7 GW FUSION)", [
        ("Reactions 1.2306e22 /s · neutron 27.799 GW · alpha 6.901 GW", "body"),
        ("Deuterium 3.556 kg/day · tritium 5.325 kg/day · He-4 ash 7.067 kg/day", "bold"),
        ("Neutron flux at 23 m bubble surface: 1.851e18 n/m2/s", "body"),
        ("Wall loading: 553.1 MW/m2 @ 2 m · 88.5 @ 5 m · 4.18 @ 23 m", "body"),
        ("Radius for 1.0 MW/m2: 47.04 m (94.07 m dia.) — original said 58.69 m", "body"),
    ]),
    ("BREEDING BALANCE — BLANKET ADOPTED (SHIP)", [
        ("TBR = 1.07 ESTIMATE, not proven · breakeven 1.024 · band 0.68 - 1.34", "warn"),
        ("Bred 5.679 vs burn 5.325 - extraction 0.057 - decay 0.072 = NET +0.225 kg/day", "bold"),
        ("Startup inventory carried once: 479.2 kg · doubling time 5.8 years", "body"),
        ("Deuterium is NOT bred — carried at 1,297.9 kg/yr", "body"),
    ]),
    ("TRITIUM DECAY ON STORED INVENTORY", [
        ("Half-life 12.32 yr -> 5.47% of held inventory decays per year", "body"),
        ("On 479.2 kg: 26.2 kg/yr = 0.072 kg/day (already charged above)", "body"),
        ("Decay heat ~325 W/kg -> startup load radiates ~155.8 kW in storage", "bold"),
        ("Unburned: 479.2 kg -> 453.0 (1 yr) -> 361.7 (5 yr) -> 273.0 (10 yr)", "body"),
    ]),
    ("BUS CHECK + HONEST STATUS", [
        ("Gemini 002H bus_current_ka 1000x bug: NEVER CALLED, no filed figure used it", "bold"),
        ("Corrected kA = GW x 10^3 / kV · at 10 kV: 5,403.3 total · 96.67 per crystal", "body"),
        ("Tests 22/22 PASS (this package) · TBR estimated, not proven", "body"),
        ("Negative-energy source OPEN (HOLD_SOURCE_OPEN) · manufacturing CLOSED", "warn"),
    ]),
]

LINE_H = 46
H = 245 + sum(78 + LINE_H * len(lines) + 22 + 28 for _, lines in PANELS) + 20

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.rectangle([0, 0, W, 210], fill=(14, 22, 44))
d.line([0, 210, W, 210], fill=PANEL_EDGE, width=5)
d.text((60, 38), "EVENT HORIZON — DT FUEL ADDENDUM", font=TITLE, fill=TEXT)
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

img.save("CHEAT_SHEET_DT_FUEL_ADDENDUM_2026-12-19.png")
