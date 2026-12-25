# Master fold-in note — neutron transport TBR (2026-12-20)

**Do not edit the master file from this note automatically.** This note is
the fold-in text for Brian to apply, or order applied, later. The package
of record for this work is
`EVENT_HORIZON_NEUTRON_TRANSPORT_TBR_2026-12-20/` (REPORT.md inside it).

## What changes

The 2026-12-19 breeding-blanket record carried a TBR **estimate** only:
design point ≈ 1.07, plausible band ~0.68–1.34, breakeven 1.024, with the
enrichment sweep 30% → 0.90, 60% → 1.01, 90% → 1.07, and stated that no
neutron transport calculation existed.

A Monte Carlo neutron transport calculation now exists (analog,
continuous energy, spherical PbLi shell of record, 20,000 histories per
case, cross sections representative of ENDF/B-VIII magnitudes — not the
ENDF library itself; see the package REPORT.md §3 and §5 for limits).

## Replacement TBR line for the blanket record

TBR (transport, 2026-12-20): Monte Carlo neutron transport of the PbLi blanket of record gives TBR_effective = 1.300 ± 0.045 at 90% ⁶Li enrichment (local 1.445, coverage 0.90 applied), clearing breakeven 1.024 and superseding the 2026-12-19 paper estimate of 1.07; enrichment sweep 30% → 1.004, 60% → 1.203, 90% → 1.300.

## Derived figures that move with it (same loss assumptions as 2026-12-19)

- Breeding rate at the design point: 5.679 → **6.923 kg/day**
- Net surplus: +0.225 → **+1.457 kg/day**
- Startup-load doubling time: ~5.8 yr → **≈ 329 days (0.90 yr)**
- At 30% enrichment the blanket no longer clears breakeven (1.004 < 1.024);
  at 60% it now clears clearly (1.203).

## What does not change

Geometry, masses, lithium inventory, startup inventory (479.2 kg),
breakeven TBR (1.024), the shielding requirement (12.89 orders, no blanket
credit), and the ship record total (151,696 t) are unchanged.
**Negative-energy source: OPEN** — untouched.
