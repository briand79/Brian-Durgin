# Plane Omega Prime

Plane Omega Prime is a **paper-and-simulation integration harness** for
exploring decision gates, simulated sector inputs, and Quantum Nine advisory
results. It does not control hardware or establish deployment readiness.
Cryptographic envelopes in this harness use simulated tags, not real
cryptographic protection.

## Run and test

From the repository root, run the integration tests and scenario report:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\plane-omega-prime\code\test_plane_omega_prime.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\plane-omega-prime\code\run_plane_omega_prime.py
```

The runner prints JSON for the scenarios and 2,000 seeded trials. A successful
run means the simulation's checks passed, not that physical safety, security,
certification, or real-world performance has been established.

Run the included component checks separately:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\plane-omega-prime\code\omega_q9_phase_advisory_2026-12-19\test_omega_q9_phase_advisory.py
python .\sol-lattice\sol_ai_lattice-2026-12-20\plane-omega-prime\code\master_addendum_lattice_omega_q9_ai_2026-12-19\test_master_addendum.py
```

These Python checks do not build or test the archived C files.

## Files

- [`code/plane_omega_prime.py`](code/plane_omega_prime.py): simulation harness.
- [`code/omega_q9_phase_advisory_2026-12-19/`](code/omega_q9_phase_advisory_2026-12-19/): phase advisory simulation and tests.
- [`code/verified-fixes-2026-12-19/`](code/verified-fixes-2026-12-19/): archived C source.
- [Integration paper](cheat-sheets/PLANE_OMEGA_PRIME_AI_SYSTEM_PAPER_2026-12-19.md) and [original README](cheat-sheets/PLANE_OMEGA_PRIME_README_2026-12-19.md): design background and historical results.

Quantum Nine is advisory in this model; the proposal flow does not grant it
authority. Physical devices, production keys, deployment, independent audit,
and certification are not demonstrated here.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 1 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [cheat-sheets/](cheat-sheets/README.md)
- [code/](code/README.md)

## Manifest

- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
