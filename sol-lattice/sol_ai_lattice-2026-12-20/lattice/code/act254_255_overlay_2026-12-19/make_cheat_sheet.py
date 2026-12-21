from PIL import Image, ImageDraw, ImageFont

WIDTH = 1600
HEIGHT = 1960
BG = (8, 18, 38)
PANEL = (16, 34, 64)
GOLD = (245, 197, 66)
CYAN = (94, 234, 212)
WHITE = (245, 248, 255)
MUTED = (178, 195, 220)
RED = (248, 113, 113)
GREEN = (74, 222, 128)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, size)


def panel(draw, y, height, title, lines, accent):
    draw.rounded_rectangle((60, y, WIDTH - 60, y + height), radius=28, fill=PANEL, outline=accent, width=3)
    draw.text((100, y + 28), title, font=font(44, True), fill=accent)
    cursor = y + 96
    for line in lines:
        draw.text((100, cursor), line, font=font(35), fill=WHITE)
        cursor += 52
    return y + height + 36


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw.text((60, 48), "ACT 254 / 255  OVERLAY", font=font(72, True), fill=GOLD)
    draw.text((60, 140), "/32 Host Overlays on the Band Subnets", font=font(48, True), fill=WHITE)
    draw.text((60, 212), "Paper / simulation only  -  2026-12-19  -  Brian Durgin designs and rulings", font=font(32), fill=MUTED)
    y = 290
    y = panel(draw, y, 320, "GATEWAYS  A153 addressing unchanged", ["Science gateway  10.246.0.1  (not .254)", "Other five bands keep gateway .254", "Science Act 254 owns 10.246.0.254 as a host"], CYAN)
    y = panel(draw, y, 320, "THE OVERLAY  Science subnet 10.246.0.0/24, VLAN 246", ["Act 254  ->  10.246.0.254/32  via 10.246.0.1", "Act 255  ->  10.246.0.255/32  via 10.246.0.1", "No overlay route exists for any other act"], GOLD)
    y = panel(draw, y, 370, "FAIL CLOSED", ["Overlay /32 exists only while the act is enrolled", "Unenrolled 254 / 255: denied - never falls back", "to the plain /24 subnet route", "Outside the six subnets: denied, no default route"], CYAN)
    y = panel(draw, y, 370, "MEASURED  this package only", ["Overlay suite:  18 of 18 PASS", "Sol 0 never routable  -  ZERO 256 loopback only", "Subnet table and all 255 host addresses checked", "against networking_complete - exact match"], GREEN)
    draw.text((60, y + 6), "Honest limit: addressing simulation only. No live network changed;", font=font(32, True), fill=RED)
    draw.text((60, y + 58), "MAC addresses and WireGuard keys remain USER_SUPPLY.", font=font(32), fill=MUTED)
    image.save("CHEAT_SHEET_ACT254_255_OVERLAY_2026-12-19.png")


if __name__ == "__main__":
    main()
