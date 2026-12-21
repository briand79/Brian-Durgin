from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1500, 1060
img = Image.new("RGB", (W, H), (12, 14, 22))
d = ImageDraw.Draw(img)

def F(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size)

d.text((60, 45), "BOARD P&R RERUN — galactus255_board", font=F(46, True), fill=(240, 244, 255))
d.text((60, 105), "ULX3S LFE5U-85F CABGA381 speed 6  •  25 MHz  •  2026-12-19  •  paper/simulation only", font=F(27), fill=(160, 175, 205))
d.line((60, 155, W - 60, 155), fill=(70, 90, 140), width=3)

rows = [
    ("RUN A — system tools", "Yosys 0.33 + nextpnr-ecp5 0.6, router1", "fmax 48.29 MHz — PASS at 25", "LUT4 25,063 · FF 7,546 · IO 166 · BRAM 32"),
    ("RUN A2 — OSS CAD Suite", "Yosys 0.71 + nextpnr 0.11.1, router2", "fmax 45.95 MHz — PASS at 25", "LUT4 13,721 · FF 7,546 · IO 166 · BRAM 32"),
    ("RUN B — corrected LPF design", "sol_lattice_255_top + u9_bridge, ulx3s_v20.lpf", "fmax 156.13 MHz — PASS at 25", "0 unconstrained IO · IO 39 · bit packed, NOT flashed"),
]
y = 185
for title, tools, res, nums in rows:
    d.rounded_rectangle((60, y, W - 60, y + 165), radius=14, outline=(70, 90, 140), width=2, fill=(20, 24, 38))
    d.text((90, y + 18), title, font=F(32, True), fill=(140, 200, 255))
    d.text((90, y + 62), tools, font=F(26), fill=(180, 190, 215))
    d.text((90, y + 100), res, font=F(30, True), fill=(120, 235, 160))
    d.text((760, y + 100), nums, font=F(24), fill=(200, 208, 230))
    y += 185

notes = [
    "FF / BRAM / IO counts match the A101 record exactly on both stacks.",
    "LUT count differs by synth tool version (0.33 vs 0.71 vs A101's 0.52) — same RTL, md5-verified.",
    "Runs A/A2 are pin-UNCONSTRAINED (no LPF exists for galactus255_board port names):",
    "timing evidence only, NOT a board-ready bitstream — no .bit packed for them.",
    "Still open: a pin-constrained wrapper for galactus255_board (A140 wrapper sources lost).",
    "Fabrication, flashing, hardware keys, real nodes: next, not done. MB1364 gate stands.",
]
for i, t in enumerate(notes):
    d.text((60, y + 8 + i * 38), t, font=F(26), fill=(205, 212, 232))

out_dir = os.environ.get("BOARD_PNR_OUTPUT_DIR", os.path.dirname(os.path.abspath(__file__)))
os.makedirs(out_dir, exist_ok=True)
img.save(os.path.join(out_dir, "CHEAT_SHEET_BOARD_PNR_RERUN_2026-12-19.png"))
print("saved")
