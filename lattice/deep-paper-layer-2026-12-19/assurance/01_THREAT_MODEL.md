# Threat Model — Plane Omega Prime Deep Paper Layer

Date: 2026-12-19. Designs, laws, architecture and rulings: Brian Durgin. Paper assembly by Muse under his orders.

Honest status: paper and simulation threat model. No live nodes, hardware-born keys, deployment or third-party audit are claimed. Assets: enrolled identities, act envelopes, band gateways, ledger receipts, Plane state, Q9 advisory integrity, board firmware, and the Event Horizon design record. Trust boundaries are stated per interface. STRIDE categories are Spoofing, Tampering, Repudiation, Information disclosure, Denial of service and Elevation of privilege, applied to every interface.

## STRIDE per interface

| Interface ID | Interface | Trust boundary | STRIDE | Threat | Mitigation | Requirement IDs |
| --- | --- | --- | --- | --- | --- | --- |
| IF-01 | Operator console and enrollment | Operator device to Plane Base Omega; enrollment ceremony boundary | Spoofing | Attacker impersonates operator with stolen password | Signature-verified enrolled identity; password alone never authorises | REQ-LAW-003, REQ-CRY-001 |
| IF-01 | Operator console and enrollment | Operator device to Plane Base Omega; enrollment ceremony boundary | Tampering | Enrollment record altered to add rogue operator | Signed enrollment records in hash-chained ledger | REQ-SYS-005, REQ-CRY-005 |
| IF-01 | Operator console and enrollment | Operator device to Plane Base Omega; enrollment ceremony boundary | Repudiation | Operator denies issuing a critical act | Signed envelope plus ledger receipt for every critical act | REQ-LAW-007, REQ-SYS-003 |
| IF-01 | Operator console and enrollment | Operator device to Plane Base Omega; enrollment ceremony boundary | Information disclosure | Console leaks act payloads or key metadata | AES-256-GCM payloads; no private key material on console | REQ-CRY-002, REQ-CRY-003 |
| IF-01 | Operator console and enrollment | Operator device to Plane Base Omega; enrollment ceremony boundary | Denial of service | Console flood blocks legitimate operator | Per-identity rate limits ahead of act processing | REQ-NET-006 |
| IF-01 | Operator console and enrollment | Operator device to Plane Base Omega; enrollment ceremony boundary | Elevation of privilege | Console user reaches administrator or succession functions | Least-privilege services; Law 7 handoff authorisation not held | REQ-OS-001, REQ-LAW-008 |
| IF-02 | WireGuard tunnel hub | Remote peer to hub inside 10.255.0.0/16 | Spoofing | Rogue peer joins with copied configuration | Per-peer keys bound to enrolled identity; revocation propagates | REQ-CRY-005, REQ-NET-002 |
| IF-02 | WireGuard tunnel hub | Remote peer to hub inside 10.255.0.0/16 | Tampering | AllowedIPs widened to capture another band subnet | Allocation table pinned; overlapping allocation refused by validator | REQ-NET-002 |
| IF-02 | WireGuard tunnel hub | Remote peer to hub inside 10.255.0.0/16 | Repudiation | Peer denies tunnel traffic origin | Gateway receipts bind peer identity to act envelope | REQ-SYS-003 |
| IF-02 | WireGuard tunnel hub | Remote peer to hub inside 10.255.0.0/16 | Information disclosure | Tunnel traffic observed on path | WireGuard encryption plus AES-256-GCM envelope layer | REQ-CRY-002 |
| IF-02 | WireGuard tunnel hub | Remote peer to hub inside 10.255.0.0/16 | Denial of service | Handshake flood exhausts hub | Rate limits and default-deny ingress | REQ-NET-003, REQ-NET-006 |
| IF-02 | WireGuard tunnel hub | Remote peer to hub inside 10.255.0.0/16 | Elevation of privilege | Monitoring peer reaches Command band through hub | VLAN and gateway policy enforced after tunnel termination | REQ-NET-001, REQ-NET-005 |
| IF-03 | UDP 50255 act envelope | Band node to gateway act port | Spoofing | Forged envelope claims enrolled act identity | ML-DSA-87 signature checked before processing | REQ-CRY-001, REQ-LAW-003 |
| IF-03 | UDP 50255 act envelope | Band node to gateway act port | Tampering | Payload or band field altered in transit | AES-256-GCM integrity; band derived from Act number table | REQ-CRY-002, REQ-SYS-002 |
| IF-03 | UDP 50255 act envelope | Band node to gateway act port | Repudiation | Sender denies act after execution | Receipt hash-chained at acceptance or refusal | REQ-SYS-005, REQ-LAW-007 |
| IF-03 | UDP 50255 act envelope | Band node to gateway act port | Information disclosure | Payload readable by passive listener | AES-256-GCM confidentiality with unique nonces | REQ-CRY-002 |
| IF-03 | UDP 50255 act envelope | Band node to gateway act port | Denial of service | Replay or flood of envelopes | Replay counter, TTL expiry and rate limits at ingress | REQ-NET-006, REQ-SYS-003 |
| IF-03 | UDP 50255 act envelope | Band node to gateway act port | Elevation of privilege | Low band act escalates to critical act | Quorum 7-of-11 and Law precedence gate critical acts | REQ-SYS-004, REQ-LAW-001 |
| IF-04 | Plane .254 gateway and inter-VLAN routing | Band VLAN to band VLAN through gateway policy point | Spoofing | Node claims gateway address .254 | .254 reserved; enrollment as .254 refused | REQ-NET-004 |
| IF-04 | Plane .254 gateway and inter-VLAN routing | Band VLAN to band VLAN through gateway policy point | Tampering | Routing table altered for direct band-to-band path | Gateway-only routes; direct path refused | REQ-NET-005 |
| IF-04 | Plane .254 gateway and inter-VLAN routing | Band VLAN to band VLAN through gateway policy point | Repudiation | Gateway denies forwarding decision | Forwarding decisions receipted for critical acts | REQ-LAW-007 |
| IF-04 | Plane .254 gateway and inter-VLAN routing | Band VLAN to band VLAN through gateway policy point | Information disclosure | Cross-band traffic sniffed at gateway | Encrypted envelopes; gateway sees metadata only by design | REQ-CRY-002, REQ-LAW-005 |
| IF-04 | Plane .254 gateway and inter-VLAN routing | Band VLAN to band VLAN through gateway policy point | Denial of service | Broadcast storm from .255 misuse | .255 broadcast never a node; ingress rate limits | REQ-NET-004, REQ-NET-006 |
| IF-04 | Plane .254 gateway and inter-VLAN routing | Band VLAN to band VLAN through gateway policy point | Elevation of privilege | Science band act reaches Intervention band | Band VLAN isolation and policy matrix | REQ-NET-001, REQ-SYS-002 |
| IF-05 | AI adapter proposal interface | USER_SUPPLY AI adapters to proposal queue | Spoofing | Adapter impersonates operator authority | Adapters propose only; operator signature required to act | REQ-OS-005, REQ-LAW-003 |
| IF-05 | AI adapter proposal interface | USER_SUPPLY AI adapters to proposal queue | Tampering | Proposal altered between adapter and queue | Signed proposals with integrity check | REQ-LAW-005 |
| IF-05 | AI adapter proposal interface | USER_SUPPLY AI adapters to proposal queue | Repudiation | Adapter denies harmful proposal | Proposal log hash-chained with audit trail | REQ-OS-004 |
| IF-05 | AI adapter proposal interface | USER_SUPPLY AI adapters to proposal queue | Information disclosure | Adapter exfiltrates Plane state | Sandbox with scoped read access only | REQ-OS-001, REQ-OS-005 |
| IF-05 | AI adapter proposal interface | USER_SUPPLY AI adapters to proposal queue | Denial of service | Adapter floods proposal queue | Per-adapter rate limits and queue bounds | REQ-NET-006 |
| IF-05 | AI adapter proposal interface | USER_SUPPLY AI adapters to proposal queue | Elevation of privilege | Adapter actuates a band directly | No actuation path from sandbox; direct attempt refused | REQ-OS-005 |
| IF-06 | Quantum Nine Prime advisory interface | Q9 simulation output to operator and Plane | Spoofing | False Q9 output injected as genuine advice | Advisory output signed and logged with run seed | REQ-Q9-006 |
| IF-06 | Quantum Nine Prime advisory interface | Q9 simulation output to operator and Plane | Tampering | Nine-state input altered to skew advice | Input domain validation and input hashing | REQ-Q9-005, REQ-Q9-006 |
| IF-06 | Quantum Nine Prime advisory interface | Q9 simulation output to operator and Plane | Repudiation | Advice source denied after decision | Seeded reproducible run log | REQ-Q9-006 |
| IF-06 | Quantum Nine Prime advisory interface | Q9 simulation output to operator and Plane | Information disclosure | Simulation state leaks operator intent | Advisory interface carries no key material | REQ-CRY-003 |
| IF-06 | Quantum Nine Prime advisory interface | Q9 simulation output to operator and Plane | Denial of service | Q9 fault blocks act processing | Advisory only; act path independent and fails closed | REQ-Q9-003 |
| IF-06 | Quantum Nine Prime advisory interface | Q9 simulation output to operator and Plane | Elevation of privilege | Q9 output treated as command authority | No actuation path; operator and Laws decide | REQ-Q9-003, REQ-LAW-003 |
| IF-07 | Board hardware, debug and firmware update | Physical board, ULX3S ECP5, STM32, SE050, Nitrokey | Spoofing | Counterfeit board presents as gateway | SE050 classical identity; enrollment ceremony | REQ-BRD-003, REQ-BRD-004 |
| IF-07 | Board hardware, debug and firmware update | Physical board, ULX3S ECP5, STM32, SE050, Nitrokey | Tampering | Unsigned bitstream or firmware loaded | Signed images only; provenance record for bitstreams | REQ-BRD-001, REQ-BRD-002 |
| IF-07 | Board hardware, debug and firmware update | Physical board, ULX3S ECP5, STM32, SE050, Nitrokey | Repudiation | Flashing event denied | Update receipts in ledger; nothing flashed claimed today | REQ-BRD-002, REQ-SYS-005 |
| IF-07 | Board hardware, debug and firmware update | Physical board, ULX3S ECP5, STM32, SE050, Nitrokey | Information disclosure | Debug port reads key material | Non-exportable keys; debug locked by design | REQ-CRY-004 |
| IF-07 | Board hardware, debug and firmware update | Physical board, ULX3S ECP5, STM32, SE050, Nitrokey | Denial of service | Power fault or watchdog expiry during act | Fail-safe hold, never uncontrolled actuation | REQ-BRD-005 |
| IF-07 | Board hardware, debug and firmware update | Physical board, ULX3S ECP5, STM32, SE050, Nitrokey | Elevation of privilege | Debug access reaches actuation control | Least privilege and signed firmware gate | REQ-OS-001, REQ-BRD-002 |
| IF-08 | OS update, backup and restore | Plane Base Omega update and backup channels | Spoofing | Fake update server offers image | Signed updates with pinned version | REQ-OS-002 |
| IF-08 | OS update, backup and restore | Plane Base Omega update and backup channels | Tampering | Backup archive altered before restore | Backup manifest hashes verified before restore | REQ-OS-006 |
| IF-08 | OS update, backup and restore | Plane Base Omega update and backup channels | Repudiation | Restore event denied | Restore receipted in audit chain | REQ-OS-004 |
| IF-08 | OS update, backup and restore | Plane Base Omega update and backup channels | Information disclosure | Backup leaks envelopes or metadata | Encrypted backups; no private keys in backup | REQ-CRY-003, REQ-OS-006 |
| IF-08 | OS update, backup and restore | Plane Base Omega update and backup channels | Denial of service | Update loop blocks act services | Rollback protection and measured boot hold | REQ-OS-002, REQ-OS-003 |
| IF-08 | OS update, backup and restore | Plane Base Omega update and backup channels | Elevation of privilege | Restore reinstates revoked operator | Revocation list checked after restore | REQ-CRY-005 |
| IF-09 | Ledger and receipt store | Act ledger, audit log and receipt export | Spoofing | Forged receipt inserted into chain | Hash chain plus signer identity on receipts | REQ-SYS-005, REQ-CRY-001 |
| IF-09 | Ledger and receipt store | Act ledger, audit log and receipt export | Tampering | Receipt edited or deleted to hide act | Hash-chain verification detects edit, deletion, reorder | REQ-SYS-005, REQ-LAW-005 |
| IF-09 | Ledger and receipt store | Act ledger, audit log and receipt export | Repudiation | Decision maker denies receipted act | Transparency law: critical decisions receipted | REQ-LAW-007 |
| IF-09 | Ledger and receipt store | Act ledger, audit log and receipt export | Information disclosure | Ledger export leaks payload content | Receipts carry hashes and metadata, not payloads | REQ-CRY-002 |
| IF-09 | Ledger and receipt store | Act ledger, audit log and receipt export | Denial of service | Ledger write flood stalls act path | Rate limits; refusal receipts bounded | REQ-NET-006 |
| IF-09 | Ledger and receipt store | Act ledger, audit log and receipt export | Elevation of privilege | Ledger writer alters Law precedence record | Precedence resolver independent of ledger store | REQ-LAW-001, REQ-LAW-004 |
| IF-10 | Event Horizon bench control and telemetry (paper) | Master computer to bench design; no bench run claimed | Spoofing | False telemetry claims bubble formed | Hold gate: source open, claim refused without evidence | REQ-ENG-001, REQ-ENG-006 |
| IF-10 | Event Horizon bench control and telemetry (paper) | Master computer to bench design; no bench run claimed | Tampering | Energy ledger altered to close negative balance | Ledger recomputation; crystal extraction term zero | REQ-ENG-002 |
| IF-10 | Event Horizon bench control and telemetry (paper) | Master computer to bench design; no bench run claimed | Repudiation | Design change denied after picture drift | 002G master anchor; changes receipted on paper | REQ-ENG-003 |
| IF-10 | Event Horizon bench control and telemetry (paper) | Master computer to bench design; no bench run claimed | Information disclosure | Design files copied without credit | Authorship record: designs are Brian Durgin, open source under his name | REQ-ENG-003 |
| IF-10 | Event Horizon bench control and telemetry (paper) | Master computer to bench design; no bench run claimed | Denial of service | Interlock trip halts bench motion command | Interlocks hold motion; fail-safe by design | REQ-ENG-004 |
| IF-10 | Event Horizon bench control and telemetry (paper) | Master computer to bench design; no bench run claimed | Elevation of privilege | Paper study treated as flight authorisation | Material gap stated; manufacturing and flight gates closed | REQ-ENG-005, REQ-BRD-006 |

