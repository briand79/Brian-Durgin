# Event Horizon — Tritium Breeding Blanket Design Study (2026-12-19)

**For:** Brian Durgin · **Status: paper/simulation only.** Nothing fabricated,
ordered, built, or deployed. The negative-energy source remains **OPEN**
(HOLD_SOURCE_OPEN) — nothing in this study touches it. Designs, architecture
and rulings are Brian's; code by Muse under his orders.

**The ruling this study serves:** Brian, 2026-12-19 20:09 CST (ship track) —
ADOPT a tritium breeding blanket for the Event Horizon ship, reversing the
carry-as-stores ruling he had made one minute earlier (20:08 CST). Aboard the
ship, tritium is to be bred, not carried as the primary supply.

**Relation to the earlier record — stated plainly, not silently changed:**
the delegated rulings of 2026-12-19 held the PbLi blanket *illustrative and
OUT of the 002 bench record*, with no TBR claimed and tritium supply open,
and the ship blanket record untouched. This study is the ship-side adoption
Brian has now ruled. It does not reopen the 002 bench record. Where the
earlier "do it all" paper (Paper Work A) computed blanket shells
parametrically and claimed no TBR, this study (a) reproduces those shell
figures exactly from the same formulas, (b) picks a design point on stated
reasoning, and (c) adds a TBR **estimate** from a transparent paper model —
an estimate, never a proven value. The prior package's "no TBR claimed"
stance is superseded only to this extent: a TBR is now *estimated on paper*,
with every assumption listed in §3. It is still not measured, not
transport-calculated, and not proven.

**Companion files (same folder):** `breeding_blanket.py` (every number
below), `test_breeding_blanket.py` + `run_tests.py` (**23/23 PASS**, this
package only), `results.json`, `recompute_output.txt`, `test_output.txt`,
`MASTER_NOTE.md`, and the cheat sheet
`CHEAT_SHEET_BREEDING_BLANKET_2026-12-19.png`.

**Flags:** **RECORD** = Brian's value, used as given. **ASSUMPTION** = a
value chosen only to run the arithmetic, swept where it matters.
**ESTIMATE** = output of the paper model in §3 — only as good as its
assumptions.

---

## 0. Basis (RECORD, from the delegated-rulings record)

| Item | Value |
|---|---|
| Fusion core power | 34.7 GW |
| Neutron power | 27.799 GW |
| Neutron source rate | 1.2306×10²² n/s |
| Tritium burn | 5.325 kg/day (1,943.6 kg/yr) |
| Deuterium burn | 3.556 kg/day (1,297.9 kg/yr) |
| Helium-4 ash | 7.067 kg/day |
| Ship mass (RECORD total) | 151,696 t |
| Shielding requirement | 12.89 orders attenuation at 100 m (20 mSv/yr target), computed with **no blanket credit** |

The burn figures are recomputed from 34.7 GW in this package and reproduce
the record exactly (tests 1–3). Deuterium is **not** bred by any blanket —
it is still carried (1,297.9 kg/yr at full power). The blanket addresses
tritium only.

## 1. Design point — where the blanket sits and how thick

**Geometry ASSUMPTION (carried from Paper Work A):** spherical PbLi shell
around the core, inner radius R, thickness t; volume = (4/3)π[(R+t)³ − R³];
PbLi density 9,500 kg/m³, 0.6 wt% lithium (same assumed properties as the
prior package, so figures are comparable).

**Design point: R = 5.0 m, t = 0.8 m** (outer radius 5.8 m). Reasoning:

- **Radius 5 m** — the prior package's worked example, kept for continuity.
  Neutron flux falls as 1/r² and shell mass grows ~R²·t, so the blanket
  belongs as close to the core as structure allows; the same package showed
  a bubble-radius (23 m) shell would mass 32,267.6 t in PbLi alone — not a
  serious option. The record gives no core radius; 5 m is an assumption,
  and the radius sweep below shows the cost of moving it.
