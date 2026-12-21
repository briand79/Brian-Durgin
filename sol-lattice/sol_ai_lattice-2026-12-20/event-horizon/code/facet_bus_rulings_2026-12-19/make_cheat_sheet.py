import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig = plt.figure(figsize=(13.33, 9.0), dpi=150)
fig.patch.set_facecolor("#101418")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100)
ax.set_ylim(0, 67.5)
ax.axis("off")

ax.text(50, 65.2, "EVENT HORIZON 002 — FACET + BUS RULINGS", ha="center",
        va="center", color="white", fontsize=23, fontweight="bold")
ax.text(50, 61.9, "Ruled by Brian, 2026-12-19 evening call  •  Paper only  •  Source OPEN (HOLD_SOURCE_OPEN)",
        ha="center", va="center", color="#9fb4c8", fontsize=12.5)

panels = [
    (2.5, 36.5, 46.0, 22.5, "#7fd4ff", "FACET 1 — MOUNT CONCEPT  [Brian direct]",
     ["FLAT facet, graded standoffs / adjusters",
      "Sagitta take-up 0.6–1.1 m absorbed by",
      "graded standoff + adjuster travel",
      "X ring 0.591 m  •  Y ring 0.696 m",
      "Bubble corners 1.114 m",
      "Curved / segmented: not adopted",
      "7. Mounts: 8 per facet  [Brian direct]",
      "   Corners + edge midpoints (grading)"]),
    (51.5, 36.5, 46.0, 22.5, "#7fd4ff", "FACET 2 — TOLERANCE CLASS  [Brian direct]",
     ["PRECISION  (over standard recommendation)",
      "Gap sigma 0.50 mm  •  99.7 pct 1.34 mm",
      "Worst case 1.7 mm  •  Tilt 0.005 deg",
      "Coarse fails (13.38 mm)",
      "Standard passed (5.14 mm), not chosen",
      "MC 200,000 samples/class, RSS within 2%"]),
    (2.5, 12.0, 46.0, 22.5, "#ffb347", "FACET 3 — MATERIAL  [Delegated: lightest that works]",
     ["CARBON COMPOSITE, 10 mm",
      "1.6 t per facet  •  32 t all 20 facets",
      "Sapphire 10 mm 79.6 t — rejected on mass",
      "Titanium 10 mm 88.6 t — rejected on mass",
      "Mount count ruled 8/facet (ruling 7);",
      "per-mount mass open, 0.8–8.0 t range",
      "3,504.3 t record total unchanged"]),
    (51.5, 12.0, 46.0, 22.5, "#ffb347", "BUS — 10 kV, 54.033 GW ledger (unchanged)",
     ["4. Clearing target: 1 ms  [Brian direct]",
      "   Feed 54.03 MJ/ms; stored 246–312 MJ",
      "   sustains fault 4.56–5.77 ms alone",
      "5. Dump as computed  [accepted rec.]",
      "   R = 1.851 mΩ, tau 9.11–11.54 ms,",
      "   peak 54.03 GW at bus voltage",
      "6. Arc: sealed segmented cells  [accepted]",
      "   Relief vented outward, fault isolated"]),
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

ax.text(50, 7.6, "Basis: facet tolerance package (tests 15/15)  •  bus fault/dump package (tests 23/23)",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 4.4, "Paper/simulation only — nothing ordered, fabricated or posted. Fabrication next, not done. No video; film held.",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 1.4, "Designs and rulings are Brian's; code by Muse under his orders, open source under his name.",
        ha="center", va="center", color="#5f7185", fontsize=10)

fig.savefig("CHEAT_SHEET_FACET_BUS_RULINGS_2026-12-19.png", facecolor="#101418")
print("saved")
