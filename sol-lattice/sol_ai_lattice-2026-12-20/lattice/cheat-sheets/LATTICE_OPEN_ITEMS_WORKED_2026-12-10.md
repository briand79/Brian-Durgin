# THE 255 LATTICE — EVERY OPEN ITEM WORKED AS FAR AS PAPER ALLOWS

**Brian Joseph Durgin · 10 December 2026 · Open source**
Lattice code: MIT. Documents: CC BY 4.0. Designs: CERN-OHL-S v2.
No monetary figures appear in this document.

Brian's order, 2026-12-10: *"Yeah, work that out. Work everything out on
the open that you can. That would make this all passable."* The immediate
prompt was the T-11 missed-proof threshold, which the record nowhere
states as a number (BS-GW-1 finding F-5, open item O-6). He then asked
whether all the formulas for the quantum amendment exist. They did not:
`LATTICE_QUANTUM_AMENDMENT.md` is a ruling and design statement with no
protocol named and no formula in it. Section 6 works those formulas out.

**Standing rule for this whole document:** everything derived here is
marked **PROPOSAL** where it would fix a number or a choice the record
leaves open. Nothing here changes a figure of record, and no record file
has been modified. Brian rules; then the record is written.

Sources: `LATTICE_FORMULAS_AND_OPEN_ITEMS_2026-12-10.md`;
`GATEWAY_BENCH_STANDARD.md` (BS-GW-1 Rev A, Annex A);
`~/workspace/lattice_gateway_hw/` (board package and numbers file);
`~/workspace/lattice_ai/` (code of record);
`LATTICE_QUANTUM_AMENDMENT.md`; `LATTICE_COMMANDS_SHEET.md`;
`LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md`. Every number below was
recomputed on 2026-12-10 from the stated inputs.

---

## SUMMARY — WHAT BRIAN IS BEING ASKED TO RULE ON

| # | Ruling-shaped item | Proposal | Where |
|---|---|---|---|
| R-1 | T-11 missed-proof threshold | **20 consecutive missed proofs** (10 ms at the 500 µs tick); a replayed or bare-toggle proof is declared untrusted on **first presentation** | §1 |
| R-2 | T-09 pass criterion completion | Add cabinet rise at or below 6 K (N-12) to T-09's pass line; junction pass stated as inferred T_j at or below 88.3 °C plus recorded instrument uncertainty, and never above 125 °C | §2 |
| R-3 | Band names above address 128 | 128–255 named **the Upper Monitoring band**, with 128–192 and 192–255 as its two halves if halves are wanted | §3.2 |
| R-4 | Transport and port, fixed as proposal on Brian's "let's go ahead and fix those" | **UDP port 50255**, datagrams carrying the lattice's own signed envelopes, confidentiality by AES-256-GCM under link keys; prototyped 7/7 | §4 |
| R-5 | Software deployment formats | Entry point, JSON Lines ledger with rotation, no-plaintext-seed key file, enrolment packet, 90 s clock-offset budget, Python 3.12 minimum — prototyped and tested 11/11 in a separate folder | §5 |
| R-6 | Quantum amendment protocol and thresholds | **Decoy-state BB84** for gateway links; operational abort at QBER above **8%** (theory limit 11.0%); QRNG seed extraction sized by min-entropy with a 64-bit security margin | §6 |

What paper cannot close, however the rulings go: board fabrication and
the twelve physical bench runs; the ML-DSA-87 benchmark on built
silicon; quantum hardware itself; legal authority per country;
independent audit; the tank-plant control box choice; the 255 droids.
Paper-passable is not built, fabricated, or deployed, and Tron level
remains the goal, not a status held today.

---

## 1. T-11 — THE MISSED-PROOF THRESHOLD, WORKED OUT

### 1.1 What the record does state

The heartbeat timing is of record; only the count is missing.

- Supervisory tick: **500 µs**. One integrity proof per tick:
  `SHA-256(law_store_hash || cycle)`, cycle advancing every tick
  (`gateway.py`; board package DO-03; numbers file `supervisory_loop`).
  The TTL line toggles every tick, 1 kHz.
