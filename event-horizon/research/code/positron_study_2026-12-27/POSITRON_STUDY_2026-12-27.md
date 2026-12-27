# POSITRON STUDY — 2026-12-27

Paper study only, on Brian's order ("Can we add positrons to my formulas and make sure that it works?").
PROPOSAL — NOT OF RECORD. The master file was not edited and nothing was pushed anywhere.
Numbers of record used: D–T fusion core T = 10 keV, n = 1×10²⁰ m⁻³, B = 5 T; engine ledger 54.03375 GW; proton core runs the crystals; propellant of record 12,000 t.

## 1. What is already in the record

Searched `MASTER_FILE_COMPLETE.md` (26,717 lines) for: positron, antimatter, anti-matter, annihilation, pair production, pair creation, antiparticle, antiproton, beta-plus.

- **Positrons: nothing.** No positron term, no positron formula, no antimatter term anywhere in the file.
- **Annihilation: one mention, in prose only** (line 17444, the negative-energy hunt narrative): "Burning, fusing, or annihilating matter rearranges positive energy into positive energy; negative density is a property of the vacuum state itself, never of fuel." So annihilation has already been weighed in the record — as a positive-energy process, in the Negative Balance context — but it was never written into the engine formulas.

## 2. The three doors positrons could enter by

1. **Made inside the core by heat** (thermal pair production).
2. **Made inside the core as a reaction product** (a fusion branch or decay that emits positrons).
3. **Made elsewhere, carried aboard, and annihilated as a power term** in the ledger.

Each door is run below.

## 3. The numbers (python3, arithmetic shown)

### Door 1 — Thermal pair production at 10 keV: does not happen

- Making one electron–positron pair costs 2 × 0.511 MeV = **1.022 MeV**, minimum.
- The core's thermal energy is kT = **10 keV** per particle.
- 1,022 keV ÷ 10 keV = **102.2** — a thermal particle carries about **1/102 of the energy needed** to make a pair.
- The fraction of particles in the Maxwell tail above threshold goes as exp(−102.2) ≈ **4×10⁻⁴⁵** (4.7×10⁻⁴⁴ with the Maxwell prefactor).
- At the density of record, n = 1×10²⁰ m⁻³, that is ~10⁻²⁴ particles per cubic metre above threshold. **Zero, for any practical purpose.** The core cannot make its own positrons from heat. The 5 T field does not change this — a magnetic field confines charged particles, it does not add the missing factor of ~100 in energy.

### Door 2 — Positrons as a core reaction product: none in a D–T core

- D + T → ⁴He + n (17.6 MeV): **no positron.**
- D + D → ³He + n, and D + D → T + p: **no positron in either branch.**
- Tritium decay is beta-**minus** (it emits an electron, the opposite sign).
- The one common fusion reaction that does emit a positron is p + p → D + e⁺ + νₑ — the solar proton–proton chain. Brian's core of record is D–T; there is no pp burning in it to harvest.
- (Trace note: the rare radiative branch D + T → ⁴He + γ, branching ~10⁻⁵, emits a ~16.6 MeV gamma that can pair-produce in surrounding matter. That is a diagnostic-level trace, not a power source — it returns a negligible fraction of a negligible branch.)
- Bremsstrahlung photons above 1.022 MeV carry the same exp(−102.2) suppression as Door 1. **No in-core positron source exists in the design of record.**

### Door 3 — Carried aboard and annihilated: the arithmetic closes, the supply does not

Annihilation energy per pair:

- E_pair = 1.022 MeV = 1.022×10⁶ × 1.602×10⁻¹⁹ J = **1.637×10⁻¹³ J per pair** (two 511 keV gammas). Check: 2mₑc² = 2 × 9.109×10⁻³¹ kg × (2.998×10⁸ m/s)² = 1.637×10⁻¹³ J. ✓

Pairs per second for a power target (pairs/s = P ÷ E_pair):

- 1 GW: 1×10⁹ ÷ 1.637×10⁻¹³ = **6.11×10²¹ pairs/s**
- Full ledger, 54.03375 GW: **3.30×10²³ pairs/s**

Positron mass flow that implies (positrons only, mₑ = 9.109×10⁻³¹ kg):

- 1 GW: 6.11×10²¹ × 9.109×10⁻³¹ = 5.56×10⁻⁹ kg/s = **0.176 kg of positrons per year**
- 54.03375 GW: 3.01×10⁻⁷ kg/s = **9.49 kg of positrons per year** (0.0095 t/yr)

Against the propellant of record:

- At full ledger power the positron burn is **0.0095 t/yr**, so 12,000 t of positrons would last **~1.26 million years**. Mass is not the problem — annihilation is the densest energy term there is: c² = 8.99×10¹⁶ J/kg, about **265× D–T fusion per kilogram** (D–T ≈ 3.4×10¹⁴ J/kg of fuel).

Where it breaks — supply and storage:

- The pairs cannot be made by the ship (Doors 1 and 2 are closed), so every positron must be produced somewhere else and carried. Production costs at least the 1.022 MeV per pair that annihilation gives back: **positrons are a storage medium, not an energy source.** Run through the ledger, the term adds no new energy — it only stores energy made by something else, at the highest density physics allows.
- Real supply: a generous laboratory-scale positron source delivers ~10¹⁰ e⁺/s. Fully annihilated, that is 1.6×10⁻³ W — a fraction **3×10⁻¹⁴** of the 54.03375 GW ledger. The gap between real positron supply and the rate the ledger would need (3.30×10²³ /s) is about **13 orders of magnitude**.
- Storage: positrons annihilate on contact with ordinary matter, so they cannot sit in a tank like the 12,000 t of record propellant; they would have to be held in magnetic/electric traps (the 5 T core field is the right kind of tool, on paper), and demonstrated trap inventories are ~10¹⁰ particles against a burn rate of 10²³ per second.

## 4. Effect on the Negative Balance

- Annihilation energy is **positive** energy: +1.022 MeV per pair, released as gamma rays. A positron term is ordinary positive-energy antimatter, exactly as the record already states at line 17444.
- **It moves the negative-energy gap by zero orders.** The Negative Balance stands unchanged: Balance CLOSED · Source OPEN (HOLD_SOURCE_OPEN). Positrons are not a candidate source and this study does not present them as one.

## 5. Verdict

- **As a way for the core to make positrons: it does not work.** At 10 keV the pair threshold is ~102× out of reach (tail fraction ~10⁻⁴⁴), and no D–T or D–D branch emits positrons. There is no positron term the core's own formulas can honestly carry.
- **As a carried power term: the arithmetic closes, the physics of supply does not.** The mass flow is tiny (9.49 kg/yr at the full 54.03375 GW) and the energy density is the best there is (c², ~265× D–T per kg) — but the positrons must be manufactured off-ship at an energy cost equal to everything they return, real production rates fall ~13 orders short of the ledger's burn rate, and they cannot be tanked like ordinary propellant. It works on paper as a **storage term, not a source term**, and only at laboratory scale, not at ledger scale.
- **On the Negative Balance: no effect.** Positive energy only; gap moved zero orders.

Recommendation for Brian's ruling: if positrons are added at all, they belong in the formulas labelled as what they are — an externally supplied annihilation **storage** term, E = Ṅ × 1.022 MeV, positive energy, no source claimed — not as a core product and not as any part of the Negative Balance. Nothing in this study is adopted; it waits on Brian's word.
