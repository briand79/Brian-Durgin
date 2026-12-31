# RTL - AES-256-GCM core

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

- `aes256_core.v` FIPS-197 AES-256 block encryption, one round per clock after a combinational key expansion into 15 round keys. Byte convention: `block_in[127:120]` is input byte 0.
- `ghash_core.v` one GHASH step, `Y = (Y xor block) * H` in GF(2^128), per NIST SP 800-38D section 6.3, with the spec multiply unrolled combinationally.
- `aead_aes256_gcm.v` buffer-based AEAD engine over the two cores above: encrypt in place plus tag; decrypt verifies first, decrypts in place on success, and zeroes the data region on an authentication failure. It sits alongside the existing ChaCha20-Poly1305 AEAD, which is unchanged (Brian's R1 ruling, 2026-12-31: both ciphers are kept).

Simulation and synthesis prototype only; not hardware-tested.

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

- [aead_aes256_gcm.v](aead_aes256_gcm.v)
- [aes256_core.v](aes256_core.v)
- [ghash_core.v](ghash_core.v)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