- So the proof period is **T_proof = 0.5 ms**, 2,000 proofs per second.
- Budgets that bind a detection time: all-stop hard limit **50 ms**,
  computed model **29.5 ms** (0.5 origin + 5 × 1.0 ms hop allowance +
  24 ms contactor); per-hop allowance **1.0 ms**; watchdog timeout
  **1.6 s** = 3,200 ticks (the internal hung-supervisor path, a
  different mechanism from the receiving side's trust decision).

### 1.2 The arithmetic

Detection time for a threshold of N consecutive missed proofs:

```
t_detect(N) = N × T_proof = N × 0.5 ms
```

Two bounds fix the sensible range:

- **Upper bound — detection must leave room to act.** If declaring a
  gateway untrusted triggers the all-stop path, detection plus the
  modelled stop must fit the hard limit:
  `N × 0.5 + 29.5 ≤ 50` gives **N ≤ 41**. At N = 41 there is no margin
  at all; a threshold anywhere near the watchdog's 3,200 ticks
  (1.6 s) would declare untrust long after every safety budget expired.
- **Lower bound — absence is ambiguous.** A missing proof can mean a
  dead gateway, or one lost or delayed Ethernet frame. The record's
  own per-hop allowance is 1.0 ms = 2 proof periods, so a threshold of
  2 or 3 would declare untrust inside normal hop jitter. The
  threshold must tolerate a burst of loss comfortably longer than one
  hop allowance.

Candidates, recomputed:

| N missed | Detection | Detection + modelled stop | Margin to 50 ms | Burst tolerated |
|---|---|---|---|---|
| 3 | 1.5 ms | 31.0 ms | 19.0 ms | 1.5 ms — inside hop jitter, false positives |
| 10 | 5.0 ms | 34.5 ms | 15.5 ms | 5 ms |
| **20** | **10.0 ms** | **39.5 ms** | **10.5 ms** | **10 ms = 10 hop allowances** |
| 40 | 20.0 ms | 49.5 ms | 0.5 ms | 20 ms — margin gone |
| 100 | 50.0 ms | 79.5 ms | over budget | — |

### 1.3 Proposal R-1

**PROPOSAL: the missed-proof threshold is 20 consecutive missed
proofs.** Detection at 10 ms after the last valid proof (9.5–10.5 ms
allowing one tick of phase between sender and receiver; the bench
records the count, which must read exactly 20). It is roughly half the
largest count the all-stop budget admits, ten times the per-hop
allowance, and 160 times faster than the internal watchdog path.
Independent frame loss makes 20 consecutive losses negligible at any
plausible loss rate; only a genuine burst of 10 ms or a silent gateway
trips it, and both are exactly what the declaration exists for.

**Replay and bare toggle are different in kind, and the proposal
treats them so.** A missing proof is ambiguous; a *wrong* proof is
not. A replayed proof carries a cycle that does not advance to the
expected value, and a bare 1 kHz toggle carries no proof chain at all.
No amount of network jitter produces a wrong hash. **PROPOSAL: a
replayed, non-advancing, or absent-chain proof is declared untrusted
on first presentation**, with no count. This also closes the replay
window to a single tick instead of ten milliseconds.

Two honest caveats, named rather than hidden:

- The proof as coded, `SHA-256(law_store_hash || cycle)`, is a
  liveness and integrity chain, not an authentication: anyone who
  knows the law-store hash and the cycle count can compute the next
  proof. The law-store hash is not a secret. T-11 therefore proves
  the supervisor is ticking with the sealed law store; it does not by
  itself prove *which* gateway is ticking. Authentication on the link
  comes from the signed envelopes and link keys of Sections 4 and 6.
  If Brian wants the proof itself authenticated, the construction
  would need a keyed hash under a link key — a design change, his to
  order, not assumed here.
- **Re-trust is also unstated.** The record says how trust is lost,
  not how it is regained. PROPOSAL: after an untrusted declaration,
  trust returns only through the pathway re-arm that already governs
  every other safety state — never automatically on the next good
  proof. That matches the design's existing rule that re-arm is
  always a pathway act.

With R-1 ruled, T-11's pass line becomes fully executable: silent
gateway declared untrusted at exactly the 20th missed proof; replay
and bare toggle declared untrusted on first presentation; measured
count recorded either way, as Annex A already requires.

---

## 2. PASS-CRITERIA AUDIT — T-01 TO T-12

Each Annex A protocol checked the way T-11 was: is the pass/fail
criterion fully stated, in numbers or in exact qualitative terms a
bench technician cannot interpret two ways?

| Test | Criterion as written | Fully stated? |
|---|---|---|
| T-01 DENY opens contact | SSR off ≤ 650 µs; mirror OPEN ≤ 24 ms; load current zero | Yes |
| T-02 All-stop | ≤ 29.5 ms model, both variants ≤ 50 ms hard limit; hardware pair breaks with no data link | Yes — 50 ms binds, allowance flagged |
| T-03 Zeroize | Seed absent; scrub pattern, no key material; rail below 0.1 V; ≤ 524.82 ms model and ≤ 1,000 ms hard; no signature afterwards; re-key only via pathway | Yes |
| T-04 Law store immutable | Every attempt refused or faults; live = sealed = anchor hash; substituted store will not arm | Yes — exact equality needs no number |
| T-05 Power-loss fail-safe | Open ≤ 24 ms; trip latched; nothing re-closes on restoration | Yes |
| T-06 Zeroize on stored energy | Full T-03 sequence completes; rail collapse after verification step | Yes as event ordering; margin quantified by N-9 (bank ≥ 1.5 s) — see note |
| T-07 Watchdog | DRIVE_ENABLE fallen and contactor open ≤ 1,624 ms, no firmware running | Yes |
| T-08 SSR fail-short | Load current zero via contactor alone; mirror OPEN ≤ 24 ms | Yes |
| T-09 Thermal soak | No trip in 4 h; MCU case "consistent with" T_j ≤ 88.3 °C plus instrument uncertainty; RTD within 0.5 °C class | **Partial** — see below |
| T-10 Secure boot | Unsigned and non-pathway images refused, DRIVE_ENABLE never rises; pathway image boots; substituted key refused | Yes |
| T-11 Heartbeat integrity | Declared untrusted in all three cases; threshold TO BE FIXED | **No** — closed by proposal R-1 |
| T-12 Enrolment | Exactly 297; directory 769,824 bytes; 32 sampled signatures all verify | Yes |

**Result: 10 of 12 fully stated as written; T-09 partial; T-11 the
known gap.** With proposals R-1 and R-2 ruled, all twelve are
passable on paper — executable the day hardware exists, with nothing
left to improvise. None has been run; passable is not passed.

Notes on the two that needed work, and two smaller ones:

- **T-09 (proposal R-2).** Two loosenesses. First, "consistent with"
  is not a threshold: PROPOSAL — pass requires inferred junction
  temperature at or below 88.3 °C plus the recorded instrument
  uncertainty, and in no case above the 125 °C limit (N-11). Second,
  T-09 never actually tests N-12: the cabinet rise allowance of 6 K
  has no pass line in the protocol that soaks the cabinet. PROPOSAL —
  add: internal air rise above chamber ambient at or below 6 K over
  the soak. The chamber condition also wants stating as internal air
  45 °C equivalent, as the protocol's equipment line already implies.
- **T-06 margin.** The criterion is event ordering (verification
  completes before the rail collapses), which is exact but carries
  no stated margin. The model margin is large — bank 2.06 s against
  a 0.525 s sequence, requirement 1.5 s (N-9) — so PROPOSAL: record
  the measured margin, pass on ordering plus N-9, no new threshold
  needed.
- **T-02 repetitions.** One assertion per variant. PROPOSAL for the
  bench record, not the threshold: ten assertions per variant, pass
  on the worst reading. A single lucky run should not pass a safety
  timing.
- **T-12 sample.** "Random sample of 32" — PROPOSAL: seed the sample
  from the directory hash so the sample is reproducible and cannot
  be chosen kindly after the fact.

---

## 3. DERIVATION GAPS G-1 TO G-5

### 3.1 G-1 — The topology split 15/80/70/50/30/10

What arithmetic can close, closed. The six numbers are simultaneously
the layer sizes and the plant-life topology; the cumulative boundaries
15, 95, 165, 215, 245, 255 are exactly the layer range ends, so the
split and the ranges are one choice seen from two sides — neither is
forced by the other, and any six positive numbers summing to 255 would
have produced equally consistent ranges. Shares of the fleet:
Command 5.9%, Monitoring 31.4%, Intervention 27.5%, Restoration 19.6%,
Protection 11.8%, Science 3.9%. Structure worth naming: Monitoring and
Intervention together are 150 of 255 (58.8%) — the watching and acting
layers dominate, which fits a plant-protection fleet; the sequence
from Monitoring down is strictly decreasing (80, 70, 50, 30, 10), each
layer smaller than the one it watches over; Command at 15 is the
exception that sits above the pattern, sized as a command layer, not
a field layer. What arithmetic cannot supply is Brian's intent: why
80 and not 75, why Science gets 10. **The rationale remains Brian's
to state**; if he states it, it goes in the record in his words. The
split itself needs no change — nothing downstream is strained by it:
every gateway /24 holds 253 hosts against a largest layer of 80.

### 3.2 G-2 — Band names above address 128 (proposal R-3)

Brian's bands: 8–16 Command and Control, then Monitoring doubling
16–32, 32–64, 64–128. The doubling chain itself runs 2, 4, 8, 16, 32,
64, 128, 256, so the next doubling after 64–128 is the whole of
128–256 — which in unit addresses is 128–255, the top half of the
plane, closing at the broadcast address. **PROPOSAL: 128–255 is the
Upper Monitoring band**, completing the doubling scheme in one final
band exactly as the chain dictates. If halves are wanted for symmetry
with the lower bands, 128–192 and 192–255 split it at the three-quarter
mark; the proposal is the single band, because the chain gives one
step from 128 to 256, not two. Names are Brian's to rule; the
arithmetic of the boundary is not in doubt.

### 3.3 G-3 — Why 7-of-11, written out in full

- Simple majority of 11 is 6. Six approvals can be assembled from two
  full blocs (largest bloc 3, coded A/A/A/B/B/B/C/C/C/D/D): 3 + 3 = 6.
  A bare majority is therefore capturable by two regional groupings
  acting together.
- Seven cannot: 7 approvals need at least ⌈7/3⌉ = 3 different blocs.
  Every critical action, every override of a non-final denial, and
  every council enrolment carries at least three regions' assent.
- Overlap: any two quorums of 7 drawn from 11 share at least
  7 + 7 − 11 = **3 members**. Two conflicting approvals cannot both
  be assembled without at least three people signing both — which the
  ledger would show. At 6-of-11 the overlap floor is 1, and a single
  double-signer could carry a contradiction through.
- Cost of the choice, stated honestly: 7-of-11 tolerates 4 absent or
  refusing members; 6-of-11 would tolerate 5. The design trades one
  member of availability for the three-bloc and three-overlap
  guarantees. Number of possible quorums: C(11,7) = 330.
- Law 0, Law 1 and Binding Precedent 1 denials sit outside this
  entirely: no quorum overrides them at any count.

That is the derivation the record coded but never wrote in words. It
is recomputed from the coded values; adopting it into the record as
the stated reasoning is Brian's ruling, and it changes no number.

### 3.4 G-4 — Sensitivity: how far the two soft numbers can move

**Per-hop allowance, 1.0 ms (settled by T-02).** All-stop total is
0.5 + 5h + 24 ms for hop time h. The 50 ms hard limit breaks at
h = (50 − 0.5 − 24)/5 = **5.1 ms per hop** on the package's
five-allowance model, or 6.375 ms on the code's true four-transit
path. So T-02 does not need to confirm 1.0 ms; it needs to show the
real hop is under 5.1 ms, a fivefold margin over the allowance.
Readings between 1.0 and 5.1 ms revise the model, not the verdict.
What T-02 must measure precisely is therefore modest: timestamp
resolution of 0.1 ms is ample.

**Convection coefficient, 5.5 W/m²K estimate (settled by T-09).**
Cabinet rise ΔT = 13.81 / (k × 0.864). The 6 K allowance breaks at
k = 13.81 / (6 × 0.864) = **2.66 W/m²K** — the estimate could be
wrong by a factor of two in the pessimistic direction and the cabinet
still passes N-12. The tighter bound is the checker's fouling rule
(2 × ΔT ≤ 6 K), which needs k ≥ 5.33 W/m²K: the estimate at 5.5 sits
only 3% above that line. So the honest statement is: the *allowance*
is robust, the *fouling margin* is not, and T-09's soak is what
settles which world the built cabinet lives in. At k = 4, ΔT = 4.00 K
(passes N-12, fails the fouling rule); at k = 3, ΔT = 5.33 K (still
passes N-12). Proposal R-2's added T-09 pass line tests the allowance
directly, which is the binding requirement.

### 3.5 G-5 — Package PDF lag

Checked on this machine. The F-1 and F-2 repairs are in the package
text and numbers file (verified by search: the repaired sentence and
"T-02 measures" both present, no "T-04 measures" remaining). A PDF
can be produced from the repaired markdown with tools present
(LibreOffice headless conversion verified in a scratch copy: 13 pages,
both repairs present in the extracted text). Two reasons it was not
simply re-issued over the record: the conversion renders markdown
markup raw (headings and tables unformatted), which is not
publication quality; and re-issuing would overwrite a record file,
which this document's standing rule forbids without Brian's word.
**PROPOSAL:** Brian rules either (a) accept a raw-markup PDF, (b)
commission a properly typeset re-issue, or (c) retire the PDF and let
the markdown be the package of record. The text is repaired either
way; only the rendering lags.

### 3.6 The gaps settled — pass criterion and state, one by one

Brian's follow-on order: *"The duration gaps. Let's go ahead and get
them settled and passed"* — read as the derivation gaps G-1 to G-5.
Each gap below carries an explicit pass criterion and one of three
states: **SETTLED on paper**, **PROPOSAL awaiting Brian's ruling**
(with the exact ruling he would give), or **NEEDS HARDWARE** (with
the measurement that settles it).

**G-1 Topology split 15/80/70/50/30/10.**
Pass criterion: the split's arithmetic is fully stated (sum, shares,
boundaries, downstream strain checked) and either Brian's rationale
is recorded in his words or he rules the numbers stand without one.
State: arithmetic **SETTLED on paper** (§3.1 — sum 255, shares
5.9/31.4/27.5/19.6/11.8/3.9%, boundaries equal the layer ends, no
gateway strained); rationale **PROPOSAL awaiting Brian's ruling**,
one line either way: *"The split stands as designed"* — or his
reason, stated once, recorded verbatim. Intent is not invented here.

