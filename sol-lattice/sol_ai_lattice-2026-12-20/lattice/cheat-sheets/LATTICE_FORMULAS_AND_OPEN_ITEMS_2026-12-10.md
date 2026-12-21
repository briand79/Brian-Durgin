# THE 255 LATTICE — ALL THE FORMULAS, HOW BRIAN GOT TO THEM, WHAT'S OPEN

**Brian Joseph Durgin · 10 December 2026 · Open source**
Lattice code: MIT. Documents: CC BY 4.0. Designs: CERN-OHL-S v2.
No monetary figures appear in this document.

Brian's order, 2026-12-10: *"Write out all the formulas. And how I got to
those formulas. And what's open. And what needs to be solved."* This document
does that for the 255 lattice system. Every formula is given in symbols, its
terms named, its origin in the record stated, and its numbers worked. Every
arithmetic claim was recomputed on 2026-12-10 from the stated inputs; all
recompute to the figures of record (one rounding note, §6.2). Where the record
carries a result but no derivation, that is said plainly and listed as a gap
in Part 8 — nothing has been invented to fill it.

Sources: `LATTICE_COMMANDS_SHEET.md`; `~/workspace/lattice_ai/`
(`law_engine.py`, `identity.py`, `routing.py`, `oversight.py`,
`addressing.py` and batteries); `GATEWAY_BENCH_STANDARD.md` (BS-GW-1 Rev A);
`~/workspace/lattice_gateway_hw/` (`GATEWAY_BOARD_PACKAGE.md`,
`numbers_gateway.json`); `LATTICE_QUANTUM_AMENDMENT.md`;
`NAVIGATION_SYSTEM_DESIGN.md`; `LATTICE_255_CROSS_PLATFORM_DEPLOYMENT.md`;
Brian's rulings of 2026-12-06 and 2026-12-07.

---

## PART 0 — WHERE THE NUMBERS CAME FROM

- **255 from networking.** Brian learned networking in school; an IPv4 octet
  runs 0–255, with 255 the broadcast address. The lattice is built on that
  count: 255 units, address 255 the broadcast failsafe, and the count closing
  at 256 = ZERO (his ruling, 2026-12-07; Master Outline Acts 1–256, Act 256 =
  ZERO).
- **The Eight Laws from iRobot.** Asimov's three laws, extended by Brian to
  eight, with Law 0 (Earth life over any droid) above all and Binding
  Precedent 1 (cognitive harm) under Law 1.
- **Tron.** The top of his scale and the security position the design is built
  to require. His scale of levels: **global → galactic → omega → Tron level**.
  Tron level is the goal, not a status held today.
- **The users are the human beings.** Robots and machines build a grand world
  for them. Humans are principals, never units.
- **His rulings of 2026-12-07** set the addressing bands, the gateway anchors
  (Command 8, Restoration 168 over the code's 166), the gateways as real
  private IP /24 subnets, the baseline as loopback 127.0.0.1, and 256 = ZERO.
  His words that day: *"It's all written out open source for you to use."*

---

## PART 1 — THE COUNT: 0–255 AND THE WRAP

### 1.1 The unit plane

```
plane = 1 (baseline anchor, address 0) + 255 (units, addresses 1–255) = 256
```

Terms: the **baseline anchor** at address 0 — never a routable host, the point
the count is measured from; the **255 units** at addresses 1–255. How Brian
got there: the octet count from networking, with 0 kept as the anchor instead
of a unit, so the plane is a full 256-count and the cycle can close.

### 1.2 The wrap: 256 = ZERO

```
wrap(n) = n mod 256        →        wrap(256) = 0,  wrap(512) = 0
```

Terms: **n** any count; **mod 256** the remainder on division by 256. Address
0 resolves to the baseline loop address **127.0.0.1** (loopback range
127.0.0.0/8): traffic to loopback never leaves the host, it loops back to the
machine itself — which is the baseline's role. So **256 = ZERO = 127.0.0.1**,
and the loop closes on the same address, which is what makes it a loop.
Origin: Brian's ruling, 2026-12-07; coded in `addressing.py` (`wrap_address`,
`resolve`) the same day under his "do everything that you can do" order.

### 1.3 Broadcast: 255

```
broadcast = 255 = 0xFF
```

Address 255 is originated only by the authority plane or the backbone gateway:
the failsafe all-stop reaching every unit. A unit originating a broadcast is
refused. 255 is also the gateway's hardwired non-maskable zeroize line (Param
255) under human control. Origin: the IP broadcast convention, carried into
hardware as the zeroize line.

