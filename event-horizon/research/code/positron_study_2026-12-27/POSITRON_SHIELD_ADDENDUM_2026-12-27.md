# POSITRON SHIELD ADDENDUM — 2026-12-27

Paper study only, on Brian's order ("Can you go ahead and formulate that into my shields?").
PROPOSAL — NOT OF RECORD. The master file was not edited and nothing was pushed anywhere.
Companion to POSITRON_STUDY_2026-12-27.md, which found that positrons can only enter the
ledger as a carried, externally supplied annihilation **storage** term — E = Ṅ × 1.022 MeV,
positive energy. This addendum runs that term's gamma output through the shield of record.
It inherits the study's caveat: the supply for full-ledger annihilation does not exist
(real positron production falls ~13 orders short of the burn rate). The shield question
is run at the full term anyway, as ordered.

## 1. Shield of record (from MASTER_FILE_COMPLETE.md and the 2026-12-20 shield package)

- Layered shadow shield; layer order: (1) breeding blanket, (2) hydrogen-rich moderation
  layer — L2 borated polyethylene, 3.00 m, (3) dense gamma layer — L3 lead, 0.40 m.
- Attenuation of record: **16.260 orders** available vs **13.07 orders required** at the
  crew plane (81.03 m from core) — margin 3.19 orders. Tests 21/21 PASS (that package).
- Shield mass 5,742.9 t, carried beside the record; ship total stays 151,696 t.
- Those figures were computed against the D–T spectrum — 14 MeV neutrons and their
  capture gammas. That is a much harder shielding problem than 511 keV photons.

## 2. The gamma term (python3, arithmetic shown)

Full annihilation term from the positron study:

- Power: P = 54.03375 GW, all of it leaving as 511 keV gammas.
- Energy per pair: 1.022 MeV = 1.637×10⁻¹³ J → pairs/s = 5.403375×10¹⁰ ÷ 1.637×10⁻¹³
  = **3.30×10²³ pairs/s**.
- Two gammas per pair → photon rate = **6.60×10²³ photons/s** at 511 keV each.
  Check: 6.60×10²³ × 8.187×10⁻¹⁴ J = 5.40×10¹⁰ W ✓.

## 3. Attenuation of 511 keV gammas through the shield of record

Coefficients used (NIST XCOM mass attenuation coefficients at ~0.5 MeV, total,
narrow-beam / good-geometry exponential attenuation, I = I₀e^(−μx)):

- Lead: μ/ρ = 0.161 cm²/g, ρ = 11.34 g/cm³ → μ = 1.826 cm⁻¹ (HVL 3.80 mm — matches the
  published ~4 mm half-value layer for 511 keV in lead ✓).
- Polyethylene: μ/ρ = 0.0967 cm²/g, ρ = 0.95 g/cm³ → μ = 0.0919 cm⁻¹ (HVL 7.55 cm).

Layer by layer (blanket L1 not credited, matching the record's own practice of taking
no blanket credit in the shield budget):

- L2 borated polyethylene, 300 cm: μx = 0.0919 × 300 = 27.56 → **11.97 orders**.
- L3 lead, 40 cm: μx = 1.826 × 40 = 73.03 → **31.72 orders**.
- **Total: 43.69 orders.** Transmitted fraction 10⁻⁴³·⁷; transmitted power ~10⁻³³ W.
  For practical purposes, nothing gets through.

Against the shield's own figures of record:

- Required: 13.07 orders. The 511 keV term sees 43.69 orders — **margin ≈ 30.6 orders**
  beyond the requirement, and ≈ 27.4 orders beyond the shield's own 16.260-order
  D–T figure.
- Caveat, stated plainly: 43.69 orders is the narrow-beam number. In broad-beam
  geometry, scattered-photon buildup reduces the effective attenuation — realistically
  by a few orders in a stack like this, not by thirty. The verdict survives the
  correction with room to spare.

**Attenuation verdict: the shield of record holds against the annihilation gammas,
overwhelmingly. Stopping 511 keV photons is the easy part.**

## 4. Heat — the real problem, and it is separate from attenuation

- Every gamma the shield stops deposits its energy **as heat in the shield**. Attenuation
  does not make the energy go away; it moves it into the shield material.
- Geometry assumption, stated: annihilation at the core, gammas isotropic.
  - The shadow shield itself (15 m disc at 20 m standoff, geometry of record) intercepts
    a solid-angle fraction of (1 − cos θ)/2 = 0.0318 → **≈ 1.72 GW of heat into the
    shield disc** — inside the 5.403375 GW waste allowance on its own.
  - But the gammas that miss the disc do not leave the ship. They thermalise in hull,
    structure and equipment all over the vessel. At the full annihilation term,
    essentially the whole **54.03375 GW becomes heat aboard the ship**.
- Against the record: the 10% waste allowance is **5.403375 GW**, and the radiator of
  record (51,060 m² radiating area, ruling R3) is sized to reject heat at that scale.
  Full-ledger annihilation is **10.0× the entire waste-heat allowance** — the ship's
  heat rejection would need roughly ten times the radiating capacity of record.

**Heat verdict: yes — full-ledger annihilation is a shield-heat problem separate from
attenuation.** The shield stops the gammas with ~30 orders to spare and then has to
live with the energy as heat; at the whole-ship level the heat load is ten times what
the design's waste allowance and radiators are built for. Annihilation at a small
fraction of the ledger (≲ 5.4 GW total gamma power, i.e. ≲ 10% of the ledger) would
sit inside the existing allowance; at the full 54.03375 GW it does not.

## 5. Verdict, plain

- **Shielding: holds.** 511 keV gammas through L2 + L3 of record: 43.69 orders of
  attenuation vs 13.07 required — margin ≈ 30.6 orders (narrow-beam figure; buildup
  costs a few orders at most).
- **Heat: does not hold at full ledger.** Absorbed gammas are heat; the full term is
  54.03375 GW of heat against a 5.403375 GW waste allowance — 10× over. The shield
  disc alone takes ≈ 1.72 GW under the stated geometry, which fits; the ship as a
  whole does not.
- **Nothing else changes.** The positron term stays what the companion study found:
  a carried storage term, not a source; positive energy only; the Negative Balance
  does not move — Balance CLOSED · Source OPEN (HOLD_SOURCE_OPEN).

Nothing in this addendum is adopted; it waits on Brian's word.
