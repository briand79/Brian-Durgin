# Recovery and troubleshooting

These instructions cover the main simulation, CAD, and download workflows.
They do not authorize deployment or physical operation. For other historical
packages, consult their own README and preserve original files and evidence.
See the [backup guide](BACKUP.md) for separate file and Git-history backups.

## Python setup or tests

Use Python 3.12 and the [setup guide](SETUP.md). If a dependency is missing,
install the documented optional profile into the intended virtual environment;
check the error before rerunning. The setup command reuses an existing virtual
environment and rejects an existing non-environment directory. Do not remove
or overwrite an existing environment without inspecting it first.

The [test guide](SIMULATION_TESTS_README.md) lists separate suites and
dependencies. A skipped test means its check did not run; a passing simulation
does not establish hardware safety, security, or deployment readiness.

## Sol Lattice simulation report and timeline

The demo creates new JSON and SVG files exclusively and refuses to overwrite
existing ones. If a path already exists, preserve or inspect it and rerun
with a different unused path. If interrupted during a write, inspect the
output before relying on it; it may be partial. When both outputs are
requested, the JSON may already exist if the later SVG write fails. The
simulation starts a fresh in-memory lattice on each run; output files do not
resume an interrupted run.

## Q9 and Plane Omega Prime

The documented cheat-sheet launchers run selected Python checks; they do not
resume previous runs. If a check fails, keep the error output, verify the
Python environment and named test file, and rerun after correcting the cause.
The Plane scenario runner prints JSON to standard output; if you redirect it
to a file, check the exit status and completeness before using the report.
These checks do not build or operate hardware.

## Gate 07 plots

Verify the calculator's input ranges and use a new plot filename to preserve
existing plots: `--plot` can overwrite an existing file. If interrupted,
inspect any output before relying on it. Model output is theoretical and
does not demonstrate a physical source or working drive.

## CAD output

The generator requires a new output directory. A failed stage can leave a
partial directory; retain it for inspection and choose another unused
directory after fixing the reported error. A successful process and its
`verification.json` are not fabrication approval. See the
[CAD guide](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/cad_solids_2026-12-20/README.md)
for environment and verification details.

## Event Horizon downloads

Keep all ZIP parts, `MANIFEST.csv`, `SHA256SUMS`, and the generated downloads
README together. The loader verifies them and refuses to overwrite different
files. If validation or extraction fails, preserve the existing destination,
check the reported error, and obtain a complete matching set; use an unused
destination if existing files differ. An interrupted write may leave partial
files: do not assume they are valid or remove them without inspection.
See the [download instructions](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/downloads/README.md).

## Bitcoin and persistent state

The [transaction recovery guide](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/TRANSACTION_RECOVERY.md)
explains how to handle an uncertain test-network broadcast. Never retry
blindly or discard the manifest. Other packages may have their own persistent
state and recovery rules: inspect their implementation and documentation
before changing data. Keep secrets, wallets, and private records out of Git.

## Other scripts and builds

Before retrying a historical script, C build, or RTL test, record the command,
working directory, exit status, and error. Consult that package's README and
the relevant command or build rules to identify inputs, generated files, and
whether any operation has external effects. Preserve existing inputs and
outputs; use a separate unused destination where supported. Do not assume a
failed operation is safe to repeat or that a generic clean command preserves
your data. If the package does not document recovery, inspect its behavior
before proceeding.
