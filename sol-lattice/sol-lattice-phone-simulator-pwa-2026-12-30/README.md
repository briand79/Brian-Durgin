# Sol Lattice AI Omega Prime: Phone Simulator Update, Installable PWA and Automated Test Suite (2026-12-30)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Added on briand79/Brian-Durgin under `sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/`.

## Contents

- `phone_simulator_omega_prime.html`: self-contained offline phone simulator branded Sol Lattice AI Omega Prime. Keeps the existing offline sector simulation (same model, verified for parity against the existing page) and adds the six-band IPv4 node mapper (nodes 1..255, Sol 0 refused, Node 255 Science at 10.246.0.255), 17-byte binary G255 envelope builder and inspector in plaintext and ChaCha20-Poly1305 modes, All-Stop on flag bit 2 (0x04), the Eight Laws gate with final latched Law 0 and Law 1 denials, the 7-of-11 quorum with 3/3/3/2 blocs (seats are nodes 1..11; command nodes 12..15 hold no seat), and Galactus-255 Hardened v2 operator token result 6 hot-pull abort and UART 32 bit-period timeout recovery status. No external scripts, styles, fonts or CDNs.
- `manifest.webmanifest`, `sw.js`, `icons/icon-192.png`, `icons/icon-512.png`, `icons/apple-touch-icon.png`: installable PWA for Android and iPhone home screens. The page carries the manifest link, theme-color, apple-mobile-web-app meta tags and apple-touch-icon, registers `sw.js`, and has an Install App button wired to `beforeinstallprompt` plus an iOS Add to Home Screen hint.
- `test_phone_simulator.py`: pytest suite that checks the existing phone and laptop simulator pages on main and the new page, runs the page JavaScript in node, and compares mappings and envelopes with `sol_lattice_udp_gateway.py` and `sol_lattice_wire_codec.py`.
- `.github/workflows/phone-simulator-tests.yml`: GitHub Actions workflow that runs the suite on push to main, pull requests and manual dispatch.
- `pytest_phone_sim.log`, `phone_sim_summary_2026-12-30.json`, `SHA256SUMS.txt`: live verification output.

## GitHub Pages deployment

`.github/workflows/deploy-phone-simulator.yml` still copies `sol-lattice/sol_ai_lattice-2026-12-20/phone_simulator.html` to `index.html` and `laptop_scenario.html` to `laptop-scenario.html`. It also copies `phone_simulator_omega_prime.html`, `manifest.webmanifest`, `sw.js` and the PWA icons into the Pages artifact, and it triggers on changes to `sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/**`. Service workers require HTTPS, which GitHub Pages provides.

## Status

Simulation and advisory only. GitHub Pages publishes the installable files after this change is merged to `main`. Nothing in this package claims a phone install has already happened.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 8 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [icons/](icons/README.md)

## Manifest

- [manifest.webmanifest](manifest.webmanifest)
- [phone_sim_summary_2026-12-30.json](phone_sim_summary_2026-12-30.json)
- [phone_simulator_omega_prime.html](phone_simulator_omega_prime.html)
- [pytest_phone_sim.log](pytest_phone_sim.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sw.js](sw.js)
- [test_phone_simulator.py](test_phone_simulator.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
