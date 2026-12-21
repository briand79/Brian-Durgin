# Firmware and drivers — what was missing, what is built

## Was on file

2026-12-18 rank5 STM32 model: laws, hash, zeroize, watchdog,
bootloader, secure update, ML-DSA-87 verify, main loop, and
**simulated** drivers — host-memory UART/GPIO/flash buffers and
SE050/Nitrokey presence models. Good logic tests (56/56 simulated),
but no register was ever touched and no peripheral spoken to.

## Built now: `firmware/stm32h753/`

- `gateway_board.h/.c` — register-level, HAL-free drivers:
  GPIO mode/AF/pull/write/read; I2C1 master write/read/write-read
  with NACK and bounded timeouts; SPI3 8-bit master transfer;
  USART3 init/write; SE050 enable line (ENA low = deep power-down,
  probe at 0x48, fail closed), APDU pass-through, status-word
  check (0x9000); supervisor gate; volatile zeroize.
- Supervisor gate is fail-closed: tamper, all-stop, glitch or TDM
  bus contention deny; pwr_ok, mesh_ok and SE050 presence required;
  WireGuard enrolment and hardware-born keys unresolved return
  USER_SUPPLY, never a silent pass; critical acts need 7-of-11
  Nitrokey approvals.
- `test_gateway_board.c` — host tests against mock register
  blocks: GPIO bit fields, I2C address/length encoding, SPI/USART
  paths, SE050 enable/APDU/status word, every gate deny path.
  Build: `gcc -std=c11 -Wall -Wextra -Werror -DGW_HOST_TEST
  gateway_board.c test_gateway_board.c -o test_gateway_board`

## Still missing, stated plainly

- **SE050 T=1-over-I2C framing** (NAD/PCB/LEN/EDC) and the AN12413
  applet command set are not implemented; the driver moves bytes
  to/from 0x48 and the caller must frame. Not tested on a real
  SE050 — none in hand.
- **Ethernet:** RMII pins assigned in `pinout.csv`; no MAC/PHY
  driver, no LwIP, no UDP 50255 socket on the NUCLEO yet.
- **WireGuard data plane** does not run on the STM32 in this
  package; hub/peer configs are generated for the hub/node hosts.
- **Nitrokey:** no USB host stack, no FIDO2/OpenPGP client;
  approval counting is a gate input, not a conversation with a key.
- **ULX3S link protocol** between NUCLEO and FPGA fabric: pins and
  interlock defined, packet format/driver not written.
- **No cross-compile proof:** no arm-none-eabi-gcc in this
  environment, so target build is unproven; host build is clean
  under -Wall -Wextra -Werror. Nothing flashed, ever, in this work.
- Clock tree, linker script, startup code and secure-boot stage 1
  remain builder work against the cabinet design of record.
