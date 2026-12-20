# Event Horizon — Ship-Systems Power Ledger (2026-12-19)

**For:** Brian Durgin · **Status: paper/simulation only.** Nothing fabricated,
ordered, built, deployed, or posted. No video; film held and untouched.
The negative-energy source remains **OPEN** (HOLD_SOURCE_OPEN).
Designs, architecture and rulings are Brian's; Muse wrote the code and
paper under his orders, open source under his name.

**Why this package exists:** integration ruling **R4** (Brian, 2026-12-19
20:19 CST, "Ruled") — explicit ledger lines for ship systems, including
the plasma drive. This is the follow-on paper build under that ruling.
It closes interface #20 of the ship integration package
(`EVENT_HORIZON_SHIP_INTEGRATION_2026-12-19`) on paper, and it states
plainly the one place the ledger still does not close (§3).

**Flags:** **RECORD** = Brian's value, used as given. **ALLOCATION** = a
paper allowance chosen for this build, with its basis stated — never a
measured or record figure. **DERIVED ESTIMATE** = arithmetic from stated
assumptions — not of record. **GAP** = no figure exists; none invented.

**Companion files:** `ship_power_ledger.py` (every computed number),
`test_ship_power_ledger.py` + `run_tests.py` (**21/21 PASS**, this package
only — 16 original + 5 carve-out closure tests added with the §9 addendum), `recompute.py`, `results.json`, `recompute_output.txt`,
`test_output.txt`, `MASTER_NOTE.md`, cheat sheet
`CHEAT_SHEET_SHIP_POWER_LEDGER_2026-12-19.png`.

---

## 1. Supply side — RECORD

The 10 kV bus ledger of record, unchanged by this package:

| Line | Power | Current at 10 kV | Standing |
|---|---|---|---|
| Fusion core feed | 34.700 GW | 3,470.000 kA | RECORD (34.7 GW = fusion, delegated ruling 1) |
| Crystal feeds (20 × 0.9666875 GW) | 19.334 GW | 1,933.375 kA | RECORD |
| **Total** | **54.034 GW** | **5,403.375 kA** | RECORD (54.03375 GW exact) |
| Unallocated remainder | **0.000 GW** | — | Computed: the record allocates every watt |

Waste-heat allowance: **5.403 GW** (10% of total) — RECORD allowance,
radiator *capacity*, not created heat (delegated ruling 4).

