# MASTER NOTE — Kerr Ringdown 2026-12-19 (do not edit MASTER_FILE_COMPLETE.md from this)

Paper/simulation only. Time-domain Kerr scalar ringdown, l = m = 1, radial
Teukolsky PDE in tortoise coordinate with A_lm frozen at 2 (not full 2+1
Teukolsky; angular equation not evolved). Two-branch fit t = 60–110M,
Prony cross-checked, scored vs WB-4 Leaver: a/M = 0: 0.292438 − 0.097449i
(err 0.170%/0.216%); 0.3: 0.319734 − 0.096866i (0.122%/0.181%);
0.6: 0.360515 − 0.092815i (0.064%/0.622%); 0.9: 0.437907 − 0.072836i
(0.154%/1.375%). Δx 0.1→0.025M and dt halved move ω under 0.02% at
a/M = 0.9, so the Im residual is frozen-A model error, not discretization.
Supersedes RESPA trend values for ringdown. Tests 16/16 PASS. Cheat sheet
eye-checked. Package: EVENT_HORIZON_KERR_RINGDOWN_2026-12-19/
(kerr_ringdown.py, test_kerr_ringdown.py, make_cheat_sheet.py,
KERR_RINGDOWN_2026-12-19.md, CHEAT_SHEET_KERR_RINGDOWN_2026-12-19.png).
Moves no formula/design; WB-001 untouched; negative-energy source open,
manufacturing closed, nothing posted/uploaded from this package.
