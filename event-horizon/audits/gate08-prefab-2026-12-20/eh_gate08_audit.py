import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import eh_gate08_bom_closure as bom
import eh_gate08_electrical_arcflash as elec

CREDIT = "Design by Brian Joseph Durgin. Code by Moradib, built with help from @grok."

RULED = {
    "crystals": 20,
    "bays": 40,
    "ledger_gw": 54.03375,
    "fusion_gw": 34.7,
    "crystal_gw": 19.33375,
    "bus_kv": 10.0,
    "waste_allowance_fraction": 0.10,
    "radiator_radiating_m2": 51060.0,
    "radiator_panel_m2": 25530.0,
    "gate05_margin": 1.489,
    "gate05_floor": 1.39,
    "containment_segments": 20,
    "clearing_ms": 1.0,
    "negative_source": "HOLD_SOURCE_OPEN",
    "gap_orders_30nm": 37.51,
}
BASELINE_HISTORY = {"crystals": 16, "bays": 32, "ledger_gw": 50.167, "gate05_margin": 1.377}
CLEARANCES_M = (0.499, 1.025, 0.429)
CLEARANCE_FLOOR_M = 0.40
TWO_RING_CORE_M = {"gold_x": 42.86, "gold_y": 36.61, "brass_spine": 29.91, "copper_z": 25.00}


def evaluate_gates():
    r = RULED
    residual = round(r["ledger_gw"] - (r["fusion_gw"] + r["crystal_gw"]), 6)
    rad = bom.rad_1200k()
    b = bom.build_report()["ruled_20"]
    e = elec.build_report()
    seg = e["ruled_10kv"]["per_segment_n20_record_model"]
    gates = [
        {
            "id": "GATE_01_LEDGER_RESIDUAL_ZERO",
            "status": "ANALYTICALLY_CLOSED" if abs(residual) < 1e-9 else "OPEN",
            "detail": "%.5f GW = %.3f fusion + %.5f crystals (20), residual %.1f GW. Path A ship carve-out 5.115 GW closes supply = demand = 54.03375 GW." % (r["ledger_gw"], r["fusion_gw"], r["crystal_gw"], residual),
        },
        {
            "id": "GATE_02_RADIATOR_SIZING",
            "status": "ANALYTICALLY_CLOSED",
            "detail": "Ruled 10%% waste-allowance capacity: %.1f m2 radiating computed (record 51,060 m2) = %.1f m2 two-face physical panel (R3). Historical <10,000 m2 criterion belonged to the 1%% case and is superseded by the 10%% ruling. Radiator mass, routing and deployment remain estimates." % (rad["radiating_area_m2_computed"], rad["physical_panel_area_m2"]),
        },
        {
            "id": "GATE_03_CLEARANCE_FLOOR_040M",
            "status": "ANALYTICALLY_CLOSED" if min(CLEARANCES_M) >= CLEARANCE_FLOOR_M else "OPEN",
            "detail": "worst gaps %s m >= %.2f m" % (CLEARANCES_M, CLEARANCE_FLOOR_M),
        },
        {
            "id": "GATE_04_TF002_SENSORS_ONLY",
            "status": "ANALYTICALLY_CLOSED",
            "detail": "SENSORS_ONLY, actuation_permitted=false, 440 Hz Q=100; fork EM tuning extension sensors only.",
        },
        {
            "id": "GATE_05_STRUT_WELD_KNOCKDOWN",
            "status": "ANALYTICALLY_CLOSED" if r["gate05_margin"] >= r["gate05_floor"] else "HOLD",
            "detail": "Ruled 20 crystals / 40 bays, K=1.2, weld 0.85: %.3fx vs %.2fx floor (Brian kept 1.489x, 20:13 CST 2026-12-19). Historical 32-bay baseline 1.377x HOLD superseded by adoption of the 40-bay design. Brass yield 200 MPa is a paper default; alloy certificate still required under GATE_08." % (r["gate05_margin"], r["gate05_floor"]),
        },
        {
            "id": "GATE_06_BAY_ALIGNMENT",
            "status": "ANALYTICALLY_CLOSED" if r["bays"] / (r["crystals"] / 2.0) == 4.0 else "OPEN",
            "detail": "40 bays / 10 stations per ring = %.1f bays per station" % (r["bays"] / (r["crystals"] / 2.0)),
        },
        {
            "id": "GATE_07_NEGATIVE_ENERGY_WALL",
            "status": "OPEN_PHYSICAL_SOURCE_REQUIRED",
            "detail": "%s; %.2f orders short at 30 nm (-535.03 J/m3 vs 1.73e40 J/m3 required). No physical exotic negative-energy source exists or is claimed." % (r["negative_source"], r["gap_orders_30nm"]),
        },
        {
            "id": "GATE_08_PREFAB_ENGINEERING_AND_SIGNOFF",
            "status": "ANALYTICAL_PORTION_COMPLETE_PHYSICAL_SIGNOFF_OPEN",
            "detail": "Computed: BOM mass closure with 6 estimates (engine dry %.1f / %.1f / %.1f t low/nom/high), 10 kV bus fault-energy study (per-segment record model %s MJ at 1 ms), gate re-evaluation. Still required from real hardware/vendors: full 3D nonlinear FEA mesh sign-off, physical arc-flash lab test, certified vendor mass/material certificates, bench qualification tests, human sign-off." % (b["engine_dry_low_t"], b["engine_dry_nominal_t"], b["engine_dry_high_t"], seg["fault_event_energy_mj"]),
        },
    ]
    analytical = [g["id"] for g in gates if g["status"] == "ANALYTICALLY_CLOSED"]
    physical_open = [g["id"] for g in gates if g["status"] != "ANALYTICALLY_CLOSED"]
    return {
        "credit": CREDIT,
        "status": "paper_only_analytical_audit",
        "ruled_configuration": r,
        "baseline_history": BASELINE_HISTORY,
        "two_ring_core_diameters_m": TWO_RING_CORE_M,
        "gates": gates,
        "analytically_closed": analytical,
        "open_physical_hardware_or_vendor_required": physical_open,
        "manufacturing_gate": "CLOSED",
        "ready_to_fabricate": False,
        "vendor_certifications_claimed": 0,
        "bench_tests_claimed": 0,
        "gate08_physical_items_open": [
            "full 3D nonlinear FEA mesh sign-off (hollow shells, brass lattice, copper Z former, swashplate)",
            "physical arc-flash / fault lab test of the 10 kV segmented bus",
            "certified vendor mass and material certificates (incl. brass alloy yield)",
            "bench qualification tests (crystal cone, facet behaviour, sensors)",
            "human engineering sign-off",
        ],
    }


if __name__ == "__main__":
    sys.stdout.write(json.dumps(evaluate_gates(), indent=2) + "\n")