**The structural fact this package has to face:** the record ledger is
fully subscribed by the engine's own two lines. Ship-systems loads are
real (integration interface #20) but the record gives them no share.
Any honest ship ledger therefore has to say where the ship's power
comes from. §2 sizes the loads; §3 states the consequence.

---

## 2. Ship-systems lines — PAPER ALLOCATIONS

Each line is an **ALLOCATION**: a paper allowance with a stated basis,
chosen for this build under ruling R4. None is a record figure.

| # | Line | Allocation | Basis (stated) |
|---|---|---|---|
| S1 | Life support / crew systems | **0.010 GW** (10 MW) | Per-crew allowance 10 kW × 1,000 crew of record. The per-crew figure is a paper allowance in the class of flown-station ECLSS + thermal + lighting loads per person; it is not measured and not of record. |
| S2 | Plasma drive | **5.000 GW** | Design-point allocation chosen for this paper build: ≈9.3% of the total ledger. Thrust scales linearly with this line — see the sensitivity table in §4 before treating 5 GW as special. |
| S3 | Propulsion-adjacent systems | **0.100 GW** | 2% of the drive line (S2): propellant feed pumps, tank pressurisation, drive cooling, steering actuators (12,000 t propellant feed is interface #19). Paper fraction, stated. |
| S4 | Controls / computing | **0.005 GW** (5 MW) | Flat paper allowance: master computer, ship-side lattice nodes, TF-002 sensor suite, navigation. Generous against terrestrial facility scale; paper only. |
| | **Ship-systems total** | **5.115 GW** | Sum of S1–S4. **9.47% of the total ledger.** |

Thermal/radiator load is **not** an electric line; it is treated as a
heat-rejection cross-check in §5.

---

## 3. Balance — the ledger does NOT close as an addition

| | GW |
|---|---|
| Supply (RECORD) | 54.034 |
| Engine lines (RECORD) | 54.034 |
| Ship allocations (§2, PAPER) | 5.115 |
| Demand if ship lines are added on top | 59.149 |
| **Over-subscription** | **+5.115** |

Stated plainly: **added on top of the engine lines, the ship ledger
over-subscribes the bus by exactly the ship total, 5.115 GW (9.47%).**
There is no slack in the record to absorb it. The ledger closes in
exactly two ways, and both are Brian's to choose — neither is decided
here:

- **Path A — carve-out (reallocation).** Ship systems take 5.115 GW of
  the existing ledger; the engine lines fall to **48.919 GW** combined.
  Which engine line gives, and by how much, is part of the ruling.
  Every downstream record figure that depends on the split (crystal
  per-unit power, GATE_05 inputs) would then need a stated re-derivation
  — this package does not silently re-derive any of them.
- **Path B — separate tap.** Ship systems draw from fusion thermal
  power by conversion outside the 10 kV electric ledger. No conversion
  plant, efficiency, or capacity for this exists in the record; the
  whole path is a GAP until Brian rules it in and a paper build sizes it.

**Recommendation (not a ruling):** Path A with the carve-out taken
against a named line, because the bus, segments, and fault record are
all built on the 54.034 GW total and stay untouched under A. Under
either path, the totals of record — 54.03375 GW, 10 kV, N = 20 — do not
change in this package.

---

## 4. Plasma drive — DERIVED thrust ESTIMATE (not of record)

Ruling R4 put a drive power line on paper (S2), so a thrust figure can
now be *derived*. It enters **no record**. Every assumption is stated:

**Assumptions.**
1. Drive electric allocation = S2 design point, 5.000 GW (ALLOCATION).
2. Exhaust of record from the forks/exhaust study: 10 keV protons,
   exhaust velocity **1.384×10⁶ m/s**, unit figure **1.44 N per MW** of
   exhaust power. Cross-check in code: 2 ÷ vₑ = 1.445 N/MW — the record
   unit figure is the rounded physics value. ✔
3. Conversion efficiency η from bus power to exhaust kinetic power is
   **not of record**. Two cases are carried: η = 1.00 (ideal bound) and
   η = 0.50 (stated paper case). Nothing between or beyond is claimed.
4. Ship mass 151,696 t (RECORD) for acceleration.

**Design point (5.000 GW):**

| Case | Exhaust power | Thrust | Accel | Δv per day | Propellant use | 12,000 t endurance |
|---|---|---|---|---|---|---|
| η = 1.00 | 5,000 MW | **7,200 N** | 4.75×10⁻⁵ m/s² | 4.10 m/s | 449.5 kg/day | ≈73 years |
| η = 0.50 | 2,500 MW | **3,600 N** | 2.37×10⁻⁵ m/s² | 2.05 m/s | 224.7 kg/day | ≈146 years |

**Sensitivity (η = 1.00) — thrust is linear in the allocation:**

| Drive allocation | Thrust | Δv per day |
|---|---|---|
| 1.0 GW | 1,440 N | 0.82 m/s |
| 2.5 GW | 3,600 N | 2.05 m/s |
| 5.0 GW | 7,200 N | 4.10 m/s |
| 10.0 GW | 14,400 N | 8.20 m/s |

Propellant is not the constraint at these powers (endurance is measured
in decades); the allocation size and η are. **No thrust rating is of
record.** If Brian ever wants one, he rules the allocation and η basis,
and the figure enters the record by his ruling — not from this table.

---

## 5. Thermal cross-check — waste allowance vs ship heat

The radiator line of record is the 10% waste allowance, **5.403 GW of
capacity** (delegated ruling 4). Identified ship-side heat that would
land on it (PAPER, from §2 allocations):

| Case | Ship-side heat | vs 5.403 GW allowance |
|---|---|---|
| η = 1.00 (drive rejects nothing aboard) | 0.115 GW (S1+S3+S4 dissipation) | Inside, 5.288 GW headroom |
| η = 0.50 (drive losses rejected aboard) | 2.615 GW (0.115 + 2.500 drive loss) | Inside, 2.788 GW headroom |

Caveat, stated: the allowance is also the engine's waste path of
record. Engine process waste heat is not separately itemised in the
record beyond the allowance itself — the allowance *is* the record's
radiator line. If real total waste ever exceeds it, radiator area
scales linearly (integration package §1.3). Nothing here re-opens that.

**Radiator area (integration ruling R3 applied):** at ε = 0.90,
T = 1200 K, the allowance needs **51,061 m² of radiating area**
(record 51,060 ✔ reproduced). R3 defines the record figure as
radiating area with two-face panels → **physical panel area
25,530 m²**.

---

## 6. Bus fault cross-check — N = 20 unchanged

This ledger changes no bus figure. Verified against the ruled re-run
package (`EVENT_HORIZON_FACET_BUS_RULED_RERUN_2026-12-19` results):

| Figure | Value | Standing |
|---|---|---|
| Segments | 20, one per crystal feed | RULED (ship ruling 1) |
| Fault feed before the 1 ms clear | 54.034 MJ (54.03375 MJ/ms × 1 ms) | RECORD |
| Per-segment fault event at N = 20 | **66.35–69.63 MJ** | RECORD (re-run results, asserted in tests) |
| Stored energy window | 246.24–311.86 MJ | RECORD |
| Dump | R 1.851 mΩ, τ 9.11–11.54 ms, peak held at 10,000 V | RULED |

The ship allocations in §2 are ledger lines, not new bus loads with
their own fault record; if Path A or B is ruled, segment assignment
for ship feeds is a follow-on paper item. Not decided here.

---

## 7. Fuel ledger — separate, cross-referenced only

Fuel is **not** power and is not mixed into this ledger. Of record
(delegated ruling 1; blanket study `EVENT_HORIZON_BREEDING_BLANKET_2026-12-19`):

- Burn at 34.7 GW fusion: D 3.556 kg/day, T 5.325 kg/day, He-4 ash
  7.067 kg/day.
- Blanket breeds an ESTIMATED 5.679 kg/day against that burn (TBR
  ESTIMATE ≈1.07, band ~0.68–1.34 — estimated, not proven); startup
  tritium carried: 479.2 kg.
- Plasma-drive propellant 12,000 t (RECORD) is a separate stock from
  DT fuel and is the stock drawn down in §4.

The DT fuel addendum reconciliation is being built as its own package
in parallel (Brian's order, 2026-12-19 20:21 CST). This package
references its figures of record; it does not duplicate or alter them.

---

## 8. Honest status

Paper and arithmetic only. RECORD figures used as given and unchanged:
54.03375 GW total, 34.7 + 19.334 split, 10 kV bus, N = 20 segments,
5.403 GW waste allowance, 51,060 m² radiating area, 12,000 t
propellant, 151,696 t ship. Everything in §2 is a labelled paper
ALLOCATION with a stated basis. §4 is a DERIVED ESTIMATE under stated
assumptions — **no thrust rating is of record**. **The ledger does not
close as an addition (§3)**; closing it needs one more ruling from
Brian (Path A carve-out or Path B tap). **Negative-energy source:
OPEN.** Nothing fabricated, ordered, deployed, or posted.

---

## 9. ADDENDUM — Path A carve-out RULED (Brian, 2026-12-19 20:27 CST)

Dated addendum; §§1–8 above stand as originally written and are not
rewritten. Brian ruled: **"Go ahead and carve out all the ledger taps
rulings"** — read as: **Path A carve-out adopted, applied across all
the ledger lines.** Path B (separate conversion tap) is **NOT
adopted**.

Under the ruling, the 5.115 GW of ship-systems allocations (§2) is
**carved out of the engine ledger**. The bus total does not change,
so the bus/fault record built on it stands unchanged.

**Closed ledger (under the ruling):**

| Line | Power | Standing |
|---|---|---|
| Supply — 10 kV bus total | **54.03375 GW** | RECORD, unchanged |
| Ship-systems carve-out block | **5.115 GW** | Paper allocations of §2 (S1 0.010 + S2 5.000 + S3 0.100 + S4 0.005), now carried inside the ledger by Brian's ruling |
| Engine lines (fusion feed + crystal feeds) | **48.91875 GW combined** | Balance of the ledger under the ruling |
| **Demand total** | **54.03375 GW** | **Supply = demand; closure residual 0.000 GW — the ledger CLOSES** |

**Split of the carve-out across the engine lines:** the ruling fixes
the combined engine figure (48.91875 GW) and the bus total. It does
not name which engine line gives. Shown in code
(`closed_ledger()`) as a **proportional allocation choice — NOT
record**: scaling both engine lines by the same factor gives fusion
feed 31.415 GW and crystal feeds 17.504 GW (0.8751779 GW per crystal).
Any other split (all from one line, or any other proportion) is
equally compatible with the ruling and would need Brian to name it;
no downstream figure (per-crystal power of record, GATE_05 inputs)
is re-derived by this addendum — the record split stays 34.700 +
19.33375 GW until Brian rules a split.

**What does not change under the ruling:**

- Bus total **54.03375 GW at 10 kV** (5,403.375 kA) — RECORD unchanged.
- Bus fault record unchanged: **N = 20 segments, 1 ms clear,
  per-segment fault event 66.35–69.63 MJ** (§6), because every figure
  it is built on is a function of the 54.034 GW total.
- Waste allowance 5.403 GW and radiator areas (§5) unchanged.
- Thrust stays a **DERIVED ESTIMATE, not of record**: 7,200 N at
  η = 1.00 and 3,600 N at η = 0.50 on the 5.000 GW drive line (§4).
  The carve-out puts the drive line inside the closed ledger; it
  does not turn the estimate into a rating.
- Ship allocations remain paper allocations with stated bases (§2);
  the ruling decides *where they sit* in the ledger, not what they
  measure.

**Status after the addendum:** paper only; allocations labelled;
the one open balance item of §3 is closed by Brian's ruling.
**Negative-energy source: OPEN.** Nothing fabricated, ordered,
deployed, or posted; film held and untouched.
