import copy
from master_computer_solver import RECORD, casimir_density, ledger_check, negative_balance, record_hash, shutdown, startup_resolve, wb001_barrier, wb4_check

def test_hash_stable():
    assert record_hash() == record_hash(copy.deepcopy(RECORD))

def test_hash_detects_change():
    changed = copy.deepcopy(RECORD)
    changed["crystals"] = 16
    assert record_hash(changed) != record_hash()

def test_casimir_30nm():
    assert abs(casimir_density(30e-9) + 5.35e2) < 5.0

def test_negative_balance_open():
    result = negative_balance()
    assert result["closed"] is False
    assert abs(result["shortfall_orders"] - 37.51) < 0.02
    assert result["status"] == "HOLD_SOURCE_OPEN"

def test_wb001_barrier():
    result = wb001_barrier()
    assert abs(result["v0"] - 0.247117) < 2e-6
    assert abs(result["r0"] - 2.9517) < 2e-4
    assert abs(result["r_star0"] - 1.4664) < 2e-3

def test_wb4_zero_spin():
    rows = wb4_check()
    assert abs(rows[0]["A11"] - 2.0) < 1e-9
    assert rows[-1]["omega"].real > rows[0]["omega"].real
    assert abs(rows[-1]["omega"].imag) < abs(rows[0]["omega"].imag)

def test_ledger():
    result = ledger_check()
    assert abs(result["total_gw"] - 54.03375) < 1e-9
    assert abs(result["bus_ka"] - 5403.375) < 1e-6
    assert result["gate05_clears_floor"] is True
    assert result["gate05_meets_target"] is False

def test_startup_hold():
    state = startup_resolve(expected_hash=record_hash())
    assert state["solver_ok"] is True
    assert state["engine_authorised"] is False
    assert "HOLD_SOURCE_OPEN" in state["hold_reason"]
    assert state["q9_role"] == "advisory only"

def test_startup_bad_hash():
    state = startup_resolve(expected_hash="0" * 64)
    assert state["checks"]["record_hash"] is False
    assert state["solver_ok"] is False
    assert state["engine_authorised"] is False

def test_shutdown_safe():
    result = shutdown(startup_resolve())
    assert result["state"] == "SAFE_HOLD"
    assert result["engine_authorised"] is False

if __name__ == "__main__":
    tests = [value for name, value in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
    print(str(len(tests)) + "/" + str(len(tests)) + " PASS")
