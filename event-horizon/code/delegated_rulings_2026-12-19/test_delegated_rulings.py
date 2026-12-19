import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from delegated_rulings import *
b = pathlib.Path(__file__).parent
md = (b / "DELEGATED_RULINGS_2026-12-19.md").read_text()
checks = [
    (abs(total_gw - 54.03375) < 1e-9, "ledger 54.033"),
    (abs(neutron_gw - 27.799) < 0.01, "neutron split"),
    (abs(alpha_gw - 6.901) < 0.01, "alpha split"),
    (abs(waste_gw - 5.403375) < 1e-9, "waste allowance"),
    (abs(radiator_m2 - 51060) < 200, "radiator area"),
    (abs(per_crystal_gw - 0.9667) < 1e-4, "per crystal"),
    (abs(dead_redistributed_gw - 1.0176) < 1e-4, "dead redistribute"),
    (not zero_barrier_trip([10.0, 0.9, 0.9]), "alone never trips"),
    (zero_barrier_trip([2.0, 1.2, 1.2]), "together trips"),
    (not zero_barrier_trip([1.2, 1.2]), "stressed not severe"),
    (zero_barrier_calm([0.9, 1.15]), "calm boundary"),
    ("DELEGATED" in md and "overturn" in md, "delegated recorded"),
    ("34.7 GW = fusion" in md, "fusion ruling"),
    ("illustrative only, OUT" in md, "blanket out"),
    ("stays in place" in md, "dead in place"),
    ("EVERY sector" in md, "zero barrier all sectors"),
    ("Source open" in md and "Manufacturing closed" in md, "honest status"),
    ("No video" in md and "Nothing posted" in md, "no video/post"),
]
for ok, name in checks:
    print(("PASS" if ok else "FAIL"), name)
assert all(ok for ok, _ in checks)
print(f"{len(checks)}/{len(checks)} PASS")
