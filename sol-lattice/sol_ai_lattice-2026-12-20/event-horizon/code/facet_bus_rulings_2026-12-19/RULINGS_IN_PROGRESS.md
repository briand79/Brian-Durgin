# Event Horizon facet and bus rulings — Brian, 2026-12-19 evening

Paper only. Rulings are Brian's, given one at a time on the call starting 19:35 CST.

1. Facet mount concept: FLAT facet with graded standoffs/adjusters. Ruled by Brian 19:36 CST ("Let's go with the flat one"). Sagitta take-up 0.6–1.1 m absorbed by graded standoffs/adjuster travel. Curved and segmented facet concepts not adopted.

2. Facet tolerance class: PRECISION. Ruled by Brian 19:37 CST ("Let's go with precision"), against the standard-class recommendation. Precision figures: gap sigma 0.50 mm, 99.7 pct 1.34 mm, worst case 1.7 mm, tilt 0.005 deg. Coarse fails the paper criterion; standard passed but was not chosen.

3. Facet material and thickness: DELEGATED ruling. Brian 19:37 CST: "Whatever makes the lightest and works with the formulas." On that criterion Muse ruled CARBON COMPOSITE, 10 mm — lightest entry in the parametric table that carries the Facet C geometry/flux record: plate mass 1.6 t per facet, 32 t for all 20 facets. Sapphire 10 mm (79.6 t) and titanium 10 mm (88.6 t) rejected on mass. Overturnable by Brian with one word. Mount count/mass still parametric (0.8–8.0 t range at the ruled 8 mounts/facet; corrected 2026-12-19 — see correction note in the facet tolerance report), so the 3,504.3 t known record total is unchanged until mounts are ruled.

4. Bus fault clearing-time target: 1 ms. Ruled by Brian 19:38 CST ("Let's go with the one millisecond then"), matching the recommendation. Basis: fault feed 54.03 MJ/ms; stored energy alone sustains a full-power fault 4.56–5.77 ms, so a 1 ms clear sits inside the stored window before the feed dominates.

5. Bus dump resistor/tau: AS COMPUTED. Brian 19:39 CST: "Let's go ahead and go with your recommendation." Resistive dump at rated current, R = 1.851 mOhm, tau = 9.11–11.54 ms, peak 54.03 GW at bus voltage (10 kV record held). Faster dump rejected: it would push peak voltage to roughly ten times the bus.

6. Bus arc containment: SEALED SEGMENTED containment. Brian 19:39 CST: "Go ahead and do with your recommendation." Each bus section in its own sealed cell, pressure relief vented outward away from crystals and core, faulted section isolated — paired with the 1 ms clearing target (ruling 4). Open arc chutes not adopted.

ALL SIX RULED — 2026-12-19 evening. Facet: flat + graded adjusters; precision tolerances; carbon composite 10 mm (delegated, lightest-that-works criterion). Bus: 1 ms clearing; dump as computed R 1.851 mOhm, tau 9.11–11.54 ms; sealed segmented arc containment.

7. Facet mount count: 8 mounts per facet. Ruled by Brian 19:41 CST ("Alright let's do eight then"). Corners + edge midpoints for grading control under the precision class. Mount mass now bounded: 8 mounts/facet × 20 facets at the parametric 5–50 kg per mount = 0.8–8.0 t fleet range still open on per-mount mass (corrected 2026-12-19 from a misstated 8–160 t; 160 mounts × 5–50 kg = 0.8–8.0 t per the facet_mass.py code table); plate mass ruled at 32 t (ruling 3).
