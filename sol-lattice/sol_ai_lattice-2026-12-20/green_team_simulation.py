"""Offline green-team coordination demonstration; not a live supervisor."""

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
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
RED_MONITOR = (ROOT / "lattice" / "code" / "board_pnr_rerun_2026-12-19"
               / "runA_board" / "redteam_monitor.v")
RED_TESTBENCH = ROOT / "red_team_monitor_tb.v"
q9 = _load_model("quantum_nine_prime", ROOT / "q9" / "code" / "quantum_nine_prime.py")


def _simulate_tick(lattice, scenario, red_sample=None):
    if scenario not in ("normal", "hold", "red-alert", "red-unknown",
                        "red-latched", "red-clear", "red-severe"):
        raise ValueError("unknown simulation scenario")
    if red_sample is None and scenario in ("red-latched", "red-clear", "red-severe"):
        raise ValueError("scenario requires an RTL sample")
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
    if red_sample is None:
        red_alert = {"normal": False, "hold": False, "red-alert": True,
                     "red-unknown": None}[scenario]
        red_team = {"evidence": "scenario_input_not_monitor", "alert": red_alert}
    else:
        red_alert = (red_sample["frozen"] or red_sample["all_stop"] or
                     red_sample["zeroized"] or
                     (red_sample["alert_valid"] and red_sample["alert_severity"] > 0))
        red_team = {"evidence": "rtl_simulation", "alert": red_alert, **red_sample}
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
        "red_team": red_team,
        "live_network": "unknown",
        "live_lattice": "unknown",
        "ai_service": "not_connected",
        "red_team_monitor": "rtl_simulation_only" if red_sample is not None else "not_connected",
        "control_available": False,
        "notice": (
            "Sequential offline models only; no live network, AI service, or live red-team "
            "monitor is connected. Passing checks does not establish live operation "
            "or operator approval."
        ),
    }


def run_simulation(scenario="normal"):
    """Run a single offline simulation tick."""
    return _simulate_tick(SolAILattice(), scenario)


def _parse_red_trace(output):
    samples = []
    for line in output.splitlines():
        if not line.startswith("REDTEAM_V1"):
            continue
        match = re.fullmatch(r"REDTEAM_V1 ([1-8]) ([01]) (\d{1,3}) ([0-3]) ([01]) ([01]) ([01])", line)
        if match is None:
            raise ValueError("invalid RTL monitor sample")
        tick, valid, code, severity, frozen, all_stop, zeroized = map(int, match.groups())
        if tick != len(samples) + 1 or code > 255:
            raise ValueError("invalid RTL monitor sample sequence")
        samples.append({
            "alert_valid": bool(valid), "alert_code": code, "alert_severity": severity,
            "frozen": bool(frozen), "all_stop": bool(all_stop), "zeroized": bool(zeroized),
        })
    if len(samples) != 8:
        raise ValueError("incomplete RTL monitor trace")
    return samples


def _run_red_monitor():
    compiler, runtime = shutil.which("iverilog"), shutil.which("vvp")
    if compiler is None or runtime is None:
        raise RuntimeError("Icarus Verilog tools iverilog and vvp are required on PATH")
    try:
        with tempfile.TemporaryDirectory() as directory:
            executable = str(Path(directory) / "red_team.vvp")
            subprocess.run(
                [compiler, "-g2012", "-s", "red_team_monitor_tb", "-o", executable,
                 str(RED_TESTBENCH), str(RED_MONITOR)],
                check=True, capture_output=True, text=True, timeout=30,
            )
            result = subprocess.run(
                [runtime, executable], check=True, capture_output=True, text=True, timeout=30,
            )
    except subprocess.CalledProcessError as error:
        details = (error.stderr or error.stdout or "").strip()
        raise RuntimeError("RTL simulator failed (exit {}): {}".format(
            error.returncode, details or "no diagnostic output"
        )) from error
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("RTL simulator could not complete: " + str(error)) from error
    try:
        return _parse_red_trace(result.stdout)
    except ValueError as error:
        raise RuntimeError("Invalid RTL simulator output: " + str(error)) from error


def run_timeline():
    """Run offline RTL and use its sampled outputs alongside simulated lattice ticks."""
    samples = _run_red_monitor()
    lattice = SolAILattice()
    scenarios = ("normal", "red-alert", "hold", "red-latched",
                 "red-clear", "normal", "normal", "red-severe")
    return {
        "mode": "offline_simulation",
        "notice": (
            "Sequential simulated ticks only, not live monitoring or concurrent "
            "operation. Red-team signals come from an offline RTL testbench, "
            "not a live monitor."
        ),
        "timeline": [_simulate_tick(lattice, scenario, sample)
                     for scenario, sample in zip(scenarios, samples)],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--scenario", choices=("normal", "hold", "red-alert", "red-unknown"),
                           help="select a simulated scenario")
    selection.add_argument("--timeline", action="store_true",
                           help="simulate an alert and HOLD recovery over multiple ticks")
    args = parser.parse_args(argv)
    try:
        result = run_timeline() if args.timeline else run_simulation(args.scenario or "normal")
    except RuntimeError as error:
        parser.exit(2, "Simulation error: " + str(error) + "\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
