import os, sys, json, math
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params_z import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tests = []
def T(name, ok, detail=""):
    tests.append({"test": name, "pass": bool(ok), "detail": detail})

data = json.load(open(os.path.join(ROOT, "build_results.json")))
parts = {p["name"]: p for p in data["parts"]}
for p in data["parts"]:
    n = p["name"]
    sp = os.path.join(ROOT, "step", n + ".step"); tp = os.path.join(ROOT, "stl", n + ".stl")
    T(f"{n} STEP exists", os.path.exists(sp) and os.path.getsize(sp) > 0)
    T(f"{n} STL exists", os.path.exists(tp) and os.path.getsize(tp) > 0)
    T(f"{n} STEP re-opens, bbox delta <= 10 mm", p["step_reopen_ok"], f"delta {p.get('bbox_delta_mm')} mm")
    T(f"{n} volume > 0 and mass > 0", p["volume_m3"] > 0 and p["mass_kg"] > 0,
      f"{p['volume_m3']} m3, {p['mass_kg']} kg")

# record checks
T("centreline radius of record R12500 (Dia 25.00 m)", R_CL == 12500.0)
T("ring closure: 24 segments x 15 deg pitch = 360 deg",
  abs(D["n_segments"] * SEG_PITCH_DEG - 360.0) < 1e-9)
T("segment span + splice gap = pitch", abs(D["seg_span_deg"] + 0.4 - SEG_PITCH_DEG) < 1e-9,
  f"{D['seg_span_deg']} + 0.4 = {SEG_PITCH_DEG}")
T("layer stack radial: composite 900 + Cu 300 + Ag 40 = 1240",
  abs((D["composite_r"][1] - D["composite_r"][0]) + (D["copper_r"][1] - D["copper_r"][0]) + D["silver_t"]
      - (R_OUT - D["r_in"])) < 1e-9)
T("silver cladding is a layer, copper remains conductor (A7)",
  D["copper_r"][1] - D["copper_r"][0] == 300.0 and D["silver_t"] == 40.0)
T("axial stack: Cu 1120 + 2x Ag caps 40 = 1200 total",
  abs(D["copper_axial"] + 2 * D["silver_cap_t"] - D["axial_total"]) < 1e-9)
z1 = parts["Z1_CONDUCTOR_SEGMENT"]
T("Z1 has 7 solids (3 layers + 2 caps + 2 end plates)", z1["n_solids"] == 7, str(z1["n_solids"]))
T("Z1 STEP axial bbox = 1200 mm", abs(z1["bbox_mm"][2] - 1200) <= 10, str(z1["bbox_mm"]))
T("Z1 mass split has copper + silver + composite",
  all(k in z1["mass_by_material_kg"] for k in ("copper", "silver", "composite")),
  str(z1["mass_by_material_kg"]))
z2 = parts["Z2_SEGMENT_SPLICE_JOINT"]
T("Z2 axial bbox = 1200 (full section)", abs(z2["bbox_mm"][2] - 1200) <= 10, str(z2["bbox_mm"]))
T("Z2 tangent bbox = 520 (outer strap length)", abs(z2["bbox_mm"][1] - 520) <= 10, str(z2["bbox_mm"]))
z3 = parts["Z3_TRACK_STRIP_SEGMENT"]
T("Z3 strip thickness of record 12 mm (radial bbox 26 incl tabs/sagitta)",
  abs(z3["bbox_mm"][0] - 26) <= 3, str(z3["bbox_mm"]))
T("Z3 arc length 600 (tangent bbox ~601)", abs(z3["bbox_mm"][1] - 601) <= 5, str(z3["bbox_mm"]))
z5 = parts["Z5_WOBBLER_FLANGE"]
T("Z5 flange disc Dia1100 bbox", abs(z5["bbox_mm"][0] - 1100) <= 2 and abs(z5["bbox_mm"][1] - 1100) <= 2,
  str(z5["bbox_mm"]))
# envelope checks (record +-900 about R12500)
T("envelope radial: R_OUT 13040 <= R13400", R_OUT <= R_CL + ENV_HALF, f"{R_OUT}")
T("envelope radial: segment inner R11800 >= R11600", D["r_in"] >= R_CL - ENV_HALF)
T("envelope axial: total 1200 <= 1800 band", D["axial_total"] <= 2 * ENV_HALF)
ball_inner = (D["r_in"] - STRIP_T) - D["ball_d"] / 2 + 4 - D["ball_d"] / 2
T("envelope: ball innermost extent R11672 >= R11600", ball_inner >= R_CL - ENV_HALF, f"R{ball_inner:.0f}")
flange_top = D["axial_total"] / 2 + 228 - 21   # foot at +600, stack head below foot excluded from ring side
T("envelope axial: wobbler disc top +775 <= +900", D["axial_total"] / 2 + 175 <= ENV_HALF,
  f"+{D['axial_total'] / 2 + 175:.0f}")
# fleet arithmetic
circ = 2 * math.pi * (D["r_in"] - STRIP_T)
T("track strip fleet count = ceil(circumference at R11788 / 600)",
  parts["Z3_TRACK_STRIP_SEGMENT"]["fleet_count"] == math.ceil(circ / 600),
  f"{circ:.0f} mm -> {math.ceil(circ / 600)}")
fleet = sum(p["mass_kg"] * p["fleet_count"] for p in data["parts"]
            if p["name"] != "Z_SUBASSEMBLY_SEGMENT_STATION")
T("fleet total matches build_results", abs(fleet - data["fleet_total_kg"]) < 1.0,
  f"{data['fleet_total_kg']} kg")
for f in ["DRAWING_Z1_CONDUCTOR_SEGMENT", "DRAWING_Z2_SEGMENT_SPLICE",
          "DRAWING_Z3_Z4_TRACK_BEARING", "DRAWING_Z5_WOBBLER_FLANGE", "DRAWING_Z_SUBASSEMBLY"]:
    T(f"drawing {f} SVG+PDF", os.path.exists(os.path.join(ROOT, "drawings", f + ".svg")) and
      os.path.exists(os.path.join(ROOT, "drawings", f + ".pdf")))
nr = len([f for f in os.listdir(os.path.join(ROOT, "renders")) if f.endswith(".png")])
T("renders >= 6 PNG", nr >= 6, f"{nr} renders")

passed = sum(1 for t in tests if t["pass"])
out = {"passed": passed, "total": len(tests), "tests": tests}
json.dump(out, open(os.path.join(ROOT, "verification.json"), "w"), indent=1)
with open(os.path.join(ROOT, "VERIFICATION_Z_2026-12-20.txt"), "w") as f:
    f.write(f"EVENT HORIZON COPPER Z RING CAD 2026-12-20 - VERIFICATION {passed}/{len(tests)} PASS (this subsystem only)\n\n")
    for t in tests:
        f.write(("PASS " if t["pass"] else "FAIL ") + t["test"] + (" | " + t["detail"] if t["detail"] else "") + "\n")
print(f"{passed}/{len(tests)} PASS")
for t in tests:
    if not t["pass"]:
        print("FAIL:", t)
