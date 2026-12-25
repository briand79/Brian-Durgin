# Event Horizon — Ship Integration Package (2026-12-19)

**For:** Brian Durgin · **Status: paper/simulation only.** Nothing fabricated,
ordered, built, deployed, or posted. No video; film held and untouched.
The negative-energy source remains **OPEN** (HOLD_SOURCE_OPEN) — nothing in
this package closes it. Designs, architecture and rulings are Brian's; Muse
wrote the code and paper under his orders, open source under his name.

**Why this package exists:** Brian kept ship integration deliberately open
(2026-12-19 20:12 CST, "Keep it going"), then ordered the paper work done
(20:13 CST). This package does the paper work. It does **not** close
integration — §6 lists the rulings Brian still owes.

**Standing record held throughout:** the 46 m bubble is **ENGINE ONLY**
(Brian ruling, 2026-12-19). The ship's 343.1 m diagonal is **not** enclosed
and **no ship-in-bubble claim is made anywhere in this package**.
Ship Rev 1: 324.1 × 94.5 × 61.1 m, 151,696 t, 1,000 crew, smooth bow,
engine aft — **Event Horizon Galactic Carrier**. Engine known mass
3,504.3 t. Navigation: direct IP from satellites, zero is Sol, aim/steering
before shell formation.

**Companion files:** `integration_calc.py` (every computed number),
`test_integration_calc.py` + `run_tests.py` (**17/17 PASS**, this package
only), `recompute_output.txt`, `test_output.txt`, `MASTER_NOTE.md`, cheat
sheet `CHEAT_SHEET_SHIP_INTEGRATION_2026-12-19.png`.

**Flags:** **RECORD** = Brian's value, used as given. **ASSUMPTION** = a
value chosen only to run the arithmetic. **RULING** = decided (Brian direct
or delegated-best-solution, overturnable by Brian with one word).
**GAP** = no figure of record exists; none is invented.

---

## 1. What changed since the 16-interface list was written

The starting list is §5.2 of Paper Work A
(`EVENT_HORIZON_DO_IT_ALL_2026-12-19`). Every interface was re-verified
against the current record. Five developments change its answers:

1. **34.7 GW = fusion power** — delegated ruling 1 (2026-12-19). Paper
   Work A's pending question #1 is closed. Burn of record: D 3.556 kg/day,
   T 5.325 kg/day, He-4 ash 7.067 kg/day, neutrons 27.799 GW.
2. **Dead crystal stays in place** — delegated ruling 3. The bay interface
   question (removal vs in-place redistribution) is closed: power
   redistributes to the other 19 at 1.0176 GW each, ledger held.
3. **Heat path = radiator sized to the 10% waste allowance** — delegated
   ruling 4. The §1.3 thermal flag of Paper Work A is answered as follows:
   the allowance (5.4033 GW) is capacity, not created heat; if real waste
   exceeds it, radiator area scales linearly and that becomes a new paper
   item. It is not hidden and not silently absorbed.
4. **Ship rulings (2026-12-19 evening, second call):** bus containment
   N = 20 segments, one per crystal feed (per-segment fault event
   66.35–69.63 MJ at the ruled 1 ms clear); **ship breeding blanket
   ADOPTED** (ruling 2A, reversing carry-as-stores); **layered shadow
   shield with the blanket as layer 1**; GATE_05 1.489× kept.
5. **Cone 57.9° reading — closed by arithmetic in this package** (§3.2).

The blanket's own numbers (design point R = 5.0 m, t = 0.8 m PbLi; blanket
system mass 3,208.5 t; TBR ESTIMATE ≈ 1.07, band roughly 0.68–1.34;
startup tritium 479.2 kg) live in the blanket study package
(`EVENT_HORIZON_BREEDING_BLANKET_2026-12-19`, 23/23 PASS). This package
interfaces with that study; it does not recompute or replace it.

---

## 2. Geometry check — engine, bubble, hull, shield shadow