**G-2 Band names above 128.**
Pass criterion: every address 0–255 belongs to a named band, the
naming following the doubling chain without exception.
State: **PROPOSAL awaiting Brian's ruling** (R-3): *"128 to 255 is
the Upper Monitoring band."* The boundary arithmetic is settled; only
the name is his. Passes the moment he rules.

**G-3 Quorum 7-of-11 reasoning.**
Pass criterion: the derivation is written in words, recomputed from
the coded values, with the cost of the choice stated.
State: **SETTLED on paper** (§3.3 — two-bloc capture at 6, three-bloc
floor at 7, overlap at least 3 against 1, availability cost one
member). Adopting the wording into the record is a courtesy ruling,
not a blocker: the gap was missing words, and the words now exist.

**G-4 Hop allowance and convection estimate.**
Pass criterion: for each soft number, the break-even value is known
and the bench protocol that measures it has a stated threshold to
measure against.
State: bounds **SETTLED on paper** (§3.4 — hop breaks the budget at
5.1 ms, five times the allowance; convection breaks the allowance
at 2.66 W/m²K, half the estimate, with the fouling rule the tighter
line at 5.33); the values themselves **NEED HARDWARE** — T-02
timestamps the real hop, T-09's soak measures the real rise. No
ruling can substitute for those two measurements, and none is asked
for: the pass thresholds already exist (50 ms; 6 K with R-2).

