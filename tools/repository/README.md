# Repository Index Tools

These scripts generate repository navigation and shareable file indexes.
Run them from the repository root after staging added or removed files:

```powershell
python .\tools\repository\generate_directory_navigation.py
python .\tools\repository\generate_directory_navigation.py --check
python .\tools\repository\generate_shareable_file_index.py
python .\tools\repository\generate_shareable_file_index.py --check
```

The checks are read-only and use the Git index to identify tracked files.
Review generated pages and do not remove obsolete
pages unless their contents and scope are understood.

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

- [__init__.py](__init__.py)
- [generate_directory_navigation.py](generate_directory_navigation.py)
- [generate_shareable_file_index.py](generate_shareable_file_index.py)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
