# Addendum A149 — Remaining Coding Completed on Paper — 2026-12-15

Brian Durgin ordered all remaining coding from the audit list done. Designs, laws, architecture and rulings are Brian's; code implementation was written under his orders.

## Paper defaults adopted wholesale
- Storage: NVMe primary, eMMC selectable, current standard. Quantum hard drives not adopted.
- STM32 runtime: bare-metal default; FreeRTOS/Zephyr alternatives noted.
- CDC: two-flop synchronisers, toggle pulse, Gray-code FIFO model.
- ALL_STOP: separate signal, never an address; Sol 0 never routable; Act 256 loopback only.
- Keys, endpoints, certificates, authenticators: USER_SUPPLY. No real private key generated or stored.
- No fabrication, purchase, deployment, flashing, posting, or connection to today's networks.

## A. RTL / chip
Full top exposing ADC/DAC/token pins, Acts/bands decode, Eight Laws gate, exact-integer 7-of-11 quorum with complement/parity, security-state corruption lock, zeroize surviving reset mid-wipe, CDC synchronisers, ecppack flow script.
Tests: static 52/52; golden model 7,445/7,445; act/band/laws 538/538; security/quorum 2,086/2,086; CDC 9/9; top 19/19; Verilator lint clean; Yosys elaboration exit 0.
Honest limit: tb_u9_bridge high-Z checks fail under Verilator (needs 4-state simulator); no ECP5 synthesis/PnR/timing/bitstream claimed because synth_ecp5/nextpnr/ecppack unavailable in that build. Extra top ports need custom-board LOCATEs before PnR.

## B. Network / crypto
Node daemon real loopback sockets, mTLS enrolment/revocation interfaces, WireGuard hub config generation only, ledger replication/crash recovery, time sync, persisted replay store, timestamp freshness, frame widened to 64 approvals, crypto integration layer, key-ceremony tooling, parser fuzz.
Tests: Python 25 passed; C 9 checks; fuzz 20,000 iterations, 0 crashes; AES-256-GCM known-answer passes through OpenSSL EVP.
Honest limit: no ML-DSA-87 provider/liboqs on this machine; real sign/seal refuse without hardware-born keys. No live node, issued cert, or deployment.

## C. Storage / firmware
NVMe/eMMC LUKS2 dry-run plans, read-only system, A/B slots rollback, ledger WAL journal fsync/power-loss recovery, backup/restore drills, SMART parser, secure-erase all-stop dry-run. STM32 BSP skeleton and verified-boot bootloader interfaces.
Tests: Python 23 OK; C host 38 checks passed; compile clean -Wall -Wextra -Werror.
Honest limit: skeleton/simulation; no real device write, flashing, enrolment, or provisioning.

## D. OS / AI / HIL
Linux/macOS/Windows installer definitions dry-run, hardening, signed updates/rollback, logging redaction/audit chain, per-vendor AI adapters advisory only, operator AI proposals only with physical-chip final permission interface, HIL rig/soak/fault/timing/CDC regression.
Tests: 40 ran, 40 passed. HIL soak 1,000 iterations, CDC 66 checks.
Honest limit: no service installed, vendor contacted, authenticator/board attached, or deployment.

## Status
Software, formulas and tests held and complete on paper/simulation for these layers. Fabrication, hardware-born keys, real nodes, deployment, certification and outside audit are next stages, not done.
