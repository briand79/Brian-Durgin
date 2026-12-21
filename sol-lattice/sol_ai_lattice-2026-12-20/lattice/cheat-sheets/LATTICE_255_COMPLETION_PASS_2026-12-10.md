# THE 255 LATTICE — COMPLETION PASS

Brian Joseph Durgin · Open source — MIT licence · © Brian Durgin 2026

2026-12-10. Brian's orders: "Do everything that you can for the 255
lattice, on analysing everything that needs to be done" and "If there's
gaps that need to be rewritten, go ahead and rewrite them to figure out
the rest of my paperwork."

Everything that can be done in software and on paper has been done.
Originals are untouched throughout; revised editions sit beside them
and await Brian's ruling to become the record. Honest status: paper
and software are not built or deployed hardware. Tron level remains
the goal, not the status. No monetary figures anywhere in this pass.

## 1. Headline results

- **Complete needs register: 54 items** (N-01 to N-54), deduplicated
  across the whole lattice record, every source cited. 10 done by
  today's passes, 24 proposals awaiting Brian's ruling, 15 need
  hardware, 3 need outside process, 2 need Brian's words.
- **Every test battery run: 149/149 passed, nothing failed.**
  lattice_ai 73/73 (addressing 18/18, cage 16/16, freight 10/10,
  verifier 8/8, council 5/5, campaign 8/8, routing 8/8 — the claimed
  55/55 regression verified exactly), quantum 23/23, transport 7/7,
  node prototype 11/11, new completion-pass battery 35/35.
- **Remaining software gaps closed:** SP 800-90B confidence adjustment
  on min-entropy; LDPC reconciliation implemented and measured
  (efficiency f = 1.150 at QBER 0.05, against Cascade-lite f ≈ 1.52);
  exact finite-key bound implemented; enrolment path built and
  attack-tested; transport signature stand-in replaced with real
  ML-DSA-87; AES-256-GCM implemented and verified against FIPS 197 and
  NIST GCM vectors; end-to-end integration test passed (enrolment →
  BB84 link keys → signed encrypted order → law-engine verdict →
  receipt → hash-chained ledger), including a law-breaking order
  denied by Law 1 despite valid cryptography, and an eavesdropper
  aborting QKD with no key deposited.
- **Consistency audit: 18 inconsistencies/divergences found**
  (A-01 to A-18), 15 groups checked clean. Counts themselves never
  conflict; the divergences are stale status lines, two anchor
  divergences already stated (Command 8 vs coded 1, Restoration 168
  vs coded 166), 296 vs 297 identities in one document, Law 3 omitted
  from one law list, and similar. Full list in Appendix A.
- **Paperwork rewritten:** four Rev B editions beside untouched
  originals — bench standard, deployment notes, quantum amendment,
  commands sheet — each with a change log and the one-line ruling it
  asks of Brian. Exactly one placeholder for Brian's words: the
  topology rationale.
- **Record-change package:** 12 items of ready-to-apply exact edits
  (current text verbatim, replacement verbatim), nothing applied.

## 2. Correction found by this pass — read before ruling

The exact finite-key bound does not support a figure stated earlier
today. The claim that ε = 2⁻¹²⁸ costs 192 bits of key per session was
the simplified margin with the QBER bound held fixed. With the exact
hypergeometric bound at the documented session (N = 20,000,
Q = 0.008), secret length is 5,387 bits at ε = 2⁻³² and 2,768 bits
at ε = 2⁻¹²⁸: **the true cost is 2,619 bits, not 192.** At 5% noise
and N = 40,000 the exact bound gives no key at all at ε = 2⁻¹²⁸.
The recommendation stands — ε = 2⁻¹²⁸ as default, with larger blocks
to pay for it — but the 192-bit figure in today's quantum documents
and in the Rev B quantum amendment must be corrected before Brian
rules it into the record. It is flagged here rather than silently
rewritten, because the correction changes what he is ruling on.

