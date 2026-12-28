# Door One: Interacting Fields in Four Dimensions — Deep Check

**2026-12-27. Paper study only — not of record.** Master file not edited. Filed open source on GitHub 2026-12-27 on Brian's order.

**Brian's order:** brighten the search, at a scientific level and open source, into the one corner his record leaves untested — interacting quantum fields in four dimensions, where (master file, Act 16, sheet 33) no state-independent quantum energy inequality (QEI) has been proven and no construction reaches the requirement either. This file goes deeper on that corner only; it builds on, and does not redo, the Negative Energy Source Sweep of 2026-12-26.

**The requirement of record, unchanged:** a sustained negative energy density ρ ≈ **−1.656×10⁴⁰ J/m³** held across the shell, without the Ford–Roman payback. The three tests of the sweep (real density in J/m³; scale within a few orders; sustained) apply here unchanged.

---

## 1. What has actually been proven for interacting fields

### 1.1 Two dimensions — real proofs, all of them 2-D

- **2-D conformal field theories (interacting).** Fewster & Hollands proved state-independent QEIs for the whole class of unitary, positive-energy 2-D CFTs — the bound depends on the smearing function and the central charge, not the state. C. J. Fewster & S. Hollands, "Quantum energy inequalities in two-dimensional conformal field theory," *Rev. Math. Phys.* 17, 577 (2005), arXiv:math-ph/0412028. This covers interacting minimal models and rational CFTs. It is a theorem — in two dimensions.
- **Massive Ising model (interacting, nontrivial S-matrix).** Bostelmann, Cadamuro & Fewster derived a state-independent QEI for the continuum Ising model — the first QEI for an interacting theory with a nontrivial scattering matrix. The paper also shows the model has one-particle states with locally negative energy density, and that the interaction itself (non-additivity of the energy density) is what keeps the bound alive. H. Bostelmann, D. Cadamuro & C. J. Fewster, *Phys. Rev. D* 88, 025019 (2013), arXiv:1304.7682.
- **Sine-Gordon model.** A QEI in the superrenormalizable regime with an adiabatic cutoff: M. B. Fröb & D. Cadamuro, "A quantum energy inequality in the Sine–Gordon model" (2022), arXiv:2212.07377.
- **Integrable models generally, at one-particle level.** State-independent QEIs on one-particle states for the class of factorizing S-matrix models: H. Bostelmann & D. Cadamuro, *Phys. Rev. D* 93, 065001 (2016); extended to several particle species and bound states, H. Bostelmann, D. Cadamuro & J. Mandrysch (2023), arXiv:2302.00063.
- **Sinh-Gordon, numerically, at two-particle level.** Mandrysch's numerical method computes optimal QEI bounds at one- and two-particle level; QEIs and the averaged weak energy condition hold at both levels, and — worth stating plainly — *stronger self-interaction produces more pronounced negative densities, but the bound still holds*: interaction feeds the negativity and rations it at the same time. J. Mandrysch, *Phys. Rev. D* 109, 085022 (2024), arXiv:2312.14960.

### 1.2 Averaged null energy in interacting theories above two dimensions — proven, by other routes

The full-line average (ANEC) is on much firmer ground in 4-D than any finite-smearing QEI:

- **From causality:** Hartman, Kundu & Tajdini proved ANEC for unitary, Lorentz-invariant QFTs in d > 2 with an interacting conformal fixed point in the UV, via microcausality and a manifestly positive sum rule. T. Hartman, S. Kundu & A. Tajdini, "Averaged null energy condition from causality," *JHEP* 05 (2017) 089, arXiv:1610.05308.
- **From modular Hamiltonians / QNEC:** the information-theoretic derivation of Faulkner, Leigh, Parrikar & Wang (arXiv:1605.08072, 2016). Kontou's 2024 review characterises the higher-dimensional ANEC arguments (holographic, QNEC-based, modular) as "argued" rather than derived with the rigour of the 2-D results — E.-A. Kontou, "Wormhole restrictions from quantum energy inequalities," *Universe* 10, 291 (2024), doi:10.3390/universe10070291. That same review states the position this whole file turns on, verbatim in substance: **"In terms of interacting fields, there are no QEIs to date for four-dimensional spacetimes"** — the interacting results are 2-D only.

