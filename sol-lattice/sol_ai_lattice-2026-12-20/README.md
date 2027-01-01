# Sol AI Lattice Subsystem

Design by Brian Joseph Durgin.

This subsystem consolidates the repository's files while preserving the original project
directories. The core Sol AI lattice is advisory-only: it models 15 planetary sectors, a
calm-tick hold, a Q9 grid simulation, SHA-256 record seals, and an operator-chip proposal
gate. It does not control utilities or SCADA and never requests all-stop.

## The two simulator pages in plain words (updated 2027-01-01)

**SOL Lattice simulator, live: https://briand79.github.io/Brian-Durgin/**
(source `phone_simulator.html` in this folder, published as the site index)

**Laptop scenario page, live: https://briand79.github.io/Brian-Durgin/laptop-scenario.html**
(source `laptop_scenario.html` in this folder)

Both pages now carry the same full simulator as the phone simulator PWA, and each is a
single self-contained HTML file: download the file from this folder and open it in a
browser to run it locally, fully offline. The laptop page keeps its original job as
well: its scenario-link box at the top still reads a pasted scenario link and shows the
inputs to copy into the desktop simulator or workbench; the full simulator panels sit
below it. It updates when the link fragment changes, and clears the previous inputs
if the new link is invalid. Everything here is a training and information simulation;
it controls nothing real.

What is in the simulator on both pages:

- The pages' own sector simulation, unchanged, plus: an act/IP node mapper (acts 1 to
  255; act 0 is Sol, never assigned), envelope builder and inspector, the Eight Laws
  gate, and the 7-of-11 quorum.
- Facility profiles: 3 facilities (Power Plant, Water Treatment Plant, Wastewater
  Plant), 17 departments, 54 drill scenarios, band-correct equipment node maps,
  monitored parameters, a plain explanation of each department, and what each
  department wants from its simulator.
- Both-required admission: AEAD and an ML-DSA-87 signature verdict must both pass (the
  signature verdict is a modeled simulation step, labeled in the page; no real ML-DSA
  cryptography in the page), following Brian's ruling of 2026-12-31 (PR #147).
- An event ledger with incident replay, alarms by band, and a printable shift/incident
  report; cascade, quorum, all-stop (paper figures of record 29.5 ms and 524.82 ms,
  labeled as paper figures; animation timing illustrative) and red-team drills;
  trend view, shift handover, two linked sites, trainee scoring, build-your-own
  profiles (band-checked, Sol 0 refused), an Eight Laws auditor's walk-through,
  work orders with envelope sign-off, and a plain-language refusal explainer.
- The 15 sectors in Brian's order (Water, Sewer, Trash, Gas, Hospital, Police, Fire,
  Military, Transport, Comms, Housing, Plants, Organics, Rocks, Atmosphere) with 61
  subsystems, parameters, real-fault scenarios and node maps; water treatment folds
  into Water, wastewater into Sewer; cross-sector cascades ledger at every sector
  touched.
- Every parameter is a typed-number input with its meaning, unit, normal range and
  what happens past its limits; crossing a limit raises the band alarm and writes to
  the ledger. A plain-language guide explains the lattice, the Eight Laws, act
  addresses and Sol 0, the envelope and the both-required rule, and how to read the
  gauges. Weather events roll from the Atmosphere sector across the others; a
  people-count layer shows how many people a failure touches (served population is
  operator-entered; impacts appear on the panels and in the report); supplies run
  down as drills consume them and resupply arrives as a Transport movement (ordered,
  in transit, delivered, all ledgered), with stated consequences when a store runs
  out.
- Named Command nodes 1 to 15: quorum seats Ecology 1, Ecology 2, Ecology 3,
  Engineering 1, Engineering 2, Indigenous Steward 1, Indigenous Steward 2,
  Agriculture 1, Agriculture 2, Ethics, At-Large; posts without a quorum vote: 12
  All-Stop Authority, 13 Ledger Anchor, 14 Cage Watch, 15 Succession Watch. The
  gate's voting blocs stay the filed 3/3/3/2 grouping by seat number; the role names
  are the human-oversight names for the same seats.

Tests: `test_phone_simulator_profiles.py` covers the root simulator page and
`test_laptop_scenario_profiles.py` covers the laptop page (original scenario-link
behavior kept, full extension present and running).

