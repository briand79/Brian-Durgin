import os, sys, glob
prior_src = os.environ.get(
    "EVENT_HORIZON_CAD_PRIOR_SRC",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prior", "src"),
)
if os.path.isdir(prior_src):
    sys.path.insert(0, prior_src)
# reuse prior package renderer (numpy-stl painter) verbatim in behaviour
import importlib.util
spec = importlib.util.spec_from_file_location("prior_renders", "/tmp/_no_render_exec.py")
import numpy as np
from stl import mesh as stlmesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def render(stl_path, out_png, title, max_tri=70000, crop=None):
    m = stlmesh.Mesh.from_file(stl_path)
    v = m.vectors.astype(float)
    if crop is not None:
        cen = v.mean(axis=1)
        keep = np.all((cen >= crop[0]) & (cen <= crop[1]), axis=1)
        v = v[keep]
    if len(v) > max_tri:
        idx = np.linspace(0, len(v) - 1, max_tri).astype(int); v = v[idx]
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True); ln[ln == 0] = 1; n = n / ln
    light = np.array([0.45, 0.35, 0.82]); light /= np.linalg.norm(light)
    shade = 0.30 + 0.70 * np.clip(n @ light, 0, 1)
    base = np.array([0.80, 0.66, 0.34])
    colors = np.clip(base[None, :] * shade[:, None], 0, 1)
    el, az = math.radians(24), math.radians(-50)
    view = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    order = np.argsort(v.mean(axis=1) @ view); v, colors = v[order], colors[order]
    fig = plt.figure(figsize=(9, 7), facecolor="#101018")
    ax = fig.add_subplot(111, projection="3d", facecolor="#101018")
    ax.add_collection3d(Poly3DCollection(v, facecolors=colors, edgecolors="none"))
    allp = v.reshape(-1, 3); c = allp.mean(axis=0); span = (allp.max(axis=0) - allp.min(axis=0)).max() / 2
    ax.set_xlim(c[0] - span, c[0] + span); ax.set_ylim(c[1] - span, c[1] + span); ax.set_zlim(c[2] - span, c[2] + span)
    try: ax.set_box_aspect((1, 1, 1))
    except Exception: pass
    ax.view_init(elev=24, azim=-50); ax.set_axis_off()
    ax.set_title(title, color="#e8c96a", fontsize=13)
    fig.savefig(out_png, dpi=110, facecolor="#101018", bbox_inches="tight")
    plt.close(fig); print("render", out_png)

os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
jobs = [
    ("GR1_SEGMENT_X", None), ("GR1_SEGMENT_Y", None),
    ("GR2_SPLICE_KIT_X", None),
    ("GR3_TRACK_STRIP_FULL_X", None),
    ("GR4_BALL_COMPLEMENT_X", None),
    ("RING_X_ASSEMBLY", (np.array([12000, -4500, -4500]), np.array([24500, 4500, 4500]))),
    ("GOLD_PAIR_ASSEMBLY", None),
]
for name, crop in jobs:
    render(os.path.join(ROOT, "stl", name + ".stl"),
           os.path.join(ROOT, "renders", "RENDER_" + name + ".png"),
           "EVENT HORIZON 002 - GOLD RINGS - " + name.replace("_", " ") + (" (STATION CROP)" if crop else ""), crop=crop)
print("renders done")
