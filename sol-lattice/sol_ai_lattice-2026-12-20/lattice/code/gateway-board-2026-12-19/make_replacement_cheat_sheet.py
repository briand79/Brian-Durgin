from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "GATEWAY_BOARD_REPLACEMENT.png"


def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    linux_name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for path in (Path("C:/Windows/Fonts") / name, Path("/usr/share/fonts/truetype/dejavu") / linux_name):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    raise FileNotFoundError("Install Arial or DejaVu Sans to generate the replacement image")


def main():
    image = Image.new("RGB", (1600, 2000), "#0d1120")
    draw = ImageDraw.Draw(image)
    title = font(58, True)
    heading = font(36, True)
    body = font(30)
    small = font(26)
    draw.rounded_rectangle((40, 40, 1560, 275), 25, fill="#182038", outline="#e8b84b", width=4)
    draw.text((80, 70), "SOL LATTICE GATEWAY", font=title, fill="#e8b84b")
    draw.text((80, 148), "Replacement reference sheet", font=heading, fill="#f0f3fa")
    draw.text((80, 210), "New summary from surviving package documents; not the historical PNG.", font=small, fill="#a8b3cc")

    sections = (
        ("BOARD SET OF RECORD", (
            "ULX3S LFE5U-85F + NUCLEO-H753ZI + SE050 + Nitrokey.",
            "WireGuard hub-spoke uses UDP 51820; endpoints and keys: USER_SUPPLY.",
            "The Galactus adapter and custom gateway cabinet are separate designs.",
        )),
        ("POWER AND SIGNAL SAFETY", (
            "3.3 V GPIO logic only. Never connect 5 V to GPIO.",
            "ULX3S configuration of record: 25 MHz; 50 MHz failed post-route.",
            "Estimated dev-board set: 6.56 W. No hardware measurements.",
            "Verify actual headers, solder bridges and board revisions before wiring.",
        )),
        ("CONNECTIONS AND OPEN WORK", (
            "SE050 I2C1: PB8/PB9; design also assigns an enable signal.",
            "NUCLEO Ethernet pins are reserved; token SPI is on SPI3.",
            "Pin assignments are design choices, not verified wiring.",
            "Ethernet and USB host implementations and physical tests remain open.",
            "Interconnect KiCad ERC/DRC have not been run.",
        )),
        ("STATUS AND SOURCE", (
            "Paper and simulation only; nothing ordered, built, flashed or deployed.",
            "No physical key or hardware verification is claimed.",
            "Review 01_AUDIT_HAVE_VS_MISSING.md, 02_PINOUT_AND_CONNECTORS.md,",
            "04_POWER_THERMAL.md and 09_BRINGUP_CHECKLIST.md for details.",
            "The original image remains missing; its historical checksum is preserved.",
        )),
    )
    y = 320
    for index, (name, lines) in enumerate(sections):
        height = 100 + 50 * len(lines)
        color = "#182038" if index % 2 == 0 else "#1e2947"
        draw.rounded_rectangle((40, y, 1560, y + height), 22, fill=color)
        draw.text((80, y + 22), name, font=heading, fill="#5ed1c4")
        for line_index, line in enumerate(lines):
            draw.text((80, y + 80 + line_index * 50), line, font=body, fill="#f0f3fa")
        y += height + 28
    image.save(OUTPUT)


if __name__ == "__main__":
    main()
