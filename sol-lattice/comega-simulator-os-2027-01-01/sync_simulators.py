import argparse
import shutil
from pathlib import Path


PACKAGE = Path(__file__).resolve().parent
REPO = PACKAGE.parents[1]
PAGES = (
    (
        REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "phone_simulator.html",
        PACKAGE / "simulators" / "sol-lattice-offline-simulator.html",
    ),
    (
        REPO / "sol-lattice" / "sol_ai_lattice-2026-12-20" / "laptop_scenario.html",
        PACKAGE / "simulators" / "laptop-scenario.html",
    ),
    (
        REPO / "sol-lattice" / "sol-lattice-phone-simulator-pwa-2026-12-30"
        / "phone_simulator_omega_prime.html",
        PACKAGE / "simulators" / "phone-simulator-omega-prime.html",
    ),
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    for source, bundled in PAGES:
        if not source.is_file():
            raise FileNotFoundError(f"Simulator source is missing: {source}")
        if args.check:
            if not bundled.is_file() or source.read_bytes() != bundled.read_bytes():
                raise SystemExit(f"Simulator bundle is out of sync: {bundled.name}")
        else:
            shutil.copyfile(source, bundled)
        print(f"{'verified' if args.check else 'synced'} {bundled.name}")


if __name__ == "__main__":
    main()
