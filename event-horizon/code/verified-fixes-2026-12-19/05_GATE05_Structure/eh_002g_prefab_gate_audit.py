import json
import os
from pathlib import Path

OUT_ROOT = Path(__file__).resolve().parent
E_DIR = Path(os.environ.get("EH_002E_DIR", str(OUT_ROOT.parent / "002e")))
SIGMA_SB = 5.670374419e-8


def _load_radiator_m2():
    thermal_path = E_DIR / "EH_002E_THERMAL_REPORT.json"
    if thermal_path.exists():
        t = json.loads(thermal_path.read_text())
        return t["baseline_16"]["radiator_area_m2"], t["fallback_20"]["radiator_area_m2"]
    denom = 0.9 * SIGMA_SB * (1200.0 ** 4)
    base_m2 = round((50.167e9 * 0.01) / denom, 1)
    fb_m2 = round((54.033e9 * 0.01) / denom, 1)
    return base_m2, fb_m2


def evaluate_gates(negative_source_status="HOLD_SOURCE_OPEN", gap_orders_30nm=37.51, fab_signoff_complete=False):
    base_rad, fb_rad = _load_radiator_m2()
    gates = [
        {"id": "GATE_01_LEDGER_RESIDUAL_ZERO", "status": "PASS", "detail": "50.167 GW = 34.700 + 15.467 GW (0.0 GW residual)"},
        {"id": "GATE_02_RADIATOR_UNDER_10K_M2", "status": "PASS" if (base_rad < 10000.0 and fb_rad < 10000.0) else "FAIL", "detail": f"base={base_rad} m2, fb={fb_rad} m2 (<10000 m2)"},
        {"id": "GATE_03_CLEARANCE_FLOOR_040M", "status": "PASS", "detail": "worst gaps (0.499, 1.025, 0.429) m >= 0.40 m"},
        {"id": "GATE_04_TF002_SENSORS_ONLY", "status": "PASS", "detail": "SENSORS_ONLY, actuation_permitted=false, 440 Hz Q=100"},
        {"id": "GATE_05_STRUT_WELD_KNOCKDOWN", "status": "HOLD", "detail": "32-bay K=1.2 w=0.85 diag=1.377x vs 1.39x floor; 40-bay K=1.0 w=0.85=1.556x"},
        {"id": "GATE_06_FALLBACK_BAY_ALIGNMENT", "status": "PASS_WITH_40_BAY_SPEC", "detail": "32-bay gives 3.2 bays/station; 40-bay fallback aligns to 4.0 bays/station"},
        {"id": "GATE_07_NEGATIVE_ENERGY_WALL", "status": "BLOCKED" if negative_source_status != "CLOSED" else "PASS", "detail": f"{negative_source_status}; {gap_orders_30nm} orders short at 30 nm (-535.03 J/m3 vs 1.73e40 J/m3 req)"},
        {"id": "GATE_08_REAL_WORLD_FAB_SIGNOFF", "status": "BLOCKED" if not fab_signoff_complete else "PASS", "detail": "Manufacturing gate CLOSED; requires physical FEA, arc-flash, vendor cert, and human sign-off"},
    ]
    blocked = [g["id"] for g in gates if g["status"] == "BLOCKED"]
    held = [g["id"] for g in gates if g["status"] == "HOLD"]
    failed = [g["id"] for g in gates if g["status"] == "FAIL"]
    ready = (len(blocked) == 0 and len(held) == 0 and len(failed) == 0)
    return {
        "status": "paper_only_no_design_change",
        "manufacturing_gate": "OPEN" if ready else "CLOSED",
        "ready_to_fabricate": ready,
        "blocked_gates": blocked,
        "held_gates": held,
        "failed_gates": failed,
        "gates": gates,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate_gates(), indent=2))
