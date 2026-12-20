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
    draw.text((60, 48), "SOL LATTICE  RESET SPLIT", font=font(72, True), fill=GOLD)
    draw.text((60, 140), "Law 2 Reset Split in the Lifecycle Harness", font=font(48, True), fill=WHITE)
    draw.text((60, 212), "Paper / simulation only  -  2026-12-19  -  Brian Durgin designs and rulings", font=font(32), fill=MUTED)
    y = 290
    y = panel(draw, y, 320, "OPERATOR RESET  clears transient state only", ["Session activity map  -  cleared", "Zero Barrier trip / calm state  -  cleared (advisory only)", "Nothing safety-critical moves on an operator reset"], CYAN)
    y = panel(draw, y, 370, "HELD ACROSS AN OPERATOR RESET", ["Sticky Law 0/1 faults  -  held, act stays blocked", "ALL_STOP latch  -  held", "Zeroize state  -  held, signers stay zeroized", "Ledger, receipts, nonces, withdrawals  -  held"], GOLD)
    y = panel(draw, y, 370, "STEWARD QUORUM RESET  7-of-11 only", ["Distinct steward ids 1..11  -  7 required, duplicates count once", "Clears sticky faults  -  releases ALL_STOP  -  re-provisions signers", "6-of-11, duplicate-inflated and invalid-id attempts all rejected", "Ledger and replay protection survive every reset type"], CYAN)
    y = panel(draw, y, 320, "MEASURED  this package only", ["Original harness suite, unchanged:  42 of 42 PASS", "New reset-split suite:  15 of 15 PASS", "Operator reset shown failing to clear a sticky fault;", "quorum reset shown clearing it - the act routes again"], GREEN)
    draw.text((60, y + 6), "Honest limit: simulation only. A zeroized hardware-born key cannot", font=font(32, True), fill=RED)
    draw.text((60, y + 58), "be un-zeroized - quorum reset authorizes re-provisioning, USER_SUPPLY.", font=font(32), fill=MUTED)
    image.save("CHEAT_SHEET_RESET_SPLIT_2026-12-19.png")


if __name__ == "__main__":
    main()
