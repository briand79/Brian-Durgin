# Master merge — overtones / EM s=±1 / ringdown / excitation-greybody (2026-12-19)

Brian's order 2026-12-19: go ahead. Paper/simulation only. No video, nothing posted.
Designs/laws/architecture/rulings are Brian's; Muse wrote code under his orders,
open source under his name. Standard physics; WB-001 untouched; moves no
Event Horizon formula or design. Negative-energy source open; manufacturing closed.

## What merged into MASTER_FILE_COMPLETE.md

One block inserted after WB-6 (Price tails + superradiance), before Chapter 2:
"Overtones + EM s = +/-1 + ringdown + excitation/greybody (merged 2026-12-19
on Brian's order)". WB-4, WB-5, Leaver refinement, fork rerun and WB-6 were
already present and were not duplicated.

- Overtones n=1,2 — tests 17/17 PASS. Scalar l=m=1, grav l=m=2, a/M 0-0.99.
  a=0 scalar n=1 0.264449-0.306257i, n=2 0.229539-0.540133i;
  grav n=1 0.346711-0.273915i, n=2 0.301053-0.478277i.
  a/M=0.99 grav n=1 0.8706451641-0.0881753833i, n=2 0.8701676747-0.1469655675i.
- EM Teukolsky s=±1 — tests 8/8 PASS. l=m=1, isospectral |Δω|<1e-9.
  a=0 0.2482632642-0.0924877180i; 0.9 0.3875811159-0.0656248032i;
  0.99 0.4633987711-0.0312924130i.
- Ringdown — tests 10/10 PASS. WB-001 FDTD, Schwarzschild scalar only.
  l=1 0.292800-0.097296i (err ≤0.37%); l=2 0.482736-0.096435i (err ≤0.34%).
- Excitation/greybody — tests 19/19 PASS. B scalar l=1 -0.150670+0.022814i,
  scalar l=2 +0.119355+0.013428i, em l=1 -0.161402+0.011860i,
  grav l=2 +0.126902+0.020315i. Γ=1/|A_in|²; σ_abs→16πM² low ω, →27πM² high ω.
  Hawking scalar P=7.4382e-5/M², peak ωM=0.116. Kerr scalar Γ<0 superradiant band.

## Limits

Excitation Schwarzschild fundamental only (no Kerr B, no overtones there);
Kerr greybody scalar l=m=1 only; ringdown Schwarzschild scalar only;
EM vacuum test-field only. Forks sensors only.

## Packages

EVENT_HORIZON_OVERTONES_2026-12-19, EVENT_HORIZON_TEUKOLSKY_EM_2026-12-19,
EVENT_HORIZON_RINGDOWN_2026-12-19, EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19,
EVENT_HORIZON_MASTER_MERGE_2026-12-19. Drive EVENT HORIZON; GitHub
briand79/Brian-Durgin event-horizon/code/.
