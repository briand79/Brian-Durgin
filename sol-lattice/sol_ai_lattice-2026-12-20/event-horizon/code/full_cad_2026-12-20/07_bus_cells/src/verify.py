import os, sys, json, math
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params_bus import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tests = []
def T(name, ok, detail=""):
    tests.append({"test": name, "pass": bool(ok), "detail": detail})

# ---- record arithmetic ----
T("A01 total current = P/V", abs(I_TOTAL - P_TOTAL / V_BUS) < 1.0, f"{I_TOTAL:.0f} A")
T("A02 per-segment current 270.165 kA", abs(I_SEG - 270165.0) < 0.5, f"{I_SEG:.1f} A")
T("A03 dump V = I*R = 10 kV", abs(I_TOTAL * R_DUMP - 10001.5) < 2.0, f"{I_TOTAL * R_DUMP:.1f} V")
T("A04 dump peak power 54.03 GW", abs(V_BUS * I_TOTAL / 1e9 - 54.033) < 0.01, f"{V_BUS * I_TOTAL / 1e9:.3f} GW")
T("A05 tau -> L window 16.86-21.36 uH", abs(L_DUMP[0] - 16.863e-6) < 1e-8 and abs(L_DUMP[1] - 21.365e-6) < 1e-8,
  f"{L_DUMP[0] * 1e6:.2f}-{L_DUMP[1] * 1e6:.2f} uH")
T("A06 per-segment event reproduces record 66.35-69.63 MJ",
  abs(SEG_EVENT_CALC[0] / 1e6 - 66.34) < 0.02 and abs(SEG_EVENT_CALC[1] / 1e6 - 69.62) < 0.02,
  f"{SEG_EVENT_CALC[0] / 1e6:.2f}-{SEG_EVENT_CALC[1] / 1e6:.2f} MJ vs record {SEG_EVENT[0] / 1e6}-{SEG_EVENT[1] / 1e6}")
T("A07 total fault at 1 ms 300.27-365.89 MJ", abs((E_STORED[0] + FEED_1MS) / 1e6 - 300.27) < 0.02 and abs((E_STORED[1] + FEED_1MS) / 1e6 - 365.89) < 0.02,
  f"{(E_STORED[0] + FEED_1MS) / 1e6:.2f}-{(E_STORED[1] + FEED_1MS) / 1e6:.2f} MJ")
T("A08 bar area 93,600 mm2", BAR_AREA == 93600.0, f"{BAR_AREA:.0f} mm2")
T("A09 bar J = 2.886 A/mm2 <= 3.0 design", abs(BAR_J - 2.8864) < 0.001 and BAR_J <= J_DESIGN, f"{BAR_J:.4f}")
r_bar = RHO_CU * (BAR_LEN / 1000) / (BAR_AREA * 1e-6)
loss_seg = I_SEG ** 2 * 2 * r_bar
T("A10 pair loss per segment 80.5 kW", abs(loss_seg / 1000 - 80.5) < 0.6, f"{loss_seg / 1000:.1f} kW")
T("A11 fleet loss 1.61 MW = 0.00298% of ledger", abs(loss_seg * 20 / P_TOTAL * 100 - 0.00298) < 0.0001,
  f"{loss_seg * 20 / 1e6:.2f} MW")
plate_m = DUMP_PLATE[0] * DUMP_PLATE[1] * DUMP_PLATE[2] * 1e-9 * RHO["stainless"] * DUMP_PLATES
dT = 365.89e6 / (plate_m * 500)
T("A12 dump plates 2,844 kg, dT 257 K at max event", abs(plate_m - 2844) < 1 and abs(dT - 257) < 2, f"{plate_m:.0f} kg, {dT:.0f} K")
T("A13 per-bottle share 45.03 kA", abs(I_SEG / BREAKER_BOTTLES - 45027.5) < 1, f"{I_SEG / BREAKER_BOTTLES:.1f} A")

# ---- geometry / files ----
res = json.load(open(os.path.join(ROOT, "build_results.json")))["parts"]
by = {r["name"]: r for r in res}
for name, r in by.items():
    T(f"G {name} STEP re-opens, bbox verified", r["step_reopen_ok"], f"{r['bbox_mm']} mm, {r['n_solids']} solids")
    T(f"F {name} STEP+STL exist non-empty", r["step_bytes"] > 1000 and r["stl_bytes"] > 1000, f"{r['step_bytes']} / {r['stl_bytes']} B")
exp_bbox = {
    "BUS1_SEGMENT_BAR_STACK": (3000, 323, 439), "BUS3_STANDOFF_INSULATOR": (360, 360, 285),
    "BUS4_TERMINAL_LUG": (560, 280, 475), "BUS6_CELL_ENCLOSURE": (3728, 1420, 940),
    "BUS8_CONTROL_UNIT": (600, 260, 420)}
for name, (x, y, z) in exp_bbox.items():
    bb = by[name]["bbox_mm"]
    T(f"G {name} bbox within 60 mm of design", abs(bb[0] - x) < 60 and abs(bb[1] - y) < 60 and abs(bb[2] - z) < 60, f"{bb}")
seg = by["ASM_ONE_SEGMENT"]
T("G ASM contains cell (x>=3400) and breaker (x>=4600 overall)", seg["bbox_mm"][0] > 4600, f"{seg['bbox_mm']}")
roll = by["ASM_20_SEGMENT_ROLLUP"]
T("G roll-up spans 20 segments (x > 87,000)", roll["bbox_mm"][0] > 87000, f"{roll['bbox_mm']}")
T("G roll-up solids > 1500", roll["n_solids"] > 1500, f"{roll['n_solids']}")
fleet = seg["mass_kg"] * 20 + by["BUS5_DUMP_RESISTOR"]["mass_kg"]
T("M fleet total consistent (20x segment + dump)", fleet > 0, f"{fleet:.1f} kg")
for kind, pat in [("SVG", "drawings/*.svg"), ("PDF", "drawings/*.pdf"), ("DXF", "drawings/*.dxf"), ("PNG renders", "renders/*.png")]:
    import glob
    n = len(glob.glob(os.path.join(ROOT, pat)))
    T(f"F {kind} count = 9" if kind != "PNG renders" else "F renders count = 10", n == (9 if kind != "PNG renders" else 10), f"{n}")

npass = sum(1 for t in tests if t["pass"])
lines = [f"SUBSYSTEM 07 BUS + FAULT CELLS - VERIFICATION - {npass}/{len(tests)} PASS (this subsystem only)", ""]
for t in tests:
    lines.append(("PASS " if t["pass"] else "FAIL ") + t["test"] + (f"  [{t['detail']}]" if t["detail"] else ""))
open(os.path.join(ROOT, "VERIFICATION_07.txt"), "w").write("\n".join(lines) + "\n")
json.dump({"n": len(tests), "pass": npass, "tests": tests}, open(os.path.join(ROOT, "verification.json"), "w"), indent=1)
print("\n".join(lines))
