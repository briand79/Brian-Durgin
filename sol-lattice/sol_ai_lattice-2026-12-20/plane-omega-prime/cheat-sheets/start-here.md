# Plane Omega Prime: start here

This is a paper-and-simulation integration harness, not a deployed system.
Its simulated authentication tags are not production cryptographic protection.
Read the [subsystem guide](../README.md) for the model and limitations.

With Python 3.12, run from the repository root:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\plane-omega-prime\cheat-sheets\RUN_ME.py
```

The launcher runs the integration, phase-advisory, and master-addendum Python
tests. It stops on failure and does not build the archived C code or control
hardware. On Linux or macOS, use `python3` and forward slashes.

To print the separate scenario report, see the
[subsystem guide](../README.md). Historical papers and reports do not establish
real-world safety, independent audit, or deployment.
For interrupted checks, see the [recovery guide](../../../../docs/recovery-guide.md).

Use the [shortcuts](shortcuts.md) for concise links to the historical papers
and video script.
