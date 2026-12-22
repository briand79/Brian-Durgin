# Event Horizon CAD downloads

**Exploratory models only.** These files are not approved fabrication designs.
An independent engineering review is required before fabrication or use.

[Download the CAD models and drawings](event-horizon-cad-exploratory-2026-12-20.zip?raw=1)

The ZIP contains 12 STEP models and 12 STL models (11 parts and an assembly),
9 drawings in both SVG and PDF formats, 12 PNG renders, and the generation
and verification reports. Extract the ZIP before opening the files.

The files were generated from the CAD generator at repository revision
`474a9b5410cac27837b36c55d0c892c9f444c64a`. Its 75 internal checks passed;
those checks do not establish fit, strength, safety, or fabrication readiness.
The [generator and setup instructions](../event-horizon/code/cad_solids_2026-12-20/README.md)
remain available to regenerate the output.

`SHA256SUMS` records the download's checksum. For example, in PowerShell:

```powershell
Get-FileHash .\event-horizon-cad-exploratory-2026-12-20.zip -Algorithm SHA256
```

Compare the displayed hash with the value in `SHA256SUMS`.
