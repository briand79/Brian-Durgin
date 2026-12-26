"""Explore hypothetical application scenarios using the Sol Lattice model."""

import argparse
import html
import json
import sys
from pathlib import Path
from string import Template

from phone_read_only_status import _reject_nonfinite, _unique_object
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

STATE_TEAM_LABELS = {"HOLD": "Red Team", "IDLE": "Green Team"}


def _record_tick(lattice, frame):
    record = lattice.tick(frame)
    status = lattice.status_report()
    return {
        "tick": record["tick_number"],
        "input": dict(frame),
        "simulation_state": status["state"],
        "team_display_label": STATE_TEAM_LABELS[status["state"]],
        "data_quality_fault": status["last_frame_data_quality_fault"],
        "last_hold_triggers": status["last_hold_triggers"],
        "release_blockers": status["release"]["last_frame_blockers"],
        "remaining_calm_ticks": status["release"]["remaining_calm_ticks"],
        "modeled_peak": record["peak"],
        "modeled_composite": record["composite"],
        "rapid_increase_detected": bool(record["spike"]),
        "modeled_cascades": record["cascades"],
    }


def _summarize_timeline(timeline):
    holds = [item["tick"] for item in timeline if item["simulation_state"] == "HOLD"]
    final = timeline[-1]["simulation_state"]
    return {
        "simulated_ticks": len(timeline),
        "hold_ticks": len(holds),
        "first_hold_tick": holds[0] if holds else None,
        "final_simulation_state": final,
        "final_team_display_label": STATE_TEAM_LABELS[final],
    }


def _append_neutral_recovery(lattice, timeline):
    neutral = {sector: 1.0 for sector in SECTORS}
    for _ in range(lattice.required_calm_ticks + 1):
        timeline.append(_record_tick(lattice, neutral))
        if timeline[-1]["simulation_state"] == "IDLE":
            break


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
    timeline = [_record_tick(lattice, initial)]
    _append_neutral_recovery(lattice, timeline)
    return {
        "scenario": name,
        "label": scenario["label"],
        "description": scenario["description"],
        "stress_sector": scenario["sector"],
        "simulated_value": value,
        "simulation_only": True,
        "timeline": timeline,
        "overview": _summarize_timeline(timeline),
    }


def simulate_sequence(name, values):
    """Run exactly the supplied simulated ticks on an independent lattice."""
    if name not in SCENARIOS:
        raise ValueError("unknown application scenario")
    values = tuple(values)
    if not values:
        raise ValueError("at least one sequence value is required")
    clean_values = []
    for value in values:
        clean, fault = validate_ratio(value)
        if fault:
            raise ValueError("simulated value must be a finite number from 0 to 100000")
        clean_values.append(clean)
    scenario = SCENARIOS[name]
    lattice = SolAILattice()
    neutral = {sector: 1.0 for sector in SECTORS}
    timeline = [
        _record_tick(lattice, dict(neutral, **{scenario["sector"]: value}))
        for value in clean_values
    ]
    return {
        "scenario": name,
        "label": scenario["label"],
        "description": scenario["description"],
        "stress_sector": scenario["sector"],
        "simulated_values": clean_values,
        "simulation_only": True,
        "timeline": timeline,
        "overview": _summarize_timeline(timeline),
    }


def build_sequence_report(names, values):
    """Build an offline report for an exact sequence of simulated ticks."""
    values = tuple(values)
    if not values:
        raise ValueError("at least one sequence value is required")
    scenarios = [simulate_sequence(name, values) for name in names]
    return {
        "type": "application_lattice_sequence",
        "simulation_only": True,
        "live_status_available": False,
        "control_available": False,
        "notice": NOTICE,
        "simulated_values": values,
        "scenarios": scenarios,
    }


def _validate_custom_frames(frames):
    if not isinstance(frames, list) or not frames:
        raise ValueError("custom frames must be a nonempty JSON array")
    clean_frames = []
    for index, frame in enumerate(frames):
        if not isinstance(frame, dict):
            raise ValueError("frame {} must be an object".format(index + 1))
        unknown = set(frame) - set(SECTORS)
        if unknown:
            raise ValueError("frame {} has unknown sectors: {}".format(
                index + 1, ", ".join(sorted(unknown))
            ))
        clean = {sector: 1.0 for sector in SECTORS}
        for sector, value in frame.items():
            number, fault = validate_ratio(value)
            if fault:
                raise ValueError(
                    "frame {} sector {} must be a finite number from 0 to 100000"
                    .format(index + 1, sector)
                )
            clean[sector] = number
        clean_frames.append(clean)
    return clean_frames


