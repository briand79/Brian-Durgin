import os, sys, json
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
from geometry_bounds import geometry_dimensions

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tests = []
def T(name, ok, detail=""):
    tests.append({"test": name, "pass": bool(ok), "detail": detail})

data = json.load(open(os.path.join(ROOT, "build_results.json")))
for p in data["parts"]:
    n = p["name"]
    sp = os.path.join(ROOT, "step", n + ".step"); tp = os.path.join(ROOT, "stl", n + ".stl")
    T(f"{n} STEP exists", os.path.getsize(sp) > 0 if os.path.exists(sp) else False)
    T(f"{n} STL exists", os.path.getsize(tp) > 0 if os.path.exists(tp) else False)
    bbox = geometry_dimensions(cq.importers.importStep(sp).val())
    d = max(abs(actual - recorded) for actual, recorded in zip(bbox, p["bbox_mm"]))
    T(f"{n} STEP re-opens, bbox within 0.1 mm", d <= 0.1, f"max delta {d:.3f} mm")
    T(f"{n} volume > 0", p["volume_m3"] > 0, f"{p['volume_m3']} m3, {p['mass_kg']} kg")
for ax, g in GEAR.items():
    d = data["pinion_dims"][ax]
    T(f"P-{ax} pitch Dia = module x teeth", abs(d["pitch_d"] - g["m"] * g["z"]) < 0.01,
      f"{d['pitch_d']:.2f} vs {g['m'] * g['z']:.2f}")
    T(f"P-{ax} final stage ratio 30:1", abs(g["zring"] / g["z"] - 30) < 1e-9)
clr = json.load(open(os.path.join(ROOT, "clearance_results.json")))
for c in clr["checks"]:
    T("clearance: " + c["check"], c["pass"], str(c.get("min_gap_mm", c.get("radial_range_mm", ""))))
T("sweep worst gaps hold with solids in place", clr["sweep"]["worst_gaps_hold"] and clr["sweep"]["all_above_floor"],
  str(clr["sweep"]["worst_gaps_m"]))
for f in ["DRAWING_B1_NODE_GUSSET_BRACKET", "DRAWING_B2_TRACK_STRIP", "DRAWING_B3_HUB_BRACKET",
          "DRAWING_B4_CRYSTAL_MOUNT", "DRAWING_CABLES_C1_C2_C3", "DRAWING_P_X_PINION",
          "DRAWING_P_Y_PINION", "DRAWING_P_BRASS_PINION", "DRAWING_ASSEMBLY"]:
    T(f"drawing {f} SVG+PDF", os.path.exists(os.path.join(ROOT, "drawings", f + ".svg")) and
      os.path.exists(os.path.join(ROOT, "drawings", f + ".pdf")))
nr = len([f for f in os.listdir(os.path.join(ROOT, "renders")) if f.endswith(".png")])
T("renders >= 12 PNG", nr >= 12, f"{nr} renders")
T("assembly STEP exists", os.path.getsize(os.path.join(ROOT, "step", "ASSEMBLY_ALL_PARTS.step")) > 0)

passed = sum(1 for t in tests if t["pass"])
out = {"passed": passed, "total": len(tests), "tests": tests}
json.dump(out, open(os.path.join(ROOT, "verification.json"), "w"), indent=1)
with open(os.path.join(ROOT, "VERIFICATION_CAD_SOLIDS_2026-12-20.txt"), "w") as f:
    f.write(f"EVENT HORIZON CAD SOLIDS 2026-12-20 - VERIFICATION {passed}/{len(tests)} PASS\n\n")
    for t in tests:
        f.write(("PASS " if t["pass"] else "FAIL ") + t["test"] + (" | " + t["detail"] if t["detail"] else "") + "\n")
print(f"{passed}/{len(tests)} PASS")
for t in tests:
    if not t["pass"]:
        print("FAIL:", t)
if passed != len(tests):
    sys.exit(1)
