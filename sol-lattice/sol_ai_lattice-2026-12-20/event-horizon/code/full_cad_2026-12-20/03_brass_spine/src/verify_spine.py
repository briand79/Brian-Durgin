import os, sys, json, math
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from spine_params import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tests = []
def T(name, ok, detail=""):
    tests.append({"test": name, "pass": bool(ok), "detail": detail})

data = json.load(open(os.path.join(ROOT, "build_results.json")))
for p in data["parts"]:
    n = p["name"]
    sp = os.path.join(ROOT, "step", n + ".step"); tp = os.path.join(ROOT, "stl", n + ".stl")
    T(f"{n} STEP exists non-empty", os.path.exists(sp) and os.path.getsize(sp) > 0)
    T(f"{n} STL exists non-empty", os.path.exists(tp) and os.path.getsize(tp) > 0)
    bb = cq.importers.importStep(sp).val().BoundingBox()
    d = max(abs(bb.xlen - p["bbox_mm"][0]), abs(bb.ylen - p["bbox_mm"][1]), abs(bb.zlen - p["bbox_mm"][2]))
    T(f"{n} STEP re-opens, bbox within 10 mm", d <= 10.0, f"max delta {d:.2f} mm")
    T(f"{n} volume > 0", p["volume_m3"] > 0, f"{p['volume_m3']:.5f} m3")

# record checks (2026-12-17 node/weld package)
T("bay pitch = circumference/32 = 2936 record", abs(BAY_PITCH - 2936.36) < 0.1, f"{BAY_PITCH:.2f} mm")
T("nodes = 32 x 8 = 256 of record", BAYS * NODES_PER_STATION == 256)
area_long = math.pi / 4 * (LONG_OD**2 - LONG_ID**2)
T("longeron area = 19730 mm2 of record (within 0.05%)", abs(area_long - A_LONG_RECORD) < 10, f"{area_long:.0f} mm2")
long_stress = P_LONG / area_long * 1.0  # N/mm2 = MPa
T("longeron splice stress 98 MPa of record", abs(long_stress - 97.9) < 1.0, f"{long_stress:.1f} MPa")
T("longeron splice margin 1.43x of record", abs(HAZ_ALLOW / long_stress - 1.43) < 0.02, f"{HAZ_ALLOW/long_stress:.2f}x")
throat_area = math.pi * DIAG_OD * (WELD_FILLET / math.sqrt(2))
T("diagonal weld throat 4798 mm2 of record", abs(throat_area - WELD_THROAT_AREA) < 2, f"{throat_area:.0f} mm2")
weld_stress = P_DIAG / throat_area
T("diagonal weld stress 101 MPa of record", abs(weld_stress - 100.7) < 1.0, f"{weld_stress:.1f} MPa")
T("diagonal weld margin 1.39x of record", abs(HAZ_ALLOW / weld_stress - 1.39) < 0.02, f"{HAZ_ALLOW/weld_stress:.2f}x")
diag_area = math.pi / 4 * (DIAG_OD**2 - DIAG_ID**2)
T("diagonal tube stress < HAZ allowable", P_DIAG / diag_area < HAZ_ALLOW, f"{P_DIAG/diag_area:.1f} MPa")
T("envelope: octagon + tube radius = 1000 half-thickness of record",
  abs(OCT_R + LONG_OD / 2 - ENVELOPE_HALF) < 0.01, f"{OCT_R + LONG_OD/2:.0f} mm")
T("roll-up total stated vs 162.1 t record", "delta_t" in data, f"total {data['total_t']} t, delta {data['delta_t']} t")
T("full spine solid count >= 1000", data.get("full_spine_solid_count", 0) >= 1000,
  f"{data.get('full_spine_solid_count')} solids")
for f in ["DRAWING_S1_LONGERON", "DRAWING_S2_DIAGONAL_STRUT", "DRAWING_S3_NODE_JOINT",
          "DRAWING_S5_SPLICE", "DRAWING_S6_WELD_DETAILS", "DRAWING_S78_END_FITTINGS",
          "DRAWING_GA_FULL_SPINE", "DRAWING_ONE_BAY"]:
    T(f"drawing {f} SVG+PDF", os.path.exists(os.path.join(ROOT, "drawings", f + ".svg")) and
      os.path.exists(os.path.join(ROOT, "drawings", f + ".pdf")))
for f in ["DRAWING_GA_FULL_SPINE", "DRAWING_S1_LONGERON"]:
    T(f"drawing {f} DXF", os.path.exists(os.path.join(ROOT, "drawings", f + ".dxf")))
nr = len([f for f in os.listdir(os.path.join(ROOT, "renders")) if f.endswith(".png")])
T("renders >= 10 PNG", nr >= 10, f"{nr} renders")

passed = sum(1 for t in tests if t["pass"])
json.dump({"passed": passed, "total": len(tests), "tests": tests},
          open(os.path.join(ROOT, "verification.json"), "w"), indent=1)
with open(os.path.join(ROOT, "VERIFICATION_03_BRASS_SPINE.txt"), "w") as f:
    f.write(f"EVENT HORIZON FULL CAD 2026-12-20 - SUBSYSTEM 03 BRASS SPINE - VERIFICATION {passed}/{len(tests)} PASS\n\n")
    for t in tests:
        f.write(("PASS " if t["pass"] else "FAIL ") + t["test"] + ((" | " + t["detail"]) if t["detail"] else "") + "\n")
print(f"{passed}/{len(tests)} PASS")
for t in tests:
    if not t["pass"]:
        print("FAIL:", t)
