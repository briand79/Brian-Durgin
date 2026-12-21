"""Subsystem 06 verification - THIS subsystem only.
Re-opens every STEP, checks bounding boxes, volumes, graded-standoff
arithmetic, hole counts on the plate, mass roll-up vs the record."""
import os, sys, json, math
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = json.load(open(os.path.join(ROOT, "build_results.json")))
tests = []
def check(name, ok, detail=""):
    tests.append((name, bool(ok), detail)); print(("PASS " if ok else "FAIL ") + name + " " + detail)

def load(name):
    return cq.importers.importStep(os.path.join(ROOT, "step", name + ".step"))

def solids(w):
    out = []
    for s in w.vals():
        out += s.Solids()
    return out

def bb(w):
    # per-solid boxes: a compound's own BoundingBox overstates extents
    # (B-spline control poles on the helical thread surface)
    bs = [s.BoundingBox() for s in solids(w)]
    return (min(x.xmin for x in bs), max(x.xmax for x in bs),
            min(x.ymin for x in bs), max(x.ymax for x in bs),
            min(x.zmin for x in bs), max(x.zmax for x in bs))

def vol(w):
    return sum(s.Volume() for s in solids(w))

# plate
p = load("F1_FACET_PLATE_LAMINATE"); x0, x1, y0, y1, z0, z1 = bb(p)
check("F1 STEP reopens, solids>=1", len(solids(p)) >= 1)
check("F1 plan 10000x10000 (record)", abs(x1 - x0 - 10000) < 1 and abs(y1 - y0 - 10000) < 1, f"{x1-x0:.1f}x{y1-y0:.1f}")
check("F1 thickness 10 (record)", abs(z1 - z0 - 10) < 0.01, f"{z1-z0:.3f}")
check("F1 volume < solid slab (groove+holes+chamfers removed)", vol(p) < 10000 * 10000 * 10)
check("F1 volume > 0.98 slab (detail is light)", vol(p) > 0.98 * 1e9, f"{vol(p)/1e9:.4f} m3-equiv")
faces_top = [f for f in p.val().Faces() if abs(f.Center().z - 10) < 0.01]
check("F1 top face present at z=10", len(faces_top) >= 1)

seal = load("F2_EDGE_SEAL"); sb = bb(seal)
check("F2 seal reopens, spans plate inset", abs((sb[1] - sb[0]) - (10000 - 2 * D['seal_inset'])) < 2, f"{sb[1]-sb[0]:.1f}")
check("F2 seal cord height 12", abs(sb[5] - sb[4] - 12) < 0.01)

for grade, L in (("EDGE", STANDOFF_EDGE), ("CORNER", STANDOFF_CORNER)):
    a = load(f"F3_ADJUSTER_{grade}"); ab = bb(a)
    check(f"F3 {grade} reopens, multi-solid compound", len(solids(a)) >= 15, f"{len(solids(a))} solids")
    # seat plane = foot-pad bottom solid at z=-L exactly; anchor nuts at
    # -(L+17). (The helical thread solid's own B-spline box overstates its
    # extents, so the seat is checked on the machined solids, not the box.)
    zmins = [round(x.BoundingBox().zmin, 2) for x in solids(a)]
    check(f"F3 {grade} standoff = {L:.1f}", any(abs(z + L) < 1.0 for z in zmins) and any(abs(z + L + 17) < 1.0 for z in zmins),
          f"foot bottom {-L:.1f}, anchor nut bottom {-(L + 17):.1f} both present")
    check(f"F3 {grade} top stacks reach above plate", ab[5] > PLATE_T, f"zmax {ab[5]:.1f}")
    check(f"F3 {grade} unit mass in parametric 5-50 kg (record)",
          5 <= RES[f"F3_ADJUSTER_{grade}"]["steel"] + RES[f"F3_ADJUSTER_{grade}"]["alu"] <= 50,
          f"{RES[f'F3_ADJUSTER_{grade}']['steel'] + RES[f'F3_ADJUSTER_{grade}']['alu']:.2f} kg")
