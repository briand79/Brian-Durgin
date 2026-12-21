from PIL import Image, ImageDraw, ImageFont

WIDTH = 1600
HEIGHT = 2450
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
    draw.text((60, 48), "SOL LATTICE / PLANE", font=font(72, True), fill=GOLD)
    draw.text((60, 140), "Act Lifecycle Simulation Harness", font=font(52, True), fill=WHITE)
    draw.text((60, 212), "Paper / simulation only  •  2026-12-19  •  Brian Durgin designs and rulings", font=font(32), fill=MUTED)
    y = 290
    y = panel(draw, y, 370, "FULL COVERAGE  Acts 0–256", ["0 Sol — never routable, never enrolled", "1–15 Command VLAN 8   •   16–95 Monitoring VLAN 16", "96–165 Intervention VLAN 96   •   166–215 Restoration VLAN 168", "216–245 Protection VLAN 216   •   246–255 Science VLAN 246", "256 ZERO — loopback 127.0.0.1 only"], CYAN)
    y = panel(draw, y, 380, "LIFECYCLE  every envelope, in order", ["enrol → route check → TTL → replay → signature (sim interface)", "→ decrypt tag (sim interface) → Eight Laws gate → Cage/Verifier", "→ quorum 7-of-11 if critical → Zero Barrier advisory gate", "→ hash-chained ledger → receipt → withdrawal / all-stop / zeroize", "Invariants checked after every accept and every reject"], GOLD)
    y = panel(draw, y, 330, "ADDRESSING OF RECORD", ["WireGuard 10.99.0.0/16  •  hub 10.99.0.1  •  peers 10.99.1.<act>", "UDP 50255 envelopes  •  WireGuard UDP 51820  •  10.255 retired", "Seed 32 bytes = 256 bits  •  keys hardware-born, USER_SUPPLY", "ML-DSA-87 + AES-256-GCM are interfaces here — simulated, not real"], CYAN)
    y = panel(draw, y, 330, "ZERO BARRIER  delegated ruling 2026-12-19", ["Every sector alone never trips  •  sectors together trip", "3 calm ticks clear  •  u_t = 0  •  advisory only", "No trading, no utility or sector control while tripped", "Fedwire: US prefix region map only  •  no LPX"], GOLD)
    y = panel(draw, y, 380, "MEASURED  deterministic seed, this machine", ["42 tests pass  •  all 255 acts enrol and send  •  2,550 adversarial sweep", "255 envelopes: 2,084/s  •  2,550: 2,109/s  •  12,750: 1,929/s", "Ledger verify 12,750 entries: 0.28 s  •  100,000 barrier ticks: 0.39 s", "Rejected: replay, bad signature, law violation, quorum short,", "TTL expired, Sol routing, tampered ciphertext, unknown command"], GREEN)
    draw.text((60, y + 6), "Honest limit: simulation only. No real keys, nodes, flash, deployment or certification.", font=font(32, True), fill=RED)
    draw.text((60, y + 58), "Fabrication, hardware-born keys and real nodes are the next stage.", font=font(32), fill=MUTED)
    image.save("../cheat-sheets/CHEAT_SHEET_SOL_LATTICE_ACT_LIFECYCLE_2026-12-19.png")


if __name__ == "__main__":
    main()
