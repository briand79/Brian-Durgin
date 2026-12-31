# C2 AES-256-GCM RTL - results log (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Toolchain: Icarus Verilog 12.0, pytest from the workspace virtual environment.
All runs are simulation only; no hardware was used.

## Vector cross-check before RTL

The published GCM test cases 13-16 (McGrew and Viega, *The Galois/Counter Mode
of Operation*, as quoted by the Go standard library test source) were first
reproduced with the repository C reference behaviour (OpenSSL EVP AES-256-GCM,
the same calls `aes_gcm.c` makes), compiled and run locally:

- Case 13: tag `530f8afbc74536b9a963b4f1c4cb738b` - matches
- Case 14: ciphertext `cea7403d4d606b6e074ec5d3baf39d18`, tag `d0d1c8a799996bf0265b98b5d48ab919` - matches
- Case 15: ciphertext `522dc1f099567d07f47f37a32a84427d` ... `898015ad` (64 bytes), tag `b094dac5d93471bdec1a502270e3cc6c` - matches
- Case 16: ciphertext `522dc1f099567d07f47f37a32a84427d` ... `cc9f662` (60 bytes), tag `76fc6ece0f4e1768cddf8853bb2d551b` - matches
- AES-256 block: FIPS-197 Appendix C.3 gives `8ea2b7ca516745bfeafc49904b496089`; all-zero gives `dc95c078a2408989ad48a21492842087` - both match

## Bench results

- `tb_aes256_core`: RESULT pass=3 fail=0 (FIPS-197 C.3 block, all-zero block, GHASH case 14 first multiply)
- `tb_aes256_gcm`: RESULT pass=13 fail=0 (cases 13-16 encrypt and decrypt, 8 checks; refusals for flipped tag, flipped ciphertext byte, flipped AAD byte, wrong key, wrong IV, 5 checks, each with the data region verified zeroed)
- ChaCha20-Poly1305 regression (`tb_chacha20_poly1305` in `galactus255-selfcontained-ci-2026-12-30`, unmodified sources): RESULT pass=23 fail=0

## Pytest

`test_aes256_gcm.py`: 4 passed, 0 failed - the two benches above, the ChaCha
regression, and the package layout check.
