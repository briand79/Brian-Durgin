# Sol Lattice AI Omega Prime — Unified Launcher (2026-12-30)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

One cross-platform menu and command-line interface for the Sol Lattice AI Omega Prime operating system layer, simulators, gateway, wire codec, host drivers, live bridge, and Verilog simulations.

## Installation

Copy these files into `briand79/Brian-Durgin`:

| Package file | Repository destination |
| --- | --- |
| `sol_lattice_omega_prime_launcher.py` | `tools/launchers/sol_lattice_omega_prime_launcher.py` |
| `SOL_LATTICE_OMEGA_PRIME.cmd` | `tools/launchers/SOL_LATTICE_OMEGA_PRIME.cmd` |
| `test_omega_prime_launcher.py` | `tests/test_omega_prime_launcher.py` |

The six existing launchers remain unchanged. This package adds only new files. Verification logs, this README, and checksums may accompany the package in a separate documentation folder. Regenerate the repository's directory navigation and shareable file index when opening the PR.

## Usage

Windows:

```bat
tools\launchers\SOL_LATTICE_OMEGA_PRIME.cmd
tools\launchers\SOL_LATTICE_OMEGA_PRIME.cmd --check
```

Linux, macOS, or Windows:

```sh
python tools/launchers/sol_lattice_omega_prime_launcher.py
python tools/launchers/sol_lattice_omega_prime_launcher.py --list
python tools/launchers/sol_lattice_omega_prime_launcher.py --check
python tools/launchers/sol_lattice_omega_prime_launcher.py --launch 7
python tools/launchers/sol_lattice_omega_prime_launcher.py --launch ci-sims -- --board
```

Python 3.12 or newer matches the existing Windows launchers. The repository root is found relative to the launcher, so it works from any working directory. Use `--root PATH` to select another repository. `--dry-run` shows what a launch would do, and `--no-browser` prints local URLs without opening a browser.

## Menu

| Number | ID | Action |
| --- | --- | --- |
| 1 | `d-os-ai-hil` | Serves a local browser dashboard from the existing `D_OS_AI_HIL` simulation report. The original package has no standalone GUI. Append `-- --report` to print its report without starting a server. |
| 2 | `plane-os` | Runs `plane_base_omega_os_ops` through its existing `run_all.py`. |
| 3 | `phone` | Opens a local chooser for the original phone simulator and the Sol Lattice AI Omega Prime PWA. The interactive menu also offers each separately. Direct IDs: `phone-original`, `phone-pwa`. |
| 4 | `laptop` | Opens the laptop scenario simulator. |
| 5 | `virtual-board` | Opens the Galactus-255 virtual motherboard simulator. |
| 6 | `gateway` | Starts `sol_lattice_udp_gateway.py` on UDP port 50255, bound by default to `127.0.0.1`. Forward gateway options after `--` to override this. |
| 7 | `codec` | Runs a 17-byte binary and ChaCha20-Poly1305 encode, decode, and tamper-detection demonstration with `sol_lattice_wire_codec.py`. Requires the `cryptography` package and uses a fresh temporary key. |
| 8 | `drivers` | Checks both `sol_lattice_host_driver.py` and `galactus255_host_driver.py` against an in-memory transport. Direct IDs: `sol-driver`, `galactus-driver`. |
| 9 | `live-bridge` | Starts `sol_lattice_live_gui_bridge.py`, which serves its own local web console. |
| 10 | `ci-sims` | Runs `run_ci_sims.sh --all`. Also accepts `--chip`, `--board`, or `--core`. Requires Bash and Icarus Verilog; on Windows, Git Bash is preferred. |

The PWA is served over local HTTP so its service worker can register. Local web servers used by the launcher listen only on `127.0.0.1`. Stop a running server with Ctrl+C.

## Availability

Each component is shown as `[READY]` or `[PENDING PR MERGE]`. The launcher looks in a consolidated `sol-lattice-ai-omega-prime` folder first, then discovers components under `sol-lattice`, including components added by later dated folders. A menu entry with two variants is ready when at least one variant is available; each variant has its own status.

`--list` and `--check` start nothing. `--check` also validates Python syntax and the PWA manifest. Pending components do not make `--check` fail unless `--check --strict` is used. Invalid files return exit code 1. Launching an entirely pending entry returns exit code 3 without a traceback. Other component exit codes are passed through.

## Verification

Run from this package:

```sh
python -m pytest -q test_omega_prime_launcher.py
sha256sum -c SHA256SUMS.txt
```

Run from the installed repository:

```sh
python -m pytest -q tests/test_omega_prime_launcher.py tests/test_cheat_sheet_launchers.py
```

Set `SOL_LATTICE_TEST_ROOT` to a repository when running the packaged tests to include integration checks against its actual components.

- New launcher tests: **66 passed, 0 failed, 1 skipped**. The skipped test executes the Windows launcher natively and runs only on Windows. See `pytest_launcher.log`.
- Existing repository launcher tests, run in a separate copy with the new files added: **3 passed, 0 failed, 28 skipped, 8 subtests passed**. Most existing Windows-specific tests are skipped on Linux.
- Omega audit: both the launcher and its tests contain **0 comments, 0 docstrings, 0 `#` characters, and 0 `$` characters**.
- Actual repository components verified: D_OS_AI_HIL report and dashboard, plane_base_omega_os_ops, phone PWA server, wire codec, and both host drivers.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 6 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [pytest_launcher.log](pytest_launcher.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [SOL_LATTICE_OMEGA_PRIME.cmd](SOL_LATTICE_OMEGA_PRIME.cmd)
- [sol_lattice_omega_prime_launcher.py](sol_lattice_omega_prime_launcher.py)
- [test_omega_prime_launcher.py](test_omega_prime_launcher.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
