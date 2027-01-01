# Simulator directory

The original simulator instructions and limitations are in [README.txt](README.txt).

## What this is

The Plane Omega Prime integrated local simulator: a plain-Python
simulation of the SOL Lattice order pipeline — lattice acts and
simulation addresses, the Eight Laws Rev B gate, the 7-of-11
anti-capture quorum, the simulation envelope, the hash-chained ledger,
Galactus propose-only, Quantum Nine Prime advisory math, and the Plane
Base Omega update gate. Paper and simulation only: the authentication
in this simulator is HMAC-SHA256, labelled simulation everywhere; no
real signing key is used, no AES encryption is performed, and there is
no physical chip, real node, hardware-born key, or deployment in it.

## What's in this folder

- `plane_omega_sim.py` — the simulator library (the pieces listed
  above, plus the end-to-end `run_order` pipeline).
- `run_simulator.py` — runs the positive scenarios and the systematic
  negative sweep, writes `results.json`, prints a summary, and exits
  nonzero on any failure.
- `test_simulator.py` — the unittest suite.
- `results.json` — the recorded results file written by
  `run_simulator.py`.
- `README.txt` — the original full instructions, design notes, and
  honest limits.

## Download and run

Download the whole repository and go to this folder:

```
git clone https://github.com/briand79/Brian-Durgin.git
cd Brian-Durgin/sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/simulator
```

Run the full simulator and negative sweep:

```
python3 run_simulator.py
```

Run the unit tests:

```
python3 -m unittest -v test_simulator.py
```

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

- [plane_omega_sim.py](plane_omega_sim.py)
- [README.md](README.md)
- [README.txt](README.txt)
- [results.json](results.json)
- [run_simulator.py](run_simulator.py)
- [test_simulator.py](test_simulator.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
