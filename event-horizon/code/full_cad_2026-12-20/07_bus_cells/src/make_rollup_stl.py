"""Roll-up STL: decimated instancing of the one-segment mesh (STEP remains authoritative).
The direct CadQuery tessellation of the 20-segment roll-up was 1.32 GB; this builds a
~25 MB visualisation STL by sampling the ASM_ONE_SEGMENT mesh and instancing it 20x,
plus the dump resistor mesh at the feed end. Segment lite/full difference: the sampled
mesh comes from the full one-segment assembly (fasteners included, decimated)."""
import os, sys
import numpy as np
from stl import mesh as stlmesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_PER_SEG = 22000

seg = stlmesh.Mesh.from_file(os.path.join(ROOT, "stl", "ASM_ONE_SEGMENT.stl"))
v = seg.vectors.astype(np.float64)
if len(v) > TARGET_PER_SEG:
    idx = np.linspace(0, len(v) - 1, TARGET_PER_SEG).astype(int)
    v = v[idx]
print("per-seg tris", len(v))
all_v = []
for i in range(20):
    w = v.copy(); w[:, :, 0] += i * 4600.0
    all_v.append(w)
dump = stlmesh.Mesh.from_file(os.path.join(ROOT, "stl", "BUS5_DUMP_RESISTOR.stl"))
dv = dump.vectors.astype(np.float64)
if len(dv) > 20000:
    idx = np.linspace(0, len(dv) - 1, 20000).astype(int)
    dv = dv[idx]
dv[:, :, 0] += -4500.0; dv[:, :, 2] += 140.0
all_v.append(dv)
V = np.concatenate(all_v)
out = stlmesh.Mesh(np.zeros(len(V), dtype=stlmesh.Mesh.dtype))
out.vectors = V
out.save(os.path.join(ROOT, "stl", "ASM_20_SEGMENT_ROLLUP.stl"))
print("rollup stl tris", len(V), "bytes", os.path.getsize(os.path.join(ROOT, "stl", "ASM_20_SEGMENT_ROLLUP.stl")))