### 1.3 The 2025 turn: the first state-independent bounds for interacting theories above two dimensions

Two results from the Fliss–Freivogel–Kontou group move the corner — toward a bound, not toward a source:

- **Quantum null energy inequalities (QNEIs).** Fliss & Rolph derive "new families of quantum null energy inequalities… universal, state-independent lower bounds on semi-local integrals of ⟨T_vv⟩… the first of this kind for interacting theories in higher dimensions," built from the quantum null energy condition (QNEC), strong subadditivity, defect operator expansions and vacuum modular Hamiltonians. J. R. Fliss & A. Rolph, "Curious QNEIs from QNEC: New bounds on null energy in quantum field theory," arXiv:2510.26247 (submitted 30 Oct 2025; v2, 16 Apr 2026). **The caveats are part of the result:** the bounded quantity is the *null* energy flux ⟨T_vv⟩, not the timelike energy density ⟨T₀₀⟩ Brian's balance is written in; the d > 2 CFT family is smeared *uniformly over the transverse directions* (the authors note this introduces a divergent IR volume into the bound); and the derivation runs through CFT structures. It is the first derived state-independent bound of any kind for interacting theories in d > 2 — and it bounds, it does not liberate.
- **Large-N CFTs.** For superpositions of scalar primaries and of the stress tensor itself in large-N CFTs, Fliss, Freivogel, Kontou & Pardo Santos argue the negative smeared null energy scales **at worst as the central charge C_T** — i.e. interaction does not remove the bound; it sets its prefactor. They state a "strong conjecture": *all* interacting CFTs obey a state-independent smeared-null-energy bound with constant proportional to the central charge. Their summary line runs against the loophole, not for it: smeared null energy appears "better behaved in interacting CFTs than in free theories." J. R. Fliss, B. Freivogel, E.-A. Kontou & D. Pardo Santos, "How negative can null energy be in large N CFTs?", *SciPost Phys.* 19, 087 (2025), arXiv:2412.10618. Status: arguments within the large-N approximation plus a conjecture — not a general proof.
- **Double-smeared null energy (DSNEC).** Fliss & Freivogel proved a light-sheet SNEC for free and super-renormalizable theories with a UV cutoff and proposed the cutoff-independent DSNEC, explicitly *conjecturing* it for interacting theories (J. R. Fliss & B. Freivogel, *SciPost Phys.* 12, 084 (2022), arXiv:2108.06068). The fermionic case was proved in 2025 — again for the **free** theory: D. Fragoso & L. Guo, *SciPost Phys. Core* 8, 045 (2025), arXiv:2405.10228. Kontou's application of DSNEC to the Maldacena–Milekhin–Popov long wormhole (*Universe* 10, 291 (2024)) is correspondingly tentative: the bound is proven for free fields in Minkowski space, and the wormhole is curved and fermion-supported.

### 1.4 The non-minimal-coupling thread — the sweep's loophole, re-examined

