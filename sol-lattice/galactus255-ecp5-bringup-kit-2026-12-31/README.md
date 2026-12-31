# Galactus-255 ECP5-5G Hardware Bring-Up and Flashing Kit (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

## Hardware state

RTL and the 62.67 MHz Hardened v2 bitstream are verified in simulation and place-and-route. Physical silicon bring-up runs when Brian connects a physical ECP5-5G FPGA board on his own machine. This kit copies the verified bitstream, provides flashing scripts, and provides a live-board verifier with a dry-run mock for CI. No physical board was flashed while this package was built.

Target device: Lattice LFE5UM5G-85F-8BG381C on the ECP5-5G Evaluation Board (`ecp5_evn`). Core Fmax from the Hardened v2 place-and-route run: 62.67 MHz, PASS at the 48 MHz constraint.

## Bitstream copies

The Hardened v2 artifacts from `sol-lattice/galactus255-hardened-v2-2026-12-30/` (PR 89) were copied read-only into `bitstream/`. Originals were left unchanged. PR 89 packed `.bit` and `.svf`. The uncompressed `.config` named in the Hardened v2 manifest was not present in the repository; it was regenerated on 2026-12-31 with `ecpunpack` from the verified `.bit` and verified by round trip (`ecppack --compress` reproduces the `.bit` byte for byte). At 15,347,937 bytes it exceeds the filing connector's snapshot request limit, so it is regenerated on demand by the recipe in `bitstream/README.md` rather than stored in this snapshot; its SHA-256 is recorded there and in the table below.

| File | Bytes | SHA-256 |
|---|---|---|
| `bitstream/galactus255_hardened_v2_ecp5_85f.bit` | 1039508 | `2b8cb2b1f1105ad80770d590807400f9917db6f920273f776bd16396ea228f35` |
| `bitstream/galactus255_hardened_v2_ecp5_85f.svf` | 2198528 | `8a7bc0b29661867e063e170059980abc89f28918bafc8ed022b469ae9ebc91a8` |
| `bitstream/galactus255_ecp5.config` | 15347937 | `61d78ba3422574c94247909dac4efd794fff2c35d497e975595efeab34fdadeb` |

## JTAG / FTDI wiring checklist

Use the Lattice ECP5-5G Evaluation Board with its on-board FT2232H.

1. Seat the 12 V supply, leave the board powered off, and confirm the LFE5UM5G-85F device marking.
2. Connect the USB cable to the FT2232H programming port. Channel A is the JTAG path used by `openFPGALoader -b ecp5_evn`. Channel B is the UART path after R34/R35 0-ohm links are fitted.
3. Confirm JTAG balls: TCK, TMS, TDI, TDO through the FT2232H. Do not attach a second master on the same JTAG chain while programming.
4. Confirm 12 MHz FT2232H clock on ball A10 (`clk12`) and GSRN reset on SW2 / ball G2 (`rst_n`).
5. UART host link: FPGA `uart_rx` ball P2, `uart_tx` ball P3, 115200 8N1. Fit R34/R35 if the UART is still isolated.
6. Operator token SPI on PMOD J31: `tok_sclk` C6, `tok_mosi` C7, `tok_miso` E8, `tok_cs_n` D8, `tok_present` C8.
7. Hold `mesh_ok` high on J8 pin 3 / ball L19. A mesh break latches All-Stop.
8. Sol Lattice datagram port is the Raspberry Pi header JP8 (`rx_data[7:0]`, `rx_valid`, `rx_last`). `all_stop_o` is JP8 pin 22 / ball N18.
9. Status LEDs are active low: LED1 sealed, LED4 All-Stop.
10. Power the board, wait for USB enumeration, then run a dry-run flash command before the first live load.

Pin notes come from `sol-lattice/galactus255-option-c-cdc-2026-12-30/ecp5_evn.lpf`. UART balls P2/P3 are marked PARTLY CONFIRMED on that constraint file and need a visual check on the physical board.

## Linux flashing

Install `openFPGALoader` (preferred) or `ecpprog`. From this folder:

```
bash flash_ecp5_sram.sh --dry-run --board ecp5_evn --cable ft2232
bash flash_ecp5_sram.sh --board ecp5_evn --cable ft2232
bash flash_ecp5_spi.sh --dry-run --board ecp5_evn --cable ft2232
bash flash_ecp5_spi.sh --board ecp5_evn --cable ft2232
```

SRAM load is volatile and clears at power-off. SPI programming with `openFPGALoader -f` writes the board flash so the bitstream reloads at power-on. Both scripts refuse to run if the `.bit` SHA-256 does not match the Hardened v2 hash above.

## macOS flashing