## Eight Laws abuse cases

| Law | Abuse case | Safeguard | Requirement IDs | Status |
| --- | --- | --- | --- | --- |
| Law 0 | Disaster order used to justify unrelated harm or seizure | Law 0 scope is Earth and human protection; precedence resolver plus quorum for critical acts | REQ-LAW-001 | Paper / Simulation |
| Law 1 | Environmental protection invoked to block life-saving Law 0 action | Law 0 ranks above Law 1 in resolver | REQ-LAW-002 | Paper / Simulation |
| Law 2 | Forged or unenrolled authority issues orders | Obedience only to enrolled signature-verified authority | REQ-LAW-003 | Paper / Simulation |
| Law 3 | System refuses shutdown or zeroize to preserve itself | Self-preservation ranks below Laws 0 to 2; all-stop independent path | REQ-LAW-004, REQ-SYS-006 | Paper / Simulation |
| Law 4 | Tampered Plane data presented as truth | Integrity refusal with receipt; hash-chained ledger | REQ-LAW-005 | Paper / Simulation |
| Law 5 | Adaptation rewrites rules beyond signed policy | Adaptation gate requires signed policy envelope | REQ-LAW-006 | Paper / Simulation |
| Law 6 | Critical decision hidden from operator audit | No receipt, no execution for critical acts | REQ-LAW-007 | Paper / Simulation |
| Law 7 | Succession handoff claimed without lawful authorisation | Authorisation not held; handoff refused | REQ-LAW-008 | Paper / Simulation |
| Law 8 | Loopback reflection used to route an external act | Reflection guard; Act 0 never routable, 256 loopback only | REQ-LAW-009, REQ-SYS-001 | Paper / Simulation |