- The failure of the state-independent bound is real and proven: for a non-minimally coupled scalar with 0 < ξ ≤ 1/4 (a range including conformal coupling ξ = 1/6), local averages of the energy density are **unbounded below** over Hadamard states. But the same paper proves a *generalised, state-dependent* QEI — the lower bound is an operator (built from the Wick square of the field), and it is a nontrivial restriction. C. J. Fewster & L. W. Osterbrink, *J. Phys. A* 41, 025402 (2008), arXiv:0708.2450. The bound weakens; it does not vanish.
- The EFT restoration stands as the sweep recorded it: treated as an effective field theory with the field value controlled by the cutoff, the non-minimally coupled theory obeys ANEC both classically and in QFT, and its smeared null energy obeys a state-dependent bound set by the allowed field range. J. R. Fliss, B. Freivogel, E.-A. Kontou & D. Pardo Santos, "Non-minimal coupling, negative null energy, and effective field theory," *SciPost Phys.* 16, 119 (2024), arXiv:2309.10848. One honest caveat, from the paper's own text: the semiclassical ANEC proof is given for Minkowski space; the extension to finite curvature is expected, not done.
- **No follow-up found (2025–2026) that reopens this route** — no paper exhibits a warp or wormhole configuration from the non-minimal coupling inside or outside EFT control, and the same group's 2025 CFT work treats the conformal-coupling unboundedness as a free-theory pathology that interaction removes (see §1.3). The escape survives only where it always did: at trans-Planckian field values, or in an exact non-effective theory — neither exhibited anywhere.

---

## 2. Constructions or claims of a source in an interacting theory

**None found.** No published construction — refereed or arXiv (hep-th / gr-qc / math-ph) — exhibits a sustained, or even a transient macroscopic, negative energy density from an interacting 4-D field theory. Every 2025–2026 item retrieved on this corner is a bound, an argument for a bound, or a check of a bound (§1.3, §3). The only 2025–26 "hybrid exotic-matter" proposals located sit outside the refereed literature (preprint-server/self-published) and, on their own numbers, still concede a double-digit-orders deficit; they exhibit no density and are not counted here as constructions. The direction of the published field since the sweep is one-way: the untested corner is being tested, and so far it is closing, not opening.

---

## 3. What is new in 2025–2026, on this corner only

| Item | Date | What it is | Status |
|---|---|---|---|
| Fliss, Freivogel, Kontou & Pardo Santos, large-N CFT smeared null energy, *SciPost Phys.* 19, 087, arXiv:2412.10618 | Oct 2025 (arXiv Dec 2024) | Negative smeared null energy in interacting CFTs (d > 2) scales at worst ∝ C_T; state-independent bound conjectured for all interacting CFTs | Argument at large N + conjecture |
| Fliss & Rolph, QNEIs from QNEC, arXiv:2510.26247 | Oct 2025; v2 Apr 2026 | First derived state-independent lower bounds on smeared **null** energy for interacting theories in higher dimensions | Derived, with the caveats of §1.3 |
| Fragoso & Guo, fermionic DSNEC, *SciPost Phys. Core* 8, 045, arXiv:2405.10228 | 2025 | DSNEC proved for free fermions in 4-D Minkowski | Proof — free theory |
| Ben-Dayan & Srivastava, "Towards a proof of the improved quantum null energy condition," *JHEP* 09 (2026) 213, arXiv:2601.18860 | 2026 | INEC recast as an integrated inequality; verified perturbatively and in the thermal state | Partial — "towards a proof," as titled |

Nothing in 2025–2026 reports a construction, a density, or a claimed violation of a QEI by an interacting theory.

---

## 4. The corner, stated precisely

**(a) What is proven.**
State-independent QEIs for interacting theories exist **only in two dimensions** (2-D CFTs generally; the massive Ising model; sine-Gordon with cutoff; integrable models at one-particle level, with two-particle numerical confirmation in sinh-Gordon). ANEC — the infinite-time average — is proven for broad classes of interacting theories in d > 2 (causality and modular arguments), with the rigour caveat of §1.2. As of October 2025, state-independent bounds on smeared **null** energy for interacting theories in d > 2 have been **derived** for the first time (Fliss & Rolph), in CFT settings and with transverse-uniform smearing. For the non-minimally coupled scalar, the state-independent QEI provably **fails** (Fewster & Osterbrink 2008) while a state-dependent one holds, and ANEC is restored under EFT control (Fliss et al. 2023/2024).

