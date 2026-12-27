# Ship Thrust Run — 2026-12-27

**What this run is.** Brian's order (voice call, 2026-12-27): run what his ship
actually does inside the Fuchs et al. 2024 positive-energy shell — his thrust
against his mass, how fast she gets up to speed.

**Scope — read first.** The published Fuchs shell is constant-velocity and
unaccelerated. This run is the ship's own kinematics at Brian's numbers; it
does **not** extend the published solution to acceleration, and nothing here
changes his record or the Negative Balance status. Paper only.

---

## 1. Inputs — from the record only

Ship: **Event Horizon Galactic Carrier Rev 1**, mass **151,696 t**
(1.51696×10⁸ kg), held constant at all-up mass throughout (propellant burn-off
is not modelled in the kinematics; see §4 for the propellant ceiling).
Engine ledger: **54.03375 GW**.

### What the master file says about thrust

The record is explicit that **no thrust rating is of record**:

- `MASTER_FILE_COMPLETE.md` line 9486: "No thrust rating for the plasma drive
  is of record, so none is stated."
- Lines 952–954: "Thrust: NO plasma-drive thrust rating is of record and none
  is stated; load path of record runs stern bells -> raft -> longerons with
  CoM on the thrust axis (residual arm 0.05 m)."
- Lines 2923–2925 (§1.3, the split that governs the ship): "The **stern plasma
  engines move the ship**. All thrust and all delta-v belong to the plasma
  drive alone. — The **EVENT HORIZON ring engine makes the bubble only** — no
  thrust."

### The one exhaust figure the record carries

Lines 1026–1030 carry a **derived estimate, labelled in the record itself as
NOT of record**, and it is the only exhaust velocity anywhere in the file:

> "Derived estimate only, NOT of record: at the 5.000 GW drive allocation,
> exhaust of record (10 keV protons, 1.384e6 m/s, 1.44 N/MW) gives 7,200 N at
> eta = 1.00 (4.10 m/s delta-v per day) or 3,600 N at eta = 0.50; no thrust
> rating is of record."

So this run rests on **bounds built from that record-carried exhaust figure
and the record's power allocations** — not on a thrust rating of record,
because none exists. Every case below is labelled accordingly.

Record figures used:

| Input | Value | Source |
|---|---|---|
| Ship mass (all-up) | 151,696 t = 1.51696×10⁸ kg | record, ship total |
| Engine ledger | 54.03375 GW | record ledger |
| Plasma-drive power allocation | 5.000 GW | line 1005 (R4 ledger build, Path A carve-out) |
| Exhaust of record (derived estimate, NOT of record) | 10 keV protons, v_e = 1.384×10⁶ m/s, 1.44 N/MW | lines 1026–1030 |
| Propellant of record | 12,000 t (6,000 t fwd + 6,000 t aft) | line 9680 |

Relations used: jet power P = ½·ṁ·v_e², thrust F = ṁ·v_e = 2P/v_e
(× efficiency η); photon bound F = P/c; a = F/m.

Check: 2P/v_e at 5.000 GW = 2 × 5.000×10⁹ / 1.384×10⁶ = **7,225 N**, against
the record's carried 7,200 N (1.44 N/MW × 5,000 MW exactly) — the record's
rounded figure is used throughout, a 0.35% difference.

## 2. Thrust cases and acceleration

| Case | Basis | Thrust F | a = F/m | in g | Δv per day |
|---|---|---|---|---|---|
| **R2 — headline** | Record exhaust, 5.000 GW, η = 0.50 | 3,600 N | 2.3732×10⁻⁵ m/s² | 2.420×10⁻⁶ g | 2.050 m/s |
| R1 | Record exhaust, 5.000 GW, η = 1.00 | 7,200 N | 4.7463×10⁻⁵ m/s² | 4.840×10⁻⁶ g | 4.101 m/s |
| P | **Photon bound**, full ledger 54.03375 GW, F = P/c | 180.24 N | 1.1881×10⁻⁶ m/s² | 1.212×10⁻⁷ g | 0.103 m/s |
| U | **Upper bound (NOT of record)** — full ledger through the record exhaust, η = 1.00 | 78,083 N | 5.1474×10⁻⁴ m/s² | 5.249×10⁻⁵ g | 44.47 m/s |