Two further divergences from today, both in the audit: the proposed
8% operational QBER abort versus Q_ABORT = 0.11 in the tested code
(setting 8% follows Brian's ruling), and decoy-state BB84 proposed
versus plain BB84 implemented (the decoy layer belongs to the
physical source, which does not exist yet). The two epsilons —
extractor ε = 2⁻³² and finite-key ε = 2⁻¹²⁸ — are separate named
quantities and must not share one symbol in the record.

## 3. Verdict table

| Class | Count | What it means |
|---|---|---|
| Passes now (done on paper/software) | 10 register items + 149/149 tests | Closed today; no ruling or hardware needed |
| Passes on Brian's ruling | 24 proposals | Each written as a one-line ruling; Rev B editions ready |
| Needs hardware | 15 items | Fabrication, twelve bench runs, QKD/QRNG/SE050 hardware, droids, deployment |
| Needs outside process | 3 items | Legal authority, independent audit, programme items |
| Needs Brian's words | 2 items | Topology rationale; Master Outline beyond Act 36 |

## 4. The ruling list (each is one line for Brian)

1. T-11 threshold: 20 consecutive missed proofs; replay untrusted on
   first presentation; re-trust by pathway re-arm only.
2. T-09 cabinet-rise pass line (cabinet rise ≤ 6 K, junction
   ≤ 88.3 °C plus recorded uncertainty, never above 125 °C).
3. Transport is UDP, port 50255, signed envelopes, AES-256-GCM under
   link keys; adopt the deployment prototype formats (entry point,
   JSON Lines ledger, key file, enrolment, 90 s clock budget,
   Python 3.12 floor).
4. 128–255 is the Upper Monitoring band.
5. Quantum amendment names decoy-state BB84; 8% operational QBER
   abort; ε = 2⁻¹²⁸ default at its true cost (Section 2 above);
   extractor ε = 2⁻³² kept as a separate named quantity; honest
   status wording (software tested vs simulation, hardware pending).
6. Adopt the four Rev B editions as the record (bench standard,
   deployment notes, quantum amendment, commands sheet), with the
   Section 2 correction applied to the quantum amendment.
7. G-1 topology rationale in Brian's words, or "the split stands as
   designed".
8. G-5 PDF route: typeset re-issue once after rulings (recommended);
   only GATEWAY_BOARD_PACKAGE.pdf actually lags its .md.
9. Bench-record conventions: T-02 ten repetitions, T-06 margin
   recorded, T-12 seeded sample.
10. Tank-plant control box choice; Tron cabinet choices; severance
    quorum review; checker standing arrangement.

## 5. Tron-level climb

No requirement is met; two moved today. (1) Boards fabricated and
T-01…T-12 passed — protocols complete on paper, fabrication and runs
remain. (2) Transport chosen and nodes in 24 regions — fixed as
proposal and prototyped, nothing deployed. (3) Quantum amendment
implemented and under test — software implemented and tested against
simulation; quantum hardware remains. (4) Legal authority — checklist
written, nothing sought. (5) Independent outside audit — framed, no
auditor engaged. (6) Master Outline beyond Act 36 — standing at
Act 36, awaiting Brian's words. Detail in Appendix A.

## 6. What was produced

- This document, with Appendices A–D carrying the full register,
  audit, software report, record-change package and revision summary.
- Rev B editions in your_files: GATEWAY_BENCH_STANDARD_RevB_2026-12-10.md,
  LATTICE_255_CROSS_PLATFORM_DEPLOYMENT_RevB_2026-12-10.md,
  LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md,
  LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md. Originals untouched
  (checksums verified before and after).
- New code in ~/workspace/lattice_completion_pass_2026-12-10/part_b/
  with battery copies and log in battery_run/. lattice_ai,
  lattice_quantum and the open-items prototype untouched.

---

# APPENDIX A — NEEDS REGISTER, CONSISTENCY AUDIT, TRON CLIMB

# THE 255 LATTICE — NEEDS REGISTER, CONSISTENCY AUDIT AND TRON CLIMB

**Brian Joseph Durgin · 10 December 2026 · Open source**
Lattice code: MIT. Documents: CC BY 4.0. Designs: CERN-OHL-S v2.
No monetary figures appear in this document. Where a source document
contains a monetary field, its presence is noted and the amount is not
quoted.

This is Part A of the lattice completion pass of 2026-12-10: the
deduplicated needs register, the cross-document consistency audit, and
the state of the six Tron requirements after today's work. No record
original has been edited and no code has been touched. Every item below
was verified against the files named, not taken on trust.

Sources read for this part, all in `~/workspace/your_files/` unless
noted: `LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md`,
`LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md`,
`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`,
`GATEWAY_BENCH_STANDARD.md` (BS-GW-1 Rev A),
`LATTICE_QUANTUM_AMENDMENT.md`,
`LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md`, `GATEWAY_BOARD_PACKAGE.md`,
`LATTICE_COMMANDS_SHEET.md`, `the_255_lattice_everything.md`,
`lattice_ai_infrastructure.md`, `TRON_CABINET_REDESIGN.md`,
`eight_laws_framework_255.md`, `droid_specs_255.md`,
`droid_system_255.md`, and the white sheets read as images:
`lattice_255_white_sheet.png`, `global_lattice_white_sheet_2026-12-10.png`,
`galactic_lattice_white_sheet_2026-12-10.png`,
`tron_level_white_sheet_2026-12-10.png` and their formula companions
`global_lattice_formulas_sheet_2026-12-10.png`,
`galactic_lattice_formulas_sheet_2026-12-10.png`,
`tron_level_formulas_sheet_2026-12-10.png`,
`lattice_formulas_white_sheet_1_2026-12-10.png`,
`lattice_formulas_white_sheet_2_2026-12-10.png`. Code locations cited:
`~/workspace/lattice_ai/`, `~/workspace/lattice_quantum/`,
`~/workspace/lattice_open_items_prototype_2026-12-10/`,
`~/workspace/lattice_ai_film/MASTER_OUTLINE.md`.

Classes used, exactly five: **DONE-BY-THIS-PASS** (closed by today's
documents, named), **PROPOSAL** (awaiting Brian's ruling),
**NEEDS HARDWARE**, **NEEDS OUTSIDE PROCESS**, **NEEDS BRIAN'S WORDS**.
Where an item is closable in software alone, that is said in its
description; its class is PROPOSAL because adopting or commissioning
the work into the record is Brian's ruling to give.

---

## PART 1 — THE NEEDS REGISTER (deduplicated)

One row per item however many documents name it; all sources are cited
in the row. Identifiers are new to this register (N-01 onwards) and do
not replace the source identifiers (O-1 to O-11, G-1 to G-5, R-1 to
R-6, quantum G1 to G14), which are carried in the description.

### 1A. Done by this pass — closed on paper or in software today

| ID | Item | Source document and section | Class |
|---|---|---|---|
| N-01 | Quorum derivation G-3 written out in words: two-bloc capture at 6-of-11, three-bloc floor and overlap of at least 3 at 7-of-11, availability cost of one member, 330 possible quorums. Closed by `LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md` section 3.3 and section 3.6; the gap was named in `LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md` Part 8 (G-3). Adopting the wording into the record is a courtesy ruling, not a blocker (see N-20). | Open-items document sections 3.3, 3.6; formulas document Part 5.2, Part 8 | DONE-BY-THIS-PASS |
| N-02 | Topology arithmetic for G-1 settled: sum 255, shares 5.9/31.4/27.5/19.6/11.8/3.9 per cent, cumulative boundaries 15, 95, 165, 215, 245, 255 equal to the layer ends, no gateway strained. The rationale itself is not closed (N-19). | Open-items document sections 3.1, 3.6 | DONE-BY-THIS-PASS |
| N-03 | Sensitivity bounds for G-4 settled on paper: the all-stop budget breaks at 5.1 ms per hop on the five-allowance model (6.375 ms on the four-transit path); the 6 K cabinet allowance breaks at a convection coefficient of 2.66 W/m²K, with the fouling rule the tighter line at 5.33 W/m²K. The measured values still need hardware (N-42). | Open-items document sections 3.4, 3.6 | DONE-BY-THIS-PASS |
| N-04 | Pass-criteria audit of T-01 to T-12 completed: 10 of 12 fully stated as written, T-09 partial, T-11 the known gap. The two completions are proposals N-13 and N-14. | Open-items document section 2; `GATEWAY_BENCH_STANDARD.md` section 9, Annex A | DONE-BY-THIS-PASS |
| N-05 | Quantum amendment formulas worked out: key-consumption arithmetic, sifted and secret rates, the binary-entropy table, the 11.0 per cent BB84 limit solved, min-entropy extraction sizing, integration points. The amendment itself carried no protocol and no formula; it still does not until Brian rules (N-27 to N-30). | Open-items document section 6; `LATTICE_QUANTUM_AMENDMENT.md` (whole) | DONE-BY-THIS-PASS |
| N-06 | Quantum software implemented and tested against a simulated channel and simulated entropy source: BB84 logic, sifting, QBER estimation and abort, Cascade-lite reconciliation, privacy amplification, link-key manager, QRNG health tests and conditioning, seed custody into real ML-DSA-87 derivation, 128-bit entropy floor and epsilon pricing; battery 23/23, addressing regression 18/18. Physical hardware is untouched by this (N-44, N-45). | `LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md` sections 1 to 4; code `~/workspace/lattice_quantum/` | DONE-BY-THIS-PASS |
| N-07 | Transport semantics prototyped over datagrams: order, hop receipt, replay refusal, TTL expiry, tamper refusal, withdrawn-route refusal, broadcast restriction; 7/7 tests over an in-memory bus because the sandbox refuses UDP sends, signature field a SHA-256 stand-in. The choice itself is proposal N-22; the real-socket and on-board proof is N-49. | Open-items document section 4; prototype folder `~/workspace/lattice_open_items_prototype_2026-12-10/` | DONE-BY-THIS-PASS |
| N-08 | Deployment shapes prototyped and tested 11/11 in a separate folder, software of record untouched: entry point with start-up checks, JSON Lines ledger with rotation, no-plaintext-seed key record at mode 0600, enrolment packet with fingerprint, clock-offset check. Adoption into the software of record is proposals N-23 to N-26. | Open-items document section 5; `LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md` section 7 | DONE-BY-THIS-PASS |
| N-09 | Package text repairs F-1 and F-2 confirmed applied in the package text and numbers file (repaired sentence and "T-02 measures" present, no "T-04 measures" remaining), verified by search today. This closes the text half of BS-GW-1 register item O-10; the PDF half is N-21. | Open-items document section 3.5; `GATEWAY_BENCH_STANDARD.md` sections 3, 11 (O-10) | DONE-BY-THIS-PASS |
| N-10 | All lattice formulas written out with origins and every arithmetic claim recomputed; one rounding artefact flagged (audit item A-01). | `LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md` (whole); formula companion sheets | DONE-BY-THIS-PASS |

### 1B. Proposals awaiting Brian's ruling

| ID | Item | Source document and section | Class |
|---|---|---|---|
| N-11 | R-1, T-11 missed-proof threshold: 20 consecutive missed proofs (10 ms at the 500 µs tick; detection plus modelled stop 39.5 ms against the 50 ms limit), with a replayed, non-advancing or absent-chain proof declared untrusted on first presentation. Closes BS-GW-1 finding F-5 and register item O-6 once ruled. | Open-items document Summary, sections 1, 2, 8; bench standard sections 9, 11 (O-6), Annex A T-11; formulas document Part 8 item 3 | PROPOSAL |
| N-12 | T-11 companion proposals: re-trust only through the pathway re-arm, never automatically on the next good proof; and the named option, not assumed, of a keyed-hash proof if Brian wants the heartbeat itself authenticated (the coded proof is a liveness and integrity chain, not an authentication). | Open-items document section 1.3 | PROPOSAL |
| N-13 | R-2, T-09 pass-line completion: inferred junction temperature at or below 88.3 °C plus recorded instrument uncertainty and never above 125 °C, replacing "consistent with"; cabinet internal air rise at or below 6 K added to the soak that is meant to test it; chamber condition stated as internal air 45 °C equivalent. | Open-items document Summary, section 2; bench standard Annex A T-09, section 1 (N-11, N-12) | PROPOSAL |
| N-14 | Bench-record proposals from the pass-criteria audit: T-06 measured margin recorded (pass on event ordering plus the 1.5 s hold-up requirement, no new threshold); T-02 ten assertions per variant, pass on the worst reading; T-12 sample of 32 seeded from the directory hash so it is reproducible. | Open-items document section 2 | PROPOSAL |
| N-15 | R-3, band name above address 128 (gap G-2): 128–255 named the Upper Monitoring band, completing the doubling chain 2, 4, 8, 16, 32, 64, 128, 256; halves 128–192 and 192–255 only if Brian wants them. The boundary arithmetic is settled; only the name is his. | Open-items document Summary, sections 3.2, 3.6; formulas document Parts 2.3, 8 (G-2); global formulas sheet section 5 | PROPOSAL |
| N-16 | R-4, transport and port fixed as proposal on Brian's "let's go ahead and fix those": UDP port 50255, datagrams carrying the lattice's own signed envelopes, AES-256-GCM confidentiality under link keys, per-sender sequence numbers against replay, fragmentation at the envelope layer. Confirming it closes BS-GW-1 O-4 and revises the deployment notes, the sheets' open line and the addressing module note. The hardware STOP pair remains the binding all-stop path either way. | Open-items document Summary, sections 4, 8; bench standard sections 10, 11 (O-4); deployment notes sections 1.6, 7 item 1; commands sheet Part 4B; formulas document Part 8 item 1; global and Tron sheets, honest-status sections | PROPOSAL |
| N-17 | R-5 adoption, entry point and ledger: production node entry point with configuration and start-up checks, and append-only JSON Lines ledger persistence with fsync, hash-chain verification on load, rotation by size and quorum anchors as entries — prototyped 11/11 (N-08), to be adopted into the software of record or not. | Open-items document sections 5.1, 5.2; deployment notes section 7 items 2, 4; formulas document Part 8 items 10, 11 | PROPOSAL |
| N-18 | R-5 adoption, key persistence and enrolment: key record carrying principal, address, public key and where the seed lives, refusing a plaintext seed without an explicit development flag, files mode 0600; cross-host enrolment packet (principal, address, host name, 2,592-byte public key, 16-hex-digit fingerprint for out-of-band comparison) and its procedure around the 7-of-11 council act. Production custody stays the secure element (N-46). | Open-items document sections 5.3, 5.4; deployment notes sections 5, 7 items 5, 6; formulas document Part 8 items 12, 13 | PROPOSAL |
| N-19 | G-1 topology rationale: Brian states why 15/80/70/50/30/10, recorded verbatim, or rules "the split stands as designed" with no rationale recorded. Arithmetic is closed (N-02); intent is not invented. | Open-items document sections 3.1, 3.6; formulas document Parts 2.1, 8 (G-1) | NEEDS BRIAN'S WORDS |
| N-20 | Adopting today's settled wording into the record: the G-3 quorum derivation (N-01) and, in due course, the two-plane addressing resolution folded into LATTICE-255 at its next revision, as the infrastructure document already says it should be. | Open-items document section 3.6; `lattice_ai_infrastructure.md` section 7 | PROPOSAL |
| N-21 | G-5, package PDF route: the repaired text is in place (N-09) but `GATEWAY_BOARD_PACKAGE.pdf` lags it. Brian rules one of: accept a raw-markup PDF (conversion verified, 13 pages, repairs present, markup unformatted), commission a properly typeset re-issue, or retire the PDF and let the markdown be the package of record. The same lag question applies in principle to the other PDFs beside their markdown (`the_255_lattice_everything.pdf`, `lattice_ai_infrastructure.pdf`, `TRON_CABINET_REDESIGN.pdf`), none of which today's documents re-issued. | Open-items document sections 3.5, 3.6; formulas document Part 8 (G-5); bench standard section 11 (O-10) | PROPOSAL |
| N-22 | R-5 adoption, time source and Python floor: host clock offset against the site's named NTP source held within 90 s (10 per cent of the Verifier's 900 s freshness window), checked at node start and ledgered, sensor intake refusing beyond it; Python 3.12 or later stated as the requirement (3.12.3 is the verified environment). | Open-items document sections 5.5, 5.6; deployment notes section 7 items 3, 7; formulas document Part 8 items 14, 15 | PROPOSAL |
| N-23 | R-6, quantum protocol naming (quantum gap G1): decoy-state BB84 named for gateway links in the amendment text. Note the divergence at audit item A-05: the software built today is BB84 without decoy states, and decoy states are there described as a further protocol decision. | Open-items document Summary, sections 6.2, 8; quantum implementation document sections 5 (G1), 7; `LATTICE_QUANTUM_AMENDMENT.md` section 1 | PROPOSAL |
| N-24 | R-6, operational QBER abort threshold: abort above 8 per cent (theory limit 11.0 per cent, secret fraction still 0.196 at 8 per cent), session abort ledgered, never a silent degradation to a weak key. Note the divergence at audit item A-04: the implemented software aborts at 0.11. | Open-items document Summary, section 6.3; quantum implementation document section 1 | PROPOSAL |
| N-25 | R-6, QRNG extraction sizing: extractor epsilon 2^-32, a 64-bit margin, raw bits required (256 + 64) / H_min = 320 / H_min, seed then written once into the SE050 under the pathway ceremony. | Open-items document Summary, section 6.4; quantum implementation document section 2 | PROPOSAL |
| N-26 | Quantum gap G7, finite-key epsilon policy: epsilon 2^-128 as the default for QKD sessions (measured price 192 bits of key per session against epsilon 2^-32), default then changed in code. This epsilon is the QKD finite-key parameter, a different quantity from the extractor epsilon of N-25; the two must not be conflated when ruled (audit item A-06). | Quantum implementation document sections 3, 5 (G7) | PROPOSAL |
| N-27 | Quantum gap G12, amendment status wording: the replacement Status text drafted today (software implemented and tested 2026-12-10 against simulation, battery 23/23; physical hardware not present, not tested; board still design only) ruled in or amended, then the amendment and every sheet carrying the old "design only, not implemented, not tested" line updated in the same act. Until then those lines are stale (audit item A-07). | Quantum implementation document sections 5 (G12), 6; amendment Status section; commands sheet Part 4E; formulas document Parts 7, 8 item 8; global, galactic and Tron sheets and formula companions, honest-status sections; bench standard sections 10, 11 (O-9) | PROPOSAL |
| N-28 | Quantum gap G4, entropy estimator: implement the SP 800-90B confidence adjustment the current most-common-value estimator omits; tests R04, R11, R12 still to pass. Closable in software now. | Quantum implementation document sections 2, 5 (G4) | PROPOSAL |
| N-29 | Quantum gap G5, reconciliation upgrade: LDPC reconciliation in place of Cascade-lite, leak within 1.2 times n·h(Q) at Q = 0.05 in the battery. Closable in software now. | Quantum implementation document sections 1, 5 (G5) | PROPOSAL |
| N-30 | Quantum gap G6, QBER bound: exact finite-key bound (Chernoff or Serfling) in place of the normal approximation with z = 4.75; secret lengths in tests Q05 and Q11 recomputed and stated. Closable in software now. | Quantum implementation document sections 1, 5 (G6) | PROPOSAL |
| N-31 | Quantum gaps G9, G10, G11 (software halves): link-key manager consumption wired to the transport once N-16 is ruled, with an end-to-end encrypted-link test; enrolment path for gateway identity keys documented and tested against the council registry, since classical-channel authentication assumes ML-DSA keys already enrolled; key pool encrypted at rest (the secure-element half is N-46). | Quantum implementation document section 5 (G9, G10, G11) | PROPOSAL |
| N-32 | Tank-plant control box (BS-GW-1 O-5): Brian's existing IP control box, not to be discarded by his October ruling — retire it into the gateway cabinet as a supervised subsystem under DRIVE_ENABLE and the ledger, or keep it in service standalone beside the cabinet with an interface to specify. The same choice appears as Tron cabinet open choice 3; it is one item, not two. | Bench standard section 11 (O-5); open-items document sections 7, 8; formulas document Part 8 item 2; `TRON_CABINET_REDESIGN.md` sections 9 item 5, 10 choice 3 | PROPOSAL |
| N-33 | Tron cabinet (TRON-CAB-1) open choices other than the control box (BS-GW-1 O-11): GPU board class confirmed or named (the design assumes a 250 W TDP class board; the power and heat figures move with it); chilled-water supply and return temperatures confirmed (10/15 °C assumed); companion board type; cabinet mounting, floor-standing as drawn or wall-mounted; whether the optional gRPC port 50051 is landed or left unconnected. | `TRON_CABINET_REDESIGN.md` sections 9 (F-2, F-3), 10; bench standard section 11 (O-11); formulas document Part 8 item 4 | PROPOSAL |
| N-34 | Severance review: quorum review of severances, named as future work where a compromised neighbour can still initiate a severance (named and ledgered detector and reintegration are the present answer). | `lattice_ai_infrastructure.md` section 9 (Act 26 residual) | PROPOSAL |
| N-35 | Checker monetary fields: the gateway package and its numbers file contain monetary estimate fields (presence noted, amounts not quoted here); five checker items touching them stand in an out-of-scope register, named, not verified, not restored, and the original checker cannot re-run end to end while the fields are scrubbed. Brian's ruling governs whether that standing arrangement continues; nothing here proposes restoring any figure. | Bench standard section 3 (B1); formulas document Part 6.6; `GATEWAY_BOARD_PACKAGE.md` Key figures, sections 13, 14 | PROPOSAL |

### 1C. Needs hardware

| ID | Item | Source document and section | Class |
|---|---|---|---|
| N-36 | Gateway board fabrication and population, and gateway cabinet build (BS-GW-1 O-1): STM32H753ZIT6 supervisor, SE050C2 secure element, locked law store, interlock stage, 600 × 600 × 210 mm cabinet. Design package only today; nothing ordered, fabricated, populated or tested. | Bench standard sections 1, 11 (O-1); board package Status, sections 1, 12; commands sheet Part 4C; formulas document Parts 6, 8 item 5; all sheets, honest-status sections | NEEDS HARDWARE |
| N-37 | The twelve physical bench runs T-01 to T-12 (BS-GW-1 O-2), Annex A protocols ready to run, none run. They convert the hop allowance, convection estimate, zeroize timings and ML-DSA latencies from allowances and estimates into measurements. With N-11 and N-13 ruled, all twelve pass lines are executable with nothing left to improvise; passable is not passed. | Bench standard sections 9, 11 (O-2), Annex A; board package section 11; commands sheet Part 4D; formulas document Part 8 item 6 | NEEDS HARDWARE |
| N-38 | Cycle-accurate ML-DSA-87 benchmark on the built H753 (BS-GW-1 O-3, estimate E-1): settles keygen 13.35 ms, sign 38.95 ms, verify 14.03 ms, the 71-verifications and 26-signatures-per-second throughputs, the 28-tick statement and the enrolment time, all presently pqm4 Cortex-M4 counts carried unscaled and labelled ESTIMATE. A published M7 count would also settle it. | Bench standard sections 7, 11 (O-3); board package section 2.2; formulas document Part 8 item 7 | NEEDS HARDWARE |
| N-39 | Remaining estimate settlements on the bench (E-2 to E-4): buck efficiency 0.90 measured (a power measurement to be added to the T-09 record), hardware hash allowance timed on target, convection coefficient settled by the T-09 soak. E-5 needs no action. | Bench standard section 7 (estimate register) | NEEDS HARDWARE |
| N-40 | The measured values behind G-4: real per-hop time timestamped by T-02 against the 50 ms hard limit, real cabinet rise measured by T-09 against the 6 K allowance. Bounds are settled (N-03); no ruling substitutes for these two measurements. | Open-items document sections 3.4, 3.6 | NEEDS HARDWARE |
| N-41 | QKD hardware (quantum gap G2): single-photon source or attenuated laser with decoy states, single-photon detectors, a quantum channel between gateways (fibre or free space), timing synchronisation; a session over it passing the Q01/Q02 criteria with measured QBER, source clock, detector efficiency, channel loss and QBER drift recorded. The present Ethernet-only board provides no quantum channel. | Quantum implementation document sections 5 (G2), 7; open-items document sections 6, 6.5, 8; bench standard section 11 (O-9) | NEEDS HARDWARE |
| N-42 | QRNG hardware (quantum gap G3): a physical entropy source behind the `EntropySource` interface, characterised min-entropy documented, health tests passing on live output, source bias and its stability over temperature and age measured, failing closed on the ledger if it stops being quantum. | Quantum implementation document sections 5 (G3), 7; open-items document section 6.4 | NEEDS HARDWARE |
| N-43 | SE050 integration and production key custody (quantum gaps G8, G11 hardware half): seed delivered into a real SE050 on the fabricated board, keypair derived on-device, custody test on hardware; unit secure elements and gateway locked memory in place of the reference build's in-memory secret keys; key pool held in the secure element. | Quantum implementation document sections 5 (G8, G11), 7; deployment notes sections 5.1, 5.2; infrastructure document section 4 item 2; bench standard section 10 | NEEDS HARDWARE |
| N-44 | Quantum side channels and detector attacks (quantum gap G14): threat model written for the chosen hardware, countermeasures tested on the device. | Quantum implementation document section 5 (G14) | NEEDS HARDWARE |
| N-45 | The 255 droids: designed, not built; the global fleet is a design, topology 15/80/70/50/30/10. Includes the freight physical deployment, stated scope, and the production Verifier discipline — effects from Command-layer simulation over signed sensor data, never from the proposer — which needs real sensors to be more than the reference model. | Formulas document Parts 5.1, 8 item 9; everything dossier sections 13.1, 13.2; infrastructure document section 4 item 1; deployment notes section 6 item 3; global sheet honest status | NEEDS HARDWARE |
| N-46 | Tron cabinet build (TRON-CAB-1): enclosure, trays, fans, PSU, switch, companion board, field interface board, chilled-water coil with branch fittings and modulating valve. A design package; nothing fabricated, populated or installed. Distinct from the gateway cabinet of N-36. | `TRON_CABINET_REDESIGN.md` Status, section 9 (F-1); bench standard section 8 | NEEDS HARDWARE |
| N-47 | Nodes deployed across all 24 regions: hosts stood up, transport live between them (after N-16), enrolment carried out host by host, firewall posture revised to the one documented port. The verified stack today runs the 255 nodes in one process; splitting across real hosts is precisely the step not yet taken. | `lattice_255_white_sheet.png` Tron requirements; deployment notes sections 1.6, 6 item 2; Tron sheet sections 3, 5 | NEEDS HARDWARE |
| N-48 | Windows and macOS bench runs: procedures written against each platform's real machinery, untested on real hardware; the first node on each platform is a test node and runs the full battery. Cannot close on paper from this machine. | Deployment notes sections 0, 6 item 4; open-items document section 5.7; formulas document Part 8 item 16 | NEEDS HARDWARE |
| N-49 | Real-socket transport proof: the prototype's in-memory bus replaced by real UDP sockets, then the built board's network stack proven at the T-02 bench; ML-DSA-87 envelopes in place of the prototype's SHA-256 stand-in. | Open-items document section 4 | NEEDS HARDWARE |
| N-50 | Galactic nodes placed: navigation addressing is ready (SYSTEM.BODY.SLOT.NODE, Sol at 0.0.0.0), no node exists beyond Earth today; coverage only where nodes are placed, delay-tolerant networking and pulsar navigation. A goal rung, not a built system. | Galactic sheet sections 3, 5; galactic formulas sheet sections 2, 4; formulas document Part 7 | NEEDS HARDWARE |

### 1D. Needs outside process

| ID | Item | Source document and section | Class |
|---|---|---|---|
| N-51 | Legal authority per country of operation (BS-GW-1 O-7): legal basis for autonomous droids to act on land and whose permission, spectrum and radio approvals, data-protection review for sensor data, liability assignment under the Eight Laws, export-control review for the cryptographic design. Brian decides which country first and whether his own land first; no document substitutes for counsel in the jurisdiction. | Bench standard section 11 (O-7); open-items document section 7; commands sheet Part 4F; formulas document Part 8 item 17; everything dossier section 13.1 (P1) | NEEDS OUTSIDE PROCESS |
| N-52 | Independent outside audit (BS-GW-1 O-8), including quantum gap G13 (outside review of `lattice_quantum` against the amendment, findings closed): auditor independent of the programme, full record handed over, scope agreed in writing before work starts (code, hardware design, safety case, or all three), findings published with the design. Design audit can run before fabrication; audit of the built system cannot. Fifth of the six Tron requirements, after legal authority. | Bench standard section 11 (O-8); open-items document section 7; commands sheet Part 4G; formulas document Part 8 item 18; quantum implementation document section 5 (G13) | NEEDS OUTSIDE PROCESS |
| N-53 | Programme gaps P1 (build timeline, beside the legal authority of N-51) and P2/P3: logistics, power, cascade analysis, communications, stakeholders. The P1 law-engine-testing gap is closed by the Cage Tests and is not carried here. A monetary element is named in one source's wording of this item; its presence is noted and no amount is quoted. | Everything dossier section 13.1; infrastructure document section 7; `lattice_255_white_sheet.png` "Still open" | NEEDS OUTSIDE PROCESS |

### 1E. Needs Brian's words

| ID | Item | Source document and section | Class |
|---|---|---|---|
| N-54 | Master Outline completion beyond Act 36, in Brian's own words: Acts 1–256 in ten movements, Act 256 = ZERO; the outline stands at Act 36 of 256 awaiting his changes. Within it, Acts 37–64 are to be re-cut on his theatres and scope (the campaign engine is built), and the final movement Acts 185–256 stands as a proposal of 2026-10-24 awaiting his word, the earlier movements being his dictation. | `lattice_255_white_sheet.png` Master Outline and Tron requirements; everything dossier section 12; `~/workspace/lattice_ai_film/MASTER_OUTLINE.md`; Tron sheet section 3 item 6 | NEEDS BRIAN'S WORDS |

### Register tally

| Class | Count | Identifiers |
|---|---|---|
| DONE-BY-THIS-PASS | 10 | N-01 to N-10 |
| PROPOSAL | 24 | N-11 to N-18 and N-20 to N-35 |
| NEEDS HARDWARE | 15 | N-36 to N-50 |
| NEEDS OUTSIDE PROCESS | 3 | N-51 to N-53 |
| NEEDS BRIAN'S WORDS | 2 | N-19, N-54 |
| **Total** | **54** | N-01 to N-54 |

The count, stated plainly so the tally can be checked: 10 done by
this pass, 24 proposals (N-11 to N-18 is eight rows and N-20 to N-35
is sixteen rows), 15 needs hardware, 3 needs outside process, and 2
needs Brian's words. Ten, twenty-four, fifteen, three and two sum to
fifty-four, the number of rows N-01 to N-54.

---

## PART 2 — CONSISTENCY AUDIT

Method: every number appearing in more than one lattice document was
grepped across the fourteen markdown sources and read off the nine
sheets, then recomputed where it is derived. Inconsistencies are
listed first with exact locations and both values; what checked clean
follows. No original has been fixed.

### 2A. Inconsistencies and divergences found

**A-01. Zeroize total against its printed components — the known
artefact, confirmed.** Components 250 + 10.49 + 164.34 + 100 sum to
**524.83 ms**; the total of record is **524.82 ms**, the unrounded sum
(scrub 10.48576 ms, discharge 164.33586 ms, total 524.82162 ms).
Cited at `LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md` Part 6.2,
`GATEWAY_BENCH_STANDARD.md` sections 1 (N-8), 5, 6 (S7) and Annex A
T-03, `GATEWAY_BOARD_PACKAGE.md` Key figures, the Tron formulas sheet
section 1 and formulas sheet 2 section 6, the last two flagging the
0.01 ms artefact on their faces. The record figure is kept everywhere;
the printed equation does not add up as printed. Immaterial against
the 1,000 ms budget, and already flagged in today's documents.

**A-02. Principal count 296 against 297.** `lattice_ai_infrastructure.md`
section 2.1, line 23: "Generating all **296** identities takes ~7 s".
Everywhere else the count is **297** = 256 unit plane (anchor 0 plus
255 units) + 41 authority (6 + 24 + 11): formulas document Part 4,
bench standard sections 1 (N-1), 4, board package Key figures and
section 2.4, commands sheet Part 2, everything dossier sections 6 and
14 item 1, and the global, galactic and Tron sheets. The 296 line
counts generated unit and authority keypairs and omits the baseline
principal; three documents flag it as the known wrong line, but the
line itself still stands uncorrected in the infrastructure document.

**A-03. Gateway anchors against coded gateways, two of six.**
Brian's anchors: Command **8**, Monitoring 16, Intervention 96,
Restoration **168**, Protection 216, Science 246 (commands sheet
Part 2; formulas document Part 3.1; bench standard section 6 (S9);
global, galactic and Tron sheets). Coded layer gateways, each layer's
first address: **1**, 16, 96, **166**, 216, 246 (commands sheet
Part 2 table; formulas document Part 2.1; infrastructure document
sections 2.1, 10; everything dossier section 6; `lattice_255_white_sheet.png`
IP-LATTICE section). Monitoring, Intervention, Protection and Science
agree; Command (8 against 1) and Restoration (168 against 166) do
not. This is a stated divergence, not a hidden one — Brian's numbers
stand on the sheets, the code is unchanged, no recode of
`identity.py` or `routing.py` was ordered — but any reader who takes
"the Restoration gateway" from one document and the layer range
166–215 from another will place it two addresses apart. The
Restoration layer range itself (166–215, size 50) is consistent
everywhere; only the anchor sits inside it at 168 rather than at its
first address.

**A-04. QBER abort threshold, 8 per cent proposed against 0.11
implemented.** `LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md` Summary (R-6)
and section 6.3 propose an operational abort above **8%**, theory
limit 11.0%. `LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md` section 1
states "Abort threshold implemented: Q_abort = **0.11**. Above it, no
key." Both documents are dated today. The theory limit agrees
(11.0 per cent, Q = 0.11003 solved in one, h(0.11) = 0.4999 in the
other); the operational threshold does not. If Brian rules the
8 per cent line, the implemented constant and any battery expectation
built on it change.

**A-05. Decoy-state BB84 proposed against plain BB84 implemented.**
The open-items document Summary (R-6) and section 6.2 propose
**decoy-state** BB84. The quantum implementation document builds
**BB84** with no decoy intensities, and its section 7 lists "attenuated
laser with decoy states" as "a further protocol decision". Naming the
protocol (N-23) therefore also decides whether the built software is
the named protocol or one step short of it.

**A-06. Two epsilons, two values, one symbol.** Open-items document
section 6.4: extractor epsilon = **2^-32**, giving the 64-bit margin
and the 320-bit extraction requirement. Quantum implementation
document sections 1 and 3: QKD finite-key epsilon, proposed default
**2^-128**, margin term s = 256 bits, priced against 2^-32. These are
different quantities (seed extraction against session secrecy) and
both calculations are internally right, but the same letter with two
proposed values in two documents of the same day will be conflated
unless the ruling names them apart. The 320-bit extraction requirement
itself agrees in both (256 + 64).

**A-07. Quantum status lines stale against today's implementation.**
The amendment Status section, commands sheet Part 4E, formulas
document Parts 7 and 8 item 8, bench standard sections 10 and 11
(O-9), and the global, galactic and Tron sheets with their formula
companions all state the quantum amendment is **design only, not
implemented, not tested**. The quantum implementation document of the
same date records software implemented and tested against simulation,
battery 23/23, with physical hardware not present and not tested.
Both halves are true of different things — software against hardware —
but as written the older lines now understate the record, and the
Tron sheet section 4 repeats "design only" on a sheet dated today.
Register item N-27 carries the fix; it needs Brian's ruling on the
wording.

**A-08. Transport status lines stale against today's proposal, in the
same way.** Commands sheet Part 4B, deployment notes sections 1.6 and
7, formulas document Part 8 item 1, bench standard section 10, and the
global, galactic and Tron sheets state **no transport or port is
fixed**, Brian's decision still open. The open-items document section 4
fixes **UDP port 50255** as proposal on his authorisation, prototyped
7/7. Until he confirms, "not fixed" and "fixed as proposal" stand side
by side; the sheets will need the open line removed in the same act as
the ruling (N-16).

**A-09. All-stop 29.5 ms against 28.5 ms, and five hops against four
transits.** The package model: 0.5 + 5 × 1.0 + 24 = **29.5 ms**
(board package Key figures and section 6.4; bench standard sections 1
(N-4), 5; formulas document Part 6.1; Tron formulas sheet section 1;
formulas sheet 2 section 6). The routing code's true worst path is
**4 gateway transits**, giving **28.5 ms** (bench standard sections 5,
6 (S4, S8), finding F-4, favourable; formulas document Parts 3.2, 6.1;
open-items document section 3.4). Both figures are carried honestly
with the reason stated, and 29.5 ms is the conservative figure of
record; a reader meeting 28.5 ms alone would not know it is the
four-transit variant. The 50 ms budget and 1.69× margin on 29.5 ms
agree everywhere.

**A-10. Enrolment time 3.96 s against 3.97 s.** Board package
section 2.2 and bench standard section 7: "about **3.96 s**" of
sequential key generation for 297 keypairs. Bench standard section 3,
finding F-3: from the unrounded keygen latency the figure is
**3.97 s**; 3.96 s comes from the rounded 13.35 ms. Estimate class,
one-time, immaterial, already flagged; no action needed.

**A-11. Band widths against inclusive band spans.** The doubling
bands are written 8–16, 16–32, 32–64, 64–128 with widths **8, 16, 32,
64** (formulas document Part 2.3; commands sheet Part 2; global
formulas sheet section 2; formulas sheet 1 section 2). Counted
inclusively those spans hold 9, 17, 33 and 65 addresses. The record
resolves this by rule — a shared boundary address belongs to the band
below it (formulas document Part 2.3) — so the widths are differences,
not inclusive counts, and the chain 2, 4, 8, 16, 32, 64, 128, 256 is
consistent. Flagged because the same documents use inclusive counting
for the layer ranges (size = high − low + 1) a page earlier; the two
conventions sit side by side and only the boundary rule keeps them
from colliding. The proposed Upper Monitoring band 128–255 (N-15) is
the same shape: width 128 as a difference to 256, 128 addresses
inclusively from 128 to 255 — the one band where both counts agree.

**A-12. Law 3 missing from one law list.** `lattice_ai_infrastructure.md`
section 2.3 lists Laws 0, 1, Binding Precedent 1, 2, then 4, 5, 6, 7 —
**Law 3 (self-preservation) is absent** from that enumeration, though
it appears in the same document's freight mapping (section 5) and
everywhere else: commands sheet Part 1, everything dossier section 3,
`eight_laws_framework_255.md` section 2, formulas document Part 2.2
(precedence 0 to 7). Numbering itself never shifts — no document
renumbers Laws 4 to 7 — so this is an omission in one list, not a
rival numbering.

**A-13. Framework revision footer.** `eight_laws_framework_255.md` is
headed and historied as **Rev B** (2026-10-08, Binding Precedent 1
added, no change to the eight laws) but closes "End of document
8LAWS-255 **Rev A**". Flagged already in everything dossier section 14
item 2. Every other document cites Rev B.

**A-14. Field Stewards, unlimited against 6; quorum composition, two
allocations.** Everything dossier section 5 records Tier 1 Field
Stewards as "(unlimited)" in OVERSIGHT-255 against exactly **6**
enrolled in the reference build, and the 11 quorum seats allocated by
constituency **3/2/2/2/1/1** against the code's blocs **A×3, B×3, C×3,
D×2**. Both allocations satisfy the binding rule (no bloc over 3),
and the 6 + 24 + 11 = 41 authority count is consistent everywhere it
is used, including the 297 decomposition; the dossier flags both at
section 14 items 3 and 4 and the record does not reconcile them.
Related single-source figures, not contradicted anywhere but carried
in only one document: framework revision at 9-of-11, removal at
8-of-11, emergency powers 72 hours (everything dossier section 5);
no other audited document states them, so they neither agree nor
disagree — they are uncorroborated in this set.

**A-15. Test-count sets differ by scope, and two lists omit batteries
others include.** The counts themselves never conflict (see clean list
C-10), but the sets presented as "the test record" differ:
`LATTICE_QUANTUM_AMENDMENT.md` Status lists Cage 16/16, Freight 10/10,
Verifier 8/8, Network 8/8, Council 5/5, Campaign 8/8, Red Team
Campaign 19/19 — no addressing battery. Deployment notes section 6
item 1 lists Cage, Freight, Verifier, Network, Council and Red Team
19/19 with the 2,850-proposal fuzz — **Campaign 8/8 and addressing
18/18 absent**. Commands sheet Part 4A and formulas document Part 6.6
define the **55/55 regression** as 16 + 8 + 8 + 10 + 5 + 8 (law
engine, routing, verifier, freight, council, campaign), with
addressing 18/18 and red team 19/19 carried beside it, not inside it;
the global, galactic and Tron sheets print "addressing 18/18,
regression 55/55, red team 19/19" in one breath, which is right only
if the reader knows the 55 excludes the other two. Today's additions —
quantum 23/23, transport prototype 7/7, node prototype 11/11 — appear
in no sheet's test record yet, correctly, since the sheets predate or
parallel them; they will need adding when N-27 is ruled, as their own
record, not folded into the 55.

**A-16. Checker 87/87, two different 87s.** Board package delivery
result: **87/87** original checks. Bench standard section 3: the
re-runnable non-monetary set is also **87/87**, but composed as 82 of
the original checks plus 5 new structural checks, with 5 monetary
items (3 arithmetic, 2 text gates) in an out-of-scope register.
Formulas document Part 6.6 prints "87/87 non-monetary checks (82
original + 5 added)" and notes four checker scripts halt on the
scrubbed monetary fields. The Tron formulas sheet and formulas sheet 2
print bare "checker 87/87". Same total, different membership; the bare
form invites the reading that the original checker re-ran clean end to
end, which bench standard section 3 says it cannot. Monetary presence
noted; no amount quoted.

