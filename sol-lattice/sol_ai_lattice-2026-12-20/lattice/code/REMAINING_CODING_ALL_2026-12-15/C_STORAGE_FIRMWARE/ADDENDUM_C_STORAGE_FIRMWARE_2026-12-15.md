# Addendum — Task C Storage + Firmware (2026-12-15)

Brian's Plane Omega Prime. Design, laws, architecture and rulings: Brian
Joseph Durgin. Implementation under his orders, open source under his name.

Local package only: no Drive upload, no master edit, no fabrication,
purchase, deployment, posting, or flashing. No real device writes.
Keys USER_SUPPLY.

- Storage of record: current-standard NVMe primary, eMMC selectable.
  Quantum hard drives not adopted.
- LUKS2 encrypted volumes (dry-run scripts only, refuse real devices),
  read-only system A/B partitions with dm-verity planned, ledger volume
  with write-ahead journal (fsync file + directory per append) and
  power-loss recovery dropping torn/corrupt tails.
- A/B update slots with digest verify, 3-attempt rollback, anti-rollback
  floor raised on confirm.
- Backup/restore drills on local temp with SHA-256 manifest verification.
- SMART/health parser for NVMe JSON, smartctl JSON, and text, with
  warn/critical thresholds for temperature, wear, spare, media errors.
- Secure erase on all-stop: dry-run plan only; execution and real-device
  targets refused.
- STM32H753ZI BSP skeleton, bare-metal default (FreeRTOS/Zephyr noted
  alternatives): startup, linker, clock, interrupts, DMA, UART, I2C, SPI,
  GPIO, ADC, DAC, SE050 APDU, Nitrokey USB, Ethernet, TRNG, watchdog,
  tamper, all-stop, zeroize — all honestly HW-absent/USER_SUPPLY.
- Verified-boot bootloader: signature callback refused while USER_SUPPLY,
  anti-rollback, measured boot, recovery mode, Law 7 steward check.
- Tests: 23 Python unit tests OK; 38 C host checks passed, 0 failed;
  BSP/bootloader/startup compile clean with -Wall -Wextra -Werror.

Honest status: skeleton and simulation only. Fabrication, hardware-born
keys, real nodes, deployment, certification and outside audit remain ahead.
Software, formulas, design and simulation held and complete for this stage.
Fabrication is next.
