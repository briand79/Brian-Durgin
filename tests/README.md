# Repository Tests

These tests cover repository setup, navigation generation, shareable indexes,
start-page links, and Windows launchers. Run from the repository root:

```powershell
python -m unittest -v tests.test_setup_lattice tests.test_generate_directory_navigation tests.test_generate_shareable_file_index tests.test_cheat_sheet_launchers tests.test_start_page_links
```

The Windows GUI and launcher cases are skipped when their platform
requirements are unavailable. These checks do not establish deployment or
hardware readiness.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 8 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [__init__.py](__init__.py)
- [README.md](README.md)
- [test_cheat_sheet_launchers.py](test_cheat_sheet_launchers.py)
- [test_generate_directory_navigation.py](test_generate_directory_navigation.py)
- [test_generate_shareable_file_index.py](test_generate_shareable_file_index.py)
- [test_omega_prime_launcher.py](test_omega_prime_launcher.py)
- [test_setup_lattice.py](test_setup_lattice.py)
- [test_start_page_links.py](test_start_page_links.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