**A-17. Package cross-reference to its own principal-count section.**
Board package Key figures, line 31, cites "(see Section **2.3**)" for
the 297 principals; the principal-count correction is section **2.4**,
and section 2.3 is the architectural-consequence section. Section 10's
firmware table likewise cites Section 2.3 for the ML-DSA service,
which is the latency consequence and defensible there. Bench standard
section 1 (N-1) cites package Section 2.4 correctly. A small
cross-reference slip of the same family as the repaired F-2.

**A-18. Cabinet ratings, two cabinets.** Gateway cabinet: 600 × 600 ×
210 mm, **IP55** (formulas document Part 6; bench standard section 8;
board package Key figures). Tron cabinet: **IP54** class as a design
target, expressly because a fan-filtered cabinet and a sealed IP55
rating do not coexist (`TRON_CABINET_REDESIGN.md` section 10). Not a
contradiction — different cabinets, and the bench standard warns
against conflating them — listed here because "the cabinet" without a
qualifier means opposite ratings in the two packages.

### 2B. What checked clean

**C-01. Principals and decomposition.** 297 = 256 + 41 and 41 = 6 + 24
+ 11 in every document that states them (A-02's single 296 line
excepted, and flagged there). Directory 297 × 2,592 = 769,824 bytes
agrees in formulas document Part 4 context, bench standard sections 1
(N-2), 4 and Annex A T-12, board package Key figures and section 2.4,
open-items document sections 2 and 6.4.

**C-02. Topology and cumulative boundaries.** 15/80/70/50/30/10 sums to
255; ranges Command 1–15, Monitoring 16–95, Intervention 96–165,
Restoration 166–215, Protection 216–245, Science 246–255; cumulative
ends 15, 95, 165, 215, 245, 255. Agrees in formulas document Part 2.1,
commands sheet Part 2, everything dossier section 2, infrastructure
document section 2.1, bench standard section 6 (S1), open-items
document section 3.1, and the 255, global and galactic sheets. Shares
5.9/31.4/27.5/19.6/11.8/3.9 per cent recompute correctly.

**C-03. Bands and anchors as stated.** 8–16 Command and Control,
16–32, 32–64, 64–128 Monitoring, chain 2 to 256, anchors 8/16/96/168/
216/246: identical in commands sheet Part 2, formulas document Parts
2.3 and 3.1, bench standard section 6 (S9), and the global, galactic
and Tron sheets. The divergence is against the coded gateways only
(A-03), never between the ruling documents. 64 is nowhere stated as a
command start; Command starts at 8 in every document that addresses it.

**C-04. Gateway /24 addressing and 253 hosts.** Command 192.168.8.1,
Monitoring 192.168.16.1, Intervention 192.168.96.1, Restoration
10.168.0.1, Protection 10.216.0.1, Science 10.246.0.1; each /24 is .0
network, .1 gateway, .2–.254 usable hosts (253), .255 broadcast;
capacity is not assignment. Identical in commands sheet Part 2,
formulas document Part 3.1, bench standard section 6 (S9), global and
galactic sheets and formula companions. Six subnets × 256 = 1,536
addresses of capacity, stated once and recomputes.

**C-05. Quorum.** 7-of-11 for critical actions, overrides of non-final
denials and council enrolment; no bloc over 3; majority of 11 is 6;
two quorums overlap in at least 3; 7/11 is 63.6 per cent; Law 0, Law 1
and Binding Precedent 1 denials final at any count. Agrees in commands
sheet Part 1, formulas document Part 5.2, everything dossier
sections 5 and 6, infrastructure document sections 2.3, 2.4, 11,
open-items document section 3.3, and the 255 and global sheets.

**C-06. Timing chain.** Supervisory tick 500 µs, 2,000 proofs per
second, TTL toggle 1 kHz, watchdog 1.6 s = 3,200 ticks, hung-supervisor
path 1,624 ms, local SSR path 0.65 ms, power-loss fail-safe 24 ms,
contactor opening maximum 24 ms, DRIVE_ENABLE 1 of 32 combinations:
identical in board package sections 1.4, 6.3, 6.4, bench standard
sections 1, 5, 6, formulas document Parts 6.1, 6.5, open-items
document section 1.1, and the Tron formulas sheet.

**C-07. Hold-up bank.** Logic load 2.3502 W, requirement 1.5 s,
energy 3.5253 J, capacitance required 16,321 µF, specified 22,400 µF
(4 × 5,600 µF), margin 1.37×, bank time 2.06 s: identical in formulas
document Part 6.3, bench standard sections 1 (N-9, N-10), 6 (S7),
open-items document section 2, Tron formulas sheet section 2 and
formulas sheet 2 section 6. All recompute.

**C-08. Thermal.** Retained heat 13.81 W, coefficient 5.5 W/m²K
(estimate, labelled), effective surface 0.864 m², rise 2.91 K against
the 6 K allowance, fouling check 5.81 K, room 35 °C + 6 K = 41 °C
against the 45 °C design point, junction 88.3 °C against the 125 °C
limit, margin 36.7 °C: identical in formulas document Part 6.4, bench
standard sections 1 (N-11, N-12), 7 (E-4), board package Key figures,
open-items document sections 2, 3.4, Tron formulas sheet section 3 and
formulas sheet 2 section 6. All recompute; 2.91 K and 6 K never swap
roles anywhere.

**C-09. ML-DSA-87 sizes and seed.** Public key 2,592 B, secret key
4,896 B, signature 4,627 B, seed 32 B (256 bits): identical in board
package sections 2.1, 2.4, bench standard sections 1 (N-3), 4,
open-items document sections 4, 5.4, 6.4, quantum implementation
document sections 1, 2 (verified in its test R07). Signature wire
arithmetic in the open-items document (four receipts plus end-to-end
18,508 bytes, 13 frames at 1,500-byte MTU) recomputes.

**C-10. Test counts, count by count.** Cage 16/16, Freight 10/10,
Verifier 8/8, Network (routing) 8/8, Council 5/5, Campaign 8/8, Red
Team Campaign 19/19, addressing 18/18, regression 55/55 as defined at
A-15, safety simulation 51/51, red-team oracle fuzz 2,850 proposals
with 0 disagreements, drift campaign 48 steps with 0 breaches: every
document that prints a given count prints the same count (everything
dossier section 11; infrastructure document sections 3, 5, 6, 8, 9,
10, 11; commands sheet Part 4A; formulas document Part 6.6; deployment
notes section 6; amendment Status; 255 sheet test record; global,
galactic and Tron sheets). Today's counts are likewise consistent
where repeated: quantum 23/23 (quantum implementation document
sections 4, 6), transport prototype 7/7 and node prototype 11/11
(open-items document Summary, sections 4, 5, 8), addressing regression
18/18 re-run read-only beside the quantum work.

**C-11. Quantum figures within each document.** Seed 32 bytes, 256
bits, extraction requirement 320 bits, 128-bit entropy floor: agree
across both of today's quantum documents and the amendment. Key
consumption 4.27 bit/s per link at a 60 s rekey, 0.071 bit/s hourly,
21.3 bit/s for five links: stated in the open-items document section
6.1, recomputes, contradicted nowhere. Worked session numbers (clean
QBER 0.0080 with 6,422 secret bits from 20,000 signals; intercept-resend
QBER 0.2505 aborting; half-eavesdropped 0.1310 aborting; 5 per cent
noise QBER 0.0545 with 1,883 bits) are stated once, in the quantum
implementation document section 1, and are internally consistent with
its formulas. The divergences are the threshold, decoy and epsilon
items A-04 to A-06, not the arithmetic.

**C-12. The count, the wrap and the loopback.** 255 units at addresses
1–255, anchor at 0, plane 256, broadcast 255 = 0xFF originated only by
the authority plane or backbone, Param 255 the hardwired zeroize line,
256 = ZERO = loopback 127.0.0.1 in 127.0.0.0/8, Act 256 = ZERO:
identical in commands sheet Parts 2 and 3, formulas document Part 1,
everything dossier sections 2, 6, 12, infrastructure document sections
2.1, 10, bench standard section 6 (S9), and every sheet. The one
historical wrinkle is stated, not hidden: commands sheet Part 3 says
the reference code carried no wrap instruction, and Part 4A of the same
sheet records the addressing recode that added it in `addressing.py`
the same day, original modules unchanged.

**C-13. Eight Laws numbering and precedence.** Law 0 prime directive,
Law 1 plant harm with the three-axis test, Binding Precedent 1
cognitive harm under Law 1, Law 2 authorised orders, Law 3
self-preservation, Law 4 information integrity, Law 5 adaptation
constraint, Law 6 transparency, Law 7 succession; commands 0–7 in
precedence order, lower number outranking higher: identical in
commands sheet Part 1, everything dossier section 3,
`eight_laws_framework_255.md` section 2, formulas document Parts 2.2
and 0, global sheet section 3. The single omission is A-12; the single
stale footer is A-13. Rev B is the cited revision everywhere.

**C-14. Hardware identity.** STM32H753ZIT6 supervisor at 400 MHz,
SE050C2 secure element holding the 32-byte seed and performing no
ML-DSA, LAN8720A Ethernet PHY where named, TPS3823 watchdog, LC1D09BD
contactor, board 200 × 160 mm four-layer, DIN rail 303 mm of 540 mm:
consistent across board package, bench standard, formulas document
Part 6, open-items document section 4 and the sheets. Tron cabinet
figures (413 W load, 459 W heat, 25/25 checker) appear only in its own
package and the bench standard's courtesy re-run, agreeing there.

**C-15. Status of the whole, in substance.** Board not fabricated,
T-01 to T-12 written and none run, droids not built, Tron level the
goal and not a status held today, scale global, galactic, omega, Tron:
stated in substance identically in every document and sheet audited.
The stale lines are the quantum and transport wordings of A-07 and
A-08, which today's work has overtaken in part; neither overstates
what exists.

---

## PART 3 — THE TRON CLIMB: SIX REQUIREMENTS AFTER TODAY

The six requirements are those on `lattice_255_white_sheet.png`,
repeated on the Tron sheet section 3 and the Tron formulas sheet
section 4. Tron level is the goal at the top of Brian's scale —
global, galactic, omega, Tron — not a status held today. No
requirement is met today; two of them moved today, and the movement
is stated exactly.

**Requirement 1 — Gateway boards fabricated, and bench tests T-01 to
T-12 run and passed.** Current state: board designed, not fabricated,
not populated, not tested; all twelve Annex A protocols written and
ready to run, none run. Today's movement: the pass criteria were
audited (10 of 12 fully stated) and the two gaps worked into proposals
— T-11 threshold 20 missed proofs with replay declared untrusted on
first presentation (N-11), T-09 pass line completed (N-13) — so with
those two rulings every protocol is executable with nothing left to
improvise. Remaining steps, in order: Brian rules N-11, N-13 and N-14;
fabricate and populate the board and build the cabinet (N-36); run
T-01 to T-12 and pass them against the BS-GW-1 thresholds with
measurements recorded (N-37), which also settles the ML-DSA benchmark
(N-38), the remaining estimates (N-39) and the G-4 measured values
(N-40). Class: **NEEDS HARDWARE**, with two rulings in front of it.

**Requirement 2 — Transport chosen, and nodes deployed across all 24
regions.** Current state: no transport or port is fixed in the record;
the verified stack runs in one process; no node is deployed in any
region. Today's movement: the choice is fixed as proposal — UDP port
50255, signed envelopes, AES-256-GCM under link keys — and its
semantics prototyped 7/7 over an in-memory bus, with deployment shapes
(entry point, ledger, key record, enrolment packet, clock budget)
prototyped 11/11 beside it. Remaining steps: Brian confirms the
transport (N-16) and adopts or declines the deployment formats (N-17,
N-18, N-22); real-socket proof, then on-board proof at the T-02 bench
(N-49); nodes stood up and enrolled across the 24 regions with the one
documented port opened (N-47), Windows and macOS first nodes run as
test nodes (N-48). Class: **PROPOSAL** for the choice, then
**NEEDS HARDWARE** for the deployment.

**Requirement 3 — The quantum amendment implemented, QKD links live,
QRNG seeds in the roots of trust, and brought under test.** Current
state: software implemented and tested today against a simulated
quantum channel and simulated entropy source, battery 23/23, real
ML-DSA-87 derivation from a 32-byte seed; formulas worked out today;
physical QKD and QRNG hardware not present and not tested, simulated
keys and seeds are test material and are not quantum-secured in
deployment. This is the requirement that moved most today, and it is
still not met: "links live" and "seeds in the roots of trust" are
hardware statements. Remaining steps: Brian rules the protocol naming,
abort threshold, extraction sizing, epsilon policy and status wording
(N-23 to N-27), noting divergences A-04 to A-06; software gaps closed
as commissioned (N-28 to N-31); QKD hardware built and a session run
over a real quantum channel with measured QBER (N-41); QRNG source
characterised behind its interface with health tests live (N-42); seed
delivered into a real SE050 on the fabricated board (N-43);
side-channel threat model and countermeasures tested on device (N-44).
Class: **NEEDS HARDWARE**, with rulings in front of it.

**Requirement 4 — Legal authority recognised in the countries of
operation.** Current state: not done in any country; the checklist is
written (land basis and permission, spectrum, data protection,
liability, export control) and the first-country and own-land-first
decisions are framed for Brian. Today's movement: the checklist was
stated exactly; nothing was filed, sought or granted. Remaining steps:
Brian decides country and order; counsel in each jurisdiction; authority
won country by country (N-51), with the programme timeline and P2/P3
items beside it (N-53). Class: **NEEDS OUTSIDE PROCESS**.

**Requirement 5 — Independent outside audit passed.** Current state:
not done; scope and timing framed — design audit can run before
fabrication, audit of the built system cannot — and the quantum
implementation now stands as a named part of what an auditor would
receive. Today's movement: the quantum gap register and this audit
make the record handed over more complete; no auditor has been engaged
and no finding exists. Remaining steps: Brian decides scope and timing;
auditor independent of the programme engaged; record handed over;
findings published with the design and closed (N-52). Fifth of six, after
legal authority, as the record orders it. Class: **NEEDS OUTSIDE
PROCESS**.

**Requirement 6 — The Master Outline completed in Brian's own words
beyond Act 36.** Current state: Acts 1–256 in ten movements, Act 256 =
ZERO, standing at Act 36 of 256 awaiting Brian's changes; Acts 37–64
await his theatres and scope for the re-cut, the campaign engine being
built; Acts 185–256 stand as a proposal awaiting his word. Today's
movement: none — nothing in today's documents writes an act, and
nothing should. Remaining step: Brian's words, act by act, as he gives
them (N-54). Class: **NEEDS BRIAN'S WORDS**.

### The climb in one view

| # | Requirement | State after today | Class of the remaining step |
|---|---|---|---|
| 1 | Boards fabricated, T-01 to T-12 run and passed | Designed, not fabricated; protocols ready, pass lines completed as proposals | NEEDS HARDWARE |
| 2 | Transport chosen, nodes deployed in 24 regions | Fixed as proposal (UDP 50255), prototyped; nothing deployed | PROPOSAL, then NEEDS HARDWARE |
| 3 | Quantum amendment implemented and under test | Software implemented and tested against simulation; no quantum hardware | NEEDS HARDWARE |
| 4 | Legal authority recognised | Checklist written; nothing sought or granted | NEEDS OUTSIDE PROCESS |
| 5 | Independent outside audit passed | Framed; no auditor engaged | NEEDS OUTSIDE PROCESS |
| 6 | Master Outline completed beyond Act 36 | Standing at Act 36, awaiting Brian's words | NEEDS BRIAN'S WORDS |

Honest close: today made the lattice package passable on paper in the
exact sense Brian asked for — every threshold stated or proposed,
every formula written, the quantum software built and tested against
simulation, every open item owned by a named ruling, a bench, a
process, or Brian's own words. It is not built, not fabricated, not
deployed, and Tron level remains the goal at the top of his scale,
not a status held today.

---

*Part A of the lattice completion pass, 2026-12-10. Register: 54 rows
(N-01 to N-54) — 10 done by this pass, 24 proposals awaiting Brian's
ruling, 15 needs hardware, 3 needs outside process, 2 needs Brian's
words. Audit: 18 inconsistencies or divergences listed (A-01 to A-18),
15 groups checked clean (C-01 to C-15). No record original edited, no
code touched, no monetary figure quoted.*

# APPENDIX B — SOFTWARE GAPS, INTEGRATION, BATTERY RUN

# 255 LATTICE COMPLETION PASS — PART B: SOFTWARE GAPS, INTEGRATION, BATTERIES

Brian Joseph Durgin · Open source — MIT licence · © Brian Durgin 2026
Built 2026-12-10. Code in `part_b/` beside this report; originals
(`lattice_ai/`, `lattice_quantum/`,
`lattice_open_items_prototype_2026-12-10/`) read-only throughout and
unmodified — batteries were run from identical copies in
`battery_run/` precisely so their results files would not be
rewritten in place, and every import of an original in the new code
runs with bytecode writing disabled.

## Honest status, stated plainly

Everything below is software against a **simulated** quantum channel
and a **simulated** entropy source, over an in-memory bus because
the sandbox refuses real UDP loopback (measured again in this pass:
`PermissionError(1, 'Operation not permitted')` on send). Physical
QKD/QRNG hardware is not present and not tested; simulated keys and
seeds are test material, not quantum-secured in deployment. What
this pass closes is the software side of gaps G4, G5, G6 and G10
from `LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md`, replaces the
transport signature stand-in with real ML-DSA-87, adds the
AES-256-GCM confidentiality layer, and proves the whole chain
end to end in simulation. One earlier claim does **not** survive
recomputation and is corrected in §3: the 192-bit cost of
ε = 2⁻¹²⁸.

## 1. G4 closed — SP 800-90B confidence adjustment (`part_b/entropy90b.py`)

Method: the SP 800-90B §6.3.1 most-common-value estimator exactly.
With L samples and p̂ the frequency of the most common value, the
99%-confidence upper bound on that probability (z = 2.576) is

    p_u = min(1, p̂ + 2.576 · √(p̂(1−p̂)/(L−1))),   H = −log₂(p_u)

per sample. `condition_to_seed_90b` applies the original gates —
128-bit floor, 256 + 64 = 320-bit extraction requirement, SHAKE256
conditioning — to the adjusted estimate instead of the point
estimate. Positive controls both ways (tests E01–E05):

| Source | Unadjusted | Adjusted | Verdict |
|---|---|---|---|
| Reference source, 256 samples | 1,386 bits | 1,123 bits | accepted, seed issued |
| 90%-biased, 64 samples | 61 bits | 36 bits | refused at the 128-bit floor, floor named |
| Stuck source, 256 samples | 0 | 0 | refused |
| Borderline constructed sample, 64 samples | exactly 320 bits | 225 bits | old gate accepts, adjusted gate refuses |

The borderline row is the adjustment doing its job: a short sample
that only just passes on the point estimate cannot prove a
full-strength seed at 99% confidence. The per-sample penalty
shrinks with sample length as it should: 1.03 bits/sample at
L = 256, 0.60 at L = 4,096, on the same reference source.

## 2. G5 closed — LDPC reconciliation (`part_b/ldpc.py`)

