import math

# ---- OF RECORD (2026-12-17 node/weld package + 2026-12-20 CAD solids params) ----
BRASS_R   = 14955.0                 # brass ring centreline radius mm (Dia 29.91 m)
BAYS      = 32                      # bays of record
NODES_PER_STATION = 8               # 32 x 8 = 256 nodes of record
BAY_PITCH = 2*math.pi*BRASS_R/BAYS  # 2936.36 mm (record C1 used 2936)
NODE_PLATE = (400.0, 400.0, 12.0)   # B1 gusset plate of record
WELD_FILLET = 12.0                  # diagonal fillet leg/throat basis of record (a12)
WELD_THROAT_AREA = 4798.0           # mm2, of record (pi*180 * 12/sqrt2 = 4798.3)
P_DIAG = 0.483e6                    # N, diagonal design load of record
P_LONG = 1.932e6                    # N, longeron splice design load of record
A_LONG_RECORD = 0.01973e6           # mm2, longeron section area of record (19730)
HAZ_ALLOW = 140.0                   # MPa, 0.70 x 200 of record
ENVELOPE_HALF = 1000.0              # brass torus envelope half-thickness of record
RHO_BRASS = 8500.0                  # kg/m3
RHO_STEEL = 7850.0

# ---- STATED DEFAULTS (flagged in report; Brian may rule) ----
OCT_R   = 860.0        # longeron octagon circumradius: 860 + tube R140 = 1000 envelope
LONG_OD = 280.0        # longeron tube OD (DEFAULT section)
LONG_ID = 230.8        # ID chosen so area = 19730 mm2 of record exactly
DIAG_OD = 180.0        # diagonal tube OD - OF RECORD (build.py 2026-12-17: "Dia180 tube")
DIAG_ID = 164.0        # diagonal wall 8 (DEFAULT)
HOOP_OD = 120.0        # face strut tube OD (DEFAULT)
HOOP_ID = 104.0        # face strut wall 8 (DEFAULT)
HUB_AF  = 340.0        # node hub block across-flats (DEFAULT)
HUB_LEN = 200.0        # node hub block length along tangent (DEFAULT)
SPLICE_LEN = 600.0     # splice sleeve length (DEFAULT)
SPLICE_T   = 16.0      # splice sleeve shell thickness (DEFAULT)
SPLICE_BOLT = 20.0     # M20 splice bolts (DEFAULT, matches B1 practice)
HUB_FIT_FLANGE_D = 900.0   # pole hub fitting flange - matches B3 interface of record
HUB_FIT_PCD = 720.0        # matches B3 of record
