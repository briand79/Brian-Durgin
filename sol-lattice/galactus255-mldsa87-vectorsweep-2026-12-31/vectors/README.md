# ML-DSA-87 published vector sets

The published test-vector files swept by the package in the parent
folder, downloaded unchanged on 2026-12-31. Full provenance, counts,
and the list of cases that cannot be presented through the C1 core's
unmodified host interface are in `PROVENANCE.md` in this folder.

- `acvp_mldsa_sigver_expectedResults.json` — ACVP expected results
  (`testPassed` per test case), filed here.

The two large source files are not filed in this package (each
exceeds the per-file size the GitHub connector snapshot push can
carry); their source URLs and SHA-256 hashes are in `PROVENANCE.md`:

- `mldsa_87_verify_test.json` — C2SP Wycheproof ML-DSA-87 verify set,
  241 tests (71 valid, 170 invalid)
- `acvp_mldsa_sigver_prompt.json` — NIST ACVP ML-DSA sigVer FIPS 204
  prompt file, all parameter sets (180 tests; 60 are ML-DSA-87)

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 3 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [acvp_mldsa_sigver_expectedResults.json](acvp_mldsa_sigver_expectedResults.json)
- [PROVENANCE.md](PROVENANCE.md)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