- **Thickness 0.8 m** — raised from the prior illustrative 0.5 m. A breeding
  zone must slow 14.1 MeV neutrons down and still hold enough ⁶Li in their
  path to capture them; published PbLi blanket concepts put the breeding
  zone in the ~0.5–1.0 m class. 0.8 m is the design choice; 0.5 m and
  1.0 m are swept so Brian can see the trade. Thickness enters the TBR
  model through the capture probability p₆ (§3) — a thinner blanket leaks
  more neutrons and breeds less; that coupling is stated, not hidden.

| Shell (PbLi) | Volume | PbLi mass | % ship mass |
|---|---|---|---|
| R 5 m, t 0.5 m (prior illustrative) | 173.31 m³ | 1,646.5 t | 1.09% |
| **R 5 m, t 0.8 m (DESIGN)** | **293.68 m³** | **2,790.0 t** | **1.84%** |
| R 5 m, t 1.0 m | 381.18 m³ | 3,621.2 t | 2.39% |
| R 3 m, t 0.8 m | 116.75 m³ | 1,109.1 t | 0.73% |
| R 10 m, t 0.8 m | 1,087.9 m³ | 10,334.9 t | 6.81% |
| R 23 m, t 0.5 m (prior, bubble radius) | 3,396.59 m³ | 32,267.6 t | 21.27% |

**Structure allowance ASSUMPTION:** +15% over PbLi mass for first wall,
shell structure, manifolds and extraction pipework = 418.5 t.
**Blanket system mass (design point): 3,208.5 t.**

## 2. Lithium inventory

Design blanket holds 16.74 t of lithium (0.6 wt% of 2,790.0 t PbLi).

**Enrichment ASSUMPTION: 90% ⁶Li** (design choice — natural lithium is
7.5% ⁶Li and breeds far too weakly at this scale; §3 shows the enrichment
sweep). ⁶Li inventory at design: **15,066 kg**. At 60% it would be
10,044 kg; at 30%, 5,022 kg.

## 3. Neutron economy and the TBR estimate

### 3.1 The model (every assumption on the table)

Per source neutron, in order:

1. **Coverage c** — fraction of source neutrons that enter the blanket at
   all; the rest stream out through ports, ring openings and gaps.
   **ASSUMPTION: c = 0.90** (swept 0.80–0.95).
2. **Lead multiplication μ** — Pb (n,2n) reactions add neutrons. **ASSUMPTION:
   μ = 0.30 extra neutrons per entering neutron** (swept 0.15–0.40), so each
   entering neutron becomes 1.30 neutrons inside the blanket.
3. **⁷Li breeding f₇** — fraction of entering neutrons that breed via
   ⁷Li + n → T + He-4 + n′ (needs a fast neutron, returns a slower one, so
   it costs no neutron). **ASSUMPTION at 90% enrichment: f₇ = 0.08** (less
   ⁷Li present; swept with enrichment in §3.3).
4. **⁶Li capture probability p₆** — fraction of the multiplied neutron
   population that ends captured in ⁶Li (each capture breeds one tritium
   and consumes the neutron). The remainder escapes the blanket or is
   captured parasitically. **ASSUMPTION at 0.8 m and 90% enrichment:
   p₆ = 0.85** (swept 0.70–0.92).

**TBR_local = f₇ + (1 + μ)·p₆** (per neutron entering the blanket)
**TBR_effective = c × TBR_local** (per tritium burned — the number that
must exceed 1)

### 3.2 Design-point result — ESTIMATE

| Case | c | μ | f₇ | p₆ | TBR_local | **TBR_effective (ESTIMATE)** |
|---|---|---|---|---|---|---|
| Low | 0.80 | 0.15 | 0.04 | 0.70 | 0.845 | **0.68** |
| **Design** | **0.90** | **0.30** | **0.08** | **0.85** | **1.185** | **1.07** |
| High | 0.95 | 0.40 | 0.12 | 0.92 | 1.408 | **1.34** |

**Design-point breeding rate: 5.679 kg/day against a burn of 5.325 kg/day.**

**Honest reading:** on the central assumptions the design point reaches
TBR ≈ 1.07 > 1. The plausible band around it — **roughly 0.68 to 1.34** —
crosses 1.0 in both directions. This estimate is a paper model with four
assumed parameters, not a neutron-transport calculation. It says the
design point is *in the regime where self-sufficiency is possible*, and
that the margin is thin. It does not prove the blanket breeds net tritium.
Only a transport calculation (spectrum, real geometry, coverage, first
wall) can move this from estimate to engineering value — the same caveat
the prior package stated, now with an estimate attached.

