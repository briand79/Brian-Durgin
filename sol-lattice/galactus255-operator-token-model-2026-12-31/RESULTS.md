# Results Log (2026-12-31)

Paper and simulation only. Software model with test keys only; a real
token with real keys is build mode.

Environment: Python 3.12.3, pytest 9.2.0, standard library only
(`hashlib`, `hmac`, `struct`). No LMS library is installed in the sandbox,
so RFC 8554 HSS/LMS signing and verification are implemented directly in
`operator_token.py` on top of SHA-256.

## This package

Command:

```sh
python3 -m pytest -q test_operator_token.py test_bridge_interop.py
```

Result: 32 passed in 4.80 s.

- `test_operator_token.py`: 24 tests collected, 24 passed. Card APDU
  handling (SELECT, VERIFY with try counter and blocking, GET STATUS,
  GET TOKEN, GET RESPONSE chaining, unknown CLA/INS, deselected state,
  card pull), test-key structure against the FPGA parameter expectations,
  challenge derivation and PIN binding against the `galactus_crypto.v`
  formulas, 58-byte OP_AUTH message layout, signature verification, fresh
  leaf per signature, malformed and truncated signature rejection, and
  Omega cleanliness of every Python file in the package.
- `test_bridge_interop.py`: 8 tests collected, 8 passed. Loopback pairing
  of this model with the unmodified bridge from
  `sol-lattice/galactus255-iso7816-chaining-2026-12-31/`: OP_AUTH exchange
  succeeds end to end (5 frames, 2,512-byte signature verifies, PIN
  binding matches), succeeds after a card-side VERIFY, fails with a wrong
  PIN (`wrong PIN refused`, no session recorded), fails with a malformed
  signature (byte flipped in transit, byte flipped in the parsed reply,
  and a truncated signature all fail verification), aborts on a mid-chain
  card pull with the partial buffer zeroed, and two sequential exchanges
  consume two fresh leaves and both verify.

## Existing suite, unchanged

Command (in `sol-lattice/galactus255-iso7816-chaining-2026-12-31/`):

```sh
python3 -m pytest -q test_iso7816_chaining.py
```

Result: 18 passed in 0.58 s. The bridge package and the FPGA RTL were used
as read-only references and are not modified by this package.
