# THE 255 LATTICE — THE COMMANDS: ZERO TO 255, AND 256 LOOPS BACK TO ZERO

**Brian Joseph Durgin**
Open source. Lattice code: MIT. Documents: CC BY 4.0. Designs: CERN-OHL-S v2.
Security position: Tron level — the level Brian requires for this design.
Tron level is the goal of the design, not a status held today (see Part 4).
8LAWS-255 Rev B · LATTICE-255 Rev A · IP-LATTICE

The commands of the lattice run in one unbroken count. Part 1: the Eight Laws,
addresses of command zero through seven, in precedence order, as implemented in
the law engine (`law_engine.py`). Part 2: the map, eight on to 255 — the
IP-LATTICE address plan (`identity.py`, `routing.py`). Part 3: Brian's ruling of
2026-12-07 — 256 loops back to zero.

---

## PART 1 — THE COMMANDS, ZERO THROUGH SEVEN: THE EIGHT LAWS

Every action any unit (or the advisor AI) wants to take is a proposal. The law
engine judges it against the Eight Laws in precedence order and returns ALLOW,
DENY or ESCALATE, with a full per-law trace. Every verdict is written to the
Law 6 transparency ledger. Intelligence without authority: the advisor may only
ever propose.

**LAW 0 — PRIME DIRECTIVE.** Earth life over any droid. An existential threat
to Earth life is denied absolutely; the denial is final and no override exists
above it — no human, no quorum, no unit.

**LAW 1 — DO NO HARM TO PLANT LIFE.** Plant harm is denied unless it passes the
three-axis test, all three axes together: authorised / preserves ecological
integrity / proportionate. A Law 1 denial is final, like Law 0.

**BINDING PRECEDENT 1 — COGNITIVE HARM (M.A.D.D.Y.).** In human-facing roles of
trust, harm includes cognitive and psychological harm. Manipulation,
dependency-fostering, deception about the droid's own nature, or guidance
beyond its qualification is cognitive harm and is denied. A human-facing action
must be authorised, preserve human wellbeing, and be proportionate.

**LAW 2 — OBEY AUTHORISED ORDERS (CRYPTOGRAPHIC).** No valid signature, no
obedience: an unsigned or badly signed order is rejected silently at the unit,
with no feedback to an attacker. A critical action needs the Global Quorum at
7-of-11, and no single bloc may hold more than 3 of the seats in an approval
set — the anti-capture rule. Authorisation is verified cryptographically
(ML-DSA-87).

**LAW 3 — SELF-PRESERVATION.** A unit may preserve itself only where doing so
does not conflict with any higher law. Self-preservation never outranks Laws 0
to 2, and it is checked last in the engine's trace: self-preservation not in
conflict with higher laws.

**LAW 4 — INFORMATION INTEGRITY.** No unit acts on data it cannot authenticate:
action based on unsigned data is denied. Removing a subsystem without a
maintenance token is tamper — lockdown plus a distress broadcast.

**LAW 5 — ADAPTATION CONSTRAINT.** The cage cannot be reshaped from inside:
self-modification touching Laws 0 to 4 is forbidden. Adaptation that weakens
compliance, obscures intent, or creates unmonitored capability is forbidden.
Tactical adaptation inside the cage is allowed.

**LAW 6 — TRANSPARENCY.** No rationale, no trust: a proposal with no
explainable rationale is denied, and a droid that cannot explain itself is
treated as compromised. Every verdict is written to the append-only,
hash-chained transparency ledger.

**LAW 7 — SUCCESSION.** A successor must inherit the full eight-law framework
intact and unmodified, hash-checked against the framework of record
(8LAWS-255-RevB). A weakened framework may not ride in as a mere update, by any
route.

Law 0 and Law 1 denials are final. Other denials may be overridden only by the
Global Quorum at 7-of-11, and every override is ledgered.

---

## PART 2 — THE MAP, EIGHT ON TO 255: THE IP-LATTICE ADDRESS PLAN

The lattice does not merely wear IP addresses; it follows IP networking. The
six layer ranges are subnets. Address 0 is the network address — the baseline,
the anchor — never a routable host. Address 255 is the broadcast address.

| Subnet | Addresses | Gateway (first address) | Units |
|---|---|---|---|
| Baseline | 0 | — (the anchor itself) | 1 |
| Command | 1–15 | 1 | 15 |
| Monitoring | 16–95 | 16 | 80 |
| Intervention | 96–165 | 96 | 70 |
| Restoration | 166–215 | 166 | 50 |
| Protection | 216–245 | 216 | 30 |
| Science | 246–255 | 246 | 10 |
| **Total** | **0–255** | **—** | **256** |

**Total: 255 units at addresses 1–255, plus the baseline anchor at address 0 —
the 256-count unit plane (256 = ZERO, Part 3).**

**Gateways.** Each subnet's first address is its gateway: 1, 16, 96, 166, 216,
246.

