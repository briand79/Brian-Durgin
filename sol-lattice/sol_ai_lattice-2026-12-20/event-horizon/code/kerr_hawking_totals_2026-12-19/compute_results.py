import json
import os

import numpy as np

import kerr_hawking_totals as kt

BASE = os.path.dirname(os.path.abspath(__file__))


def clean(row):
    out = {}
    for key, value in row.items():
        if isinstance(value, dict):
            out[key] = clean(value)
        elif isinstance(value, (list, tuple)):
            out[key] = [clean(v) if isinstance(v, dict) else v for v in value]
        elif isinstance(value, (np.floating, float)):
            out[key] = float(value)
        elif isinstance(value, (np.integer, int)):
            out[key] = int(value)
        else:
            out[key] = value
    return out


def main():
    table = kt.totals_table()
    results = {"spins": list(kt.SPINS), "families": {}}
    for family, rows in table.items():
        results["families"][family] = [clean(row) for row in rows]
    convergence = {}
    for a in (0.0, 0.9):
        entry = {}
        for family in kt.FAMILIES:
            base = kt.family_total(family, a)
            tail = kt.next_l_tail(family, a)
            entry[family] = {"total_lmax": base["total"],
                             "next_l": tail,
                             "next_l_fraction": tail / base["total"]}
        convergence[str(a)] = entry
    fine = {}
    for family in kt.FAMILIES:
        coarse = kt.family_total(family, 0.9, kt.OMEGAS)
        refined = kt.family_total(family, 0.9, kt.OMEGAS_FINE)
        fine[family] = {"coarse": coarse["total"], "fine": refined["total"],
                        "relative_change":
                        (refined["total"] - coarse["total"]) / coarse["total"]}
    results["convergence_next_l"] = convergence
    results["omega_refinement_a0.9"] = fine
    path = os.path.join(BASE, "RESULTS_2026-12-19.json")
    with open(path, "w") as handle:
        json.dump(results, handle, indent=1)
    return results


if __name__ == "__main__":
    main()