### 3.3 What moves the estimate (uncertainty drivers)

One-at-a-time swings of TBR_effective around the design point (1.07):

| Parameter | Low value → TBR | High value → TBR | Swing |
|---|---|---|---|
| p₆ (⁶Li capture prob.) | 0.70 → 0.89 | 0.92 → 1.15 | **largest** |
| Coverage c | 0.80 → 0.95 | 0.95 → 1.13 | large |
| μ (Pb multiplication) | 0.15 → 0.95 | 0.40 → 1.14 | large |
| f₇ (⁷Li breeding) | 0.04 → 1.03 | 0.12 → 1.10 | smaller |

Enrichment (with f₇ and p₆ moving together, as they physically do —
more ⁶Li means less ⁷Li and a higher capture probability):

| ⁶Li enrichment | TBR_effective (ESTIMATE) |
|---|---|
| 30% | 0.90 — below 1 |
| 60% | 1.01 — marginal |
| 90% (design) | 1.07 |

So the three levers that decide whether this blanket works are: **capture
probability** (thickness + enrichment), **coverage** (how much of the core
the blanket actually wraps — rings and ports are the enemy), and **lead
multiplication**. Enrichment below ~60% does not reach 1 in this model at
any swept coverage.

## 4. Fuel balance at the design point

Losses that eat the gross surplus (all ASSUMPTIONS, stated):

- **Extraction/processing loss:** 1% of bred tritium (swept nowhere — a
  single stated figure; at 2% the net surplus below roughly halves).
- **Radioactive decay:** tritium half-life 12.32 yr → 5.47% of held
  inventory per year. On the §5 startup inventory of 479.2 kg that is
  26.2 kg/yr = 0.072 kg/day.

| Line | kg/day |
|---|---|
| Bred at TBR 1.07 (ESTIMATE) | 5.679 |
| Burned | −5.325 |
| Extraction loss (1% of bred) | −0.057 |
| Decay on startup inventory | −0.072 |
| **Net surplus** | **+0.225** |

**Breakeven TBR = 1.024** (at the stated loss and inventory figures): below
an effective TBR of ~1.02 the ship consumes its carried inventory even
though it is "breeding". At exactly TBR = 1.00 the inventory declines
0.125 kg/day — the 479.2 kg startup load would last ~10.5 years and then
the core starves. In the model's **low case (TBR 0.68)** the deficit is
1.833 kg/day and the startup load lasts **0.72 years**. In the **high case
(TBR 1.34)** the net surplus is 1.655 kg/day.

## 5. Startup inventory — what still has to be carried

A breeding ship still starts life carrying tritium: the blanket breeds
nothing before first ignition, and the extraction plant does not reach
full rate on day one.

**Sizing ASSUMPTION: carry 90 days of full-power burn** to cover first
ignition, commissioning, and the breeding/extraction ramp with margin.
This is a stated sizing choice, not a ramp simulation.

- **Startup tritium: 90 × 5.325 = 479.2 kg (≈ 0.48 t)** — carried once,
  not per year. Compare the rejected carry-as-stores ruling: 1,943.6 kg
  for *every* year of full-power running, forever.
- **Doubling time** (time for the net surplus to breed a second startup
  load): at the design net surplus of 0.225 kg/day, **2,125 days ≈
  5.8 years**. At TBR 1.05 it stretches to ~9.5 years; at 1.15 it shortens
  to ~2.0 years. Doubling time is the honest measure of how much margin
  the TBR estimate really carries — at the design point it is years, not
  months, because the surplus is 4% of throughput, not 40%.

## 6. ⁶Li endurance

