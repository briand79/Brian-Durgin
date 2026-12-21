# Master note — higher modes l = m = 3, 4 + near-extremal QNMs (2026-12-19)

For later merge into MASTER_FILE_COMPLETE.md by the parent agent; that file
was NOT edited here, and nothing was uploaded to Drive/GitHub (parent
batches).

- Package: EVENT_HORIZON_HIGHER_MODES_EXTREMAL_2026-12-19/
  (qnm_higher_modes.py, test_qnm_higher_modes.py 21/21 PASS,
  HIGHER_MODES_EXTREMAL_2026-12-19.md, cheat sheet PNG eye-checked).
- Method: same full-basis spheroidal angular solver + Leaver continued
  fraction (depth 3000) as the scalar/EM/grav/overtone packages;
  continuation steps <= 0.01 to a/M = 0.99, <= 0.0005 beyond. A 0.005
  step past 0.99 jumped branches for scalar l = m = 1 (rejected value
  documented in the paper); 0.002/0.001/0.0005 agree.
- Headline (omega M, n = 0, a/M = 0.99): scalar l = m = 3:
  1.3686344933 - 0.0302444534i, l = m = 4: 1.8110574209 - 0.0300345642i;
  EM s = -1 l = m = 3: 1.3554898426 - 0.0298602615i, l = m = 4:
  1.8005860500 - 0.0298219906i; grav s = -2 l = m = 3:
  1.3230831156 - 0.0294026680i, l = m = 4: 1.7731362936 - 0.0294746608i.
  Full tables a/M = 0, 0.3, 0.6, 0.9, 0.99 in the paper.
- Near-extremal: scalar l = m = 1 a/M = 0.995: 0.4991046548 -
  0.0292706086i, 0.999: 0.5033441956 - 0.0175188955i; grav l = m = 2
  0.995: 0.9056636997 - 0.0219106988i, 0.999: 0.9558544196 -
  0.0105305890i (0.000392 below m Omega_H = 0.9562460683).
- Validated vs Schwarzschild reference values (< 4e-11, values and source
  stated in the paper), residuals < 1e-12, depth 1000 vs 6000 and angular
  basis checks < 1e-12, s = +1/+2 isospectrality exact.
- Paper/simulation only. WB-001 untouched, standard physics, code by Muse
  under Brian's orders. Source open, manufacturing closed, forks sensors
  only, nothing posted. Moves no formula or design.
