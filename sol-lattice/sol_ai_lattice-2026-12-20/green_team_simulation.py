"""Offline green-team coordination demonstration; not a live supervisor."""

import argparse
import importlib.util
import json
from pathlib import Path

from sol_ai_lattice import SECTORS, SolAILattice

ROOT = Path(__file__).resolve().parent


def _load_model(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError("Cannot load simulation model: " + str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


network = _load_model(
    "networking_complete",
    ROOT / "lattice" / "code" / "networking_complete_2026_12_19" / "networking_complete.py",
)
NETWORK_PLAN = ROOT / "lattice" / "code" / "networking_complete_2026_12_19" / "plan.json"
q9 = _load_model("quantum_nine_prime", ROOT / "q9" / "code" / "quantum_nine_prime.py")


def _simulate_tick(lattice, scenario):
    if scenario not in ("normal", "hold", "red-alert", "red-unknown"):
        raise ValueError("unknown simulation scenario")
    frame = {name: 1.0 for name in SECTORS}
    if scenario == "hold":
        frame["electric"] = 2.0
    record = lattice.tick(frame)
    status = lattice.status_report()
    routes = {
        band["name"]: network.longest_prefix_match(str(network.act_ipv4(band["lo"])))
        for band in network.BANDS
    }
    routes_match = all(route is not None and route["band"] == name
                       for name, route in routes.items())
    with NETWORK_PLAN.open(encoding="utf-8") as plan_file:
        saved_plan = json.load(plan_file)
    plan_matches = saved_plan == network.full_plan()
    advice = q9.advisory([frame[name] for name in SECTORS[:9]])
    red_alert = {"normal": False, "hold": False, "red-alert": True,
                 "red-unknown": None}[scenario]
    reasons = []
    if not routes_match:
        reasons.append("A paper network band has a missing or incorrect route.")
    if not plan_matches:
        reasons.append("Saved paper network plan differs from its generator.")
    if status["state"] != "IDLE" or status["last_frame_data_quality_fault"] is not False:
        reasons.append("Lattice simulation is held or has a data-quality fault.")
    if advice["advisory_only"] is not True:
        reasons.append("Q9 simulation is not marked advisory-only.")
    if red_alert is not False:
        reasons.append("Simulated red-team alert is active or unknown.")
    return {
        "mode": "offline_simulation",
        "scenario": scenario,
        "simulation_checks": "attention" if reasons else "passed",
        "reasons": reasons,
        "network": {
            "evidence": "paper_plan", "all_band_routes_match": routes_match,
            "saved_plan_matches_generator": plan_matches,
        },
        "lattice": {
            "evidence": "simulation", "tick": record["tick_number"],
            "state": status["state"], "data_quality_fault": status["last_frame_data_quality_fault"],
        },
        "q9": {"evidence": "simulation", "advisory_only": advice["advisory_only"]},
        "red_team": {"evidence": "scenario_input_not_monitor", "alert": red_alert},
        "live_network": "unknown",
        "live_lattice": "unknown",
        "ai_service": "not_connected",
        "red_team_monitor": "not_connected",
        "control_available": False,
        "notice": (
            "Sequential offline models only; no live network, AI service, or red-team "
            "monitor is connected. Passing checks does not establish live operation "
            "or operator approval."
        ),
    }


def run_simulation(scenario="normal"):
    """Run a single offline simulation tick."""
    return _simulate_tick(SolAILattice(), scenario)


def run_timeline():
    """Demonstrate alerts and HOLD recovery on one simulated lattice."""
    lattice = SolAILattice()
    scenarios = ("normal", "red-alert", "hold", "red-unknown",
                 "normal", "normal", "normal")
    return {
        "mode": "offline_simulation",
        "notice": (
            "Sequential simulated ticks only, not live monitoring or concurrent "
            "operation. Red-team alerts are scenario inputs, not monitor readings."
        ),
        "timeline": [_simulate_tick(lattice, scenario) for scenario in scenarios],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--scenario", choices=("normal", "hold", "red-alert", "red-unknown"),
                           help="select a simulated scenario")
    selection.add_argument("--timeline", action="store_true",
                           help="simulate an alert and HOLD recovery over multiple ticks")
    args = parser.parse_args(argv)
    result = run_timeline() if args.timeline else run_simulation(args.scenario or "normal")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