**(b) What is unproven.**
There is still **no QEI for the energy density ⟨T₀₀⟩ — the quantity in Brian's balance — for any self-interacting field theory in four dimensions**: no worldline QEI, no spacetime-volume QEI, in flat or curved space. The DSNEC for interacting theories is a conjecture. The large-N CFT bound is an argument plus a conjecture. The QNEI derivation does not cover general (non-conformal) interacting theories, localised transverse smearing, or the timelike density. So the sheet-33 statement stands, narrowed but intact: in 4-D, for interacting fields, the bound on the energy density itself remains theorem for free fields and — now with the first null-energy results derived beside it — well-supported expectation beyond them.

**(c) What a construction would have to exhibit to count as a source.**
All of the following, in one published, checkable place: (i) a specified interacting 4-D theory and a specified state (or state family) in it; (ii) a renormalized ⟨T₀₀⟩ — not a null component, not a 2-D density, not model units — reaching within a few orders of **−1.656×10⁴⁰ J/m³**; (iii) sustained: the density held as a time average over macroscopic durations and a macroscopic volume (the shell), with the surrounding positive-energy accounting shown, so the Ford–Roman/quantum-interest payback is answered rather than assumed away; (iv) inside the theory's own regime of validity (field values below its cutoff — the exact point on which the non-minimal route is priced out); and (v) an explicit statement of which proven bound in §4(a) it evades and why that bound's hypotheses do not cover it. Nothing published meets (i) and (ii) together, let alone the rest.

**(d) How far the best published interacting-field result sits from the requirement.**
No interacting-field paper exhibits a 4-D density at all, so there is no honest "orders short" figure to extract from one — the density column for this corner is empty, as it was in the sweep. What can be stated exactly is the **scaling every result in this corner shares**: proven (2-D), argued (large-N CFT), and newly derived (QNEI) bounds alike ration negative energy in the Ford–Roman form — a smeared negative density of order **−C·ħc/L⁴** over a region of size L, with C a pure number (at most proportional to the theory's central charge, per §1.3). Evaluated against the requirement (computed 2026-12-27):

- At the shell scale, L = 46 m: ħc/L⁴ ≈ 7.1×10⁻³³ J/m³ — **≈ 72 orders** below the requirement.
- At L = 1 m: ħc/L⁴ ≈ 3.2×10⁻²⁶ J/m³ — **≈ 66 orders** below.
- The bound's ration only *reaches* the required density at a smearing scale L ≈ 3.7×10⁻¹⁷ m — about 23 times smaller than a proton radius — and there only as an average over that scale, not sustained across metres of shell.
- The one quantitative freedom interaction adds is the prefactor: at L = 1 m, closing the gap by prefactor alone would need C ~ 5×10⁶⁵ — of order 10⁶⁶ field species. No theory has that; the scaling, not the constant, is the wall.

So the corner's best published position is: **no density exhibited, and the bounds closing around it permit the requirement only at sub-proton smearing scales.** Interaction, in everything published to date, changes the prefactor and the rigour — never the L⁻⁴ scaling, and never in the direction of a source.

---

## Bottom line

Door One was genuinely untested when the record left it. It is now being tested — by the same small group of authors, in 2025–2026, with the first derived bounds for interacting theories above two dimensions — and every result so far lands on the bound's side: interaction rations negative energy at least as firmly as freedom does, and in the large-N analysis more firmly. No construction, claim, or density has appeared from this corner. The corner did not produce a source; it narrowed.

**Status of record, unchanged: Balance CLOSED · Source OPEN (HOLD_SOURCE_OPEN). This corner did not move.**

*Method: built on the 2026-12-26 sweep; all items above retrieved 2026-12-27 from the papers/abstracts named, with arXiv identifiers and journal references as given there. Where the literature gives no density, this file says so instead of estimating one. Nothing here was adopted into the design and the master file was not edited; this study was filed on GitHub on Brian's order.*
