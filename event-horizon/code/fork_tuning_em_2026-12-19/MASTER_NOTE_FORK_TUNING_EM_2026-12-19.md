# Master note — TF-002 fork tuning EM extension (2026-12-19, not inserted)

Package `EVENT_HORIZON_FORK_TUNING_EM_2026-12-19`, tests 6/6 PASS.
Paper/simulation only; forks SENSORS ONLY; no design change; source open.

- EM s=±1 l=m=1 added to the fork dial (same law f = Re(ω)·32,311/M Hz):
  440 Hz selects M = 18.231 / 19.966 / 22.658 / 28.462 / 34.029 M sun at
  a/M = 0 / 0.3 / 0.6 / 0.9 / 0.99; Q 1.342 → 7.404.
- Ratios: f(EM)/f(WB-4 scalar) 0.8475 → 0.9392; f(EM)/f(WB-5 grav)
  0.6644 → 0.5321.
- Honest limit: EM–scalar separation (27–47 Hz at 35.48 M sun) is below
  the EM linewidth γ except near a=0.99 — frequency alone does not
  separate EM from scalar; EM–grav separation always clears γ.
