# C Engine for the Simulators — Plane Base Omega C core as WebAssembly

Brian Durgin order, 2027-01-01: put the actual C software inside both
simulators, so the system verdicts are computed by the real C code running
in the page instead of JavaScript re-implementations.

## What this package is

The Plane Base Omega C core
(`sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/`,
**unmodified — sha256-verified byte-identical before and after this build**)
compiled to WebAssembly with clang 23 (`--target=wasm32`, freestanding), plus
a thin bridge (`sol_engine_bridge.c`) that marshals calls into the C
package's own functions. The compiled module is 5,860 bytes; because the
GitHub route is text-only, it ships as base64 inside `sol_c_engine.js`
(14,041 bytes) and is decoded and instantiated by the page at runtime. No
binary enters git.

## Verdicts the C engine computes

| Verdict | C function (unmodified package) |
|---|---|
| Eight Laws gate | `sol_law_gate` |
| Addressability (Sol 0 / loopback refusal) | `sol_require_addressable` |
| Band for an act | `sol_band_for_act` |
| 7-of-11 quorum (named-seat mask or raw counts) | `sol_hw_quorum_check` |
| Law 7 succession gate | `sol_law7_succession_gate` |
| Envelope formation (law gate + replay protection) | `sol_os_make_envelope_simulation` |
| Envelope dispatch + ledger append | `sol_os_dispatch_simulation` |
| Ledger hash-chain verification | `sol_ledger_verify` |
| Ledger digest | `sol_sim_digest64` |

Envelope admission is **both-required** (board-top ruling, 2026-12-31): a
datagram is admitted only when the AEAD verdict AND the ML-DSA-87 verdict
both pass, and then only when the C envelope path also passes. The two
crypto verdicts are **modeled inputs (simulation)** — the C core's real
sign/seal entry points refuse by design because keys are USER_SUPPLY and no
hardware is present. Modeled refusals return bridge codes 1001 (AEAD
modeled FAIL) and 1002 (ML-DSA-87 modeled FAIL), are returned before the
envelope is formed (a modeled refusal does not consume the nonce), and must
be labeled "simulation" wherever a page displays them. Everything else —
law gate, replay protection, quorum count, ledger chain — is the real C
code deciding, not a model.

## Equivalence proof

`equivalence_test.js` runs one shared 61-case list through the native build
(`sol_engine_cli`) and through the shipped `sol_c_engine.js` and diffs every
verdict: envelope admits and refusals (both modeled verdicts, replay, Sol 0,
loopback, bad act, bad law), law-gate verdicts, quorum at 6 and 7 of 11,
Law 7 gate, band lookups, ledger chain verify (good and tampered), digest
equality. **61/61 identical**, and identical to the expected C semantics
wherever the verdict is deterministic. Full table: `EQUIVALENCE_RESULTS.md`.
The C package's own suites, run unchanged in the same pipeline, still pass
at their baselines: **C runner 315 checks, Plane Base C tests 38 checks**.

## Page wiring status — DONE (2027-01-01, across-the-board pass)

The three live simulator pages are wired to this engine: the phone
simulator PWA (`sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/`),
its four native-mobile copies
(`sol-lattice/galactus255-native-mobile-2026-12-30/`), the SOL Lattice
Offline Simulator page and the laptop scenario page (both in
`sol-lattice/sol_ai_lattice-2026-12-20/`). Each page embeds
`sol_c_engine.js` **verbatim** (the pages are single self-contained files
with no external references, so the engine ships inside the page; the
embedded copy is byte-identical to this package's file and a test in each
page's package proves it). The root page keeps its single `<script>` tag
with the engine inlined inside it.

Each page carries a C engine panel and a `CEngineBridge` in its core
script. The panel shows **"C engine: live"** only when
`SolCEngine.available` is true, and routes the four verdict classes —
Eight Laws gate, addressability and band lookup, 7-of-11 quorum, and
envelope admission (both-required, modeled AEAD / ML-DSA-87 verdicts
labeled simulation) with ledger verification — through `SolCEngine`. If
the module cannot load, the panel says plainly that the C engine is
unavailable, the verdict controls stay disabled, and the bridge returns
`{available: false}` instead of any page-side verdict: a page never
presents a page-side verdict as a C verdict. Wiring tests
(`test_c_engine_wiring.py` in the PWA and mobile packages,
`test_c_engine_wiring_pages.py` in the sol_ai_lattice package) drive the
bridge in node against the C semantics recorded in
`EQUIVALENCE_RESULTS.md`, for both the live and the unavailable states.
The C Omega Simulator OS package bundle copies under its `simulators/`
folder were refreshed to the wired pages in the same pass.

## Rebuild

```sh
./build_engine.sh
```

Runs the C package hash check, the native baselines, the native CLI build,
the wasm build, the facade generation, and the equivalence test, then
re-checks the C package hashes. Requires clang (wasm32 target), gcc, node.
Build artifacts (`build/`, the raw `.wasm`) are git-ignored; only text
ships.

## Files

- `sol_engine_bridge.c` — bridge over the C package (state + entry points)
- `sol_engine_cli.c` — native command driver used by the equivalence test
- `shim/string.h`, `shim/string.c` — freestanding libc subset for wasm32
- `sol_c_engine_facade.js` — the JavaScript facade source (template)
- `make_facade.js` — splices the base64 module into the facade
- `sol_c_engine.js` — **the ship file**: facade + embedded module
- `equivalence_test.js` — native-vs-wasm equivalence harness
- `EQUIVALENCE_RESULTS.md` — the recorded 61/61 run
- `build_engine.sh` — full rebuild + proof pipeline

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 10 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [shim/](shim/README.md)

## Manifest

- [.gitignore](.gitignore)
- [build_engine.sh](build_engine.sh)
- [EQUIVALENCE_RESULTS.md](EQUIVALENCE_RESULTS.md)
- [equivalence_test.js](equivalence_test.js)
- [make_facade.js](make_facade.js)
- [README.md](README.md)
- [sol_c_engine.js](sol_c_engine.js)
- [sol_c_engine_facade.js](sol_c_engine_facade.js)
- [sol_engine_bridge.c](sol_engine_bridge.c)
- [sol_engine_cli.c](sol_engine_cli.c)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
