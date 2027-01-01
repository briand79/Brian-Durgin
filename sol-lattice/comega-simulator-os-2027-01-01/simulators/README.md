# Bundled simulator pages

Design by Brian Joseph Durgin.

Three simulator pages are bundled with the C Omega Simulator OS so the
download carries them with it. Each is a single self-contained HTML
file: open it in any browser (Windows, Mac, Linux, phone) and it runs
offline from the downloaded file. No server, no install.

| File | What it is | Source of record in this repo |
| --- | --- | --- |
| `sol-lattice-offline-simulator.html` | The SOL Lattice Offline Simulator — the operator simulator | `sol-lattice/sol_ai_lattice-2026-12-20/phone_simulator.html` |
| `laptop-scenario.html` | The laptop scenario simulator | `sol-lattice/sol_ai_lattice-2026-12-20/laptop_scenario.html` |
| `phone-simulator-omega-prime.html` | The phone simulator — Sol Lattice AI Omega Prime Phone Simulator (the IP-mapping phone one) | `sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/phone_simulator_omega_prime.html` |

Run `make sync-simulators` from the package directory to refresh the
bundles from their sources of record. `make check-simulators` and the
package test suite fail if any bundled page is missing or differs from
its source.

The current sources embed the Plane Base Omega C engine
(`sol_c_engine.js`). "C engine: live" means the simulation module loaded,
not that hardware is connected. If the module cannot load, the pages
disable C verdicts and display a notice instead of claiming success.

Live copies, for anyone who prefers the hosted pages:

- SOL Lattice Offline Simulator: https://briand79.github.io/Brian-Durgin/
- Laptop scenario simulator: https://briand79.github.io/Brian-Durgin/laptop-scenario.html
- Phone simulator: https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html

In the console, the `simulators` command prints all three paths and links.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [laptop-scenario.html](laptop-scenario.html)
- [phone-simulator-omega-prime.html](phone-simulator-omega-prime.html)
- [README.md](README.md)
- [sol-lattice-offline-simulator.html](sol-lattice-offline-simulator.html)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
