"""Explore hypothetical application scenarios using the Sol Lattice model."""

import argparse
import json
import sys

from sol_ai_lattice import SECTORS, SolAILattice, validate_ratio


# These are illustrative model inputs, not measured data or domain calibrations.
SCENARIOS = {
    "energy-water": {
        "label": "Energy and water",
        "description": "Explore a hypothetical electric-sector stress and modeled cascades.",
        "sector": "electric",
    },
    "emergency-planning": {
        "label": "Emergency planning",
        "description": "Explore a hypothetical hospital-sector stress and recovery.",
        "sector": "hospitals",
    },
    "it-networks": {
        "label": "IT networks",
        "description": "Use the transport/comms sector as a hypothetical communications stress proxy.",
        "sector": "transport_comms",
    },
    "research-training": {
        "label": "Research and training",
        "description": "Explore hypothetical rocks-sector stress and modeled cascades.",
        "sector": "rocks",
    },
    "agriculture-environment": {
        "label": "Agriculture and environment",
        "description": "Explore a hypothetical plants-sector stress and modeled cascades.",
        "sector": "plants",
    },
}

NOTICE = (
    "Hypothetical offline simulation only; inputs are invented and not calibrated "
    "or observed. No live network, AI service, hardware, or external data is "
    "connected. This advisory result cannot control anything, establish safety, "
    "or replace operator judgment. IDLE is not operator approval."
)


def simulate_scenario(name, value=2.0):
    """Run one independent model through an input and neutral recovery ticks."""
    if name not in SCENARIOS:
        raise ValueError("unknown application scenario")
    value, fault = validate_ratio(value)
    if fault:
        raise ValueError("simulated value must be a finite number from 0 to 100000")
    scenario = SCENARIOS[name]
    lattice = SolAILattice()
    neutral = {sector: 1.0 for sector in SECTORS}
    initial = dict(neutral, **{scenario["sector"]: value})
    timeline = []
    for frame in (initial,) + (neutral,) * (lattice.required_calm_ticks + 1):
        record = lattice.tick(frame)
        status = lattice.status_report()
        timeline.append({
            "tick": record["tick_number"],
            "input": dict(frame),
            "simulation_state": status["state"],
            "data_quality_fault": status["last_frame_data_quality_fault"],
            "remaining_calm_ticks": status["release"]["remaining_calm_ticks"],
            "modeled_cascades": record["cascades"],
        })
        if len(timeline) > 1 and status["state"] == "IDLE":
            break
    return {
        "scenario": name,
        "label": scenario["label"],
        "description": scenario["description"],
        "stress_sector": scenario["sector"],
        "simulated_value": value,
        "simulation_only": True,
        "timeline": timeline,
    }


def build_report(names, value=2.0):
    """Build an offline report with independent simulations per scenario."""
    return {
        "type": "application_lattice_simulation",
        "simulation_only": True,
        "live_status_available": False,
        "control_available": False,
        "notice": NOTICE,
        "scenarios": [simulate_scenario(name, value) for name in names],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=tuple(SCENARIOS) + ("all",), default="all",
                        help="application scenario to simulate (default: all)")
    parser.add_argument("--value", type=float, default=2.0,
                        help="invented first-tick sector value from 0 to 100000 (default: 2)")
    parser.add_argument("--output", metavar="FILE", help="save JSON to a new file")
    args = parser.parse_args(argv)
    names = tuple(SCENARIOS) if args.scenario == "all" else (args.scenario,)
    try:
        report = build_report(names, args.value)
    except ValueError as error:
        parser.error(str(error))
    content = json.dumps(report, indent=2, allow_nan=False) + "\n"
    if args.output is not None:
        try:
            with open(args.output, "x", encoding="utf-8", newline="\n") as output:
                output.write(content)
        except (OSError, UnicodeError) as error:
            print("Could not save simulation report: " + str(error), file=sys.stderr)
            return 2
    print(content, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
