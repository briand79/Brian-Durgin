# proofs

This simulation model now uses the cap-3 quorum record and distinct
`aead_ok` and `signature_ok` input verdicts for AEAD and ML-DSA-87. Both
must be true for envelope admission; the booleans are assumptions, not
cryptographic checks. The
recorded results were generated on the available shared Windows host, not
an independently cleared host. Older surrounding package and RTL reports
may describe the historical cap-2 model; they were not revalidated here.

A subsequent [GitHub-hosted run](https://github.com/briand79/Brian-Durgin/actions/runs/53299644469)
passed at commit `5c6b4e402ebed74fc2c94e417e383ffb0569429e`. It used a
fresh hosted runner, not an independently accredited or security-cleared host.

This directory index lists tracked files and subfolders. Consult the linked files and project documentation for their purpose and status.

## Contents

- [fuzz.py](fuzz.py)
- [proofs.py](proofs.py)
- [results.json](results.json)
- [run_proofs.py](run_proofs.py)
- [test_proofs.py](test_proofs.py)

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 6 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [fuzz.py](fuzz.py)
- [proofs.py](proofs.py)
- [README.md](README.md)
- [results.json](results.json)
- [run_proofs.py](run_proofs.py)
- [test_proofs.py](test_proofs.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
