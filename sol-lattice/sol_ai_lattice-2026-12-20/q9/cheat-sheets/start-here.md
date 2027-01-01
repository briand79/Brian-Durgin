# Quantum Nine: start here

These documents describe simulation and paper designs; they do not
demonstrate a physical chip. The [code index](../code/README.md) lists the
available implementations and tests, and the historical
[build README](QUANTUM_NINE_BUILD_README.md) gives further context.

For reproducible CLI runs, memory limits and the relationship between Prime,
nine-unit, fault-correction and RTL models, read the [Q9 guide](../README.md).

With Python 3.12, run from the repository root:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\q9\cheat-sheets\RUN_ME.py
```

The launcher runs the Quantum Nine Prime Python simulation test only and
returns a nonzero exit code on failure. It does not build RTL or test
hardware. On Linux or macOS, use `python3` and forward slashes. For separate
system-tool requirements, see the [setup guide](../../../../docs/SETUP.md).
For interrupted checks, see the [recovery guide](../../../../docs/recovery-guide.md).

## Short links to historical post kits

- [Original build film](build-film.md)
- [Build film, A89 update](build-film-a89.md)

These pages link to historical post text, not videos or evidence of hardware.