def _simulate_custom_frames(clean_frames, recover=False):
    lattice = SolAILattice()
    timeline = [_record_tick(lattice, frame) for frame in clean_frames]
    if recover:
        _append_neutral_recovery(lattice, timeline)
        for item in timeline:
            item["input_origin"] = (
                "supplied" if item["tick"] <= len(clean_frames) else "neutral_recovery"
            )
    scenario = {
        "scenario": "custom-frames",
        "label": "Custom sector inputs",
        "description": "Explicit simulated frames; omitted sectors are neutral.",
        "simulation_only": True,
        "timeline": timeline,
        "overview": _summarize_timeline(timeline),
    }
    if recover:
        scenario["recovery"] = {
            "supplied_ticks": len(clean_frames),
            "added_neutral_ticks": len(timeline) - len(clean_frames),
            "max_neutral_ticks": lattice.required_calm_ticks + 1,
            "reached_idle": timeline[-1]["simulation_state"] == "IDLE",
        }
    return scenario


def build_custom_frames_report(frames, recover=False):
    """Run supplied frames, optionally appending simulated neutral recovery."""
    clean_frames = _validate_custom_frames(frames)
    return {
        "type": "application_lattice_custom_frames",
        "simulation_only": True,
        "live_status_available": False,
        "control_available": False,
        "notice": NOTICE,
        "scenarios": [_simulate_custom_frames(clean_frames, recover=recover)],
    }