**G-5 Package PDF lag.**
Pass criterion: the issued PDF and the repaired text agree, in a
rendering fit to hand to a reader.
State: **PROPOSAL awaiting Brian's ruling** (§3.5 — conversion route
verified, repairs confirmed in the text; raw-markup rendering is not
publication quality and overwriting the record needs his word). His
ruling is one of three lines: *"Accept the raw PDF"*, *"Typeset it
properly"*, or *"The markdown is the package of record."* Passes on
any of the three.

**Plain verdict on the gaps:** G-3 passes now. G-1 (rationale), G-2
and G-5 pass the moment Brian rules, each on a one-line ruling
stated above. G-4's bounds pass now and its values cannot pass until
the board exists and T-02 and T-09 run — that is the only gap with
hardware in it, and it is honest hardware, not paperwork.

---

## 4. TRANSPORT AND PORT — FIXED AS PROPOSAL (O-4, proposal R-4)

Brian authorised the fix on 2026-12-10: *"Let's go ahead and fix
those."* So this section does not present options and stop. It fixes
the choice, with reasoning, as a proposal one ruling away from the
record:

> **FIXED AS PROPOSAL: the lattice data link is UDP, port 50255,
> carrying the lattice's own signed envelopes.** Brian's confirming
> ruling, one line: *"Transport is UDP, port 50255."*

