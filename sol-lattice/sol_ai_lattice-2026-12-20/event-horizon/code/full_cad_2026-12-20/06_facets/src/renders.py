import os, sys, glob, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from stl import mesh as stlmesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)

def render(stl_path, out_png, title, base=(0.62, 0.68, 0.74), max_tri=60000, crop=None):
    m = stlmesh.Mesh.from_file(stl_path)
    v = m.vectors.astype(float)
    if crop is not None:
        cen = v.mean(axis=1)
        keep = np.all((cen >= crop[0]) & (cen <= crop[1]), axis=1)
        v = v[keep]
    if len(v) > max_tri:
        idx = np.linspace(0, len(v) - 1, max_tri).astype(int)
        v = v[idx]
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True); ln[ln == 0] = 1
    n = n / ln
    light = np.array([0.45, 0.35, 0.82]); light /= np.linalg.norm(light)
    shade = 0.30 + 0.70 * np.clip(n @ light, 0, 1)
    colors = np.clip(np.array(base)[None, :] * shade[:, None], 0, 1)
    el, az = math.radians(24), math.radians(-50)
    view = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    order = np.argsort(v.mean(axis=1) @ view)
    v, colors = v[order], colors[order]
    fig = plt.figure(figsize=(9, 7), facecolor="#101018")
    ax = fig.add_subplot(111, projection="3d", facecolor="#101018")
    ax.add_collection3d(Poly3DCollection(v, facecolors=colors, edgecolors="none"))
    allp = v.reshape(-1, 3)
    c = allp.mean(axis=0); span = (allp.max(axis=0) - allp.min(axis=0)).max() / 2
    ax.set_xlim(c[0] - span, c[0] + span); ax.set_ylim(c[1] - span, c[1] + span); ax.set_zlim(c[2] - span, c[2] + span)
    try: ax.set_box_aspect((1, 1, 1))
    except Exception: pass
    ax.view_init(elev=24, azim=-50); ax.set_axis_off()
    ax.set_title(title, color="#e8e8e8", fontsize=13)
    fig.savefig(out_png, dpi=110, facecolor="#101018", bbox_inches="tight")
    plt.close(fig); print("render", out_png)

jobs = [
    ("F1_FACET_PLATE_LAMINATE", None, (0.25, 0.28, 0.32)),
    ("F2_EDGE_SEAL", None, (0.35, 0.75, 0.4)),
    ("F3_ADJUSTER_EDGE", None, (0.7, 0.72, 0.76)),
    ("F3_ADJUSTER_CORNER", None, (0.7, 0.72, 0.76)),
    ("F6_SEAM_CLAMP_BAR", None, (0.7, 0.72, 0.76)),
    ("F7_CORNER_SPLICE_PLATE", None, (0.7, 0.72, 0.76)),
    ("ASSEMBLY_ONE_FACET", None, (0.55, 0.6, 0.66)),
    # assembly corner crop: shows corner adjuster + splice + seal at full detail
    ("ASSEMBLY_ONE_FACET", (np.array([3800, 3800, -1500]), np.array([5800, 5800, 300])), (0.55, 0.6, 0.66)),
]
for name, crop, base in jobs:
    suffix = "_CORNER_CROP" if crop is not None else ""
    render(os.path.join(ROOT, "stl", name + ".stl"),
           os.path.join(ROOT, "renders", "RENDER_" + name + suffix + ".png"),
           "EVENT HORIZON FACETS - " + name.replace("_", " ") + (" (CORNER CROP)" if crop else ""),
           base=base, crop=crop)
print("renders done")
