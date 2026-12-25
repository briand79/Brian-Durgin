import json
import sys
BASELINE_ITEMS = [
    {"id": "RING-XY-COMP", "name": "Hollow ribbed composite gold rings (X 42.86 m, Y 36.61 m)", "qty": 2, "mass_t": 2100.8, "spec": "0.50 RPM, 15 deg offset, 3000:1 gear"},
    {"id": "SPINE-BRASS-32", "name": "Hollow 32-bay lattice brass spine (29.91 m OD)", "qty": 1, "mass_t": 162.1, "spec": "4.0 bays/station @ 16 crystals; K=1.0 1.96x/1.74x"},
    {"id": "RING-Z-CU", "name": "Silver-clad Copper Z ring (25.00 m OD)", "qty": 1, "mass_t": None, "spec": "Central proton/fusion core surround; mass TBD_FEA"},
    {"id": "CRYSTAL-SI3N4", "name": "Crystal stations with Si3N4 ceramic bearings", "qty": 16, "mass_t": None, "spec": "8/ring, 45 deg spacing, 15.467 GW total; mass TBD_VENDOR"},
    {"id": "SWASH-A56", "name": "A56 360-deg tilting swashplate wobbler + pivot", "qty": 1, "mass_t": None, "spec": "12 actuators inside stationary blue cage; 12 deg tilt"},
    {"id": "BUS-100KV", "name": "100 kV high-current bus & insulation keep-outs", "qty": 1, "mass_t": None, "spec": "501.67 kA baseline; theoretical multi-GW extrapolation"},
    {"id": "RAD-1200K", "name": "High-temp radiator array (1200 K, eps=0.90)", "qty": 1, "mass_t": None, "spec": "4740.7 m2 for 501.67 MW (1% waste heat)"},
    {"id": "TF002-SENS", "name": "TF-002 acoustic/vibration sensor suite", "qty": 1, "mass_t": None, "spec": "SENSORS_ONLY, 440 Hz, Q=100, 4.4 Hz BW, >=40 dB SNR"},
]
FALLBACK_ITEMS = [
    {"id": "RING-XY-COMP", "name": "Hollow ribbed composite gold rings (X 42.86 m, Y 36.61 m)", "qty": 2, "mass_t": 2100.8, "spec": "0.50 RPM, 15 deg offset, 3000:1 gear"},
    {"id": "SPINE-BRASS-40", "name": "Hollow 40-bay lattice brass spine (29.91 m OD)", "qty": 1, "mass_t": 162.6, "spec": "4.0 bays/station @ 20 crystals; K=1.0 1.99x/1.83x"},
    {"id": "RING-Z-CU", "name": "Silver-clad Copper Z ring (25.00 m OD)", "qty": 1, "mass_t": None, "spec": "Central proton/fusion core surround; mass TBD_FEA"},
    {"id": "CRYSTAL-SI3N4", "name": "Crystal stations with Si3N4 ceramic bearings", "qty": 20, "mass_t": None, "spec": "10/ring, 36 deg spacing, 19.333 GW total; mass TBD_VENDOR"},
    {"id": "SWASH-A56", "name": "A56 360-deg tilting swashplate wobbler + pivot", "qty": 1, "mass_t": None, "spec": "12 actuators inside stationary blue cage; 15 deg tilt"},
    {"id": "BUS-100KV", "name": "100 kV high-current bus & insulation keep-outs", "qty": 1, "mass_t": None, "spec": "540.33 kA fallback; theoretical multi-GW extrapolation"},
    {"id": "RAD-1200K", "name": "High-temp radiator array (1200 K, eps=0.90)", "qty": 1, "mass_t": None, "spec": "5106.0 m2 for 540.33 MW (1% waste heat)"},
    {"id": "TF002-SENS", "name": "TF-002 acoustic/vibration sensor suite", "qty": 1, "mass_t": None, "spec": "SENSORS_ONLY, 440 Hz, Q=100, 4.4 Hz BW, >=40 dB SNR"},
]
def summarize(items, mode, total_gw, crystals, bays):
    known_mass_t = round(sum(x["mass_t"] for x in items if x["mass_t"] is not None), 2)
    tbd_items = [x["id"] for x in items if x["mass_t"] is None]
    return {
        "mode": mode,
        "total_gw": total_gw,
        "crystals": crystals,
        "bays": bays,
        "bays_per_station_per_ring": round(bays / (crystals / 2.0), 2),
        "known_mass_t": known_mass_t,
        "mass_tbd_count": len(tbd_items),
        "mass_tbd_ids": tbd_items,
        "pricing": "NOT_QUOTED_PAPER_ONLY",
        "procurement_permitted": False,
        "items": items,
    }
def build_bom_report():
    return {
        "governance": {"status": "paper_only_no_design_change", "manufacturing_gate": "CLOSED", "orders_placed": 0},
        "ship_rev1_reference": {"dims_m": [324.1, 94.5, 61.1], "mass_t": 151696.0, "bubble_target_m": 343.0, "unscaled_ref_m": 46.0},
        "baseline_16": summarize(BASELINE_ITEMS, "baseline_16_crystal", 50.167, 16, 32),
        "fallback_20": summarize(FALLBACK_ITEMS, "fallback_20_crystal", 54.033, 20, 40),
    }
if __name__ == "__main__":
    sys.stdout.write(json.dumps(build_bom_report(), indent=2) + "\n")
