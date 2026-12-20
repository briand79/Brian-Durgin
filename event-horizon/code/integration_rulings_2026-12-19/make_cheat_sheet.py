import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig = plt.figure(figsize=(13.33, 10.67), dpi=150)
fig.patch.set_facecolor("#101418")
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100)
ax.set_ylim(0, 80)
ax.axis("off")

ax.text(50, 77.5, "EVENT HORIZON — INTEGRATION RULINGS", ha="center",
        va="center", color="white", fontsize=22, fontweight="bold")
ax.text(50, 74.0, "Ruled by Brian, 2026-12-19 evening, third call  •  Paper only  •  Source OPEN (HOLD_SOURCE_OPEN)",
        ha="center", va="center", color="#9fb4c8", fontsize=12.5)

panels = [
    (2.5, 54.0, 46.0, 17.5, "#7fd4ff", "R1 — BUBBLE CENTRE  [Brian direct]",
     ["Centre CONFIRMED — 3/4 station",
      "Bubble spans 220.08–266.08 m",
      "from the bow, centred on engine",
      "Supersedes stern-plane scenarios"]),
    (51.5, 54.0, 46.0, 17.5, "#7fd4ff", "R2 — CREW SHIELD LINE  [Brian direct]",
     ["Crew forward of the shield line",
      "Crew plane 81.03 m from core",
      "Attenuation 13.07 orders there",
      "12.12 orders at the bridge",
      "(20 mSv/yr target basis)"]),
    (2.5, 34.5, 46.0, 17.5, "#ffb347", "R3 — RADIATOR AREA  [Brian direct]",
     ["Record figure = RADIATING area",
      "51,060 m² (10% waste, ε 0.90,",
      "1200 K)",
      "Two-face panels: physical panel",
      "area is half the radiating figure"]),
    (51.5, 34.5, 46.0, 17.5, "#ffb347", "R4 — SHIP POWER LEDGER  [Brian direct]",
     ["Explicit ledger lines RULED",
      "Ship systems incl. plasma drive",
      "Ledger build follows under R4",
      "Thrust figure only once the",
      "drive power line exists"]),
]

for x, y, w, h, edge, title, lines in panels:
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                         linewidth=1.6, edgecolor=edge, facecolor="#181d23")
    ax.add_patch(box)
    ax.text(x + 2.0, y + h - 2.6, title, color=edge, fontsize=12.5,
            fontweight="bold", va="center")
    for i, line in enumerate(lines):
        ax.text(x + 2.0, y + h - 5.9 - i * 2.5, line, color="white",
                fontsize=11.5, va="center")

box = FancyBboxPatch((2.5, 17.0), 95.0, 15.5, boxstyle="round,pad=0.6,rounding_size=1.2",
                     linewidth=1.6, edgecolor="#8be08b", facecolor="#181d23")
ax.add_patch(box)
ax.text(4.5, 29.9, "R5 — SHIP SPIN RATE  [Brian direct]", color="#8be08b", fontsize=12.5,
        fontweight="bold", va="center")
ax.text(4.5, 26.6, "Ship spin rate = ZERO — the ship does not spin by design", color="white",
        fontsize=11.5, va="center")
ax.text(4.5, 24.1, "Engine gyro 0.50/0.50 RPM spin/precession is the machine's, not the ship's", color="white",
        fontsize=11.5, va="center")
ax.text(4.5, 21.6, "Gyro coupling closes as a mount-load item only", color="white",
        fontsize=11.5, va="center")

ax.text(50, 12.5, "Integration NOT closed — thrust gap + R4 ledger build remain  •  Engine 3,504.3 t  •  Ship 151,696 t — unchanged",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 8.8, "Paper/simulation only — nothing ordered, fabricated or posted. No video; film held.",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 5.2, "Designs and rulings are Brian's; code by Muse under his orders, open source under his name.",
        ha="center", va="center", color="#5f7185", fontsize=10)

fig.savefig("CHEAT_SHEET_INTEGRATION_RULINGS_2026-12-19.png", facecolor="#101418")
print("saved")