---

## PART 2 — THE LAYERS: RANGES AND SIZES

### 2.1 Layer size formula

```
size(layer) = high − low + 1
```

| Layer | Addresses | Size (worked) | Coded gateway (first address) |
|---|---|---|---|
| Command | 1–15 | 15 − 1 + 1 = **15** | 1 |
| Monitoring | 16–95 | 95 − 16 + 1 = **80** | 16 |
| Intervention | 96–165 | 165 − 96 + 1 = **70** | 96 |
| Restoration | 166–215 | 215 − 166 + 1 = **50** | 166 |
| Protection | 216–245 | 245 − 216 + 1 = **30** | 216 |
| Science | 246–255 | 255 − 246 + 1 = **10** | 246 |

```
15 + 80 + 70 + 50 + 30 + 10 = 255 units;  255 + 1 anchor = 256 plane
```

Terms: **low / high** the first and last address of the layer. How Brian got
there: the six layers are subnets in the IP sense — each range is a subnet,
its first address its gateway — and the sizes are the plant-life topology of
record, **15/80/70/50/30/10** (Part 5). The ranges are coded in `identity.py`
(`LAYERS`) and the sizes fall out of the ranges; the topology and the ranges
are the same numbers seen from two sides.

**The split, in Brian's words (ruled 2026-12-10):** "The split stands as
designed." No rationale is recorded, and none is invented here (Part 8,
item G-1, closed).

The arithmetic frame his words sit in, recomputed 2026-12-10: shares of
the fleet are Command 5.9%, Monitoring 31.4%, Intervention 27.5%,
Restoration 19.6%, Protection 11.8%, Science 3.9%. Monitoring and
Intervention together are 150 of 255 (58.8%) — the watching and acting
layers dominate. From Monitoring down the sequence strictly decreases
(80, 70, 50, 30, 10), each layer smaller than the one it watches over;
Command at 15 sits above the pattern, sized as a command layer. The
cumulative boundaries 15, 95, 165, 215, 245, 255 are exactly the layer
range ends. Nothing downstream is strained by the split: every gateway
/24 holds 253 hosts against a largest layer of 80.

### 2.2 Commands 0–7: the Eight Laws

```
verdict(proposal) = first law, in precedence order 0 → 7, that denies it;
                    ALLOW only if no law denies; ESCALATE where the law says so
```

Law 0 Prime Directive and Law 1 plant harm deny finally — no override exists.
Other denials may be overridden only by the Global Quorum at 7-of-11 (Part 5),
every override ledgered. Every verdict is written to the Law 6 hash-chained
transparency ledger. Origin: iRobot's three laws extended to eight; coded in
`law_engine.py`; battery 16/16.

### 2.3 Command and Control and the doubling bands (Brian's rulings, 2026-12-07 and 2026-12-10)

```
band widths: 8, 16, 32, 64, 128   —   width(k+1) = 2 × width(k)
8–16 Command and Control · 16–32 Monitoring · 32–64 Monitoring · 64–128 Monitoring · 128–255 Upper Monitoring
chain: 2, 4, 8, 16, 32, 64, 128, 256   —   each term twice the last (2^1 … 2^8)
```

A shared boundary address belongs to the band below it (16 is the top of
Command and Control; 128 is the top of 64–128 Monitoring, so the Upper
Monitoring band holds addresses 129–255). Stated plainly: the bands are
Brian's ruling over the map; the coded layer ranges of §2.1 stand beside
them, and `addressing.py` carries both without rewriting `identity.py` or
`routing.py`. Note 64 is **not** the first command-code address — Command
starts at 8; 64 sits inside Monitoring (clarified by Brian, 2026-12-07).
The 128–255 Upper Monitoring band completes the doubling chain in one
final step (Brian's ruling, 2026-12-10; Part 8, item G-2 closed; code
edit to follow).

---

## PART 3 — THE GATEWAYS AS REAL IP ADDRESSING

### 3.1 The /24 formula

```
each gateway subnet: 256 addresses = .0 network + .1 gateway
                     + .2–.254 usable hosts (254 − 2 + 1 = 253) + .255 broadcast
```

