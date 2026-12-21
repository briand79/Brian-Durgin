# Event Horizon — Shield Layers 2 and 3 Sizing Study (2026-12-20)

**For:** Brian Durgin · **Status: paper/simulation only.** Nothing fabricated,
ordered, built, deployed, or posted. The negative-energy source remains
**OPEN** — nothing in this study touches it. Designs, architecture and
rulings are Brian's; code by Muse under his orders.

**The ruling this study serves:** Brian, 2026-12-19 — layered shadow shield
with the tritium breeding blanket as layer 1, then a hydrogen-rich
moderation layer (layer 2), then a dense gamma layer (layer 3); crew inside
the shadow. The ship integration package (2026-12-19) left layer 2/3 sizing
as the follow-on study. This is that study. It sizes layers 2 and 3 only;
it changes no ruling and no record total.

**Blanket credit — stated plainly:** the blanket study found the PbLi
blanket removes 72.45% of source neutrons on a count basis (0.56 orders).
**That removal is NOT credited anywhere in this study.** The requirements
of record — **13.07 orders at the crew plane (81.03 m from the core),
12.89 orders at 100 m, 12.12 orders at the bridge (243.08 m)**, all on the
20 mSv/yr target basis of the record, computed with no blanket credit —
are used at full value as the design target. The blanket's removal stays
unclaimed margin, exactly as the blanket study left it.

**Companion files (same folder):** `shield_layers.py` (every number
below), `test_shield_layers.py` + `run_tests.py` (**21/21 PASS**, this
package only), `results.json`, `recompute_output.txt`, `test_output.txt`,
`MASTER_NOTE.md`, and the cheat sheet
`CHEAT_SHEET_SHIELD_LAYERS23_2026-12-20.png`.

**Flags:** **RECORD** = Brian's value, used as given. **ASSUMPTION** = a
value chosen only to run the arithmetic, swept where it matters.

---

## 1. Geometry (RECORD, from the integration package)

| Item | Value |
|---|---|
| Shield form | Disc, radius 15 m (area 706.86 m²) |
| Standoff | 20 m from the core (layer 2 front face) |
| Hull corner radius the shadow must cover | 56.27 m |
| Crew plane (amidships) | 81.03 m from core |
| Bridge plane | 243.08 m from core |
| Blanket outer radius (layer 1) | 5.8 m |

Point-source shadow check, same model as the integration package: the
15 m disc at 20 m standoff throws a **60.77 m** shadow radius at the crew
plane (≥ 56.27 m needed ✔) and **182.31 m** at the bridge. The disc radius
the crew plane actually requires is 13.89 m, so the 15 m disc of record
clears it. The sized stack sits on the crew side of the core: layer 2
spans **20.0–23.0 m** from the core, layer 3 spans **23.0–23.4 m**,
leaving 14.2 m clearance from the blanket's outer surface and 57.63 m
from the back of the stack to the crew plane. Layer order follows the
ruling: moderation first (it makes the secondary gammas), dense gamma
layer behind it (it stops them before the crew).

## 2. Model (every assumption on the table)

Exponential removal, the standard first-pass shield sizing model:

**orders of attenuation = Σ_R · t / ln(10)**, transmission = e^(−Σ_R·t),

with Σ_R the material removal cross-section and t the thickness. Layer
orders add. This is an uncollided-flux model: it takes **no buildup
credit and no buildup penalty**, treats no duct/portal streaming, and is
not a neutron/gamma transport calculation. It sizes; it does not prove
an achieved dose.

| Parameter | Design | Low | High | Standing |
|---|---|---|---|---|
| Layer 2 Σ_R, borated polyethylene (cm⁻¹) | 0.120 | 0.100 | 0.140 | ASSUMPTION, fast-neutron removal band for polyethylene-class moderators |
| Layer 3 Σ_R, lead, neutrons (cm⁻¹) | 0.036 | 0.025 | 0.045 | ASSUMPTION, inelastic-removal band for lead |
| Layer 3 gamma μ/ρ at 2.2 MeV (cm²/g) | 0.044 | 0.040 | — | ASSUMPTION, lead at the hydrogen-capture gamma energy |
| Layer 2 density (kg/m³) | 950 | — | — | ASSUMPTION, borated polyethylene |
| Layer 3 density (kg/m³) | 11,340 | — | — | Lead, standard |
| Gamma attenuation target for layer 3 (orders) | 6.00 | — | — | ASSUMPTION, sizing target for secondary gammas made in layer 2 |
| Structure allowance | +10% of material mass | — | — | ASSUMPTION, disc frame, mounts and segmentation |

