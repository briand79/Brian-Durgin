# Event Horizon: start here

These are theoretical research materials, not a working drive or evidence
that a physical energy source has been demonstrated.

Use the [shortcuts](shortcuts.md) for concise links to historical documents.

- [Interacting-fields corner study](../INTERACTING_FIELDS_CORNER_2026-12-27.md):
  supplied paper study, marked not of record and not independently checked here.
- [Gate 07 research cheat sheet](GATE_07_RESEARCH_CHEAT_SHEET.md): the
  reference calculation, interactive calculator, and limits.
- [Event Horizon download parts](../../download-parts/README.md).
- [CAD test guide](../../cad-tests/README.md): optional dependencies and
  exploratory CAD checks; models are not approved fabrication designs.

With Python 3.12, run from the repository root:

```powershell
python .\event-horizon\research\cheat-sheets\RUN_ME.py
```

The launcher runs the Gate 07 research unit tests only, without controlling
hardware or generating CAD. It uses the Python standard library and returns
a nonzero exit code if a test fails. On Linux or macOS, use `python3` and
forward slashes. See the [repository setup guide](../../../docs/SETUP.md) for
optional CAD and test dependencies.
