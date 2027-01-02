# Plane Omega Prime — Task D: OS Installers, AI Adapters, Operator AI, HIL Rig

**Implementation decision:** retain this dated package's sector categories
as a separate, package-local routing taxonomy. `core.py` maps names to
act ranges for observation-only records; the [15-sector core record](../../../../../sol_ai_lattice.py)
models planetary measurements. Similar names do not establish an automatic
mapping, and this decision does not change either model or assert a broader ruling.

Local package only, 2026-12-15. No Drive upload, no master-file edit, no deployment, posting, or purchase. Auth, keys, and endpoints are USER_SUPPLY throughout. This package makes no network calls by itself and contains no secrets.

## Honest status

Simulation and interface structure only. No service is installed, no AI vendor is contacted, no authenticator or board is attached, nothing is deployed. Software, formulas and tests held and complete for this task's scope; enrollment, installation on target machines, hardware-born keys, real nodes, fabrication and outside audit are next stages, not done.

Designs, laws, architecture and rulings are Brian's; Muse wrote the code implementation under his orders.

## Carried invariants

- Acts 1–255 addressable in six bands (Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration 166–215, Protection 216–245, Science 246–255). Sol 0 never routable. Act 256 loopback only. Law 8 path 8 → 255 → 256 → 0.
- Eight Laws carried as Law 0 Earth plus Laws 1–8 (plant life, signature, self-preservation, plane integrity, chips, transparency, succession, final command), matching the C build's `sol_law_t`.
- UDP 50255. Zero barrier is observation/records only. No utility control, no SCADA; control payloads are refused in core, logging audit chain, operator proposals, and adapter roles.
- ML-DSA-87 signature size 4627 bytes, public key 2592 bytes, seed 32 bytes = 256 bits. Signing keys USER_SUPPLY, born only on Brian's hardware.

## Contents

- `core.py` — Acts, bands, laws, zero-barrier observation, control refusal, digest-chained audit records.
- `sol_logging.py` — JSON structured logging, credential redaction, audit logger, per-OS rotation/sink plan (journald, unified log + newsyslog, Windows Event Log).
- `service_installers.py` — renders hardened service definitions and dry-run install plans per OS family; `InstallPlan.apply()` always refuses, installation is operator-run on the target machine.
- `installers/linux/` — `plane-omega-prime.service` (dedicated unprivileged user, NoNewPrivileges, ProtectSystem=strict, PrivateTmp/Devices, empty capability sets, MemoryDenyWriteExecute, SystemCallFilter, IPAddressDeny=any with USER_SUPPLY allow-list, watchdog, UMask 0077) and `install.sh` (dry-run unless `--execute`; leaves service disabled pending enrollment).
- `installers/macos/` — `com.planeomegaprime.node.plist` launchd daemon (RunAtLoad false, KeepAlive on crash only, throttle, resource limits, umask 0077) and `install.sh` (dry-run unless `--execute`; leaves daemon unloaded pending enrollment).
- `installers/windows/` — `install-service.ps1` (dry-run unless `-Execute`; virtual service account `NT SERVICE\PlaneOmegaPrime`, failure restart actions, restricted ProgramData ACLs, UDP 50255 firewall rule scoped to USER_SUPPLY remotes, Event Log source; does not start the service) and `uninstall-service.ps1` (dry-run unless `-Execute`; data kept unless `-RemoveData`).
- `signed_updates.py` — signed update manifest, ML-DSA-87 verifier interface (USER_SUPPLY refuses; simulation verifier labelled), A/B slots, stage to inactive slot, health-gated commit, automatic rollback on health failure, manual rollback only with operator permission, anti-rollback floor, audit chain.
- `ai_adapters.py` — per-vendor advisory adapter clients: OpenAI, Anthropic, Google, xAI, and a generic HTTP adapter. Each builds its vendor's real request shape (chat completions, messages with `anthropic-version`, `generateContent`, OpenAI-compatible for xAI) with tools disabled, parses its vendor's response shape, and refuses tool/action output. Endpoint, model and credential are USER_SUPPLY; non-https endpoints refused; transport is injected by the operator, so the package itself never calls the network. Token-bucket rate limit, concurrency cap, bounded retries on transient status, prompt/output sandbox limits, credential redaction. Advisory only: roles law/quorum/keys/ledger/all-stop/act/approve/execute/control are refused, and `act()`/`approve()` always refuse.
- `operator_ai.py` — operator AI proposal gate against a real authenticator interface shape (challenge, proposal digest, assertion, verify). Proposals only (firewall, wifi, patch, hardening); final permission requires the operator's physical chip assertion; self-approval refused; challenge replay refused; proposals expire; `execute()` always refuses — the operator executes outside this package. Default authenticator is USER_SUPPLY and refuses; a simulation authenticator is included for tests and labelled simulation.
- `hil_rig.py` — HIL test rig code: device interface (USER_SUPPLY, refuses with no board attached), simulated board, soak runner with periodic commit and power-loss injection, fault-injection suite (power loss preserves committed records and audit chain, tamper forces all-stop until operator clears it, zeroize latches), timing regression harness (p50/p95/p99 against a baseline budget), and CDC regression harness (Gray-code FIFO pointers, two-flop synchronizer latency bounds and output sequence). CDC here is a model regression only; synchronisers on built hardware remain a Brian ruling and timing-closure item.
- `tests/test_d_os_ai_hil.py` — unittest suite (pytest-compatible; pytest is not installed locally).

## Tests

Run: `python3 -m unittest discover -s tests -v`

Result 2026-12-15: **40 tests ran, 40 passed, 0 failed** (Core 3, Logging 2, Installers 7, Updates 6, Adapters 11, Operator 5, HIL 6). Clean Omega Python: no comments and no hash character in any `.py` file, verified by grep. Shell installers pass `sh -n`; the launchd plist parses with `plistlib`.

## USER_SUPPLY items before any real use

Binary and config paths, service account creation on each target, IP allow-list, credential environment file, AI vendor endpoints/models/credentials and an operator-provided HTTPS transport, update signing key and verifier, authenticator credential and verifier, HIL board attachment, log retention values. Each refuses or stays dry-run until Brian enrolls it.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 9 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [installers/](installers/README.md)
- [tests/](tests/README.md)

## Manifest

- [ADDENDUM.md](ADDENDUM.md)
- [ai_adapters.py](ai_adapters.py)
- [core.py](core.py)
- [hil_rig.py](hil_rig.py)
- [operator_ai.py](operator_ai.py)
- [README.md](README.md)
- [service_installers.py](service_installers.py)
- [signed_updates.py](signed_updates.py)
- [sol_logging.py](sol_logging.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
