# tests — C Omega Simulator OS package tests

Design by Brian Joseph Durgin.

- `test_comega_console.py` — the pytest suite: builds the console and
  drives it over stdin (named nodes, send happy path, both-required
  refusals, laws/addressing refusals, replay, quorum, all-stop,
  zeroize, keys and succession refusals); runs the existing Plane Base
  Omega C suites in a scratch copy at their baselines (315 / 38);
  verifies the C package of record byte-for-byte against the manifest
  below; checks the bundled simulator pages against their sources of
  record; and checks the README honesty statements.
- `c_package_manifest.sha256` — sha256 of all 24 tracked files of the
  Plane Base Omega C package of record, recorded before this package
  was built. The suite re-verifies it to prove the package of record
  stayed byte-identical.
