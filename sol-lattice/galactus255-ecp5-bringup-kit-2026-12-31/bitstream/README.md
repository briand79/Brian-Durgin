# Galactus-255 Hardened v2 ECP5-5G bitstream copies

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

These files are read-only copies of the verified 62.67 MHz Hardened v2 bitstream from `sol-lattice/galactus255-hardened-v2-2026-12-30/`. The originals were not moved or altered.

RTL and this 62.67 MHz bitstream are verified in simulation and place-and-route. Physical silicon bring-up runs when Brian connects a physical ECP5-5G FPGA board on his own machine.

| File | Bytes | SHA-256 |
|---|---|---|
| `galactus255_hardened_v2_ecp5_85f.bit` | 1039508 | `2b8cb2b1f1105ad80770d590807400f9917db6f920273f776bd16396ea228f35` |
| `galactus255_hardened_v2_ecp5_85f.svf` | 2198528 | `8a7bc0b29661867e063e170059980abc89f28918bafc8ed022b469ae9ebc91a8` |
| `galactus255_ecp5.config` | 15347937 | `61d78ba3422574c94247909dac4efd794fff2c35d497e975595efeab34fdadeb` |

The Hardened v2 pack command produced `.bit` and `.svf`. The uncompressed `.config` named in the Hardened v2 manifest (`synth/galactus255_ecp5.config`) was not in the repository; it was regenerated on 2026-12-31 by running `ecpunpack` on the verified `.bit` in this folder, following the manifest's own recipe, and the round trip was verified the same day: `ecppack --compress` on the regenerated `.config` reproduces the verified `.bit` byte for byte (`cmp` clean). At 15,347,937 bytes the `.config` exceeds the GitHub connector snapshot request limit used to file this kit (HTTP 413), so it is not stored in this snapshot: regenerate it with `ecpunpack galactus255_hardened_v2_ecp5_85f.bit galactus255_ecp5.config` and confirm the SHA-256 in the table above. The kit test verifies the file whenever it is present. `SHA256SUMS.txt` covers the stored kit files; the generated `.config` is ignored by `.gitignore` and checked by hash when present. The `.config` is the uncompressed configuration image for the same device; the flash helpers load the `.bit`.

Device: LFE5UM5G-85F-8BG381C. Flash helpers in the parent folder load the `.bit` file. The `.svf` file is the SVF programming image of the same pack.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [.gitignore](.gitignore)
- [galactus255_hardened_v2_ecp5_85f.bit](galactus255_hardened_v2_ecp5_85f.bit)
- [galactus255_hardened_v2_ecp5_85f.svf](galactus255_hardened_v2_ecp5_85f.svf)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