### 2.1 Bubble vs ship (RECORD dimensions, computed here)

| Quantity | Value |
|---|---|
| Ship diagonal | 343.08 m (record 343.1 ✔) |
| Bubble volume / surface / cross-section | 50,965.0 m³ / 6,647.6 m² / 1,661.9 m² |
| Bubble Ø as fraction of ship length / beam / height | 14.19% / 48.68% / 75.29% |
| Bubble volume as fraction of ship box volume | 2.72% |
| Bubble cross-section as fraction of ship frontal area | 28.78% |
| X ring (Ø 42.86 m) radial clearance inside bubble | **1.57 m** ✔ (record) |
| Y ring (Ø 36.61 m) radial clearance inside bubble | **4.70 m** ✔ (record) |

The bubble is smaller than the hull in every axis. It wraps the engine and
nothing else. Verified, not asserted.

### 2.2 Engine station and bubble position

Ship layout of record (Rev 4): the Event Horizon engine sits in the
engineering drum at the **three-quarter station**; the plasma drive is at
the extreme rear; crew decks are amidships, bridge at the bow. Taking the
bubble centre on the engine (the natural reading — the bubble is the
engine's), stations from the bow:

| Station | From bow |
|---|---|
| Bubble forward extent | 220.08 m |
| Engine / bubble centre | 243.08 m |
| Bubble aft extent | 266.08 m |
| Stern plane | 324.10 m |

The whole bubble lies inside the hull length, centred on the drum, and the
ship extends 58.0 m aft and 220.1 m forward of it. Paper Work A's two
stern-plane scenarios (overall length 347.1 / 370.1 m) assumed the bubble
at the stern; the layout of record puts the engine at the three-quarter
station, so those scenarios are **superseded by this geometry check** —
stated plainly, not silently dropped. Bubble centre position is still
formally Brian's to confirm (ruling R1, §6).

### 2.3 Shadow-shield shadow vs crew space (paper, parametric)

Ruled configuration: layered shadow shield, blanket as layer 1, then
hydrogen-rich moderation, then dense gamma layer; crew inside the shadow.
Point-source shadow geometry (ASSUMPTION model, same class as Paper
Work A §3): shadow radius at a crew plane = disc radius × (plane
distance ÷ shield distance from core). The hull cross-section corner
radius — the largest radius the shadow must cover — is **56.27 m**
(half-beam 47.25 m, half-height 30.55 m).

Crew planes (layout of record): amidships crew decks **81.03 m** forward
of the core; bridge **243.08 m** forward. Required attenuation (20 mSv/yr
target ASSUMPTION, Paper Work A basis, no blanket credit): **13.07
orders at the amidships plane, 12.12 orders at the bridge** (12.89 at
100 m ✔ reproduced).

Disc radius needed to shadow the full hull corner radius at the
amidships plane, vs shield standoff from the core:

| Shield standoff | Disc radius needed |
|---|---|
| 10 m | 6.94 m |
| 15 m | 10.42 m |
| 20 m | 13.89 m |
| 30 m | 20.83 m |

Worked check: a 15 m radius disc at 20 m standoff throws a **60.77 m**
shadow at the amidships plane (≥ 56.27 m needed ✔) and 182.31 m at the
bridge plane. The blanket's outer radius is 5.8 m (blanket study), so a
10–30 m standoff clears it geometrically. **Verdict: the ruled shadow
shield covers the crew space on paper**, with the layer-2/3 sizing still
to come from the follow-on study (one neutron budget, no double-counting,
per ruling 3). Streaming through ducts/ports and secondary gammas remain
transport-calculation items — not claimed here.

---

## 3. Structural tie and thrust path

### 3.1 Doctrine of record (master file, stated three times)

- The **stern plasma drive moves the ship** — nacelle raft, ventral pack,
  and aperture assembly (six bells) at the extreme rear. All thrust,
  manoeuvring, docking, aiming, and all Δv bookkeeping belong to this
  drive alone. Inside the bubble the ship rides; the plasma drive
  throttles to trim.
- The **ring engine makes the bubble only — no thrust, no Δv.** Its
  structural tie to the ship is a mounting and loads interface, not a
  thrust path.
- Propellant of record: **12,000 t**, split fore and aft, feeding the
  stern drive.

### 3.2 Thrust — named GAP

**No thrust rating for the plasma drive is of record, and none is
stated.** The master file says so explicitly. What exists on paper: a
proton-exhaust unit figure from the forks/exhaust study (10 keV protons,
exhaust velocity 1.384×10⁶ m/s, **1.44 N per MW** of exhaust power) — but
the drive's power allocation is not of record (ship-systems power draw is
budgeted but unallocated in the ledger), so no total thrust can be
computed without inventing a number. This package does not invent one.
Ruling R4 (§6) is the way out.

