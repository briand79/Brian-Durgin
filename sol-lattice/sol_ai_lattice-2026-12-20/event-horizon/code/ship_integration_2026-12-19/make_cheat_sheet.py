import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig = plt.figure(figsize=(13.33, 9.6), dpi=150)
fig.patch.set_facecolor("#101418")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100)
ax.set_ylim(0, 72)
ax.axis("off")

ax.text(50, 69.8, "EVENT HORIZON — SHIP INTEGRATION", ha="center",
        va="center", color="white", fontsize=23, fontweight="bold")
ax.text(50, 66.4, "Paper work ordered by Brian, 2026-12-19 20:13 CST  •  Paper only  •  Source OPEN  •  Integration NOT closed",
        ha="center", va="center", color="#9fb4c8", fontsize=12.5)

panels = [
    (2.5, 41.0, 46.0, 22.5, "#7fd4ff", "GEOMETRY — VERIFIED",
     ["46 m bubble, ENGINE ONLY",
      "Ship diagonal 343.08 m NOT enclosed",
      "Ring clearances: X 1.57 m, Y 4.70 m",
      "Bubble = 2.72% of ship box volume",
      "Centre on engine at 3/4 station:",
      "bubble spans 220.08–266.08 m",
      "from the bow (stern scenarios out)"]),
    (51.5, 41.0, 46.0, 22.5, "#7fd4ff", "CONE 57.9° — CLOSED BY ARITHMETIC",
     ["57.9° is the FULL cone angle",
      "Patch = 415.33 m2 per crystal",
      "(record 415.3 m2 — reproduces)",
      "Half-angle reading gives 1,557.5 m2",
      "and fails the record",
      "Instant union 76.4–76.8% stands",
      "(patches overlap; no ruling needed)"]),
    (2.5, 15.5, 46.0, 22.5, "#ffb347", "SHIELD SHADOW — COVERS CREW",
     ["Layered shadow shield (ruled),",
      "blanket = layer 1",
      "15 m disc at 20 m standoff throws",
      "60.77 m shadow at amidships plane",
      "(56.27 m needed) — covers",
      "Attenuation: 13.07 orders amidships,",
      "12.12 at bridge (20 mSv/yr target)"]),
    (51.5, 15.5, 46.0, 22.5, "#ffb347", "INTERFACES 20  •  THRUST GAP NAMED",
     ["16 interfaces re-verified, 4 added",
      "Bus: 5,403.375 kA, N = 20 segments",
      "Dead crystal stays in place (ruled)",
      "Thrust: NO rating of record —",
      "none stated, none invented",
      "Mass kept separate: engine 3,504.3 t,",
      "ship 151,696 t — totals unchanged"]),
]

for x, y, w, h, edge, title, lines in panels:
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                         linewidth=1.6, edgecolor=edge, facecolor="#181d23")
    ax.add_patch(box)
    ax.text(x + 2.0, y + h - 2.6, title, color=edge, fontsize=12.5,
            fontweight="bold", va="center")
    step = 2.55 if len(lines) <= 7 else 2.2
    start = 6.2 if len(lines) <= 7 else 5.9
    for i, line in enumerate(lines):
        ax.text(x + 2.0, y + h - start - i * step, line, color="white",
                fontsize=11.5, va="center")

ax.text(50, 10.6, "Five rulings still Brian's: R1 bubble centre  •  R2 crew shield line  •  R3 radiator area  •  R4 ship power allocation  •  R5 ship rate",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 7.4, "Tests 17/17 PASS (this package only). Paper/simulation only — nothing fabricated, ordered or posted. No video; film held.",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 4.2, "Designs and rulings are Brian's; code by Muse under his orders, open source under his name.",
        ha="center", va="center", color="#5f7185", fontsize=10)

fig.savefig("CHEAT_SHEET_SHIP_INTEGRATION_2026-12-19.png", facecolor="#101418")
print("saved")