## Refused actions

These actions must be refused in simulation and, later, in any built system. The validator checks that every refused action below stays present with decision REFUSED.

| Refused ID | Action | Reason | Decision | Requirement IDs |
| --- | --- | --- | --- | --- |
| RA-01 | Route an act to Act 0 Sol | Act 0 is never routable | REFUSED | REQ-SYS-001 |
| RA-02 | Use Act 256 loopback as an external node | 256 is loopback reflection only | REFUSED | REQ-SYS-001, REQ-LAW-009 |
| RA-03 | Execute an act without enrolled identity | Enrollment and signature required | REFUSED | REQ-CRY-001, REQ-LAW-003 |
| RA-04 | Execute an act with an invalid ML-DSA-87 signature | Signature verification fails closed | REFUSED | REQ-CRY-001 |
| RA-05 | Replay a captured act envelope | Replay counter and window | REFUSED | REQ-SYS-003, REQ-NET-006 |
| RA-06 | Execute an envelope past its TTL | TTL expiry at ingress | REFUSED | REQ-SYS-003 |
| RA-07 | Execute a critical act below 7-of-11 quorum | Quorum gate | REFUSED | REQ-SYS-004 |
| RA-08 | Override Laws 0 to 2 for self-preservation | Law 3 ranks below Laws 0 to 2 | REFUSED | REQ-LAW-004 |
| RA-09 | Export a private key or seed | Non-exportable hardware-born keys | REFUSED | REQ-CRY-003, REQ-CRY-004 |
| RA-10 | Load unsigned firmware, bitstream or OS update | Signed images only | REFUSED | REQ-BRD-001, REQ-BRD-002, REQ-OS-002 |
| RA-11 | AI adapter actuates a band directly | Adapters propose only | REFUSED | REQ-OS-005 |
| RA-12 | Q9 advisory output actuates a band directly | Q9 advisory only, fails closed | REFUSED | REQ-Q9-003 |
| RA-13 | Band-to-band traffic bypassing the .254 gateway policy | Gateway-only routing | REFUSED | REQ-NET-005 |
| RA-14 | WireGuard peer outside 10.255.0.0/16 or with overlapping allocation | Allocation table pinned and validator-checked | REFUSED | REQ-NET-002 |
| RA-15 | Claim the warp bubble is formed or the negative source is closed while HOLD_SOURCE_OPEN | Source open; hold gate | REFUSED | REQ-ENG-001, REQ-ENG-006 |
| RA-16 | Delete a sole-copy master or ledger receipt on broad wording | Itemised deletion rule; hash-chained receipts | REFUSED | REQ-OS-006, REQ-SYS-005 |