Breeding consumes ⁶Li (one atom per tritium bred through the ⁶Li route;
93.2% of design-point breeding runs through ⁶Li, 6.8% through ⁷Li).
⁶Li consumption at design: **10.56 kg/day**. Against the 15,066 kg
inventory, the upper-bound endurance is **1,427 days ≈ 3.9 years** —
an upper bound because it assumes every ⁶Li atom in the blanket is
reachable; real burnup limits (local depletion, extraction chemistry)
will shorten it. On that timescale the blanket needs lithium refresh,
enrichment top-up, or PbLi replacement — an operations item, flagged now,
not designed here.

## 7. Blanket and shielding — one neutron budget, no double counting

The shield study (Paper Work A §3) required **12.89 orders** of attenuation
at 100 m and took **no blanket credit** — it treated the full
1.2306×10²² n/s source as the shield's load. The blanket is the *first*
thing the neutrons meet, so the two must share one budget. Per source
neutron at the design point:

| Fate | Per source neutron |
|---|---|
| Streams through gaps/ports, never enters blanket (still 14.1 MeV) | 0.100 |
| Enters blanket | 0.900 |
| Created inside by Pb (n,2n) | +0.270 |
| Breeds via ⁷Li (neutron returned) | 0.072 |
| Breeds via ⁶Li (neutron consumed) | 0.9945 |
| Escapes blanket, slowed (parasitic-free remainder) | 0.1755 |
| **Total escaping the blanket zone** | **0.2755** |

Balance closes exactly (in 1.170 = consumed 0.9945 + escaped 0.1755, per
entering-plus-created neutron; test 13). A neutron captured in ⁶Li is
counted **once** — as bred fuel — and is gone from the shield's load; it
is never also counted as shield attenuation.

On a pure neutron-count basis the blanket removes 72.45% of the source
before the shield, worth **0.56 orders** — which would reduce the 100 m
requirement from 12.89 to ~12.33 orders *if* count credit were taken.
**It is not taken**, for two stated reasons: (1) the 10% gap-streaming
neutrons are still full-energy 14.1 MeV and dominate dose out of
proportion to their count; (2) lead inelastic scattering in the blanket
produces capture/inelastic gammas the neutron count ignores (the ⁶Li
capture itself is gamma-free, which helps, but Pb is not). **The 12.89
orders stands as the shielding requirement; the blanket's attenuation is
unclaimed margin.** The shield design neither gains nor loses anything on
paper from this study — and the blanket gets no shielding credit it has
not earned through transport calculation.

One genuine interaction to flag: blanket and shield compete for the same
space and mass budget near the core, and the blanket's 2,790 t of PbLi is
itself part of why a shadow-shield-only layout stays attractive. Layout
is an interface decision for Brian, not made here.

## 8. Ship mass — beside the record, not in it

- Ship RECORD total: **151,696 t — unchanged by this study.**
- Blanket system (design point): **3,208.5 t** (2,790.0 t PbLi + 418.5 t
  structure allowance).
- **Beside-total, if Brian later folds the blanket into the ship record:
  154,904.5 t (+2.12%).** Stated beside the record only. Nothing in this
  package changes the ship total.

## 9. Open items (not designed, not claimed)

- Neutron transport calculation (the step that turns §3's estimate into
  an engineering TBR) — spectrum, real coverage geometry vs rings/ports,
  first-wall material and thickness.
- Tritium extraction route from PbLi, permeation barriers, inventory
  accountancy and the shipboard tritium inventory limit.
- PbLi corrosion / MHD pressure drop in the core's 5 T field environment,
  coolant choice, blanket module replacement under 14.1 MeV damage.
- The §1.3 thermal-ledger flag from Paper Work A is untouched by this
  study and still awaits Brian's ruling (conversion waste vs the record
  radiator).
- Startup tritium *source* (where the first 479.2 kg comes from) — a
  supply question, outside this study.

## 10. Honest status

Paper/simulation only. Verified by recomputation: record burn and neutron
figures; prior package blanket shells reproduced exactly. Estimated on
stated assumptions: TBR ≈ 1.07 at the design point (band ~0.68–1.34),
breeding 5.679 kg/day, net surplus +0.225 kg/day, breakeven TBR 1.024,
doubling ~5.8 years, ⁶Li upper-bound endurance ~3.9 years. **Not done and
not claimed:** neutron transport, achieved TBR, extraction design,
fabrication, deployment. **Negative-energy source: OPEN.**
