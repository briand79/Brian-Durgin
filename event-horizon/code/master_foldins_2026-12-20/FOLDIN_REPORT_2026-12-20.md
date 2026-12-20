# Master fold-ins — 2026-12-20

Brian order 2026-12-20 17:03 CST: "Do everything but the negative energy
formula." Item 3 of that order: the outstanding master fold-ins, done in
one verified pass on MASTER_FILE_COMPLETE.md. Paper/simulation only.
The negative-energy source was not worked on and stays OPEN
(HOLD_SOURCE_OPEN).

## Before

- Master: 26,577 lines, MD5 d29a19ff18a016affecbd0d5d9f9be53
- WB-001 marker (0.247117) count: 13
- None of the three notes present (grep counts all 0)

## What was inserted

One fold-in block, "**Master fold-ins (2026-12-20 …)**", placed at the
end of the Event Horizon evening blocks, immediately before the SOL
Lattice master addendum. It carries, each exactly once:

1. The breeding blanket package master note
   (EVENT_HORIZON_BREEDING_BLANKET_2026-12-19, tests 23/23 PASS, that
   package only): PbLi shell 5.0 m / 0.8 m, blanket system 3,208.5 t,
   TBR carried as the package's ESTIMATE (effective approx 1.07, band
   ~0.68–1.34, breakeven 1.024), startup tritium 479.2 kg, ship record
   total 151,696 t unchanged, beside-total 154,904.5 t.
2. The blanket TBR update from the neutron transport package
   (EVENT_HORIZON_NEUTRON_TRANSPORT_TBR_2026-12-20, tests 15/15 PASS,
   that package only), including the exact line of record:
   TBR (transport, 2026-12-20): Monte Carlo neutron transport of the
   PbLi blanket of record gives TBR_effective = 1.300 ± 0.045 at 90%
   ⁶Li enrichment (local 1.445, coverage 0.90 applied), clearing
   breakeven 1.024 and superseding the 2026-12-19 paper estimate of
   1.07; enrichment sweep 30% → 1.004, 60% → 1.203, 90% → 1.300.
   Derived figures moved with it: bred 6.923 kg/day, net surplus
   +1.457 kg/day, doubling approx 329 days.
3. The DT fuel addendum master note
   (EVENT_HORIZON_DT_FUEL_ADDENDUM_2026-12-19, tests 22/22 PASS, that
   package only), with its TBR paragraph annotated as superseded by
   the 2026-12-20 transport update; fuel figures stand (T burn
   5.325 kg/day, D 3.556 kg/day, neutron 27.799 GW, alpha 6.901 GW).
4. The facet/bus ruled re-run master note
   (EVENT_HORIZON_FACET_BUS_RULED_RERUN_2026-12-19, tests 18/18 PASS,
   that package only), with the mount-mass correction carried in its
   corrected form (0.8–8.0 t fleet governs; the original 8–160 t prose
   was corrected 2026-12-19 evening) and the N = 20 per-segment values
   cross-pointed to the ship rulings block (66.35–69.63 MJ).

## In-place line update

In the ship rulings block, the stale closing line "blanket TBR not yet
computed" was replaced with the transport result (TBR_effective =
1.300 ± 0.045 at 90% Li-6, breakeven 1.024 cleared, 2026-12-19
estimate 1.07 superseded, pointer to the fold-in block). The stale
phrase now occurs 0 times in the master.

## After — verification

- Master: 26,695 lines (+118), MD5 5d3954a222e5b4bffffc182068236ed3
- WB-001 marker (0.247117) count: 13 (unchanged)
- Each inserted block grep count: exactly 1
- "blanket TBR not yet computed" count: 0
- "TBR (transport, 2026-12-20)" count: 1

Test counts are package-specific and are not merged: blanket 23/23,
transport 15/15, DT addendum 22/22, facet/bus re-run 18/18 — each from
its own package of record.
