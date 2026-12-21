# Bitcoin

The research brief is in [`cheat-sheets/`](cheat-sheets/BITCOIN_PROJECT_BRIEF.md).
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
