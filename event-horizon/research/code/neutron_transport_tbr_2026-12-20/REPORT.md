# Event Horizon — Neutron Transport Calculation: Tritium Breeding Ratio (2026-12-20)

**For:** Brian Durgin · **Status: paper/simulation only.** Nothing fabricated,
ordered, built, or deployed. The negative-energy source remains **OPEN** —
nothing in this package touches it. Designs, architecture and rulings are
Brian's; code by Muse under his orders.

**Purpose:** the breeding-blanket package of record (2026-12-19) carried a
TBR **estimate** only — design point ≈ 1.07, plausible band ~0.68–1.34,
breakeven TBR = 1.024 — from a four-parameter paper model, and stated
plainly that no neutron transport calculation existed. This package runs
that transport calculation and turns the estimate into an engineering
value with stated uncertainty.

**Companion files (same folder):** `neutron_transport.py` (the transport
code), `test_neutron_transport.py` + `run_tests.py` (**15/15 PASS**, this
package only), `results.json`, `recompute_output.txt`, `test_output.txt`,
`make_cheat_sheet.py`, the cheat sheet
`CHEAT_SHEET_NEUTRON_TRANSPORT_TBR_2026-12-20.png`, `MASTER_NOTE.md`, and
`TBR_UPDATE_LINE.txt`. The master file was **not** edited.

---

## 1. Headline result

| Quantity | Value |
|---|---|
| TBR, local (per neutron entering the blanket), 90% ⁶Li | **1.445 ± 0.005 statistical** |
| Coverage applied (record assumption) | 0.90 |
| **TBR, effective (per tritium burned), 90% ⁶Li** | **1.300** |
| Statistical uncertainty (1σ, 20,000 histories) | ±0.004 |
| Systematic uncertainty (1σ proxy, §5) | ±0.045 |
| **Total uncertainty (1σ, quadrature)** | **±0.045** |
| Breakeven TBR (record, 2026-12-19 package) | 1.024 |
| **Clears breakeven?** | **YES — central value and the full 1σ band (1.255–1.345) sit above 1.024** |
| **Design point moved?** | **YES — the transport result MOVES the design point from the paper estimate 1.07 up to 1.30** |

The old estimate's plausible band (0.68–1.34) contained this result near
its top; the transport run replaces the band with a value and an
uncertainty. The reason the transport number runs higher than the paper
model's central case is visible in the neutron budget (§4): lead
multiplication in the model is stronger (0.738 extra neutrons per source
neutron, against the paper model's assumed 0.30) and, once a neutron is
slowed in 0.8 m of PbLi, capture in ⁶Li beats leakage by a wide margin.

## 2. Enrichment sensitivity (transport, this package)

| ⁶Li enrichment | TBR local | TBR effective (× 0.90 coverage) | vs breakeven 1.024 |
|---|---|---|---|
| 30% | 1.116 ± 0.005 | **1.004** | below — does not clear |
| 60% | 1.337 ± 0.005 | **1.203** | clears |
| 90% (design) | 1.445 ± 0.005 | **1.300** | clears |

(Statistical 1σ shown for local values; effective values carry the same
relative statistical error. The paper model's sweep was 0.90 / 1.01 /
1.07 for the same three enrichments — transport moves all three up, and
moves the 60% case from marginal to clearly clearing.)

## 3. Method

- **Analog Monte Carlo neutron transport**, continuous energy, written
  for this package (`neutron_transport.py`, NumPy-vectorised particle
  banks). 20,000 source histories per enrichment case; fixed seeds,
  fully reproducible (a test reruns a case and requires a bit-identical
  TBR).
- **Geometry of record:** spherical PbLi shell, inner radius 5.0 m,
  outer radius 5.8 m (thickness 0.8 m, volume 293.68 m³, PbLi 2,790.0 t,
  density 9,500 kg/m³, lithium 0.6 wt%). Source neutrons are born at
  14.1 MeV at the centre and enter the shell radially. A neutron that
  scatters back across the inner surface is **not** lost: it crosses the
  central cavity and re-enters the shell on the far side, as it
  physically would (5.22 such cavity crossings per source neutron at the
  design point). Only crossing the outer surface counts as leakage.
- **Channels modelled:** ⁶Li(n,α)T breeding; ⁷Li(n,n′α)T breeding
  (threshold ≈ 2.47 MeV, neutron returned at reduced energy); Pb (n,2n)
  multiplication (threshold ≈ 7.37 MeV, secondary neutron banked and
  transported); Pb inelastic scattering; elastic scattering on Pb, ⁶Li
  and ⁷Li with the correct kinematic energy-loss ranges; parasitic
  absorption on Pb and ⁷Li. Free-flight distances are sampled from the
  total macroscopic cross section; the collision nuclide and channel are
  sampled from the macroscopic channel cross sections.
- **Atom densities** are computed from the record composition, not
  assumed: at 90% enrichment, Pb 2.745×10²² cm⁻³, ⁶Li 5.052×10²¹ cm⁻³,
  ⁷Li 5.613×10²⁰ cm⁻³.
- **Coverage:** transport gives the local TBR for a complete spherical
  shell. The record's coverage assumption (0.90 — ports, ring openings
  and gaps) is applied afterwards, exactly as the 2026-12-19 package
  applied it, so the two packages' numbers are comparable line for line.
