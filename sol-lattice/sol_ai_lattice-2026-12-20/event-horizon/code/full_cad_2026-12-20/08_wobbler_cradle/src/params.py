import math
RHO = {"steel": 7850.0, "hardened_steel": 7850.0, "si3n4": 3200.0,
       "copper": 8960.0, "brass": 8500.0, "cast_iron": 7200.0}
# ---- record values ----
GOLD_X_R = 21430.0; GOLD_Y_R = 18305.0; BRASS_R = 14955.0; COPPER_R = 12500.0
SPIN_RPM = 0.50; PRECESSION_RPM = 0.50; GEAR_TOTAL = 3000.0  # 3000:1 of record
CRADLE_BASE = 48000.0          # 48 m assembly cradle base, of record (task)
SADDLES_PER_RING = 16          # of record (task); never two-point support
WELD_FILLET = 12.0             # fillet of record (prior package)
ENGINE_TOTAL_T = 3504.3        # engine mass of record, 20-crystal (MEMORY 2026-12-19)
# ---- stated defaults (flagged; Brian can rule) ----
D = {
 "slew_pitch_R": 1565.0, "slew_ball_d": 240.0, "slew_balls": 40,
 "slew_outer": (3800.0, 3260.0, 300.0),   # OD, ID, height
 "slew_inner": (3000.0, 2440.0, 280.0),
 "table_d": 3600.0, "table_t": 200.0, "ring_teeth": 60, "pinion_teeth": 12,
 "pinion_d": 720.0,  # 60:12 = 5:1 wobbler slew stage (default)
 "yoke_shaft_d": 600.0, "yoke_cheek_t": 400.0,
 "tilt_pitch_R": 500.0, "tilt_ball_d": 110.0, "tilt_balls": 24,
 "housing_od": 4200.0, "housing_id": 4000.0, "housing_h": 800.0, "housing_section_deg": 90.0,
 "top_flange_d": 2200.0, "top_flange_t": 120.0, "top_bore_d": 1200.0, "top_bolts": 24, "top_bolt_d": 36.0,
 "beam": 800.0, "beam_wall": 40.0,
 "saddle_head_R": 1350.0,   # conforms to gold tube outer R1300 envelope + 50 clearance
 "saddle_head": (1800.0, 1000.0, 450.0),
 "post": (650.0, 650.0, 1800.0),
 "loadcell_body_d": 320.0, "loadcell_body_h": 220.0, "loadcell_button_d": 130.0,
 "jack_screw_d": 130.0, "foot_pad_d": 650.0, "foot_pad_t": 60.0,
 "ring_centre_H": 23200.0,  # engine centre height above cradle frame top (default)
 "tube_R": {"X": 1300.0, "Y": 1200.0, "COPPER": 900.0},
}
RING_RADII = {"X": GOLD_X_R, "Y": GOLD_Y_R, "COPPER": COPPER_R}
