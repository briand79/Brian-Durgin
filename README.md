# Brian-Durgin

The main Sol AI Lattice repository and subsystem documentation are under
[`sol-lattice/sol_ai_lattice-2026-12-20/`](sol-lattice/sol_ai_lattice-2026-12-20/README.md).

- [`bitcoin/`](bitcoin/README.md) contains the research brief and points to the
  supported Bitcoin code in the Sol AI Lattice subsystem.
- [`lattice/`](lattice/README.md) contains root-level compatibility test
  entrypoints for two dated lattice packages.
- [Shield layers 2 and 3](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/shield_layers23_2026-12-20/README.md)
  contains a paper/simulation study, code, and historical test output.

The repository describes paper and simulation work as such; it does not claim
that hardware has been flashed, fabricated, or deployed.

For runnable suites and their limits, see the [simulation test guide](SIMULATION_TESTS_README.md).

## Sharing

The [exploratory CAD models and drawings](sol-lattice/sol_ai_lattice-2026-12-20/cad-downloads/README.md)
are available as a download. They require independent engineering review
before fabrication. GitHub Actions runs CAD pipeline unit tests and a STEP
round-trip geometry test on Linux and Windows, plus launcher tests on Windows.
On Linux it also generates and checks the models, drawings, and renders.

This repository is public. [`SHAREABLE_FILES.md`](SHAREABLE_FILES.md) links to
every tracked file on the current branch. The
[Event Horizon download package](sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/downloads/README.md)
provides six verified ZIP bundles and a manifest.
