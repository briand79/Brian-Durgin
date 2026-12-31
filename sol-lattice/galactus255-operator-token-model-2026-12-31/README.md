# Galactus-255 Operator Token Card-Side Firmware Model (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Paper and simulation only. This package is a software model of the operator
token (smart card) side of the Galactus-255 OP_AUTH exchange. It is not
firmware for a real token, it has never run on hardware, and it holds no real
keys.

## Test keys only

Every key in this package is a labelled test fixture. The LM-OTS / LMS test
key is generated deterministically in `operator_token.py` from the strings
`G255 operator token TEST identifier, not a real key` and
`G255 operator token TEST seed, not a real key`, and the test PIN is
`20261213`, the same public test PIN the bridge suite uses. A real token
with real, hardware-born keys is build mode and is not in this package.

## What existed before, and what this adds

- The host bridge (`sol-lattice/galactus255-iso7816-chaining-2026-12-31/`)
  speaks SLCR-1 frames to a card reader and reassembles the chained APDU
  response into the SPI reply `0x5A || PIN[8] || siglen[2] || signature`.
  Its only card was a mock that replayed a stored signature pattern.
- The FPGA side (`galactus_crypto.v`, OP_AUTH) builds a fresh challenge as
  SHA-256(`G255/CHALLENGE/v1\0` || boot nonce || counter), sends
  `0xA5 || op_cmd[4] || challenge[32]` over SPI, checks the returned PIN
  against a salted SHA-256 binding, and verifies an HSS/LMS signature over
  the 58-byte message `G255/OPERATOR-AUTH/v1\0` || challenge || op_cmd
  with the structural checks in `lms_verify.v`.
- Neither side had code for the token that answers. This package is that
  token, modelled in Python: it receives the challenge, presents the PIN,
  and produces a real HSS/LMS signature (RFC 8554, SHA-256, n = 32) over
  exactly the message the FPGA verifies.

## Signature parameters, and why the signature is 2,512 bytes

HSS with one level (L = 1, Nspk = 0) over LMS with tree height 10
(LMS type 6) and LM-OTS Winternitz w = 4 (LM-OTS type 3, p = 67):

- LM-OTS signature body: 4 (q) + 4 (type) + 32 (randomizer C) + 67 x 32 (y)
- LMS trailer: 4 (type) + 10 x 32 (authentication path)
- LMS signature total: 2,508 bytes; HSS header (Nspk) adds 4: 2,512 bytes

That is exactly the `HSS_LMS_SIG_LEN` the bridge reassembles and the length
`lms_verify.v` recomputes from the parameter types. The model implements
signing and verification following the same byte layouts the RTL verifier
consumes: message digest `H(I || q || D_MESG || C || message)`, checksum
digits with ls = 4, chain hashes `H(I || q || i (u16) || j (u8) || x)`,
public-key hash with D_PBLC, leaf hash with D_LEAF, and interior hashes
with D_INTR. Each leaf signs at most once; the leaf index q advances on
every signature and is never reused.

## Card-side APDU model

`OperatorTokenCard` is the card. It auto-selects its applet at power-on
(which is what the bridge expects) and also answers explicit APDUs:

- SELECT (CLA `00`, INS `A4`) with AID `F0 47 32 35 35 4F 50 01` returns
  the AID, PIN tries remaining and the signature length, SW `9000`.
  A wrong AID returns SW `6A82` and deselects the applet.
- VERIFY (CLA `00`, INS `20`) presents a PIN to the card itself. A correct
  PIN sets the verified state and restores 3 tries (SW `9000`). A wrong
  PIN returns SW `63Cx` with x tries remaining; at zero tries the card
  blocks and further VERIFY attempts return SW `6983`.
- GET STATUS (CLA `80`, INS `F2`) returns `G255`, the selected and
  verified flags, tries remaining, the blocked flag, the next leaf index,
  the signature length and the leaves remaining.
- GET TOKEN (CLA `80`, INS `C0`, data = op_cmd[4] || challenge[32]) is the
  bridge command. The card signs `domain || challenge || op_cmd` with the
  next leaf and stages PIN[8] || signature[2512] for chained delivery:
  chunks of at most 510 data bytes, SW `61xx` while more remain, SW `9000`
  on the last chunk, continued with GET RESPONSE (CLA `00`, INS `C0`).

`TokenReaderAdapter` wraps the card in the SLCR-1 reader framing the
bridge consumes (`tok_present`, presence frame, power-on frame returning
ATR `3B00`, transceive), so the unmodified bridge drives the model card
directly. Pulling the card through the adapter makes the bridge abort the
exchange and zero its partial buffer, as with the mock.

## Interoperation results

`test_bridge_interop.py` loads the bridge module from the sibling package
by path and pairs it with this model. The OP_AUTH exchange succeeds end to
end with the correct PIN and signature (5 SLCR-1 frames, SPI reply parses,
PIN binding matches, signature verifies against the model public key under
the FPGA message layout). It fails with a wrong PIN (the bridge refuses
with `wrong PIN refused` and records no session), and it fails with a
malformed signature (a flipped byte in transit or in the parsed reply, and
a truncated signature, all fail verification). Exact counts are in
`RESULTS.md`.

## Run

```sh
python3 -m pytest -v test_operator_token.py test_bridge_interop.py
sha256sum -c SHA256SUMS.txt
```

## Boundary

Software model with test keys only: no real token, no real keys, no
hardware, no deployment. Producing a physical operator token with
hardware-born keys is build mode.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 6 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [operator_token.py](operator_token.py)
- [README.md](README.md)
- [RESULTS.md](RESULTS.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_bridge_interop.py](test_bridge_interop.py)
- [test_operator_token.py](test_operator_token.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