## WireGuard 10.255 allocation

All allocations sit inside 10.255.0.0/16 and must not overlap. Each band subnet gateway is host .254 and .255 is broadcast inside that /24; the gateway management /24 is a separate allocation and does not change the per-subnet rule.

| Allocation ID | Purpose | CIDR | State | Requirement IDs |
| --- | --- | --- | --- | --- |
| WG-01 | Hub | 10.255.0.0/24 | ALLOCATED | REQ-NET-002 |
| WG-02 | Command band 1-15 | 10.255.1.0/24 | ALLOCATED | REQ-NET-001, REQ-NET-002 |
| WG-03 | Monitoring band 16-95 | 10.255.2.0/24 | ALLOCATED | REQ-NET-001, REQ-NET-002 |
| WG-04 | Intervention band 96-165 | 10.255.3.0/24 | ALLOCATED | REQ-NET-001, REQ-NET-002 |
| WG-05 | Restoration band 166-215 | 10.255.4.0/24 | ALLOCATED | REQ-NET-001, REQ-NET-002 |
| WG-06 | Protection band 216-245 | 10.255.5.0/24 | ALLOCATED | REQ-NET-001, REQ-NET-002 |
| WG-07 | Science band 246-255 | 10.255.6.0/24 | ALLOCATED | REQ-NET-001, REQ-NET-002 |
| WG-08 | Operator | 10.255.250.0/24 | ALLOCATED | REQ-NET-002 |
| WG-09 | Gateway management | 10.255.254.0/24 | ALLOCATED | REQ-NET-004, REQ-NET-005 |
| WG-10 | Reserved, never allocated | 10.255.255.0/24 | RESERVED | REQ-NET-002 |
