import hashlib
import json
import math
import numpy as np
from scipy.optimize import brentq, minimize_scalar

RECORD = {
    "crystals": 20,
    "core_gw": 34.7,
    "crystal_gw": 19.33375,
    "total_gw": 54.03375,
    "bus_kv": 10.0,
    "waste_fraction": 0.10,
    "bubble_diameter_m": 46.0,
    "cone_deg": 57.9,
    "facet_m2": 100.0,
    "gate05": 1.489,
    "rho_need": 1.73e40,
    "casimir_gap_m": 30e-9,
    "wb001_v0": 0.247117,
    "wb001_r0": 2.9517,
    "wb4_qnm": {
        "0.00": [0.292918, -0.097652],
        "0.30": [0.320075, -0.096717],
        "0.60": [0.360325, -0.092266],
        "0.90": [0.437227, -0.071856],
        "0.99": [0.493423, -0.036711],
    },
}

def record_hash(record=None):
    data = json.dumps(record or RECORD, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()

def casimir_density(gap_m):
    hbar = 1.054571817e-34
    c = 299792458.0
    return -math.pi**2 * hbar * c / (720.0 * gap_m**4)

def negative_balance(record=None):
    record = record or RECORD
    casimir = casimir_density(record["casimir_gap_m"])
    shortfall_orders = math.log10(record["rho_need"] / abs(casimir))
    return {
        "rho_need": record["rho_need"],
        "casimir": casimir,
        "shortfall_orders": shortfall_orders,
        "closed": abs(casimir) >= record["rho_need"],
        "status": "HOLD_SOURCE_OPEN",
    }

def wb001_barrier(ell=2, mass=1.0):
    def potential(r):
        return (1.0 - 2.0 * mass / r) * (ell * (ell + 1.0) / r**2 + 2.0 * mass / r**3)
    result = minimize_scalar(lambda r: -potential(r), bounds=(2.01 * mass, 20.0 * mass), method="bounded", options={"xatol": 1e-12})
    r0 = float(result.x)
    r_star0 = r0 + 2.0 * mass * math.log(r0 / (2.0 * mass) - 1.0)
    return {"v0": float(potential(r0)), "r0": r0, "r_star0": r_star0, "ell": ell}

def spheroidal_A(l, m, c, n_basis=20):
    lf = np.arange(abs(m), abs(m) + 2 * n_basis + 2, dtype=float)
    a_cos = np.sqrt(((lf + 1) ** 2 - m**2) / ((2 * lf + 1) * (2 * lf + 3)))
    cos_mat = np.zeros((len(lf), len(lf)), dtype=complex)
    for i in range(len(lf) - 1):
        cos_mat[i, i + 1] = a_cos[i]
        cos_mat[i + 1, i] = a_cos[i]
    cos2 = cos_mat @ cos_mat
    idx = [i for i, L in enumerate(lf) if int(L) % 2 == l % 2 and L <= abs(m) + 2 * (n_basis - 1)]
    mat = np.diag(lf[idx] * (lf[idx] + 1)).astype(complex) - c**2 * cos2[np.ix_(idx, idx)]
    vals = np.linalg.eigvals(mat)
    return vals[np.argmin(abs(vals - l * (l + 1)))]

def wb4_check(record=None):
    record = record or RECORD
    rows = []
    for spin_text, omega_pair in record["wb4_qnm"].items():
        spin = float(spin_text)
        omega = complex(omega_pair[0], omega_pair[1])
        a_lm = spheroidal_A(1, 1, spin * omega)
        lam = a_lm + spin**2 * omega**2 - 2.0 * spin * omega
        rows.append({"spin": spin, "omega": omega, "A11": complex(a_lm), "lambda": complex(lam)})
    return rows

def ledger_check(record=None):
    record = record or RECORD
    total = record["core_gw"] + record["crystal_gw"]
    return {
        "total_gw": total,
        "record_total_gw": record["total_gw"],
        "error_gw": total - record["total_gw"],
        "per_crystal_gw": record["crystal_gw"] / record["crystals"],
        "bus_ka": record["total_gw"] * 1e3 / record["bus_kv"],
        "waste_gw": record["total_gw"] * record["waste_fraction"],
        "bubble_volume_m3": 4.0 / 3.0 * math.pi * (record["bubble_diameter_m"] / 2.0) ** 3,
        "gate05": record["gate05"],
        "gate05_clears_floor": record["gate05"] >= 1.39,
        "gate05_meets_target": record["gate05"] >= 1.50,
    }

def startup_resolve(record=None, expected_hash=None):
    record = record or RECORD
    digest = record_hash(record)
    balance = negative_balance(record)
    barrier = wb001_barrier()
    wb4 = wb4_check(record)
    ledger = ledger_check(record)
    checks = {
        "record_hash": expected_hash is None or digest == expected_hash,
        "ledger": abs(ledger["error_gw"]) < 1e-9,
        "wb001_v0": abs(barrier["v0"] - record["wb001_v0"]) < 2e-6,
        "wb001_r0": abs(barrier["r0"] - record["wb001_r0"]) < 2e-4,
        "wb4_a11_zero_spin": abs(wb4[0]["A11"] - 2.0) < 1e-9,
        "gate05_floor": ledger["gate05_clears_floor"],
    }
    solver_ok = all(checks.values())
    return {
        "system": "C Omega master computer",
        "mode": "paper/simulation",
        "record_hash": digest,
        "checks": checks,
        "solver_ok": solver_ok,
        "negative_balance": balance,
        "wb001": barrier,
        "wb4": wb4,
        "ledger": ledger,
        "engine_authorised": False,
        "hold_reason": "HOLD_SOURCE_OPEN: negative-energy source not closed",
        "q9_role": "advisory only",
    }

def shutdown(state):
    return {"solver_ok": state["solver_ok"], "engine_authorised": False, "state": "SAFE_HOLD", "record_hash": state["record_hash"]}

if __name__ == "__main__":
    state = startup_resolve()
    print(json.dumps(state, default=str, indent=2, sort_keys=True))
