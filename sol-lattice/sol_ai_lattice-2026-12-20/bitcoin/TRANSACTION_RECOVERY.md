# Recovering an interrupted test-network transaction

This procedure applies to this prototype's Signet/Testnet transaction
manifest. It is not a production wallet or a mainnet recovery procedure.
Never paste cookies, wallet passwords, private keys, or the database into an
issue, message, or public repository.

## Stop and preserve the evidence

1. **Do not retry or create a new manifest ID just because a response was
   lost.** The node may already have sent the transaction.
2. Keep the original SQLite manifest, its manifest ID, the wallet name,
   network, recipient, and amount. Protect and back up the database using a
   SQLite-safe backup while it is not being written; it contains sensitive
   transaction information. Do not edit its rows or delete it to force a retry.
3. Check the original local Bitcoin Core node and wallet on the original test
   network. Its wallet transaction comment is `sol-ai-manifest:<manifest_id>`.
   Look for that comment in wallet transaction history and verify the
   recipient and amount. History searches may be incomplete; not finding a
   transaction is **not** proof it was never sent.

## Interpret the manifest

| State | Meaning and action |
|---|---|
| `prepared` | Intent was recorded; this adapter has not recorded a broadcast start. Investigate before taking further action. |
| `broadcast_unknown` | A broadcast was started but its outcome was not recorded. Do not resend. Find the original transaction and reconcile it. |
| `broadcast` | A transaction ID was recorded; zero confirmations are recorded. Check the original wallet and reconcile to refresh its status. |
| `confirmed` | At least one confirmation was recorded at the last reconciliation. Confirmations can change; reconcile again when needed. |
| `rejected` | Bitcoin Core returned an RPC rejection, recorded in `last_error`. Review the error and wallet history before considering a new ID. |

If the transaction ID cannot be established, leave `broadcast_unknown`
unresolved and investigate; this prototype does not provide an automatic
safe retry or an automatic way to prove a send did not happen. If Core reports
a conflict or a negative confirmation count, stop and investigate: the adapter
does not reconcile negative confirmations.

## Reconcile a verified transaction

This operation updates the existing manifest database. It does **not** send a
transaction. First confirm that the original wallet is loaded on the correct
test network and that the transaction ID belongs to the intended payment.
From the repository root, start the configured Python interpreter and run
the following only after replacing the placeholders locally:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path("sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code").resolve()))
from bitcoin_core_rpc import BitcoinCoreClient, BitcoinTransactionManifest

database = Path(r"C:\path\to\existing-test-manifest.sqlite")
cookie = Path(r"C:\path\to\signet\.cookie")
wallet_name = "existing-wallet-name"
manifest_id = "original-manifest-id"
txid = "original-64-character-transaction-id"

if not database.is_file():
    raise FileNotFoundError("Use the existing manifest database; do not create a replacement.")
client = BitcoinCoreClient(cookie, wallet_name=wallet_name, expected_chain="signet")
with BitcoinTransactionManifest(database) as manifest:
    entry = manifest.get(manifest_id)
    if entry is None or entry.chain != "signet" or entry.wallet_name != wallet_name:
        raise ValueError("Manifest, network, or wallet does not match the original transaction.")
    result = client.reconcile_test_transaction(manifest, manifest_id, txid)
    print(result.status, result.confirmations)
```

For Testnet3 or Testnet4, use the matching adapter chain name (`test` or
`testnet4`) in **both** the client and the manifest check, and the original
node's cookie. The adapter checks the test network, transaction ID, wallet
comment, recipient, and amount before updating the entry. A mismatch or
missing transaction raises an error; do not bypass it.

See the [subsystem guide](README.md) and
[Bitcoin start guide](../../../bitcoin/cheat-sheets/START_HERE.md) for setup
and test-network limitations.