| Subnet | Anchor | Network | Gateway |
|---|---|---|---|
| Command | **8** (Brian's ruling; coded gateway 1) | 192.168.8.0/24 | 192.168.8.1 |
| Monitoring | 16 (matches code) | 192.168.16.0/24 | 192.168.16.1 |
| Intervention | 96 (matches code) | 192.168.96.0/24 | 192.168.96.1 |
| Restoration | **168** (Brian's ruling; coded gateway 166) | 10.168.0.0/24 | 10.168.0.1 |
| Protection | 216 (as coded) | 10.216.0.0/24 | 10.216.0.1 |
| Science | 246 (as coded) | 10.246.0.0/24 | 10.246.0.1 |

Terms: **anchor** the octet naming the subnet, Brian's number; **/24** the
first 24 bits fixed, last octet free. How Brian got there: his order of
2026-12-07 to write the gateways as real IP addressing in private space
(RFC 1918) — Command, Monitoring, Intervention in 192.168.0.0/16;
Restoration, Protection, Science in 10.0.0.0/8, the largest private block, at
his direction ("highest secure IP addressing"). Stated plainly on the sheet
and here: private ranges are not routed on the public internet; **the numbers
themselves encrypt nothing**. Capacity is not assignment: each /24 holds 253
host addresses, but the blocks hold the units counted in §2.1 (15/80/70/50/
30/10), not 253 each. The broadcast at .255 echoes the lattice's own 255
failsafe. Six subnets × 256 addresses = 1,536 IP addresses of capacity serving
the 255-unit plane — capacity, again, not assignment.

### 3.2 Routing arithmetic

```
cross-subnet path = source → own gateway → backbone gateway (1)
                    → destination gateway → destination   (4 gateway transits)
TTL: packet dies when TTL reaches 0 (default TTL 8)
```

The command subnet is the backbone, as OSPF areas route through area 0. Every
gateway signs a hop receipt; the destination verifies the sender's end-to-end
signature and every hop receipt. A severed unit's route is withdrawn until
reintegration. Origin: IP networking practice carried into the lattice;
`routing.py`, battery 8/8.

---

## PART 4 — THE PRINCIPALS: 297

```
principals = unit plane 256 + authority plane 41 = 297
authority  = 6 Field Stewards + 24 Regional Coordinators + 11 Global Quorum = 41
```

Terms: a **principal** is any identity holding a keypair (ML-DSA-87, FIPS 204);
the **unit plane** is the anchor plus 255 units; the **authority plane** is
41 humans. Humans are not units. (An earlier specification line said "296
identities"; the structure counts 297 and the sheets carry 297 — the 296 line
is the known inconsistency, resolved in favour of the count.) Every principal
holds a real ML-DSA-87 keypair; secret keys in the reference build are held in
memory only.

---

## PART 5 — OVERSIGHT AND THE QUORUM

### 5.1 The oversight chain

```
6 Field Stewards → 24 Regional Coordinators → 11-member Global Quorum
```

The global instance is the Global Plant-Life Protection System: 255 droids
protecting all plant life on Earth, topology 15/80/70/50/30/10 (§2.1), Prime
Directive Earth life over any droid. Brian calls this level the
**latticephere**. The droids are designed, not built.

### 5.2 Quorum arithmetic: why 7-of-11

```
simple majority of 11 = floor(11/2) + 1 = 6
quorum of record      = 7  (a supermajority: 7/11 ≈ 63.6%)
two quorums overlap in at least 7 + 7 − 11 = 3 members
anti-capture: no single bloc holds more than 3 of the 11 seats
              → 7 approvals need at least ceil(7/3) = 3 different blocs
```

Terms: a **critical action** (and any override of a non-final denial, and
council enrolment) needs 7 valid quorum signatures; **blocs** are the regional
groupings of seats (coded A/A/A/B/B/B/C/C/C/D/D — largest bloc 3). Why 7 and
not 6, adopted into the record by Brian's ruling of 2026-12-10: a bare
majority of 11 is 6, and 6 approvals can be assembled from two full blocs
(3 + 3), so a bare majority is capturable by two regional groupings acting
together. Seven cannot: 7 approvals need at least three different blocs, so
every critical action carries at least three regions' assent. Any two
quorums of 7 drawn from 11 share at least 7 + 7 − 11 = 3 members, so two
conflicting approvals cannot both be assembled without at least three people
signing both, which the ledger would show; at 6-of-11 the overlap floor is
1. The cost, stated honestly: 7-of-11 tolerates 4 absent or refusing
members where 6-of-11 would tolerate 5 — one member of availability traded
for the three-bloc and three-overlap guarantees. Possible quorums:
C(11,7) = 330. Law 0, Law 1 and Binding Precedent 1 denials sit outside
this entirely: no quorum overrides them at any count. Council battery 5/5.
(Part 8, item G-3, closed.)

---

## PART 6 — GATEWAY AND CABINET ENGINEERING (BS-GW-1 / PACKAGE OF RECORD)

Brian's own motherboard design (STM32H753, SE050 secure element, locked law
store) in a 600 × 600 × 210 mm IP55 cabinet. Board designed, **not
fabricated**; bench tests T-01…T-12 written, **none run**. Every figure below
is a computed model or design budget, not a measurement — the bench standard
says so on its face.

### 6.1 All-stop: 29.5 ms against a 50 ms budget

```
t_stop = t_origin + hops × t_hop + t_contactor
       = 0.5 ms + 5 × 1.0 ms + 24 ms = 29.5 ms   (margin 50 / 29.5 = 1.69×)
```

Terms: **t_origin** the 0.5 ms origin cycle; **t_hop** a 1.0 ms per-hop design
allowance (an allowance, not a measurement — first measured by protocol T-02);
**t_contactor** the 24 ms contactor opening maximum from its datasheet. The
routing code's true worst path is 4 transits (§3.2), giving 0.5 + 4 + 24 =
28.5 ms — the package model carries one allowance to spare (BS-GW-1 finding
F-4, favourable). Local SSR path: 0.5 + 0.15 = 0.65 ms. Hung supervisor:
1,600 ms watchdog timeout + 24 ms = 1,624 ms. Power-loss fail-safe: 24 ms,
the contactor alone.

### 6.2 Zeroize: 524.82 ms against a 1,000 ms budget

```
t_zeroize = t_delete + t_scrub + t_discharge + t_verify
          = 250 + 10.49 + 164.34 + 100 = 524.82 ms of record
t_scrub     = SRAM bytes / scrub rate = 1,048,576 B / 100 MB/s = 10.49 ms
t_discharge = R × C × ln(V0 / Vtarget)
            = 100 Ω × 470 µF × ln(3.3 / 0.1) = 164.34 ms
```

Terms: **t_delete** 250 ms allowance to delete the SE050 seed object;
**t_scrub** computed — the full 1 MB SRAM scrubbed at a deliberately
conservative 100 MB/s; **t_discharge** computed — the rail bleeder (100 Ω)
discharging the 470 µF rail capacitance from 3.3 V to 0.1 V, the RC
exponential; **t_verify** 100 ms allowance. Rounding note: the printed
components sum to 524.83; the total of record is 524.82, the unrounded sum —
a 0.01 ms rounding artefact, flagged here rather than silently absorbed. A
hardware timer drops the logic rail 2 s after the Param 255 line asserts,
regardless of firmware: erase-then-die.

### 6.3 Hold-up bank: 1.37× margin

```
E_needed  = P_logic × t_required = 2.3502 W × 1.5 s = 3.5253 J
C_required = 2 × E_needed / (V_bus² − V_min²)
           = 2 × 3.5253 / (24² − 12²) = 16,321 µF
margin = C_specified / C_required = 22,400 / 16,321 = 1.37×
bank time = ½ × 22,400 µF × (24² − 12²) / 2.3502 W = 2.06 s  (requirement 1.5 s)
```

Terms: **P_logic** the logic load referred to the 24 V bus; **t_required**
1.5 s — 1.5× the 1.0 s zeroize budget, so zeroize completes on stored energy
if the bus dies first; **V_bus / V_min** 24 V nominal down to the 12 V buck
minimum input. Specified bank: 4 × 5,600 µF. Origin: capacitor energy
½CV² solved for C — standard sizing, worked in the package §7.3.

### 6.4 Cabinet thermal rise: 2.91 K against a 6 K allowance

```
ΔT = P_retained / (k_conv × A_eff) = 13.81 W / (5.5 W/m²K × 0.864 m²) = 2.91 K
fouling check: 2 × 2.91 = 5.81 K ≤ 6 K allowance
room 35 °C + 6 K = 41 °C ≤ 45 °C MCU design point
T_junction = 45 + 43.7 °C/W × 0.99 W = 88.3 °C  (limit 125 °C; margin 36.7 °C)
```

Terms: **P_retained** worst-case retained heat including supply loss;
**k_conv** 5.5 W/m²K natural-convection coefficient — an **estimate**
(painted-steel class), the softest number in the chain, settled by protocol
T-09's thermal soak; **A_eff** effective enclosure surface, all faces except
the wall side. Origin: package §9, recomputed in BS-GW-1.

### 6.5 DRIVE_ENABLE interlock: 1 of 32

```
combinations = 2^5 = 32;  DRIVE_ENABLE raised in exactly 1
```

Five terms in the hardware latch (package §6.3); firmware can remove arm,
never create it. Verified in simulation (BS-GW-1 S5): exactly one of the 32
combinations enables.

### 6.6 The test counts

```
checker:        87/87 non-monetary checks (82 original + 5 added)
safety sim:     51/51        addressing battery: 18/18
regression:     16 + 8 + 8 + 10 + 5 + 8 = 55/55
                (law engine, routing, verifier, freight, council, campaign)
red team:       campaign 19/19; 2,850 proposals, 0 disagreements
```

The red team is an adversarial test campaign, not a motherboard switch. Four
checker scripts halt on the scrubbed monetary fields — out of scope under the
no-money rule, not failures. The quantum amendment (Part 7) postdates this
record and is not covered by it.

---

## PART 7 — THE GALACTIC BRIDGE: NAVIGATION ADDRESSING

Brian's navigation design (2026-12-06), the same 255 idiom reaching outward:

```
address = SYSTEM . BODY . SLOT . NODE     (each field in 255 ranges)
0.0.0.0 = Sol — zero, the sole anchor ("zero being sole", Brian's ruling)
0.3.0.0 Earth anchor · 0.3.0.216 the Event Horizon home address
0.9.0.0 Moon · 0.4.0.0 Mars · 0.5.0.0 Jupiter · 1.0.0.0 Proxima system
255 in any field = broadcast · default route = zero
capacity (arithmetic, not a record claim): 255^4 = 4,228,250,625 addresses
```

Node classes 1–255 reuse the IP-LATTICE ranges of §2.1, so a node's class is
readable from its address alone. Nothing faster than light: delay-tolerant
networking and pulsar navigation; coverage only where nodes are placed. This
is the bridge from the global lattice to the galactic level of his scale —
designed, not deployed.

**Quantum amendment (Brian's order, 2026-12-07; protocol and thresholds
ruled 2026-12-10).** Decoy-state BB84 QKD on gateway/backbone links
(link keys only; ML-DSA-87 identity and signing not replaced; abort above
8% QBER; finite-key ε = 2^-128 by default at its true cost of 2,619 bits
per session, corrected 2026-12-10 from the earlier simplified 192-bit
figure; extractor ε = 2^-32 separate) and a QRNG sourcing the 32-byte seed
at the root of trust (128-bit min-entropy floor). Software implemented and
tested against a simulated channel, battery 23/23; physical hardware not
present, not tested. The lattice is not a quantum computer.

---

## PART 8 — WHAT'S OPEN, AND WHAT NEEDS TO BE SOLVED

Each item with what would close it. Nothing here is invented; the list is the
record's own (commands sheet Part 4; BS-GW-1 open register O-1…O-11;
deployment notes §7).

