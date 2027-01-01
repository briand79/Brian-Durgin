"""Demonstrate a simulated HOLD and recovery to IDLE."""

import argparse
import json
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from sol_ai_lattice import QUORUM_REQUIRED, SECTORS, SolAILattice, validate_ratio


def show_tick(lattice, label, frame, simulated_key=False, simulated_approval=False,
              simulated_stop=False):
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
    gate = lattice.proposal_gate(
        record, QUORUM_REQUIRED, operator_chip_present=simulated_key,
        operator_approved=simulated_approval, signature_valid=True, all_stop=simulated_stop,
    )
    passed = gate == "OPERATOR_APPROVED_EXECUTION_PERMITTED"
    print("  Simulated proposal gate: {} ({})".format(
        "PASSED" if passed else "LOCKED", gate,
    ))
    return {
        "label": label, "input": dict(frame), "record": record, "status": status,
        "simulated_proposal_gate": gate,
    }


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


def write_timeline_svg(path, timeline):
    cards = []
    y = 90
    for entry in timeline:
        record, status, frame = entry["record"], entry["status"], entry["input"]
        release = status["release"]
        lines = []
        if status["state"] == "HOLD":
            lines.append("Calm ticks: {}/{}; {} more required.".format(
                release["calm_ticks"], release["required_calm_ticks"],
                release["remaining_calm_ticks"],
            ))
            for title, items in (
                ("Last HOLD triggers", status["last_hold_triggers"]),
                ("Current release blockers", release["last_frame_blockers"]),
            ):
                lines.extend(textwrap.wrap(
                    "{}: {}".format(title, "; ".join(items) if items else "None."),
                    width=82,
                ))
        else:
            lines.append("No HOLD is active; IDLE is not operator approval.")
        lines.append("Simulated proposal gate: {}.".format(entry["simulated_proposal_gate"]))
        card_height = 180 + len(lines) * 19
        state_color = "#b03425" if status["state"] == "HOLD" else "#17643b"
        card = [
            '<g id="tick-{}">'.format(record["tick_number"]),
            '<rect x="36" y="{}" width="650" height="{}" rx="8" '
            'fill="#f7f9fc" stroke="#bcc9d8"/>'.format(y, card_height),
            '<circle cx="18" cy="{}" r="7" fill="{}"/>'.format(y + 24, state_color),
            '<text x="54" y="{}" font-size="17" font-weight="bold" fill="{}">'
            'Tick {} - {}: {}</text>'.format(
                y + 29, state_color, record["tick_number"],
                escape(entry["label"]), escape(status["state"])
            ),
            '<text x="54" y="{}">Simulated sector inputs (1 = neutral; '
            '8 significant digits):</text>'.format(y + 52),
        ]
        for index, name in enumerate(SECTORS):
            x = 54 + (index // 5) * 205
            row_y = y + 72 + (index % 5) * 17
            card.append('<text x="{}" y="{}">{}: {}</text>'.format(
                x, row_y, escape(name), escape(format(frame[name], ".8g"))
            ))
        for index, line in enumerate(lines):
            card.append('<text x="54" y="{}">{}</text>'.format(
                y + 170 + index * 19, escape(line)
            ))
        card.append("</g>")
        cards.extend(card)
        y += card_height + 20
    height = y + 35
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 720 {height}">
<rect width="720" height="{height}" fill="white"/>
<g font-family="sans-serif" font-size="13" fill="#172334">
<text x="360" y="27" text-anchor="middle" font-size="19" font-weight="bold">Sol Lattice simulation timeline</text>
<text x="360" y="50" text-anchor="middle">Advisory only; simulated inputs; no hardware control.</text>
<path d="M 18 105 V {line_end}" stroke="#bcc9d8" stroke-width="2"/>
{cards}
<text x="360" y="{footer}" text-anchor="middle">IDLE does not mean operator approval.</text>
</g>
</svg>
""".format(height=height, line_end=y - 20, cards="\n".join(cards), footer=height - 15)
    with open(path, "x", encoding="utf-8", newline="\n") as output:
        output.write(svg)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a simulation-only HOLD recovery demo.")
    parser.add_argument("--interactive", action="store_true",
                        help="choose the simulated sector and value")
    parser.add_argument("--output", metavar="FILE",
                        help="save a JSON timeline to a new file without overwriting")
    parser.add_argument("--timeline-svg", metavar="FILE.svg",
                        help="save a visual timeline to a new SVG file without overwriting")
    parser.add_argument("--simulate-key", action="store_true",
                        help="simulate an operator key being present (not authentication)")
    parser.add_argument("--simulate-approval", action="store_true",
                        help="simulate operator approval (not real authorization)")
    parser.add_argument("--simulate-stop", action="store_true",
                        help="simulate emergency stop for the entire run (no hardware control)")
    args = parser.parse_args(argv)
    if args.timeline_svg is not None and Path(args.timeline_svg).suffix.lower() != ".svg":
        parser.error("visual timeline output must have an .svg extension")
    print("Sol Lattice demo - simulated inputs only; no hardware control.")
    print("Proposal gate uses simulated quorum (7-of-11) and a simulated signature; no real key or VPN is checked, and no real ML-DSA-87 cryptography runs.")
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
        show_tick(lattice, "simulated input" if args.interactive else "simulated stress",
                  stressed, args.simulate_key, args.simulate_approval, args.simulate_stop)
    ]
    for tick in range(1, lattice.required_calm_ticks + 2):
        entry = show_tick(lattice, "neutral input {}".format(tick), neutral,
                          args.simulate_key, args.simulate_approval, args.simulate_stop)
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
            "simulated_authorization": {
                "key_present": args.simulate_key,
                "operator_approved": args.simulate_approval,
                "emergency_stop": args.simulate_stop,
                "notice": "All gate inputs are simulated; no real key or VPN is verified.",
            },
            "timeline": timeline,
        }
        content = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        try:
            with open(args.output, "x", encoding="utf-8", newline="\n") as output:
                output.write(content)
        except OSError as error:
            parser.exit(1, "Could not save simulation report: {}\n".format(error))
        print("Saved simulation report: " + args.output)
    if args.timeline_svg is not None:
        try:
            write_timeline_svg(args.timeline_svg, timeline)
        except OSError as error:
            parser.exit(1, "Could not save visual timeline: {}\n".format(error))
        print("Saved visual timeline: " + args.timeline_svg)


if __name__ == "__main__":
    main()
