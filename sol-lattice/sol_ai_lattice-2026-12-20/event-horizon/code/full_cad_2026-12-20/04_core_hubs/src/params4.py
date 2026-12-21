import math

RHO = {"steel": 7850.0, "hardened_steel": 7850.0, "inconel": 8190.0,
       "seal_metal": 8900.0, "brass": 8500.0}

# ---- record values (master file / engine-ship.md) ----
CORE_R = 11450.0          # fusion core Dia 22.9 m OF RECORD (Rev 4 sizing line)
CORE_MASS_RECORD_T = 5030.3   # ESTIMATE of record: whole core assembly at 800 kg/m3 mean
COPPER_R = 12500.0        # copper ring centreline R (Dia 25.00 m of record)
LEDGER_GW = "54.03375 GW total = 34.7 fusion + 19.33375 crystals (20-crystal record)"
FUEL = "D 3.556 kg/day, T 5.325 kg/day at 34.7 GW fusion (record); neutron 27.799 GW, alpha 6.901 GW"
MHD = "B = 5 T, n = 1e20 m-3, T = 10 keV D-T (context numbers of record, not geometry)"
HUB = {"od": 900.0, "bore": 360.0, "pcd": 720.0, "bolts": 8, "bolt_d": 24.0,
       "flange_t": 40.0, "boss_d": 520.0, "boss_h": 60.0}   # B3 of record (prior package)

# ---- stated defaults (flagged, Brian can rule) ----
D = {
    "shell_wall": 250.0,        # core shell wall thickness - NOT in record
    "shell_mat": "steel",
    "polar_boss_d": 1100.0, "polar_boss_h": 300.0,
    "fuel_bore": 300.0, "fuel_flange_d": 600.0, "fuel_flange_t": 50.0,
    "fuel_pcd": 500.0, "fuel_bolts": 12, "fuel_bolt_d": 20.0,
    "fuel_boss_d": 620.0, "fuel_boss_h": 160.0,
    "exh_bore": 500.0, "exh_flange_d": 900.0, "exh_flange_t": 60.0,
    "exh_pcd": 780.0, "exh_bolts": 16, "exh_bolt_d": 24.0,
    "exh_boss_d": 940.0, "exh_boss_h": 200.0,
    "inst_bore": 100.0, "inst_flange_d": 260.0, "inst_flange_t": 30.0,
    "inst_pcd": 210.0, "inst_bolts": 6, "inst_bolt_d": 12.0,
    "inst_boss_d": 300.0, "inst_boss_h": 130.0, "inst_count": 4,
    "shaft_d": 360.0,           # = B3 bore of record
    "shaft_len": 2600.0,
    "key_w": 90.0, "key_h": 45.0, "key_len": 900.0,   # DIN 6885 for Dia360
    "collar_d": 520.0, "collar_t": 80.0,
    "locknut_af": 520.0, "locknut_t": 90.0,
    "seal_housing_od": 620.0, "seal_housing_id": 372.0, "seal_housing_t": 150.0,
    "seal_ring_id": 356.0, "seal_ring_od": 380.0, "seal_ring_t": 18.0, "seal_rings": 3,
    "spine_adapt_od": 1500.0, "spine_adapt_id": 880.0, "spine_adapt_t": 80.0,
    "spine_pcd": 1300.0, "spine_bolts": 16, "spine_bolt_d": 30.0,
    "ring_if_od": 1200.0, "ring_if_t": 70.0, "ring_pcd": 1020.0,
    "ring_bolts": 12, "ring_bolt_d": 27.0, "ring_boss_d": 700.0, "ring_boss_h": 50.0,
}