**Brian's decisions — all ruled 2026-12-10 (all ten rulings adopted;
ruling 7: "the split stands as designed"):**
1. **Transport and port — CLOSED 2026-12-10.** Brian ruled UDP, port
   50255, signed envelopes, AES-256-GCM under link keys. Routing is
   still modelled in process in the reference build; the multi-host
   split remains to be built and bench-tested.
2. **Tank-plant control box — CLOSED 2026-12-10.** Brian ruled his
   existing IP control box is retired into the cabinet as a supervised
   subsystem under DRIVE_ENABLE and the ledger (his October ruling
   stands: not to be discarded). Interface specification and build
   remain.
3. **T-11 missed-proof threshold — CLOSED 2026-12-10.** Brian ruled
   20 consecutive missed proofs; a replayed or absent-chain proof is
   untrusted on first presentation; re-trust by pathway re-arm only
   (BS-GW-1 finding F-5 closed, register O-6 closed).
4. **Tron cabinet (TRON-CAB-1) choices — CLOSED 2026-12-10.** The
   design's stated defaults stand: 250 W TDP class graphics board,
   chilled water 10/15 °C, companion board any 15 W class SBC,
   floor-standing as drawn, optional gRPC port 50051 remaining
   optional; the control box retires into the cabinet (item 2).

