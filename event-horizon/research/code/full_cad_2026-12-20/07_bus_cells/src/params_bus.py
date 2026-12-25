import math

# ============ RECORD (Brian rulings 2026-12-19, master file facet+bus / ship rulings) ============
V_BUS = 10000.0            # 10 kV bus of record
P_TOTAL = 54.033e9         # W, ledger total 54.033 GW (54.03375 GW in ledger carve-out)
I_TOTAL = 5403300.0        # A = P/V = 5,403.3 kA of record
N_SEG = 20                 # 20 bus segments, one per crystal feed (ruled)
E_STORED = (246.24e6, 311.86e6)   # J, total stored energy window of record
CLEAR_T = 1e-3             # s, fault clearing target 1 ms (ruled)
R_DUMP = 1.851e-3          # ohm, dump resistor of record
TAU = (9.11e-3, 11.54e-3)  # s, dump tau window of record
SEG_EVENT = (66.35e6, 69.63e6)    # J, per-segment fault event at N=20 (ruled re-run)

# ============ DERIVED (arithmetic in report) ============
I_SEG = I_TOTAL / N_SEG                    # 270,165 A per segment
FEED_1MS = P_TOTAL * CLEAR_T               # 54.03 MJ full-bus feed in 1 ms
SEG_EVENT_CALC = (E_STORED[0] / N_SEG + FEED_1MS, E_STORED[1] / N_SEG + FEED_1MS)
L_DUMP = (R_DUMP * TAU[0], R_DUMP * TAU[1])  # 16.86-21.36 uH implied loop inductance

# ============ STATED DEFAULTS (flagged in DEFAULTS_REGISTER_07.md) ============
J_DESIGN = 3.0             # A/mm2 copper bus design density (DEFAULT D7-01)
LAM_W, LAM_T, LAM_N, LAM_GAP = 260.0, 60.0, 6, 3.0   # laminae (DEFAULT D7-02)
BAR_AREA = LAM_W * LAM_T * LAM_N           # 93,600 mm2
BAR_J = I_SEG / BAR_AREA                   # 2.886 A/mm2
BAR_LEN = 3000.0           # mm, segment bar run length (DEFAULT D7-03)
RHO_CU = 1.72e-8           # ohm*m copper 20 C
CELL = (3400.0, 1300.0, 926.0)  # sealed cell outer L x W x H (DEFAULT D7-04)
INS_H = 240.0              # standoff insulator height (DEFAULT D7-05)
DUMP_PLATES = 30           # dump resistor plate count (DEFAULT D7-06)
DUMP_PLATE = (1500.0, 1000.0, 8.0)  # Y x Z x X per plate, stainless
BREAKER_BOTTLES = 6        # parallel interrupter bottles per segment (DEFAULT D7-07)

RHO = {"copper": 8960.0, "steel": 7850.0, "stainless": 7900.0, "brass": 8500.0,
       "epoxy": 2200.0, "rubber": 1200.0, "pcb": 2000.0, "aluminium": 2700.0}
