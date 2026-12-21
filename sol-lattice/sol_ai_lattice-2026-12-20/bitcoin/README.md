# Bitcoin/Q9 prototype

This folder contains a research brief and a local simulation prototype. The Python
envelope uses the `cryptography` package for AES-256-GCM encryption and ML-DSA-87
(FIPS 204) signatures. It authenticates the protocol header as AES-GCM associated
data and signs the header, nonce, and ciphertext.

Keys are supplied by the caller: encryption takes a 32-byte AES key and a
`MLDSA87PrivateKey`; decryption takes the same AES key and the trusted sender's
`MLDSA87PublicKey`. This code does not generate, persist, provision, or rotate keys.
The AES key must be uniformly random; do not use a password directly.
Envelopes use canonical UTF-8 JSON, random 12-byte GCM nonces, and a 1 MiB payload
limit. Use the same `ReplayGuard` instance for all messages in a process. It rejects
duplicates, has a fixed capacity, never evicts entries, and does not survive a
process restart. Each verified envelope can drive at most one decision in-process.
The header (including act, band, UDP port, and message ID) is visible but
authenticated; only the payload is encrypted.

## Run

From this directory:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s code -p "test_*.py" -v
```

Typical local flow:

```python
from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA87PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from bitcoin_lattice_q9 import ReplayGuard, decide, envelope, open_envelope

signer = MLDSA87PrivateKey.generate()
aes_key = AESGCM.generate_key(bit_length=256)
packet = envelope(
    255,
    {"act": 255, "harms_earth": False},
    encryption_key=aes_key,
    signing_key=signer,
)
verified = open_envelope(
    packet,
    encryption_key=aes_key,
    verification_key=signer.public_key(),
    replay_guard=ReplayGuard(),
)
decision = decide(verified, quorum_votes=7)
```

`decide` accepts only a `VerifiedEnvelope` returned by `open_envelope`. Its
7-of-11 quorum is still a supplied vote count, not a set of independently
authenticated voter signatures. The model does not implement Bitcoin
transactions, a wallet, a node, network transport, consensus, or mainnet funds.
It is a cryptographic prototype, not a deployment-ready protocol.

## Remaining work before deployment

- Define trusted signer and voter identity, key provisioning, rotation, revocation,
  and recovery.
- Authenticate individual quorum votes rather than accepting a numeric count.
- Persist replay state across restarts and coordinate it safely across processes.
- Specify transport framing, message size limits, timeouts, version negotiation,
  and operational failure behavior.
- Obtain an independent cryptographic and protocol security review before any
  operational use.
