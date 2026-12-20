# Event Horizon — D–T Fuel Addendum (rebuilt and reconciled, 2026-12-19)

**For:** Brian Durgin · **Status: paper/simulation only.** Nothing fabricated,
ordered, built, or deployed. The negative-energy source remains **OPEN**
(HOLD_SOURCE_OPEN); the manufacturing gate stays **CLOSED**. Designs,
architecture and rulings are Brian's; code by Muse under his orders.

**Ordered by:** Brian, 2026-12-19 20:21 CST — "Go ahead and do the DT fuel
addendum."

**Companion files (same folder):** `dt_fuel_addendum.py` (every number
below), `test_dt_fuel_addendum.py` + `run_tests.py` (**22/22 PASS**, this
package only), `results.json`, `recompute_output.txt`, `test_output.txt`,
`RECOVERED_ORIGINAL_DT_FUEL_ADDENDUM_2026-12-19.md` (the recovered
original, byte-identical), `MASTER_NOTE.md`, and the cheat sheet
`CHEAT_SHEET_DT_FUEL_ADDENDUM_2026-12-19.png`.

**Flags:** **RECORD** = Brian's ruled value, used as given. **ESTIMATE** =
paper-model output, only as good as its stated assumptions.

---

## 1. Drive search — the original was found, in the trash

Brian's Gemini-era DT fuel addendum was in Drive `01_Event_Horizon` on the
morning of 2026-12-19 and gone by ~13:21 CST; the pickup package built that
afternoon continued from the record because name and full-text searches
found nothing. Searched again 2026-12-19 20:21 CST (name searches:
`DT_FUEL`, `DT`, `tritium`, `fuel`, `addendum`; full-text search:
`tritium`):

- **Not found** anywhere in live Drive. The only DT-fuel item in live
  Drive is the pickup package itself
  (`EVENT_HORIZON_DT_FUEL_PICKUP_2026-12-19.zip`, Drive EVENT HORIZON).
- **Found in Drive trash:** `EVENT_HORIZON_DT_FUEL_ADDENDUM_2026-12-19.md`,
  3,874 bytes, last modified 2026-12-19 12:17 CST, formerly in the
  `Event Horizon` folder. A byte-identical copy (MD5
  `2dd1723c496749eb0be9b8ac70f04743`) is preserved in this package as
  `RECOVERED_ORIGINAL_DT_FUEL_ADDENDUM_2026-12-19.md`. The trashed
  original was **not** restored or modified — recovery of the trash item
  itself is Brian's call.

This rebuilt addendum supersedes neither silently: §2 reconciles the
recovered original line by line against the current record, and the
original's text stands in this package exactly as recovered.

## 2. Reconciliation — the original's premise was superseded the same day

The recovered original was written in the morning, before the delegated
rulings. Its central premise — **the whole 54.033 GW ledger treated as
fusion power** — was superseded that afternoon by delegated ruling 1
(2026-12-19): **34.7 GW = fusion power**; the ledger is 34.7 fusion +
19.334 crystals (54.03375 GW exact). Every fuel figure in the original is
therefore overstated by the factor 54.033 / 34.7 = 1.5573. The correction
is a pure rescale by 34.7 / 54.033 = 0.64220 — the original's arithmetic
was internally consistent; its premise was replaced.

| Figure | Recovered original (54.033 GW as fusion) | **Current record (34.7 GW fusion)** | Verdict |
|---|---|---|---|
| Tritium burn | 8.29 kg/day | **5.325 kg/day** | Corrected (×0.64220) |
| Deuterium burn | 5.54 kg/day | **3.556 kg/day** | Corrected |
| Neutron power | 43.28 GW | **27.799 GW** | Corrected |
| Alpha power | 10.75 GW | **6.901 GW** | Corrected |
| Wall loading at R = 23 m | 6.51 MW/m² | **4.18 MW/m²** | Corrected |
| Radius for 1.0 MW/m² | 58.69 m (117.37 m Ø) | **47.04 m (94.07 m Ø)** | Corrected |
| η = 0.50 column (108.066 GW fusion) | Presented as open | **Moot** | Ruling 1 settled 34.7 GW = fusion, not electrical; the rejected alternative on record is 34.7 electrical at 40% → 86.750 GW fusion |
| 16-crystal baseline column (50.167 GW: T 7.70, D 5.14, n 40.19, α 9.98) | Historical | Historical | Same superseded premise; the 16-crystal record itself is superseded — kept as history, not recomputed |

The original's §3 conclusion survives in direction: even corrected, a
1.0 MW/m² spherical first wall needs a 94.07 m diameter — about **2.04×**
the ruled 46 m engine-only bubble (the original said 2.55× on its
premise). The bubble ruling is untouched by this; wall loading at the
bubble surface is a load figure, not a bubble-size claim.

**Original's open items — status now:** fusion-to-ledger η — **closed**
by ruling 1. Tritium breeding blanket — **adopted for the ship** (Brian,
2026-12-19 20:09 CST; §4). Neutron shielding — **layered shadow shield
ruled** (Brian, 2026-12-19 evening) with the 12.89-orders-at-100 m
requirement standing and no blanket credit taken. Core radius / first-wall
geometry — **still open**. Lawson τ_E ≥ 3.0 s proof — **still open**.
Negative-energy source — **OPEN**. Manufacturing — **CLOSED**.

