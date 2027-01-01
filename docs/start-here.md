# Start here

Choose a subsystem below for its setup, tests, and important documents.
The [shareable file index](../SHAREABLE_FILES.md) lets you browse all tracked
files by area. For Python 3.12 and optional dependencies, see the
[repository setup guide](SETUP.md).

## Use the simulator in a browser

**[Phone simulator](https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html)**
| **[Laptop simulator](https://briand79.github.io/Brian-Durgin/laptop-scenario.html)**

Both shortcuts also appear as buttons at the top of all three simulator pages,
outside the simulation controls. They open the hosted pages and require an
internet connection; switching pages does not automatically transfer inputs.

Open the [Sol AI Lattice simulator](https://briand79.github.io/Brian-Durgin/)
on a phone or laptop. No simulator or scenario file needs to be downloaded.
Opening the hosted page requires an internet connection; the simulation runs
in the browser and does not send its inputs or results to a server. Remembered
inputs stay in that browser on that device, not across devices.

For an individual sector, open its name under **Individual sector simulations**,
move its simulated-value slider, and select **Run**. Each run starts other
sectors at neutral and shows modeled recovery and cascades. The slider covers
0–10; the number field accepts 0–100000. Copy or share results without a
download; saving a report is optional. Individual settings use the same
remember/forget choice as the combined scenario.

Use **Compare two sector scenarios** to select a sector and value for A and B,
then compare their independent timelines, HOLD counts, modeled peaks,
composites, and initial cascades. Recovery can be turned off for both cases.
The comparison does not change other simulator inputs or rank real-world safety.
Copy or share its report without downloading; saving is optional. Its scenario
link loads both cases without running them. Anyone with the link can read the
inputs. Valid comparison settings use the existing remember/forget choice.

This is the application lattice simulation and its four-stage demonstration,
not every simulator in the repository. It does not include the separate team
monitor, Q9 grids, record seals, or operator gate. For the other local
simulations, see the [simulation test guide](simulation-tests.md) and subsystem
links below. Their existing programs have different dependencies and do not
become browser-accessible automatically.

## Try the Sol Lattice simulation on Windows

In an existing local repository checkout or extracted ZIP, double-click
`tools/launchers/RUN_SOL_LATTICE.cmd`. Python 3.12 or newer must already be
installed. The window stays open so you can read the result or any error. It
runs the default simulation only and does not save a report or control hardware.

To choose a different simulated input, double-click
`tools/launchers/TRY_SOL_LATTICE.cmd`. Type a sector from the displayed list
and press Enter, then type a value and press Enter. Pressing Enter without
typing accepts the displayed default. The window remains open after the
result or an error.

For a visual screen, double-click
`tools/launchers/VISUAL_SOL_LATTICE.cmd`. Select a sector, enter a value, and
click **Run simulation**. Change the inputs and run again to compare results.
The value slider adjusts from 0 to 10; enter larger values in the number field.
The window shows the last run's simulated HOLD and IDLE timeline and gate
result alongside a conceptual illustration. It requires Python's Tkinter
component.

The visual simulator remembers its last valid sector and value on the laptop.
Use **Forget saved inputs** to remove them and turn remembering off for the
current session. Simulated key, approval, and emergency-stop settings are not
remembered. **Copy results** copies the last successful run for pasting into
another app; **Save results (.txt)** is optional. These controls do not
automatically send or synchronize anything.

Use **Copy scenario** and **Paste scenario** to share the desktop sector and
value as text without a file. **Copy scenario link** creates a browser link
to the same inputs; it is not a phone simulator scenario. Pasting resets the simulated key and approval, leaves the
simulated emergency stop unchanged, and does not run the simulation.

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

For other models, double-click `tools/launchers/SIMULATION_WORKBENCH.cmd`.
Choose Application lattice, Green team, Q9 advisory, Plane Omega Prime, or
Event Horizon Gate 07. The screen runs the corresponding local model and
provides **Copy results**, optional **Save results**, **Copy scenario**, and
**Paste scenario**. It remembers valid inputs per model on the laptop;
**Forget saved inputs** removes them and turns remembering off. Sharing is
manual by pasting text; nothing is automatically sent or synchronized.
**Copy scenario link** provides a browser link that can be shared using the
device's share sheet when available. Anyone with the link can read its inputs.
Opening the link shows scenario text; it does not run the laptop simulation.
Workbench scenarios are not interchangeable with phone scenarios or the
separate desktop visual simulator. Plane Omega uses its fixed built-in scenarios;
the Green team choices are offline scenarios, not a live monitor. The
workbench does not cover every archived simulation or add phone browser access.

## Subsystems

- **Sol Lattice:** [Start and tests](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/start-here.md) |
  [Document shortcuts](../sol-lattice/sol_ai_lattice-2026-12-20/lattice/cheat-sheets/shortcuts.md) |
  [Advisory demo](../sol-lattice/sol_ai_lattice-2026-12-20/README.md)
- **Quantum Nine (Q9):** [Start and tests](../sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/start-here.md) |
  [Original build-film post kit](../sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/build-film.md) |
  [A89 update post kit](../sol-lattice/sol_ai_lattice-2026-12-20/q9/cheat-sheets/build-film-a89.md)
- **Plane Omega Prime:** [Start and tests](../sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/start-here.md) |
  [Document shortcuts](../sol-lattice/sol_ai_lattice-2026-12-20/plane-omega-prime/cheat-sheets/shortcuts.md)
- **Event Horizon:** [Research start and tests](../event-horizon/research/cheat-sheets/start-here.md) |
  [Event Horizon hub](../event-horizon/README.md) |
  [Download package](../event-horizon/download-parts/downloads/README.md)
- **Bitcoin prototype:** [Setup and tests](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/compatibility/cheat-sheets/start-here.md) |
  [Signet configuration example](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/bitcoin-signet.conf.example) |
  [Transaction recovery](../sol-lattice/sol_ai_lattice-2026-12-20/bitcoin/transaction-recovery.md)

The Bitcoin launcher uses mocked RPC; its optional live Signet check is
separate. It is not a production wallet.

## More help

[Run examples](run-examples.md) | [Simulation test guide](simulation-tests.md) |
[Recovery guide](recovery-guide.md) | [Backup guide](BACKUP.md)

Most project materials describe paper designs or simulations. They do not
establish deployed hardware, a working drive, certification, or fabrication
approval. Historical documents may contain superseded plans or claims.