def build_custom_frames_comparison(named_frames, recover=False):
    """Compare independent frame sequences, optionally adding neutral recovery."""
    if len(named_frames) < 2:
        raise ValueError("at least two frame sequences are required")
    validated = []
    for index, (name, frames) in enumerate(named_frames, 1):
        try:
            clean_frames = _validate_custom_frames(frames)
        except ValueError as error:
            raise ValueError("input {}: {}".format(index, error)) from error
        validated.append((name, clean_frames))
    return {
        "type": "application_lattice_custom_frames_comparison",
        "simulation_only": True,
        "live_status_available": False,
        "control_available": False,
        "notice": NOTICE,
        "runs": [
            {"source_name": name, "scenarios": [_simulate_custom_frames(frames, recover=recover)]}
            for name, frames in validated
        ],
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


def build_comparison(names, values):
    """Run a nonempty iterable of values independently against each scenario."""
    names = tuple(names)
    values = tuple(values)
    if not values:
        raise ValueError("at least one comparison value is required")
    return {
        "type": "application_lattice_comparison",
        "simulation_only": True,
        "live_status_available": False,
        "control_available": False,
        "notice": NOTICE,
        "runs": [
            {"simulated_value": value, "scenarios": build_report(names, value)["scenarios"]}
            for value in values
        ],
    }


def render_comparison(report):
    """Render a static, offline table from a generated comparison."""
    if report["type"] in ("application_lattice_custom_frames",
                          "application_lattice_custom_frames_comparison"):
        if report["type"] == "application_lattice_custom_frames":
            title = "Application lattice custom frame simulation"
            count = len(report["scenarios"][0]["timeline"])
            runs = [{"header": "Custom frames: {} ticks".format(count),
                     "scenarios": report["scenarios"]}]
        else:
            title = "Application lattice custom frame comparison"
            runs = [
                {"header": "Input {}: {} ({} {})".format(
                    index, run["source_name"], len(run["scenarios"][0]["timeline"]),
                    "tick" if len(run["scenarios"][0]["timeline"]) == 1 else "ticks"),
                 "scenarios": run["scenarios"]}
                for index, run in enumerate(report["runs"], 1)
            ]
        explanation = (
            "Each column is an independent simulation. Each supplied frame is one "
            "simulated tick. Omitted sectors are neutral (1.0). "
        )
        if any("recovery" in run["scenarios"][0] for run in runs):
            explanation += (
                "Automatic neutral recovery adds at least one tick and up to four; "
                "the final state may remain HOLD if the limit is reached."
            )
        else:
            explanation += "No extra recovery ticks are added; the final state may remain HOLD."
    elif report["type"] == "application_lattice_sequence":
        title = "Application lattice simulation sequence"
        runs = [{"header": "Sequence: " + ", ".join(str(value) for value in report["simulated_values"]),
                 "scenarios": report["scenarios"]}]
        explanation = (
            "The supplied values are simulated in order, one per tick. No extra "
            "recovery ticks are added; the final state may remain HOLD."
        )
    else:
        title = "Application lattice simulation comparison"
        runs = [{"header": "Input " + str(run["simulated_value"]),
                 "scenarios": run["scenarios"]} for run in report["runs"]]
        explanation = (
            "Each column is an independent simulation. After the first input tick, "
            "neutral ticks continue until IDLE or the recovery limit."
        )
    headers = "".join("<th scope=\"col\" role=\"columnheader\">{}</th>".format(
        html.escape(run["header"])) for run in runs)
    rows = []
    summary_rows = []
    for index, scenario in enumerate(runs[0]["scenarios"]):
        cells = []
        summary_cells = []
        for run in runs:
            timeline = run["scenarios"][index]["timeline"]
            holds = sum(item["simulation_state"] == "HOLD" for item in timeline)
            final = timeline[-1]["simulation_state"]
            mobile_label = '<span class="mobile-label" aria-hidden="true">{}</span>'.format(
                html.escape(run["header"])
            )
            summary_cells.append(
                "<td role=\"cell\">{}Simulated HOLD ticks: {} of {}<br>"
                "Final simulated lattice state: {} / {} label</td>".format(
                    mobile_label, holds, len(timeline), html.escape(final),
                    html.escape(STATE_TEAM_LABELS[final]),
                )
            )
            steps = []
            for item in timeline:
                cascades = [
                    "{}: +{}".format(
                        html.escape(name.replace("_to_", " to ").replace("_", " ")),
                        html.escape(format(delta, ".8g")),
                    )
                    for name, delta in item["modeled_cascades"].items() if delta > 0
                ]
                detail = "; ".join(cascades) if cascades else "No nonzero modeled cascades."
                hold_detail = ""
                if item["simulation_state"] == "HOLD":
                    triggers = "; ".join(html.escape(reason) for reason in item["last_hold_triggers"])
                    blockers = "; ".join(html.escape(reason) for reason in item["release_blockers"])
                    hold_detail = (
                        "<br>Last HOLD triggers: {}"
                        "<br>Current release blockers: {}"
                        "<br>Calm ticks remaining: {}"
                    ).format(triggers or "None reported", blockers or "None", item["remaining_calm_ticks"])
                state = item["simulation_state"]
                label = STATE_TEAM_LABELS[state]
                inputs = [
                    "{}: {}".format(html.escape(name.replace("_", " ")),
                                    html.escape(str(value)))
                    for name, value in item["input"].items() if value != 1.0
                ]
                input_detail = "<br>Simulated inputs: " + (
                    "; ".join(inputs) if inputs else "all sectors neutral (1.0)"
                )
                if "input_origin" in item:
                    input_detail += "<br>Tick source: " + (
                        "supplied frame" if item["input_origin"] == "supplied"
                        else "automatic neutral recovery"
                    )
                modeled = "<br>Modeled peak: {}; composite: {}; rapid increase: {}".format(
                    html.escape(format(item["modeled_peak"], ".8g")),
                    html.escape(format(item["modeled_composite"], ".8g")),
                    "yes" if item["rapid_increase_detected"] else "no",
                )
                steps.append(
                    "<li><strong class=\"state-{}\">Tick {}: {} / {} label</strong>{}{}{}<br>{}</li>"
                    .format(state.lower(), item["tick"], html.escape(state),
                            html.escape(label), input_detail, modeled, hold_detail, detail)
                )
            cells.append("<td role=\"cell\">{}<ol>{}</ol></td>".format(mobile_label, "".join(steps)))
        rows.append("<tr role=\"row\"><th scope=\"row\" role=\"rowheader\">{}</th>{}</tr>".format(
            html.escape(scenario["label"]), "".join(cells)))
        summary_rows.append("<tr role=\"row\"><th scope=\"row\" role=\"rowheader\">{}</th>{}</tr>".format(
            html.escape(scenario["label"]), "".join(summary_cells)))
    teams = ""
    if "team_timeline" in report:
        team_rows = []
        for step in report["team_timeline"]["timeline"]:
            red = step["red_team"]
            event = ("code {}, severity {}".format(red["alert_code"], red["alert_severity"])
                     if red["alert_valid"] else "No event")
            reasons = "; ".join(html.escape(reason) for reason in step["reasons"]) or "None"
            team_rows.append(
                "<tr><th scope=\"row\">{}</th><td>{}</td><td>{}<br>{}</td>"
                "<td>{}</td><td>Frozen: {}; all-stop: {}; zeroized: {}<br>{}</td></tr>".format(
                    step["lattice"]["tick"], html.escape(step["scenario"]),
                    html.escape(step["simulation_checks"]), reasons,
                    html.escape(step["lattice"]["state"]),
                    "yes" if red["frozen"] else "no", "yes" if red["all_stop"] else "no",
                    "yes" if red["zeroized"] else "no", html.escape(event),
                )
            )
        teams = (
            "<h2>Independent Green Team and Red Team demonstration</h2>"
            "<p>This separate offline test uses a fixed scenario and a simulated Red Team RTL "
            "monitor. Its ticks do not correspond to the application comparison above. "
            "Green Team reports checks passed or attention; Red Team reports freeze and "
            "all-stop signals. Neither is the application lattice HOLD.</p>"
            "<div class=\"table-wrap\"><table><thead><tr>"
            "<th scope=\"col\">Tick</th><th scope=\"col\">Scenario</th>"
            "<th scope=\"col\">Green Team checks</th><th scope=\"col\">Demo lattice state</th>"
            "<th scope=\"col\">Red Team simulated monitor</th></tr></thead><tbody>"
            + "".join(team_rows) + "</tbody></table></div>"
        )
    template = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>$title</title>
<style>
body { margin: 0; background: #edf2f7; color: #172334; font: 16px/1.5 system-ui, sans-serif; }
main { max-width: 90rem; margin: auto; padding: 1.25rem; }
.notice { background: white; border-left: .35rem solid #a25409; padding: 1rem; }
.table-wrap { overflow-x: auto; }
table { border-collapse: collapse; background: white; }
th, td { padding: .8rem; border: 1px solid #b9c9d8; text-align: left; vertical-align: top; min-width: 9rem; }
ol { list-style: none; margin: 0; padding: 0; }
li + li { margin-top: .65rem; }
.state-hold { color: #a32015; }
.state-idle { color: #165c30; }
.mobile-label { display: none; }
@media (max-width: 40rem) {
  .comparison, .comparison tbody, .comparison tr, .comparison th, .comparison td { display: block; }
  .comparison thead { position: absolute; width: 1px; height: 1px; overflow: hidden;
    clip: rect(0, 0, 0, 0); white-space: nowrap; }
  .comparison th, .comparison td { min-width: 0; overflow-wrap: anywhere; }
  .comparison .mobile-label { display: block; font-weight: bold; margin-bottom: .4rem; }
}
</style>
</head>
<body>
<main>
<h1>$title</h1>
<div class="notice"><strong>Offline, hypothetical simulation only</strong>
<p>$notice</p></div>
<p>Display labels: lattice HOLD = Red Team; lattice IDLE = Green Team.
These labels do not report the separate team monitor or establish approval,
health, or a live connection.</p>
<p>$explanation On narrow screens, results are stacked; other wide tables can scroll horizontally.</p>
<p>Tick details show nonzero, unitless cascade deltas from the model, rounded
to eight significant digits, not observations or predictions. No nonzero
cascade does not mean a real system is healthy or unaffected.</p>
<p>Modeled peak and composite are unitless and rounded to eight significant digits.
Rapid increase is the model's simulated flag, not a live alert or measurement.</p>
<h2>Simulation overview</h2>
<p>HOLD ticks are counted over the entire simulated timeline. A final IDLE
does not erase earlier HOLD ticks or imply real-world health.</p>
<div class="table-wrap">
<table class="comparison" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">Scenario</th>$headers</tr></thead>
<tbody role="rowgroup">$summary_rows</tbody></table>
</div>
<h2>Tick details</h2>
<div class="table-wrap">
<table class="comparison" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">Scenario</th>$headers</tr></thead>
<tbody role="rowgroup">$rows</tbody></table>
</div>
$teams
</main>
</body>
</html>
"""
    return Template(template).substitute(
        notice=html.escape(report["notice"]), headers=headers, rows="".join(rows),
        summary_rows="".join(summary_rows), teams=teams, explanation=html.escape(explanation),
        title=html.escape(title),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=tuple(SCENARIOS) + ("all",), default="all",
                        help="application scenario to simulate (default: all)")
    values = parser.add_mutually_exclusive_group()
    values.add_argument("--value", type=float, help="first-tick value (default: 2)")
    values.add_argument("--compare", type=float, nargs="+", metavar="VALUE",
                        help="compare invented first-tick values side by side")
    values.add_argument("--sequence", type=float, nargs="+", metavar="VALUE",
                        help="simulate the supplied values in order, one per tick")
    values.add_argument("--frames-json", metavar="FILE",
                        help="simulate hypothetical sector frames from a local JSON file")
    values.add_argument("--compare-frames", nargs="+", metavar="FILE",
                        help="compare two or more local JSON frame sequences")
    outputs = parser.add_mutually_exclusive_group()
    outputs.add_argument("--output", metavar="FILE", help="save JSON to a new file")
    outputs.add_argument("--html-output", metavar="FILE", help="save an offline simulation page")
    parser.add_argument("--team-timeline", action="store_true",
                        help="include the independent offline Green/Red Team RTL demonstration")
    parser.add_argument("--recover", action="store_true",
                        help="append neutral recovery ticks after custom frame inputs")
    args = parser.parse_args(argv)
    if (args.html_output is not None and args.compare is None
            and args.sequence is None and args.frames_json is None
            and args.compare_frames is None):
        parser.error("--html-output requires --compare, --sequence, --frames-json, or --compare-frames")
    if args.team_timeline and args.compare is None:
        parser.error("--team-timeline requires --compare")
    if (args.frames_json is not None or args.compare_frames is not None) and args.scenario != "all":
        parser.error("custom frame inputs cannot be combined with a selected --scenario")
    if args.compare_frames is not None and len(args.compare_frames) < 2:
        parser.error("--compare-frames requires at least two files")
    if args.recover and args.frames_json is None and args.compare_frames is None:
        parser.error("--recover requires --frames-json or --compare-frames")
    names = tuple(SCENARIOS) if args.scenario == "all" else (args.scenario,)
    try:
        if args.compare is not None:
            report = build_comparison(names, args.compare)
        elif args.sequence is not None:
            report = build_sequence_report(names, args.sequence)
        elif args.frames_json is not None:
            with open(args.frames_json, encoding="utf-8-sig") as handle:
                frames = json.load(handle, object_pairs_hook=_unique_object,
                                   parse_constant=_reject_nonfinite)
            report = build_custom_frames_report(frames, recover=args.recover)
        elif args.compare_frames is not None:
            inputs = []
            for index, path in enumerate(args.compare_frames, 1):
                try:
                    with open(path, encoding="utf-8-sig") as handle:
                        frames = json.load(handle, object_pairs_hook=_unique_object,
                                           parse_constant=_reject_nonfinite)
                except (ValueError, RecursionError, OSError) as error:
                    raise ValueError("input {}: {}".format(index, error)) from error
                inputs.append((Path(path).name, frames))
            report = build_custom_frames_comparison(inputs, recover=args.recover)
        else:
            report = build_report(names, args.value if args.value is not None else 2.0)
        if args.team_timeline:
            from green_team_simulation import run_timeline
            report["team_timeline"] = run_timeline()
    except (ValueError, RecursionError) as error:
        parser.error(str(error))
    except (RuntimeError, OSError) as error:
        parser.exit(2, "Simulation error: " + str(error) + "\n")
    content = json.dumps(report, indent=2, allow_nan=False) + "\n"
    destination = args.output if args.output is not None else args.html_output
    if destination is not None:
        file_content = render_comparison(report) if args.html_output is not None else content
        try:
            with open(destination, "x", encoding="utf-8", newline="\n") as output:
                output.write(file_content)
        except (OSError, UnicodeError) as error:
            print("Could not save simulation report: " + str(error), file=sys.stderr)
            return 2
    print(content, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
