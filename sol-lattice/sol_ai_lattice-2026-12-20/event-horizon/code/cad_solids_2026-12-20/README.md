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
