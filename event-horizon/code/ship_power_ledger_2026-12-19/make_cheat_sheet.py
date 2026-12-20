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

ax.text(50, 69.8, "EVENT HORIZON — SHIP POWER LEDGER", ha="center",
        va="center", color="white", fontsize=23, fontweight="bold")
ax.text(50, 66.4, "Ruling R4 build (20:19 CST) + Path A carve-out ruled by Brian 20:27 CST  •  Paper only  •  Source OPEN",
        ha="center", va="center", color="#9fb4c8", fontsize=12.5)

panels = [
    (2.5, 41.0, 46.0, 22.5, "#7fd4ff", "SUPPLY — RECORD",
     ["10 kV bus ledger, unchanged",
      "Fusion core feed: 34.700 GW",
      "Crystal feeds 20 x 0.9667: 19.334 GW",
      "Total: 54.034 GW (5,403.375 kA)",
      "Unallocated remainder: 0.000 GW",
      "Waste allowance: 5.403 GW (10%)",
      "Radiator: 51,061 m2 radiating =",
      "25,530 m2 two-face panels (R3)"]),
    (51.5, 41.0, 46.0, 22.5, "#7fd4ff", "SHIP LINES — PAPER ALLOCATIONS",
     ["S1 Life support/crew: 0.010 GW",
      "(10 kW x 1,000 crew basis)",
      "S2 Plasma drive: 5.000 GW",
      "(design point, ~9.3% of ledger)",
      "S3 Propulsion-adjacent: 0.100 GW",
      "(2% of drive line)",
      "S4 Controls/computing: 0.005 GW",
      "Ship total: 5.115 GW = 9.47%"]),
    (2.5, 15.5, 46.0, 22.5, "#8dff9a", "BALANCE — CLOSED BY PATH A CARVE-OUT (RULED)",
     ["Supply = demand = 54.034 GW",
      "Ship carve-out block: 5.115 GW",
      "Engine lines: 48.919 GW combined",
      "Bus total unchanged: 54.034 GW, 10 kV",
      "Fault record stands (N = 20, 1 ms)",
      "Path B tap: NOT adopted",
      "Split across engine lines: not named",
      "(proportional shown as choice only)"]),
    (51.5, 15.5, 46.0, 22.5, "#ffb347", "THRUST — DERIVED ESTIMATE ONLY",
     ["NOT of record — no rating entered",
      "Exhaust of record: 1.384e6 m/s,",
      "1.44 N per MW (check 2/ve = 1.445)",
      "At 5.000 GW drive allocation:",
      "eta 1.00: 7,200 N, 4.10 m/s per day",
      "eta 0.50: 3,600 N, 2.05 m/s per day",
      "12,000 t propellant: ~73 yr at eta 1",
      "Bus fault record unchanged (N = 20)"]),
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
        ax.text(x + 2.0, y + h - start - i * step, line, color="#e8eef4",
                fontsize=11.5, va="center")

ax.text(50, 8.2, "Allocations are paper allowances with stated bases — never record figures.  Fuel ledger separate (DT addendum package).",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)
ax.text(50, 5.2, "Tests 21/21 PASS (this package only)  •  Nothing fabricated, ordered, deployed or posted  •  Film held",
        ha="center", va="center", color="#9fb4c8", fontsize=11.5)

fig.savefig("CHEAT_SHEET_SHIP_POWER_LEDGER_2026-12-19.png", facecolor=fig.get_facecolor())
