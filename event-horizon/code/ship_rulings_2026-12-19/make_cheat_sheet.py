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

ax.text(50, 69.8, "EVENT HORIZON — SHIP RULINGS", ha="center",
        va="center", color="white", fontsize=23, fontweight="bold")
ax.text(50, 66.4, "Ruled by Brian, 2026-12-19 evening, second call  •  Paper only  •  Source OPEN (HOLD_SOURCE_OPEN)",
        ha="center", va="center", color="#9fb4c8", fontsize=12.5)

panels = [
    (2.5, 41.0, 46.0, 22.5, "#7fd4ff", "1 — BUS SEGMENTS  [Brian direct]",
     ["N = 20 segments, one per crystal feed",
      "Per-segment fault at ruled 1 ms clear:",
      "66.35–69.63 MJ",
      "Sealed segmented containment",
      "now has its segment count"]),
    (51.5, 41.0, 46.0, 22.5, "#7fd4ff", "2A — TRITIUM: BREEDING BLANKET  [Brian direct]",
     ["Ship breeding blanket ADOPTED",
      "Carry-as-stores ruling (2) superseded",
      "Breeds tritium from lithium once running",
      "Startup inventory still carried",
      "TBR > 1 is a design target —",
      "not yet computed; study separate",
      "Burn: T 5.325 kg/day, D 3.556 kg/day"]),
    (2.5, 15.5, 46.0, 22.5, "#ffb347", "3 — SHIELDING  [Brian direct]",
     ["LAYERED SHADOW SHIELD",
      "Layer 1: breeding blanket",
      "Layer 2: hydrogen-rich moderation",
      "Layer 3: dense gamma layer",
      "Crew inside the shadow; distance helps",
      "Need: ~12.89 orders at 100 m",
      "Layer 2/3 sizing follows blanket study"]),
    (51.5, 15.5, 46.0, 22.5, "#ffb347", "4 + 5 — INTEGRATION / GATE_05",
     ["4. Ship integration: KEPT OPEN",
      "   46 m bubble, engine only, stands",
      "   Not ruled permanent; no",
      "   ship-in-bubble claim",
      "5. GATE_05: 1.489x KEPT as record",
      "   Clears the 1.39 floor",
      "   1.50 target closed, not pursued",
      "   No redesign ordered"]),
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

ax.text(50, 10.6, "Bus 10 kV record  •  Ledger 54.033 GW  •  Known mass 3,504.3 t — all unchanged",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 7.4, "Paper/simulation only — nothing ordered, fabricated or posted. Blanket TBR not yet computed. No video; film held.",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 4.2, "Designs and rulings are Brian's; code by Muse under his orders, open source under his name.",
        ha="center", va="center", color="#5f7185", fontsize=10)

fig.savefig("CHEAT_SHEET_SHIP_RULINGS_2026-12-19.png", facecolor="#101418")
print("saved")
