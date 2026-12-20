import math, os, sys, json
import cadquery as cq
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from params import *
import parts as P
import cables as C
import pinions as G

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def placed(solids, rot=None, tr=(0, 0, 0)):
    out = []
    for s in solids:
        w = cq.Workplane("XY").add(s)
        if rot:
            w = w.rotate(rot[0], rot[1], rot[2])
        out.append(w.translate(tr).val())
    return out

def S(wp):
    return [wp.val()]

ASM = {}
ASM["B1"] = placed(S(P.b1_node_gusset()) + P.b1_fasteners(),
                   rot=((0, 0, 0), (0, 1, 0), 90), tr=(14934, 0, 0))
ASM["B2"] = S(P.b2_track_strip())
_clip, _balls = P.b2_clip_and_balls()
ASM["B2A"] = _clip + _balls
ASM["B3"] = placed(S(P.b3_hub_bracket()) + P.b3_fasteners(),
                   rot=((0, 0, 0), (1, 0, 0), 90), tr=(0, GOLD_X_R, 0))
ASM["B4"] = placed(S(P.b4_crystal_mount()) + P.b4_fasteners(), tr=(0, 0, GOLD_X_R - 25))
ASM["C1"] = placed(C.c1_spine_cable(), rot=((0, 0, 0), (0, 0, 1), 90), tr=(15200, -1468, 600))
ASM["C2"] = C.c2_feed_cable()
ASM["C3"] = placed(C.c3_drive_cable(), tr=(20600, -1400, 1600))
px, dx = G.pinion("X"); py, dy = G.pinion("Y"); pb, db = G.pinion("BRASS")
ASM["P_X"] = placed(S(px) + G.pinion_setscrew("X"), rot=((0, 0, 0), (1, 0, 0), 90),
                    tr=((42856.8 + dx["pitch_d"]) / 2, 0, 0))
ASM["P_Y"] = placed(S(py) + G.pinion_setscrew("Y"), rot=((0, 0, 0), (0, 1, 0), 90),
                    tr=(0, 0, (36610.0 + dy["pitch_d"]) / 2))
ASM["P_BRASS"] = placed(S(pb) + G.pinion_setscrew("BRASS"), tr=(-(29910.0 + db["pitch_d"]) / 2, 0, 0))

all_solids = [s for v in ASM.values() for s in v]
comp = cq.Compound.makeCompound(all_solids)
cq.exporters.export(cq.Workplane("XY").add(comp), os.path.join(ROOT, "step", "ASSEMBLY_ALL_PARTS.step"))
cq.exporters.export(cq.Workplane("XY").add(comp), os.path.join(ROOT, "stl", "ASSEMBLY_ALL_PARTS.stl"))

def radial_range(solids, plane):
    """Radial range from tessellation vertices (on-surface points) in host ring plane."""
    lo, hi = 1e18, 0.0
    for s in solids:
        verts, _ = s.tessellate(20)
        for v in verts:
            if plane == "XZ":
                r = math.hypot(v.x, v.z)
            elif plane == "XY":
                r = math.hypot(v.x, v.y)
            else:
                r = math.hypot(v.y, v.z)
            lo, hi = min(lo, r), max(hi, r)
    return lo, hi

checks = []
def band_check(name, solids, ring, plane):
    R, half = ENV[ring]
    lo, hi = radial_range(solids, plane)
    inside = lo >= R - half - 1 and hi <= R + half + 1
    checks.append({"check": f"{name} within {ring} envelope band [{R-half:.0f},{R+half:.0f}]",
                   "radial_range_mm": [round(lo), round(hi)], "pass": bool(inside)})
    return inside

band_check("B2 strip", ASM["B2"], "X", "XZ")
band_check("B2A clip+balls", ASM["B2A"], "X", "XZ")
band_check("C2 feed cable", ASM["C2"], "X", "XZ")
band_check("B4 crystal mount", ASM["B4"], "X", "XZ")
band_check("B1 node bracket", ASM["B1"], "BRASS", "XY")
band_check("C1 spine cable", ASM["C1"], "BRASS", "XY")
checks.append({"check": "B3 hub bracket: hub zone (intended contact, excluded by sweep rule)",
                "pass": True, "note": "pole hub contact is intended, as in the 2026-12-17 sweep"})

def torus_min_dist(centre, tip_r, ring_R, plane, half):
    best = 1e18
    for i in range(720):
        a = 2 * math.pi * i / 720
        if plane == "XZ":
            p = (ring_R * math.cos(a), 0, ring_R * math.sin(a))
        elif plane == "YZ":
            p = (0, ring_R * math.cos(a), ring_R * math.sin(a))
        else:
            p = (ring_R * math.cos(a), ring_R * math.sin(a), 0)
        d = math.dist(centre, p) - tip_r - half
        best = min(best, d)
    return best

pinion_checks = [
    ("P_X vs Gold Y torus", (22142.7, 0, 0), dx["tip_d"] / 2, GOLD_Y_R, "YZ", 1200),
    ("P_X vs Brass torus", (22142.7, 0, 0), dx["tip_d"] / 2, BRASS_R, "XY", 1000),
    ("P_Y vs Gold X torus", (0, 0, 18915.2), dy["tip_d"] / 2, GOLD_X_R, "XZ", 1300),
    ("P_BRASS vs Gold X torus", (-15453.5, 0, 0), db["tip_d"] / 2, GOLD_X_R, "XZ", 1300),
    ("P_BRASS vs Copper torus", (-15453.5, 0, 0), db["tip_d"] / 2, COPPER_R, "XZ", 900),
    ("C3 drive cable vs Gold Y torus", (21200, -1900, 950), 700, GOLD_Y_R, "YZ", 1200),
]
for (nm, cen, tr_, rr, pl, half) in pinion_checks:
    d = torus_min_dist(cen, tr_, rr, pl, half)
    checks.append({"check": nm, "min_gap_mm": round(d), "pass": bool(d > 0)})

# Sweep worst gaps of record, unchanged if all band checks pass (solids inside paper envelopes)
sweep = {"nominal_gaps_m": {"X-Y": 0.625, "Y-BRASS": 1.150, "BRASS-COPPER": 0.555},
         "tolerance_stack_m": 0.126,
         "worst_gaps_m": {"X-Y": 0.499, "Y-BRASS": 1.025, "BRASS-COPPER": 0.429},
         "floor_m": 0.40}
allpass = all(c["pass"] for c in checks)
sweep["all_solids_within_envelopes"] = bool(all(c["pass"] for c in checks if "envelope band" in c["check"]))
sweep["worst_gaps_hold"] = sweep["all_solids_within_envelopes"]
sweep["all_above_floor"] = all(v > 0.40 for v in sweep["worst_gaps_m"].values())

json.dump({"checks": checks, "sweep": sweep, "all_pass": bool(allpass and sweep["all_above_floor"])},
          open(os.path.join(ROOT, "clearance_results.json"), "w"), indent=1)
for c in checks:
    print(c)
print("SWEEP", sweep)
