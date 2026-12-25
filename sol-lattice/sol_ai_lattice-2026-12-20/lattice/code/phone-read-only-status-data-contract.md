# Phone Read-Only Status Data Contract

**Status: proposed contract with a local simulation-only formatter.** No
phone client, live status API, or live Lattice telemetry is established.
The local formatter does not provide phone connectivity or a live status
service.

## Evidence found in the repository

The checked-in
`sol-lattice/sol_ai_lattice-2026-12-20/reports/simulation-report.json` is marked
`simulation_only: true`. It contains four scenario frames: three `HOLD`
and one `IDLE`; every frame's status is marked `advisory_only: true`.
The report has no observation or generation timestamp. Its states are
simulation results, not network or hardware health.

The networking `plan.json` describes six paper-modeled bands, fourteen
route entries, and 516 planned DNS records. Its audit status says
"paper simulation, no live network changed." Both default-route entries
deny internet egress. These are configuration-plan facts, not live
measurements.

Consequently, a phone view built from the current files could show
clearly labeled simulation and paper-plan summaries only. It cannot
honestly show that a real Lattice node, gateway, carrier connection, or
board is online or healthy.

## Report lineage

The documented producer is `sol_lattice_demo.py` with its `--output`
option. The demo builds a scenario from simulated inputs, sets
`simulation_only` to true, and writes the timeline JSON to a new file
without overwriting an existing file. The project README describes this
as a simulation demo, not real telemetry.

`test_sol_ai_lattice.py` exercises report export, checks that the
simulation label and timeline survive serialization, and verifies that
an existing output file is not overwritten. These tests establish
simulator export behavior; they do not establish an API or a live source.

Git history shows that the currently checked-in
`reports/simulation-report.json` was added on December 22, 2026. Its exact
generation command and run time are not recorded in the report or in
that commit. Treat it as a static simulation example with unknown
freshness, not as the latest run or current system status.

## Proposed fields

| Field | Meaning and source | Current availability | Display rule |
| --- | --- | --- | --- |
| `evidence_mode` | Provenance class of the item: simulation, paper plan, lab observation, or deployed observation. Set by the trusted producer, not inferred by the phone. | Current sources identify simulation and paper plan only. | Always visible beside the status. Never promote paper/simulation data to lab or deployed. |
| `service_state` | A state emitted by the named source, such as the simulation's `HOLD` or `IDLE`. | Available for the four scenario frames only. | Label as a simulation state. Do not equate it with network connectivity or device health. |
| `summary` | Short human-readable description of the reported state. | Generated locally from the simulation state. | Label it as unverified simulation; do not copy free-form source text or turn it into an instruction or control action. |
| `data_quality` | Whether the source reports valid, faulty, or unknown input quality, with a reason when available. | Partial simulation-only fields exist. | Missing or malformed quality information is `unknown`, never assumed valid. |
| `sample_observed_at` | Time the underlying source actually observed the displayed sample. | Missing from current simulation report and paper network plan. | If absent, display observation time as unknown and freshness as unknown. Do not substitute file modification time. |
| `freshness` | Whether a timestamped sample meets an explicitly approved freshness policy. | Cannot be calculated from current source files. | Do not choose an arbitrary timeout. Until a policy and trustworthy sample time exist, report unknown. |
| `source_name` and `source_revision` | Which report, service, and version produced the item. | Filenames and some report metadata exist; no live service identity exists. | Show enough provenance to distinguish the simulation report from a live source. |
| `network_connection` | The phone client's connection to its approved gateway, independent of Lattice service state. | No phone client or gateway exists in the reviewed plan. | Until implemented, report unavailable/not implemented rather than connected or disconnected. |
| `control_available` | Whether the phone can issue commands. | No approved phone control path exists. | Must remain false for this read-only contract. |

These are proposed conceptual field names, not an implemented schema or
API. A later implementation must version the schema and reject unknown
or malformed values safely.

## Local formatter behavior

`phone_read_only_status.py` reads a local `sol_lattice_demo` JSON report
and emits only a minimized simulation summary. It does not copy free-form
source summaries; each description is generated from the reported state.
It reports source
verification as not performed, source revision and observation time as
unknown, freshness as unknown, network connection as not implemented, live
status as unavailable, and control as disabled. It does not read a network,
phone, device, or hardware source, and it does not verify the report's
authenticity. Malformed JSON, duplicate keys, and non-standard numeric values
are rejected without producing a status view. Its output is not evidence that
a phone path or gateway exists.

The optional `--html-output` export renders the minimized view as a standalone
offline snapshot, with no scripts, external resources, or controls. It labels
the simulation as unverified, identifies unknown freshness, and does not
establish a phone connection. It creates a new file and refuses to overwrite an
existing one.

## Status distinctions

- **Simulation:** a scenario or simulator result. Its `HOLD` or `IDLE`
  state describes that simulation only.
- **Paper plan:** design intent or generated configuration that has not
  been observed running.
- **Unknown:** the source, timestamp, or measurement needed to determine
  state is absent.
- **Stale:** a previously observed sample exceeds an approved freshness
  policy. No such policy is currently defined.
- **Unavailable:** an identified source explicitly reports itself
  unavailable.
- **Connection failed:** the phone could not reach its gateway. This
  does not prove that the underlying Lattice service is offline.
- **Error:** the response was invalid, unauthorized, or could not be
  interpreted. Never present an error as a successful status.

`HOLD` and `IDLE` are application simulation states, not connection
states. A missing response must never appear as `IDLE`, and a reachable
gateway must never imply that the underlying system is healthy.

## Data excluded from the initial phone view

Do not transmit or display raw scenario inputs, internal instance
identifiers, integrity seals, detailed internal grids, or unrelated
sector values unless a future use case demonstrates need and receives
separate privacy and safety review. Never include credentials, private
keys, recovery material, phone identifiers, location, contacts, call
history, or message contents. The client must not offer command or
actuation controls.

## Acceptance checks for a future implementation

Before any phone client is built, tests must demonstrate that:

1. Simulation and paper-plan responses always display their evidence
   class and cannot appear as live/deployed health.
2. The current untimestamped report produces unknown observation time
   and unknown freshness; file timestamps are not substituted.
3. `HOLD` and `IDLE` remain source states and cannot be mistaken for
   network connection state.
4. Missing, stale, malformed, unauthorized, and unavailable responses
   are distinct and never produce success-shaped fallback data.
5. The client exposes no control path, and loss of connectivity changes
   no system state.
6. Only the reviewed minimum fields cross the boundary; excluded data
   and credentials do not.
7. Any future lab or deployment result names its source and evidence
   level and is independently checked before being labeled live.

Until a timestamped authoritative source, an approved freshness policy,
and an independently reviewed read-only gateway exist, the only honest
phone status is a prominently labeled simulation/paper summary or
"live status unavailable."