Syndrome reconciliation: Alice discloses s = H·x (m bits, the whole
leakage), Bob recovers the error pattern from H·e = s ⊕ H·y by
sum-product belief propagation. The code is irregular — variable
degrees 2/3/7/16 at 35/35/20/10% — built by a PEG-lite greedy
construction avoiding 4-cycles, from a shared seed so H itself is
never disclosed. Degree profile and decoder were chosen by
measurement: regular degree-3 and three other irregular profiles,
and min-sum decoding, all failed to decode at f = 1.15–1.20 where
this combination succeeds. Leakage efficiency
f = leak / (n·h(Q)), n = 8,949 (the documented session key length),
3 trials per point, full log in `part_b/ldpc_measurements.txt`:

| Q | LDPC at f = 1.15 | Cascade-lite f (mean of 3) |
|---|---|---|
| 0.01 | 0/3 converged | 1.31 |
| 0.02 | 1/3 | 1.27 |
| 0.03 | 1/3 | 1.59 |
| 0.05 | **3/3, f = 1.150** | 1.52 |
| 0.08 | 3/3, f = 1.150 | 1.73 |
| 0.10 | 2/3 | 1.81 |

The G5 pass criterion — leak within 1.2 × n·h(Q) at Q = 0.05 — is
met: f = 1.150, 3/3 converged, leak 2,948 bits against Cascade-lite
4,086 bits (f = 1.594) on identical strings (tests L01, L02).
Stated plainly, the weakness is at low QBER: there the code rate is
near 1, check degree is very high, and this LDPC family needs a
larger f to decode reliably. The measured reliability schedule
(`f_schedule`) is f = 1.80 at Q ≤ 0.015, 1.35 at Q ≤ 0.04, 1.15 at
Q ≤ 0.09, 1.25 above (each point 3/3 converged at n = 8,949;
adaptive wrapper tested at Q = 0.02/0.05/0.08, test L03). A
production build would use blind/rate-adaptive syndrome disclosure
and larger blocks, where f ≈ 1.1 across the range is the known
result; at this block size the honest numbers are the table above.
LDPC is not yet wired into `run_bb84` — that changes the original,
which this pass does not touch; it is a one-line substitution of
`cascade_lite` when Brian rules it in.

## 3. G6 closed — exact finite-key bound (`part_b/finite_key.py`), and a correction

Formula used, terms named. N_sift sifted bits, m disclosed as the
parameter-estimation sample with k errors observed, n = N_sift − m
key bits, leak_EC bits disclosed in reconciliation, composable
ε_total split three ways (ε_pe = ε_cor = ε_pa = ε_total/3):

    l = floor( n·(1 − h(Q_up))          phase-error entropy term
               − leak_EC                reconciliation leakage
               − log₂(2/ε_cor)          correctness term
               − 2·log₂(1/(2ε_pa)) )    privacy-amplification term
                                        (leftover-hash lemma)

Q_up is exact, no normal approximation: the largest total error
count K in the N_sift bits such that observing k or fewer errors in
a random m-sample still has probability above ε_pe under the exact
hypergeometric distribution (sampling without replacement, tail
summed in log space); Q_up = (K − k)/n.

**Correction to the earlier claim.** "ε = 2⁻¹²⁸ costs exactly 192
bits per session" is true only of the simplified margin
s = 2·log₂(1/ε) with the QBER bound held fixed. In the exact bound
the parameter-estimation term also tightens as ε shrinks, and at
the documented session sizes that term dominates:

| Session | Simplified l | Exact l, ε=2⁻³² | Exact l, ε=2⁻¹²⁸ | Exact ε cost (bits) |
|---|---|---|---|---|
| N=20,000, Q=0.0080, leak 1,122 | 6,422 (at 2⁻³²) | 5,387 (Q_up 0.0443) | 2,768 (Q_up 0.1174) | **2,619 bits, not 192** |
| N=40,000, Q=0.0545, leak ≈8,735* | 1,883 (at 2⁻³²) | 976 | **0 — no key** (Q_up 0.1523) | session too small |
| N=2,000,000, Q=0.01, LDPC leak f=1.15 | — | — | rate 0.794 vs asymptotic r = 1−2h(Q) = 0.838 | finite-size gap 0.044 |

*Leak estimated from measured Cascade-lite f = 1.59 at that QBER;
the original document does not state this session's leak, so the
assumption is named here rather than hidden.

So at 20,000-signal sessions the 128-bit level is attainable but
costs about 2,619 bits of key, roughly half the exact key length —
not the cheap 192 bits previously stated. At 5% noise and 40,000
signals it is not attainable at all under the exact bound. The
remedies are larger blocks (the third row shows the finite rate
closing on the asymptotic rate 1 − 2h(Q)), a larger estimation
sample fraction, and LDPC leakage in place of Cascade-lite. The
policy recommendation stands — run at ε = 2⁻¹²⁸ — but its cost
must be quoted from the exact bound at the chosen block size. The
exact bound is implemented and tested (F01–F04) but, like LDPC,
not yet wired into `run_bb84`; the integration test below therefore
still draws its key length from the original simplified formula,
stated plainly there.

## 4. G10 closed — enrolment path (`part_b/enrolment.py`)

QRNG-custodied seed (health tests, then the §1 adjusted entropy
gate) → ML-DSA-87 keypair derived in `SeedCustody` → enrolment
packet (principal, address, anchor, public key, fingerprint) with
two signatures: the enrollee's own, as proof of possession, and the
anchor gateway's countersignature → verification against the anchor
registry (anchors are Brian's 8/16/96/168/216/246 from
`addressing.py`). Tested (N01–N06): clean enrolment accepted at
address 16 under anchor 8; tampered packet refused; wrong anchor
(42, not an anchor address) refused; countersignature by an
impostor key refused; re-enrolment of an address under a different
key refused; degraded source issues no identity at all. This is the
operational path the quantum amendment's authentication assumption
needed; it does not replace the council 7-of-11 enrolment act of
record.

## 5. Transport hardening (`part_b/transport_mldsa.py`, `part_b/aes_gcm.py`)

The SHA-256 signature stand-in is gone. Envelopes carry real
ML-DSA-87 signatures (4,627 bytes, vendored dilithium-py — the same
library and calling pattern as `qkd.py` and `identity.py`) over the
digest of the canonical body, verified against the **enrolled**
public key of the claimed source, so a forged source address fails
even with a valid signature from another key. Envelope semantics
and refusal order are the prototype's, unchanged, so the two are
directly comparable: order → signed receipt, TTL expiry, route
withdrawal and reintegration, replay refusal, broadcast
origination restricted to the backbone source (prototype rule
kept), tamper refusal (tests T01–T07).

Confidentiality, named in the transport proposal but not
prototyped before, is now implemented: payload AES-256-GCM
encrypted under the 32-byte link key, header fields as associated
data, nonce derived from (source, sequence) so it never repeats
under one key while sequence numbers never repeat. Neither
PyCryptodome nor the cryptography package is installed here, so
`aes_gcm.py` is a compact pure-Python AES-256-GCM (FIPS 197 +
SP 800-38D), verified against the FIPS 197 block example and the
NIST GCM zero vector, tamper refused by tag (A01, A02, T08). It is
not constant-time and claims no side-channel resistance; on the
gateway board this belongs in hardware or a vetted library.

Real UDP loopback was attempted again and the sandbox still
refuses it (`PermissionError` on send, test T09). The node code is
identical over sockets and over the in-memory bus; only delivery
differs. Port 50255 remains the proposal of record, untested on a
real socket in this environment.

## 6. Integration test, end to end (`part_b/integration.py`, tests I01–I06)

One run, every stage the real code: QRNG seed custody → ML-DSA-87
identities for the Command (8) and Monitoring (16) gateways →
enrolment verified → BB84 session between the enrolled gateways
(ML-DSA-87-authenticated classical channel, ε = 2⁻¹²⁸; QBER
0.0080, 6,251 secret bits by the original simplified length
formula — see §3 for what the exact bound would give at this size)
→ identical 32-byte link key consumed from both key-manager pools →
order envelope AES-256-GCM encrypted under that key and ML-DSA-87
signed → receiving gateway decrypts, verifies, and puts the order
to the Eight Laws law engine (`lattice_ai`, read-only) → verdict
**ALLOW** → signed, encrypted receipt returned (hop 16, verdict
carried) → verdict in the hash-chained ledger, chain verifies.

Variants in the same run: a law-breaking order (declared plant
harm, no three-axis pass) with perfect cryptography is **DENIED by
Law 1** — the law engine, not the transport, is the cage; a
tampered ciphertext byte is refused at signature verification and
never reaches the law engine; an intercept-resend eavesdropper
drives QBER to 0.2578, the session aborts, no key is deposited, and
an encrypted send without key material refuses rather than sending
in the clear. No key, no order.

## 7. Full battery run — exact counts

Run 2026-12-10 from identical copies in `battery_run/` (log:
`battery_run/batteries.log`); originals untouched. The run was
interrupted once by a service restart during the routing battery
and resumed from there; every battery below ran to completion with
exit code 0. Nothing failed; nothing was fixed in the originals
because nothing needed fixing.

| Battery | Result |
|---|---|
| lattice_ai addressing_battery.py | 18/18 |
| lattice_ai battery.py (law-engine cage) | 16/16 |
| lattice_ai freight_battery.py | 10/10 |
| lattice_ai verifier_battery.py | 8/8 |
| lattice_ai council_battery.py | 5/5 |
| lattice_ai campaign_battery.py | 8/8 |
| lattice_ai routing_battery.py | 8/8 |
| **lattice_ai total** | **73/73** (55/55 excluding addressing — the claimed regression figure checks out exactly) |
| lattice_quantum quantum_battery.py | 23/23 |
| prototype test_transport_prototype.py | 7/7 |
| prototype test_node_prototype.py | 11/11 |
| **Part B new battery** (`part_b/test_part_b.py`, log beside it) | **35/35** (E01–E05, L01–L03, F01–F04, A01–A02, N01–N06, T01–T09, I01–I06) |
| **Grand total** | **149/149** |

## 8. What remains open, honestly

- **Hardware** (unchanged): QKD source/detectors/channel, QRNG
  physical source, SE050 custody, gateway board fabrication and
  T-01…T-12. Every quantum claim here is a software-logic claim
  until then.
- **Wiring decisions for Brian**: LDPC and the exact finite-key
  bound are implemented beside `run_bb84`, not inside it, because
  this pass does not modify originals. Ruling them in changes
  session key lengths (§3) and should be done with the exact-bound
  numbers in view, including block size and sample fraction.
- **ε policy**: ε = 2⁻¹²⁸ as default still recommended, at its true
  exact-bound cost in bits, which argues for larger sessions.
- **UDP**: port 50255 untested on a real socket in this sandbox;
  the envelope code path is socket-ready and bus-tested.
- **AES-GCM implementation**: correct against published vectors,
  not constant-time; production belongs in hardware/a vetted
  library.
- **Key storage at rest** (G11) and **independent review** (G13)
  untouched by this pass, as is every ruling-class item (G1, G7,
  G12).

Files: `part_b/entropy90b.py`, `part_b/ldpc.py`,
`part_b/finite_key.py`, `part_b/enrolment.py`,
`part_b/transport_mldsa.py`, `part_b/aes_gcm.py`,
`part_b/integration.py`, `part_b/test_part_b.py` (+ log),
`part_b/ldpc_measurements.txt`, `battery_run/` (copies, runner,
log).

# APPENDIX C — RECORD-CHANGE PACKAGE (ready to apply, not applied)

# THE 255 LATTICE — RECORD-CHANGE PACKAGE (READY TO APPLY, NOT APPLIED)

**Brian Joseph Durgin · 10 December 2026 · Open source**
Lattice code: MIT. Documents: CC BY 4.0. Designs: CERN-OHL-S v2.
No monetary figures appear in this document.

## Standing rule

Nothing in this package is in the record until Brian rules. No record
file has been edited to make it. Each item gives: the one-line ruling
Brian says yes to; the files touched; the current text quoted verbatim
(with file and line context, verified by reading and searching the
files on 2026-12-10); the exact replacement text, ready to paste; and
the downstream tests, sheets and PDFs that then need re-issue.

Sources for the proposals, quoted for their exact wording:
`~/workspace/your_files/LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md`
(proposals R-1 to R-6, gaps G-1 to G-5) and
`~/workspace/your_files/LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md`
(quantum software, gaps G1 to G14, draft status wording in its §6).

Two honest mismatches between the sources are flagged where they bite,
not smoothed over: the operational QBER abort (8% proposed in the
open-items document §6.3; 0.11 implemented in `lattice_quantum/qkd.py`)
and the two different epsilons (QRNG extraction epsilon 2^-32 in the
open-items document §6.4; QKD finite-key epsilon 2^-128 proposed as
default in the quantum implementation document §3). Item 5 keeps them
as separate quantities with separate names.

Paths below are shortened after first use. `your_files/` means
`~/workspace/your_files/`. Line numbers are as the files stood on
2026-12-10.

---

## ITEM 1 — R-1: T-11 MISSED-PROOF THRESHOLD = 20

**RULING:** "The T-11 threshold is 20 consecutive missed proofs; a
replayed, non-advancing or absent-chain proof is untrusted on first
presentation; re-trust only by pathway re-arm."

**FILES TOUCHED:**
`your_files/GATEWAY_BENCH_STANDARD.md` (BS-GW-1: §B7 finding F-5,
§B8 is untouched by this item, §11 register O-6, §12 summary, Annex A
T-11); `your_files/GATEWAY_BOARD_PACKAGE.md` §11 T-11;
`your_files/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md` Part 8
item 3. Sheets: none state the threshold (checked the 2026-12-10
global, galactic and Tron sheets by eye; they state only that T-01 to
T-12 are written, none run), so no sheet text changes for this item.

### 1a. BS-GW-1 Annex A, T-11 protocol (the binding edit)

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, lines 792–813):

> ### T-11 — Heartbeat integrity
>
> - **Property proved:** a silent gateway, and a replayed proof,
>   are both declared untrusted by the receiving side.
> - **Equipment:** a receiving gateway or host running the
>   receiving-side check; clock fault-injection (a means of
>   suppressing the unit's ticks); a recorded heartbeat proof for
>   replay.
> - **Setup:** the pair exchanging heartbeats normally; confirm
>   the receiving side trusts the unit.
> - **Stimulus:** first, suppress ticks (clock fault injection).
>   Separately, replay the recorded heartbeat proof. Separately,
>   present a bare 1 kHz toggle with no proof chain.
> - **Measurement:** the receiving side's trust decision in each
>   case, and the number of missed proofs at which it is made.
> - **Pass:** the receiving side declares the gateway untrusted in
>   all three cases. **Threshold TO BE FIXED (finding F-5):** the
>   missed-proof count at which the declaration must occur is not
>   stated as a number anywhere in the package. This protocol
>   cannot be passed or failed until that number is set in the
>   firmware definition (register O-6); the measured count is
>   recorded either way.

REPLACEMENT TEXT (paste over the whole T-11 block above):

> ### T-11 — Heartbeat integrity
>
> - **Property proved:** a silent gateway, and a replayed proof,
>   are both declared untrusted by the receiving side.
> - **Equipment:** a receiving gateway or host running the
>   receiving-side check; clock fault-injection (a means of
>   suppressing the unit's ticks); a recorded heartbeat proof for
>   replay.
> - **Setup:** the pair exchanging heartbeats normally; confirm
>   the receiving side trusts the unit.
> - **Stimulus:** first, suppress ticks (clock fault injection).
>   Separately, replay the recorded heartbeat proof. Separately,
>   present a bare 1 kHz toggle with no proof chain.
> - **Measurement:** the receiving side's trust decision in each
>   case, and the number of missed proofs at which it is made.
> - **Pass:** the silent gateway is declared untrusted at exactly
>   the **20th consecutive missed proof** (Brian's ruling,
>   2026-12-10; detection 10 ms at the 500 µs tick, 39.5 ms with
>   the modelled all-stop, inside the 50 ms hard limit). A
>   replayed, non-advancing or absent-chain proof — including the
>   bare 1 kHz toggle — is declared untrusted **on first
>   presentation**, with no count. The measured count is recorded
>   either way. After an untrusted declaration, trust returns
>   only through pathway re-arm, never automatically on the next
>   good proof.

### 1b. BS-GW-1 §B7, finding F-5

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, lines 437–459, abridged
only at the marked join; the F-5 bullet itself is complete):

> **Result:** 12 of 12 protocols are complete and executable as
> written in Annex A. Two thresholds rest on DESIGN allowances and
> are flagged in their protocols: the per-hop allowance inside
> T-02's 29.5 ms model (the 50 ms hard limit is the binding
> threshold), and the secure-element deletion allowance inside
> T-03's 524.82 ms model (the 1,000 ms hard limit binds). One gap
> was found:
>
> - **F-5 (threshold not stated).** T-11 (heartbeat integrity)
>   requires the receiving side to declare the gateway untrusted
>   "at the missed-proof threshold" — but no package figure states
>   how many missed proofs that is. Until the firmware definition
>   fixes the number, T-11 can be run but cannot be passed or
>   failed. Annex A records the protocol with the threshold marked
>   TO BE FIXED, and the register carries it as O-6. This is the
>   one place where the package's test set is not yet fully
>   executable, and it is a definition, not a discovery: it can be
>   closed on paper the moment the number is chosen.
>
> **Verdict: PASS WITH FINDING** (F-5). Readiness is not passage:
> no T-series test has been run, and this standard does not claim
> any has. The tests themselves are register item O-2.

REPLACEMENT TEXT:

> **Result:** 12 of 12 protocols are complete and executable as
> written in Annex A. Two thresholds rest on DESIGN allowances and
> are flagged in their protocols: the per-hop allowance inside
> T-02's 29.5 ms model (the 50 ms hard limit is the binding
> threshold), and the secure-element deletion allowance inside
> T-03's 524.82 ms model (the 1,000 ms hard limit binds). The one
> gap found by the first issue of this standard is closed:
>
> - **F-5 (threshold not stated) — CLOSED by Brian's ruling,
>   2026-12-10.** T-11 (heartbeat integrity) required the
>   receiving side to declare the gateway untrusted "at the
>   missed-proof threshold", but no package figure stated how
>   many missed proofs that was. The threshold is now fixed at
>   **20 consecutive missed proofs** (10 ms at the 500 µs tick);
>   a replayed, non-advancing or absent-chain proof is declared
>   untrusted on first presentation; re-trust is by pathway
>   re-arm only. Annex A T-11 carries the number, and register
>   item O-6 is closed.
>
> **Verdict: PASS.** Readiness is not passage: no T-series test
> has been run, and this standard does not claim any has. The
> tests themselves are register item O-2.

### 1c. BS-GW-1 §11 register, O-6 line

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, line 539):

> | O-6 | T-11's missed-proof threshold: the number of missed heartbeat proofs at which a gateway is declared untrusted (finding F-5) | a firmware definition — Brian's to set |

REPLACEMENT TEXT:

> | O-6 | T-11's missed-proof threshold (finding F-5) — **CLOSED 2026-12-10**: 20 consecutive missed proofs; replay or absent chain untrusted on first presentation; re-trust by pathway re-arm only | closed by Brian's ruling; firmware definition to carry the number |

### 1d. BS-GW-1 §12 summary, B7 row and findings list

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, line 566 and lines
575–576):

> | B7 | Are T-01 to T-12 ready to run the day hardware exists? | PASS WITH FINDING (F-5) |
>
> **F-5** T-11's missed-proof threshold is nowhere stated as a
> number.

REPLACEMENT TEXT:

> | B7 | Are T-01 to T-12 ready to run the day hardware exists? | PASS (F-5 closed 2026-12-10) |
>
> **F-5** T-11's missed-proof threshold was nowhere stated as a
> number; closed 2026-12-10 at 20 consecutive missed proofs,
> replay untrusted on first presentation.

Note for whoever applies it: the B1 and B8 rows still read PASS WITH
FINDING for their own findings; only the B7 row changes here.

### 1e. Board package §11, T-11

CURRENT TEXT (`GATEWAY_BOARD_PACKAGE.md`, lines 615–619; the file in
`your_files/` is a link to
`~/workspace/goals/global-plant-life-protection-system-255-units/files/GATEWAY_BOARD_PACKAGE.md`):

> - **T-11 - Heartbeat integrity.** Suppress ticks (clock fault
>   injection) and, separately, replay a recorded heartbeat proof.
>   Pass: the receiving side declares the gateway untrusted at the
>   missed-proof threshold in both cases; a bare 1 kHz toggle without
>   the valid SHA-256 proof chain is rejected.

REPLACEMENT TEXT:

> - **T-11 - Heartbeat integrity.** Suppress ticks (clock fault
>   injection) and, separately, replay a recorded heartbeat proof.
>   Pass: the receiving side declares the gateway untrusted at
>   exactly the 20th consecutive missed proof (Brian's ruling,
>   2026-12-10); a replayed proof, and a bare 1 kHz toggle without
>   the valid SHA-256 proof chain, are declared untrusted on first
>   presentation. Re-trust is by pathway re-arm only.

### 1f. Formulas document, Part 8, Brian's decisions item 3

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
389–391):

> 3. **T-11 missed-proof threshold** — the number of missed heartbeat proofs at
>    which a gateway is declared untrusted is nowhere stated (BS-GW-1 finding
>    F-5). T-11 can be run but cannot be passed until the number is fixed.

REPLACEMENT TEXT:

> 3. **T-11 missed-proof threshold — CLOSED 2026-12-10.** Brian ruled
>    20 consecutive missed proofs; a replayed or absent-chain proof is
>    untrusted on first presentation; re-trust by pathway re-arm only
>    (BS-GW-1 finding F-5 closed, register O-6 closed).

**DOWNSTREAM:** firmware definition must carry the constant 20 (no
firmware exists yet; this is a definition to write into the build, not
a code edit today). No sheet re-issue. The board package PDF then lags
further (Item 7). T-11 becomes passable on paper; it still needs
hardware to run (O-1, O-2 unchanged).

---