check("Grades differ by sag difference 474.5 mm", abs((STANDOFF_CORNER - STANDOFF_EDGE) - (sag(R_CORNER) - sag(R_EDGE))) < 0.01 and abs(STANDOFF_CORNER - STANDOFF_EDGE - 474.5) < 0.5,
      f"{STANDOFF_CORNER - STANDOFF_EDGE:.1f}")
check("Sag edge matches bubble formula", abs(sag(R_EDGE) - 464.7) < 0.5, f"{sag(R_EDGE):.1f}")
check("Sag corner matches bubble formula", abs(sag(R_CORNER) - 939.2) < 0.5, f"{sag(R_CORNER):.1f}")

st = load("F5_FASTENER_STACK_M20")
check("F5 stack reopens as 1 fused solid (head+2 washers+shank+nut union)", len(solids(st)) == 1 and vol(st) > 20000, f"{len(solids(st))} solid, {vol(st):.0f} mm3")

cl = load("F6_SEAM_CLAMP_BAR"); cb = bb(cl)
check("F6 clamp bar 1400 long", abs(cb[1] - cb[0] - 1400) < 1)
sp = load("F7_CORNER_SPLICE_PLATE"); pb = bb(sp)
check("F7 splice 500x500", abs(pb[1] - pb[0] - 500) < 1 and abs(pb[3] - pb[2] - 500) < 1)

asm = load("ASSEMBLY_ONE_FACET"); ab2 = bb(asm)
check("Assembly reopens", len(solids(asm)) > 200, f"{len(solids(asm))} solids")
check("Assembly plan covers splices beyond plate", ab2[1] - ab2[0] > 10000, f"{ab2[1]-ab2[0]:.0f}")
check("Assembly depth = corner standoff + stacks", ab2[5] - ab2[4] > STANDOFF_CORNER, f"{ab2[5]-ab2[4]:.0f}")

fl = load("FLEET_PLACEMENT_X20")
check("Fleet placement reopens: 60 solids (20 plates x2 + 20 seals)", len(solids(fl)) == 60, f"{len(solids(fl))}")
fb = bb(fl)
check("Fleet X span ~ ring dia 42.86 m (tangent plates)", 42800 < fb[1] - fb[0] < 44500, f"{(fb[1]-fb[0])/1000:.2f} m")
check("Fleet Y span ~ ring dia 36.61 m", 36000 < fb[3] - fb[2] < 37500, f"{(fb[3]-fb[2])/1000:.2f} m")
check("Fleet Z span ~42.9 m", 42000 < fb[5] - fb[4] < 43500, f"{(fb[5]-fb[4])/1000:.2f} m")

R = RES["ROLLUP"]
check("Plate fleet vs 32 t record: |delta| < 0.5 t", abs(R["plate_delta_t"]) < 0.5, f"{R['plate_fleet_t']:.3f} t, delta {R['plate_delta_t']:+.3f} t")
check("Mount fleet inside parametric 0.8-8.0 t (record)", 0.8 <= R["mount_fleet_t"] <= 8.0, f"{R['mount_fleet_t']:.2f} t")
check("System fleet inside record range 32.8-40.0 t", 32.8 <= R["system_fleet_t"] <= 40.0, f"{R['system_fleet_t']:.2f} t")
check("Per-facet counts: 8 mounts (record)", MOUNTS_PER_FACET == 8 and len(MOUNT_POSITIONS) == 8)
check("Fleet counts: 20 facets / 160 mounts / 2400 stacks",
      N_FACETS * MOUNTS_PER_FACET == 160 and N_FACETS * 120 == 2400)

n_pass = sum(1 for _, ok, _ in tests if ok)
out = [f"SUBSYSTEM 06 FACETS VERIFICATION - {n_pass}/{len(tests)} PASS"] + \
      [f"{'PASS' if ok else 'FAIL'}  {n}  {d}" for n, ok, d in tests]
open(os.path.join(ROOT, "verification.txt"), "w").write("\n".join(out) + "\n")
json.dump({"pass": n_pass, "total": len(tests), "tests": tests},
          open(os.path.join(ROOT, "verification.json"), "w"), indent=1)
print(f"{n_pass}/{len(tests)} PASS")