**Hardware and build:**
5. **Gateway board fabrication** and cabinet build — design only today.
6. **Bench tests T-01…T-12** — written as executable protocols, none run;
   they wait on fabrication. They convert every computed model in Part 6
   (hop allowance, convection estimate, zeroize timings) into measurements.
7. **ML-DSA-87 benchmark** on the built processor (settles estimate E-1).
8. **Quantum amendment hardware** — decoy-state BB84 link keys and QRNG
   seed sourcing: protocol and thresholds ruled 2026-12-10, software
   built and tested against simulation; physical quantum channel,
   detectors and entropy source still to be built and characterised.
9. **The 255 droids** — not built; the global fleet is a design.

**Software and deployment:**
10. **Production node entry point — ADOPTED 2026-12-10.** A `main()`
    with config file and start-up checks, prototyped and tested 11/11;
    code adoption into the software of record to follow.
11. **Ledger persistence format — ADOPTED 2026-12-10.** Append-only JSON
    Lines, fsync per append, hash chain verified on load, rotation by
    size with the chain continuing across files.
12. **Key persistence format — ADOPTED 2026-12-10.** A record carrying
    principal, address, public key and seed location, refusing a
    plaintext seed without an explicit development flag, mode 0600.
    Production custody stays the secure element.
13. **Cross-host enrolment procedure — ADOPTED 2026-12-10.** The
    enrolment packet and steward fingerprint comparison, council
    signature 7-of-11, update ledgered.
