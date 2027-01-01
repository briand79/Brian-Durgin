# Vector provenance

Every vector used by this sweep is a published test vector, downloaded
unchanged on 2026-12-31. No vector was invented, hand-generated,
padded, truncated, or otherwise altered.

Filing note, stated plainly: the two large source files below
(2,590,324 and 3,233,913 bytes) are **not** filed in this package —
each exceeds the per-file size the GitHub connector snapshot push can
carry. Their SHA-256 hashes as downloaded are recorded here so anyone
can fetch them from the source URLs and verify byte-exactness before
re-running the sweep. The small ACVP expected-results file **is**
filed in this folder. The hashes of everything actually filed are in
the package `SHA256SUMS.txt`.

- `mldsa_87_verify_test.json` — SHA-256
  `54adffe10f6dad7941ffd97f77ad4e5c85cb3a54d44cf5ce1c95cb1757b9ba14`
- `acvp_mldsa_sigver_prompt.json` — SHA-256
  `c079f98addbde09bb8a577fa37683fa592a32e82ea116f1de21c91eda8c8c9bb`
- `acvp_mldsa_sigver_expectedResults.json` (filed here) — SHA-256
  `09404115e6ae01df4d7da39d26923f5e7d0f4f4aa8337968e06151ec322e4013`

## 1. C2SP Wycheproof ML-DSA-87 verify set

- File: `mldsa_87_verify_test.json` (2,590,324 bytes)
- Source: C2SP/wycheproof GitHub repository, path
  `testvectors_v1/mldsa_87_verify_test.json`
  (https://raw.githubusercontent.com/C2SP/wycheproof/main/testvectors_v1/mldsa_87_verify_test.json)
- Contents: 241 tests in 26 test groups — 71 expected `valid`,
  170 expected `invalid`. Each test carries Wycheproof flags naming
  its class (e.g. `ValidSignature`, `InvalidSignature`,
  `InfinityNormViolation`, `InvalidHintsEncoding`, `ModifiedSignature`,
  `IncorrectPublicKeyLength`, `IncorrectSignatureLength`,
  `InvalidContext`, `BoundaryCondition`, `ManySteps`,
  `MissingReduction`, `ZeroPublicKey`, `InvalidPrivateKey`).
- Format note: the public key is carried per test group; each test
  carries `msg`, `sig`, `ctx`, `result`, `flags`, `tcId`, `comment`.

## 2. NIST ACVP ML-DSA sigVer (FIPS 204) vector set

- Files: `acvp_mldsa_sigver_prompt.json` (3,233,913 bytes) and
  `acvp_mldsa_sigver_expectedResults.json` (13,956 bytes)
- Source: usnistgov/ACVP-Server GitHub repository, paths
  `gen-val/json-files/ML-DSA-sigVer-FIPS204/prompt.json` and
  `gen-val/json-files/ML-DSA-sigVer-FIPS204/expectedResults.json`
  (https://raw.githubusercontent.com/usnistgov/ACVP-Server/master/gen-val/json-files/ML-DSA-sigVer-FIPS204/prompt.json)
- Contents: 180 tests across all parameter sets; the 60 ML-DSA-87
  tests are the ones in scope here:
  - test group 5: external interface, pure — 15 tests
    (3 expected pass, 12 expected fail)
  - test group 6: external interface, preHash — 15 tests
    (3 expected pass, 12 expected fail)
  - internal interface groups: 30 tests (6 expected pass,
    24 expected fail); these supply a precomputed `mu` and no
    message/context.
- Expected verdicts come from `expectedResults.json` (`testPassed`).

## What could not be run, and why (stated plainly)

The sweep runs vectors through the C1 core's unmodified host
interface, which loads a fixed 2592-byte public key and 4627-byte
signature, a message of at most 256 bytes, and a context of at most
255 bytes, and computes `mu` itself from message + context in pure
mode. Cases that cannot be presented exactly as published through
that interface were NOT run and are NOT counted as RTL passes or
failures; each is listed with its reason in
`vectorsweep_results_2026-12-31.log`:

- Wycheproof: 12 of 241 cases — 7 with wrong public-key or signature
  length (`IncorrectPublicKeyLength` / `IncorrectSignatureLength`,
  including trailing-byte and truncated variants) and 5 with a
  256-byte context (`InvalidContext`, one byte over the core's
  255-byte context cap).
  All 12 are expected-invalid; the fixed-length interface rejects
  such inputs by construction, but that is an interface property,
  not an RTL verdict, so they are reported as not runnable.
- ACVP ML-DSA-87: 59 of 60 cases — 30 internal-interface cases
  (precomputed `mu`; the core has no `mu` input), 15 preHash cases
  (the core is pure-mode only), and 14 of the 15 external pure cases
  (messages of 1257–8192 bytes, over the core's 256-byte host cap).
  The one runnable ACVP case (tg5 tc66, 1-byte message, 13-byte
  context, expected fail) was run.

Addendum, 2027-01-01: a follow-up run (`run_vectorsweep_full.py`,
`tb_verify_ext` bench) re-ran the original 230 cases unchanged and
presented 56 of these 71 cases to the unmodified core; per-group
results, including every case where the core's answer differs from
the published expectation, are in the README's "Full-sweep
completion — 2027-01-01" section and in
`vectorsweep_full_results_2027-01-01.log`. The remaining 15 — the
ACVP internal-interface cases that supply a precomputed `mu` — cannot
be presented to the core at all, because the core has no `mu` input
and the vectors contain no message; they are recorded there as not
presentable, not as passes or failures.
