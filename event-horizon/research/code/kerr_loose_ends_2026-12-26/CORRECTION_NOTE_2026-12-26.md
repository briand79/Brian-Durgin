# Correction — Kerr Hawking totals, a/M = 0.99 row (2026-12-26)

Paper / simulation only. Standard physics; Hawking emission carries
energy away. Negative-energy source remains open; no Event Horizon
formula or design moves.

The 2026-12-19 totals row at a/M = 0.99 —
scalar 1.8609e-4, EM 9.7192e-4, grav 1.6620e-2 per 1/M² —
does not stand at its five-digit precision. Measured 2026-12-26 on
refined grids with l=5 and l=6 subtotals added (tests 5/5, published
totals reproduced exactly as the control first):

- Corrections: scalar +20.2%, EM +9.9%, grav +7.0%
- Corrected totals (three honest figures): scalar 2.24e-4,
  EM 1.07e-3, grav 1.78e-2 per 1/M²
- Cause: l=m=4 modes peak at 4Ω_H = 1.735, above the old grid's
  ω ≤ 1.60 cut; undercounted roughly threefold there.
- The old values stand as lower bounds and at order-of-magnitude
  level, which is the hedge the 2026-12-19 record itself put on
  that row. The a/M = 0.9 row stands to about 1%.

Where the old row was found standing (checked 2026-12-26):
- Local master file, line 840 (MASTER_FILE_COMPLETE.md)
- GitHub clone snapshot at 96307ea (before today's PR #85 merge —
  verify live paths at filing): EVENT_HORIZON_COMPLETE_2026-12-20.md,
  cheat-sheets/EVENT_HORIZON_COMPLETE_2026-12-19.md,
  code/evening_foldin_2026-12-19/FOLDIN_RECORD_2026-12-19.md and
  make_cheat_sheet.py, code/kerr_hawking_totals_2026-12-19/
  KERR_HAWKING_TOTALS_2026-12-19.md and
  MASTER_NOTE_KERR_HAWKING_TOTALS_2026-12-19.md
  (all under sol-lattice/sol_ai_lattice-2026-12-20/event-horizon/)

Filing recommendation: add this note beside the new package and a
one-line superseded pointer at each old row — do not rewrite the
2026-12-19 record itself.
