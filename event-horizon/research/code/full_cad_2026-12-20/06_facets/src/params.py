"""Subsystem 06 - FACETS x20 - parameters.

RECORD (facet package 2026-12-19: FACET_C / FACET_TOLERANCE /
FACET_BUS_RULINGS / FACET_BUS_RULED_RERUN):
  facet 10.0 m square, 100 m2, FLAT facet, carbon composite plate 10 mm,
  density 1600 kg/m3 -> plate 1.6 t/facet, 32.0 t fleet (20 facets).
  20 facets total (10/ring X + 10/ring Y), total area 2,000 m2.
  8 mounts per facet, layout corners + edge midpoints, 160 mounts fleet.
  Mount unit mass PARAMETRIC 5-50 kg (record, unresolved) ->
  mount fleet 0.8-8.0 t, facet system fleet 32.8-40.0 t.
  Precision tolerances: mount 0.5, flatness 0.3, seat 0.5, thermal 0.4 mm;
  gap sigma 0.50 mm, piston 99.7 pct 1.09 mm (ruled rerun MC).
  Bubble radius 23.0 m (46 m bubble, engine only).
  Graded standoffs: flat facet against curved bubble - take-up from the
  facet geometry package (bubble edge sagitta 0.550 m, corner 1.114 m
  at the plate corners).
"""
import math

RHO = {"carbon": 1600.0, "steel": 7850.0, "alu": 2700.0,
       "silicone": 1100.0, "ti": 4430.0}

# ---- record ----
SIDE = 10000.0          # facet side mm (10.0 m, Facet C)
PLATE_T = 10.0          # carbon composite plate thickness mm (record)
N_FACETS = 20
MOUNTS_PER_FACET = 8
BUBBLE_R = 23000.0      # 46 m bubble (record)
PLATE_RHO = 1600.0      # carbon composite (record, ruled rerun)
PLATE_RECORD_T_FLEET = 32.0
MOUNT_UNIT_PARAMETRIC_KG = (5.0, 50.0)   # record - unresolved, keep parametric

# ---- graded standoff geometry (derived from record bubble radius) ----
MOUNT_INSET = 400.0                     # DEFAULT: mount centre inset from plate edge
MOUNT_XY = SIDE / 2 - MOUNT_INSET       # 4600 mm
BASE_STANDOFF = 250.0                   # DEFAULT: centre-plane seat offset
def sag(r_mm):
    return BUBBLE_R - math.sqrt(BUBBLE_R ** 2 - r_mm ** 2)
R_EDGE = MOUNT_XY                       # edge-mid mount radial distance
R_CORNER = math.hypot(MOUNT_XY, MOUNT_XY)
STANDOFF_EDGE = BASE_STANDOFF + sag(R_EDGE)      # 716.1 mm
STANDOFF_CORNER = BASE_STANDOFF + sag(R_CORNER)  # 1187.4 mm

# ---- stated defaults (flagged in report; Brian may rule) ----
D = {
    "laminate": (3.0, 4.0, 3.0),   # skin/core/skin mm, sums to record 10 mm
    "edge_band_w": 100.0,          # edge close-out band width
    "corner_chamfer": 150.0,       # plate corner chamfer leg
    "seal_groove_w": 26.0, "seal_groove_d": 6.0, "seal_inset": 60.0,
    "seal_cord_w": 24.0, "seal_cord_h": 12.0,   # 6 mm proud of groove
    "mount_hole_d": 22.0,          # M20 clearance in plate
    "mount_hole_pitch": 180.0,     # 4 holes per mount top pad, square pitch
    "foot": (280.0, 280.0, 14.0),  # ring-side foot pad (alu)
    "foot_boss_d": 130.0, "foot_boss_h": 26.0,
    "rod_d": 48.0,                 # M48 adjuster rod, pitch 12 modelled thread
    "thread_pitch": 12.0, "thread_ridge_r": 2.6,
    "nut_af": 75.0, "nut_h": 42.0,         # M48 hex nut across-flats / height
    "sleeve_od": 104.0, "sleeve_id": 92.0,  # aluminium guide sleeve
    "top_pad": (320.0, 320.0, 16.0),
    "sph_washer_od": 96.0, "sph_washer_h": 14.0,
    "anchor_bolt": 20.0,           # M20 foot anchors + top-pad bolts
    "clamp_bar": (1400.0, 90.0, 10.0), "clamp_bolt": 16.0,  # M16 seam clamps
    "splice": (500.0, 500.0, 12.0), "splice_bolt": 20.0,    # M20 corner splice
}
MOUNT_POSITIONS = [  # (x, y, grade)  corners + edge midpoints (record layout)
    ( MOUNT_XY,  MOUNT_XY, "CORNER"), (-MOUNT_XY,  MOUNT_XY, "CORNER"),
    ( MOUNT_XY, -MOUNT_XY, "CORNER"), (-MOUNT_XY, -MOUNT_XY, "CORNER"),
    ( MOUNT_XY, 0.0, "EDGE"), (-MOUNT_XY, 0.0, "EDGE"),
    (0.0,  MOUNT_XY, "EDGE"), (0.0, -MOUNT_XY, "EDGE"),
]
