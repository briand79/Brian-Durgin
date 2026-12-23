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

- [event-horizon-cad-exploratory-2026-12-20.zip](event-horizon-cad-exploratory-2026-12-20.zip)
- [README.md](README.md)
- [SHA256SUMS](SHA256SUMS)
- [test_cad_download.py](test_cad_download.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
