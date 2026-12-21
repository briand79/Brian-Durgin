import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(13, 6.5))
fig.patch.set_facecolor("#101418")
for ax in axes.flat:
    ax.set_facecolor("#181d23")
    ax.tick_params(colors="white")
    ax.title.set_color("white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    for spine in ax.spines.values():
        spine.set_color("#3a4552")

ax = axes[0]
labels = ["EM 0.5", "EM 0.9", "EM 0.99", "grav 0.5", "grav 0.9", "grav 0.99"]
vals = [0.0404, 1.4451, 4.0685, 0.0121, 6.5093, 57.2799]
colors = ["#ffb347"] * 3 + ["#7fd4ff"] * 3
ax.bar(labels, vals, color=colors)
ax.set_ylabel("peak Z (per cent, reflection)")
ax.set_title("WB-6 Kerr superradiance peaks: Z>0 only in 0<w<m*Omega_H", fontsize=11)
ax.tick_params(axis="x", rotation=20)
for i, v in enumerate(vals):
    ax.text(i, v + 1.2, ("%.2f" % v) if v < 10 else ("%.1f" % v), color="white", ha="center", fontsize=9)

ax = axes[1]
ax.axis("off")
lines = [
    "WB-6 KERR EXTENSION - ADOPTED",
    "Brian ruling 2026-12-19 19:45 CST",
    "",
    "Superradiance peaks at a/M = 0.99:",
    "EM l=m=1  Z = +4.07 pct (omega 0.400)",
    "grav l=m=2 Z = +57.3 pct reflection",
    "             +54.5 pct flux",
    "At a/M = 0.90: EM +1.445 pct, grav +6.51 pct",
    "Z > 0 only inside 0 < omega < m*Omega_H",
    "",
    "Kerr tails, scalar l=m=1 (200-400M):",
    "a/M = 0    slope -5.29 (Price -5 recovered)",
    "a/M = 0.50 slope -4.92",
    "a/M = 0.90 / 0.99: NO exponent claimed",
    "",
    "Folded into the WB-6 block in the master",
    "file, in place, one block. WB-001 untouched.",
    "Bus results are NOT part of WB-6.",
    "",
    "Superradiance = rotational energy only.",
    "NOT a negative-energy source.",
    "Source gap unchanged. HOLD_SOURCE_OPEN.",
    "Paper/simulation only. Nothing posted.",
]
ax.text(0.02, 0.98, "\n".join(lines), color="white", fontsize=12, va="top", family="monospace")
fig.tight_layout()
fig.savefig("CHEAT_SHEET_WB6_KERR_EXTENSION_2026-12-19.png", dpi=150, facecolor=fig.get_facecolor())
