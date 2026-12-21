# Flash Fix — 2026-12-19

Brian Durgin design, Muse code under his orders. Paper only. Nothing flashed, ordered, or deployed. No hardware touched.

## What was broken
Flash was refused with no bitstream built from the corrected LPF. The 9 bad CABGA381 pins were fixed first (LPF_PIN_FIX_NITROKEY_2026-12-19), but no .bit existed from that pinout and no gated flash path was packaged.

## Fixed
- Bitstream built from corrected LPF: Yosys synth_ecp5, nextpnr-ecp5 --85k --package CABGA381 --freq 25, ecppack --compress --freq 62.0
- build/sol_lattice_255_ulx3s_25mhz.bit — 283,790 bytes, header Part: LFE5U-85F-6CABGA381
- SHA256 6a3c841dc7b856c7b369a6230df606491e247ac38201dd3e56f73f546f6f71f1
- scripts/build_bitstream.sh rebuilds end to end and rewrites SHA256SUMS
- scripts/flash_ulx3s.sh is the only flash path, triple-gated (below)
- Makefile: bit, verify, flash, flash-dry-run

## Flash gates — all must pass, in order
1. MB1364_VERIFIED=1, set only after MB1364 bench sign-off. Else FLASH_REFUSED, exit 42.
2. BRIAN_FLASH_ORDER=1, set only on Brian explicit flash order. Else FLASH_REFUSED, exit 43.
3. Bitstream present and verify_flash_package.py hashes pass. Else refuse.
4. FLASH_DRY_RUN defaults to 1: gate-open check touches no hardware. Real flash needs FLASH_DRY_RUN=0, then fujprog, else openFPGALoader -b ulx3s, else refuse exit 45.

Real flash command, when Brian orders it and MB1364 is signed off:
FLASH_DRY_RUN=0 MB1364_VERIFIED=1 BRIAN_FLASH_ORDER=1 sh scripts/flash_ulx3s.sh

## Verified 2026-12-19
- LPF_PINS_PASS 39 sites, 9 bad pins replaced, 0 duplicates
- PnR PASS, fmax 158.55 MHz at 25.00 MHz, no unconstrained IO
- FLASH_PACKAGE_PASS bit_bytes=283790, SHA256SUMS verified (8 files)
- Sim tb_u9_bridge PASS
- Tests 6/6 PASS: pins, hashes, MB1364 refusal, Brian-order refusal, dry-run no hardware, bitstream present
- make flash refused at MB1364 gate as designed. Nothing flashed.

## Honest status
Paper/simulation. Bitstream is a local file only. MB1364 not bench-verified, keys USER_SUPPLY, hardware-born keys, real nodes, deployment, independent audit next. SOC 2 not compliant.
