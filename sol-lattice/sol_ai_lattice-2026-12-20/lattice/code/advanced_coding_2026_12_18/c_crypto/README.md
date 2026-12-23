C Crypto Verify Path
====================

Paper, simulation and local host testing only. Nothing here is deployed,
certified, or connected to hardware, real nodes, or live keys.

What is built
-------------

AES-256-GCM encrypt and decrypt through OpenSSL EVP in aes_gcm.c.
Key length is fixed at 32 bytes, IV length at 12 bytes, and tag length
at 16 bytes. Additional authenticated data is supported. Decryption
fails closed on a bad tag, ciphertext, AAD, key, or IV, and zeroizes
the output buffer on failure.

ML-DSA-87 signature verification from FIPS 204 in mldsa87_verify.c,
with Keccak-f1600, SHAKE128, and SHAKE256 in keccak.c. Parameters are
n 256, q 8380417, k 8, l 7, eta 2, tau 60, beta 120, gamma1 2 to the
19, gamma2 (q minus 1) divided by 32, omega 75, challenge hash 64
bytes, public key 2592 bytes, and signature 4627 bytes. The verifier
implements ExpandA rejection sampling, SampleInBall, the NTT and
inverse NTT, z norm checking, hint unpacking and validation, UseHint,
w packing, and a constant-time-style challenge comparison.

Signing and key generation are not implemented. mldsa87_sign and
mldsa87_keygen always return CRYPTO_ERR_USER_SUPPLY, set the output
length to zero, and zeroize any output buffer supplied. Keys are
hardware-born only and must be supplied by Brian's hardware; no secret
key material exists in this directory.

Context handling follows FIPS 204 external verification: the formatted
message is a zero byte, one context-length byte, the context, then the
message. Contexts longer than 255 bytes are rejected.

Test data
---------

test_vectors.h holds two generated test public keys, messages, and
signatures only. They were generated locally with dilithium-py
ML_DSA_87 deterministic signing for fixed messages, solely so the C
verifier can be checked against an independent implementation. The
generated secret keys were not embedded, saved, or retained in this
directory. These are test vectors, not operational keys.

The AES test uses the all-zero 32-byte key, 12-byte IV, and 16-byte
plaintext known-answer vector, checking ciphertext and tag exactly,
plus AAD roundtrip and tamper rejection. SHAKE128 and SHAKE256 empty
input vectors are also checked.

Build and test
--------------

Run make test in this directory. The build is C11 with gcc -O2 -Wall
-Wextra -Werror and links libcrypto for AES-GCM only. ML-DSA-87 and
SHAKE are implemented in this directory and do not depend on OpenSSL
post-quantum support.

Files
-----

crypto_verify.h is the public API and status codes.
aes_gcm.c is AES-256-GCM through OpenSSL EVP.
keccak.h and keccak.c are Keccak-f1600 with SHAKE128 and SHAKE256.
mldsa87_verify.c is ML-DSA-87 verification plus refused sign and
keygen entry points.
test_vectors.h is generated ML-DSA-87 test data.
test_main.c is the test runner.
Makefile builds and runs the tests.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 9 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [aes_gcm.c](aes_gcm.c)
- [crypto_verify.h](crypto_verify.h)
- [keccak.c](keccak.c)
- [keccak.h](keccak.h)
- [Makefile](Makefile)
- [mldsa87_verify.c](mldsa87_verify.c)
- [README.md](README.md)
- [test_main.c](test_main.c)
- [test_vectors.h](test_vectors.h)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