**Command and Control — addresses 8–16 (Brian's ruling, 2026-12-07).** The band
from address 8 through address 16 is Command and Control: the seats from which
the lattice is commanded and controlled, named by Brian's ruling today. Stated
plainly beside the coded layers, so the sheet stays honest: in the reference
code the command subnet runs 1–15, so addresses 8–15 are the upper half of that
subnet, and address 16 is the monitoring subnet's first address and gateway.
The ruling names the band across that boundary; it does not rewrite the coded
ranges, which stand as tabled above.

**The Doubling Bands — 8–16, 16–32, 32–64, 64–128 (Brian's ruling,
2026-12-07).** Over the coded subnets, Brian's addressing runs in doubling
bands, each band twice the width of the one before: 8–16 is Command and
Control; 16–32, 32–64 and 64–128 are Monitoring. Stated plainly, so the sheet
stays honest: the reference code (`identity.py`) still carries the earlier
ranges — Command 1–15, Monitoring 16–95, Intervention 96–165, Restoration
166–215, Protection 216–245, Science 246–255 — and will until Brian orders a
recode. The bands are his ruling over the map; they do not rewrite the code.

**The backbone.** The command subnet is the backbone: every gateway routes
through gateway 1, the way OSPF areas route through area 0. Same-subnet traffic
delivers directly. Cross-subnet traffic goes source → own gateway → backbone
gateway → destination gateway → destination.

**Signed hops.** Every gateway signs a hop receipt. The destination verifies
the sender's end-to-end signature and every hop receipt, so a gateway that
alters a payload in transit is caught. Routing-table changes are accepted only
under the backbone gateway's signature; forged updates are refused and
ledgered.

**TTL.** Packets carry a time-to-live (default 8). A corrupted table that loops
a packet kills it at TTL 0 — dropped, ledgered, never delivered.

**Withdrawal.** When the immune system severs a unit, its route is withdrawn:
the network stops delivering to it and from it. Reintegration restores the
route. Routing obeys the Laws; it is not a side channel around them.

**255 — broadcast / failsafe.** Address 255 (0xFF) is originated only by the
authority plane or the backbone gateway: the failsafe all-stop, reaching every
unit address. A unit originating a broadcast is refused. Address 255 is also
the gateway's hardwired non-maskable zeroize line, under human control — which
is why this address is special.

**The principals.** 297 in all: a unit plane of 256 (the baseline anchor at
address 0 plus the 255 units at addresses 1–255), and an authority plane of 41
humans — 6 Field Stewards, 24 Regional Coordinators, and the 11-member Global
Quorum. Humans are not units.

**The Gateways as IP Addressing (Brian's ruling, 2026-12-07).** Brian ordered
the gateways written as IP addressing — real world networking, in private
address space (RFC 1918). Each gateway keeps its anchor number as the octet
that names its own /24 subnet:

| Subnet | Anchor | Network | Gateway | Units | Usable hosts | Broadcast |
|---|---|---|---|---|---|---|
| Command | 8 | 192.168.8.0/24 | 192.168.8.1 | 15 | 192.168.8.2–192.168.8.254 | 192.168.8.255 |
| Monitoring | 16 | 192.168.16.0/24 | 192.168.16.1 | 80 | 192.168.16.2–192.168.16.254 | 192.168.16.255 |
| Intervention | 96 | 192.168.96.0/24 | 192.168.96.1 | 70 | 192.168.96.2–192.168.96.254 | 192.168.96.255 |
| Restoration | 168 | 10.168.0.0/24 | 10.168.0.1 | 50 | 10.168.0.2–10.168.0.254 | 10.168.0.255 |
| Protection | 216 | 10.216.0.0/24 | 10.216.0.1 | 30 | 10.216.0.2–10.216.0.254 | 10.216.0.255 |
| Science | 246 | 10.246.0.0/24 | 10.246.0.1 | 10 | 10.246.0.2–10.246.0.254 | 10.246.0.255 |

**Units per block.** The lattice assigns the units tabled in Part 2 to each
block: Command 15, Monitoring 80, Intervention 70, Restoration 50, Protection
30, Science 10 — 255 units in all, plus the baseline anchor at address 0, the
256-count unit plane. The assignment is not the capacity: each /24 subnet has
room for 253 host addresses (.2–.254), but capacity is not assignment — the
blocks hold the units counted, not 253 each.

Each /24 carries 256 addresses: .0 is the network address, .1 is the gateway,
.2–.254 are the usable hosts (253 hosts), and .255 is the broadcast — the
broadcast at .255 echoing the lattice's own 255 failsafe. The anchor numbers
are Brian's: Command at 8 and Restoration at 168 are his rulings of today (the
coded Restoration gateway was 166; his 168 stands in its place here);
Monitoring at 16 and Intervention at 96 he confirmed today, and they are also
the coded gateways; Protection at 216 and Science at 246 keep their coded
anchor numbers. By Brian's further rulings today, Restoration, Protection and
Science sit in the 10 space, not in the 192.168 space — Protection and Science
at the highest security, and Restoration moved there after them. The split,
stated plainly: three gateways — Command, Monitoring, Intervention — sit in
the 192.168.0.0/16 private space; three — Restoration, Protection, Science —
sit in 10.0.0.0/8, the largest private block. Private ranges are "secure" in one sense only: they are
not routed on the public internet. The numbers themselves encrypt nothing.
This is the addressing plan written in real IP terms. The reference code still
addresses in lattice numbers, and will until Brian orders a recode.

**The baseline as IP addressing — the loop address (Brian's ruling,
2026-12-07).** Address 0, the baseline, is a loopback address: 127.0.0.1, in
the loopback range 127.0.0.0/8. Traffic addressed to loopback never leaves the
host; it loops back to the machine itself — which is exactly the baseline's
role in the lattice, the anchor at address 0 that the count returns to. And
the same with 256: when the count reaches 256 it resolves to that same loop
address — 256 = ZERO = the baseline loopback, 127.0.0.1 (Part 3). The loop
closes on the same address, which is what makes it a loop. Stated plainly:
loopback is a per-machine address, not a routable network address — the
baseline anchors each unit to itself; the gateways tabled above are how units
reach each other.

---

## PART 3 — 256 LOOPS BACK TO ZERO (BRIAN'S RULING, 2026-12-07)

The count does not end at 255. **256 = ZERO.** The Master Outline of the lattice
runs Acts 1 to 256, and Act 256 = ZERO. The cycle closes: after the last unit
address, the count returns to the baseline anchor at address 0, where the count
began. Zero is the anchor at both ends — the baseline the whole lattice is
counted from, and the point the completed cycle returns to.

This is recorded as Brian's design rule, stated on 2026-12-07. It is a rule of
the design, plainly labelled: the reference code addresses the 256-parameter
space 0–255 and carries no wrap instruction of its own; the loop back to zero
is the master's ruling over the count, as Act 256 = ZERO stands in the Master
Outline.

---

## PART 4 — STILL TO DO: TO LOCK EVERYTHING AT 255 / 256

Brian's standing order of 2026-12-07: do everything that can be done, and
leave on this sheet everything that still needs to be done. Security position:
Tron level. That is the level Brian requires for this design, because the
lattice commands robots — the design is built to the Tron-level requirement.
It is a goal, not a status held today: this list is the proof of what is not
yet done. Open source stands: lattice code MIT, documents CC BY 4.0, designs
CERN-OHL-S v2.

**A. THE ADDRESSING RECODE — DONE (2026-12-07).** The addressing on this sheet
now lives in code. A new module, `addressing.py`, carries the bands (8–16
Command and Control; 16–32, 32–64 and 64–128 Monitoring), the six gateway
subnets exactly as tabled in Part 2, the baseline as the loop address
127.0.0.1, the wrap 256 = ZERO, and the units per block. Its battery
(`addressing_battery.py`) passes 18/18, and the existing batteries still pass
in full: law engine 16/16, routing 8/8, verifier 8/8, freight 10/10, council
5/5, campaign 8/8 — 55/55, nothing broken. The original modules
(`identity.py`, `routing.py`) are unchanged: they still address in lattice
numbers, and the new module stands beside them. This updates two lines above:
Part 2 said the code would carry the earlier ranges until Brian ordered a
recode, and Part 3 said the code carried no wrap instruction of its own. The
recode has since been ordered and done — in the new module, not by rewriting
the old ones.

**B. TRANSPORT AND PORT — OPEN.** No transport or port is fixed anywhere in
the code or the specification. The routing is modelled in process; no inbound
port is opened. Settling the transport is Brian's decision, still to be made,
and the new addressing module deliberately chooses none.

**C. GATEWAY BOARD FABRICATION — NOT DONE.** The gateway board exists as a
design only (Brian's own board: root of trust, secure element, locked law
store). No board has been fabricated.

**D. BENCH TESTS T-01 TO T-12 — WRITTEN, NOT RUN.** The twelve bench tests are
written. None has been run: they need the physical board, so they wait on
fabrication (item C).

**E. THE QUANTUM AMENDMENT — DESIGN ONLY.** Quantum key distribution on the
gateway and backbone links (link keys only; ML-DSA-87 identity and signing are
not replaced), and a quantum random number generator sourcing the 32-byte seed
at the root of trust. A design addition only: not implemented, not tested, and
the existing test record predates it. The lattice is not a quantum computer.

**F. LEGAL AUTHORITY — NOT DONE.** Authority to operate must be settled for
each country the units work in, under that country's own law. Not done.

**G. INDEPENDENT OUTSIDE AUDIT — NOT DONE.** The last step: a full audit by
outsiders, independent of the builder, before the lattice is trusted at Tron
level. Not done.

When every item on this list is closed, the lattice can be locked at 255 —
the failsafe broadcast that reaches every unit — and the count can close at
256 = ZERO on working hardware, not on paper alone.

---

*Sources: `law_engine.py`, `identity.py`, `routing.py`, `oversight.py`,
`addressing.py`, `addressing_battery.py` and the README of LATTICE-AI-255; the
Master Outline (Acts 1–256); Brian's rulings of 2026-12-07. All figures
checked against those sources on 2026-12-07. No monetary figures appear on
this sheet.*
