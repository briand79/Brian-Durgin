import math

MM = 1.0
RHO = {"brass": 8500.0, "steel": 7850.0, "hardened_steel": 7850.0,
       "si3n4": 3200.0, "cable_cu": 4500.0, "copper": 8960.0}

# ---- record values ----
GOLD_X_R = 21430.0        # centreline radius mm (Dia 42.86 m)
GOLD_Y_R = 18305.0        # Dia 36.61 m
BRASS_R = 14955.0         # Dia 29.91 m
COPPER_R = 12500.0        # Dia 25.00 m
ENV = {"X": (GOLD_X_R, 1300.0), "Y": (GOLD_Y_R, 1200.0),
       "BRASS": (BRASS_R, 1000.0), "COPPER": (COPPER_R, 900.0)}
BAY_PITCH = 2936.0        # brass spine, 32 bays
NODE_PLATE = (400.0, 400.0, 12.0)   # node gusset plate of record
WELD_FILLET = 12.0        # diagonal fillet of record
STRIP_T = 12.0            # hardened track strip of record
GEAR = {  # final stage 30:1 of record: module mm, pinion teeth, ring teeth
    "X":     {"m": 51.02, "z": 28, "zring": 840},
    "Y":     {"m": 50.85, "z": 24, "zring": 720},
    "BRASS": {"m": 49.85, "z": 20, "zring": 600},
}

# ---- stated defaults (flagged in report, Brian can rule) ----
D = {
    "face_width": 400.0,        # gear face width (Lewis checked 200/500 in record)
    "pinion_bore": {"X": 300.0, "Y": 300.0, "BRASS": 240.0},
    "keyway_w": {"X": 70.0, "Y": 70.0, "BRASS": 56.0},     # DIN 6885
    "keyway_t2": {"X": 18.0, "Y": 18.0, "BRASS": 15.0},
    "setscrew": {"X": 24.0, "Y": 24.0, "BRASS": 20.0},     # M24 / M20
    "gold_bore_R": 20430.0,     # gold X bore radius (centreline - 1.00 m)
    "strip_w": 80.0,            # track strip width
    "ball_d": 120.0,            # Si3N4 bearing ball diameter
    "crystal_d": 420.0,         # crystal barrel diameter (mount bore 440)
    "cable_d_spine": 64.0, "cable_d_feed": 40.0, "cable_d_drive": 50.0,
    "bend_R_drive": 300.0,      # >= 5 x cable dia
    "hub_bore": 360.0, "hub_od": 900.0,
}
