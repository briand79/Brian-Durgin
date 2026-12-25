"""Format the checked-in simulation report as a conservative local status view."""

import argparse
import html
import json
import pathlib
import sys


DEFAULT_REPORT = (
    pathlib.Path(__file__).resolve().parent
    / "reports"
    / "simulation-report.json"
)
ALLOWED_STATES = {"HOLD", "IDLE"}


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def _reject_nonfinite(value):
    raise ValueError("non-standard JSON number: " + value)


def build_phone_status_view(report, source_name):
    """Return a minimized simulation-only view without inferring live health."""
    if not isinstance(report, dict):
        raise ValueError("report must be a JSON object")
    if report.get("type") != "sol_lattice_demo" or report.get("simulation_only") is not True:
        raise ValueError("report must be a simulation-only Sol Lattice demo export")
    if not isinstance(source_name, str) or not source_name.strip():
        raise ValueError("source_name must be a nonempty string")

    timeline = report.get("timeline")
    if not isinstance(timeline, list) or not timeline:
        raise ValueError("report timeline must be a nonempty list")

    frames = []
    previous_tick = 0
    for index, entry in enumerate(timeline):
        label = "timeline[{}]".format(index)
        if not isinstance(entry, dict):
            raise ValueError(label + " must be an object")
        record = entry.get("record")
        status = entry.get("status")
        if not isinstance(record, dict) or not isinstance(status, dict):
            raise ValueError(label + " must contain record and status objects")

        tick = record.get("tick_number")
        if type(tick) is not int or tick <= previous_tick:
            raise ValueError(label + ".record.tick_number must increase")
        previous_tick = tick

        state = status.get("state")
        summary = status.get("summary")
        if not isinstance(state, str) or state not in ALLOWED_STATES:
            raise ValueError(label + ".status.state must be HOLD or IDLE")
        if status.get("advisory_only") is not True:
            raise ValueError(label + ".status.advisory_only must be true")
        if not isinstance(summary, str) or not summary.strip():
            raise ValueError(label + ".status.summary must be a nonempty string")

        data_quality_fault = status.get("last_frame_data_quality_fault")
        if data_quality_fault is not None and type(data_quality_fault) is not bool:
            raise ValueError(label + ".status data-quality flag must be boolean")
        if data_quality_fault is True:
            data_quality = "reported_fault"
        elif data_quality_fault is False:
            data_quality = "reported_no_fault"
        else:
            data_quality = "unknown"

        frames.append({
            "tick": tick,
            "simulation_state": state,
            "summary": "Unverified simulation reports {}.".format(state),
            "data_quality": data_quality,
            "advisory_only": True,
        })

    return {
        "evidence_mode": "simulation",
        "source_name": pathlib.Path(source_name).name,
        "source_revision": None,
        "source_verification": "not_performed",
        "sample_observed_at": None,
        "freshness": "unknown",
        "network_connection": "not_implemented",
        "live_status_available": False,
        "control_available": False,
        "notice": (
            "Static simulation report only; no live telemetry, phone connection, "
            "or hardware state is read."
        ),
        "frames": frames,
    }


def render_phone_status_html(status_view):
    """Render a validated simulation view without scripts or network resources."""
    quality_labels = {
        "reported_fault": "Fault reported (unverified)",
        "reported_no_fault": "No fault reported (unverified)",
        "unknown": "Unknown",
    }
    cards = []
    for frame in status_view["frames"]:
        cards.append(
            '<li class="card">'
            '<p class="tick">Simulation tick {tick}</p>'
            '<h3 class="state state-{state_class}">{state}</h3>'
            '<p>{summary}</p>'
            '<p class="quality">Data quality: {quality}</p>'
            '</li>'.format(
                tick=frame["tick"],
                state_class=frame["simulation_state"].lower(),
                state=html.escape(frame["simulation_state"]),
                summary=html.escape(frame["summary"]),
                quality=html.escape(quality_labels[frame["data_quality"]]),
            )
        )
    source = html.escape(status_view["source_name"])
    template = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Sol Lattice simulation preview</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; background: #edf2f7; color: #172334; font: 16px/1.5 system-ui, sans-serif; }
main { max-width: 46rem; margin: auto; padding: 1.25rem; overflow-wrap: anywhere; }
h1 { line-height: 1.15; font-size: 1.8rem; }
.notice, .card { background: white; border: 1px solid #b9c9d8; border-radius: .75rem; padding: 1rem; }
.notice { border-left: .35rem solid #a25409; }
.notice p, .card p { margin: .45rem 0; }
.facts { display: grid; grid-template-columns: repeat(auto-fit, minmax(12rem, 1fr)); gap: .5rem; }
.facts div { background: white; border-radius: .5rem; padding: .7rem; }
dt { font-weight: bold; } dd { margin: 0; }
ol { list-style: none; padding: 0; display: grid; gap: .75rem; }
.tick, .quality { color: #46596c; }
.state { margin: .25rem 0; font-size: 1.35rem; }
.state-hold { color: #9c2a1c; } .state-idle { color: #215238; }
</style>
</head>
<body>
<main>
<h1>Sol Lattice simulation</h1>
<section class="notice" aria-label="Simulation notice">
<strong>Offline, unverified simulation only</strong>
<p>Not live telemetry or hardware status. No phone connection is implemented.
This page cannot control anything. IDLE is not operator approval.</p>
<p>This is a static snapshot; it does not update automatically.</p>
</section>
<h2>Snapshot details</h2>
<dl class="facts">
<div><dt>Source file</dt><dd>{source}</dd></div>
<div><dt>Source verification</dt><dd>Not performed</dd></div>
<div><dt>Observation time</dt><dd>Unknown</dd></div>
<div><dt>Freshness</dt><dd>Unknown</dd></div>
<div><dt>Live status</dt><dd>Unavailable</dd></div>
<div><dt>Control</dt><dd>Disabled</dd></div>
</dl>
<h2>Simulation timeline</h2>
<ol>
{cards}
</ol>
</main>
</body>
</html>
"""
    before_source, _, after_source = template.partition("{source}")
    before_cards, _, after_cards = after_source.partition("{cards}")
    return before_source + source + before_cards + "\n".join(cards) + after_cards


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Print a minimized, simulation-only status view from a local JSON report."
    )
    parser.add_argument(
        "--input",
        default=str(DEFAULT_REPORT),
        help="local simulation report JSON path (defaults to simulation-report.json)",
    )
    parser.add_argument(
        "--html-output",
        help="write a new offline HTML preview (existing files are not overwritten)",
    )
    args = parser.parse_args(argv)

    try:
        with pathlib.Path(args.input).open(encoding="utf-8") as handle:
            report = json.load(
                handle, object_pairs_hook=_unique_object,
                parse_constant=_reject_nonfinite,
            )
    except (OSError, UnicodeError, ValueError, RecursionError) as error:
        print("Could not read simulation report: " + str(error), file=sys.stderr)
        return 2

    try:
        status_view = build_phone_status_view(report, pathlib.Path(args.input).name)
    except ValueError as error:
        print("Invalid simulation report: " + str(error), file=sys.stderr)
        return 2

    if args.html_output:
        content = render_phone_status_html(status_view)
        try:
            with open(args.html_output, "x", encoding="utf-8", newline="\n") as output:
                output.write(content)
        except (OSError, UnicodeError) as error:
            print("Could not save simulation preview: " + str(error), file=sys.stderr)
            return 2
        print("Saved offline simulation preview: " + args.html_output)
    else:
        print(json.dumps(status_view, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
