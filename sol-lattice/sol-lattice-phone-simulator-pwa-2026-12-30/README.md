# Sol Lattice AI Omega Prime: Phone Simulator Update, Installable PWA and Automated Test Suite (2026-12-30)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Added on briand79/Brian-Durgin under `sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/`.

## The simulator in plain words (updated 2027-01-01)

**Live page: https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html**

Open that link in any browser and the simulator runs. To keep it on a phone, use the
page's Install App button (or the browser's Add to Home Screen) and it works offline
like an app. To keep a local copy instead, download `phone_simulator_omega_prime.html`
from this folder and open the file in a browser: the whole simulator is that one file,
it needs no server and no network, and it controls nothing real. It is a training and
information simulator for the SOL Lattice design.

Opening the Phone simulator does not run drills or open a print dialog. Actions
run only when their buttons are selected; use the explicit report or audit print
buttons to print. If an installed copy still opens printing on launch, close and
reopen it after the online update has downloaded.

The embedded C engine uses WebAssembly. The page policy allows WebAssembly
compilation without enabling JavaScript eval. Installed copies need an online
update and reload to receive the new offline cache.

What is in it:

- The base simulator: an act/IP node mapper (acts 1 to 255; act 0 is Sol and is never
  assigned), an envelope builder and inspector, the Eight Laws gate, the 7-of-11
  quorum, the operator token check and the UART timing check.
- Facility profiles: 3 facilities (Power Plant, Water Treatment Plant, Wastewater
  Plant) and 17 departments, each with an equipment node map placed in the correct
  act bands, monitored parameters, 54 drill scenarios in total, a plain explanation
  of what the department does, and a note on what that department wants from its
  simulator.
- Both-required admission: a datagram is admitted only when its AEAD encryption
  checks out AND its ML-DSA-87 signature verdict is valid. The signature verdict is a
  modeled simulation step, labeled as such in the page; there is no real ML-DSA
  cryptography in the page. This follows Brian's ruling of 2026-12-31 (merged as
  PR #147 for the board top level): both are required, neither alone admits a
  datagram. A plaintext datagram is refused with that ruling quoted.
- An event ledger that records admissions, refusals, drill steps, quorum outcomes and
  all-stop events, with an incident replay panel (step back, step forward, play), an
  alarm list grouped by the six bands, and a printable shift/incident report.
- Four drills: cascade drills (a fault and its knock-on effects against a visible
  clock), a quorum drill (one seat preset compromised and excluded, one refusing;
  the action proceeds only at 7 or more valid approvals across 3 or more blocs), an
  all-stop wave across the node map (the panel cites the paper bench figures of
  record, all-stop 29.5 ms and zeroize 524.82 ms, labeled as paper figures; the
  animation timing is illustrative, not a measurement), and a red-team drill
  (replayed packet, forged signature, rogue unenrolled node; each refused with its
  reason shown and ledgered).
- Trend view (a monitored parameter drawn over time with its limit line; drills push
  it across), shift handover (the outgoing operator signs the state with a modeled
  signature step; the incoming operator verifies it against the ledger and a mismatch
  refuses the handover), two linked sites exchanging datagrams with a link-drop
  control, trainee scoring after a drill, a build-your-own profile mode (place your
  own equipment on acts; the band is checked and Sol 0 is refused), an auditor's
  walk-through of the Eight Laws with a printable summary sheet, a work-order layer
  (a failed item gets a work order with isolation steps and an envelope sign-off),
  and a refusal explainer that says in plain words which law or rule stopped each
  refusal.
- The 15 sectors, in Brian's order: Water, Sewer, Trash, Gas, Hospital, Police, Fire,
  Military, Transport, Comms, Housing, Plants, Organics, Rocks, Atmosphere. Each
  sector has its real subsystems (61 in total), monitored parameters, drill scenarios
  from that service's real fault list, and a node map in the correct bands. Water
  treatment folds into the Water sector and wastewater into the Sewer sector; the
  power plant stays under the facility profiles. Cross-sector cascades run across
  sectors (for example a gas fault putting a hospital on backup power and surging
  comms) and are ledgered at every sector they touch.
- Every parameter is a typed-number input: type a value and the gauge takes it, the
  value is checked against the parameter's normal range, and crossing a limit raises
  that band's alarm and writes to the ledger. Every parameter also carries its
  meaning in plain words, its unit, its normal range, and what happens past its
  limits.
- A plain-language guide inside the page: what the lattice is, the Eight Laws one by
  one, how an act address works (the bands, Sol 0, the loop closing back to Sol),
  what the envelope and the both-required rule mean, and how to read the gauges.
- Weather: storm and heatwave events driven from the Atmosphere sector roll across
  sectors at once (heavy rain surcharges the sewers, spikes raw-water turbidity,
  closes roads, and more), each effect parameterized, alarmed in its band, and
  ledgered at every sector touched.
- People count: when a sector or subsystem fails or degrades, the simulator shows how
  many people it touches (houses without water, patients affected, homes without gas
  heating, people under a boil-water notice). The served-population numbers are
  operator-entered values like every other parameter, and the impacts appear on the
  panels and in the printable report.
