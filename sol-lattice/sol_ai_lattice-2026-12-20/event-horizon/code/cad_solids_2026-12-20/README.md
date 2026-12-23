# Event Horizon CAD generator

These are exploratory paper models, not approved fabrication designs. The
generated files and the included clearance calculations do not replace an
independent engineering review.

## Windows setup

Download and extract the source files; do not run the executable from inside a
ZIP. In this directory, open PowerShell and run the following once with 64-bit
Python 3.12 installed:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-cad.txt
```

Double-click `cad_launcher.exe` to generate the models. The launcher is an
unsigned 64-bit Windows program; it is **not standalone** and uses the `.venv`
created above. It creates a new timestamped `cad-output-*` directory beside
the launcher and will not overwrite an existing output directory. Alternatively:

```powershell
.\.venv\Scripts\python.exe .\generate_cad.py C:\path\to\new-cad-output
```

The output includes STEP and STL models, SVG and PDF drawings, PNG renders,
and `verification.json`. A nonzero exit indicates generation or verification
failed; partial output is left in place for inspection. The tests include
geometric bounds checks and stated, simplified clearance assumptions; they
are not a complete assessment of geometry, fit, strength, or safety.

Advanced users may set `CAD_PYTHON` to an existing Python executable with the
same dependencies; otherwise the launcher prefers `.venv` and then `py -3`.
To rebuild the launcher with a Windows GCC toolchain:

```powershell
gcc -std=c11 -O2 -Wall -Wextra -Werror -municode -static cad_launcher.c -o cad_launcher.exe
```

## Verification detail

STEP round trips compare all three geometry-derived bounding-box dimensions
without using cached triangulation. Bounds are recorded to 0.1 mm, so the
subsequent check allows 0.1 mm for rounding. This fixes a previous inconsistency
where cached mesh bounds made some re-opened cable models appear to differ by
several millimetres. Bounding boxes alone do not prove the models are correct.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 32 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [assembly_clearance.py](assembly_clearance.py)
- [build_all.py](build_all.py)
- [build_results.json](build_results.json)
- [cables.py](cables.py)
- [cad_launcher.c](cad_launcher.c)
- [cad_launcher.exe](cad_launcher.exe)
- [cheat_sheet.py](cheat_sheet.py)
- [clearance_results.json](clearance_results.json)
- [DRAWING_ASSEMBLY.svg](DRAWING_ASSEMBLY.svg)
- [DRAWING_B1_NODE_GUSSET_BRACKET.svg](DRAWING_B1_NODE_GUSSET_BRACKET.svg)
- [DRAWING_B2_TRACK_STRIP.svg](DRAWING_B2_TRACK_STRIP.svg)
- [DRAWING_B3_HUB_BRACKET.svg](DRAWING_B3_HUB_BRACKET.svg)
- [DRAWING_B4_CRYSTAL_MOUNT.svg](DRAWING_B4_CRYSTAL_MOUNT.svg)
- [DRAWING_CABLES_C1_C2_C3.svg](DRAWING_CABLES_C1_C2_C3.svg)
- [DRAWING_P_BRASS_PINION.svg](DRAWING_P_BRASS_PINION.svg)
- [DRAWING_P_X_PINION.svg](DRAWING_P_X_PINION.svg)
- [DRAWING_P_Y_PINION.svg](DRAWING_P_Y_PINION.svg)
- [drawings.py](drawings.py)
- [generate_cad.py](generate_cad.py)
- [geometry_bounds.py](geometry_bounds.py)
- [params.py](params.py)
- [parts.py](parts.py)
- [pinions.py](pinions.py)
- [README.md](README.md)
- [renders.py](renders.py)
- [REPORT_CAD_SOLIDS_2026-12-20.md](REPORT_CAD_SOLIDS_2026-12-20.md)
- [requirements-cad.txt](requirements-cad.txt)
- [test_generate_cad.py](test_generate_cad.py)
- [VERIFICATION_CAD_SOLIDS_2026-12-20.txt](VERIFICATION_CAD_SOLIDS_2026-12-20.txt)
- [verify.py](verify.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
