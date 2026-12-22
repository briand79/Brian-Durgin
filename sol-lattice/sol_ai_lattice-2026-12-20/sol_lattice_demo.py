"""Demonstrate a simulated HOLD and recovery to IDLE."""

from sol_ai_lattice import SECTORS, SolAILattice


def show_tick(lattice, label, frame):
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
    else:
        print("  HOLD cleared; the calm counter has reset.")
    return status


def main():
    print("Sol Lattice demo - simulated inputs only; no hardware control.")
    lattice = SolAILattice()
    neutral = {name: 1.0 for name in SECTORS}
    stressed = dict(neutral, electric=2.0)
    print("Sample stress: electric = 2.0; other sector inputs = 1.0.")
    print("Recovery: all sector inputs return to 1.0.")
    print("Release needs {} consecutive calm ticks:".format(lattice.required_calm_ticks))
    for condition in lattice.status_report()["release"]["conditions"]:
        print("  - " + condition)
    print("  Reset limit: {:.3f}".format(lattice.reset_limit))

    show_tick(lattice, "simulated stress", stressed)
    for tick in range(1, lattice.required_calm_ticks + 1):
        show_tick(lattice, "neutral input {}".format(tick), neutral)

    print("\nIDLE does not mean operator approval; proposal-gate checks still apply.")


if __name__ == "__main__":
    main()
