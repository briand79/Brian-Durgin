# POSITRON HEAT FIX — 2026-12-27

Paper study only, on Brian's order ("Can we fix it?").
PROPOSAL — NOT OF RECORD. The master file was not edited and nothing was pushed anywhere.
Companion to POSITRON_STUDY_2026-12-27.md and POSITRON_SHIELD_ADDENDUM_2026-12-27.md.
The problem, from the addendum: the shield of record stops the annihilation gammas with
~30 orders to spare, but every stopped gamma becomes heat aboard the ship. At the full
annihilation term the whole **54.03375 GW** thermalises aboard, against a waste-heat
allowance of **5.403375 GW** — 10× over. Four fix routes are run below, each on Brian's
own figures of record. This study inherits the positron study's standing caveat: the
positron supply for ledger-scale annihilation does not exist (real production falls
~13 orders short of the burn rate). The heat question is run anyway, as ordered.

## Inputs — all of record (MASTER_FILE_COMPLETE.md)

- Engine ledger: **54.03375 GW**.
- Waste-heat allowance: **10% = 5.403375 GW** (record line: "radiator sized to 10%
  waste allowance 5.403375 GW (5.4033 record)"). The record's own note governs this
  study: "Allowance is capacity, not created heat; waste above allowance scales area
  linearly, new paper item, not hidden."
- Radiator of record (ruling R3): **51,060 m² RADIATING area**, emissivity 0.90,
  1200 K; panels two-face, so physical panel area is half the radiating figure
  (25,530 m²).
- Implied rejection rate of the radiator of record: 5.403375×10⁹ ÷ 51,060 =
  **105,824 W/m²**. Cross-check: εσT⁴ = 0.90 × 5.670×10⁻⁸ × 1200⁴ = 105,823 W/m² ✓
  (rounding only — the record's figures are self-consistent).
- Plasma drive: allocation of record **5.000 GW**; efficiency bounds as carried in the
  record's derived estimate, η = 1.00 and η = 0.50 (the thrust figures at those bounds
  are labelled derived estimate, NOT of record, in the master file itself).
- Positron burn at continuous full-ledger annihilation (positron study): **9.49 kg/yr**.

## Route 1 — CAP: run annihilation at the allowance

Cap continuous annihilation so the retained heat equals the allowance, on the
addendum's worst-case assumption that all of it thermalises aboard:

- Capped gamma power = **5.403375 GW**.
- Fraction of the ledger: 5.403375 ÷ 54.03375 = **0.1000 — exactly 10.00% of the
  ledger** (it is the 10% allowance, so this is the same number restated).
- Positron burn at the cap: 9.49 × 0.10 = **0.949 kg/yr**.

**Closes on paper, with his numbers, no design change.** The annihilation term runs as
a ≤10%-of-ledger line and the heat never leaves the allowance. What it gives up: the
other 90% of the hypothetical term.

## Route 2 — EXHAUST ROUTE: send the energy out the stern drive

Annihilate into the plasma drive so the energy leaves with the exhaust instead of
thermalising aboard. Retained heat = (1 − η) × P_annihilation.

At full-ledger annihilation, P = 54.03375 GW:

- η = 0.50 (record's lower bound): retained = 0.50 × 54.03375 = **27.017 GW** —
  **5.00× the allowance. Does not close.**
- η = 1.00 (record's upper bound): retained = **0 GW** — closes, but η = 1.00 is the
  ideal limit of the record's own derived estimate, not an achieved figure.
- Efficiency full-ledger annihilation would need: η ≥ 1 − 5.403375 ÷ 54.03375 =
  **0.9000 — 90.0%**. No drive figure of record reaches it; the record's bounds are
  0.50 and an idealised 1.00.

At the drive's actual scale: at η = 0.50, the largest annihilation power whose
retained heat stays inside the allowance is 5.403375 ÷ 0.50 = **10.807 GW (20.0% of
the ledger)**. And at the drive allocation of record itself (5.000 GW, η = 0.50),
retained heat is 2.500 GW — inside the allowance with room.

Two honest flags: (a) routing annihilation power through the drive at ledger scale
means a drive handling ~54 GW against a 5.000 GW allocation of record — enlarging the
drive line is a design change, Brian's ruling, not this study's; (b) the gammas would
have to be converted into exhaust energy, and 511 keV photons do not push propellant
directly — the conversion step is assumed, not designed, here.

**Closes on paper only at the ideal η = 1.00 bound, or at reduced power (≤10.807 GW at
η = 0.50). At full ledger and η = 0.50 it does not close.**

## Route 3 — RADIATOR GROWTH: shed the whole 54 GW

At the radiator of record's implied rejection rate (105,824 W/m², ε 0.90, 1200 K):

- Area to reject 54.03375 GW: 5.403375×10¹⁰ ÷ 105,824 = **510,600 m² radiating
  area** — exactly **10.00× the record's 51,060 m²** (the record's own rule: waste
  above allowance scales area linearly).
- Extra radiating area beyond record: **459,540 m²**. Physical two-face panel area
  (R3): 255,300 m².
- **Mass: not of record.** The record carries the radiator mass as parametric. A
  10× radiator's mass cannot be stated from the record and is not invented here —
  adopting the growth, and whatever mass it carries, is Brian's ruling.

**Closes on paper arithmetically — the area is a clean 10× — but it is a design
change (new radiator fit, unstated mass, ship totals move), so it needs Brian's
ruling before it is anything but a number.**

## Route 4 — DUTY CYCLE: full power in pulses, ≤10% average

Run annihilation at full 54.03375 GW in pulses with a duty cycle of ≤10%, so the
average heat stays at the allowance:

- Average annihilation power: **5.403375 GW** — inside the allowance on average.
- Average positron burn: **0.949 kg/yr**, against 9.49 kg/yr for continuous full
  power (the burn falls with the duty cycle; the peak rate during a pulse is the
  full 3.30×10²³ pairs/s of the study).
- Pulse pattern, for scale: 1 s at full power in every 10 s — or, equivalently,
  36.5 days per year at full power.
- Honest flag: this works only if the ship's thermal mass and coolant loops smooth
  the pulses — during each full-power pulse the instantaneous heat input is the full
  54 GW, and the radiator still only sheds at the allowance rate between pulses.
  Buffering a 1-second pulse is a small thermal-mass question; buffering day-scale
  pulses is not. Short pulses close on paper; long ones move the problem into
  thermal storage that is not of record.

**Closes on paper for short pulses, with his numbers, no design change. Same average
power and same average burn as Route 1 — the difference is peak power when it fires.**

## Verdict

- **Route 1 (cap at 10%): closes on paper, no design change.** Annihilation runs as
  a ≤5.403375 GW line; heat never leaves the allowance.
- **Route 2 (exhaust): closes only at the ideal η = 1.00, or at ≤10.807 GW with
  η = 0.50.** At full ledger and η = 0.50 it leaves 27.017 GW of heat aboard — 5×
  over. Full-ledger routing also outgrows the drive's 5.000 GW allocation of record.
- **Route 3 (radiator growth): closes arithmetically at exactly 10× area
  (510,600 m² radiating), but it is a design change with a mass that is not of
  record — Brian's ruling required.**
- **Route 4 (duty cycle ≤10%): closes on paper for short pulses, no design change.**
  Same averages as Route 1, full peak power in bursts.

**Recommended combination: Route 1 + Route 4, with Route 2 at drive scale.** Cap the
annihilation term at the 10% allowance line (5.403375 GW average, 0.949 kg/yr of
positrons), fire it in short full-power pulses when peak power is wanted, and route
what the drive can take through the stern drive at its 5.000 GW allocation — at
η = 0.50 that leg retains only 2.500 GW, inside the allowance. Together the three
stay entirely inside the record's waste allowance and radiator, change no figure of
record, and need no ruling. Route 3 stays on the table as the only route to
continuous full-ledger annihilation, and it is Brian's call, with its mass unstated.

Nothing here touches the Negative Balance: annihilation energy is positive only.
Balance CLOSED · Source OPEN (HOLD_SOURCE_OPEN). Nothing in this study is adopted;
it waits on Brian's word.