Notes on the cases:

- **R1 cross-checks the record**: 4.101 m/s per day against the record's own
  stated 4.10 m/s per day at η = 1.00 (line 1029). The run reproduces the
  record's derived estimate exactly.
- **R2 is the headline** because η = 0.50 is the efficiency the record itself
  carries alongside this estimate.
- **Case U is an optimistic bound, not a record case**: it assumes the entire
  54.03375 GW engine ledger feeds the drive. The record allocates the drive
  5.000 GW; the rest is booked to the rings and crystals. It is shown only to
  bracket the best the numbers could ever do.
- **Case P** is the absolute floor for any drive spending the full ledger:
  light itself pushes no harder than P/c.

## 3. Getting up to speed — relativistic kinematics

Constant proper acceleration a, starting from rest (relativistic rocket
kinematics, mass held constant):

- proper (ship) time: τ = (c/a)·atanh(β)
- Earth-frame time: t = (c/a)·βγ
- Earth-frame distance: x = (c²/a)·(γ − 1)

### Headline case R2 (F = 3,600 N, a = 2.3732×10⁻⁵ m/s², c/a = 400,303 yr)

| Target | Proper time (ship) | Earth time | Distance covered |
|---|---|---|---|
| 0.1c | 40,164 yr | 40,232 yr | 2,017 ly |
| 0.5c | 219,889 yr | 231,115 yr | 61,927 ly |
| 0.9c | 589,333 yr | 826,521 yr | 518,054 ly |

### Other cases — times only (proper / Earth, years)

| Case | 0.1c | 0.5c | 0.9c |
|---|---|---|---|
| R1 (η = 1.00) | 20,082 / 20,116 | 109,944 / 115,557 | 294,667 / 413,261 |
| P (photon bound) | 802,233 / 803,580 | 4,391,986 / 4,616,213 | 11,771,153 / 16,508,673 |
| U (upper bound, not of record) | 1,852 / 1,855 | 10,138 / 10,655 | 27,171 / 38,106 |

## 4. The propellant ceiling — the honest limit on all of the above

The kinematics in §3 hold thrust constant. The record's own propellant supply
does not. By the record's own law (line 9680: Δv = v_e × ln(all-up / dry)):

- Mass ratio = 151,696 / 139,696 = 1.085901; ln = 0.082410
- **Δv ceiling = 1.384×10⁶ × 0.082410 = 114,055 m/s ≈ 114.1 km/s ≈ 3.80×10⁻⁴ c**
  on one full load of the 12,000 t propellant of record.
- Burn endurance of one load: ṁ = F/v_e = 5.2023×10⁻³ kg/s at R1 → **73.1 yr**;
  2.6012×10⁻³ kg/s at R2 → **146.2 yr**.

So at the headline acceleration the drive runs out of propellant after
~146 years and ~114 km/s of total Δv — roughly **0.04% of the way to 0.1c**.
The §3 times are what constant thrust *would* take with propellant supplied
without limit; they are kinematics, not a flight plan. (The record's narrative
mentions gathering interstellar hydrogen in flight; no collection rate is
sized anywhere in the record, so no credit is taken for it here.)

## 5. Bottom line

- The master file holds **no thrust rating of record** — the thrust gap is
  open in the record (R4: a thrust figure enters the record only once Brian
  names the drive's power split). This run therefore rests on the record's
  own derived exhaust estimate and on labelled power bounds.
- At those figures the ship accelerates at **2.42×10⁻⁶ g** (headline,
  η = 0.50): **0.1c in ~40,200 Earth years, 0.5c in ~231,000, 0.9c in
  ~827,000** — and her 12,000 t of propellant caps her real Δv at
  **~114 km/s** regardless.
- Even the not-of-record upper bound (whole ledger through the drive) only
  reaches 5.25×10⁻⁵ g. Under light speed, at Brian's numbers, she is a slow
  ship. The bubble was always the fast part; the plasma drive is trim and
  honest motion, exactly as the record's doctrine states.

**Scope — restated.** The published Fuchs shell is constant-velocity and
unaccelerated. This run is the ship's own kinematics at his numbers; it does
not extend the published solution to acceleration, and nothing here changes
his record or the Negative Balance status. Paper only.
