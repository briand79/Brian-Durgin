# Flash-Fix Test Entrypoint

This folder contains a compatibility test runner for the canonical
[flash-fix package](../../../sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/flash-fix-2026-12-19/README.md).
The RTL, constraints, gated scripts, and package tests are maintained there.

Run the canonical test suite from this folder with:

```sh
python -m unittest -v test_flash_fix.py
```

These checks do not flash hardware. A real flash remains subject to the
canonical package's explicit bench-sign-off and order gates.
