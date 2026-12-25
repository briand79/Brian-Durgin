# Start here

Choose a subsystem below for its setup, tests, and important documents.
The [shareable file index](../SHAREABLE_FILES.md) lets you browse all tracked
files by area. For Python 3.12 and optional dependencies, see the
[repository setup guide](SETUP.md).

## Try the Sol Lattice simulation on Windows

Extract the complete ZIP, then double-click
`tools/launchers/RUN_SOL_LATTICE.cmd` in the extracted folder. Python 3.12 or
newer must already be installed. The window stays open so you can read the
result or any error. It runs the default simulation only and does not save a
report or control hardware.

To choose a different simulated input, double-click
`tools/launchers/TRY_SOL_LATTICE.cmd`. Type a sector from the displayed list
and press Enter, then type a value and press Enter. Pressing Enter without
typing accepts the displayed default. The window remains open after the
result or an error.

For a visual screen, double-click
`tools/launchers/VISUAL_SOL_LATTICE.cmd`. Select a sector, enter a value, and
click **Run simulation**. Change the inputs and run again to compare results.
The window shows the last run's simulated HOLD and IDLE timeline and gate
result alongside a conceptual illustration. It requires Python's Tkinter
component.

The visual simulation starts with the simulated key and approval absent. The
proposal gate stays locked when IDLE until both simulated checkboxes are
selected and the other simulated checks pass. These checkboxes do not verify
a real key or VPN, and do not provide a real safety lockout.
To demonstrate an emergency stop, select **Simulate emergency stop** and click
**Run simulation** again. The simulated gate remains locked, even with both
other boxes selected. This does not stop or control real equipment.

To browse the extracted files visually, double-click
`tools/launchers/BROWSE_SOL_LATTICE.cmd`. Choose a subsystem or open folders
to see their files. Text files can be previewed; use **Open folder in
Windows** for images or other file types. The browser does not automatically
run files. It requires Python's Tkinter component and does not provide a
separate interface for every tool.

## Subsystems

- **Sol Lattice:** [Start and tests](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/START_HERE.md) |
  [Document shortcuts](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/shortcuts.md) |
  [Advisory demo](../sol-lattice/sol_ai_lattice-2026-12-20/README.md)
- **Quantum Nine (Q9):** [Start and tests](../sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/START_HERE.md) |
  [Original build-film post kit](../sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/build-film.md) |
  [A89 update post kit](../sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/build-film-a89.md)
- **Plane Omega Prime:** [Start and tests](../sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/START_HERE.md) |
  [Document shortcuts](../sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/shortcuts.md)
- **Event Horizon:** [Start and tests](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/cheat-sheets/START_HERE.md) |
  [Document shortcuts](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/cheat-sheets/shortcuts.md) |
  [Download package](../sol-lattice/sol_ai_lattice-2026-12-20/event-horizon-download-parts/downloads/README.md)
- **Bitcoin prototype:** [Setup and tests](../bitcoin/cheat-sheets/START_HERE.md) |
  [Signet configuration example](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/bitcoin-signet.conf.example) |
  [Transaction recovery](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/TRANSACTION_RECOVERY.md)

The Bitcoin launcher uses mocked RPC; its optional live Signet check is
separate. It is not a production wallet.

## More help

[Run examples](RUN_EXAMPLES.md) | [Simulation test guide](SIMULATION_TESTS_README.md) |
[Recovery guide](RECOVERY_GUIDE.md) | [Backup guide](BACKUP.md)

Most project materials describe paper designs or simulations. They do not
establish deployed hardware, a working drive, certification, or fabrication
approval. Historical documents may contain superseded plans or claims.
