# Event Horizon holes audit: 62-check reconciliation

This paper-only reconciliation inventories all 62 checks in the
[original audit](EVENT_HORIZON_HOLES_AUDIT_2026-12-19.md) against later
records. It does **not** rerun the original model or certify its results.
The [original check table](../code/HOLES_AUDIT_CHECKS_2026-12-19.csv)
and script remain unchanged.

The adopted paper ledger is 20 crystals / 40 bays and 54.03375 GW:
34.7 GW plus 19.33375 GW. The 16-crystal baseline and the claim that
the fallback was not adopted are historical. The
[delegated rulings](../code/delegated_rulings_2026-12-19/DELEGATED_RULINGS_2026-12-19.md)
and [Gate 08 audit](../audits/gate08-prefab-2026-12-20/EVENT_HORIZON_GATE08_AUDIT_2026-12-20.md)
provide later paper evidence, not physical measurements.

| Original check IDs | Reconciliation |
|---|---|
| A1, A2, A5 | Superseded baseline; use the adopted ledger above. The arithmetic 34.7 + 20 x (15.467 / 16) = 54.03375 is rechecked. |
| A3 | The original mass is for the earlier configuration. Gate 08 records a later 40-bay paper mass; physical mass remains unverified. |
| A4 | Historical gearing calculation; revalidate its assumptions before applying it to the later configuration. |
| B1, B2 | The 32-bay result and margin discrepancy are historical, not proof of the 40-bay configuration. |
| B3 | The fallback was adopted on paper. Gate 08 reports a paper structural margin; material certification and physical validation remain open. |
| C100, C30, C10, C4, C5, D1 | Original source and material assessments remain open; no new evidence here closes them. |
| E1.0, E0.5, E3, E4_R2, E4_R5, E4_R10 | The original model treats the older ledger as fusion power. That premise is superseded; use the [corrected fuel addendum](../code/dt_fuel_addendum_2026-12-19/EVENT_HORIZON_DT_FUEL_ADDENDUM_2026-12-19.md), while geometry, shielding and supply remain unverified. |
| F1, F2 | Original illustrative assumptions are not a confinement or volume measurement; revalidation remains open. |
| G_0.001_1000, G_0.001_1200, G_0.01_1000, G_0.01_1200 | Historical conditional thermal cases; do not carry their figures forward as current results. |
| G_0.05_1000, G_0.05_1200, G_0.1_1000, G_0.1_1200 | Historical conditional thermal cases; the later paper allowance does not establish actual waste heat. |
| G5, G6 | Reconcile the original heat assumptions with the later configuration and measurements; no physical heat result is established. |
| H100, H30, H_T1go, H_T10go, H_T1co | Original gap-control cases retain their stated open or hold status pending independent validation. |
| I0.01, I0.1, I1.0, I10.0 | The original areas were illustrative cases. A later paper facet ruling does not establish measured performance. |
| J1, J2, J3_1, J3_10, J3_60, J4 | Historical dynamics cases require revalidation for the adopted configuration and measured inputs. |
| J5 | The original fault scenario is superseded by a paper fault-handling ruling; actual fault tolerance is unverified. |
| K10000, K100000, K1000000, K_L0.5, K_L1.0 | Reconcile original illustrative electrical cases with the later paper bus ruling; electrical and protection behavior remain unverified. |
| L51.81, L47.1, L45.0, L42.39 | Original comparisons use the former spacing. Later geometry and cone rulings supersede that comparison; measured coverage remains open. |
| M1, N1 | Fatigue and system-integration questions remain open; historical calculations do not establish readiness. |
| O1, O2 | The original truth table is a simulation only; sensor-loss and degraded-mode behavior remain unresolved. |
| P1 | Reconcile each remaining default or missing measurement against its current source; do not invent values. |

No aggregate pass count is asserted for the adopted configuration. The
negative-energy source remains open, `HOLD_SOURCE_OPEN` stands, and
manufacturing remains closed. This reconciliation does not authorize
construction, operation, or changes to safety gates.
