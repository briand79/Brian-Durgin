import os, sys, glob
prior_src = os.environ.get(
    "EVENT_HORIZON_CAD_PRIOR_SRC",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prior", "src"),
)
if os.path.isdir(prior_src):
    sys.path.insert(0, prior_src)
import importlib.util
prior_renders = os.path.join(prior_src, "renders.py")
spec = importlib.util.spec_from_file_location("prior_renders", prior_renders)
# prior renders.py renders on import with its own ROOT; instead copy its function:
import numpy as np, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from stl import mesh as stlmesh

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
    base = np.array([0.78, 0.66, 0.38])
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
    ax.set_title(title, color="#e8c96a", fontsize=13)
    fig.savefig(out_png, dpi=110, facecolor="#101018", bbox_inches="tight")
    plt.close(fig)
    print("render", out_png)

os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
CROPS = {
    "SUBASSY_FULL_SPINE_32_BAYS": (np.array([9000, -3500, 9000]), np.array([17500, 3500, 17500])),
}
for stl_p in sorted(glob.glob(os.path.join(ROOT, "stl", "*.stl"))):
    name = os.path.basename(stl_p)[:-4]
    render(stl_p, os.path.join(ROOT, "renders", "RENDER_" + name + ".png"),
           "EVENT HORIZON 002 - SPINE - " + name.replace("_", " "),
           crop=CROPS.get(name))
    if name == "SUBASSY_FULL_SPINE_32_BAYS":
        render(stl_p, os.path.join(ROOT, "renders", "RENDER_SUBASSY_FULL_SPINE_FULL_VIEW.png"),
               "EVENT HORIZON 002 - SPINE - FULL 32-BAY RING", max_tri=60000)
print("renders done")
