# Bitcoin prototype: start here

The runnable code is a **test-network prototype**, not Bitcoin Core or a
production wallet. Default tests use mocked RPC, do not need a node, and do
not send transactions. The [research brief](BITCOIN_PROJECT_BRIEF.md) is a
dated historical document, not a current market or financial guide.

## 1. Set up

Install Python 3.12 and open a terminal at the repository root. The optional
Bitcoin dependency download requires internet access:

```powershell
python .\setup_lattice.py --bitcoin
```

This creates or reuses the repository's `.venv`; it does not install Bitcoin
Core, create a wallet, or configure a node. See the
[setup guide](../../docs/SETUP.md) for other platforms and environment options.

## 2. Run the tests

From the repository root on Windows:

```powershell
.\.venv\Scripts\python.exe .\bitcoin\cheat-sheets\RUN_ME.py
```

On Linux or macOS:

```sh
.venv/bin/python bitcoin/cheat-sheets/RUN_ME.py
```

The launcher uses the current Python interpreter and works from any directory.
It explicitly disables the opt-in live test for this run, even if it is enabled
in your shell. `OK` indicates the suite passed; one live Signet test is expected
to be skipped. A failure returns a nonzero exit code.

## 3. Optional live Signet smoke test

This is separate from `RUN_ME.py`. It requires an existing, running Bitcoin
Core node configured for Signet with RPC enabled and an existing wallet. It
checks the chain, loads the wallet if necessary, and generates a new receive
address. It does not create a wallet or broadcast a transaction.

In PowerShell at the repository root, replace the placeholders locally:

```powershell
$env:SOL_AI_SIGNET_LIVE = "1"
$env:SOL_AI_SIGNET_COOKIE = "C:\path\to\signet\.cookie"
$env:SOL_AI_SIGNET_WALLET = "existing-wallet-name"
.\.venv\Scripts\python.exe -m unittest discover -s .\sol-lattice\sol_ai_lattice-2026-12-20\bitcoin\code -p test_bitcoin_core_live.py -v
Remove-Item Env:\SOL_AI_SIGNET_LIVE, Env:\SOL_AI_SIGNET_COOKIE, Env:\SOL_AI_SIGNET_WALLET
```

The cookie path must refer to the local node's cookie, not its contents. Keep
cookies, wallet files, passwords, private keys, and transaction databases out
of Git and messages. The adapter connects only over loopback. Do not use a
mainnet wallet with this prototype.

## Where to go next

- [Bitcoin subsystem guide](../../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md):
  test-network configuration, transaction safeguards, and limitations.
- [Code and test index](../../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code/README.md).
- [Signet configuration example](../../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/bitcoin-signet.conf.example)
  and [transaction recovery guide](../../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/TRANSACTION_RECOVERY.md).
- [Project research brief](BITCOIN_PROJECT_BRIEF.md): dated background research.
- [Repository test guide](../../docs/SIMULATION_TESTS_README.md).

**Limits:** No mainnet support or production readiness is claimed. Replay
protection is in-process only; signer identity, key management, persistent
replay protection, and independent security review remain necessary.
