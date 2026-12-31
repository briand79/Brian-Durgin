# Galactus-255 AES-256-GCM RTL core (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Chip coding inventory item C2. This package adds an AES-256-GCM AEAD core to the
Galactus-255 chip line. Per Brian's R1 ruling (2026-12-31), both ciphers are
kept: this AES-256-GCM core sits alongside the existing ChaCha20-Poly1305 AEAD
(`aead_chacha20_poly1305.v`, `chacha20_core.v`, `poly1305_core.v`), which is
unchanged; the specification is not amended and no ChaCha code is removed or
altered. The ChaCha AEAD regression bench still passes 23 of 23 (see
`RESULTS.md`).

The engine matches the behaviour of the repository C reference
(`sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/advanced_coding_2026_12_18/c_crypto/aes_gcm.c`,
OpenSSL EVP): 32-byte key, 12-byte IV, 16-byte tag. Decryption verifies the tag
before releasing plaintext; on an authentication failure the data region in the
buffer is zeroed and the operation completes with `tag_ok = 0`, as the C
reference zeroes its output on failure.

Paper and simulation only. No physical board was used, nothing was flashed,
and no real keys, secrets, or keystores are included; every key in the
testbenches is a published test vector.

## Deliverables

- `rtl/aes256_core.v` FIPS-197 AES-256 block encryption (the only direction GCM uses), one round per clock, combinational key expansion
- `rtl/ghash_core.v` one GHASH step over GF(2^128), NIST SP 800-38D section 6.3
- `rtl/aead_aes256_gcm.v` buffer-based AEAD engine: encrypt in place plus tag, decrypt with verify-then-decrypt and zero-on-failure
- `tb/tb_aes256_core.v` AES block KATs (FIPS-197 Appendix C.3, all-zero) and a GHASH multiply check
- `tb/tb_aes256_gcm.v` published GCM test cases 13-16, encrypt and decrypt, plus tag, ciphertext, AAD, key, and IV tamper refusals
- `test_aes256_gcm.py` pytest runner driving Icarus Verilog over both benches and the ChaCha20-Poly1305 regression bench
- `RESULTS.md` exact test counts from the build run
- `SHA256SUMS.txt` hashes of the tracked files in this folder

## Interface

`aead_aes256_gcm` works on a byte-addressed buffer with combinational read and
synchronous write. AAD occupies `[aad_off, aad_off + aad_len)` and data
occupies `[data_off, data_off + data_len)`; each length is at most 2047 bytes.
Pulse `start` with `encrypt` set for encryption or clear for decryption
(`tag_in` carries the expected tag). `done` pulses at completion; after
encryption `tag_calc` holds the produced tag, and after decryption `tag_ok`
reports the verification result.

## Test vectors

Cases 13-16 are the published AES-256 vectors from McGrew and Viega, *The
Galois/Counter Mode of Operation* (the GCM revised specification), as quoted by
the Go standard library test source. They were cross-checked against the
repository C reference compiled locally against OpenSSL EVP before the RTL was
written; both sources agree on every ciphertext and tag byte.

## Quickstart

```sh
python3 -m pytest -v sol-lattice/galactus255-aes256gcm-2026-12-31/test_aes256_gcm.py
iverilog -g2005 -o /tmp/tb_gcm.vvp \
  sol-lattice/galactus255-aes256gcm-2026-12-31/tb/tb_aes256_gcm.v \
  sol-lattice/galactus255-aes256gcm-2026-12-31/rtl/aes256_core.v \
  sol-lattice/galactus255-aes256gcm-2026-12-31/rtl/ghash_core.v \
  sol-lattice/galactus255-aes256gcm-2026-12-31/rtl/aead_aes256_gcm.v
vvp /tmp/tb_gcm.vvp
```

Status: staged for a GitHub pull request; not merged.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [rtl/](rtl/README.md)
- [tb/](tb/README.md)

## Manifest

- [README.md](README.md)
- [RESULTS.md](RESULTS.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_aes256_gcm.py](test_aes256_gcm.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