## ITEM 2 — R-2: T-09 PASS LINE COMPLETED (JUNCTION BOUND + CABINET RISE)

**RULING:** "T-09 passes only with inferred junction temperature at
or below 88.3 °C plus recorded instrument uncertainty, never above
125 °C, and cabinet internal air rise at or below 6 K."

**FILES TOUCHED:** `your_files/GATEWAY_BENCH_STANDARD.md` Annex A
T-09; `your_files/GATEWAY_BOARD_PACKAGE.md` §11 T-09. The thresholds
themselves already exist in BS-GW-1 §1 and need no edit — verified:
line 70, `| N-11 | MCU junction temperature | at or below 125 deg C
limit; design point 88.3 deg C at 45 deg C internal air |` and line
71, `| N-12 | Cabinet internal rise | at or below 6 K design
allowance; computed rise 2.91 K |`. Sheets: none state the T-09 pass
line; no sheet change.

### 2a. BS-GW-1 Annex A, T-09

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, lines 753–771):

> ### T-09 — Thermal soak
>
> - **Property proved:** the cabinet's thermal design point holds
>   under worst-case load, and the thermal protection path reads
>   truly.
> - **Equipment:** thermal chamber set to the 45 deg C
>   internal-equivalent condition; the worst-case load set of the
>   power budget (package Section 8) applied by load banks and the
>   cabinet's own loads; thermocouples on the MCU case and in the
>   internal air; a reference thermometer for the RTD channels.
> - **Setup:** all worst-case loads applied; chamber at condition;
>   RTD channels fitted with their sensors in the chamber air.
> - **Stimulus:** soak for 4 hours.
> - **Measurement:** any thermal trip; MCU case temperature against
>   the design prediction; each RTD channel against the reference.
> - **Pass:** no thermal trip in 4 hours; MCU case temperature
>   consistent with a junction temperature at or below the
>   **88.3 deg C design prediction** plus the recorded instrument
>   uncertainty (prediction COMPUTED from DATASHEET theta-JA);
>   RTD channels read within their **0.5 deg C class** (DATASHEET)
>   of the reference.

REPLACEMENT TEXT:

> ### T-09 — Thermal soak
>
> - **Property proved:** the cabinet's thermal design point holds
>   under worst-case load, and the thermal protection path reads
>   truly.
> - **Equipment:** thermal chamber set to the 45 deg C
>   internal-equivalent condition; the worst-case load set of the
>   power budget (package Section 8) applied by load banks and the
>   cabinet's own loads; thermocouples on the MCU case and in the
>   internal air; a reference thermometer for the RTD channels.
> - **Setup:** all worst-case loads applied; chamber at condition;
>   RTD channels fitted with their sensors in the chamber air.
> - **Stimulus:** soak for 4 hours.
> - **Measurement:** any thermal trip; MCU case temperature against
>   the design prediction; internal air temperature against chamber
>   ambient; each RTD channel against the reference.
> - **Pass:** no thermal trip in 4 hours; inferred junction
>   temperature at or below the **88.3 deg C design prediction**
>   plus the recorded instrument uncertainty, and in no case above
>   the **125 deg C limit** (N-11; prediction COMPUTED from
>   DATASHEET theta-JA); cabinet internal air rise above chamber
>   ambient at or below **6 K** over the soak (N-12); RTD channels
>   read within their **0.5 deg C class** (DATASHEET) of the
>   reference. The chamber condition is the internal air 45 deg C
>   equivalent, as the equipment line states.

### 2b. Board package §11, T-09

CURRENT TEXT (`GATEWAY_BOARD_PACKAGE.md`, lines 608–612):

> - **T-09 - Thermal soak.** Chamber at 45 deg C internal-equivalent,
>   all worst-case loads of Section 8 applied for 4 h. Pass: no
>   thermal trip; MCU case temperature consistent with TJ at or below
>   88.3 deg C design prediction plus measurement tolerance; RTD
>   channels (Law 3 thermal path) read within their 0.5 deg C class.

REPLACEMENT TEXT:

> - **T-09 - Thermal soak.** Chamber at 45 deg C internal-equivalent,
>   all worst-case loads of Section 8 applied for 4 h. Pass: no
>   thermal trip; inferred TJ at or below 88.3 deg C design
>   prediction plus the recorded instrument uncertainty, and never
>   above the 125 deg C limit; cabinet internal air rise above
>   chamber ambient at or below 6 K; RTD channels (Law 3 thermal
>   path) read within their 0.5 deg C class.

**DOWNSTREAM:** with Items 1 and 2 both ruled, all twelve Annex A
protocols are fully stated (the open-items document §2 audit: 10 of
12 as written, T-09 partial, T-11 the gap). No threshold figure
changes. Board package PDF lags (Item 7). Estimate E-4 (convection
coefficient) still settles only on hardware; see Item 10.

---

## ITEM 3 — R-4: TRANSPORT FIXED — UDP PORT 50255, SIGNED ENVELOPES, AES-256-GCM

**RULING:** "Transport is UDP, port 50255, carrying the lattice's own
signed envelopes, confidentiality by AES-256-GCM under link keys."

Proposal wording in the source (open-items document §4): "FIXED AS
PROPOSAL: the lattice data link is UDP, port 50255, carrying the
lattice's own signed envelopes." and "Brian's confirming ruling, one
line: 'Transport is UDP, port 50255.'"

**FILES TOUCHED:**
`your_files/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md` (§1.6, §2.3,
§3.4, §4.4, §6 item 2, §7 item 1);
`your_files/LATTICE_COMMANDS_SHEET.md` Part 4 item B;
`your_files/GATEWAY_BENCH_STANDARD.md` (§B8 transport bullet, §11
register O-4, §11 path line);
`your_files/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md` Part 8
item 1 and the climb line; `~/workspace/lattice_ai/addressing.py`
docstring (described in 3g, not applied here);
`your_files/GATEWAY_BOARD_PACKAGE.md` — checked: it states no
transport or port (search found only the heartbeat data-link line,
DO-03, and service/debug ports), so no board-package edit follows;
the transport paragraph, if Brian wants one there, is a new insertion,
not a replacement, and is given as 3h. Sheets: global, galactic and
Tron 2026-12-10 sheets (3i).

### 3a. Deployment notes §1.6 (the main edit)

CURRENT TEXT (`LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md`, lines
141–160):

> ### 1.6 Transport — the honest gap
>
> **The design fixes no transport and no port.** The reference build runs
> the whole lattice in one process; per the spec, "the protocols
> (attestation, severance, pathway) are written as message flows so they
> can be lifted onto real transports unchanged" — but no socket, protocol
> or port number is named anywhere in the code or the spec, and the
> routing module states it directly: "the semantics are real, the
> transport is modelled in-process."
>
> Therefore:
>
> - **Choosing the wire transport** (for example TCP or UDP sockets, or a
>   message bus) **and its port is a deployment decision that has not yet
>   been made.** These notes do not invent one.
> - Until that decision is made and recorded, every platform's firewall
>   posture below is the same: **no inbound lattice port is opened**,
>   because none exists yet. When the transport is chosen, exactly one
>   documented port gets opened, on the record, and these notes should be
>   revised in the same act.

REPLACEMENT TEXT:

> ### 1.6 Transport — UDP, port 50255 (Brian's ruling, 2026-12-10)
>
> **The lattice data link is UDP, port 50255, carrying the lattice's
> own signed envelopes** (Brian's ruling, 2026-12-10). Port 50255
> sits in the dynamic/private range (49152–65535), which IANA does
> not assign, and ends in 255, the lattice's broadcast number. One
> port carries the whole lattice — orders, receipts, heartbeat
> proofs, enrolment and ledger anchors — distinguished by envelope
> kind, not by port. Confidentiality is AES-256-GCM under link keys
> (QKD-refreshed when quantum hardware exists, council-provisioned
> until then; see the quantum amendment). Replay defence is the
> per-sender sequence number inside the signed envelope;
> fragmentation is at the envelope layer. The all-stop does not
> depend on this link: the hardware STOP pair remains the binding
> path, and no datagram queue can delay it.
>
> The reference build still runs the whole lattice in one process,
> and the routing module still states it directly: "the semantics
> are real, the transport is modelled in-process." The ruling fixes
> the wire the semantics lift onto; the multi-host split itself
> remains to be built and bench-tested, and these notes do not claim
> it proven.
>
> Therefore:
>
> - **Exactly one documented port is opened, on the record:** inbound
>   UDP 50255, only to lattice hosts, on every platform below.
> - The envelope flow — order, hop receipt, replay refusal, TTL
>   expiry, tamper refusal, withdrawn-route refusal, broadcast
>   restriction — is prototyped and tested 7/7 over an in-memory
>   datagram bus with UDP semantics (the build machine's sandbox
>   refuses UDP socket sends; the real-socket path is the same code
>   with delivery swapped, and the signature field in the prototype
>   is a stand-in for ML-DSA-87). The built board's network stack is
>   settled by bench test T-02, not by the prototype.

### 3b. Deployment notes §2.3, Linux firewall

CURRENT TEXT (lines 224–238):

> ### 2.3 Firewall
>
> With no transport port fixed (§1.6), the correct posture is default-deny
> inbound with nothing lattice-specific opened. On a host using `ufw`:
>
> ```
> sudo ufw default deny incoming
> sudo ufw status verbose
> ```
>
> On a host using `nftables` directly, the equivalent is a drop policy on
> the input chain of the `inet filter` table. When the transport decision
> is made, one rule is added for the one chosen port, restricted to the
> lattice's own hosts where the deployment allows it.

REPLACEMENT TEXT:

> ### 2.3 Firewall
>
> Default-deny inbound, with exactly one lattice opening: UDP 50255
> (§1.6), restricted to lattice hosts. On a host using `ufw`:
>
> ```
> sudo ufw default deny incoming
> sudo ufw allow proto udp from <lattice-host> to any port 50255
> sudo ufw status verbose
> ```
>
> On a host using `nftables` directly, the equivalent is a drop policy on
> the input chain of the `inet filter` table, with one accept rule for
> UDP 50255 from the lattice's own hosts where the deployment allows it.

### 3c. Deployment notes §3.4, Windows firewall

CURRENT TEXT (lines 298–306):

> ### 3.4 Firewall
>
> Windows Defender Firewall: leave the inbound default (block) as it is.
> No lattice rule is created until the transport decision (§1.6) names a
> port; at that point a single inbound rule, scoped to that port and to
> the lattice hosts' addresses, is created — for example with
> `New-NetFirewallRule` in an elevated PowerShell — and recorded in these
> notes' revision.

REPLACEMENT TEXT:

> ### 3.4 Firewall
>
> Windows Defender Firewall: leave the inbound default (block) as it is,
> and create a single inbound rule for UDP 50255 (§1.6), scoped to the
> lattice hosts' addresses — for example with `New-NetFirewallRule` in
> an elevated PowerShell — recorded in these notes' revision.

### 3d. Deployment notes §4.4, macOS firewall

CURRENT TEXT (lines 390–398):

> macOS ships two relevant layers: the Application Firewall
> (`/usr/libexec/ApplicationFirewall/socketfilterfw`) and the `pf` packet
> filter. With no transport port fixed (§1.6), neither gets a
> lattice-specific opening: the Application Firewall stays in its default
> posture for unsigned inbound services, and no `pf` rule is added. When
> the transport is chosen, the opening is made in `pf` (a single pass rule
> for the one port, anchored and recorded), which is the layer that can
> scope by source address.

REPLACEMENT TEXT:

> macOS ships two relevant layers: the Application Firewall
> (`/usr/libexec/ApplicationFirewall/socketfilterfw`) and the `pf` packet
> filter. The Application Firewall stays in its default posture for
> unsigned inbound services. The one lattice opening, UDP 50255 (§1.6),
> is made in `pf` — a single pass rule for the port, scoped by source
> address to lattice hosts, anchored and recorded — which is the layer
> that can scope by source address.

(The heading line above this paragraph is unchanged.)

### 3e. Deployment notes §6 item 2 and §7 item 1

CURRENT TEXT (§6, lines 491–495):

> 2. **One-machine reference.** The verified stack runs the 255 nodes in
>    one process. Splitting nodes across real hosts is precisely the
>    transport step that has not been taken (§1.6); these notes prepare
>    the hosts, they do not claim the split is proven.

REPLACEMENT TEXT:

> 2. **One-machine reference.** The verified stack runs the 255 nodes in
>    one process. The transport is fixed by ruling — UDP 50255 (§1.6) —
>    but splitting nodes across real hosts has not yet been built or
>    bench-tested; these notes prepare the hosts, they do not claim the
>    split is proven.

CURRENT TEXT (§7, lines 508–511):

> 1. **Transport and port.** No wire transport or port is fixed anywhere
>    in the code or spec (§1.6). This is the single largest deployment
>    decision outstanding; the network semantics are ready for it.

REPLACEMENT TEXT:

> 1. **Transport and port — FIXED 2026-12-10.** UDP, port 50255,
>    signed envelopes, AES-256-GCM under link keys (§1.6). What remains
>    open is the build: the multi-host split and its bench proof.

### 3f. Commands sheet Part 4 item B; BS-GW-1 transport lines; formulas Part 8

CURRENT TEXT (`LATTICE_COMMANDS_SHEET.md`, lines 238–241):

> **B. TRANSPORT AND PORT — OPEN.** No transport or port is fixed anywhere in
> the code or the specification. The routing is modelled in process; no inbound
> port is opened. Settling the transport is Brian's decision, still to be made,
> and the new addressing module deliberately chooses none.

REPLACEMENT TEXT:

> **B. TRANSPORT AND PORT — FIXED (Brian's ruling, 2026-12-10).** The
> lattice data link is UDP, port 50255, carrying the lattice's own signed
> envelopes, confidentiality by AES-256-GCM under link keys. Exactly one
> inbound port is opened, to lattice hosts only. The routing is still
> modelled in process in the reference build; the multi-host split is to
> be built and bench-tested. The hardware STOP pair remains the binding
> all-stop path and does not depend on this link.

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, lines 519–520):

> - **Transport:** no transport or port is fixed anywhere in the
>   code or the package. That is Brian's decision, register O-4.

REPLACEMENT TEXT:

> - **Transport:** fixed by Brian's ruling, 2026-12-10 — UDP, port
>   50255, signed envelopes, AES-256-GCM under link keys (register
>   O-4 closed). The board's network stack is still unbuilt and
>   untested; T-02 settles the real hop.

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, line 537):

> | O-4 | Transport and port choice for the lattice data link | **Brian's decision** |

REPLACEMENT TEXT:

> | O-4 | Transport and port for the lattice data link — **CLOSED 2026-12-10**: UDP 50255, signed envelopes, AES-256-GCM under link keys | closed by Brian's ruling; multi-host build and T-02 remain |

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, lines 547–550):

> **Path from here, as the sheets already state it:** fabricate and
> bench-test (O-1, O-2) → settle transport and deploy (O-4) → legal
> authority per country (O-7) → independent outside audit (O-8).

REPLACEMENT TEXT:

> **Path from here, as the sheets already state it:** fabricate and
> bench-test (O-1, O-2) → deploy on the fixed transport, UDP 50255
> (O-4, closed 2026-12-10) → legal authority per country (O-7) →
> independent outside audit (O-8).

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
385–387):

> 1. **Transport and port** — no transport or port is fixed anywhere in code or
>    specification; routing is modelled in process. Closes when Brian chooses.
>    The single largest deployment decision outstanding.

REPLACEMENT TEXT:

> 1. **Transport and port — CLOSED 2026-12-10.** Brian ruled UDP, port
>    50255, signed envelopes, AES-256-GCM under link keys. Routing is
>    still modelled in process in the reference build; the multi-host
>    split remains to be built and bench-tested.

### 3g. `lattice_ai/addressing.py` — described, not applied

CURRENT TEXT (`~/workspace/lattice_ai/addressing.py`, docstring,
lines 54–56):

> TRANSPORT: none is fixed here, by design. No transport or port is
> chosen in this module; that decision is Brian's and is still open
> (see the commands sheet's still-to-do section).

CHANGE NEEDED (on Brian's ruling, as a code edit with its battery
re-run): replace those three docstring lines with:

> TRANSPORT: fixed by Brian's ruling, 2026-12-10 — UDP, port 50255,
> signed envelopes, AES-256-GCM under link keys. This module still
> chooses no transport in code; it carries addressing only (see the
> commands sheet, Part 4 item B).

No function changes. The addressing battery (18/18) is unaffected in
behaviour, but it is re-run as the regression check, as on
2026-12-07.

### 3h. Board package — optional new insertion (no current text)

The board package states no transport, so nothing there is replaced.
If Brian wants the ruling in the package, insert after the DO-03
heartbeat row's section (Section 5 interface table; DO-03 is line
268) a new paragraph:

