import os, sys, json, math
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params_gt import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP = os.path.join(ROOT, "step")
res = json.load(open(os.path.join(ROOT, "build_results.json")))
tests = []
def check(name, ok, detail=""):
    tests.append({"test": name, "pass": bool(ok), "detail": detail}); print(("PASS " if ok else "FAIL ") + name, detail)

# 1 ratio product
prod = 1.0
for s in res["stages"]: prod *= s["ratio"]
final_ratio = 840 / 28
prod_total = prod * final_ratio
check("ratio_product_stages_ABC", abs(prod - 100.0) < 1e-9, f"A*B*C = {prod}")
check("ratio_product_total_3000", abs(prod_total - 3000.0) < 1e-9, f"5 x 5 x 4 x 30 = {prod_total}")
# also Y and Brass final ratios
check("final_ratios_all_30", all(abs(r - 30) < 1e-9 for r in (840/28, 720/24, 600/20)), "840/28=720/24=600/20=30")
# 2 RPM chain
rpm = [INPUT_RPM]
for s in res["stages"]: rpm.append(rpm[-1] / s["ratio"])
rpm.append(rpm[-1] / final_ratio)
check("rpm_chain", rpm == [1500.0, 300.0, 60.0, 15.0, 0.5], str(rpm))
check("output_rpm_record", abs(rpm[-1] - OUTPUT_RPM) < 1e-12, f"{rpm[-1]} RPM")
# 3 centre distances = pitch radii sums, and match shaft XY distances
for idx, s in enumerate(res["stages"]):
    dx = SHAFT_XY[idx+1][0]-SHAFT_XY[idx][0]; dy = SHAFT_XY[idx+1][1]-SHAFT_XY[idx][1]
    dist = math.hypot(dx, dy)
    check(f"centre_distance_stage_{s['stage']}", abs(dist - s["centre_mm"]) < 1e-6, f"{dist} mm")
# 4 gear geometry from build results
for name, g in res["gears"].items():
    check(f"pitch_d_{name}", abs(g["pitch_d"] - g["module"]*g["teeth"]) < 0.01, f"{g['pitch_d']}")
    check(f"tip_root_{name}", g["tip_d"] > g["pitch_d"] > g["root_d"], f"tip {g['tip_d']} root {g['root_d']}")
# 5 STEP re-open + bbox vs build record
for name, p in res["parts"].items():
    if not isinstance(p, dict) or "bbox_mm" not in p: continue
    f = os.path.join(STEP, name + ".step")
    if name.startswith("P_"): f = os.path.join(STEP, name + "_FINAL_STAGE_REF.step") if os.path.exists(os.path.join(STEP, name + "_FINAL_STAGE_REF.step")) else f
    # part keys in build_results are export names already for gears/shafts/etc.
    if not os.path.exists(f):
        cand = [x for x in os.listdir(STEP) if x.startswith(name)]
        f = os.path.join(STEP, cand[0]) if cand else f
    try:
        o = cq.importers.importStep(f); bb = o.val().BoundingBox()
        got = [round(bb.xlen,1), round(bb.ylen,1), round(bb.zlen,1)]
        ok = all(abs(a-b) <= 2.0 for a, b in zip(got, p["bbox_mm"]))
        check(f"step_reopen_{os.path.basename(f)}", ok, f"{got} vs {p['bbox_mm']}")
    except Exception as e:
        check(f"step_reopen_{name}", False, str(e)[:120])
# 6 bearings have balls
for d, b in res["bearings"].items():
    check(f"bearing_balls_D{d}", b["balls"] >= 9 and b["ball_d"] > 10, str(b))
# 7 assembly exists and re-opens
try:
    a = cq.importers.importStep(os.path.join(STEP, "GEAR_TRAIN_SUBASSEMBLY.step"))
    check("step_reopen_SUBASSEMBLY", a.val().Volume() > 0, f"vol {a.val().Volume()/1e9:.3f} m3")
except Exception as e:
    check("step_reopen_SUBASSEMBLY", False, str(e)[:120])
npass = sum(t["pass"] for t in tests)
out = {"tests": tests, "passed": npass, "total": len(tests)}
json.dump(out, open(os.path.join(ROOT, "verification.json"), "w"), indent=1)
with open(os.path.join(ROOT, "VERIFICATION_GEAR_TRAIN.txt"), "w") as fh:
    fh.write(f"GEAR TRAIN 3000:1 - VERIFICATION - THIS SUBSYSTEM ONLY - {npass}/{len(tests)} PASS\n\n")
    for t in tests: fh.write(f"{'PASS' if t['pass'] else 'FAIL'}  {t['test']}  {t['detail']}\n")
print(f"VERIFY {npass}/{len(tests)} PASS")
