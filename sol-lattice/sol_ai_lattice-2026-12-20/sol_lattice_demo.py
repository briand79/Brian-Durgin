"""Demonstrate a simulated HOLD and recovery to IDLE."""

import argparse
import json

from sol_ai_lattice import SECTORS, SolAILattice, validate_ratio


def show_tick(lattice, label, frame):
    was_held = lattice.status_report()["state"] == "HOLD"
    record = lattice.tick(frame)
    status = lattice.status_report()
    release = status["release"]
    print("\nTick {} - {}: {}".format(record["tick_number"], label, status["state"]))
    print("  Peak: {:.3f}; composite: {:.3f}".format(record["peak"], record["composite"]))
    if status["state"] == "HOLD":
        print("  Last HOLD triggers:")
        for reason in status["last_hold_triggers"]:
            print("    - " + reason)
        if release["last_frame_blockers"]:
            print("  Current release blockers:")
            for blocker in release["last_frame_blockers"]:
                print("    - " + blocker)
        else:
            print("  No blockers on this frame.")
        print("  Calm progress: {}/{}; {} more required.".format(
            release["calm_ticks"], release["required_calm_ticks"],
            release["remaining_calm_ticks"],
        ))
    elif was_held:
        print("  HOLD cleared; the calm counter has reset.")
    else:
        print("  No lattice HOLD is active.")
    return {"label": label, "input": dict(frame), "record": record, "status": status}


def interactive_scenario():
    print("Available sectors: " + ", ".join(SECTORS))
    sector = input("Sector [electric]: ").strip().lower().replace(" ", "_") or "electric"
    if sector not in SECTORS:
        raise ValueError("unknown sector: " + sector)
    text = input("Sector value (1 = neutral, 0 to 100000) [2]: ").strip()
    try:
        value = float(text) if text else 2.0
    except ValueError as exc:
        raise ValueError("sector value must be a number from 0 to 100000") from exc
    value, fault = validate_ratio(value)
    if fault:
        raise ValueError("sector value must be a finite number from 0 to 100000")
    return sector, value


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a simulation-only HOLD recovery demo.")
    parser.add_argument("--interactive", action="store_true",
                        help="choose the simulated sector and value")
    parser.add_argument("--output", metavar="FILE",
                        help="save a JSON timeline to a new file without overwriting")
    args = parser.parse_args(argv)
    print("Sol Lattice demo - simulated inputs only; no hardware control.")
    try:
        sector, value = interactive_scenario() if args.interactive else ("electric", 2.0)
    except EOFError:
        parser.error("input ended before the scenario was complete")
    except ValueError as error:
        parser.error(str(error))
    lattice = SolAILattice()
    neutral = {name: 1.0 for name in SECTORS}
    stressed = dict(neutral, **{sector: value})
    print("Sample input: {} = {:g}; other sector inputs = 1.0.".format(sector, value))
    print("Recovery: all sector inputs return to 1.0.")
    print("Release needs {} consecutive calm ticks:".format(lattice.required_calm_ticks))
    for condition in lattice.status_report()["release"]["conditions"]:
        print("  - " + condition)
    print("  Reset limit: {:.3f}".format(lattice.reset_limit))

    timeline = [
        show_tick(lattice, "simulated input" if args.interactive else "simulated stress", stressed)
    ]
    for tick in range(1, lattice.required_calm_ticks + 2):
        entry = show_tick(lattice, "neutral input {}".format(tick), neutral)
        timeline.append(entry)
        if entry["status"]["state"] == "IDLE":
            break
    else:
        parser.exit(1, "Recovery did not reach IDLE in the expected number of ticks.\n")

    print("\nIDLE does not mean operator approval; proposal-gate checks still apply.")
    if args.output is not None:
        report = {
            "type": "sol_lattice_demo",
            "simulation_only": True,
            "notice": "Simulated inputs only; no hardware control. IDLE is not operator approval.",
            "scenario": {"sector": sector, "value": value, "neutral_value": 1.0},
            "timeline": timeline,
        }
        content = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        try:
            with open(args.output, "x", encoding="utf-8", newline="\n") as output:
                output.write(content)
        except OSError as error:
            parser.exit(1, "Could not save simulation report: {}\n".format(error))
        print("Saved simulation report: " + args.output)


if __name__ == "__main__":
    main()