**Material choices, with reasons.** Layer 2: **borated polyethylene** —
hydrogen is the only practical moderator for 14.1 MeV neutrons (equal-mass
collisions take the most energy per hit), polyethylene carries the most
hydrogen per unit volume of any workable solid, and the boron loading
captures the slowed neutrons on ¹⁰B instead of letting them capture on
hydrogen, which trades a hard 2.2 MeV capture gamma for a soft 0.478 MeV
one. Layer 3: **lead** — the densest workable gamma attenuator, and its
inelastic scattering still removes a small share of any fast neutrons
that leak through layer 2. Gamma attenuation is reported separately from
neutron attenuation and the two are **never added together** — they act
on different particles.

## 3. The sizing

Layer 2 alone, at the design Σ_R, needs 2.508 m to meet the crew-plane
requirement of 13.07 orders. The thickness sweep (with the design
layer 3 behind it):

| Layer 2 thickness | Total neutron orders | vs crew plane 13.07 |
|---|---|---|
| 2.0 m | 11.05 | fails |
| 2.5 m | 13.65 | passes on design cross-sections only |
| **3.0 m (DESIGN)** | **16.26** | **passes, and still passes at the low cross-section band** |
| 3.5 m | 18.87 | passes with more mass than needed |

**Design point chosen: layer 2 = 3.00 m borated polyethylene, layer 3 =
0.40 m lead.** The deciding reason is the cross-section band, not the
central value: at 2.5 m the design passes only if the design Σ_R values
are right. At 3.00 m the **low** end of both bands still passes the
crew-plane requirement (§4). Sizing to the low band is the honest way to
spend the margin.

## 4. Attenuation achieved vs each requirement

Design cross-sections:

| Contributor | Neutron orders |
|---|---|
| Layer 2 (3.00 m borated polyethylene) | 15.635 |
| Layer 3 (0.40 m lead) | 0.625 |
| **Total** | **16.260** (transmission 5.50×10⁻¹⁷) |

| Requirement (RECORD) | Required | Achieved | Margin |
|---|---|---|---|
| Crew plane, 81.03 m | 13.07 | 16.26 | **+3.19 orders** |
| Reference, 100 m | 12.89 | 16.26 | **+3.37 orders** |
| Bridge, 243.08 m | 12.12 | 16.26 | **+4.14 orders** |

Cross-section band, total neutron orders (layer 2 + layer 3):

| Case | Layer 2 | Layer 3 | Total | vs crew plane |
|---|---|---|---|---|
| Low | 13.029 | 0.434 | **13.463** | passes, +0.393 |
| Design | 15.635 | 0.625 | **16.260** | passes, +3.190 |
| High | 18.240 | 0.782 | **19.022** | passes, +5.952 |

Gamma side, kept separate: layer 3 gives **8.67 orders** of gamma
attenuation at 2.2 MeV on the design μ/ρ, and **7.88 orders** at the low
μ/ρ — both above the 6.00-order sizing target (ASSUMPTION). Layer 2's own
small gamma attenuation is not credited.

## 5. Mass — beside the record, not in it

Disc area 706.86 m² throughout.

| Item | Volume | Mass |
|---|---|---|
| Layer 2, borated polyethylene, 3.00 m | 2,120.58 m³ | 2,014.5 t |
| Layer 3, lead, 0.40 m | 282.74 m³ | 3,206.3 t |
| Material subtotal | — | 5,220.9 t |
| Structure allowance (+10%, ASSUMPTION) | — | 522.1 t |
| **Layers 2+3 system** | — | **5,742.9 t** |

- Ship RECORD total: **151,696 t — unchanged by this study.**
- **Beside-total, if Brian later folds the layers 2+3 system into the
  ship record: 157,438.9 t (+3.79%).** (Material only, no structure
  allowance: 156,916.9 t.) Stated beside the record only. No ruling in
  this package changes the ship total.

## 6. Open items (not designed, not claimed)

- Neutron/gamma transport calculation — spectrum, buildup, duct and
  portal streaming around the disc edge, skyshine into the shadow edge.
  The low-band pass margin (+0.39 orders) is where transport effects
  would bite first.
- Disc support and segmentation design; how ducted services (interfaces
  7, 9, 14 of the integration package) cross the stack without opening
  streaming paths.
- Boron loading fraction and polyethylene grade selection; radiation
  damage and hydrogen loss in polyethylene over service life.
- Lead creep/support at 0.40 m thickness and its thermal path — the
  stack absorbs most of the neutron power that enters it; the coolant
  interface is the integration package's interface 12, still at
  allowance level.
- Whether Brian folds the 5,742.9 t into the ship record — his ruling,
  not made here.

## 7. Honest status

Paper/simulation only. Verified by recomputation: record requirements
and shadow geometry reproduced from the integration package; layer
orders, masses and margins computed from the stated model and
cross-sections, 21/21 tests PASS for this package only. **Not done and
not claimed:** transport calculation, achieved dose, structural design,
fabrication, deployment. **Negative-energy source: OPEN.**