### 3.3 Load path (paper description, record numbers only)

Stern bells → nacelle raft / ventral pack / aperture assembly → stern
thrust structure → ship frame longerons → hull. Rev 4 mass-placement of
record puts the centre of mass effectively at midships **on the thrust
axis**, residual thrust-line moment arm **0.05 m**, against the record
tolerances (longitudinal CoM ±6.48 m, vertical ±1.0 m). The drive pushes
through the ship's centre of mass; that is the thrust path's governing
fact, and it is already on record.

Engine mounting loads are a separate path: drum mounts at the
three-quarter station carry the engine's 3,504.3 t known mass and its
gyroscopic/precession coupling. Ship-scale coupling is on record only
parametrically — resultant 1.108×10⁹ × (spin rate × precession rate)
N·m — because **no ship spin or precession rate is of record**. At any
rate the forced attitude wobble is 0.102° (record), making the coupling a
trim and mount-load item, not a manoeuvring concern. Ruling R5 (§6)
names the missing rate.

---

## 4. The interface list — verified, corrected, extended

Status key: **DEFINED** = on paper with governing numbers. **RULING** =
needs a Brian ruling (§6). **BLOCKED** = waits on an open item named in
the row. Interfaces 1–16 are Paper Work A's, re-verified; 17–20 are new,
with reasons.

