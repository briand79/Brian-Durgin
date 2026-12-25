# Setup

The Sol Lattice demos and simulations are advisory only. They do not operate
hardware. Exploratory CAD outputs are not approved fabrication designs.

## Requirements

Install 64-bit Python 3.12, then open a terminal in the repository root.
The setup command creates `.venv` in the repository without changing global
Python packages. Creating the core environment does not download packages.

```powershell
python .\tools\setup_lattice.py
.\.venv\Scripts\python.exe .\sol-lattice\sol_ai_lattice-2026-12-20\sol_lattice_demo.py --interactive
```

On Linux or macOS, use `python3.12 tools/setup_lattice.py` and replace
`.\.venv\Scripts\python.exe` with `.venv/bin/python`.

## Optional components

Pass any combination of these options to install extra Python dependencies
into the same virtual environment. Installation requires network access.

```powershell
python .\tools\setup_lattice.py --tests
python .\tools\setup_lattice.py --cad
python .\tools\setup_lattice.py --bitcoin
```

- `--tests` installs the Python dependencies used by CI. The core Sol Lattice,
  Quantum Nine, and Plane Omega simulations themselves use the standard library.
- `--cad` installs the existing pinned Event Horizon CAD requirements. Use
  Python 3.12; see the [CAD guide](../sol-lattice/sol_ai_lattice-2026-12-20/cad-tests/README.md)
  for generation and verification commands.
- `--bitcoin` installs the existing Python requirements for the
  [test-network prototype](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md).
  Bitcoin Core, a node, and wallets are not installed or configured.

The Windows CAD launcher looks for a virtual environment in its own folder.
To use the root environment from the current PowerShell session, set:

```powershell
$env:CAD_PYTHON = (Resolve-Path .\.venv\Scripts\python.exe).Path
```

Or run its Python generator directly with the root environment. See the
[CAD generator guide](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/code/cad_solids_2026-12-20/README.md)
for details.

## Tests and other tools

See [simulation tests](SIMULATION_TESTS_README.md) for individual commands.
The [run examples](RUN_EXAMPLES.md) and [recovery guide](RECOVERY_GUIDE.md)
cover the main component workflows and interrupted outputs.
The aggregate C and RTL tests also need system tools such as a POSIX shell,
C compiler, `make`, Icarus Verilog, Verilator, Yosys, and nextpnr-ecp5.
The setup command does not install these system tools or run hardware.

Use `--venv PATH` to select another environment. An existing virtual
environment is reused; an existing non-environment directory is not modified.
If installation fails, the command reports the error and exits nonzero.
Do not store secrets or generated wallet data in the repository.