Install `openFPGALoader` (Homebrew: `brew install openfpgaloader`). The same `.sh` scripts run under macOS bash. Hashing uses `shasum -a 256` when `sha256sum` is absent.

```
bash flash_ecp5_sram.sh --dry-run
bash flash_ecp5_sram.sh --board ecp5_evn --cable ft2232
bash flash_ecp5_spi.sh --dry-run
bash flash_ecp5_spi.sh --board ecp5_evn --cable ft2232
```

## Windows flashing

Install `openFPGALoader.exe` and put it on `PATH`. From this folder in `cmd.exe`:

```
flash_ecp5_windows.cmd sram --dry-run --board ecp5_evn --cable ft2232
flash_ecp5_windows.cmd sram --board ecp5_evn --cable ft2232
flash_ecp5_windows.cmd spi --dry-run --board ecp5_evn --cable ft2232
flash_ecp5_windows.cmd spi --board ecp5_evn --cable ft2232
```

Default target is SRAM. `spi` or `--spi` selects persistent flash. `--dry-run` prints the `openFPGALoader.exe` command and does not program the board.

## Bring-up verification

Dry-run uses a built-in mock responder and is the CI path:

```
python3 verify_live_ecp5_board.py --mode dry-run
```

The verifier checks chip ID `0x47323535`, version `0x00020000`, node `250`, key store sealed, Sol 0 refusal `0x15`, and All-Stop flag bit 2 (`all_stop_o = 1`).

Live UART register access, after a real board is connected:

```
python3 verify_live_ecp5_board.py --mode serial --port /dev/ttyUSB1 --baud 115200
```

On Windows use the COM port, for example `--port COM5`. Serial mode reads ID, VERSION, NODE, STATUS, OPER, and ENV_LAST over the UART protocol (`R` addr returns 4 big-endian bytes). Envelope checks need a datagram path: JP8 on the Hardened v2 bitstream, or a UDP-50255 gateway/bridge in front of the board. Serial mode sends Sol 0 and All-Stop envelopes to `--udp-host` / `--udp-port` (default `127.0.0.1:50255`) and then re-reads UART status.

UDP-50255 mode talks to a gateway or bridge that returns the `G255Q` status snapshot:

```
python3 verify_live_ecp5_board.py --mode udp --udp-host 127.0.0.1 --udp-port 50255
```

Honest limits for a freshly flashed Hardened v2 board:

- Reset leaves the key store unsealed. The sealed check passes only after Sol 0 anchor provisioning and SEAL.
- Reset leaves `all_stop_o` clear. Flag bit 2 All-Stop is accepted only on an authenticated envelope, which needs a valid AEAD key after SEAL.
- Sol 0 source refusal `0x15` is the envelope verdict. With `require_aead` at its reset value of 1, a plaintext Sol 0 datagram is refused as `0x14` before the source check. An AEAD Sol 0 datagram reaches the source check only after the key store is sealed.
- The Hardened v2 bitstream exposes UART registers and the JP8 datagram pins. It does not include the separate RMII Ethernet MAC package. UDP-50255 verification needs that host gateway or bridge.

## Kit self-test

```
python3 -m pytest -v test_ecp5_bringup_kit.py
```

The test checks bitstream hashes against the Hardened v2 sources, runs SRAM and SPI `--dry-run`, runs `verify_live_ecp5_board.py --mode dry-run`, checks Omega cleanliness of every Python file in this kit (0 hash characters, 0 docstrings, 0 dollar characters), and checks the credit line. When `bitstream/galactus255_ecp5.config` is regenerated, the kit test verifies its size and SHA-256. That generated `.config` is omitted from `SHA256SUMS.txt` because it is rebuilt on demand and is listed in `bitstream/.gitignore`.

## Files

- `bitstream/galactus255_hardened_v2_ecp5_85f.bit` and `.svf`: read-only copies of the Hardened v2 ECP5-5G bitstream
- `flash_ecp5_sram.sh`, `flash_ecp5_spi.sh`, `flash_ecp5_windows.cmd`: one-click flash helpers
- `verify_live_ecp5_board.py`: live or dry-run bring-up verifier
- `test_ecp5_bringup_kit.py`: kit self-test
- `SHA256SUMS.txt`: hashes of every file in this kit

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 7 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [bitstream/](bitstream/README.md)

## Manifest

- [flash_ecp5_spi.sh](flash_ecp5_spi.sh)
- [flash_ecp5_sram.sh](flash_ecp5_sram.sh)
- [flash_ecp5_windows.cmd](flash_ecp5_windows.cmd)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_ecp5_bringup_kit.py](test_ecp5_bringup_kit.py)
- [verify_live_ecp5_board.py](verify_live_ecp5_board.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
