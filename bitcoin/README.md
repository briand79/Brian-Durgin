# Bitcoin

Start with the [Bitcoin cheat sheets](cheat-sheets/START_HERE.md) for setup,
the safe test launcher, and the optional live Signet check. The dated research
brief is in [`cheat-sheets/`](cheat-sheets/BITCOIN_PROJECT_BRIEF.md).
The supported Bitcoin code lives in the Sol AI Lattice subsystem:

- [Bitcoin Core RPC adapter](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code/bitcoin_core_rpc.py)
- [Cryptographic envelope and advisory model](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code/bitcoin_lattice_q9.py)
- [Subsystem documentation](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/README.md)

Run its tests from the repository root:

```powershell
python -m pip install -r sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/requirements.txt
python -m unittest discover -s sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/code -p "test_*.py" -v
```

The RPC adapter requires an existing local Bitcoin Core node and only supports
Signet, Testnet3, or Testnet4. The default tests mock Core. An opt-in Signet
smoke test reads chain state and generates an address from an existing wallet;
it never broadcasts a transaction.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 1 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [cheat-sheets/](cheat-sheets/README.md)

## Manifest

- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
