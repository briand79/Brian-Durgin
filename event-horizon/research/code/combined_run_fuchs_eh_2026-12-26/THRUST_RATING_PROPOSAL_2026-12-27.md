# Thrust Rating Proposal — 2026-12-27

**PROPOSAL — NOT OF RECORD.** This document proposes a thrust rating for the
stern plasma drive, worked out on paper from Brian's record figures at his
order (voice call, 2026-12-27). Nothing here is adopted into the record. The
master file is not edited by this proposal. The rating takes effect only if
Brian rules it in.

---

## 1. Why this proposal exists

The record states three times that no thrust rating is of record
(`MASTER_FILE_COMPLETE.md` line 9486; lines 952–954; lines 2923–2925 — the
stern plasma engines move the ship, the ring engine makes the bubble only, no
thrust). The ship thrust run of 2026-12-27 therefore had to rest on bounds.
This proposal works out the rating those bounds point to, from the record's
own figures, so Brian can rule on a number instead of a gap.

## 2. Inputs — record figures only

| Input | Value | Source |
|---|---|---|
| Plasma-drive power allocation | 5.000 GW | master file line 1005 (R4 ledger, Path A carve-out) |
| Exhaust of record (derived estimate, labelled NOT of record in the file) | 10 keV protons, v_e = 1.384×10⁶ m/s, 1.44 N/MW | lines 1026–1030 |
| Propellant of record | 12,000 t (6,000 t fwd + 6,000 t aft) | line 9680 |
| Ship all-up mass | 151,696 t = 1.51696×10⁸ kg | record, ship total |
| Ship dry mass (all-up − propellant) | 139,696 t | derived from the two lines above |

Relations used: F = η × (1.44 N/MW) × P; ṁ = F / v_e; burn time =
propellant / ṁ; a = F / m (all-up); Δv = v_e × ln(all-up / dry).

## 3. The arithmetic

Record cross-check: 1.44 N/MW × 5,000 MW = **7,200 N** at η = 1.00 — the
record's own carried figure (line 1029). (The unrounded 2P/v_e =
2 × 5.000×10⁹ / 1.384×10⁶ = 7,225 N; the record's rounded 7,200 N is used
throughout, a 0.35% difference.)

| Quantity | η = 1.00 | η = 0.50 |
|---|---|---|
| Thrust F | 7,200 N | 3,600 N |
| Mass flow ṁ = F / v_e | 5.2023×10⁻³ kg/s (5.202 g/s) | 2.6012×10⁻³ kg/s (2.601 g/s) |
| Full-power burn time on 12,000 t | 2.3067×10⁹ s = 26,697 days ≈ **73.1 yr** | 4.6133×10⁹ s = 53,395 days ≈ **146.2 yr** |
| Acceleration a = F / 151,696 t | 4.7463×10⁻⁵ m/s² | 2.3732×10⁻⁵ m/s² |
| Acceleration in g | 4.840×10⁻⁶ g | 2.420×10⁻⁶ g |
| Δv per day | 4.101 m/s | 2.050 m/s |

Total Δv (rocket equation, either η — η sets the burn time, not the total):

- Mass ratio = 151,696 / 139,696 = 1.085901; ln = 0.082410
- **Δv = 1.384×10⁶ × 0.082410 = 114,055 m/s ≈ 114.1 km/s ≈ 3.80×10⁻⁴ c**

## 4. Proposed rating

> **Proposed rating (for Brian's ruling): stern plasma drive, 5.000 GW
> allocation, F = 7,200 N at η 1.00 / 3,600 N at η 0.50, v_e = 1.384×10⁶ m/s,
> propellant 12,000 t, total Δv ≈ 114 km/s.**

## 5. What this proposal does not do

- It does not change the record, the ledger, or the Negative Balance status.
- It does not give the ring engine any thrust — the record's split stands:
  stern plasma engines move the ship, the ring engine makes the bubble only.
- The exhaust figure it rests on is the record's own derived estimate,
  labelled NOT of record in the master file; if Brian rules this rating in,
  that estimate is what he is ruling in with it.

**PROPOSAL — NOT OF RECORD until Brian rules.**
