import json

import bus_ruled_timeline as brt
import facet_ruled_mass as frm
import facet_ruled_mc as frmc

results = {
    "ruled_facet_mc": frmc.run_ruled(),
    "original_precision_mc_for_comparison": frmc.comparison_original_precision(),
    "ruled_mass": frm.ruled_mass(),
    "bus_ruled_timeline": brt.summary(),
    "bus_dump_curve": brt.dump_curve([0.0, 1.0, 2.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0, 60.0]),
    "status": {
        "paper_simulation_only": True,
        "negative_energy_source": "OPEN (HOLD_SOURCE_OPEN)",
        "gate_05": 1.489,
        "record_mass_t_unchanged": 3504.3,
    },
}

with open("RESULTS_2026-12-19.json", "w") as handle:
    json.dump(results, handle, indent=2, sort_keys=True)

print(json.dumps(results["ruled_facet_mc"], indent=2, sort_keys=True))
print(json.dumps(results["ruled_mass"], indent=2, sort_keys=True))
print(json.dumps(results["bus_ruled_timeline"], indent=2, sort_keys=True))
