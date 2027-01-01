# C Omega Simulator OS — operator command console for Plane Base Omega (2027-01-01)

Design by Brian Joseph Durgin.

C Omega is the operating system of record on the master computer of
Brian's system (the Quantum Nine Prime chip advises; C Omega runs the
lattice). Until this package, the C side of the system — Plane Base
Omega in C — had a validated implementation and test runners, but no
operator command software: nothing an operator could sit down at, boot,
and run the lattice with. This package is that software, packaged as a
downloadable simulator operating system distribution:

- it **boots straight into the operator console** as its home screen
  (boot banner, then the `comega>` prompt);
- underneath the console it **runs the actual C lattice core** — the
  Plane Base Omega C implementation of record — in simulation/dry-run
  mode;
- it **bundles all three simulator pages** (the SOL Lattice Offline
  Simulator, laptop scenario simulator and phone simulator) under `simulators/`, so one
  download carries the whole simulator system.

## Honest label

This is a simulator operating system: a program that runs on top of
Windows, Mac or Linux and operates the simulated lattice. It is
**not a bootable replacement** for the computer's own OS, and it
**commands the model, not hardware**. No board is driven, no real keys
exist in it, nothing is flashed. Real signing and sealing refuse inside
it, on purpose, with `SOL_ERR_USER_SUPPLY` — keys in Brian's design are
hardware-born and user-supplied, and the console shows that refusal
rather than hiding it (see the `keys` command).

## Download, build, run — no installer

1. Download the system: open the GitHub repo
   `briand79/Brian-Durgin`, click **Code → Download ZIP**, and unzip it.
   (The console drives the C implementation in the same repo, so take
   the whole repo ZIP, not just this folder.)
2. Open a terminal in `sol-lattice/comega-simulator-os-2027-01-01/`.
3. Build with one command (any standard C compiler):

   ```sh
   make
   ```

   No `make`? The same build as one compiler line, from this folder:

   ```sh
   cc -std=c99 -O2 -I../sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15 src/comega_console.c ../sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_bottom_layers.c ../sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_os_net_zero_barrier.c ../sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_hw_trust.c ../sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/sol_plane_base_omega.c -o comega
   ```

   (Windows: the same line works with MinGW's `gcc`; use `comega.exe`
   as the output name.)
4. Run it:

   ```sh
   ./build/comega        # or ./comega if you used the one-line build
   ```

   It boots to the banner and the `comega>` prompt. Type `help`.
5. The bundled simulators need no build at all: open any of
   `simulators/sol-lattice-offline-simulator.html`,
   `simulators/laptop-scenario.html` or
   `simulators/phone-simulator-omega-prime.html` in a browser.

The C is portable C99 (standard library only, no platform calls), so
the same sources build and run on Windows, Mac and Linux.

## What the console does — through the real C code

The console re-implements none of the system's logic. Every command
runs the Plane Base Omega C implementation's own functions, and the
`[c]` trace (on by default; `trace off` hides it) names each C entry
point as it is reached:

| Operator action | Real C entry points it runs |
| --- | --- |
| Boot | `sol_boot_image_make`, `sol_bootloader_verify_real` (refuses `SOL_ERR_USER_SUPPLY` — the honest real-boot boundary), `sol_bootloader_boot_simulation`, `sol_ledger_init`, `sol_driver_registry_add`, `sol_os_init`, `sol_firmware_init/start`, `sol_plane_base_init`, `sol_os_register_task` |
| `bands`, `nodes`, `sectors` | `sol_band_for_act`, `sol_sector_range`, `sol_loopback_address`, `sol_act_one_gateway` |
| `gate <law> <act>` | `sol_law_gate` |
| `send <act> <law> [nonce=N] <text>` | `sol_os_make_envelope_simulation` (Eight Laws gate + replay protection inside), both-required verdicts (below), then `sol_os_dispatch_simulation` → `sol_network_send_simulation` + `sol_ledger_append` |
| `vote open/cast/close` | per-seat record, decided by `sol_hw_quorum_check` (7 of 11), recorded by `sol_ledger_append` under Law 6 |
| `ledger`, `verify` | the ledger as written by `sol_ledger_append`; chain checked by `sol_ledger_verify`; datagram tags rechecked with `sol_sim_digest64` |
| `keys` | `sol_hw_trust_key_ready`, `sol_hw_validate_seed`, `sol_hw_sign_real`, `sol_hw_seal_real` (both refuse `SOL_ERR_USER_SUPPLY`) |
| `succession <n>` | `sol_law7_succession_gate` (refuses: no Congress authorization, no USB steward in simulation) |
| `allstop` | `sol_plane_all_stop`, `sol_firmware_all_stop` |
| `zeroize` | `sol_firmware_zeroize` (a following `sol_firmware_start` refuses `SOL_ERR_STATE`, as the real state machine requires) |