- **Cross-section data source and assumption, stated honestly:** the
  code uses smooth, tabulated, energy-dependent cross sections whose
  magnitudes and shapes are representative of the evaluated data in
  ENDF/B-VIII (⁶Li(n,α) = 940 b at thermal with a 1/v fall-off; Pb
  (n,2n) rising to ≈ 2.1 b at 14.1 MeV; Pb elastic ≈ 5–11 b across the
  range). **It does not read the ENDF library itself** — no resonance
  structure, no isotope-by-isotope lead split (natural lead is treated
  as a single A ≈ 207.2 species), no angular distributions. That is the
  main reason the systematic uncertainty in §5 is much larger than the
  statistical one, and it is the honest limit of this run: the result is
  an engineering value at the few-percent-to-~5% level, not a
  licensing-grade OpenMC/ENDF benchmark.

## 4. Neutron budget at the design point (per source neutron, 90% ⁶Li)

| Fate | Per source neutron |
|---|---|
| Created inside by Pb (n,2n) | +0.738 |
| Bred via ⁶Li (neutron consumed) | 1.439 |
| Bred via ⁷Li (neutron returned) | 0.006 |
| Parasitic absorption (Pb + ⁷Li) | 0.140 |
| Leaked through the outer surface | 0.160 |
| Lost at the collision cap | 0.000 |

Balance closes: 1 + 0.738 created = 1.738 available; consumed or lost =
1.439 + 0.140 + 0.160 = 1.739 (rounding; a balance test in the suite
requires closure within 0.05 on an independent run). The ⁷Li channel is
small at 90% enrichment because there is little ⁷Li left; at 30%
enrichment it contributes 0.031 and parasitic absorption and leakage
both rise (0.195 and 0.460), which is why the 30% case falls below
breakeven.

## 5. Uncertainty

- **Statistical:** ±0.004 on the effective TBR at the design point
  (standard error of the per-history tritium count over 20,000
  histories). Deliberately small — the run was sized so statistics would
  not be the limit.
- **Systematic:** estimated by rerunning the design point with the two
  cross sections that matter most perturbed together — ⁶Li(n,α) scaled
  ×0.90 with Pb (n,2n) ×0.85 gave effective TBR 1.243; ×1.10 and ×1.15
  gave 1.333. Half the spread, ±0.045, is carried as the 1σ systematic.
- **Total:** ±0.045 (quadrature). Even the bottom of the 1σ band,
  1.255, clears breakeven 1.024. What the systematic does **not** cover,
  stated plainly: a first wall and blanket structure (absent from the
  shell here — real structure will absorb some neutrons and lower the
  TBR), resonance detail in the true evaluated cross sections, and
  anisotropic scattering (this model resamples direction isotropically,
  which tends to overstate leakage, i.e. it pushes the TBR down, not
  up). A follow-on run with a first wall and ENDF-library data remains
  the step that would tighten this further; it is flagged, not done.

## 6. Fuel balance at the transport TBR (derived, record loss figures)

Using the 2026-12-19 package's own loss assumptions (1% extraction loss,
decay on the 479.2 kg startup inventory, burn 5.325 kg/day):

| Line | kg/day |
|---|---|
| Bred at TBR 1.300 | 6.923 |
| Burned | −5.325 |
| Extraction loss (1% of bred) | −0.069 |
| Decay on startup inventory | −0.072 |
| **Net surplus** | **+1.457** |

Doubling time for the 479.2 kg startup load at that surplus: **≈ 329
days (0.90 yr)**, against ~5.8 years at the old 1.07 estimate. At 30%
enrichment the effective TBR of 1.004 sits below breakeven 1.024 and the
inventory still declines (≈ −0.103 kg/day) — enrichment is doing real
work in this design, and 90% is not decoration.

## 7. What did not change

- Geometry, masses, lithium inventory, startup inventory, breakeven
  TBR (1.024) and the shielding requirement (12.89 orders, no blanket
  credit) are all as the 2026-12-19 package recorded them. This package
  changes only the TBR value and the figures derived from it in §6.
- Ship record total (151,696 t) is untouched. The master file was not
  edited; `MASTER_NOTE.md` and `TBR_UPDATE_LINE.txt` carry the fold-in
  text for Brian to apply or order applied.
- **Negative-energy source: OPEN.** Untouched by this work.

## 8. Tests

15 tests, **15/15 PASS** for this package only (`test_output.txt`):
shell volume against the record 293.68 m³; atom densities and the
enrichment ratio; ⁶Li(n,α) at thermal = 940 b; Pb (n,2n) zero below
threshold and 2.1 b at 14.1 MeV; analytic boundary distances (inner and
outer); unit-vector norms; same-seed reproducibility; neutron balance
closure; TBR above 1 with real multiplication; enrichment ordering;
effective = 0.90 × local exactly; zero histories lost at the collision
cap.

## 9. Honest status

Paper/simulation only. Done and verified by running code: an analog
Monte Carlo transport of the blanket geometry of record giving
**TBR_effective = 1.300 ± 0.045 at 90% ⁶Li, clearing breakeven 1.024,
moving the design point from 1.07 to 1.30.** Not done and not claimed:
ENDF-library transport (e.g. OpenMC), first-wall/structure modelling,
extraction design, fabrication, deployment. **Negative-energy source:
OPEN.**
