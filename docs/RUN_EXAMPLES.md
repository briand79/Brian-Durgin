# Configuration and run examples

These examples cover the repository's main runnable components. They do not
configure hardware, nodes, or networks. Many historical scripts have their
own interfaces; their folder READMEs and help output remain authoritative.
No component loads this document as a configuration file.

Use Python 3.12 from the repository root. See [setup](SETUP.md) for virtual
environments and optional dependencies. On Linux or macOS, use `python3` and
forward slashes in these paths.

## Sol Lattice advisory demo

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\sol_lattice_demo.py --interactive --output .\my-demo.json --timeline-svg .\my-demo.svg
```

Choose a listed sector and a finite value between 0 and 100000; `1` is
neutral. Both output paths must be new. The input and outputs are simulated,
IDLE is not operator approval, and no hardware is controlled.

## Quantum Nine and Plane Omega Prime

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\q9\cheat-sheets\RUN_ME.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\plane-omega-prime\cheat-sheets\RUN_ME.py
```

These use built-in test inputs, not external configuration. The Q9 launcher
checks the Prime simulation; the Plane launcher runs three Python suites.
Neither establishes a physical chip, security certification, or deployment.
See the [Q9 guide](../sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/START_HERE.md)
and [Plane guide](../sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/START_HERE.md).

## Event Horizon research and CAD

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon\audits\gate07-research-2026-12-20\gate07_calculator.py --radius-m 23 --wall-scale-m 4.1667 --speed-fraction 0.1
```

These are numerical model parameters, not measured physical performance.
`--interactive` prompts for values; `--plot FILE.svg` writes a plot and
**replaces an existing file** at that path. See the
[research cheat sheet](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/cheat-sheets/GATE_07_RESEARCH_CHEAT_SHEET.md)
for limits. No physical source or working drive has been demonstrated.

CAD generation requires the optional pinned dependencies and a **new output
directory**. Follow the [CAD setup guide](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/cad_solids_2026-12-20/README.md).
The models are exploratory, not approved fabrication designs.

## Bitcoin prototype

Use the [Signet configuration example](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/bitcoin-signet.conf.example)
only for a separately configured test node. The
[Bitcoin start guide](../bitcoin/cheat-sheets/START_HERE.md) explains the offline
tests and optional live Signet check. The prototype is not a mainnet wallet.

## Other code and recovery

The [simulation test guide](SIMULATION_TESTS_README.md) lists additional
suites and system-tool requirements. Check each dated package's README before
running it; some require unavailable external inputs or specialized tools.
For a package not listed here, identify its documented arguments, environment
variables, input files, and output paths before making a local example. Start
with test data and new output paths; do not assume one component's settings
apply to another. Keep credentials and personal data out of examples.
For interrupted output and download restoration, see the
[recovery guide](RECOVERY_GUIDE.md).
