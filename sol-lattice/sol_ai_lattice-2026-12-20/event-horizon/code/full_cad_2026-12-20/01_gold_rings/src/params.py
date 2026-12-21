import math
# ---- OF RECORD (master file / engine-ship topic / prior CAD package) ----
RHO = {"gold": 19320.0, "steel": 7850.0, "hardened_steel": 7850.0,
       "si3n4": 3200.0, "brass": 8500.0}
R_CL = {"X": 21430.0, "Y": 18305.0}   # centreline radii mm: Dia 42.86 m / 36.61 m (record)
TUBE_R = 1324.0                       # ring tube radius mm (record, hollow-shell study)
SPIN_RPM = 0.50                       # record
CRYSTALS_PER_RING = 10                # record 2026-12-19: 20 total, 10/ring, 36 deg spacing
SEGMENTS_PER_RING = 10                # one segment per crystal bay (follows 36 deg record spacing)
STRIP_T = 12.0                        # hardened track strip thickness (record)
STRIP_W = 80.0                        # B2 (prior package)
BALL_D = 120.0                        # B2A (prior package, default there)
BORE_MOUNT = 440.0                    # B4 crystal mount bore (prior package)
COVERAGE = {"ship": 1.0000, "bench": 0.9703}  # record
LEDGER_GW = 54.03375                  # record: 34.7 rings + 19.334 crystals (20 crystals)

# ---- DEFAULTS (flagged in report / defaults register; NOT in the record) ----
D = {
 "axial_half": 1000.0,     # band axial half-width (section 2000 wide, inside +/-1324 envelope)
 "skin_t": 20.0,           # inner/outer skin thickness, pure gold
 "side_t": 20.0,           # side skin thickness
 "rib_t": 15.0,            # transverse rib thickness
 "rib_pitch_deg": 6.0,     # ribs every 6 deg -> 5 internal ribs per 36 deg segment
 "weld_leg": 17.0,         # fillet bead leg for a12-class bead (throat ~12)
 "weld_symbol": "a6 rib-to-skin / a12 skin seam (DEFAULT sizes)",
 "sleeve_od": 560.0,       # crystal port sleeve OD (B4 bezel Dia560 family)
 "splice_plate_t": 25.0,   # splice plate thickness, steel
 "splice_arc": 1600.0,     # splice plate arc length at centreline
 "splice_bolt_outer": 24,  # M24 radial stacks, outer + inner plates, 8 per plate
 "splice_bolt_side": 20,   # M20 axial stacks, side plates, 6 per plate
 "ball_pitch": 300.0,      # arc pitch inferred from B2A ball placement (+/-0.25 of 600 segment)
 "ball_embed": 4.0,        # B2A contact embed
 "strip_seat": "bore face of hollow section (see report note vs prior R20430 placement)",
 "tol": "ISO 2768-mK (DEFAULT practice, as prior package)",
}
def seg_angle(): return 360.0 / SEGMENTS_PER_RING
def bore_face_R(ax): return R_CL[ax] - TUBE_R          # inner bore face radius
def strip_R(ax): return bore_face_R(ax) - STRIP_T      # strip occupies [strip_R, bore_face]
def ball_centre_R(ax): return strip_R(ax) - BALL_D/2 + D["ball_embed"]
def ball_count(ax):
    return int(math.floor(2*math.pi*ball_centre_R(ax) / D["ball_pitch"]))
