# Sol Lattice AI Omega Prime — macOS GitHub Actions CI Workflow

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Date: 2026-12-30

## Installation

Copy these files into `briand79/Brian-Durgin`:

- `sol-lattice-macos.yml` to `.github/workflows/sol-lattice-macos.yml`
- All files in this package to `sol-lattice/galactus255-macos-ci-2026-12-30/`

The workflow requires `test_macos_ci_workflow.py` to be present in that package directory because that file contains the portable wire codec and host driver unit checks. After adding the files, regenerate the repository's shareable file index and directory navigation:

```bash
python tools/repository/generate_shareable_file_index.py
python tools/repository/generate_directory_navigation.py
```

Leave the existing gateway and alignment packages unchanged.

## Workflow

`Sol Lattice AI Omega Prime macOS CI` runs on manual `workflow_dispatch`. It uses `macos-15` with a 30-minute timeout and installs Python 3.11, pytest, cryptography, PyYAML, and Homebrew's `icarus-verilog`. PyYAML is used to parse the workflow in its validation tests. The workflow is kept off `push` and `pull_request` so GitHub macOS arm64 runner capacity limits do not cancel pull-request checks; it remains ready to run on demand in GitHub Actions.

1. UDP-50255 gateway: runs `sol-lattice/galactus255-eth-udp-gateway-2026-12-30/test_udp_gateway.py` and requires 293 passed tests.
2. Ethernet/UDP hardware: compiles and runs `tb_eth_udp_bridge.v` with Icarus Verilog and requires 547 passed checks.
3. Sol Lattice wire codec and host drivers: runs 12 portable unit checks against the modules and published vectors in `sol-lattice/galactus255-sol-alignment-2026-12-30/`.
4. P0 alignment end-to-end: runs `test_p0_alignment_e2e.py` against the self-contained CI board RTL, with the alignment package A101 envelope overlay.
5. Workflow validation: checks YAML syntax, triggers, runner, commands, repository paths, and Omega cleanliness.
6. Shareable index: runs `tools/repository/generate_shareable_file_index.py --check` if that checker exists.

Python 3.11 does not expose `socket.IP_PKTINFO`; Python added that constant in 3.12. The gateway step loads a temporary pytest plugin that supplies the macOS value (26) when it is missing. This does not modify the gateway source.

`test_p0_alignment_e2e.py` is portable: Icarus tools resolve through `GALACTUS_EDA_BIN` or `PATH`, and the board RTL defaults to `galactus255-selfcontained-ci-2026-12-30` with the alignment package A101 envelope overlay. The live `.github/workflows/sol-lattice-macos.yml` copy is kept byte-identical to the package workflow when workflow-file pushes are allowed.

## Local verification

```bash
python -m pip install pytest cryptography PyYAML
python -m pytest -v test_macos_ci_workflow.py
shasum -a 256 -c SHA256SUMS.txt
```

Set `SOL_LATTICE_ROOT` to a repository checkout if the test cannot find one automatically. Without a checkout, the test downloads the required alignment files from `main`. Outside GitHub Actions, or with `SOL_LATTICE_CHECK_MAIN=1`, workflow paths are checked against the live `main` branch of `briand79/Brian-Durgin`. Inside GitHub Actions, they are checked against the current checkout by default.

Validation on December 30, 2026 against `main` at `dae018f67f27ae319d61ad69cfa535aa704d84a0`, which includes merged PR #90 and PR #91:

- Workflow and alignment unit tests: 27 passed, 0 failed.
- UDP-50255 gateway: 293 passed.
- Ethernet/UDP hardware testbench: 547/547 checks passed.
- Omega audit of `test_macos_ci_workflow.py`: 0 comments, 0 docstrings, 0 `#` characters, 0 `$` characters.

These checks were run locally on Linux. The workflow has not yet run on a macOS GitHub Actions runner.

## Files

- `sol-lattice-macos.yml`
- `test_macos_ci_workflow.py`
- `pytest_macos_ci.log`
- `README.md`
- `SHA256SUMS.txt` (covers the other four files)

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 5 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [pytest_macos_ci.log](pytest_macos_ci.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sol-lattice-macos.yml](sol-lattice-macos.yml)
- [test_macos_ci_workflow.py](test_macos_ci_workflow.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
