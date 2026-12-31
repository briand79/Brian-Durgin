# Vector provenance

The two hex files in this folder are test case 1 (comment "baseline",
result "valid") of the C2SP Wycheproof ML-DSA-87 verification vector set
(`mldsa_87_verify_test.json`, test group key ML_DSA_87_1), as republished
in the OpenSSL project's `evppkey_ml_dsa_87_wycheproof_verify.txt` recipe
file and in the zig-tls project's Wycheproof mirror.

- `wycheproof_tc1_pk.hex` — public key, 2592 bytes (5184 hex chars)
- `wycheproof_tc1_sig.hex` — signature, 4627 bytes (9254 hex chars)
- Message: the 11 bytes `Hello world` (hex `48656c6c6f20776f726c64`)
- Context: empty. Mode: pure ML-DSA (no pre-hash). Expected verdict: valid.

The files were transcribed from the published text on 2026-12-31 and are
proven byte-exact by the tests in this package: a single wrong hex digit
anywhere in the key or signature makes ML-DSA-87 verification fail, and
both the Python reference model used during development and the RTL core
in this package accept the vector and reject one-bit tampered variants.
SHA-256 hashes of both files are recorded in the package SHA256SUMS.txt.
