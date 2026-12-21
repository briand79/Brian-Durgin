import os, sys, glob, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from stl import mesh as stlmesh

# Renderer adapted from EVENT_HORIZON_CAD_SOLIDS_2026-12-20/src/renders.py (same toolchain)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ELEV, AZIM = 24, -50

def render(stl_path, out_png, title, max_tri=90000, crop=None):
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
    base = np.array([0.72, 0.42, 0.24])   # copper tone
    colors = np.clip(base[None, :] * shade[:, None], 0, 1)
    el, az = math.radians(ELEV), math.radians(AZIM)
    view = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    depth = v.mean(axis=1) @ view
    order = np.argsort(depth)
    v, colors = v[order], colors[order]
    fig = plt.figure(figsize=(9, 7), facecolor="#101018")
    ax = fig.add_subplot(111, projection="3d", facecolor="#101018")
    ax.add_collection3d(Poly3DCollection(v, facecolors=colors, edgecolors="none"))
    allp = v.reshape(-1, 3)
    c = allp.mean(axis=0); span = (allp.max(axis=0) - allp.min(axis=0)).max() / 2
    ax.set_xlim(c[0] - span, c[0] + span); ax.set_ylim(c[1] - span, c[1] + span); ax.set_zlim(c[2] - span, c[2] + span)
    try:
        ax.set_box_aspect((1, 1, 1))
    except Exception:
        pass
    ax.view_init(elev=ELEV, azim=AZIM)
    ax.set_axis_off()
    ax.set_title(title, color="#e8a06a", fontsize=13)
    fig.savefig(out_png, dpi=110, facecolor="#101018", bbox_inches="tight")
    plt.close(fig)
    print("render", out_png)

os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
for stl_p in sorted(glob.glob(os.path.join(ROOT, "stl", "*.stl"))):
    name = os.path.basename(stl_p)[:-4]
    crop = None
    if name == "Z_SUBASSEMBLY_SEGMENT_STATION":
        crop = (np.array([10200, -2600, -1100]), np.array([14200, 2600, 1100]))
    render(stl_p, os.path.join(ROOT, "renders", "RENDER_" + name + ".png"),
           "EVENT HORIZON 002 - COPPER Z - " + name.replace("_", " ") +
           (" (STATION CROP)" if crop else ""), crop=crop)
print("renders done")
