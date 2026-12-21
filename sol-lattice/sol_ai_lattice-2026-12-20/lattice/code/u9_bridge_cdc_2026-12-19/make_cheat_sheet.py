from PIL import Image, ImageDraw, ImageFont

WIDTH = 1600
HEIGHT = 1990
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
    draw.text((60, 48), "U9 BRIDGE  CDC", font=font(72, True), fill=GOLD)
    draw.text((60, 140), "Two-Flop Synchronizers on the Async Inputs", font=font(48, True), fill=WHITE)
    draw.text((60, 212), "Paper / simulation only  -  2026-12-19  -  Brian Durgin designs and rulings", font=font(32), fill=MUTED)
    y = 290
    y = panel(draw, y, 320, "RULING  industry standard, 2026-12-19", ["Shared single clock stays - no internal crossings", "Async FIFOs only for a genuine second clock domain", "Every internal use reads the synchronized signal"], CYAN)
    y = panel(draw, y, 370, "SYNCHRONIZED INPUTS  pin -> meta flop -> sync flop", ["adc_busy_a  and  adc_busy_b  (ADC busy, both banks)", "dac_busy_n  (DAC busy, active low)", "pwr_ok  (safe reset state: power not ok)", "Reset values are the safe state for every channel"], GOLD)
    y = panel(draw, y, 320, "TIMEOUTS  pin-side spec, sync latency carried", ["busy rise limit  =  CONVST_TO_BUSY_CLKS + 2", "busy wait limit  =  BUSY_TIMEOUT_CLKS + 2", "A converter inside its pin window is never faulted", "by synchronizer delay alone"], CYAN)
    y = panel(draw, y, 420, "MEASURED  Icarus Verilog 12.0, simulation", ["Original fixed-set testbench:  PASS tb_u9_bridge", "New CDC testbench:  PASS tb_u9_bridge_cdc", "Crossing takes exactly 2 clocks, both edges", "10 ns glitch between clock edges never propagates", "Sync outputs change only on a clock posedge", "Async-timed ADC conversion ch 5 delivers 16'hA005"], GREEN)
    draw.text((60, y + 6), "Honest limit: simulation only. A synchronizer bounds metastability", font=font(32, True), fill=RED)
    draw.text((60, y + 58), "risk by design; MTBF is not measurable in RTL simulation. No flash.", font=font(32), fill=MUTED)
    image.save("CHEAT_SHEET_U9_BRIDGE_CDC_2026-12-19.png")


if __name__ == "__main__":
    main()
