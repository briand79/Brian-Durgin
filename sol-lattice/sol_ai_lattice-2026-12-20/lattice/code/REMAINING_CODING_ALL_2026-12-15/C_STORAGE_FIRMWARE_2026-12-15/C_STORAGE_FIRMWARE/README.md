# Plane Omega Prime — Task C: Storage + STM32 Firmware Skeleton (2026-12-15)

Design, laws, architecture and rulings: Brian Joseph Durgin.
Implementation under his orders, open source under his name.

**Local package only.** No Drive upload, no master-file edit, no fabrication,
purchase, deployment, posting, or flashing. No real device is opened, written,
formatted, or erased anywhere in this package. Keys and passphrases are
**USER_SUPPLY**, born/enrolled only on Brian's own hardware.

## Paper defaults (as ordered)
- Storage: **current-standard NVMe primary, eMMC selectable.**
  Quantum hard drives are **not adopted** (superseded record only, per
  BOARD_INDUSTRY_STANDARDS_2026-12-15).
- Controller: **STM32H753ZI (NUCLEO-H753ZI), bare-metal default.**
  FreeRTOS / Zephyr are noted alternatives only — not adopted, not vendored;
  adopting one is Brian's ruling and would sit above this BSP.
- Secure element: NXP SE050 (I2C + APDU interface). Operator/anchor/zero-base
  keys: Nitrokey over USB, enrolled by Brian only.
- Acts 1–255 addressable, Sol 0 never routable/bootable, Act 256 loopback
  127.0.0.1 only; UDP 50255 signed envelopes (lattice layer above the BSP).
- Seed 32 bytes = 256 bits. ML-DSA-87 / AES-256-GCM live above this layer;
  nothing here claims on-device ML-DSA-87 (SE050 classical identity now).

## Storage (`storage/sol_storage.py`, `scripts/`, `config/`)
- Partition plan: boot (ro), system A / system B (ro, LUKS2, dm-verity
  planned), ledger (LUKS2, `sync`), data (LUKS2). Device is the placeholder
  `<USER_SUPPLY_DEVICE>` — never a real `/dev` node in plans.
- LUKS2 integration scripts are **dry-run plan printers**: they require
  `--dry-run`, refuse `--execute`/`--yes` and any `/dev/*` argument
  (exit 3). Cipher aes-xts-plain64, 512-bit XTS key, SHA-256, Argon2id.
  Passphrase/keyfile never in argv.
- Read-only system partition: system slots mount `ro`; writable state only
  on ledger/data. dm-verity root hash is USER_SUPPLY at image build.
- A/B update slots (`SlotManager`): stage to inactive slot only, digest
  verify, max 3 boot attempts then rollback, `confirm_good` raises the
  anti-rollback floor; state persisted with fsync + atomic rename.
- Ledger write-ahead journal (`LedgerJournal`): hash-chained append-only
  records; every append flushes, fsyncs the file, then fsyncs the
  directory. Power-loss recovery validates the chain and drops a torn or
  corrupt tail; committed records survive. Control/SCADA payloads refused.
- Backup/restore drills: local temp only, SHA-256 manifest, restore
  verifies every digest before writing and refuses non-empty destinations.
- SMART/health parser: `nvme smart-log -o json`, `smartctl -j`, and plain
  text. Thresholds — temperature warn ≥70 °C / critical ≥80 °C; wear warn
  ≥80% / critical ≥95%; spare warn ≤25% / critical ≤10%; any media error
  or critical warning is critical.
- Secure erase on all-stop: **dry-run plan only**, refuses real devices and
  execution. Order of operations: zeroize RAM keys, LUKS keyslot erase
  (crypto-erase), then NVMe format SES=2 / sanitize or eMMC secure-erase,
  then read-back sample verify on real hardware.

## STM32 BSP skeleton (`firmware/stm32/`)
- `include/bsp.h` + `src/bsp.c`: clock tree, SysTick, NVIC interrupts and
  critical sections, DMA, UART, I2C, SPI (token SPI), GPIO, ADC, DAC,
  SE050 APDU, Nitrokey USB, USB device/host, Ethernet, TRNG, watchdog,
  tamper (mesh/glitch/PWR_OK), all-stop, zeroize. Every hardware call
  returns `BSP_ERR_HW_NOT_PRESENT` (or `BSP_ERR_USER_SUPPLY` for keys/MAC)
  until register-level drivers are written and tested on the real board.
  TRNG here is the STM32 hardware RNG interface — no QRNG claim; quantum
  work remains simulation-tested only.
- `src/startup_stm32h753.c`: vector-table/Reset_Handler skeleton (ARM parts
  guarded, host-compilable). `linker/stm32h753zi.ld`: bootloader/app/RAM
  split with placeholder sizes — verify against the STM32H753 datasheet
  and board before any real build.
- `bootloader/`: verified boot (digest + signature callback; real boot
  refused while the signing key is USER_SUPPLY), anti-rollback floor,
  measured boot accumulator `H(prev || stage_digest)`, A/B staging,
  recovery mode (never bypasses signature/anti-rollback/Law 7), and the
  Law 7 steward-handoff check (enrolled steward + external authorization,
  both USER_SUPPLY until Brian enrols/authorises — skeleton refuses).
  Simulation boot is labelled simulation.
- Direction interlock note (A112): chip side tri-states outside ADC-valid,
  ECP5 drives only in DAC-valid — a bring-up gate, not yet HW-verified.

## Tests (exact counts, run 2026-12-15)
- `python3 -m unittest discover -s tests` — **23 tests, OK** (config/plans,
  LUKS/secure-erase refusal, A/B slots + rollback, journal fsync/power-loss
  torn+corrupt tail, backup/restore drill, SMART parsers, script guards
  on both media).
- `sh tests/run_firmware_host.sh` — **38 C host checks passed, 0 failed**
  (BSP refusal paths, SE050/Nitrokey USER_SUPPLY, bootloader verified/
  simulation boot, Sol 0/256 refusal, measured boot, anti-rollback,
  tamper, recovery, Law 7). Test hash is a double, not cryptography.
- `make -C firmware/stm32 host-check` — compiles clean under
  `-std=c11 -Wall -Wextra -Werror` (host gcc; no cross-flash).

## Honest status / builder remains
Software skeleton and simulation only. No board or chip fabricated, bought,
flashed, or deployed; no node live; no real key exists in this package.
Builder remains: register-level STM32 drivers, datasheet-verified startup/
linker/clock values, real LUKS/verity provisioning on chosen NVMe/eMMC,
SE050/Nitrokey enrolment, hardware-born keys, bring-up, live nodes,
certification and outside audit. Software, formulas, design and simulation
held and complete for this stage. Fabrication is next.

## Sources inspected
BOTTOM_LAYERS_2026-12-15 (bootloader/firmware/storage skeletons, 14 tests),
BOARD_INDUSTRY_STANDARDS_2026-12-15 (ULX3S ECP5 25 MHz, NUCLEO-H753ZI,
SE050, Nitrokey, NVMe/eMMC ruling), SOL_C_LAYERS_2026-12-15 (C bottom
layers, HW trust USER_SUPPLY). This package extends those; it does not
overwrite them.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 2 tracked files and 5 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [config/](config/README.md)
- [firmware/](firmware/README.md)
- [scripts/](scripts/README.md)
- [storage/](storage/README.md)
- [tests/](tests/README.md)

## Manifest

- [ADDENDUM_C_STORAGE_FIRMWARE_2026-12-15.md](ADDENDUM_C_STORAGE_FIRMWARE_2026-12-15.md)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
