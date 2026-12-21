import math

# ============ COPPER Z RING - SUBSYSTEM 2 - PARAMETERS ============
# OF RECORD (MASTER_FILE_COMPLETE.md / EVENT_HORIZON_CAD_SOLIDS_2026-12-20):
#   Copper Z ring centreline R 12500 mm (Dia 25.00 m, Rev G), innermost ring,
#   layering: fusion core -> COPPER (Z) -> BRASS -> GOLD X/Y.
#   Silver-clad copper (A7, 2026-11-27): copper REMAINS the conductor path,
#   silver cladding is an addition (~6% better conduction, inductance
#   unchanged, no ledger change, no negative-energy implication).
#   Copper composite former (lighter machine ruling 2026-12-16).
#   Envelope half-thickness COPPER +-900 mm about centreline (2026-12-17 sweep).
#   Hardened track strip 12 mm thick (record fix); Si3N4 balls (A30);
#   002 bench: bearings X/Y/Z, copper Z to wobbler, rings + wobbler 360 deg,
#   gearing 3000:1 to 0.50 RPM.
# NOTE ON TASK BRIEF: the brief said "Dia 36.61 m class" - 36.61 m is the
#   GOLD Y diameter of record; the copper Z ring of record is Dia 25.00 m.
#   Built to the record; discrepancy flagged in the defaults register.
RHO = {"copper": 8960.0, "silver": 10490.0, "composite": 1600.0,
       "steel": 7850.0, "hardened_steel": 7850.0, "si3n4": 3200.0}

R_CL = 12500.0            # centreline radius, of record
ENV_HALF = 900.0          # envelope half-thickness, of record
STRIP_T = 12.0            # hardened track strip thickness, of record

# ---- stated defaults (flagged in register, Brian can rule) ----
D = {
    "n_segments": 24,             # DEFAULT: 24 segments x 15 deg
    "seg_span_deg": 14.6,         # DEFAULT: arc span per segment (0.4 deg splice gap)
    "r_in": 11800.0,              # DEFAULT: ring inner radius (composite face)
    "composite_r": (11800.0, 12700.0),  # DEFAULT: composite former radial layer 900
    "composite_axial": 1000.0,    # DEFAULT: composite axial height (+-500)
    "copper_r": (12700.0, 13000.0),      # DEFAULT: copper conductor radial layer 300
    "copper_axial": 1120.0,       # DEFAULT: copper axial height (+-560)
    "silver_t": 40.0,             # DEFAULT: silver cladding thickness (outer radial)
    "silver_cap_t": 40.0,         # DEFAULT: silver axial cap plate thickness
    "axial_total": 1200.0,        # DEFAULT: total axial height (+-600, inside +-900 env)
    "channel_w": 180.0,           # DEFAULT: coolant channel width in copper face
    "channel_depth": 45.0,        # DEFAULT: channel depth (under silver cap)
    "end_plate_t": 3.0,           # DEFAULT: silver end contact plate thickness
    "strip_w": 80.0,              # DEFAULT: track strip width (carried from subsystem CAD)
    "ball_d": 120.0,              # DEFAULT: Si3N4 ball diameter (carried)
    "composite_rho": 1600.0,      # DEFAULT: copper-composite former density
    "flange_pcd": 920.0,          # DEFAULT: wobbler flange PCD
    "flange_od": 1100.0,          # DEFAULT: wobbler flange disc OD
    "flange_bore": 480.0,         # DEFAULT: wobbler pilot bore Dia480 H7
}
# derived radial stack
R_OUT = D["copper_r"][1] + D["silver_t"]          # 13040
SEG_PITCH_DEG = 360.0 / D["n_segments"]           # 15.0