| # | Interface | What crosses it | Governing numbers (RECORD unless flagged) | Status |
|---|---|---|---|---|
| 1 | Engine-to-hull structure (drum mounts) | Engine mass and gyro/precession loads into the frame at the ¾ station | Engine 3,504.3 t; coupling 1.108×10⁹·ω·Ω N·m (parametric); wobble 0.102° | DEFINED except rate — RULING (R5) |
| 2 | Stern thrust structure | Plasma-drive thrust, stern bells → raft → longerons | CoM on thrust axis, residual arm 0.05 m; propellant 12,000 t | DEFINED as path; thrust level GAP (§3.2) |
| 3 | Bubble boundary vs hull | Only the defined interfaces cross; bubble encloses engine only | Ø 46 m; ring clearances 1.57 / 4.70 m; bubble 2.72% of box volume | DEFINED; centre confirm RULING (R1) |
| 4 | Cone keep-out | Crystal cone field geometry vs hull/radiator/shield | 57.9° **full angle** (§5 check); patch 415.3 m²/crystal; instant union 76.4–76.8% | DEFINED (reading closed here) |
| 5 | 10 kV bus, engine ↔ ship | Power at 10 kV; fault events | Total 5,403.375 kA; core 3,470 kA; crystals 1,933.375 kA; per crystal 96.67 kA; per ring 966.69 kA; N = 20 segments; 1 ms clear; dump R 1.851 mΩ, τ 9.11–11.54 ms | DEFINED |
| 6 | Crystal bays | Bay access, replacement, redistribution path | 20 crystals / 40 bays, 0.9667 GW each; dead crystal **stays in place**, 19 × 1.0176 GW (delegated ruling 3) | DEFINED |
| 7 | Core fuel feed | D and T lines, storage → blanket/core region | D 3.556 + T 5.325 kg/day (34.7 GW = fusion, delegated ruling 1); startup T 479.2 kg carried (blanket study) | DEFINED; line routing past shield — paper detail open |
| 8 | Tritium breeding loop | Blanket → extraction → core feed; bred T return | Blanket ADOPTED (ruling 2A); design point and TBR ESTIMATE in blanket study; breakeven TBR ≈ 1.024 (blanket study) | DEFINED at study level; extraction route/accountancy open in blanket study |
| 9 | Helium ash exhaust | He-4 ash out of the core, separated from unburned fuel | 7.067 kg/day | DEFINED (rate); separation route paper detail open |
| 10 | Neutron/gamma shield | Nothing crosses except ducted services (streaming paths) | Layered shadow shield RULED, blanket = layer 1; 13.07 orders at amidships plane, 12.12 at bridge (20 mSv/yr ASSUMPTION target) | DEFINED in configuration; layer 2/3 sizing BLOCKED on blanket-study follow-on |
| 11 | Radiator deployment | Heat out; deployed area vs hull, bubble, cone, plume | 51,060 m² at ε 0.90, 1200 K ✔; 511 × 100 m² facets; waste allowance 5.4033 GW (delegated ruling 4) | DEFINED except area definition — RULING (R3) |
| 12 | Coolant loops | Core/blanket/crystal heat → radiator | 5.4033 GW record waste path; blanket coolant per blanket study | DEFINED at allowance level; loop fluid/temperatures not in record |
| 13 | Stern exhaust / plasma plume | Plume vs bubble, radiator, cone keep-outs | Drive at extreme rear, bells aft-facing; bubble aft extent 58.0 m forward of stern plane | DEFINED geometrically; plume impingement study not done |
| 14 | Control, sensing, data | Sensor/control runs across shield and bubble boundary | TF-002 forks sensors only (standing); master computer re-solves at startup (record) | DEFINED in doctrine; run routing paper detail open |
| 15 | Navigation / aiming | Nav data → engine control; aim before shell forms | Direct IP from satellites, zero = Sol; aim/steering before shell formation (RECORD) | DEFINED |
| 16 | Crew keep-out & access | Crew forward of shield line only; maintenance access | Crew planes 81.03 m / 243.08 m from core; shadow covers both (§2.3) | DEFINED geometrically; min-distance confirm RULING (R2) |
| 17 | Emergency shutdown / venting | Quench path, tritium containment, decay-heat rejection | Tritium inventory: startup 479.2 kg + blanket hold-up (blanket study); all-stop doctrine (record) | Partially DEFINED; vent routing paper detail open |
| 18 | Micrometeoroid / damage | Facet/segment isolation after puncture | Bus already segmented ×20 (ruling 1); radiator 511 facets | DEFINED in principle; isolation valving not in record |
| 19 | Plasma-drive propellant feed | 12,000 t propellant, fore/aft tanks → stern drive | 12,000 t of record, split fore and aft | DEFINED (mass/stations); feed routing paper detail open |
| 20 | Ship-systems power draw | Ship loads on the 54.033 GW ledger | Draw is real but **unallocated** in the ledger (master open item) | BLOCKED — RULING (R4) |

