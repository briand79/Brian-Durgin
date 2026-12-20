import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
W = 1600
H = 2240

BG = (10, 16, 34)
PANEL = (18, 28, 56)
PANEL2 = (24, 38, 74)
GOLD = (232, 184, 75)
CYAN = (110, 220, 235)
WHITE = (240, 244, 250)
MUTED = (168, 182, 205)
GREEN = (120, 230, 160)
ROSE = (240, 150, 160)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def fmt(x, nd):
    return f"{x:,.{nd}f}"


def main():
    with open(os.path.join(HERE, "results.json")) as f:
        r = json.load(f)
    d = r["design_point"]
    sh = r["shadow"]
    sg = r["stack_geometry"]
    low = r["sigma_cases"]["low"]
    high = r["sigma_cases"]["high"]
    img = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(img)
    title = font("DejaVuSans-Bold.ttf", 62)
    sub = font("DejaVuSans.ttf", 30)
    head = font("DejaVuSans-Bold.ttf", 36)
    body = font("DejaVuSans.ttf", 31)
    bodyb = font("DejaVuSans-Bold.ttf", 31)
    small = font("DejaVuSans.ttf", 26)

    dr.rectangle([0, 0, W, 12], fill=GOLD)
    dr.text((70, 48), "EVENT HORIZON", font=title, fill=GOLD)
    dr.text((70, 128), "Shield Layers 2 and 3 — Sizing Study", font=font("DejaVuSans-Bold.ttf", 44), fill=WHITE)
    dr.text((70, 190), "Layered shadow shield  ·  20 December 2026  ·  Paper / simulation only", font=sub, fill=MUTED)
    dr.line([70, 248, W - 70, 248], fill=CYAN, width=3)

    y = 278
    dr.rounded_rectangle([60, y, W - 60, y + 244], radius=22, fill=PANEL, outline=CYAN, width=2)
    dr.text((90, y + 22), "THE STACK — CORE OUTWARD, CREW SIDE", font=head, fill=CYAN)
    rows = [
        "Layer 1  Tritium breeding blanket (PbLi shell, R 5.0 m, 0.8 m) — RULED",
        "Layer 2  Borated polyethylene, 3.00 m — hydrogen-rich moderation",
        "Layer 3  Lead, 0.40 m — dense gamma layer",
        "Disc: radius 15 m at 20 m standoff  ·  stack spans 20.0 to 23.4 m from core",
    ]
    yy = y + 78
    for row in rows:
        dr.text((90, yy), row, font=body, fill=WHITE)
        yy += 36
    y += 274

    dr.rounded_rectangle([60, y, W - 60, y + 336], radius=22, fill=PANEL2, outline=GOLD, width=2)
    dr.text((90, y + 22), "ATTENUATION vs REQUIREMENT (orders of magnitude)", font=head, fill=GOLD)
    lines = [
        ("Layer 2 neutrons", fmt(d["layer2"]["neutron_orders_design"], 2)),
        ("Layer 3 neutrons", fmt(d["layer3"]["neutron_orders_design"], 2)),
        ("TOTAL neutrons", fmt(d["total_neutron_orders_design"], 2)),
        ("Required — crew plane 81.03 m", "13.07   margin +" + fmt(d["margins_orders"]["crew_plane"], 2)),
        ("Required — 100 m reference", "12.89   margin +" + fmt(d["margins_orders"]["reference_100m"], 2)),
        ("Required — bridge 243.08 m", "12.12   margin +" + fmt(d["margins_orders"]["bridge"], 2)),
    ]
    yy = y + 80
    for label, val in lines:
        col = GREEN if label.startswith("TOTAL") else WHITE
        dr.text((90, yy), label, font=body, fill=col)
        dr.text((880, yy), val, font=bodyb, fill=col)
        yy += 37
    y += 366

    dr.rounded_rectangle([60, y, W - 60, y + 252], radius=22, fill=PANEL, outline=CYAN, width=2)
    dr.text((90, y + 22), "GAMMA AND SHADOW", font=head, fill=CYAN)
    rows = [
        "Layer 3 gamma: " + fmt(d["layer3"]["gamma_orders_design"], 2) + " orders at 2.2 MeV (target 6.00)",
        "Shadow at crew plane: " + fmt(sh["shadow_radius_at_crew_plane_m"], 2) + " m — covers 56.27 m hull corner",
        "Shadow at bridge: " + fmt(sh["shadow_radius_at_bridge_m"], 2) + " m",
        "Disc radius needed: " + fmt(sh["required_disc_radius_for_crew_plane_m"], 2) + " m — the 15 m disc clears it",
    ]
    yy = y + 80
    for row in rows:
        dr.text((90, yy), row, font=body, fill=WHITE)
        yy += 40
    y += 282

    dr.rounded_rectangle([60, y, W - 60, y + 336], radius=22, fill=PANEL2, outline=GOLD, width=2)
    dr.text((90, y + 22), "MASS — BESIDE THE RECORD, NOT IN IT", font=head, fill=GOLD)
    lines = [
        ("Layer 2  borated polyethylene", fmt(d["layer2"]["mass_t"], 1) + " t"),
        ("Layer 3  lead", fmt(d["layer3"]["mass_t"], 1) + " t"),
        ("Structure allowance (+10%)", fmt(d["structure_allowance_t"], 1) + " t"),
        ("Layers 2+3 system total", fmt(d["mass_system_t"], 1) + " t"),
        ("Ship record total — UNCHANGED", "151,696.0 t"),
        ("Beside-total if Brian folds it in", fmt(d["beside_total_system_t"], 1) + " t"),
    ]
    yy = y + 80
    for label, val in lines:
        col = GOLD if label.startswith("Layers 2+3") else WHITE
        dr.text((90, yy), label, font=body, fill=col)
        dr.text((1020, yy), val, font=bodyb, fill=col)
        yy += 37
    y += 366

    dr.rounded_rectangle([60, y, W - 60, y + 296], radius=22, fill=PANEL, outline=ROSE, width=2)
    dr.text((90, y + 22), "HONEST LIMITS", font=head, fill=ROSE)
    rows = [
        "Blanket neutron removal (72.45%) is NOT credited — the record",
        "requirements stand at full value as the design target.",
        "Cross-section band: low case " + fmt(low["total_orders"], 2) + " orders still passes;",
        "high case " + fmt(high["total_orders"], 2) + ". Exponential removal model only —",
        "no buildup, streaming or transport calculation claimed.",
    ]
    yy = y + 80
    for row in rows:
        dr.text((90, yy), row, font=body, fill=WHITE)
        yy += 36
    y += 326

    dr.text((70, y), "Tests for this package: 21 of 21 PASS  ·  Designs and rulings are Brian's;", font=small, fill=MUTED)
    dr.text((70, y + 36), "code by Muse under his orders. Negative-energy source: OPEN.", font=small, fill=MUTED)
    dr.rectangle([0, H - 12, W, H], fill=GOLD)
    out = os.path.join(HERE, "CHEAT_SHEET_SHIELD_LAYERS23_2026-12-20.png")
    img.save(out)
    sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main()