C engine (added 2027-01-01): both pages embed the Plane Base Omega C core
compiled to WebAssembly (`sol_c_engine.js`, package
`sol-lattice/galactus255-c-engine-wasm-2027-01-01`, embedded verbatim inside
the existing script blocks - the root page keeps its single `<script>` tag).
Each page's C engine panel shows "C engine: live" only when the module loads
and routes the law gate, addressability/band, 7-of-11 quorum and
both-required envelope admission verdicts (modeled AEAD / ML-DSA-87 inputs,
labeled simulation; no keys are in the pages) plus ledger verification
through the real C code; if the module cannot load, the panel says so plainly
and those verdicts stay disabled. Tests: `test_c_engine_wiring_pages.py`.
The page security policy permits WebAssembly compilation without permitting
JavaScript eval. Browser tests require Playwright and its Chromium browser;
run `python -m playwright install chromium` after installing the test requirements.
These remain simulated verdicts, not hardware control or real cryptographic checks.

## Subsystem map

- `sol_ai_lattice.py` and `test_sol_ai_lattice.py`: core advisory model and verification.
- `lattice/`: Sol Lattice software, papers, boards, and hardware packages.
- `q9/`: Quantum Nine simulation, chip papers, and RTL. The Prime simulation
  scales finite amplitudes before normalization to avoid overflow and underflow.
- `plane-omega-prime/`: whole-system OS and integration material.
- `sol-lattice/`: A125 hold timer and CDC synchronizer ruling packages.
- Event Horizon engineering, simulations, and reports live in the
  [repository Event Horizon folder](../../event-horizon/README.md), including
  [spacetime and warp research](../../event-horizon/research/spacetime-warp-research.md),
  a theoretical comparison of fold ideas and published warp metrics, and the
  [Gate 07 research cheat sheet](../../event-horizon/research/cheat-sheets/GATE_07_RESEARCH_CHEAT_SHEET.md).
- `bitcoin/`: cryptographic-envelope prototype and local Bitcoin Core RPC adapter
  for Signet/Testnet; no node implementation or mainnet transaction support.
- `MUSE_VIDEO_SCRIPTS_BY_FOLDER.md`: short, Muse-ready scripts for each top-level
  project folder, including transparent status clips for currently empty folders.
- `reports/`: historical verification and test reports.
- `REPOSITORY_OVERVIEW.md`: original repository overview.
- `.gitignore`: a copy of the root Git ignore rules.

## Core behavior

- Bad and out-of-range sector values become neutral 1.0 and set the data-quality flag.
- Faulty frames do not replace the rapid-increase baseline: the next valid frame is
  compared with the last valid effective values, even if faulty ticks intervened.
  This comparison has no elapsed-time information.
- Electric stress cascades to water and hospitals; rocks cascade through organics, plants, and
  atmosphere; gas stress cascades toward housing.
- Cascades can produce modeled effective values above the raw input limit; rapid-increase
  checks compare these effective values rather than treating them as invalid inputs.
- Stress enters HOLD; only three consecutive calm ticks clear it, and `reset()` cannot bypass that release rule.
- The first nine effective sector values map to a 3 by 3 grid of Q9 data
  cells with a separate parity row and column (`q9_full_grid`, 4 by 4).
  The original `q9_grid` remains a 3 by 4 compatibility field: its third
  row is parity, so it represents only the first six sector values.
  These model checks do not establish physical chip behavior or security.
- Records carry SHA-256 seals and identify their lattice instance and tick.
- The proposal gate requires an IDLE record with no data-quality fault, 7-of-11 quorum,
  explicit operator approval, and valid operator/signature/replay/expiry checks. Only the
  most recent record from the same instance is accepted; reset invalidates that record.

## Simulation status

### Application lattice scenarios

