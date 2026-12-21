from PIL import Image, ImageDraw, ImageFont
import os

W, H = 1500, 1060
img = Image.new("RGB", (W, H), (12, 14, 22))
d = ImageDraw.Draw(img)

def F(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size)

d.text((60, 45), "GALACTUS BOARD — PIN-CONSTRAINED P&R", font=F(44, True), fill=(240, 244, 255))
d.text((60, 105), "galactus255_board  •  ULX3S LFE5U-85F CABGA381 speed 6  •  25 MHz  •  2026-12-20  •  paper only", font=F(25), fill=(160, 175, 205))
d.line((60, 155, W - 60, 155), fill=(70, 90, 140), width=3)

rows = [
    ("ATTEMPT 0 — Run B LPF as-is", "ulx3s_v20.lpf (sol_lattice port names) on galactus255_board", "FAIL — exit 255: clk_25mhz not in design, IO unconstrained", "proves the Run B LPF cannot apply as-is"),
    ("PIN-CONSTRAINED RUN — PASS", "Yosys 0.33 + nextpnr-ecp5 0.6, new galactus255_board_ulx3s.lpf", "routed fmax 43.27 MHz — PASS at 25.00 MHz", "LUT4 25,063 · FF 7,546 · BRAM 32 · IO 166/166 pinned"),
    ("BITSTREAM — paper artifact", "ecppack 1.4-2build4 --compress", "galactus255_board.bit  727,707 B", "SHA-256 d072f6af…c436  •  NOT flashed"),
]
y = 185
for title, tools, res, nums in rows:
    d.rounded_rectangle((60, y, W - 60, y + 165), radius=14, outline=(70, 90, 140), width=2, fill=(20, 24, 38))
    d.text((90, y + 18), title, font=F(31, True), fill=(140, 200, 255))
    d.text((90, y + 62), tools, font=F(25), fill=(180, 190, 215))
    col = (120, 235, 160) if "PASS" in res else (235, 170, 120) if "FAIL" in res else (200, 208, 230)
    d.text((90, y + 100), res, font=F(27, True), fill=col)
    d.text((90, y + 132), nums, font=F(23), fill=(200, 208, 230))
    y += 185

notes = [
    "All 166 ports LOCATE-constrained — no --lpf-allow-unconstrained. RTL byte-identical to runA (md5-checked).",
    "39 Run B sites reused by function (clk→G2, glitch→C8/B8/A8, mesh_ok→C6, alert_irq→H17, TDM DAC bus→tdm sites);",
    "the rest take real ULX3S v20 CABGA381 sites (SDRAM/GPDI/GPIO…), each verified in the Trellis iodb (205 sites).",
    "Official-LPF site U3 is not a CABGA381 IO site — nextpnr rejected it; excluded, never invented a pin.",
    "Comparison: Run B (different, smaller design, 39 IO) routed 156.13 MHz; unconstrained Run A routed 48.29 MHz.",
    "Pin constraining costs a little headroom: 43.27 vs 48.29 MHz — both PASS 25 MHz. 50 MHz not tested, not claimed.",
    "Fabrication, flashing, hardware keys, real nodes: next, not done.",
]
for i, t in enumerate(notes):
    d.text((60, y + 8 + i * 38), t, font=F(24), fill=(205, 212, 232))

out_dir = os.environ.get("GALACTUS_PNR_OUTPUT_DIR", os.path.dirname(os.path.abspath(__file__)))
os.makedirs(out_dir, exist_ok=True)
img.save(os.path.join(out_dir, "CHEAT_SHEET_GALACTUS_BOARD_PINCONSTRAINED_PNR_2026-12-20.png"))
print("saved")