> **Data link (Brian's ruling, 2026-12-10).** The lattice data link
> is UDP, port 50255, carrying the lattice's own signed envelopes,
> confidentiality by AES-256-GCM under link keys. Heartbeat proofs
> (DO-03) ride the same port. The hardware STOP pair remains the
> binding all-stop path and never depends on this link.

### 3i. Sheets (PNGs — text change stated, images not edited)

Read from the sheet images themselves on 2026-12-10:

- `global_lattice_white_sheet_2026-12-10.png`, §5 HONEST STATUS,
  current line: "Transport and port not fixed — open. The 255 droids
  are not built: a design, not a deployed fleet."
  Replacement line: "Transport fixed by ruling: UDP 50255, signed
  envelopes. The 255 droids are not built: a design, not a deployed
  fleet." The path line below it ("Path upward: fabricate +
  bench-test → transport and deploy → legal authority per country →
  outside audit.") becomes "Path upward: fabricate + bench-test →
  deploy on UDP 50255 → legal authority per country → outside
  audit."
- `galactic_lattice_white_sheet_2026-12-10.png`, §5 HONEST STATUS,
  current line: "Designed, not built: the gateway board — not
  fabricated; bench tests T-01 to T-12 written, none run; transport
  and port not yet fixed."
  Replacement line: "Designed, not built: the gateway board — not
  fabricated; bench tests T-01 to T-12 written, none run; transport
  fixed by ruling, UDP 50255, multi-host split not yet built."
- `tron_level_white_sheet_2026-12-10.png`, §5 HONEST STATUS TODAY,
  current line: "Transport choice (requirement 2): Brian's decision,
  still open."
  Replacement line: "Transport (requirement 2): fixed by ruling, UDP
  50255; nodes not yet deployed across the 24 regions." Requirement 2
  itself in §3 ("2. Transport chosen, and nodes deployed across all
  24 regions.") does not change: choosing is done, deploying is not.
- The older sheets (`lattice_255_white_sheet.png`,
  `gateway_board_white_sheet.png`, `lattice_commands_white_sheet*.png`)
  predate the ruling and carry their own dates; they are superseded,
  not re-issued, unless Brian orders a fresh set.

**DOWNSTREAM:** deployment notes re-issued as above; firewall rules
become real instructions (one UDP 50255 rule per platform);
`addressing.py` docstring edit plus battery re-run; quantum gap G9
("Transport interaction undefined") moves from Brian's-ruling to
software-wiring (Item 5); three 2026-12-10 sheets re-rendered with
the lines in 3i. No figure, law, address or test threshold moves.

---

## ITEM 4 — R-3: 128–255 NAMED THE UPPER MONITORING BAND

**RULING:** "128 to 255 is the Upper Monitoring band."

Source wording (open-items document §3.6, G-2): "128 to 255 is the
Upper Monitoring band." The proposal is the single band, not the
128–192 / 192–255 halves; if Brian wants halves, that is a second
line in the same ruling and the replacement texts below take one
added sentence each.

Boundary care, stated once for whoever applies it: shared boundaries
belong to the band below (128 is the top of 64–128 Monitoring, as
`addressing.py` already codes it). So in code the new band is
addresses 129–255, named for the 128–256 doubling step. The sheet
wording "128–255" and the code range 129–255 are the same band under
the existing boundary rule, exactly as "16–32 Monitoring" is coded
17–32 today.

**FILES TOUCHED:** `your_files/LATTICE_COMMANDS_SHEET.md` (Part 2
doubling bands, Part 4 item A);
`your_files/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md` (§2.3,
Part 8 gap G-2); `~/workspace/lattice_ai/addressing.py` and
`addressing_battery.py` (described in 4d, not applied); sheets
global, galactic, Tron (4e).

### 4a. Commands sheet, Part 2 doubling bands

CURRENT TEXT (`LATTICE_COMMANDS_SHEET.md`, lines 107–114):

> **The Doubling Bands — 8–16, 16–32, 32–64, 64–128 (Brian's ruling,
> 2026-12-07).** Over the coded subnets, Brian's addressing runs in doubling
> bands, each band twice the width of the one before: 8–16 is Command and
> Control; 16–32, 32–64 and 64–128 are Monitoring. Stated plainly, so the sheet
> stays honest: the reference code (`identity.py`) still carries the earlier
> ranges — Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration
> 166–215, Protection 216–245, Science 246–255 — and will until Brian orders a
> recode. The bands are his ruling over the map; they do not rewrite the code.

REPLACEMENT TEXT:

> **The Doubling Bands — 8–16, 16–32, 32–64, 64–128, 128–255 (Brian's
> rulings, 2026-12-07 and 2026-12-10).** Over the coded subnets, Brian's
> addressing runs in doubling bands, each band twice the width of the one
> before: 8–16 is Command and Control; 16–32, 32–64 and 64–128 are
> Monitoring; and 128–255, the final doubling step (128–256 in the chain,
> closing at the broadcast address), is the **Upper Monitoring band**
> (Brian's ruling, 2026-12-10). A shared boundary belongs to the band
> below it, so 128 itself is the top of 64–128 Monitoring and the Upper
> Monitoring band holds addresses 129–255. Stated plainly, so the sheet
> stays honest: the reference code (`identity.py`) still carries the earlier
> ranges — Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration
> 166–215, Protection 216–245, Science 246–255 — and will until Brian orders a
> recode. The bands are his ruling over the map; they do not rewrite the code.

### 4b. Commands sheet, Part 4 item A

CURRENT TEXT (`LATTICE_COMMANDS_SHEET.md`, lines 223–227, first
sentences of item A):

> **A. THE ADDRESSING RECODE — DONE (2026-12-07).** The addressing on this sheet
> now lives in code. A new module, `addressing.py`, carries the bands (8–16
> Command and Control; 16–32, 32–64 and 64–128 Monitoring), the six gateway
> subnets exactly as tabled in Part 2, the baseline as the loop address
> 127.0.0.1, the wrap 256 = ZERO, and the units per block.

REPLACEMENT TEXT:

> **A. THE ADDRESSING RECODE — DONE (2026-12-07; Upper Monitoring band
> added 2026-12-10).** The addressing on this sheet now lives in code. A
> new module, `addressing.py`, carries the bands (8–16 Command and
> Control; 16–32, 32–64 and 64–128 Monitoring; 128–255 Upper Monitoring,
> Brian's ruling of 2026-12-10), the six gateway subnets exactly as
> tabled in Part 2, the baseline as the loop address 127.0.0.1, the wrap
> 256 = ZERO, and the units per block.

(The battery counts in the sentences after this are updated when the
code edit in 4d is applied and re-run; until then the sheet must not
claim the new band is in code. Apply 4b only together with 4d, or
change "added" to "ruled, code edit to follow".)

### 4c. Formulas document §2.3 and gap G-2

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
132–146):

> ### 2.3 Command and Control and the doubling bands (Brian's ruling, 2026-12-07)
>
> ```
> band widths: 8, 16, 32, 64   —   width(k+1) = 2 × width(k)
> 8–16 Command and Control · 16–32 Monitoring · 32–64 Monitoring · 64–128 Monitoring
> chain: 2, 4, 8, 16, 32, 64, 128, 256   —   each term twice the last (2^1 … 2^8)
> ```
>
> A shared boundary address belongs to the band below it (16 is the top of
> Command and Control). Stated plainly: the bands are Brian's ruling over the
> map; the coded layer ranges of §2.1 stand beside them, and `addressing.py`
> carries both without rewriting `identity.py` or `routing.py`. Note 64 is
> **not** the first command-code address — Command starts at 8; 64 sits inside
> Monitoring (clarified by Brian, 2026-12-07). Addresses above 128 carry no band
> name Brian has given — an unnamed region, not an error (Part 8, item G-2).

REPLACEMENT TEXT:

> ### 2.3 Command and Control and the doubling bands (Brian's rulings, 2026-12-07 and 2026-12-10)
>
> ```
> band widths: 8, 16, 32, 64, 128   —   width(k+1) = 2 × width(k)
> 8–16 Command and Control · 16–32 Monitoring · 32–64 Monitoring · 64–128 Monitoring · 128–255 Upper Monitoring
> chain: 2, 4, 8, 16, 32, 64, 128, 256   —   each term twice the last (2^1 … 2^8)
> ```
>
> A shared boundary address belongs to the band below it (16 is the top of
> Command and Control; 128 is the top of 64–128 Monitoring, so the Upper
> Monitoring band holds addresses 129–255). Stated plainly: the bands are
> Brian's ruling over the map; the coded layer ranges of §2.1 stand beside
> them, and `addressing.py` carries both without rewriting `identity.py` or
> `routing.py`. Note 64 is **not** the first command-code address — Command
> starts at 8; 64 sits inside Monitoring (clarified by Brian, 2026-12-07).
> The 128–255 Upper Monitoring band completes the doubling chain in one
> final step (Brian's ruling, 2026-12-10; Part 8, item G-2 closed).

CURRENT TEXT (same file, lines 432–433):

> - **G-2.** Band names above address 128: Brian has named none.

REPLACEMENT TEXT:

> - **G-2 — CLOSED 2026-12-10.** Band above address 128 named by Brian's
>   ruling: 128–255 is the Upper Monitoring band (addresses 129–255 under
>   the shared-boundary rule).

### 4d. `addressing.py` and its battery — described, not applied

CURRENT TEXT (`~/workspace/lattice_ai/addressing.py`, docstring lines
17–28):

> THE BANDS (Brian's rulings, 2026-12-07). The map from 8 steps in
> doubling bands, each twice the width of the one before:
>
>   8-16    Command and Control
>   16-32   Monitoring
>   32-64   Monitoring
>   64-128  Monitoring
>
> Shared boundary addresses belong to the band BELOW them (16 is the
> top of Command and Control; 32, 64 and 128 are the tops of their
> monitoring bands). Addresses 1-7 sit below the first band (the Eight
> Laws are commands 0-7 on the sheet); addresses above 128 carry no
> band name Brian has given.

CURRENT TEXT (same file, lines 65–74):

> BANDS = [
>     ("command_and_control", 8, 16),
>     ("monitoring",          16, 32),
>     ("monitoring",          32, 64),
>     ("monitoring",          64, 128),
> ]

CURRENT TEXT (same file, lines 87–89):

> def band_widths():
>     """Band widths in order: the doubling sequence 8, 16, 32, 64."""
>     return [hi - lo for _name, lo, hi in BANDS]

CHANGE NEEDED (on Brian's ruling, as a code edit): add
`("upper_monitoring", 128, 255)` as the fifth BANDS entry — with the
existing bottom-up `band_of` check, address 128 still resolves to
`monitoring` (top of the band below) and 129–255 resolve to
`upper_monitoring`, which is the boundary rule already coded; update
the docstring band list to add `128-255 Upper Monitoring (Brian's
ruling, 2026-12-10)` and delete the sentence "addresses above 128
carry no band name Brian has given"; `band_widths()` then returns
[8, 16, 32, 64, 127] — note the last width reads 127, not 128,
because the plane ends at the broadcast address 255, not at 256; the
docstring "the doubling sequence 8, 16, 32, 64" becomes "8, 16, 32,
64 and a final 127, closing at the broadcast address". Battery
changes in `addressing_battery.py`: A07 currently asserts (lines
49–50) `A.band_of(129) is None and A.band_of(255) is None` under the
label "no band name given past 128" — that check is rewritten to
assert `band_of(129) == "upper_monitoring"` and
`band_of(255) == "upper_monitoring"`; A08 asserts widths
`[8, 16, 32, 64]` — rewritten to `[8, 16, 32, 64, 127]`. Every other
check stands. Battery count stays 18 unless Brian orders new checks;
the commands sheet counts in 4b are then re-stated from the re-run.

### 4e. Sheets (PNGs — text change stated, images not edited)

All three 2026-12-10 sheets carry the same band line, read from the
images: "Addresses 8–16: COMMAND AND CONTROL. Monitoring in doubling
bands: 16–32 / 32–64 / 64–128."
(`global_lattice_white_sheet_2026-12-10.png` §4;
`galactic_lattice_white_sheet_2026-12-10.png` §2;
`tron_level_white_sheet_2026-12-10.png` §2.)
Replacement line on each: "Addresses 8–16: COMMAND AND CONTROL.
Monitoring in doubling bands: 16–32 / 32–64 / 64–128 / 128–255 Upper
Monitoring." The commands white sheets
(`lattice_commands_white_sheet*.png`, 2026-12-07/08) show the bands
without the new name and are superseded by a re-render only if Brian
orders one.

**DOWNSTREAM:** `addressing.py` edit plus battery rewrite (A07, A08)
and full regression re-run; commands sheet and formulas document as
above; three sheets re-rendered. No address, layer range, gateway or
unit count moves — the band is a name over the existing map.

---

## ITEM 5 — R-6: QUANTUM AMENDMENT — PROTOCOL, THRESHOLDS, STATUS WORDING

**RULING:** "The quantum amendment names decoy-state BB84; sessions
abort above 8% QBER; QKD finite-key epsilon defaults to 2^-128; no
seed is accepted below 128 bits of estimated min-entropy; and the
status wording says software implemented and tested against a
simulated channel, hardware pending."

**FILES TOUCHED:** `your_files/LATTICE_QUANTUM_AMENDMENT.md` (new
sections 1a, 2a, 3 and a replaced Status section);
`your_files/LATTICE_COMMANDS_SHEET.md` Part 4 item E;
`your_files/GATEWAY_BENCH_STANDARD.md` (§B8 quantum bullet, §11
register O-9); `your_files/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`
(Part 7 quantum paragraph, Part 8 item 8);
`~/workspace/lattice_quantum/qkd.py` (described in 5f, not applied);
sheets global, galactic, Tron (5g, including Tron requirement 3).

### 5a. Amendment §1 — QKD section gains the protocol

CURRENT TEXT (`LATTICE_QUANTUM_AMENDMENT.md`, lines 9–15):

> ## 1. Quantum Key Distribution (QKD) — gateway links
>
> - Gateway-to-gateway and backbone links gain quantum channels for key exchange.
> - Eavesdropping on a quantum channel disturbs it, so interception of the link is detectable rather than silent.
> - QKD supplies link keys only. It does not replace ML-DSA-87: identity, enrolment, and signing stay ML-DSA per FIPS 204, exactly as in the design of record.

REPLACEMENT TEXT (the three bullets stand; the protocol bullets are
added after them):

> ## 1. Quantum Key Distribution (QKD) — gateway links
>
> - Gateway-to-gateway and backbone links gain quantum channels for key exchange.
> - Eavesdropping on a quantum channel disturbs it, so interception of the link is detectable rather than silent.
> - QKD supplies link keys only. It does not replace ML-DSA-87: identity, enrolment, and signing stay ML-DSA per FIPS 204, exactly as in the design of record.
> - **Protocol (Brian's ruling, 2026-12-10): decoy-state BB84** —
>   prepare-and-measure, with decoy intensities closing the
>   photon-number-splitting attack on practical sources. Bases are
>   compared over the classical channel, which is authenticated with
>   ML-DSA-87 signatures; only matching-basis events are kept.
> - **Operational abort threshold (Brian's ruling, 2026-12-10): a
>   session aborts, and the event is ledgered, when the estimated
>   quantum bit error rate (QBER) is above 8%.** The theory limit is
>   11.0% (the secret fraction 1 − 2h2(Q) reaches zero there);
>   8% leaves room for finite-key effects, error-correction
>   inefficiency and estimation error. An abort never degrades
>   silently into a weak key.
> - **Finite-key security parameter (Brian's ruling, 2026-12-10):
>   epsilon = 2^-128 by default.** The margin term
>   s = 2·log2(1/epsilon) is then 256 bits per session; measured in
>   the software battery, the 128-bit level costs 192 bits of key
>   per session against epsilon = 2^-32.
> - Link keys refresh AES-256-GCM confidentiality on the data link
>   (UDP 50255, Item 3 of the record-change package). Key exhaustion
>   or a QBER abort falls back to no confidentiality upgrade and a
>   ledgered alarm — never to a weaker silent mode, and never
>   touching the signed-envelope authentication, which does not
>   depend on QKD.

### 5b. Amendment §2 — QRNG section gains the entropy floor

CURRENT TEXT (`LATTICE_QUANTUM_AMENDMENT.md`, lines 17–23):

> ## 2. Quantum Random Number Generation (QRNG) — the root of trust
>
> - The 32-byte seed from which ML-DSA keypairs are derived is to be sourced from a quantum random number generator: true quantum randomness, not an algorithm.
> - The QRNG replaces, or where a build keeps both sources, augments, the algorithmic randomness at seed generation — the single point where every key in the lattice begins.
> - On the gateway board, the seed custodied by the SE050 secure element is the seed this amendment covers.

REPLACEMENT TEXT (bullets stand; floor bullets added):

> ## 2. Quantum Random Number Generation (QRNG) — the root of trust
>
> - The 32-byte seed from which ML-DSA keypairs are derived is to be sourced from a quantum random number generator: true quantum randomness, not an algorithm.
> - The QRNG replaces, or where a build keeps both sources, augments, the algorithmic randomness at seed generation — the single point where every key in the lattice begins.
> - On the gateway board, the seed custodied by the SE050 secure element is the seed this amendment covers.
> - **Min-entropy floor (Brian's ruling, 2026-12-10): no seed is
>   accepted unless the estimated min-entropy behind it is at least
>   128 bits**, proven by health tests and entropy estimation before
>   acceptance. A source that fails its health tests, or falls below
>   the floor, stops seeding keys — loudly, on the ledger.
> - Extraction is sized by min-entropy, not by raw length: raw bits
>   required = (256 + 64) / H_min for a 256-bit seed with a 64-bit
>   security margin (extractor epsilon 2^-32), where
>   H_min = −log2(p_max) for the source's most likely raw outcome.
>   The seed passes through a vetted hash-based extractor before
>   custody. (This extractor epsilon is a different quantity from
>   the QKD finite-key epsilon in §1; the two are not to be
>   conflated.)

### 5c. Amendment Status section — replaced wording

CURRENT TEXT (`LATTICE_QUANTUM_AMENDMENT.md`, lines 31–37, end of
file; the "What quantum does not do here" section above it is
unchanged):

> ## Status
>
> - DESIGN ADDITION by Brian's order, 2026-12-07. Not implemented in the code (~/workspace/lattice_ai/) and not tested.
> - The existing test record — Cage Tests 16/16, Freight Cage 10/10, Verifier 8/8, Network 8/8, Council 5/5, Campaign 8/8, Red Team Campaign 19/19 — predates this amendment and does not cover it.
> - The gateway board remains a design package only: not fabricated; the T-series bench tests T-01 to T-12 are written and none has been run.

REPLACEMENT TEXT (refined from the draft in the quantum
implementation document §6; the honesty is kept, the protocol and
thresholds of 5a/5b are named):

> ## Status
>
> - DESIGN ADDITION by Brian's order, 2026-12-07. Protocol and
>   thresholds ruled 2026-12-10: decoy-state BB84, operational abort
>   above 8% QBER, QKD finite-key epsilon 2^-128 by default, QRNG
>   seed acceptance floor 128 bits of estimated min-entropy.
> - **Software implemented and tested 2026-12-10**
>   (`~/workspace/lattice_quantum/`, battery 23/23) **against a
>   simulated quantum channel and a simulated entropy source**:
>   BB84 link keys with an ML-DSA-87-authenticated classical
>   channel, QRNG seed sourcing with health tests and the 128-bit
>   floor, seed delivery to real ML-DSA-87 derivation. The lattice
>   software of record (`~/workspace/lattice_ai/`) is untouched;
>   its addressing battery was re-run read-only as a regression
>   check, 18/18.
> - **Physical QKD/QRNG hardware is not present and has not been
>   tested.** Simulated keys and seeds are test material, not
>   quantum-secured in deployment. The gateway board as designed
>   has no quantum channel and no QRNG part; both are hardware
>   still to be chosen, built and characterised.
> - The existing lattice test record — Cage Tests 16/16, Freight
>   Cage 10/10, Verifier 8/8, Network 8/8, Council 5/5, Campaign
>   8/8, Red Team Campaign 19/19 — predates this amendment and does
>   not cover it; the quantum battery is its own record.
> - The gateway board remains a design package only: not
>   fabricated; the T-series bench tests T-01 to T-12 are written
>   and none has been run. Tron level remains the goal, not a
>   status held today.

### 5d. Commands sheet Part 4 item E

CURRENT TEXT (`LATTICE_COMMANDS_SHEET.md`, lines 251–255):

> **E. THE QUANTUM AMENDMENT — DESIGN ONLY.** Quantum key distribution on the
> gateway and backbone links (link keys only; ML-DSA-87 identity and signing are
> not replaced), and a quantum random number generator sourcing the 32-byte seed
> at the root of trust. A design addition only: not implemented, not tested, and
> the existing test record predates it. The lattice is not a quantum computer.

REPLACEMENT TEXT:

> **E. THE QUANTUM AMENDMENT — SOFTWARE IMPLEMENTED AND TESTED AGAINST A
> SIMULATED CHANNEL; HARDWARE PENDING.** Decoy-state BB84 quantum key
> distribution on the gateway and backbone links (link keys only; ML-DSA-87
> identity and signing are not replaced; sessions abort above 8% QBER;
> finite-key epsilon 2^-128 by default), and a quantum random number
> generator sourcing the 32-byte seed at the root of trust (no seed
> accepted below 128 bits of estimated min-entropy). Software implemented
> and tested 2026-12-10, battery 23/23, against a simulated quantum
> channel and simulated entropy source. Physical QKD/QRNG hardware is not
> present and has not been tested; simulated keys are test material. The
> lattice is not a quantum computer.

### 5e. BS-GW-1 quantum bullet and register O-9; formulas document

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, lines 508–515):

> - **The quantum amendment (Brian's order, 2026-12-07): DESIGN
>   ONLY.** Quantum key distribution for the gateway and backbone
>   link keys, and a quantum random number generator sourcing the
>   32-byte seed at the root of trust, are design additions. They
>   are **not implemented and not tested**; the existing test
>   record predates them. ML-DSA-87 identity and signing are **not**
>   replaced by the amendment — quantum key distribution carries
>   link keys only. The lattice is not a quantum computer.

REPLACEMENT TEXT:

> - **The quantum amendment (Brian's order, 2026-12-07; protocol
>   and thresholds ruled 2026-12-10).** Decoy-state BB84 quantum
>   key distribution for the gateway and backbone link keys (abort
>   above 8% QBER; finite-key epsilon 2^-128 by default), and a
>   quantum random number generator sourcing the 32-byte seed at
>   the root of trust (128-bit min-entropy floor). The software is
>   implemented and tested against a simulated quantum channel and
>   simulated entropy source (battery 23/23, 2026-12-10); the
>   physical hardware is **not present and not tested**, and the
>   board as designed carries no quantum channel or QRNG part.
>   ML-DSA-87 identity and signing are **not** replaced by the
>   amendment — quantum key distribution carries link keys only.
>   The lattice is not a quantum computer.

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, line 542):

> | O-9 | Quantum amendment implementation (quantum key distribution link keys; quantum random seed sourcing) — design only today | hardware and build programme |

REPLACEMENT TEXT:

> | O-9 | Quantum amendment hardware (decoy-state BB84 link keys; QRNG seed sourcing) — software implemented and tested against simulation 2026-12-10; physical channel, detectors and entropy source not present | hardware and build programme |

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
371–374):

> **Quantum amendment (Brian's order, 2026-12-07).** QKD on gateway/backbone
> links (link keys only; ML-DSA-87 identity and signing not replaced) and a QRNG
> sourcing the 32-byte seed at the root of trust. Design addition only: not
> implemented, not tested. The lattice is not a quantum computer.

REPLACEMENT TEXT:

> **Quantum amendment (Brian's order, 2026-12-07; protocol and thresholds
> ruled 2026-12-10).** Decoy-state BB84 QKD on gateway/backbone links
> (link keys only; ML-DSA-87 identity and signing not replaced; abort above
> 8% QBER; epsilon 2^-128 by default) and a QRNG sourcing the 32-byte seed
> at the root of trust (128-bit min-entropy floor). Software implemented and
> tested against a simulated channel, battery 23/23; physical hardware not
> present, not tested. The lattice is not a quantum computer.

CURRENT TEXT (same file, lines 403–404):

> 8. **Quantum amendment implementation** — QKD link keys and QRNG seed sourcing
>    built and tested; today design only.

REPLACEMENT TEXT:

> 8. **Quantum amendment hardware** — decoy-state BB84 link keys and QRNG
>    seed sourcing: software built and tested against simulation; physical
>    quantum channel, detectors and entropy source still to be built and
>    characterised.

### 5f. `lattice_quantum/qkd.py` — described, not applied (the 8% / 11% mismatch)

CURRENT TEXT (`~/workspace/lattice_quantum/qkd.py`, lines 42–43):

> Q_ABORT = 0.11          # implemented abort threshold (BB84 bound ≈ 0.1100)
> SECURITY_MARGIN = 64    # s at the default epsilon (see below)

CHANGE NEEDED (on Brian's ruling): the operational abort becomes
`Q_ABORT = 0.08` with the comment naming Brian's ruling and the 11.0%
theory limit; the default epsilon becomes 2^-128, so the default
margin term s = 256 bits (the battery's Q11 already prices this:
192 bits per session against epsilon 2^-32). Battery consequences to
re-run and re-state: Q02 (intercept-resend, QBER 0.2505) and Q03
(half-signals, QBER 0.1310) still abort; Q10 (5% noise, QBER 0.0545)
still produces a key; a new positive control between 8% and 11% is
needed so the new line is tested from both sides. The QRNG floor
needs no code change: `MIN_SEED_ENTROPY_BITS = 128` is already
implemented (`qrng.py` line 43). Decoy-state naming needs no code
change in simulation — the simulated channel has no photon-number
degree of freedom — but the module docstring must say so plainly, so
"decoy-state" is never read as simulated when it is only named.

### 5g. Sheets, including Tron requirement 3 (PNGs — text stated, images not edited)

- `global_lattice_white_sheet_2026-12-10.png` §5, current line:
  "Quantum amendment (QKD link keys + QRNG 32-byte seed): design
  only, untested. ML-DSA-87 signing not replaced; not a quantum
  computer."
  Replacement: "Quantum amendment (decoy-state BB84 link keys + QRNG
  32-byte seed): software implemented and tested against a simulated
  channel, 23/23; quantum hardware not present. ML-DSA-87 signing
  not replaced; not a quantum computer."
- `galactic_lattice_white_sheet_2026-12-10.png` §5, current line:
  "Design only: the quantum amendment — QKD link keys, QRNG 32-byte
  seed; not implemented or tested; ML-DSA-87 signing not replaced.
  Not a quantum computer."
  Replacement: "Quantum amendment — decoy-state BB84 link keys, QRNG
  32-byte seed: software tested against simulation, 23/23; hardware
  not present; ML-DSA-87 signing not replaced. Not a quantum
  computer."
- `tron_level_white_sheet_2026-12-10.png` §4, current line: "Quantum
  amendment (QKD link keys; QRNG 32-byte seed at root of trust):
  design only, not implemented or tested. ML-DSA-87 not replaced;
  not a quantum computer."
  Replacement: "Quantum amendment (decoy-state BB84 link keys; QRNG
  32-byte seed at root of trust): software implemented and tested
  against a simulated channel, 23/23; hardware not present.
  ML-DSA-87 not replaced; not a quantum computer."
- Tron requirement 3, same sheet §3, current line: "3. The quantum
  amendment implemented — QKD links live, QRNG seeds in the roots of
  trust — and brought under test."
  This requirement does **not** change and is **not** met by the
  software work: it asks for live links and seeds in real roots of
  trust. Replacement wording, only to stop the software status being
  misread as meeting it: "3. The quantum amendment implemented on
  hardware — QKD links live, QRNG seeds in the roots of trust — and
  brought under test. (Software tested against simulation,
  2026-12-10; hardware pending.)"

**DOWNSTREAM:** amendment, commands sheet, BS-GW-1 and formulas
document as above; `qkd.py` abort and epsilon defaults changed with
battery re-run and a new 8–11% control; three sheets re-rendered.
Quantum gaps G1 (protocol unnamed), G7 (epsilon default) and G12
(status wording) in the quantum implementation document close on
this ruling; G9 (transport interaction) becomes software wiring once
Item 3 is also ruled. Hardware gaps G2, G3, G8, G14 stay open.

---

## ITEM 6 — G-1: TOPOLOGY RATIONALE PLACEHOLDER (BRIAN'S OWN WORDS)

**RULING:** either "The split stands as designed" or Brian states
his reason once, recorded verbatim. (Source wording, open-items
document §3.6: '"The split stands as designed" — or his reason,
stated once, recorded verbatim. Intent is not invented here.')

**FILES TOUCHED:** `your_files/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`
§2.1 (insertion point) and Part 8 gap G-1;
`your_files/LATTICE_COMMANDS_SHEET.md` Part 2 units-per-block
paragraph (alternative insertion point — one home only, Brian's
choice; the formulas document is recommended, as it already carries
the gap). No sheet change: the sheets state the topology figures,
not the rationale.

### 6a. Insertion point, formulas document §2.1

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
111–117):

> Terms: **low / high** the first and last address of the layer. How Brian got
> there: the six layers are subnets in the IP sense — each range is a subnet,
> its first address its gateway — and the sizes are the plant-life topology of
> record, **15/80/70/50/30/10** (Part 5). The ranges are coded in `identity.py`
> (`LAYERS`) and the sizes fall out of the ranges; the topology and the ranges
> are the same numbers seen from two sides. **Gap:** the record states the
> 15/80/70/50/30/10 split as the topology of record but carries no derivation of
> why those six numbers and not others (Part 8, item G-1).

REPLACEMENT TEXT (the bracketed placeholder is Brian's words and
nothing else; the arithmetic frame around it is settled fact from
the open-items document §3.1):

> Terms: **low / high** the first and last address of the layer. How Brian got
> there: the six layers are subnets in the IP sense — each range is a subnet,
> its first address its gateway — and the sizes are the plant-life topology of
> record, **15/80/70/50/30/10** (Part 5). The ranges are coded in `identity.py`
> (`LAYERS`) and the sizes fall out of the ranges; the topology and the ranges
> are the same numbers seen from two sides.
>
> **The split, in Brian's words (ruled 2026-12-10):** [BRIAN'S RATIONALE,
> VERBATIM — OR, IF HE SO RULES, THE SINGLE LINE: "The split stands as
> designed."]
>
> The arithmetic frame his words sit in, recomputed 2026-12-10: shares of
> the fleet are Command 5.9%, Monitoring 31.4%, Intervention 27.5%,
> Restoration 19.6%, Protection 11.8%, Science 3.9%. Monitoring and
> Intervention together are 150 of 255 (58.8%) — the watching and acting
> layers dominate. From Monitoring down the sequence strictly decreases
> (80, 70, 50, 30, 10), each layer smaller than the one it watches over;
> Command at 15 sits above the pattern, sized as a command layer. The
> cumulative boundaries 15, 95, 165, 215, 245, 255 are exactly the layer
> range ends. Nothing downstream is strained by the split: every gateway
> /24 holds 253 hosts against a largest layer of 80.

### 6b. Gap G-1 line

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
430–431):

> - **G-1.** The 15/80/70/50/30/10 topology split is of record with no stated
>   derivation of why those numbers.

REPLACEMENT TEXT (once 6a is filled):

> - **G-1 — CLOSED 2026-12-10.** The 15/80/70/50/30/10 topology split
>   stands with Brian's rationale recorded in his words at §2.1 (or, if
>   he so ruled, stands as designed without one).

### 6c. Alternative insertion point, commands sheet (only if Brian prefers it there)

CURRENT TEXT (`LATTICE_COMMANDS_SHEET.md`, lines 159–164):

> **Units per block.** The lattice assigns the units tabled in Part 2 to each
> block: Command 15, Monitoring 80, Intervention 70, Restoration 50, Protection
> 30, Science 10 — 255 units in all, plus the baseline anchor at address 0, the
> 256-count unit plane. The assignment is not the capacity: each /24 subnet has
> room for 253 host addresses (.2–.254), but capacity is not assignment — the
> blocks hold the units counted, not 253 each.

INSERTION (new paragraph immediately after the text above; do not
use both 6a and 6c as the rationale's home — cross-refer instead):

> **Why these numbers, in Brian's words (ruled 2026-12-10):** [BRIAN'S
> RATIONALE, VERBATIM — OR: "The split stands as designed."] Monitoring
> and Intervention together are 150 of 255 units (58.8%); from Monitoring
> down each layer is smaller than the one it watches over.

**DOWNSTREAM:** none mechanical. No figure, range or code changes
either way. If Brian rules "stands as designed", G-1 closes with that
line and the placeholder is deleted, not left hanging.

---

## ITEM 7 — G-5: PACKAGE PDF RE-ISSUE (THREE ROUTES)

**RULING:** one of "Accept the raw PDF", "Typeset it properly", or
"The markdown is the package of record." (Source wording, open-items
document §3.6.)

**FILES TOUCHED:** `GATEWAY_BOARD_PACKAGE.pdf` (and, by the same
route decision, the other lagging PDFs below);
`your_files/GATEWAY_BENCH_STANDARD.md` §11 register O-10 and §12
findings F-1/F-2; `your_files/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`
Part 8 gap G-5.

### 7a. Which PDFs lag — checked on this machine, 2026-12-10

Modification times of the resolved files (the `your_files/` entries
for the board package and the infrastructure document are links into
`~/workspace/goals/global-plant-life-protection-system-255-units/files/`):

| Pair | Markdown | PDF | State |
|---|---|---|---|
| `GATEWAY_BOARD_PACKAGE` | 2026-12-09 04:02 UTC | 2026-11-15 22:05 UTC | **PDF lags by over three weeks** — it predates the F-1/F-2 text repairs (applied 2026-12-08) and every ruling in this package |
| `lattice_ai_infrastructure` | 2026-10-24 23:14 UTC | 2026-10-24 23:14 UTC | in step (PDF 17 seconds after the markdown) |
| `the_255_lattice_everything` | 2026-11-16 19:55 UTC | 2026-11-16 20:10 UTC | in step |
| `TRON_CABINET_REDESIGN` | 2026-11-28 20:26 UTC | 2026-11-28 20:27 UTC | in step |
| `lattice_film_verification` | 2026-11-16 19:54 UTC | 2026-11-16 20:10 UTC | in step |

So exactly one PDF of the five lags: the board package. The other
four agree with their markdown as they stand — but note honestly
that "in step" means in step with November text; none of the five
carries any 2026-12-10 ruling, and none should be re-issued until
Brian has ruled on Items 1–6, or they will lag again the same day.

The repairs themselves are verified in the text: searching the board
package finds "T-02 measures" (line 381) and no "T-04 measures"
remains. BS-GW-1 still carries the repairs as open, which is itself
now stale text (7c).

### 7b. The three routes, with the verified conversion

Route (a), accept a raw-markup PDF. Verified route from the
open-items document §3.5: LibreOffice headless conversion was run in
a scratch copy — 13 pages, both repairs present in the extracted
text — but it "renders markdown markup raw (headings and tables
unformatted), which is not publication quality". Exact command for
that route, run only on Brian's ruling and only after Items 1–2 (and
3h, if taken) are applied to the markdown:

```
cd ~/workspace/goals/global-plant-life-protection-system-255-units/files
libreoffice --headless --convert-to pdf GATEWAY_BOARD_PACKAGE.md
pdftotext GATEWAY_BOARD_PACKAGE.pdf - | grep -n "20th consecutive\|T-02 measures"
```

Route (b), commission a properly typeset re-issue: markdown to a
typeset PDF with headings, tables and the BOM rendered as tables.
No typesetting tool was verified for this in the source documents,
so this package does not name one as verified; the commission is
Brian's, and the check on delivery is the same `pdftotext` search
above plus a page-by-page read against the markdown.

Route (c), retire the PDF: delete or archive
`GATEWAY_BOARD_PACKAGE.pdf` and record the markdown as the package of
record. The `your_files/` link then points at the archived copy or
is removed, so no stale PDF is handed to a reader by mistake.

**Recommendation:** route (b), once, after Brian rules on Items 1–6
— the package is the document a builder or auditor is handed, and a
raw-markup PDF undersells a repaired text; route (c) is the honest
fallback if typesetting is not wanted, and is better than (a),
because a lagging or raw PDF that looks official is worse than no
PDF. Whichever route, re-issue once after the rulings, not before.

### 7c. Stale register text that any route must also fix

CURRENT TEXT (`GATEWAY_BENCH_STANDARD.md`, line 543):

> | O-10 | Package text repairs: the broken Section 13 sentence (F-1) and the "T-04 measures" cross-reference (F-2) | Brian's approval to edit the package |

REPLACEMENT TEXT (repairs were approved and applied 2026-12-08; only
the PDF lag remained):

> | O-10 | Package PDF lag (F-1/F-2 text repairs applied 2026-12-08) — closed by Brian's route ruling, 2026-12-10: [raw PDF accepted / typeset re-issue / markdown is the package of record] | closed on re-issue or retirement |

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
439–440):

> - **G-5.** Package text repairs F-1/F-2 (broken §13 sentence; "T-04 measures"
>   cross-reference) were approved and applied 2026-12-08; the package PDF lags
>   the text until re-issued.

REPLACEMENT TEXT (on completion of the chosen route):

> - **G-5 — CLOSED 2026-12-10.** Package text repairs F-1/F-2 were applied
>   2026-12-08; the package PDF was [re-issued typeset / re-issued raw by
>   Brian's ruling / retired, the markdown being the package of record] on
>   Brian's ruling of 2026-12-10, and agrees with the text.

**DOWNSTREAM:** one PDF re-issued or retired; O-10 and G-5 lines
closed; the other four PDFs untouched unless Brian extends the route
decision to a full re-issue set after the rulings.

---

## ITEM 8 — R-5: SOFTWARE DEPLOYMENT FORMATS ADOPTED

**RULING:** "Adopt the deployment formats: production entry point,
JSON Lines ledger with rotation, no-plaintext-seed key file,
enrolment packet, 90-second clock-offset budget, Python 3.12
minimum."

Source: open-items document §5, prototyped 11/11 in
`~/workspace/lattice_open_items_prototype_2026-12-10/`; the software
of record is untouched. Adopting is a code decision, so most edits
below are to the deployment notes; the code adoption itself is
described, not applied.

**FILES TOUCHED:** `your_files/LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md`
(§1.1, §1.3, §1.4, §7 items 2–7);
`your_files/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md` Part 8
items 10–15; `~/workspace/lattice_ai/` (described in 8f).

### 8a. Python version (§1.1)

CURRENT TEXT (`LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md`, lines
44–50):

> - The stack is **Python 3**, invoked exactly as the README states:
>   `python3 battery.py` runs the Cage Tests (exit 0 if and only if 16/16).
> - The code names **no explicit Python version requirement**. It is
>   developed and battery-verified under **Python 3.12.3** on Linux. It
>   uses `dataclasses` and f-strings, so any Python 3.7 or later satisfies
>   the language features it uses — but 3.12.3 is the only version with a
>   battery record behind it, and a deployer choosing another version
>   should re-run every battery on that version before trusting the node.

REPLACEMENT TEXT:

> - The stack is **Python 3.12 or later** (Brian's ruling,
>   2026-12-10), invoked exactly as the README states:
>   `python3 battery.py` runs the Cage Tests (exit 0 if and only if 16/16).
> - It is developed and battery-verified under **Python 3.12.3** on
>   Linux. A deployer choosing another version at or above the 3.12
>   floor should re-run every battery on that version before trusting
>   the node.

### 8b. Ledger persistence (§1.4)

CURRENT TEXT (lines 119–122):

> - In the reference build the ledger lives in memory for the life of the
>   process. A production deployment that persists it should persist the
>   checkpoint signatures with it — a ledger file without its quorum
>   checkpoints is not self-authenticating. (See Open Items.)

REPLACEMENT TEXT:

> - In the reference build the ledger lives in memory for the life of the
>   process. The production persistence format (Brian's ruling,
>   2026-12-10) is append-only JSON Lines, one entry per line, fsync
>   per append, hash chain verified on load, rotation by file size
>   with archive files named by sequence range and the chain
>   continuing across files. Quorum anchors persist as entries in the
>   same file, so a ledger file carries its own checkpoints — a ledger
>   file without its quorum checkpoints is not self-authenticating.

### 8c. Key persistence (§1.3)

CURRENT TEXT (lines 105–108):

> - **In this reference build, secret keys live in memory only** — they
>   are generated at start-up and never written to disk. The production
>   design keeps them in unit secure elements and the gateway's locked
>   supervisory memory. Section 5 covers what this means for deployment.

REPLACEMENT TEXT:

> - **In this reference build, secret keys live in memory only** — they
>   are generated at start-up and never written to disk. The production
>   design keeps them in unit secure elements and the gateway's locked
>   supervisory memory. Where a file-based deployment is used, the key
>   record format (Brian's ruling, 2026-12-10) carries principal,
>   address, public key and where the seed lives — and refuses to write
>   a plaintext seed unless a development flag is set explicitly. Files
>   are written mode 0600. Section 5 covers what this means for
>   deployment.

### 8d. Enrolment packet and clock budget — new text, insertion points

Neither has current text to replace; both are insertions. After §1.3
(enrolment packet):

> **Cross-host enrolment packet (Brian's ruling, 2026-12-10).** The new
> host presents principal, address, host name, public key (validated at
> 2,592 bytes) and a 16-hex-digit fingerprint of the key for out-of-band
> human comparison. Procedure: host generates its keypair in its secure
> element, presents the packet, a steward compares the fingerprint by a
> second channel, the council signs 7-of-11, and the roster and
> directory update is ledgered.

In §7, replacing items 6 and 7 (see 8e), and as a stated budget
beside the Verifier's freshness window wherever deployment is
described:

> **Clock budget (Brian's ruling, 2026-12-10).** Host offset against the
> site's named NTP source is held within 90 seconds — 10% of the
> Verifier's 900-second freshness window — checked at node start and
> ledgered. Beyond that, sensor intake refuses rather than misjudging
> freshness.

### 8e. Deployment notes §7 items 2–7

CURRENT TEXT (lines 512–530):

> 2. **A production node entry point.** The README documents `battery.py`
>    as the runnable entry. There is no `main` / daemon entry point that
>    stands a single node up and serves; the service examples in §§2–4
>    therefore use `battery.py` as the worked example.
> 3. **A stated Python version requirement.** None exists in the code,
>    README or spec; 3.12.3 is the verified environment, not a stated
>    requirement (§1.1).
> 4. **Ledger persistence format.** The ledger is in-memory in the
>    reference build; no on-disk format, file location or rotation rule
>    is specified for a persisted ledger (§§1.4, 5.3 assume one will be
>    chosen).
> 5. **Key persistence format.** Likewise unspecified — by design intent
>    (secure elements / locked memory in production), but a file-based
>    deployment has no specified format to follow (§5.2).
> 6. **Cross-host enrolment procedure.** The council enrolment act is
>    specified cryptographically; the operational procedure for enrolling
>    a node on a second physical host (who carries what, where) is not
>    written anywhere yet.
> 7. **Time source.** Verifier sensor readings carry a 900-second
>    freshness window, which silently assumes hosts' clocks agree. No
>    time-synchronisation requirement (for example NTP) is stated in the
>    code or spec; a multi-host deployment needs one named.

REPLACEMENT TEXT:

> 2. **A production node entry point — ADOPTED 2026-12-10.** A `main()`
>    with config file, start-up checks (Python version, ledger load and
>    chain verification), node start/stop ledgered, clean exit. It opens
>    no port of its own; the data link is UDP 50255 (§1.6). The service
>    examples in §§2–4 take this entry point in place of `battery.py`.
> 3. **A stated Python version requirement — ADOPTED 2026-12-10.**
>    Python 3.12 or later (§1.1).
> 4. **Ledger persistence format — ADOPTED 2026-12-10.** Append-only JSON
>    Lines with fsync per append, chain verified on load, rotation by
>    size with the chain continuing across files (§1.4).
> 5. **Key persistence format — ADOPTED 2026-12-10.** A record carrying
>    principal, address, public key and seed location, refusing a
>    plaintext seed without an explicit development flag, files mode
>    0600 (§1.3). Production custody stays the secure element.
> 6. **Cross-host enrolment procedure — ADOPTED 2026-12-10.** The
>    enrolment packet and steward fingerprint comparison of §1.3,
>    council signature 7-of-11, update ledgered.
> 7. **Time source — ADOPTED 2026-12-10.** Host offset against the site's
>    named NTP source held within 90 seconds, checked at node start and
>    ledgered; beyond that, sensor intake refuses.
>
> Windows and macOS bench runs remain open: the procedures are written,
> and the first node on each platform is a test node running the full
> battery. That closes on hardware, not on paper.

(The last paragraph carries open item 7 of the source §5, which has
no ruling to give; it is stated so it is not mistaken for closed.
The formulas document Part 8 items 10–15 take the same ADOPTED
wording, item for item; item 16, Windows/macOS bench runs, stands
unchanged.)

### 8f. Code adoption — described, not applied

On Brian's ruling, the prototype shapes move from
`~/workspace/lattice_open_items_prototype_2026-12-10/` into the
software of record as new modules beside the existing ones, the
11/11 prototype tests become a battery in the record, and every
existing battery is re-run in full before the adoption is claimed —
the same discipline as the addressing recode of 2026-12-07. Until
that is done and re-run, the deployment notes must say "adopted by
ruling, code adoption to follow", not "implemented".

**DOWNSTREAM:** deployment notes as above; code adoption with full
regression; service examples in §§2–4 updated to the entry point.
No sheet change (no sheet states these formats).

---

## ITEM 9 — G-3: QUORUM 7-OF-11 DERIVATION ADOPTED INTO THE RECORD

**RULING:** "Adopt the 7-of-11 derivation wording into the record."
(A courtesy ruling, per the source: the gap was missing words, and
the words now exist. No number changes.)

**FILES TOUCHED:** `your_files/LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`
§5.2 and Part 8 gap G-3. Optionally
`your_files/LATTICE_COMMANDS_SHEET.md` Law 2 paragraph (9b).

### 9a. Formulas document §5.2

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
238–246):

> Terms: a **critical action** (and any override of a non-final denial, and
> council enrolment) needs 7 valid quorum signatures; **blocs** are the regional
> groupings of seats (coded A/A/A/B/B/B/C/C/C/D/D — largest bloc 3). How the
> numbers work together: 6 would be a bare majority, passable by two full blocs
> (3 + 3); 7 forces a third bloc into every approval, and any two quorums share
> at least 3 members, so two conflicting approvals cannot both be assembled
> without overlapping signers. **Gap:** the record codes 7 and the bloc cap of 3
> and states the anti-capture rule, but does not carry this derivation in words;
> the arithmetic above is recomputed from the coded values, and the reasoning is
> labelled as such (Part 8, item G-3). Council battery 5/5.

REPLACEMENT TEXT:

> Terms: a **critical action** (and any override of a non-final denial, and
> council enrolment) needs 7 valid quorum signatures; **blocs** are the regional
> groupings of seats (coded A/A/A/B/B/B/C/C/C/D/D — largest bloc 3). Why 7 and
> not 6, adopted into the record by Brian's ruling of 2026-12-10: a bare
> majority of 11 is 6, and 6 approvals can be assembled from two full blocs
> (3 + 3), so a bare majority is capturable by two regional groupings acting
> together. Seven cannot: 7 approvals need at least three different blocs, so
> every critical action carries at least three regions' assent. Any two
> quorums of 7 drawn from 11 share at least 7 + 7 − 11 = 3 members, so two
> conflicting approvals cannot both be assembled without at least three people
> signing both, which the ledger would show; at 6-of-11 the overlap floor is
> 1. The cost, stated honestly: 7-of-11 tolerates 4 absent or refusing
> members where 6-of-11 would tolerate 5 — one member of availability traded
> for the three-bloc and three-overlap guarantees. Possible quorums:
> C(11,7) = 330. Law 0, Law 1 and Binding Precedent 1 denials sit outside
> this entirely: no quorum overrides them at any count. Council battery 5/5.

CURRENT TEXT (same file, lines 433–435):

> - **G-3.** The 7-of-11 quorum and bloc cap of 3 are coded and the anti-capture
>   rule stated; the overlap/bloc arithmetic of §5.2 is recomputed here, not
>   carried in the record in words.

REPLACEMENT TEXT:

> - **G-3 — CLOSED 2026-12-10.** The 7-of-11 derivation is carried in
>   words at §5.2, adopted by Brian's ruling; no number changed.

### 9b. Commands sheet Law 2 (optional, same ruling)

CURRENT TEXT (`LATTICE_COMMANDS_SHEET.md`, lines 39–44):

> **LAW 2 — OBEY AUTHORISED ORDERS (CRYPTOGRAPHIC).** No valid signature, no
> obedience: an unsigned or badly signed order is rejected silently at the unit,
> with no feedback to an attacker. A critical action needs the Global Quorum at
> 7-of-11, and no single bloc may hold more than 3 of the seats in an approval
> set — the anti-capture rule. Authorisation is verified cryptographically
> (ML-DSA-87).

REPLACEMENT TEXT:

> **LAW 2 — OBEY AUTHORISED ORDERS (CRYPTOGRAPHIC).** No valid signature, no
> obedience: an unsigned or badly signed order is rejected silently at the unit,
> with no feedback to an attacker. A critical action needs the Global Quorum at
> 7-of-11, and no single bloc may hold more than 3 of the seats in an approval
> set — the anti-capture rule. Why 7: a bare majority of 6 could be assembled
> from two full blocs (3 + 3); 7 forces a third bloc into every approval, and
> any two quorums of 7 share at least 3 members, so conflicting approvals
> cannot both pass without overlapping signers the ledger would show.
> Authorisation is verified cryptographically (ML-DSA-87).

**DOWNSTREAM:** wording only. No code, test or sheet figure moves.

---

## ITEM 10 — NO RULING ASKED: G-4 BOUNDS, T-02/T-06/T-12 BENCH-RECORD NOTES

These are in the source documents but need either hardware or only a
bench-record convention. They are listed so nothing is silently
dropped; each states why no record edit follows, or the exact small
edit if Brian wants the convention written in.

### 10a. G-4 — hop allowance and convection estimate: no ruling, no edit

Bounds settled on paper (open-items document §3.4): the all-stop
budget breaks at 5.1 ms per hop against the 1.0 ms allowance; the
6 K cabinet allowance breaks at a convection coefficient of
2.66 W/m²K against the 5.5 estimate, with the fouling rule the
tighter line at 5.33. The values settle only when T-02 timestamps
the real hop and T-09 soaks the real cabinet. No ruling can
substitute, and none is asked. The formulas document G-4 line
already says this correctly and stands unchanged:

CURRENT TEXT (`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, lines
436–438), to stand:

> - **G-4.** The 1.0 ms hop allowance and 5.5 W/m²K convection coefficient are
>   design allowance and estimate respectively — first settled by T-02 and T-09
>   on hardware.

### 10b. Bench-record conventions (T-02 repetitions, T-06 margin, T-12 sample)

**RULING (optional, one line):** "Write the bench-record conventions
in: ten T-02 assertions per variant, pass on the worst; T-06 records
its measured margin; the T-12 sample is seeded from the directory
hash."

If ruled, three one-sentence insertions in BS-GW-1 Annex A. The
current pass lines they attach to, verbatim:

- T-02 (`GATEWAY_BENCH_STANDARD.md`, Annex A; the protocol's pass
  line as audited in the open-items document §2): "≤ 29.5 ms model,
  both variants ≤ 50 ms hard limit; hardware pair breaks with no
  data link". Insertion after the pass line: "Ten assertions per
  variant; the pass is judged on the worst reading, and all ten are
  recorded."
- T-06: pass on event ordering (verification completes before rail
  collapse), margin quantified by N-9. Insertion: "The measured
  margin — bank hold-up time against sequence time — is recorded;
  pass remains ordering plus N-9, with no new threshold."
- T-12 (`GATEWAY_BENCH_STANDARD.md`, lines 827–830): "exactly
  **297 principals** enrolled (256 unit-plane + 41 authority);
  directory size on flash **769,824 bytes** (COMPUTED, B2); all 32
  sampled signatures verify." Insertion: "The sample of 32 is
  seeded from the directory hash, so it is reproducible and cannot
  be chosen kindly after the fact." The board package T-12 line
  ("a random sample of 32 principals' signatures verify against the
  directory copies", `GATEWAY_BOARD_PACKAGE.md` lines 621–624)
  takes the same sentence with "random" replaced by the seeding
  rule.

Honest note: the T-02 and T-06 Annex A pass lines are quoted here
from the open-items document §2 audit table, not re-quoted from
Annex A itself; whoever applies 10b must read the two protocols in
full first and attach the sentences to the pass lines as they stand.
The T-12 lines are quoted from the files directly.

**DOWNSTREAM:** bench-record practice only; no threshold moves.

---

## ITEM 11 — OUTSIDE-PROCESS AND HARDWARE ITEMS: NO RECORD EDIT FOLLOWS

Listed from both source documents so the register stays complete.
For each: why no edit is drafted.

- **O-1 fabrication, O-2 bench runs, O-3 ML-DSA-87 benchmark, the
  255 droids** (open-items document §7–§8): hardware. The record
  already states them open correctly in BS-GW-1 §11, the commands
  sheet Part 4 items C and D, and every sheet's honest-status lines.
  No wording change follows from any ruling in this package; the
  lines change when the hardware exists.
- **O-5 tank-plant control box** (open-items document §7): Brian's
  choice between retiring the box into the cabinet as a supervised
  subsystem or keeping it standalone beside it. No edit is drafted
  because the two options write opposite text; when Brian chooses,
  the edit lands in BS-GW-1 register O-5 and the Tron cabinet
  package, and paper can then specify the interface. Current
  register line, verified (`GATEWAY_BENCH_STANDARD.md`, line 538):
  "| O-5 | Brian's existing IP control box at the tank plant: retire
  into the cabinet or stay in service (his October ruling: not to be
  discarded) | **Brian's decision** |" — it stands until he rules.
- **O-7 legal authority, O-8 independent audit** (open-items
  document §7): outside process. Checklists exist in the source;
  no record wording changes until a country is chosen or an auditor
  engaged. Tron requirements 4 and 5 on the Tron sheet stand as
  written.
- **O-11 Tron cabinet open choices**: Brian's decisions in that
  package's Section 10. Untouched by this package.
- **Quantum software gaps G4, G5, G6, G10, G11** (quantum
  implementation document §5: SP 800-90B confidence adjustment,
  LDPC reconciliation, exact finite-key bound, enrolment-path test,
  key storage at rest): closable in software, no ruling needed.
  They are work orders, not record edits; the amendment status
  wording in Item 5 does not claim them closed. G13 (independent
  review) is outside process; G14 (side channels) needs hardware.
  G2, G3, G8 are hardware, covered by Item 5's honest status.

---

## ITEM 12 — CROSS-CHECKS AND WHAT COULD NOT BE LOCATED

**RULING:** none. This item is the package's own audit trail.

- Every CURRENT TEXT block above was read from the file named, at
  the lines named, on 2026-12-10, except: the T-02 and T-06 pass
  lines in Item 10b (quoted from the open-items document §2 audit,
  flagged there), and the sheet lines in Items 3i, 4e and 5g (read
  from the PNG images themselves; PNGs carry no line numbers, so
  section names are given instead).
- The board package states no transport or port: searched for
  transport, port, T-11 and heartbeat; the only data-link statement
  is DO-03 (line 268). Item 3h is therefore an insertion, not a
  replacement, and is marked optional.
- No sheet states the T-11 threshold, the T-09 pass line, or the
  deployment formats; Items 1, 2 and 8 need no sheet re-issue.
  Checked by reading the global, galactic and Tron 2026-12-10
  sheets in full. The formulas sheets
  (`lattice_formulas_white_sheet_1_2026-12-10.png`,
  `lattice_formulas_white_sheet_2_2026-12-10.png`,
  `global_lattice_formulas_sheet_2026-12-10.png`,
  `galactic_lattice_formulas_sheet_2026-12-10.png`,
  `tron_level_formulas_sheet_2026-12-10.png`) were not read line by
  line for this package; if they carry band, transport or quantum
  lines, they take the same replacement lines as Items 3i, 4e and
  5g. That check is owed before any sheet re-render.
- The two epsilon quantities and the 8% / 11% abort mismatch are
  flagged in Items 5b and 5f rather than harmonised silently. If
  Brian rules the operational abort at 11% instead of 8%, Item 5a,
  5d, 5e, 5f and 5g each change that one figure and nothing else.
- British spellings throughout the replacement texts; the quoted
  current texts keep their original spellings exactly, including
  "Enrollment" in the board package T-12 heading and "deg C" /
  "us" forms in the bench standard and board package, which the
  replacements deliberately match so the paste does not fight the
  surrounding file.
- Application order, if Brian rules the set: Items 1 and 2 (bench
  standard and board package together), then 3, 4 and 5 (each with
  its code or sheet downstream), then 6 (his words), 8 and 9, and
  Item 7 last, so the PDF is re-issued once, carrying every ruling.

*Nothing in this package is in the record until Brian rules. No
record file was edited to produce it.*

# APPENDIX D — REVISED EDITIONS SUMMARY

# PART D — REVISED EDITIONS OF THE GAPPED LATTICE PAPERWORK

**255 lattice completion pass, 2026-12-10.** Brian's order: *"If there's
gaps that need to be rewritten, go ahead and rewrite them to figure out
the rest of my paperwork."* Four complete revised documents, written
beside their untouched originals in `~/workspace/your_files/`. Each
carries a header block (title; "Rev B, 2026-12-10, rewritten under
Brian's order; original untouched; awaits Brian's ruling to become the
record"), a change log at the top listing every change against the
original, and honest status lines. **None of the four is of record
until Brian rules**; he authorised the rewriting and reviews before
anything becomes of record or posts. No monetary figures anywhere.
British spellings throughout (zeroize kept as the term of record).

Sources worked from: `LATTICE_OPEN_ITEMS_WORKED_2026-12-10.md`,
`LATTICE_QUANTUM_IMPLEMENTATION_2026-12-10.md`,
`LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`, and the four
originals. The sibling worker's `part_c_record_changes.md` did not
exist when this work started; it appeared during the pass and was
checked afterwards for consistency — the numbers, names and ruling
lines agree (20 consecutive missed proofs; replay untrusted on first
presentation; re-trust by pathway re-arm; UDP port 50255 signed
envelopes AES-256-GCM; 128–255 Upper Monitoring; decoy-state BB84,
8% operational QBER abort, ε = 2⁻¹²⁸). One deliberate difference of
framing: part C writes its diffs as closures by Brian's ruling,
whereas these Rev B documents state throughout that they **await
Brian's final ruling to become the record**, per this part's brief.
The bench, deployment and commands revisions were built by scripted,
asserted edits on copies of the originals, so everything outside the
change logs is carried over faithfully; the quantum amendment is a
full rewrite with the founding ruling quoted verbatim.

## The four revisions

### 1. `GATEWAY_BENCH_STANDARD_RevB_2026-12-10.md` — 984 lines, 51,956 bytes (original 849 lines, 43,223 bytes)

BS-GW-1 Rev B. **7 change-log entries:**

1. T-11 threshold written in (new requirement N-17; Section 9; Annex A
   T-11 protocol in full): 20 consecutive missed proofs, 10 ms
   detection at the 500 µs tick, 39.5 ms detection plus modelled
   all-stop against the 50 ms hard limit (10.5 ms margin); replayed /
   non-advancing / bare-toggle proof untrusted on first presentation;
   re-trust by pathway re-arm only, bench confirms a good proof alone
   does not restore trust; honest note that the proof is a liveness
   and integrity chain, not an authentication, with the keyed-hash
   option named as Brian's to order.
2. T-09 pass line completed: cabinet internal air rise ≤ 6 K over the
   soak (N-12, previously untested by the soaking protocol); inferred
   T_j ≤ 88.3 °C plus recorded instrument uncertainty, never above
   125 °C; chamber condition stated as 45 °C internal-air equivalent.
3. Finding F-5 and register O-6 closed in text (Sections 9, 11, 12).
4. Pass-criteria statement: 12/12 protocols executable on paper, none
   run (Sections 9, 12, Annex A preamble); B7 verdict now PASS.
5. Bench-record completions from the pass-criteria audit: T-02 ten
   assertions per variant, pass on the worst reading; T-06 measured
   hold-up margin recorded; T-12 sample of 32 seeded from the
   directory hash.
6. Zeroize rounding footnote: printed components sum to 524.83 ms;
   figure of record stays 524.82 ms. No figure altered — all-stop
   model 29.5 ms and every other threshold stand as Rev A stated.
7. Rev B cross-reference notes at the B8 quantum/transport lines and
   register O-4/O-9 pointing to the companion Rev Bs; version/footer
   updated.

### 2. `LATTICE_255_CROSS_PLATFORM_DEPLOYMENT_RevB_2026-12-10.md` — 716 lines, 33,625 bytes (original 546 lines, 23,720 bytes)

**10 change-log entries:**

1. Transport and port fixed in text (Section 1.6 rewritten): UDP
   50255, signed envelopes, AES-256-GCM under link keys
   (QKD-refreshed when hardware exists, council-provisioned until
   then), per-sender sequence replay defence, envelope-layer
   fragmentation, one port for all envelope kinds, heartbeat stream
   about 1.3 Mbit/s, hardware STOP pair never carried by transport
   alone, why-UDP against TCP/TLS, DTLS, QUIC and WireGuard-style
   tunnel. Prototype status honest: 7/7 over an in-memory datagram
   bus (sandbox refuses UDP sends; real-socket path written, same
   code), signature field a SHA-256 stand-in being hardened
   separately, nothing proved about the built board's stack (T-02).
2. Firewall posture on all three platforms: exactly one inbound
   opening, UDP 50255 restricted to lattice hosts (ufw/nftables,
   Windows Defender Firewall rule, macOS pf).
3. Python 3.12 or later stated (3.12.3 verified).
4. Ledger persistence format specified: JSON Lines, fsync, chain
   verified on load, rotation with chain continuing, quorum anchors
   as entries. Prototyped, not adopted into the software of record.
5. Key persistence format specified: principal/address/public
   key/seed location, no plaintext seed without an explicit
   development flag, mode 0600; production custody stays the secure
   element.
6. Cross-host enrolment procedure written: packet with 2,592-byte
   key validation and 16-hex-digit fingerprint, five steps around
   the 7-of-11 council act.
7. Time-source budget: 90 s offset against the site's named NTP
   source (10% of the 900 s freshness window), checked and ledgered.
8. Production entry point prototyped; service examples still show
   `battery.py` until Brian adopts it.
9. Open-items list updated to true state: transport closed in text;
   items 2–7 prototyped and tested 11/11 in a separate folder,
   software of record untouched; Windows/macOS bench runs still
   open, not closable on paper.
10. Honest-limits section updated to match.

### 3. `LATTICE_QUANTUM_AMENDMENT_RevB_2026-12-10.md` — 543 lines, 26,217 bytes (original 31 lines, 2,113 bytes)

Full rewrite. **8 change-log entries:**

1. Brian's founding ruling (2026-12-07) quoted verbatim at the top;
   the original Status section quoted in Section 7 where it is
   replaced.
2. Protocol named: decoy-state BB84; E91 named, not proposed; honest
   note that decoy-state intensity selection belongs to the physical
   source layer, which does not exist yet — software implements the
   BB84 session logic.
3. Formulas in symbols, terms named: h₂(q); R_sift = f_rep × P_det ×
   q_sift; Q and Q_up; R_secret ≥ R_sift × [1 − f_EC·h₂(Q) − h₂(Q)];
   l = floor(n·(1 − h₂(Q_up)) − leak_EC − s), s = 2·log₂(1/ε),
   ε = 2⁻¹²⁸; H_min = −log₂(p_max); extractable bits ≤ n_raw × H_min
   − 2·log₂(1/ε); health-test cutoffs; 32-byte seed.
4. Thresholds: operational abort QBER above 8% vs 11.0% theory limit
   (h₂ table recomputed), with the honest note that the tested code
   currently aborts at the 11% theory threshold and setting 8% in
   code follows Brian's ruling; ε = 2⁻¹²⁸ default priced at 192 bits
   of key per session; 128-bit min-entropy floor; 320-bit extraction
   requirement (ε = 2⁻³², 64-bit margin).
5. Consumption arithmetic: about 4.27 bit/s per link at a one-minute
   rekey; QKD is a key-refresh source for AES-256-GCM, not a volume
   source; one-time pad not proposed.
6. Implementation record: battery 23/23 against simulated channel
   and source; clean QBER 0.0080, 6,422-bit secret key;
   intercept-resend QBER 0.2505 abort (half-signal 0.1310); seed
   refused at an estimated 51 bits, accepted seed carrying 1,386
   bits; regression 18/18.
7. ML-DSA-87 not replaced, restated throughout; QKD classical channel
   authenticated with ML-DSA-87, forged message rejected and session
   aborted (tested).
8. Hardware still to prove and software gaps carried honestly: board
   has no quantum channel, no source/detectors, no QRNG part; SE050
   custody untested on hardware; estimator confidence adjustment,
   LDPC, exact finite-key bound, key-pool storage, enrolment path,
   side channels and outside audit named.

### 4. `LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md` — 456 lines, 25,915 bytes (original 274 lines, 15,113 bytes)

**4 change-log entries:**

1. Band naming completed: 128–255 the Upper Monitoring band, final
   step of the doubling chain, shared-boundary convention carried;
   optional halves 128–192 / 192–255 noted, single band proposed;
   name awaits Brian's ruling and is not yet in `addressing.py`.
   Every address 0–255 now belongs to a named band.
2. Derivation gaps closed in text (new Part 5): G-3 quorum reasoning
   in full (two-bloc capture at 6, three-bloc floor ⌈7/3⌉ and
   three-member overlap at 7, C(11,7) = 330, availability cost one
   member); G-1 topology arithmetic frame (shares 5.9/31.4/27.5/
   19.6/11.8/3.9%, Monitoring + Intervention 58.8%, boundaries equal
   layer ends, no gateway strained) with **[BRIAN'S WORDS]**
   placeholder for the rationale; G-2 closed by the band name; G-4
   bounds stated (hop breaks budget at 5.1 ms, fivefold margin;
   convection breaks the 6 K allowance at 2.66 W/m²K, fouling rule
   tighter at 5.33, estimate 3% above that line) with T-02/T-09
   named as the settling measurements; G-5 PDF route stated as a
   three-way one-line ruling.
3. Part 4 still-to-do lines updated: transport fixed in text (UDP
   50255, awaiting confirming ruling); bench protocols 12/12
   executable on paper, none run; quantum software implemented and
   tested against simulation, hardware not present.
4. Anchors (8/16/96/168/216/246), bands and 297 principals unchanged;
   no figure, law or address range altered.

## Placeholders and rulings left for Brian

**Placeholders for Brian's own words — exactly one:**

1. `LATTICE_COMMANDS_SHEET_RevB_2026-12-10.md`, Part 5, G-1:
   **[BRIAN'S WORDS]** — the rationale for the 15/80/70/50/30/10
   topology split, to be recorded verbatim when he states it, or his
   ruling that the split stands as designed without a recorded
   rationale. His intent was not invented to fill it.

**One-line rulings each document asks of him** (stated in the
documents themselves; listed here so nothing is buried):

- Bench standard Rev B: adopt Rev B as BS-GW-1 (T-11 at 20 missed
  proofs with replay/bare-toggle immediate and re-arm re-trust; T-09
  pass line; bench-record completions). Optional separate design
  question flagged in T-11: whether the heartbeat proof itself
  should be authenticated by a keyed hash under a link key.
- Deployment notes Rev B: *"Transport is UDP, port 50255"*; adoption
  of the prototyped entry point, ledger/key formats, enrolment
  packet, 90 s clock budget and Python 3.12 floor into the software
  of record.
- Quantum amendment Rev B: decoy-state BB84 as the protocol; the 8%
  operational abort line (and setting it in code, which currently
  aborts at 11%); ε = 2⁻¹²⁸ as the default finite-key level.
- Commands sheet Rev B: *"128 to 255 is the Upper Monitoring band"*;
  the G-1 rationale in his words or "the split stands as designed";
  the G-5 PDF route — *"Accept the raw PDF"*, *"Typeset it
  properly"*, or *"The markdown is the package of record."*

## Verification

- **Originals untouched:** MD5 checksums identical before and after —
  `GATEWAY_BENCH_STANDARD.md` 9db109aaadffa04d25cffc29d8d06825,
  `LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md`
  ce40f0a98a020d6ce0461d7bf855e0b0, `LATTICE_QUANTUM_AMENDMENT.md`
  77bf113de3a67bbf6e54fafdbb129a86, `LATTICE_COMMANDS_SHEET.md`
  b7b0e03612789daf9e3968af838fa3bb; mtimes and sizes also unchanged
  (the originals are symlinks into the goal files folder; checksums
  and `stat -L` were taken through the links). Nothing was
  overwritten: the build scripts refuse to write over an existing
  file.
- **Spell-check:** all four files checked with pyspellchecker
  (`PYTHONPATH=~/workspace/pylibs`). Unknown words are technical
  terms only (zeroize, datagram, subnet, keypair, ledgered, Tron,
  Durgin, and the like) plus British spellings the US dictionary
  flags (programme, behaviour, defence, fibre, characterised,
  synchronisation, authorised, favourable). No typos found; two
  coinages smoothed during the check.
- **No monetary figures:** grepped; the only "price" language is the
  ε cost in bits of key per session and the documents' own
  no-monetary-figures lines.
- **Stale-line sweep:** no "TO BE FIXED", "no transport fixed" or
  "design only" line survives in the revised text except the bench
  standard's Rev A B8 wording, which now carries Rev B
  cross-reference notes to the companion documents, and true
  statements that the board and droids remain design-only.
- **Consistency with part C:** checked after it appeared; numbers,
  names and ruling lines agree (see the framing note at the top).
