"""Format the checked-in simulation report as a conservative local status view."""

import argparse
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


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Print a minimized, simulation-only status view from a local JSON report."
    )
    parser.add_argument(
        "--input",
        default=str(DEFAULT_REPORT),
        help="local simulation report JSON path (defaults to simulation-report.json)",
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

    print(json.dumps(status_view, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
