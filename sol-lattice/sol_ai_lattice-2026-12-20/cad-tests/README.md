# CAD pipeline tests

This folder tests the **Event Horizon exploratory CAD generator** in the Sol
Lattice repository; it does not test the separate Lattice PCB designs. The
models are not approved fabrication designs. Passing these checks does not
establish fit, strength, safety, or fabrication readiness.

## Run

Use Python 3.12 in a virtual environment and install the pinned dependencies
from the repository root:

```powershell
python -m pip install -r .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon\code\cad_solids_2026-12-20\requirements-cad.txt
python -m unittest discover -s .\sol-lattice\sol_ai_lattice-2026-12-20\cad-tests -p test_cad_pipeline.py -v
```

The test generates outputs in a temporary directory, runs the generator's
verification checks, reopens STEP and STL models, parses SVG drawings, checks
PDF file boundaries, and opens PNG renders. It may take several minutes; its
generator subprocess has a 20-minute timeout. The repository CI runs this full
integration test on Linux.

To check the separately packaged CAD download and its checksum:

```powershell
python -m unittest discover -s .\sol-lattice\sol_ai_lattice-2026-12-20\cad-downloads -p test_cad_download.py -v
```

That test checks the archive's checksum and contents; it is not a substitute
for generating and opening the models.

## Related files

- [Generator and setup instructions](../event-horizon/code/cad_solids_2026-12-20/README.md)
- [Exploratory CAD download](../cad-downloads/README.md)
- [`test_cad_pipeline.py`](test_cad_pipeline.py)

An independent engineering review is required before fabrication or use.
