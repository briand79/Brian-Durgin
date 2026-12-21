# Bitcoin/Q9 prototype

This folder contains a research brief and a test-network prototype. The Python
envelope uses the `cryptography` package for AES-256-GCM encryption and ML-DSA-87
(FIPS 204) signatures. It authenticates the protocol header as AES-GCM associated
data and signs the header, nonce, and ciphertext. `bitcoin_core_rpc.py` connects
to an existing Bitcoin Core node over loopback JSON-RPC; it does not implement or
install Bitcoin consensus software.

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

## Bitcoin Core Signet wallet

Install Bitcoin Core separately and start it on Signet. The default RPC address is
`http://127.0.0.1:38332`; the client accepts only loopback HTTP and uses Core's
local `.cookie` authentication. On Windows, the default cookie path is typically
`%APPDATA%\Bitcoin\signet\.cookie`. The node must have RPC enabled; the default
Signet configuration uses:

```ini
server=1
signet=1
```

The client checks the active chain before wallet actions and refuses mainnet or
regtest. Use `expected_chain="test"` for Testnet3 (RPC port 18332) or
`expected_chain="testnet4"` for Testnet4 (RPC port 48332). Wallet private keys
remain inside Bitcoin Core; this adapter does not export them.

```python
import os
from decimal import Decimal
from getpass import getpass
from pathlib import Path

from bitcoin_core_rpc import BitcoinCoreClient

cookie = Path(os.environ["APPDATA"]) / "Bitcoin" / "signet" / ".cookie"
client = BitcoinCoreClient(cookie)
client.get_blockchain_info()
client.create_wallet("SolTestWallet", getpass("New wallet passphrase: "))
receive_address = client.get_new_address("faucet")
print("Signet receive address:", receive_address)

# After funding this wallet with valueless Signet coins:
recipient_address = input("Recipient Signet address: ").strip()
client.unlock_wallet(getpass("Wallet passphrase: "))
try:
    txid = client.send_test_transaction(
        recipient_address,
        Decimal("0.00001000"),
        confirm=True,
    )
finally:
    client.lock_wallet()
```

`send_test_transaction` broadcasts only when called with `confirm=True`; the
included tests use a mocked RPC node and do not broadcast. `decide` accepts only a
`VerifiedEnvelope` returned by `open_envelope`. Its 7-of-11 quorum is still a
supplied vote count, not a set of independently authenticated voter signatures.
The adapter does not implement consensus, run a node, or enable mainnet
transactions. This is not a deployment-ready wallet or protocol.

## Remaining work before deployment

- Define trusted signer and voter identity, key provisioning, rotation, revocation,
  and recovery.
- Authenticate individual quorum votes rather than accepting a numeric count.
- Persist replay state across restarts and coordinate it safely across processes.
- Handle uncertain transaction-broadcast outcomes without risking duplicate sends.
- Add live-node Signet integration checks after Bitcoin Core is installed and synced.
- Obtain an independent cryptographic and protocol security review before any
  operational use.