- Supplies: consumable stores (fuel, chlorine, treatment chemicals, spare parts,
  medical supplies and more) with levels the operator can set; drills consume them.
  Resupply arrives as a Transport-sector movement through the lattice (ordered, in
  transit, delivered, all ledgered). Running out has stated consequences: chlorine
  out means disinfection cannot be dosed, the disinfection barrier fails, and a
  protection-band alarm stands.
- Named Command nodes 1 to 15. Nodes 1 to 11 are the Global Quorum seats: Ecology 1,
  Ecology 2, Ecology 3, Engineering 1, Engineering 2, Indigenous Steward 1,
  Indigenous Steward 2, Agriculture 1, Agriculture 2, Ethics, At-Large. Nodes 12 to
  15 are Command posts without a quorum vote: 12 All-Stop Authority, 13 Ledger
  Anchor, 14 Cage Watch, 15 Succession Watch. Every vote record carries its seat
  name. Note: the quorum gate's voting blocs stay the filed 3/3/3/2 grouping by seat
  number; the role names above are the human-oversight names for the same seats, and
  the display groups the seats by role without changing any pass/fail behavior.

## C engine in the page (added 2027-01-01)

The page embeds the Plane Base Omega C core compiled to WebAssembly
(`sol_c_engine.js`, package `sol-lattice/galactus255-c-engine-wasm-2027-01-01`,
embedded verbatim - a test proves the embedded copy is byte-identical to
the package file). A C engine panel at the end of the page shows
"C engine: live" only when the module loads, and routes four verdict
classes through the real C code: the Eight Laws gate, addressability and
band lookup, the 7-of-11 quorum count, and envelope admission under the
both-required rule (AEAD and ML-DSA-87 verdicts are modeled inputs,
labeled simulation; no keys are in the page) with ledger hash-chain
verification. If the module cannot load, the panel says so plainly and
the C verdicts stay disabled - no page-side verdict is ever presented as
a C verdict. Tests: `test_c_engine_wiring.py`.

## Contents

- `phone_simulator_omega_prime.html`: self-contained offline phone simulator branded Sol Lattice AI Omega Prime. Keeps the existing offline sector simulation (same model, verified for parity against the existing page) and adds the six-band IPv4 node mapper (nodes 1..255, Sol 0 refused, Node 255 Science at 10.246.0.255), 17-byte binary G255 envelope builder and inspector in plaintext and ChaCha20-Poly1305 modes, All-Stop on flag bit 2 (0x04), the Eight Laws gate with final latched Law 0 and Law 1 denials, the 7-of-11 quorum with 3/3/3/2 blocs (seats are nodes 1..11; command nodes 12..15 hold no seat), and Galactus-255 Hardened v2 operator token result 6 hot-pull abort and UART 32 bit-period timeout recovery status. No external scripts, styles, fonts or CDNs.
- `manifest.webmanifest`, `sw.js`, `icons/icon-192.png`, `icons/icon-512.png`, `icons/apple-touch-icon.png`: installable PWA for Android and iPhone home screens. The page carries the manifest link, theme-color, apple-mobile-web-app meta tags and apple-touch-icon, registers `sw.js`, and has an Install App button wired to `beforeinstallprompt` plus an iOS Add to Home Screen hint.
- `test_phone_simulator.py`: pytest suite that checks the existing phone and laptop simulator pages on main and the new page, runs the page JavaScript in node, and compares mappings and envelopes with `sol_lattice_udp_gateway.py` and `sol_lattice_wire_codec.py`.
- `test_facility_profiles.py`: pytest suite for everything in the plain-words section above: facility and department profiles, the both-required truth table, the ledger and replay, alarms by band, the four drills, the second set of features (trend, handover, linked sites, scoring, build-your-own, auditor, work orders, refusal explainer), the 15 sectors and their subsystems, the typed-number parameter rule, weather, people count, supplies, and the named Command nodes and quorum seats.
- `.github/workflows/phone-simulator-tests.yml`: GitHub Actions workflow that runs the suite on push to main, pull requests and manual dispatch.
- `pytest_phone_sim.log`, `phone_sim_summary_2026-12-30.json`, `SHA256SUMS.txt`: live verification output.

## GitHub Pages deployment

`.github/workflows/deploy-phone-simulator.yml` still copies `sol-lattice/sol_ai_lattice-2026-12-20/phone_simulator.html` to `index.html` and `laptop_scenario.html` to `laptop-scenario.html`. It also copies `phone_simulator_omega_prime.html`, `manifest.webmanifest`, `sw.js` and the PWA icons into the Pages artifact, and it triggers on changes to `sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/**`. Service workers require HTTPS, which GitHub Pages provides.

## Status

Simulation and advisory only. GitHub Pages publishes the installable files after this change is merged to `main`. Nothing in this package claims a phone install has already happened.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 10 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [icons/](icons/README.md)

## Manifest

- [manifest.webmanifest](manifest.webmanifest)
- [phone_sim_summary_2026-12-30.json](phone_sim_summary_2026-12-30.json)
- [phone_simulator_omega_prime.html](phone_simulator_omega_prime.html)
- [pytest_phone_sim.log](pytest_phone_sim.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [sw.js](sw.js)
- [test_c_engine_wiring.py](test_c_engine_wiring.py)
- [test_facility_profiles.py](test_facility_profiles.py)
- [test_phone_simulator.py](test_phone_simulator.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