**Corrections/extensions to the old list, stated:** old #12 (stern
exhaust) is split into the thrust path (new #2) and plume keep-out (#13),
because the record doctrine separates them. Old #1 is split into drum
mounts (#1) and thrust structure (#2) for the same reason. New #15
(navigation/aiming) and #19/#20 (propellant feed, ship-systems power)
were missing from the old list although all three are on record as real
interfaces. Old #3's open question (cone half vs full angle) is closed in
§5. Old #2's bubble-position scenarios are superseded in §2.2.

---

## 5. Cone reading — closed by arithmetic

Paper Work A carried "57.9°: half-angle or full cone?" as a ruling
pending. It does not need a ruling; the record already answers it. The
record patch area is 415.3 m² per crystal on the 6,647.6 m² bubble
surface. Reading 57.9° as the **full** cone angle (half-angle 28.95°):
solid angle 0.7851 sr = 6.25% of the sphere → patch **415.33 m²** ✔.
Reading it as the half-angle gives 1,557.5 m² — 3.75× the record patch.
**57.9° is the full cone angle.** The instant-union coverage of record
(76.4% aligned / 76.8% offset, swept 80.5%) stands unchanged; the twenty
6.25% patches overlap, which is why they do not sum to 125% coverage.

---

## 6. Mass statement — record totals kept separate

| Figure | Value | Standing |
|---|---|---|
| Engine known mass | **3,504.3 t** | RECORD total — unchanged |
| Ship displacement | **151,696 t** | RECORD total — unchanged |

Integration hardware that is **parametric or beside-record, in neither
total** (not merged, not added, by this package or any other):

- Blanket system 3,208.5 t (blanket study design point, incl. +15%
  structure allowance ASSUMPTION)
- Shield layers 2 and 3 — **not yet sized** (follow-on study)
- Radiator 51.06–2,553.0 t (areal density sweep 1–50 kg/m², Paper Work A)
- Facet system at ruled values 32.8–40.0 t (ruled re-run package)
- Startup tritium 479.2 kg ≈ 0.48 t (blanket study)
- Drum mounts, thrust structure, bus routing, coolant hardware — no mass
  of record; none invented here

If Brian ever rules these into a total, that is a new record made by his
ruling — not by arithmetic in a package.

---

## 7. Rulings Brian still owes on integration

Each with a recommendation. None is decided here.

- **R1 — Bubble centre position.** Confirm the bubble centre sits on the
  engine at the three-quarter station (§2.2), superseding Paper Work A's
  stern scenarios. *Recommendation: confirm — it is the only reading
  consistent with the layout of record.*
- **R2 — Crew minimum distance / shield line.** Rule that all crew
  spaces stay forward of the shadow-shield line (nearest crew plane
  81.03 m from the core, as laid out). *Recommendation: rule it — the
  geometry already complies, and the ruling fixes the shield design
  point for the layer-2/3 study.*
- **R3 — Radiator area definition.** Is 51,060 m² the radiating area or
  the physical panel area, and do panels radiate from one face or two?
  *Recommendation: radiating area, two-face panels — physical panel
  area 25,530 m², halving the deployment problem.*
- **R4 — Ship-systems power allocation.** Name the ship loads' share of
  the 54.033 GW ledger, including the plasma drive's power. This is the
  ruling that unblocks a thrust figure (§3.2) and closes interface #20.
  *Recommendation: allocate the drive and ship systems explicitly as
  ledger lines, even as paper allowances — an unallocated draw is the
  ledger's biggest soft spot.*
- **R5 — Ship spin/precession rate.** Name the ship's operating rate
  (or rule the ship non-rotating), so the gyro coupling
  1.108×10⁹·ω·Ω N·m becomes a number the drum mounts can be checked
  against. *Recommendation: if the ship does not spin by design, rule
  rate = 0 for the ship herself (the engine's own 0.50/0.50 RPM is
  internal) and the coupling closes as a mount-load item.*

---

## 8. Honest status

Paper and arithmetic only. Verified here: record burn and bus figures,
bubble/ring geometry, cone reading, radiator area at ε = 0.90, shadow
geometry against the layout of record. Parametric only: shield standoff
sweep, dose target, radiator areal density. **Not done and not claimed:**
neutron/gamma transport, achieved TBR (estimated only, in the blanket
study), achieved dose, thrust rating, layer-2/3 shield sizing, structural
design of mounts or thrust structure, manufacturing, deployment.
**Ship integration is NOT closed by this package** — five rulings (R1–R5)
remain Brian's. **Negative-energy source: OPEN.**
