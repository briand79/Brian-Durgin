# Testbenches - AES-256-GCM core

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

- `tb_aes256_core.v` AES-256 block KATs (FIPS-197 Appendix C.3 and the all-zero vector) plus a GHASH multiply check taken from GCM test case 14. Result: pass=3 fail=0.
- `tb_aes256_gcm.v` published AES-256 GCM test cases 13-16 from McGrew and Viega, *The Galois/Counter Mode of Operation*, encrypt and decrypt, plus refusals for a flipped tag bit, a flipped ciphertext byte, a flipped AAD byte, a wrong key, and a wrong IV, each refusal verified with the data region zeroed. Result: pass=13 fail=0.

Both benches run under Icarus Verilog through `../test_aes256_gcm.py`.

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

- [README.md](README.md)
- [tb_aes256_core.v](tb_aes256_core.v)
- [tb_aes256_gcm.v](tb_aes256_gcm.v)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
