# Bundled simulator pages

Design by Brian Joseph Durgin.

Two simulator pages are bundled with the C Omega Simulator OS so the
download carries them with it. Each is a single self-contained HTML
file: open it in any browser (Windows, Mac, Linux, phone) and it runs
offline from the downloaded file. No server, no install.

| File | What it is | Source of record in this repo |
| --- | --- | --- |
| `sol-lattice-offline-simulator.html` | The SOL Lattice Offline Simulator — the operator simulator | `sol-lattice/sol_ai_lattice-2026-12-20/phone_simulator.html` |
| `phone-simulator-omega-prime.html` | The phone simulator — Sol Lattice AI Omega Prime Phone Simulator (the IP-mapping phone one) | `sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/phone_simulator_omega_prime.html` |

These bundled copies are byte-for-byte copies of the published pages on
main as of 2027-01-01 (477,908 bytes and 431,612 bytes), refreshed in the
across-the-board pass after the simulator extension build merged (PR
#151: facility profiles for power, water and wastewater plants, the 15
named sectors with their subsystems, and more) and after the pages were
wired to the Plane Base Omega C engine (sol_c_engine.js embedded in each
page; the pages show "C engine: live" when the module loads, and disable
the C verdicts with a plain notice when it cannot). The console
package's test suite checks the bundled copies against those sources
and will say when they drift.

Live copies, for anyone who prefers the hosted pages:

- SOL Lattice Offline Simulator: https://briand79.github.io/Brian-Durgin/
- Phone simulator: https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html

In the console, the `simulators` command prints these paths and links.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [phone-simulator-omega-prime.html](phone-simulator-omega-prime.html)
- [README.md](README.md)
- [sol-lattice-offline-simulator.html](sol-lattice-offline-simulator.html)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