For an interactive phone-friendly version, open the
[simulator in your browser](https://briand79.github.io/Brian-Durgin/). No
simulator or scenario file needs to be saved on your phone. The hosted page
needs an internet connection to open; the simulation then runs in the page
without sending inputs or results to a server. Valid inputs are remembered
only in that browser on that device.

The [standalone simulator file](phone_simulator.html) remains available for
optional offline use. It works without a server or external resources.

For a quick start, choose an **example scenario** and select **Load example**.
The neutral example uses all sectors at 1 and 7 imaginary votes. The HOLD and
recovery example uses military 2 and 7 votes; the below-threshold example uses
military 2 and 5 votes. All other sectors are 1, and neutral recovery is on.
Loading replaces current inputs and settings; select **Run simulation** to see
the results. These examples are invented, not actual readings or votes.
Select **Compare all examples** to see their simulated timelines and separate
vote-gated recovery side by side without changing the current inputs or report.
After comparing, choose **Save comparison (.txt)** to download that summary.

Under **Individual sector simulations**, open any of the 15 sectors and adjust
its slider or number field. Each individual run uses that value and starts all
other sectors at neutral, then simulates neutral recovery. Its results can be
copied, shared, or optionally saved; its scenario link opens the combined
simulator with the same initial inputs. The slider covers 0 to 10; values up
to 100000 can be typed. Individual settings are remembered locally when the
existing remember option is enabled and removed by **Forget saved scenario**.
Individual and combined inputs remain separate.

**Compare two sector scenarios** runs A and B independently with adjustable
sector values and optional neutral recovery. Its table compares timelines,
HOLD counts, initial modeled peaks, composites, and cascades. Identical cases
are allowed; comparisons are not a real-world safety ranking. Copy/share
reports and share comparison-input links without a download, or optionally
save text. Opening a comparison link loads both cases; it does not run them.
Comparison inputs are remembered locally under the same remember/forget choice.

Enter values for the 15 sectors and select **Run simulation**. Each run starts
independently with one supplied frame; optional neutral recovery is enabled by
default and adds up to four ticks. The page shows the simulated state, model
metrics, cascades, and HOLD explanations. To share without saving a file, select
**Copy results** to copy the report to your device clipboard, or **Share results**
to open your device's sharing menu. If clipboard access is unavailable, select
and copy the report from **View report for manual copy**. **Save results (.txt)**
remains optional. Browser download and sharing support vary; the simulator does
not send anything on its own. Results are not saved automatically and disappear
when the page is refreshed or closed,
inputs are reset, or a new run starts. Changing an input, recovery setting, or
vote requires a new run before saving or sharing, so the report matches the
displayed results.

By default, valid inputs, imaginary votes, and the recovery setting are
remembered in this browser on this device. Reopen the simulator in the same
browser to restore them; select **Run simulation** to generate results again.
This local storage is not uploaded or synced. Uncheck **Remember inputs on this
device** to stop automatic remembering, or select **Forget saved scenario** to
remove the stored inputs. Browser storage may be unavailable in some file
viewers; the page reports storage errors.

On the hosted simulator, choose **Share scenario link** to send the inputs as a
browser link instead of downloading a scenario file. The settings are encoded
in the URL fragment, which is not sent to the server. Opening the link loads
the inputs; select **Run simulation** to produce a result. Scenario files remain
available for offline transfer with **Save scenario (.json)** and **Load a saved
scenario (.json)**. They contain the 15 inputs, imaginary votes, and recovery
setting, not results; a text report cannot be loaded as a scenario. Imported
values are validated before replacing the current inputs.
This browser implementation is checked against the Python model but does not
include the separate team monitor, Q9 grid, record seals, or operator gate. Inputs are hypothetical,
not telemetry; the page cannot control equipment or establish safety.

The page also presents a separate four-stage demonstration: it inspects the
input, compares it with an independent all-neutral simulation, proposes neutral
inputs as an example, and models neutral recovery after a user-entered
imaginary vote count reaches 7 of 11. The ordinary simulation timeline is
independent of this vote count. The vote count does not represent actual voters
or operator approval; the VPN-chip stage is a label, not a connected chip or
VPN. The neutral proposal is not evidence that the original input was wrong.
Neither the demonstration nor HOLD changes program code, connects to a device,
or fixes a real situation.

Explore five independent, hypothetical scenarios built on the existing lattice:
energy and water, emergency planning, IT networks, research and training, and
agriculture and environment. From the repository root, run:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\application_lattice_simulation.py
```

The JSON output shows a simulated input tick and neutral recovery ticks for each
scenario. Use `--scenario it-networks` (or `energy-water`, `emergency-planning`,
`research-training`, `agriculture-environment`) to select one. Add
`--output .\application-report.json` to save a new file without overwriting an
existing one. Use `--value 1.0` to choose a different invented first-tick
sector value (0 to 100000, default 2; 1 is neutral). The same value applies to
each selected scenario. Recovery is simulated until IDLE or at most four neutral
ticks; returning to neutral can itself trigger a HOLD. These examples use
invented, uncalibrated model inputs: the IT
scenario uses the existing transport/comms sector as a proxy, not a network
integration. They do not monitor or control real systems, verify safety, or
replace human judgment. IDLE is not operator approval.

To compare independent simulations side by side in an offline browser page:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\application_lattice_simulation.py --scenario energy-water --compare 0 1 2 --html-output .\comparison.html
```

Open the new HTML file in a browser; on a phone, transfer it using your own
preferred method. The page has no scripts, external resources, or controls.
On narrow screens the comparison results stack with their input labels; wider
tables such as the optional independent team demonstration can scroll sideways.
Each tick lists nonzero, unitless cascade deltas calculated by the model,
rounded to eight significant digits. A
tick with no nonzero cascades does not imply a real system is healthy or
unaffected; these are neither observations nor predictions.
Each tick also displays its simulated inputs, modeled peak and composite,
and rapid-increase flag. Peak and composite are unitless and rounded to eight
significant digits in HTML; JSON retains the model's numeric values. These
are simulated model results, not live measurements or alerts.
The overview counts HOLD ticks over each complete simulated timeline and
displays its final lattice state; a final IDLE does not erase earlier HOLDs.
Each scenario in the JSON output also includes an `overview` with the number
of simulated ticks and HOLD ticks, the first HOLD tick (`null` if none), and
the final simulated state and display label. These are historical simulation
results, not live status or approval.
Omit `--scenario` to compare all five scenarios. Comparison JSON is also printed
to standard output; use `--output` instead of `--html-output` to save JSON.
Both output options refuse to overwrite existing files.

To simulate a custom sequence, use one invented value per tick:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\application_lattice_simulation.py --scenario energy-water --sequence 2 2 1 1 1 --html-output .\sequence.html
```

Each value applies to the selected scenario's sector; other sectors remain
neutral. The sequence runs exactly the supplied ticks, without adding recovery
ticks, so it may end in HOLD. Omit `--scenario` to run the sequence
independently for all five scenarios. Output remains hypothetical and offline.
Use `--output` instead of `--html-output` for a JSON file.

To try hypothetical simultaneous changes to several sectors, run the included
example from the repository root:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\application_lattice_simulation.py --frames-json .\sol-lattice\sol_ai_lattice-2026-12-20\reports\example-multi-sector-frames.json --html-output .\frames-preview.html
```

This example applies electric and gas inputs of 2, then three neutral ticks.
It produces three simulated HOLD ticks followed by IDLE. To try other inputs,
copy the example to a new UTF-8 JSON file and pass that path to `--frames-json`.
Each object is one tick; omitted sectors are assumed neutral (1.0), and no
extra recovery ticks are added. Sector names must match the model; duplicate
keys, unknown sectors, non-finite numbers, booleans, and values outside 0 to
100000 are rejected. The allowed sector names are `electric`, `water`,
`sewer`, `trash`, `gas`, `hospitals`, `police`, `fire`, `military`,
`transport_comms`, `housing`, `plants`, `organics`, `rocks`, and `atmosphere`.
This input is hypothetical, not telemetry; do not use it to assess or control
real systems. `--frames-json` cannot be combined with a selected scenario,
`--value`, `--sequence`, `--compare`, `--compare-frames`, or `--team-timeline`.

To append simulated neutral recovery after a custom frame file, add `--recover`:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\application_lattice_simulation.py --frames-json .\sol-lattice\sol_ai_lattice-2026-12-20\reports\example-neutral-return-frames.json --recover --html-output .\recovery-preview.html
```

Recovery always adds at least one all-neutral tick, even if the supplied
sequence ended in IDLE: the return to neutral can trigger HOLD. It adds at most
four ticks and stops once a generated tick reaches IDLE. JSON records which
ticks were supplied or generated and whether IDLE was reached; the HTML labels
each source. Without `--recover`, the original exact-tick behavior remains.
The option applies to `--frames-json` and `--compare-frames`, not other input
modes. These are hypothetical model results, not live system recovery.

To compare two or more local frame files side by side, use:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\application_lattice_simulation.py --compare-frames .\sol-lattice\sol_ai_lattice-2026-12-20\reports\example-multi-sector-frames.json .\sol-lattice\sol_ai_lattice-2026-12-20\reports\example-neutral-return-frames.json --html-output .\frames-comparison.html
```

For a ready-made result, download
[example-frames-comparison.html](reports/example-frames-comparison.html) and
open the saved file in a browser that supports local HTML. No Python is needed
on the phone. Some file viewers display HTML source instead; use a compatible
browser or transfer the file to another device. This is a fixed example, not
an interactive simulator or a live status page.

The second included example starts with an electric input of 0; its return to
neutral triggers a simulated HOLD. Copy either example to create your own
files using the format above. Each file is validated before any
simulation and runs independently for exactly its supplied ticks; sequences may
have different lengths or finish in HOLD. The report identifies inputs by
file name and order, not full paths. `--output` saves JSON instead of HTML;
both options require a new output file. This is hypothetical, offline, and
not a team-monitor reading. `--compare-frames` cannot be combined with a
selected scenario, other input modes, or `--team-timeline`.

Add `--recover` to the comparison command to append neutral recovery
independently to each sequence. Each input is validated before any simulation;
each run has its own recovery limit and its JSON and HTML identify generated
ticks. Without the option, comparison runs only the supplied ticks.

For each application lattice HOLD, the comparison shows the last simulated
HOLD triggers, current release blockers, and calm ticks remaining. The trigger
can persist after the input becomes neutral while the calm counter advances.
The application display labels HOLD as **Red Team** and IDLE as **Green Team**.
These are labels for the simulated lattice state, not readings from the
separate team monitors. IDLE is not operator approval or proof of health.

To include the separate Green Team and Red Team demonstration on the same page,
install Icarus Verilog as described below and add `--team-timeline` to a
`--compare` command. The team timeline runs its own fixed offline scenario:
its ticks do **not** correspond to or cause the application scenario HOLDs.
Green Team reports checks passed or attention; the simulated Red Team RTL
monitor reports freeze, all-stop, and alert signals. None of these is a live
connection, and an application lattice HOLD is not itself a Red Team freeze.
If the RTL simulator is unavailable or fails, no comparison file is created.

### Green-team simulation

Run `python .\sol-lattice\sol_ai_lattice-2026-12-20\green_team_simulation.py`
from the repository root. Add `--scenario hold`, `--scenario red-alert`, or
`--scenario red-unknown` to exercise simulated attention cases. The green-team
demonstration checks an IPv4 route for each paper network band, the saved plan
against its generator, a lattice tick, and a Q9 advisory sequentially.
Single-scenario red-team alert values are preset inputs, not readings from a
monitor. A passing result means only that these simulation
checks passed: it does not demonstrate concurrent live operation, a connected
AI service, a running network or lattice, security, or operator approval. It
has no control path and does not change network settings.

For a multi-tick demonstration, install Icarus Verilog (`iverilog` and `vvp`)
and make both commands available on `PATH`, then add `--timeline`. The offline
RTL testbench feeds simulated red-team monitor outputs to Green Team alongside
consecutive simulated lattice ticks. It exercises an alert, a refused clear, an
authorized simulated clear, a lattice HOLD and recovery, and a simulated mesh
break. The JSON timeline is not a live monitor or hardware test. Missing tools,
failed RTL assertions, or invalid monitor output stop the timeline with an
error; no preset alert is substituted. Single `--scenario` runs still use
explicit preset alert inputs and do not run the RTL monitor.
The monitor's `alert_code` and `alert_severity` represent an event only when
`alert_valid` is true; frozen and severe-state signals remain relevant between
events.

See the [setup guide](../../docs/SETUP.md) to create a Python environment and
install optional dependencies for tests, CAD, or the Bitcoin prototype.

To see a sample stress event and recovery using simulated inputs, run from
the repository root:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\sol_lattice_demo.py
```

For an interactive example, add `--interactive` and choose a sector and a
simulated value. A value of `1` is neutral; some values will not trigger HOLD.
The demo then returns all sectors to neutral and shows each tick until IDLE.
These are simulated inputs, not real telemetry or hardware control.

The demo also displays the existing proposal gate after each tick. By default
the simulated operator key and approval are absent, so the gate stays locked
even after IDLE. The visual demo can simulate each with checkboxes; the command
line options `--simulate-key` and `--simulate-approval` do the same. Quorum and
signature validity are simulated for this demonstration, not verified. These
inputs are not a real key, VPN connection, authorization, or safety interlock.
Select **Simulate emergency stop** in the visual demo, or pass `--simulate-stop`,
to deny the simulated proposal gate throughout a run. Changes to the checkbox
apply on the next run; it does not stop real hardware.

To save the inputs, simulated records, and status timeline as JSON, specify a
new file with `--output`:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\sol_lattice_demo.py --interactive --output .\simulation-report.json
```

The demo refuses to overwrite an existing file. Without `--output`, it does
not save a report.

To format the checked-in report as a minimized, read-only status summary:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\phone_read_only_status.py
```

The formatter reads only the local JSON file. It labels all frames as
simulation, excludes raw inputs and internal records, reports sample time and
freshness as unknown, and keeps live status unavailable and control disabled.
Frame summaries are generated from the reported simulation state; free-form
source summaries are not copied into the view.
It rejects duplicate keys, non-standard numbers, and JSON nesting beyond
the parser's limit.
It is not a phone client, API, or live telemetry connection. Its tests run in
CI and can be run from the subsystem directory with
`python -m unittest test_phone_read_only_status -v`; they also check a freshly
generated simulation report.

To create a standalone, phone-friendly offline preview from the same report:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\phone_read_only_status.py --html-output .\simulation-preview.html
```

Optionally add `--input .\simulation-report.json` to select another demo report.
The output must be a new file; existing files are not overwritten. Open it in a
browser, or transfer the file to your phone using your own preferred method and
open it there. It is a static, unverified simulation snapshot, not live status,
and does not connect to a phone or provide controls.

For a visual timeline, add `--timeline-svg .\simulation-timeline.svg` and open
the new SVG in a browser. It shows each tick's simulated sector inputs, state,
last HOLD triggers, current release blockers, and calm progress. Input values
are displayed to eight significant digits. The SVG is advisory-only and does
not control hardware. This option also refuses to overwrite an existing file;
it can be used with `--output` or on its own.

After each `tick(frame)`, call `lattice.status_report()` to see the last HOLD
triggers, the latest frame's release blockers, and the number of consecutive
calm ticks still required. `full_report(frame)` includes the same information
under `status`; it starts a new lattice for that report. A `null`/`None` last
frame means no frame has been evaluated since initialization or `reset()`.
Reset restarts the calm count but does not clear an active HOLD.

The report is advisory only. IDLE is not operator approval: a data-quality
fault and other proposal-gate requirements can still block a proposal.

## Honest limits

Paper/simulation only. No real telemetry, physical control, deployed node, or physical Q9 chip.
The SHA-256 seal detects record alteration but is not a keyed signature. Repository metadata
(`.git`) and the active root `.gitignore` remain outside this subsystem.
The latest-record check prevents accidental use of stale model output within an instance;
it is not authentication, durable replay protection, or a substitute for trusted signatures.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 22 tracked files and 7 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [bitcoin/](bitcoin/README.md)
- [images/](images/README.md)
- [lattice/](lattice/README.md)
- [plane-omega-prime/](plane-omega-prime/README.md)
- [q9/](q9/README.md)
- [reports/](reports/README.md)
- [sol-lattice/](sol-lattice/README.md)

## Manifest

- [.gitignore](.gitignore)
- [application_lattice_simulation.py](application_lattice_simulation.py)
- [green_team_simulation.py](green_team_simulation.py)
- [laptop_scenario.html](laptop_scenario.html)
- [MUSE_VIDEO_SCRIPTS_BY_FOLDER.md](MUSE_VIDEO_SCRIPTS_BY_FOLDER.md)
- [phone_read_only_status.py](phone_read_only_status.py)
- [phone_simulator.html](phone_simulator.html)
- [README.md](README.md)
- [red_team_monitor_tb.v](red_team_monitor_tb.v)
- [REPOSITORY_OVERVIEW.md](REPOSITORY_OVERVIEW.md)
- [scenario_sharing.py](scenario_sharing.py)
- [simulation_workbench.py](simulation_workbench.py)
- [sol_ai_lattice.py](sol_ai_lattice.py)
- [sol_lattice_demo.py](sol_lattice_demo.py)
- [sol_lattice_visual.py](sol_lattice_visual.py)
- [test_c_engine_wiring_pages.py](test_c_engine_wiring_pages.py)
- [test_event_horizon_available_sources.py](test_event_horizon_available_sources.py)
- [test_laptop_scenario_profiles.py](test_laptop_scenario_profiles.py)
- [test_phone_read_only_status.py](test_phone_read_only_status.py)
- [test_phone_simulator_profiles.py](test_phone_simulator_profiles.py)
- [test_simulation_boundaries.py](test_simulation_boundaries.py)
- [test_sol_ai_lattice.py](test_sol_ai_lattice.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