**Pickup package reconciliation (2026-12-19 13:21 CST):** every pickup
figure checks against the record at record precision (D 3.556, T 5.325,
neutron 27.799 GW, alpha 6.901 GW, flux 1.851×10¹⁸ n/m²/s at 23 m, bus
currents below). Two pickup lines are superseded by tonight's rulings and
are corrected here: "shielding/blanket design not on record, open" and
"blanket/lithium inventory not on record, open" — the blanket is now
designed on paper (§4) and the shield concept is ruled. The pickup's
per-year figures used a 365.25-day year; this addendum uses 365 days to
match the blanket study (difference 0.07%, immaterial, stated so the two
packages read consistently).

## 3. Fuel burn and power split — current record

D + T → He-4 (3.5 MeV) + n (14.1 MeV), 17.6 MeV per reaction, at the
ruled fusion power of **34.7 GW**:

| Quantity | Value |
|---|---|
| Reactions | 1.2306×10²² /s |
| Neutron power (14.1/17.6) | **27.799 GW** |
| Alpha power (3.5/17.6) | **6.901 GW** |
| Deuterium burn | **3.556 kg/day** (1,297.9 kg/yr) |
| Tritium burn | **5.325 kg/day** (1,943.6 kg/yr) |
| Helium-4 ash | 7.067 kg/day |
| Neutron mass flow | 1.781 kg/day |
| Neutron flux at 23 m (46 m bubble surface) | 1.851×10¹⁸ n/m²/s |

**Neutron wall loading** (spherical, at 27.799 GW neutron power):

| Radius R | Area 4πR² | Loading |
|---|---|---|
| 2 m | 50.27 m² | 553.1 MW/m² |
| 5 m | 314.16 m² | 88.5 MW/m² |
| 10 m | 1,256.64 m² | 22.1 MW/m² |
| 23 m (46 m bubble) | 6,647.61 m² | **4.18 MW/m²** |

**Radius for 1.0 MW/m²:** R = √(P_n / 4πq) = **47.04 m** (94.07 m Ø;
required area A = P_n/q = 27,799 m²).

## 4. Breeding balance — tonight's blanket ruling folded in

The ship blanket (adopted 2026-12-19 20:09 CST) is the ship-side design;
the 002 bench blanket stays illustrative and out of the 002 record
(delegated ruling 2, unchanged). Blanket design point (from the blanket
study, same evening): PbLi shell R 5.0 m × 0.8 m, 90% ⁶Li enrichment,
**TBR_effective ≈ 1.07 — ESTIMATE, not proven** (paper model band
~0.68–1.34; breakeven TBR 1.024). Balance at the design point:

| Line | kg/day |
|---|---|
| Bred at TBR 1.0665 (ESTIMATE) | 5.679 |
| Burned | −5.325 |
| Extraction loss (1% of bred) | −0.057 |
| Decay on startup inventory | −0.072 |
| **Net surplus** | **+0.225** |

- **Startup inventory: 479.2 kg** carried once (90 days of full-power
  burn, stated sizing assumption) — against 1,943.6 kg *per year* under
  the reversed carry-as-stores ruling.
- **Doubling time ≈ 5.8 years** at the design surplus.
- **Endurance if the estimate is wrong:** low case (TBR 0.676) — startup
  load lasts **0.72 years**; at exactly TBR 1.00 — **10.5 years**;
  ⁶Li upper-bound endurance ~3.9 years (blanket study).
- **Deuterium is not bred** — carried at **1,297.9 kg/yr** at full power.

## 5. Tritium decay on stored inventory

Tritium half-life 12.32 yr → **5.47% of held inventory decays per year**,
independent of burn. On the 479.2 kg startup inventory that is
26.2 kg/yr = **0.072 kg/day** (already charged in §4). Stored inventory
if never burned: 479.2 kg → 453.0 kg after 1 yr → 361.7 kg after 5 yr →
273.0 kg after 10 yr. Decay heat: **~325 W/kg** (from the 5.7 keV mean
beta energy), so the startup inventory alone radiates **~155.8 kW** of
decay heat that storage must reject — a storage-design load, stated here
so it is not discovered later.

## 6. Bus / voltage check (carried from the pickup, re-verified)

Gemini-era 002H `bus_current_ka` returned power × 10⁶ / kV — amps
labelled as kiloamps, 1000× too large. It was **never called** in 002H,
and this package re-confirms it: a code search of the local GitHub repo
copy (`~/workspace/Brian-Durgin`) finds no `bus_current_ka` in any filed
code, and every filed bus figure matches the corrected formula
kA = GW × 10³ / kV. A regression test in this package pins the 1000×
ratio so the bug cannot quietly return. At the ruled 10 kV: **total
5,403.3 kA, core/copper Z 3,470 kA, per crystal 96.67 kA** — the rulings
sheet exactly. **No filed figure used the buggy function.**

## 7. Still open

- Core radius and first-wall geometry ruling.
- Neutron transport calculation (turns the §4 TBR estimate into an
  engineering value) and tritium extraction design.
- Lawson confinement proof (τ_E ≥ 3.0 s) — the original's flag, still open.
- Startup tritium source (where the first 479.2 kg comes from).
- Negative-energy source: **OPEN** (HOLD_SOURCE_OPEN). Manufacturing:
  **CLOSED**.

## 8. Honest status

Paper/simulation only. Verified by recomputation: record burn, neutron
and alpha figures; wall loadings; the recovered original's headline
figures reproduced exactly under its own premise, then corrected by the
record's scale factor. Estimated on stated assumptions (blanket study):
TBR ≈ 1.07, breeding 5.679 kg/day, net surplus +0.225 kg/day, doubling
~5.8 years. **Not done and not claimed:** neutron transport, achieved
TBR, extraction design, fabrication, deployment. This addendum is a
rebuild reconciled to the current record — it is not the lost original,
and it does not pretend to be; the original is preserved beside it,
recovered from Drive trash.