14. **Time source — ADOPTED 2026-12-10.** Host offset against the site's
    named NTP source held within 90 seconds, checked at node start and
    ledgered; beyond that, sensor intake refuses.
15. **Stated Python version — ADOPTED 2026-12-10.** Python 3.12 or
    later; 3.12.3 is the verified environment.
16. **Windows/macOS bench runs** — procedures written, untested on hardware.

**Outside process:**
17. **Legal authority** per country of operation.
18. **Independent outside audit** — the last step before Tron-level trust.

**The climb:** global designed → galactic → omega → Tron level, each a goal
with its requirements; the path of record is fabricate and bench-test →
deploy on the fixed transport, UDP 50255 → legal authority → independent
audit. Tron level remains the goal, not the status.

**Derivation gaps in the record (named, not papered over):**
- **G-1 — CLOSED 2026-12-10.** The 15/80/70/50/30/10 topology split
  stands as designed, by Brian's ruling recorded at §2.1, without a
  recorded rationale.
- **G-2 — CLOSED 2026-12-10.** Band above address 128 named by Brian's
  ruling: 128–255 is the Upper Monitoring band (addresses 129–255 under
  the shared-boundary rule).
- **G-3 — CLOSED 2026-12-10.** The 7-of-11 derivation is carried in
  words at §5.2, adopted by Brian's ruling; no number changed.
- **G-4.** The 1.0 ms hop allowance and 5.5 W/m²K convection coefficient are
  design allowance and estimate respectively — first settled by T-02 and T-09
  on hardware.
- **G-5 — CLOSED 2026-12-10.** Package text repairs F-1/F-2 were applied
  2026-12-08; the package PDF was re-issued typeset on Brian's ruling of
  2026-12-10, and agrees with the text.

---

*Recomputed 2026-12-10: layer sizes and sum, topology sum, principals,
authority sum, band widths and chain, /24 host count, quorum overlap and bloc
arithmetic, all-stop and margins, zeroize components (scrub and RC discharge
from first principles), hold-up capacitance and bank time, thermal rise and
fouling check, junction temperature, 2^5 interlock count, regression and
checker sums, navigation capacity. All match the record; the single 0.01 ms
zeroize rounding artefact is flagged at §6.2. This document changes no figure
of record.*

---

*Cross-reference added 2026-12-10 on Brian's order ("Add it too"): the
doubling arithmetic of §2.3 — the chain and the doubling bands — is the same
pattern as the geometry of higher-dimensional cubes, F(n,k) = C(n,k) ×
2^(n−k), corners doubling 1, 2, 4, 8, 16 to the tesseract. Checked note:
`DOUBLING_PATTERN_NOTE_2026-12-10.md`; sheet:
`doubling_pattern_white_sheet_2026-12-10.png` (prompted by @cosmosarcive).
Geometry rhyme only — the fourth dimension there is mathematical, not
physical; no design change and no figure in this document moves.*
