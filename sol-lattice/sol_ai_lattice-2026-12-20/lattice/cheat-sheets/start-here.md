# Lattice: start here

These dated papers describe simulations and proposed designs, not deployed or
certified systems. [The folder README](README.md) maps the papers and explains
the scope of each check. Network plans can be historical or superseded.

With Python 3.12, run from the repository root:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\lattice\cheat-sheets\RUN_ME.py
```

The launcher runs the advisory core, lifecycle, VLAN simulation, and selected
paper-validator tests in sequence; it stops on failure and does not configure
networks or control hardware. These checks do not verify all paper claims.
On Linux or macOS, use `python3` and forward slashes. See the
[setup guide](../../../../docs/SETUP.md) for optional tools and dependencies.

For an interactive advisory simulation, see the
[Sol Lattice guide](../../README.md).
See the [recovery guide](../../../../docs/recovery-guide.md) for interrupted runs.

Use the [shortcuts](shortcuts.md) for concise links to selected historical
cheat sheets and papers.
