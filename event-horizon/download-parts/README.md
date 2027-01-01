# Event Horizon Download Parts

This package builds and verifies smaller downloads of the Event Horizon
research tree. Run commands from the repository root.

Each part is capped at 4 MiB of uncompressed source content. The former
1 MiB cap could not include the complete 2.6 MB research document; the
larger cap preserves that file intact rather than omitting or truncating it.
Rebuild after staging research changes to keep archives and checksums current.

```powershell
python .\event-horizon\download-parts\build_parts.py
python -m unittest discover -s .\event-horizon\download-parts -v
```

See the generated [downloads README](downloads/README.md) for the current
archives, hashes, and restore instructions.

## Contents

- [downloads/](downloads/)
- [build_parts.py](build_parts.py)
- [load_parts.py](load_parts.py)
- [test_build_parts.py](test_build_parts.py)
- [test_load_parts.py](test_load_parts.py)

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 5 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [downloads/](downloads/README.md)

## Manifest

- [build_parts.py](build_parts.py)
- [load_parts.py](load_parts.py)
- [README.md](README.md)
- [test_build_parts.py](test_build_parts.py)
- [test_load_parts.py](test_load_parts.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
