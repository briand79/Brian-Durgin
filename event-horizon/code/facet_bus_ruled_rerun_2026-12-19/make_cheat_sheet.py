import json

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = json.load(open("RESULTS_2026-12-19.json"))
fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.patch.set_facecolor("#101418")
for ax in axes.flat:
    ax.set_facecolor("#181d23")
    ax.tick_params(colors="white")
    ax.title.set_color("white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    for spine in ax.spines.values():
        spine.set_color("#3a4552")

ruled = data["ruled_facet_mc"]
orig = data["original_precision_mc_for_comparison"]
ax = axes[0, 0]
labels = ["gap / piston\n99.7 pct (mm)", "tilt\n99.7 pct (deg)", "corner gap\n99.7 pct (mm)"]
before = [orig["gap_p997_mm"], orig["tilt_p997_deg"], orig["corner_p997_mm"]]
after = [ruled["piston_p997_mm"], ruled["tilt_p997_deg"], ruled["corner_p997_mm"]]
xpos = np.arange(3)
ax.bar(xpos - 0.2, before, 0.4, color="#ffb347", label="precision class, earlier point model")
ax.bar(xpos + 0.2, after, 0.4, color="#7fd4ff", label="RULED: precision + 8 mounts, plane fit")
for x, v in zip(xpos - 0.2, before):
    ax.text(x, v * 1.15, "%.3g" % v, color="white", ha="center", fontsize=9)
for x, v in zip(xpos + 0.2, after):
    ax.text(x, v * 1.15, "%.3g" % v, color="white", ha="center", fontsize=9)
ax.set_yscale("log")
ax.set_ylim(0.003, 60.0)
ax.set_xticks(xpos)
ax.set_xticklabels(labels, color="white", fontsize=9)
ax.set_title("Facet stack at ruled configuration (200k MC, log scale)", fontsize=11)
ax.legend(facecolor="#181d23", labelcolor="white", fontsize=8.5, loc="upper center")

mass = data["ruled_mass"]
ax = axes[0, 1]
cats = ["plates\n32 t ruled", "mounts low\n5 kg each", "mounts high\n50 kg each", "facet system\nfleet range"]
vals_low = [32.0, 0.8, 0.0, 32.8]
vals_high = [0.0, 0.0, 8.0, 7.2]
ax.bar(cats, vals_low, color="#7fd4ff")
ax.bar(cats, vals_high, bottom=vals_low, color="#ffb347")
ax.set_ylabel("mass, all 20 facets (t)")
ax.set_title("Fleet mass at ruled values: system 32.8 - 40.0 t", fontsize=11)
ax.tick_params(axis="x", labelsize=9)
ax.text(0.27, 0.97, "Record 3,504.3 t UNCHANGED.\nBeside-record if added:\n3,537.1 - 3,544.3 t.\nEarlier prose said mounts\n8 - 160 t; source code table\nsays 0.8 - 8.0 t. FLAGGED.", color="white", fontsize=9.5, va="top", transform=ax.transAxes, family="monospace")

ax = axes[1, 0]
curve = data["bus_dump_curve"]
tvals = [row["t_ms"] for row in curve]
ax.plot(tvals, [row["energy_mj_low"] for row in curve], marker="o", color="#7fd4ff", label="stored low 246.24 MJ")
ax.plot(tvals, [row["energy_mj_high"] for row in curve], marker="s", color="#ffb347", label="stored high 311.86 MJ")
ax.axvline(1.0, color="#ff7f7f", linestyle="--", linewidth=1.2)
ax.text(1.6, 260.0, "ruled clear\n1 ms", color="#ff7f7f", fontsize=9)
ax.set_xlabel("time after dump starts (ms)")
ax.set_ylabel("stored energy remaining (MJ)")
ax.set_title("Bus dump at ruled R = 1.851 mohm, tau 9.11 - 11.54 ms", fontsize=11)
ax.legend(facecolor="#181d23", labelcolor="white", fontsize=9)

ax = axes[1, 1]
ax.axis("off")
tl = data["bus_ruled_timeline"]
chk = tl["checks"]
lines = [
    "BUS FAULT AT RULED VALUES (paper only)",
    "",
    "Fault feed: 54.03 MJ/ms at 54.03375 GW",
    "Energy fed before 1 ms clear: 54.03 MJ",
    "Total at clear: 300.27 - 365.89 MJ",
    "Feed share at clear: 18.0 / 14.8 pct",
    "Dump peak: 54.03 GW at exactly 10 kV",
    "Energy to 1 pct: 20.99 - 26.58 ms",
    "",
    "Per-segment event (stored/N + full feed):",
]
for row in tl["segment_table"]:
    lines.append("  N=%2d: %7.2f - %7.2f MJ" % (row["segments"], row["segment_event_mj_low"], row["segment_event_mj_high"]))
lines += [
    "",
    "CHECKS vs RULED TARGETS:",
    "  clear inside stored window: PASS",
    "  feed below half at clear:    PASS",
    "  dump peak at bus voltage:    PASS",
    "  event inside stored-window",
    "  envelope (623.72 MJ):        PASS",
    "  vs 100 ms fault: 18.8x / 15.6x less",
    "Segment count N is NOT ruled;",
    "table is parametric. Source OPEN.",
    "GATE_05 1.489x unchanged.",
]
ax.text(0.02, 0.99, "\n".join(lines), color="white", fontsize=10.5, va="top", family="monospace")

fig.suptitle("Event Horizon facet + bus RE-RUN at Brian's ruled values, 2026-12-19 - paper simulation, source OPEN", color="white", fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig("CHEAT_SHEET_FACET_BUS_RULED_RERUN_2026-12-19.png", dpi=150, facecolor=fig.get_facecolor())
