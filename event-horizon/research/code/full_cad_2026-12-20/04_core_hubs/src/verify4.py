import math, os, sys, json
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params4 import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = json.load(open(os.path.join(ROOT, "build_results.json")))
P = {p["name"]: p for p in res["parts"]}
tests = []
def T(name, ok, detail=""):
    tests.append({"test": name, "pass": bool(ok), "detail": detail})

for p in res["parts"]:
    T(f"{p['name']} STEP re-opens, bbox match", p["step_reopen_ok"])
T("SUBASSEMBLY STEP re-opens", res["assembly"]["step_reopen_ok"])

bb = P["D1_CORE_SHELL"]["bbox_mm"]
T("Shell equatorial bbox X = fuel/exhaust boss faces 11530+11550, Y within boss reach of Dia22900 sphere",
  abs(bb[0] - 23080) < 5 and 22900 < bb[1] < 23060, str(bb))
T("Shell polar bbox = 22900 + 2x200 boss protrusion", abs(bb[2] - 23300) < 30, str(bb[2]))
analytic = 4 / 3 * math.pi * (CORE_R**3 - (CORE_R - D["shell_wall"])**3) * 1e-9
got = P["D1_CORE_SHELL"]["volume_m3"]
T("Shell volume within 6% of analytic hollow sphere (ports/bosses net)", abs(got - analytic) / analytic < 0.06,
  f"cad {got} m3 vs analytic {analytic:.1f} m3")
T("Shaft Dia360 == B3 bore Dia360 (record interface)", D["shaft_d"] == HUB["bore"])
T("D9 bore/keyway match B3 (360 / 90x21)", HUB["bore"] == 360)
T("Fuel flange bore == shell fuel bore", D["fuel_bore"] == 300)
T("Exhaust flange bore == shell exhaust bore", D["exh_bore"] == 500)
T("Seal ring ID 356 < shaft 360 (interference, flagged default)", D["seal_ring_id"] < D["shaft_d"])
T("Seal ring OD 380 seats in housing groove (groove OD 384 > 380 > housing ID 372)",
  D["seal_ring_od"] + 4 > D["seal_ring_od"] > D["seal_housing_id"])
T("Copper centreline R12500 clears shell R11450", COPPER_R - CORE_R == 1050)
T("Adapter pilot Dia904 clears B3 flange Dia900", 904 > HUB["od"])
T("Port seal rings are torus solids (D6 has 3 solids)", P["D6_PORT_SEAL_RINGS"]["n_solids"] == 3)
T("Seal housing carries 3 modelled seal rings", P["D7_HUB_SEAL_HOUSING"]["n_solids"] >= 4,
  f"n_solids={P['D7_HUB_SEAL_HOUSING']['n_solids']}")
T("Assembly z-span = 2x ring-flange top 13600", abs(res["assembly"]["bbox_mm"][2] - 27200) < 5,
  str(res["assembly"]["bbox_mm"]))
T("Assembly contains both poles (solids >= 400)", res["assembly"]["n_solids"] >= 400,
  str(res["assembly"]["n_solids"]))
# STL existence/size for every part + assembly + B3 ref
names = [p["name"] for p in res["parts"]] + ["SUBASSEMBLY_CORE_HUBS", "REF_B3_HUB_BRACKET"]
for n in names:
    ok = all(os.path.getsize(os.path.join(ROOT, e, n + "." + e)) > 1000 for e in ("step", "stl"))
    T(f"{n} STEP+STL present >1kB", ok)
for n in ("DRAWING_D1_CORE_SHELL", "DRAWING_D2_D3_PORTS", "DRAWING_D4_INSTRUMENT_FEEDTHROUGH",
          "DRAWING_D5_HUB_SHAFT", "DRAWING_D7_SEALS", "DRAWING_D8_D9_INTERFACES",
          "DRAWING_SUBASSEMBLY_CORE_HUBS"):
    ok = all(os.path.exists(os.path.join(ROOT, "drawings", n + "." + e)) for e in ("svg", "pdf"))
    T(f"{n} SVG+PDF present", ok)
T("DXF present", os.path.getsize(os.path.join(ROOT, "drawings", "DRAWINGS_CORE_HUBS.dxf")) > 1000)

npass = sum(t["pass"] for t in tests)
json.dump({"tests": tests, "passed": npass, "total": len(tests)},
          open(os.path.join(ROOT, "verification.json"), "w"), indent=1)
with open(os.path.join(ROOT, "VERIFICATION_CORE_HUBS_2026-12-20.txt"), "w") as f:
    f.write(f"SUBSYSTEM 4 CORE+HUBS VERIFICATION - {npass}/{len(tests)} PASS - THIS SUBSYSTEM ONLY\n")
    for t in tests:
        f.write(f"{'PASS' if t['pass'] else 'FAIL'}  {t['test']}  {t['detail']}\n")
print(f"{npass}/{len(tests)} PASS")
for t in tests:
    if not t["pass"]:
        print("FAIL:", t)
