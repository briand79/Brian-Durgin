import json

import numpy as np
import matplotlib
matplotlib.use(u"Agg")
import matplotlib.pyplot as plt

data = json.load(open(u"RESULTS_2026-12-19.json"))
fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.patch.set_facecolor(u"#101418")
for ax in axes.flat:
    ax.set_facecolor(u"#181d23")
    ax.tick_params(colors=u"white")
    ax.title.set_color(u"white")
    ax.xaxis.label.set_color(u"white")
    ax.yaxis.label.set_color(u"white")
    for spine in ax.spines.values():
        spine.set_color(u"#3a4552")

ax = axes[0, 0]
gap = np.array(data[u"gap_map_bubble"][u"gap_m"])
axis = np.array(data[u"gap_map_bubble"][u"axis_m"])
img = ax.imshow(gap, extent=[axis[0], axis[-1], axis[0], axis[-1]], origin=u"lower", cmap=u"viridis")
ax.set_xlabel(u"facet x (m)")
ax.set_ylabel(u"facet y (m)")
ax.set_title(u"Gap map: flat 10 m facet on 46 m bubble sphere (m)", fontsize=11)
bar = fig.colorbar(img, ax=ax)
bar.ax.tick_params(colors=u"white")
bar.set_label(u"gap (m)", color=u"white")

ax = axes[0, 1]
names = [u"ring_x", u"ring_y", u"bubble"]
labels = [u"X ring\nR 21.43 m", u"Y ring\nR 18.31 m", u"Bubble\nR 23 m"]
edges = [data[u"takeup"][n][u"edge_sagitta_m"] for n in names]
corners = [data[u"takeup"][n][u"corner_sagitta_sphere_m"] for n in names]
xpos = np.arange(3)
ax.bar(xpos - 0.2, edges, 0.4, color=u"#7fd4ff", label=u"edge midpoint")
ax.bar(xpos + 0.2, corners, 0.4, color=u"#ffb347", label=u"corner (sphere)")
ax.set_xticks(xpos)
ax.set_xticklabels(labels, color=u"white", fontsize=9)
ax.set_ylabel(u"sagitta (m)")
ax.set_title(u"Mount take-up: flat facet vs curved surface", fontsize=11)
ax.legend(facecolor=u"#181d23", labelcolor=u"white")

ax = axes[1, 0]
classes = [u"coarse", u"standard", u"precision"]
p997 = [data[u"tolerance_mc"][c][u"gap_p997_mm"] for c in classes]
worst = [data[u"tolerance_mc"][c][u"gap_worst_case_mm"] for c in classes]
xpos = np.arange(3)
ax.bar(xpos - 0.2, p997, 0.4, color=u"#7fd4ff", label=u"gap 99.7 pct (mm)")
ax.bar(xpos + 0.2, worst, 0.4, color=u"#ff7f7f", label=u"worst case stack (mm)")
ax.axhline(10.0, color=u"white", linewidth=1.0, linestyle=u"--")
ax.set_xticks(xpos)
ax.set_xticklabels([c.capitalize() for c in classes], color=u"white")
ax.set_ylabel(u"residual gap (mm)")
ax.set_title(u"Tolerance classes vs paper criterion 10 mm (dashed)", fontsize=11)
ax.legend(facecolor=u"#181d23", labelcolor=u"white", fontsize=9)

ax = axes[1, 1]
rows = [r for r in data[u"mass_plate_table"] if r[u"material"] in (u"sapphire", u"carbon_composite", u"titanium")]
for material, color in ((u"carbon_composite", u"#7fd4ff"), (u"sapphire", u"#ffb347"), (u"titanium", u"#ff7f7f")):
    sel = [r for r in rows if r[u"material"] == material]
    ax.plot([1000.0 * r[u"thickness_m"] for r in sel], [r[u"plate_t_all_20"] for r in sel], marker=u"o", color=color, label=material.replace(u"_", u" "))
ax.set_xlabel(u"plate thickness (mm)")
ax.set_ylabel(u"plate mass, all 20 facets (t)")
ax.set_title(u"Facet plate mass: parametric only, NOT in 3,504.3 t record", fontsize=11)
ax.legend(facecolor=u"#181d23", labelcolor=u"white", fontsize=9)

fig.suptitle(u"Event Horizon Facet C: mounts, tolerances, sagitta — paper simulation, source OPEN", color=u"white", fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig(u"CHEAT_SHEET_FACET_TOLERANCE_2026-12-19.png", dpi=150, facecolor=fig.get_facecolor())
