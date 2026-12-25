# Ground-Site Failure Evidence Matrix

**Status: unpopulated planning worksheet.** No site-specific evidence was
available when this matrix was prepared. Every scenario below is a question
for an authorized site owner, not a claim that the site has a particular
component, dependency, control, or failure mode.

This worksheet supports the `failure_response` domain in
`site_inventory.template.json`. That domain remains `unknown` until
site-specific evidence is reviewed. This document does not authorize
network access, device inspection, outage simulation, or configuration
changes.

## Evidence questions

| Scenario to assess | Questions for the site owner | Evidence to reference | Current status |
| --- | --- | --- | --- |
| Upstream or backhaul unavailable | Which approved local functions, if any, are expected to remain available? How is loss of upstream service shown to an operator? | Owner-approved dependency diagram, service documentation, or a dated test/incident record. | Not assessed |
| Gateway or policy service unavailable | What user-visible state is expected when the approved gateway or policy service cannot be reached? Is any fallback explicitly authorized? | Reviewed architecture and owner-approved outage or recovery procedure. | Not assessed |
| Wired or Wi-Fi access interrupted | How are affected users informed? Which support owner handles restoration? | Approved access-network overview and a dated service or test record. | Not assessed |
| Name, time, identity, or monitoring dependency unavailable | Which status information becomes stale or unavailable? How is unavailable distinguished from healthy? | Dependency documentation and records showing freshness, error, and recovery handling. | Not assessed |
| Site or backup power unavailable | Who owns the power continuity process, and what approved records demonstrate it was reviewed or tested? | Facilities-owned power documentation or an approved test record; do not infer capacity. | Not assessed |
| Lattice endpoint unavailable or reporting stale status | How is an unreachable endpoint distinguished from a healthy one? What approved process governs recovery? | Read-only status contract, support ownership, and dated test or incident evidence. | Not assessed |
| Physical access or service-provider event | Which site owner is responsible for coordinating response, and where is the approved procedure maintained? | Reference to the owner's controlled procedure; omit access details from this repository. | Not assessed |

## Evidence handling

For each supplied source, record only a non-sensitive reference, source
type, responsible owner role, date if known, and the specific question it
supports. Keep diagrams with addresses, credentials, personal details,
private keys, device identifiers, or physical access details in the
owner-approved system of record, not in this repository.

Label evidence accurately: a design document is not a test; a simulation
is not a site observation; and an observation is not proof of recovery.
Do not mark a scenario verified without a dated, relevant, authorized
record. Do not conduct active checks or simulate failures as part of this
worksheet. Any later test requires separate site-owner approval and an
approved test plan.

## Review order

1. Establish the approved site scope and evidence owner.
2. Cross-reference the owner's dependency diagram and recovery procedures.
3. Check that status reporting distinguishes healthy, stale, and
   unavailable states.
4. Review existing, authorized test records before proposing new tests.
5. Record unresolved questions as unknown; do not infer deployment
   readiness from a complete worksheet.

Until site-specific sources are reviewed, all scenarios remain **not
assessed**, the inventory's `failure_response` remains `unknown`, and no
ground-site resilience capability is claimed.
