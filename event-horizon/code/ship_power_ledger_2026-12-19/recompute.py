import json

from ship_power_ledger import build_results

results = build_results()
with open("results.json", "w") as f:
    json.dump(results, f, indent=1)

s = results["supply"]
b = results["balance"]
a = results["ship_allocations"]
r = results["radiator"]
print("SUPPLY (RECORD)")
print("total GW", round(s["total_gw"], 5))
print("core feed GW", round(s["core_feed_gw"], 5))
print("crystal feeds GW", round(s["crystal_feeds_gw"], 5))
print("per crystal GW", round(s["per_crystal_gw"], 7))
print("residual GW", round(s["residual_gw"], 9))
print("waste allowance GW", round(results["waste_allowance_gw"], 6))
print("radiator radiating m2", round(r["radiating_m2"], 1))
print("radiator panel two-face m2", round(r["panel_two_face_m2"], 1))
print("SHIP ALLOCATIONS (PAPER)")
for k, v in a.items():
    print(k, round(v, 5))
print("BALANCE")
for k, v in b.items():
    print(k, round(v, 6))
print("thrust unit from ve N/MW", round(results["thrust_unit_n_per_mw_from_ve"], 4))
for t in results["thrust_design_point"]:
    print("design point eta", t["eta"], "thrust N", round(t["thrust_n"], 1),
          "dv/day", round(t["dv_per_day_mps"], 3),
          "mdot kg/day", round(t["mdot_kg_day"], 1),
          "endurance yr", round(t["propellant_endurance_years"], 1))
for t in results["drive_sensitivity_eta1"]:
    print("sensitivity GW", t["drive_gw"], "thrust N", round(t["thrust_n"], 1),
          "dv/day", round(t["dv_per_day_mps"], 3))
print("ship heat cases", {k: round(v, 4) for k, v in results["ship_heat"]["cases_gw"].items()})
c = results["carveout_ruling"]
print("CARVE-OUT RULING (BRIAN, 2026-12-19 20:27 CST)")
print("ruling", c["ruling"])
print("path_b_adopted", c["path_b_adopted"])
print("supply GW", round(c["supply_gw"], 5))
print("ship carve-out GW", round(c["ship_carveout_gw"], 5))
print("engine lines combined GW", round(c["engine_lines_combined_gw"], 5))
print("demand GW", round(c["demand_gw"], 5))
print("closure residual GW", round(c["closure_residual_gw"], 9))
print("split type", c["split_type"])
print("split core GW", round(c["split_proportional"]["core_feed_gw"], 5))
print("split crystals GW", round(c["split_proportional"]["crystal_feeds_gw"], 5))
print("split per crystal GW", round(c["split_proportional"]["per_crystal_gw"], 7))
