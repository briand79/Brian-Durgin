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

The default test run uses mocked Bitcoin Core RPC. An optional live Signet smoke
test checks the chain and obtains a receive address from an existing wallet; it
does not create a wallet or broadcast a transaction. Opt in by setting
`SOL_AI_SIGNET_LIVE=1`, `SOL_AI_SIGNET_COOKIE` to the local cookie-file path, and
`SOL_AI_SIGNET_WALLET` to an existing wallet name before running the suite.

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

See the [Signet configuration example](bitcoin-signet.conf.example). It is
for review and is not loaded automatically by the Python prototype.

The client checks the active chain before wallet actions and refuses mainnet or
regtest. Use `expected_chain="test"` for Testnet3 (RPC port 18332) or
`expected_chain="testnet4"` for Testnet4 (RPC port 48332). Wallet private keys
remain inside Bitcoin Core; this adapter does not export them.

```python
import os
from decimal import Decimal
from getpass import getpass
from pathlib import Path

from bitcoin_core_rpc import BitcoinCoreClient, BitcoinTransactionManifest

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
    with BitcoinTransactionManifest(Path("signet-transactions.sqlite")) as manifest:
        txid = client.send_test_transaction(
            recipient_address,
            Decimal("0.00001000"),
            manifest=manifest,
            manifest_id="unique-payment-reference-001",
            confirm=True,
        )
finally:
    client.lock_wallet()
```

Every send requires an explicit confirmation flag and a stable, caller-generated
manifest ID. The SQLite manifest is written before the RPC send. Reusing the same
ID and transaction details returns the saved transaction rather than sending
again. If the connection fails after the request may have reached Core, the entry
remains `broadcast_unknown`; it cannot be resent automatically. Find the
transaction in the wallet history by its `sol-ai-manifest:<id>` comment, then use
`reconcile_test_transaction` with its transaction ID to record its status. The
adapter verifies that the wallet transaction comment, recipient, and amount match
the manifest before reconciling. The manifest contains addresses and amounts, so
keep its local database access-controlled and backed up appropriately.
For uncertain sends and confirmation updates, follow the
[transaction recovery guide](transaction-recovery.md).

The adapter does not implement consensus, run a node, or enable mainnet
transactions. `decide` accepts only a `VerifiedEnvelope` returned by
`open_envelope`, and its 7-of-11 quorum is still a supplied vote count, not a set
of independently authenticated voter signatures. This is not a deployment-ready
wallet or protocol.

## Remaining work before deployment

- Define trusted signer and voter identity, key provisioning, rotation, revocation,
  and recovery.
- Authenticate individual quorum votes rather than accepting a numeric count.
- Persist replay state across restarts and coordinate it safely across processes.
- Define operational review and recovery procedures for unresolved transaction
  manifests.
- Run the opt-in live Signet smoke test after Bitcoin Core is installed and synced.
- Obtain an independent cryptographic and protocol security review before any
  operational use.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 2 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [code/](code/README.md)
- [compatibility/](compatibility/README.md)

## Manifest

- [bitcoin-signet.conf.example](bitcoin-signet.conf.example)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [transaction-recovery.md](transaction-recovery.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
