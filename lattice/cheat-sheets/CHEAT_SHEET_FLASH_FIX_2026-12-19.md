# Cheat Sheet — Flash Fix 2026-12-19

Bitstream: sol_lattice_255_ulx3s_25mhz.bit, 283,790 bytes
SHA256: 6a3c841dc7b856c7b369a6230df606491e247ac38201dd3e56f73f546f6f71f1
Part: LFE5U-85F-6CABGA381, 25 MHz, fmax 158.55 MHz PASS
LPF: 39 sites, 9 bad pins fixed, 0 duplicates
Build: sh scripts/build_bitstream.sh
Verify: make verify, tests 6/6 PASS
Flash gates: MB1364_VERIFIED=1 + BRIAN_FLASH_ORDER=1 + hashes + FLASH_DRY_RUN=0
Default: dry-run, no hardware touched. Nothing flashed.