### The both-required rule at the console

Brian's ruling of 2026-12-31 (implemented at the board top in PR #147):
a datagram is admitted only if **both** the AEAD seal **and** the
ML-DSA-87 signature verify — neither alone admits it. The console
applies the same rule to every `send`:

- the **AEAD verdict (modeled)** is computed by recomputing the
  envelope's tag with the C implementation's own digest,
  `sol_sim_digest64`, over the received bytes; the operator can set the
  modeled channel state with `seal tampered` to watch it fail;
- the **ML-DSA-87 verdict (modeled)** is an operator-set simulation
  state (`sign valid|missing|invalid`). No real ML-DSA-87 cryptography
  runs in the console — the C implementation's real signing path
  refuses without hardware-born keys, and the console says so instead
  of pretending otherwise.

If either verdict fails, the console refuses the send, names the rule
and the failed check, and the datagram is never dispatched and never
ledgered.

### Names at the Command band

Nodes 1–15 show their names everywhere in the console (Brian's order,
2027-01-01). The quorum seats are the 11-member Global Quorum of
Brian's design: nodes 1–3 Ecology 1–3, 4–5 Engineering 1–2, 6–7
Indigenous Steward 1–2, 8–9 Agriculture 1–2, 10 Ethics, 11 At-Large.
Nodes 12–15 are non-voting Command posts: 12 All-Stop Authority,
13 Ledger Anchor, 14 Cage Watch, 15 Succession Watch. A vote cast for
nodes 12–15 is refused with that reason.

The console's `sectors` command shows the C implementation's own
sector table (`sol_sector_range`: finance, postal, telephone,
transport, emergency, plane core, power, water, gas, sewer, airports,
plane other, with their act ranges). Brian's 15 named service sectors
(water, sewer, trash, gas, hospital, police, fire, military,
transport, comms, housing, plants, organics, rocks, atmosphere) live in
the simulator pages bundled under `simulators/`.

## What this package does not change

- **The Plane Base Omega C package of record is a read-only input.**
  `sol-lattice/sol_ai_lattice-2026-12-20/lattice/code/PLANE_BASE_OMEGA_C_REST_2026-12-15/`
  was hashed before this build and after it: all 24 tracked files are
  **byte-identical**. The console compiles and links its sources; it
  writes nothing there. `tests/c_package_manifest.sha256` carries the
  manifest, and the test suite re-verifies it.
- **The Python implementation stays exactly as filed** as the reference
  the C code is validated against. C Omega neither modifies nor deletes
  any of it — same read-only discipline as the C package. The
  Python operator surface (the master program, the UDP gateway, the
  unified launcher in `galactus255-omega-prime-launcher-2026-12-30`)
  remains in place and untouched; this console is the C side's operator
  software, not a replacement for the Python side.

## Tests

```sh
make test        # pytest suite for this package
./build/comega --selftest   # the console's built-in scripted self-test
```

- Existing C package suites, run in a scratch copy so the package of
  record is never written: **C runner 315 checks PASS, Plane Base C
  tests 38 checks PASS** — the same baselines as the package's
  2026-12-21 validation, unchanged before and after this build. (The
  U9 bridge simulation also passes; Verilator lint under this machine's
  Verilator reports an EOF-newline warning in the bridge testbench,
  which the package's own Makefile flow records through `tee`.)
- The console's built-in self-test drives a fixed command script
  through the real dispatcher and checks every expected output and
  refusal, and confirms by name that the run reached the C entry points
  listed above: **79 checks PASS**.
- The pytest suite covers the boot banner's simulation statement, the
  named nodes, the send happy path through the real dispatch and
  ledger, both both-required refusal paths (AEAD-only and
  signature-only), the laws-gate and addressing refusals, replay
  refusal, quorum below 7 refused / at 7 carried / non-voting post
  refused, all-stop and zeroize state changes, the keys refusal, the
  succession refusal, the C-package byte-identical manifest, and the
  bundled pages' byte-equality with their sources of record.

Full results: `comega_results_2027-01-01.log`.

## Layout

- `src/comega_console.c` — the console (the only new source file).
- `Makefile` — one-command build/run/selftest/test.
- `simulators/` — the three bundled simulator pages and their README.
- `tests/` — the pytest suite and the C-package hash manifest.
- `SHA256SUMS.txt` — checksums for this package's files.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 5 tracked files and 3 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [simulators/](simulators/README.md)
- [src/](src/README.md)
- [tests/](tests/README.md)

## Manifest

- [comega_results_2027-01-01.log](comega_results_2027-01-01.log)
- [Makefile](Makefile)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sync_simulators.py](sync_simulators.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
