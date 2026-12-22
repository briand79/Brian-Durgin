# Zero physical volume in a folded-space model

**Status: mathematical framing only.** This note records a proposed idea for
study. It is not a result from Event Horizon simulations, a derived engine
mechanism, or evidence that physical space can be folded to zero volume.

## Physical-volume definition

On a spatial slice with positive-definite metric \(g_{ij}\), the proper
three-volume of a region \(\mathcal R\) is

\[
dV_{\mathrm{phys}} = \sqrt{\det(g_{ij})}\,d^3x,
\qquad
V_{\mathrm{phys}}(\mathcal R)
  = \int_{\mathcal R}\sqrt{\det(g_{ij})}\,d^3x.
\]

The proposed **zero-physical-volume condition** is

\[
V_{\mathrm{phys}}(\mathcal R)=0.
\]

For a regular, positive-definite spatial metric and a region with nonzero
coordinate volume, the volume density is positive and the integral is
positive. A zero result therefore requires a zero-measure region or a
degenerate/singular metric; it does not follow merely from describing space as
“folded.”

## Illustrative fold map

For a reference region of volume \(V_0\), consider an explicitly
hypothetical linear map \(x'^i=F^i{}_j x^j\). Its mapped coordinate volume is

\[
V'_{\mathrm{coord}} = |\det F|\,V_0.
\]

Setting \(V'_{\mathrm{coord}}=0\) requires \(\det F=0\), which collapses at
least one dimension and makes the map non-invertible. This is a toy
coordinate-space illustration, not a physical field equation: coordinate
volume alone is not proper physical volume, and a regular change of coordinates
does not change physical volume.

## Tachyonic fields and the zero-volume condition

The word “tachyonic” is used in two related but distinct ways. In a particle
interpretation, a tachyon would be a hypothetical faster-than-light particle;
no tachyon beam has been experimentally confirmed. In field theory, a scalar
field with a negative mass-squared term around the configuration being studied
is often called a **tachyonic scalar field** or **tachyon field**. The term
signals unstable modes in that context, not a beam of superluminal particles.

For a free scalar field in flat spacetime, the dispersion relation is

\[
\omega^2 = c^2 k^2 + \frac{m^2 c^4}{\hbar^2}.
\]

Writing \(m^2=-\mu^2\), with \(\mu^2>0\), gives

\[
\omega^2 = c^2 k^2 - \frac{\mu^2 c^4}{\hbar^2}.
\]

For modes with \(k<\mu c/\hbar\), \(\omega^2<0\), so the linearized mode
grows or decays exponentially rather than oscillating as a stable propagating
mode. This is an instability in that model, not evidence for a controllable
faster-than-light signal or beam.

Such a field could affect geometry only if a complete model specifies how it
contributes to stress-energy and solves for the resulting spacetime metric;
schematically, general relativity relates them by

\[
G_{\mu\nu}+\Lambda g_{\mu\nu}
  = \frac{8\pi G}{c^4}T_{\mu\nu}.
\]

The proper-volume formula remains

\[
V_{\mathrm{phys}}(\mathcal R)
  = \int_{\mathcal R}\sqrt{\det(g_{ij})}\,d^3x.
\]

Therefore, a tachyonic mass parameter alone does not set
\(V_{\mathrm{phys}}=0\), imply \(\det F=0\), or establish a folded-space
mechanism. Those conclusions would require a defined field, its coupling,
and a solved metric in which the spatial volume density actually vanishes or
the region has zero measure. The review literature discusses tachyon searches
and speculative neutrino interpretations, but reports no extraordinary
evidence for tachyons; the often-cited OPERA neutrino timing anomaly was later
superseded by follow-up measurements consistent with the speed of light.

## What remains unspecified

“Folded space” has no metric, stress-energy source, dynamics, boundary
conditions, or stability analysis defined here. No zero-volume region,
travel-time change, energy source, or engine performance is established. A
physical proposal would first need a regular spacetime model and an account of
whether any apparent zero comes from a coordinate choice, an actual metric
degeneracy, or a zero-size region. The volume integral above is standard
geometric bookkeeping; the proposed application to folded space is
speculative.

## References

- R. Ehrlich, “A Review of Searches for Evidence of Tachyons,” *Symmetry*
  14(6), 1198 (2022), [arXiv:2204.12017](https://arxiv.org/abs/2204.12017).
- CERN, [OPERA experiment reports anomaly in flight time of neutrinos from CERN to Gran Sasso](https://home.cern/opera-experiment-reports-anomaly-in-flight-time-of-neutrinos-from-cern-to-gran-sasso/);
  subsequent measurements by OPERA, ICARUS, LVD, and Borexino were consistent
  with the speed of light.