**The port.** 50255 sits in the dynamic/private range (49152–65535),
which IANA does not assign to any service, so it cannot collide with
a registered protocol on a shared network. It ends in 255 — the
lattice's own broadcast number — a clean mnemonic that costs nothing:
anyone seeing traffic on 50255 knows whose it is. One port for the
whole lattice, as the deployment notes require ("exactly one
documented port gets opened, on the record"): orders, receipts,
heartbeat proofs, enrolment and ledger anchors all ride it,
distinguished by envelope kind, not by port. Firewall posture follows
the notes: inbound UDP 50255 opened only to lattice hosts.

**What confirming it changes, stated plainly:** BS-GW-1 register item
O-4 closes; the deployment notes' transport section and firewall
posture are revised to name UDP 50255; the sheets' open line
"transport and port not fixed" comes off; the addressing module's
"none is fixed here, by design" note is superseded by the ruling.
Nothing else in the record moves — no figure, law, address or test
threshold depends on the transport, which is exactly why it could be
fixed last.

Constraints from the record: STM32H753 with Ethernet MAC and LAN8720A
PHY (10/100 Mbit/s); SE050 custodies the seed and performs no ML-DSA;
signing and verification are asynchronous (verify ≈ 14.03 ms ESTIMATE,
about 71 verifications per second); the lattice semantics are signed
orders, signed hop receipts, TTL, route withdrawal, restricted
broadcast; the safety stop does not depend on the data link (hardware
STOP pair), and must never come to.

One number shapes everything: an ML-DSA-87 signature is **4,627
bytes**. A cross-subnet packet carrying an end-to-end signature plus
four hop receipts carries 18,508 bytes of signatures alone — 13
Ethernet frames at a 1,500-byte MTU, 1.48 ms of wire time at
100 Mbit/s, and about 56 ms of verification if done synchronously,
which is why the design already verifies asynchronously. Transport
choice cannot fix signature size; it can only avoid making it worse.

| Option | Fits the hardware | Against the semantics |
|---|---|---|
| **UDP + lattice signed envelopes** | Native datagrams on the H753 stack; no connection state for 255 peers; broadcast and withdrawal map directly | Reliability, ordering and replay defence are the lattice's own (sequence numbers, TTL, signed receipts) — which the design already has. Confidentiality added as AES-256-GCM under link keys (§6) |
| TCP + TLS 1.3 | Mature stacks exist for the H753 class | Stream head-of-line blocking delays a stop behind a bulk transfer; per-peer connection state; TLS identity duplicates ML-DSA council enrolment; post-quantum TLS on MCU stacks is immature |
| DTLS 1.3 over UDP | Datagrams with encryption; connection IDs survive address change | Handshake and certificate machinery duplicating enrolment; stack maturity on this MCU class is thin |
| QUIC | — | No credible MCU-class implementation for this board; heaviest option, solves problems (web multiplexing) the lattice does not have |
| WireGuard-style tunnel | Simple, fast on hosts | Key exchange is Curve25519 — not post-quantum — and its peer model fights council enrolment; a tunnel also hides the hop receipts the design wants visible |

**The fixed proposal, justified against the constraints:** UDP
datagrams on port 50255 carrying the lattice's own signed envelopes,
AES-256-GCM confidentiality under link keys (QKD-refreshed when §6
hardware exists, council-provisioned until then), replay defence by
per-sender sequence number inside the signed envelope, fragmentation
at the envelope layer. Against each constraint: the H753 + LAN8720A
runs UDP natively with no connection state for 255 peers; the SE050
is untouched (seed custody only, as designed); ML-DSA-87 signing
stays asynchronous and end-to-end, with hop receipts signed per
gateway exactly as `routing.py` models; TTL, route withdrawal and
restricted broadcast are envelope semantics the prototype enforces;
the all-stop budget is untouched because the hardware STOP pair
remains the binding path and no datagram queue can delay it. The
heartbeat proof stream (§1) rides the same port: 2,000 proofs per
second is about 1.3 Mbit/s on the wire with minimum-size frames —
about 1.3% of the 100 Mbit/s link — and batching proofs would change
the T-11 arithmetic and is not proposed.

**Prototyped.** `transport_prototype.py` in the prototype folder
implements the envelope flow — order, hop receipt, replay refusal,
TTL expiry, tamper refusal, withdrawn-route refusal, broadcast
restriction — **7/7 tests pass**. Honest limits: this machine's
sandbox refuses UDP socket sends, so the tests ran over an in-memory
datagram bus with UDP semantics through the identical node code path;
the real-socket path is written and is the same code with delivery
swapped. The signature field is a SHA-256 stand-in for flow testing;
production envelopes carry ML-DSA-87. What the prototype proves is
that the semantics flow over datagrams unchanged — which was the
open question. What it does not prove is anything about the built
board's network stack; that is T-02's bench.

What transport must never carry alone: the all-stop. The hardware
STOP pair remains the binding path; the data-link broadcast is the
second implementation, as designed.

---

## 5. SOFTWARE AND DEPLOYMENT OPENS — PROTOTYPED (proposal R-5)

The deployment notes list seven opens. Each is answered below; the
implementable ones are implemented and tested in a separate folder,
`~/workspace/lattice_open_items_prototype_2026-12-10/`
(`node_prototype.py`, `test_node_prototype.py`, **11/11 tests pass**).
The software of record in `~/workspace/lattice_ai/` is untouched.

1. **Production entry point.** Prototype `main()` with config file,
   start-up checks (Python version, ledger load and chain
   verification), node start/stop ledgered, clean exit. It opens no
   port — transport is R-4, Brian's decision.
2. **Ledger persistence.** Append-only JSON Lines, one entry per
   line, fsync per append, hash chain verified on load, tampering
   detected in test. Rotation by file size with archive files named
   by sequence range, chain continuing across files. Quorum anchors
   persist as entries in the same file, so a ledger file carries its
   own checkpoints as the deployment notes require.
3. **Key persistence.** A record format that carries principal,
   address, public key and *where the seed lives* — and refuses to
   write a plaintext seed unless a development flag is set
   explicitly. Files written mode 0600. Production custody stays the
   secure element, as designed.
4. **Cross-host enrolment procedure.** The cryptographic act is of
   record (7-of-11 council). The operational packet is prototyped:
   the new host presents principal, address, host name, public key
   (validated at 2,592 bytes) and a 16-hex-digit fingerprint of the
   key for out-of-band human comparison; validation catches wrong
   address, wrong key length and fingerprint mismatch in test.
   Procedure: host generates keypair in its secure element → presents
   packet → a steward compares the fingerprint by a second channel →
   council signs 7-of-11 → roster and directory update ledgered.
5. **Time source.** The Verifier's 900 s freshness window needs a
   stated clock budget. PROPOSAL: host offset against the site's
   named NTP source held within **90 s** (10% of the window), checked
   at node start and ledgered; beyond that, sensor intake refuses
   rather than misjudging freshness. Ordinary NTP holds offsets
   orders of magnitude inside this; the budget exists so a broken
   clock fails loudly.
6. **Python version.** PROPOSAL: state **Python 3.12 or later** as
   the requirement — 3.12.3 is the verified environment, and stating
   the floor costs nothing. Other versions re-run every battery
   before trust, as the notes already say.
7. **Windows/macOS bench runs.** Cannot close on paper from this
   machine. The procedures are written; the first node on each
   platform is a test node and runs the full battery, as the notes
   state. Named here so it is not mistaken for closed.

Adopting any of this into the software of record is Brian's ruling;
the prototype is evidence the shapes work, not a silent upgrade.

---

## 6. THE QUANTUM AMENDMENT — THE FORMULAS THAT WERE MISSING

**Verdict first, because Brian asked directly:** no, the formulas did
not exist. `LATTICE_QUANTUM_AMENDMENT.md` records the ruling (QKD link
keys; QRNG seed sourcing; ML-DSA-87 not replaced; design only) and
names no protocol, no key rate, no error threshold, no entropy figure.
This section works them out on paper. Protocol choice and every
assumed rate are **PROPOSAL** awaiting Brian's ruling. Implementation
of the amendment in software against a simulated quantum channel is
separately commissioned and in flight; this section is the formulas
and the ruling-shaped choices, and states no implementation result.
Quantum hardware remains design-only either way: the gateway board as
designed has no quantum channel, no single-photon source or detector,
and no QRNG part on it. QKD needs a quantum channel — fibre or free
space — that the present Ethernet-only board does not provide. That
is a hardware fact the formulas below do not change.

### 6.1 What the keys are for — consumption arithmetic first

The lattice does not need much key. Link confidentiality under
AES-256-GCM consumes one 256-bit key per rekey:

```
key consumption per link = 256 bits / rekey interval
rekey every 60 s    ->   4.27 bit/s per link
rekey every 3,600 s ->   0.071 bit/s per link
five gateway-to-backbone links, rekey every 60 s -> 21.3 bit/s total
```

Even rekeying every second on every gateway link needs only about
1.3 kbit/s. One-time-pad encryption is the opposite extreme —
consumption equals traffic rate — and is not proposed: at any
meaningful traffic rate it would demand secret-key rates no fielded
QKD link sustains over distance, to protect traffic that AES-256
already protects. **The design conclusion: QKD in this lattice is a
key-refresh source for symmetric encryption, and its required rate
is trivially small.** Any QKD implementation that produces even
100 bit/s of secret key per link exceeds the need by more than an
order of magnitude. What QKD buys here is not volume; it is that
interception of the key exchange is detectable, which is what
Brian's amendment states.

### 6.2 Candidate protocols

**BB84 (prepare-and-measure), decoy-state variant — PROPOSAL R-6.**
Sender prepares photons in one of two bases; receiver measures in a
random basis; bases are compared over the classical channel and only
matching-basis events are kept (sifting). Decoy intensities close the
photon-number-splitting attack on practical sources. It needs a
single-photon-class source and detectors at the receiver only, which
is why it is the fielded workhorse and the realistic candidate for
gateway-to-gateway fibre links.

**E91 (entanglement-based).** A source distributes entangled pairs;
both ends measure; security is certified by a Bell-inequality (CHSH)
violation. Stronger device assumptions in principle, harder in
practice: entangled-pair sources and coincidence detection at both
ends, lower rates, more alignment. Nothing in the lattice's threat
model as recorded demands device-independent security, and the
amendment does not ask for it. Named for completeness; not proposed.

### 6.3 Rates and the error threshold

Binary entropy, the function every QKD rate runs through:

```
h2(q) = -q log2(q) - (1-q) log2(1-q)
```

Sifted-key rate (BB84, symmetric basis choice):

```
R_sift = f_rep x P_det x q_sift
  f_rep  source clock rate        P_det  probability a sent pulse
  q_sift = 1/2 (basis matching)          yields a detection
                                         (channel loss x detector
                                          efficiency x duty cycle)
```

Secret-key rate, asymptotic one-way bound (Shor–Preskill), with
error-correction inefficiency f_EC ≥ 1 carried honestly:

```
R_secret >= R_sift x [ 1 - f_EC x h2(Q) - h2(Q) ]
  Q = quantum bit error rate (QBER) on the sifted key
```

At f_EC = 1 the bracket reaches zero at **Q = 11.0%** — the famous
BB84 limit, recomputed here by solving 1 − 2h2(Q) = 0
(Q = 0.11003). Worked points, recomputed:

| QBER | h2(Q) | Secret fraction 1 − 2h2(Q) |
|---|---|---|
| 1% | 0.081 | 0.838 |
| 3% | 0.194 | 0.611 |
| 5% | 0.286 | 0.427 |
| 8% | 0.402 | 0.196 |
| 10% | 0.469 | 0.062 |
| 11.0% | 0.500 | 0.000 |

**PROPOSAL: operational abort threshold QBER above 8%.** The theory
limit is 11.0%, but finite-key effects, error-correction inefficiency
(f_EC above 1 in every real system) and parameter-estimation error
all eat the margin; at 8% the asymptotic secret fraction is still
0.196, leaving room for all three. Above 8%, the session aborts and
the event is ledgered — an abort is the detectable-interception
signal the amendment wants, and it must never silently degrade into
using a weak key. Estimating Q itself: from a disclosed sample of n
sifted bits, the standard error is √(Q(1−Q)/n) — at Q = 3%, a
10,000-bit sample gives σ ≈ 0.17%, ample against an 8% threshold;
the sample bits are discarded, never used as key.

Worked rate example, **assumptions labelled**: f_rep = 10 MHz,
P_det = 0.01 (lossy short link), q_sift = 1/2 gives R_sift =
50 kbit/s; at Q = 3% the secret rate is about 31 kbit/s — roughly
7,000 times the 4.27 bit/s a one-minute rekey consumes. Even a link
a thousand times worse passes the consumption need. The binding
constraints on QKD here are hardware existence and channel loss over
distance, never key volume.

For E91, for the record: visibility V and error rate relate as
Q = (1 − V)/2, and the CHSH value S ≈ 2√2 · V, with S above 2
certifying entanglement; the same h2 arithmetic then bounds the
secret fraction. No E91 numbers are proposed for adoption.

### 6.4 QRNG and the 32-byte seed

The seed is 32 bytes = **256 bits**, from which ML-DSA-87 keypairs
derive (public key 2,592 B, secret key 4,896 B, signature 4,627 B;
directory of 297 public keys 769,824 B — all of record). A QRNG's
output is not automatically 256 bits of entropy per 256 bits out.
The governing quantity is min-entropy per raw bit:

```
H_min = -log2(p_max)    p_max = probability of the most likely
                                 raw outcome (bias of the source)
extractable bits <= n_raw x H_min - 2 log2(1/epsilon)
  epsilon = extractor security parameter (leftover hash lemma)
```

**PROPOSAL: size the extraction with epsilon = 2^-32**, a 64-bit
margin, so raw bits required = (256 + 64) / H_min = 320 / H_min.
Worked points, recomputed: an unbiased source (p_max = 0.50,
H_min = 1.000) needs 320 raw bits; p_max = 0.55 (H_min = 0.862)
needs 371; p_max = 0.60 (H_min = 0.737) needs 434; a badly biased
source at p_max = 0.75 (H_min = 0.415) needs 771. The seed then
passes through a randomness extractor (a vetted hash-based extractor
is the practical choice) and is written once into the SE050 under
the pathway ceremony, exactly where the amendment places it. What
must be measured on hardware, and cannot be settled on paper: the
source's actual p_max and its stability over temperature and age,
with continuous health tests on the raw stream (the NIST SP 800-90B
discipline) that fail closed — a QRNG that stops being quantum must
stop seeding keys, loudly, on the ledger.

### 6.5 Integration points and what hardware must prove

- QKD classical channel (basis comparison, error correction, privacy
  amplification) rides the existing data link and is authenticated
  with ML-DSA-87 signatures — QKD without an authenticated classical
  channel is man-in-the-middle bait, and the lattice already has the
  signing identity to authenticate it. This is the amendment's
  "link keys only" line made concrete.
- Link keys land in the gateway's key store beside the seed custody
  design; AES-256-GCM rekey consumes them at the §6.1 rates; key
  exhaustion or QBER abort falls back to *no confidentiality upgrade*
  and a ledgered alarm — never to a weaker silent mode, and never
  touching the signed-envelope authentication, which does not depend
  on QKD at all.
- Hardware measurements that settle the rest: source clock and
  detector efficiency (P_det), channel loss per link, achieved QBER
  and its drift, QRNG p_max under health testing. Until a quantum
  channel exists between two gateways, every rate in §6.3 is a
  formula with assumed inputs, and is labelled so.

---

## 7. OUTSIDE-PROCESS OPENS — EXACT CHECKLISTS

These cannot close on paper. What paper can do is state exactly what
each needs, so nothing is vague when Brian moves on them.

**Legal authority per country (O-7).** Needs, per country of
operation: the legal basis for autonomous droids to act on land
(whose land, whose permission); spectrum and radio approvals for any
wireless link; data-protection review for sensor data; liability
assignment when a droid acts under the Eight Laws and someone claims
harm; export-control review for the cryptographic design. Brian
decides: which country first, and whether deployment is his own land
first (the smallest legal surface) or a partner's. No ruling in this
document substitutes for counsel in the jurisdiction.

**Independent outside audit (O-8).** Needs: an auditor independent of
the programme; the full record handed over (this document, BS-GW-1,
the package, the code, the bench results when they exist); scope
agreed in writing before work starts — code, hardware design, safety
case, or all three; findings published with the design, in keeping
with the open-source position. Brian decides: scope and timing —
audit of the design can run before fabrication; audit of the built
system cannot. The Tron requirements list it fifth of six, after
legal authority; that ordering is of record.

**Tank-plant control box (O-5).** Brian's existing IP control box;
his October ruling stands: not to be discarded. The choice, framed:
(a) retire it into the gateway cabinet as a supervised subsystem —
one cabinet, one safety path, the box's functions under DRIVE_ENABLE
and the ledger; or (b) keep it in service standalone beside the
cabinet — two systems, an interface between them to specify, and the
box outside the lattice's safety path. Paper can specify either
interface once chosen; the choice is Brian's, and nothing in the
record prejudges it.

**Tron cabinet open choices (O-11)** and **the 255 droids** stand as
recorded: Brian's decisions in that package's Section 10, and a fleet
that is designed, not built. Neither is worked further here; both
are named so the register stays complete.

---

## 8. FINAL VERDICT — WHAT PASSES, WHAT WAITS, WHAT NEEDS HARDWARE

**Passes on paper now, with no ruling needed:** the pass criteria of
10 of 12 bench tests as written; the quorum derivation; the
sensitivity bounds (hop under 5.1 ms, convection above 2.66 W/m²K
for the allowance); the topology arithmetic; the quantum formulas
and consumption arithmetic; the software shapes, prototyped 11/11.

**Passes the moment Brian rules:** R-1 T-11 threshold (20 missed;
replay/bare immediate) making 12 of 12 protocols executable; R-2
T-09 completion; R-3 band name above 128; R-4 transport and port (UDP 50255, signed
envelopes); R-5 deployment formats adopted into
the software of record; R-6 quantum protocol and thresholds
(decoy-state BB84, abort above 8% QBER, QRNG extraction margin);
G-5 PDF route; G-1 topology rationale in his words, if he wishes it
recorded.

**Needs hardware, and only hardware:** fabrication and population
(O-1); the twelve physical bench runs (O-2), which convert the hop
allowance, convection estimate, zeroize timings and ML-DSA-87
latencies from allowances and estimates into measurements; the
cycle-accurate benchmark (O-3); a quantum channel and QRNG source
before any §6 rate is real (O-9); the droids.

**Needs outside process:** legal authority (O-7), independent audit
(O-8), and Brian's tank-plant decision (O-5) before either can be
scoped around it.

Honest close: after Brian's rulings, the lattice package is
*passable* in the exact sense he asked for — every test executable,
every threshold stated, every formula written, every open item owned
by a named decision, a bench, or a process. It is not built, not
fabricated, not deployed, and Tron level remains the goal at the top
of his scale, not a status held today.

---

*Recomputed 2026-12-10: detection times and candidate table, all-stop
bound N ≤ 41, hop break-even 5.1/6.375 ms, convection break-evens
2.66/5.33 W/m²K, topology shares and boundaries, quorum overlap and
bloc arithmetic, key-consumption rates, h2 table and the 11.0% BB84
limit solved numerically, worked secret rates, min-entropy table,
signature-size wire and verification arithmetic. Prototype tests
11/11 in `~/workspace/lattice_open_items_prototype_2026-12-10/`.
This document changes no figure of record; every proposal awaits
Brian's ruling.*
