# Event Horizon spacetime and warp research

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

## Alcubierre warp-metric comparison

Alcubierre's 1994 paper provides a **theoretical comparison**, not a
demonstrated mechanism for this project. In units where \(G=c=1\), its
spacetime metric can be written as

\[
ds^2=-dt^2+\left(dx-v_s(t)f(r_s)dt\right)^2+dy^2+dz^2,
\]
\[
v_s(t)=\frac{dx_s}{dt},\qquad
r_s=\sqrt{(x-x_s(t))^2+y^2+z^2}.
\]

Here \(x_s(t)\) is the prescribed bubble-center trajectory and \(f\) shapes
the bubble. One smooth profile used in the paper is

\[
f(r_s)=
\frac{\tanh[\sigma(r_s+R)]-\tanh[\sigma(r_s-R)]}
     {2\tanh(\sigma R)},\qquad R>0,\quad \sigma>0.
\]

The parameter \(R\) controls the approximate bubble radius and \(\sigma\)
controls the wall's steepness. The model describes a prescribed spacetime
geometry; it does not explain how an engine would create or control it.

On the paper's constant-\(t\) slices, the spatial metric is
\(g_{ij}=\delta_{ij}\), so \(\det(g_{ij})=1\) and

\[
V_{\mathrm{phys}}(\mathcal R)=\int_{\mathcal R}d^3x.
\]

Thus a region with positive coordinate volume on these slices has positive
proper volume: **this warp metric does not give a zero-volume fold**.
Spacetime can nevertheless be curved because the spatial slices are embedded
in spacetime with a nonuniform shift.

For this metric, the energy density measured by observers normal to the
constant-\(t\) slices is, in the same units,

\[
\rho=-\frac{v_s^2}{32\pi}
  \left[\left(\frac{\partial f}{\partial y}\right)^2+
        \left(\frac{\partial f}{\partial z}\right)^2\right].
\]

It is nonpositive and is negative where the bubble is moving and the
transverse profile gradient is nonzero. This is the paper's exotic-energy
obstacle, not evidence that such a source can be built. The specified metric
does not include a tachyon beam, a coupling to a tachyonic scalar field, or
the project's engines. Its form alone does not establish a method for
traveling into the past.

## Positive-energy comparison: Fuchs et al. (2024)

Fuchs and colleagues study a different, **constant-velocity, subluminal**
warp-like spacetime. They numerically combine a regular matter shell with a
shift-vector distribution; unlike the Alcubierre example above, their model
uses a non-unit lapse and a non-flat spatial metric. The authors report that
their example satisfies the null, weak, dominant, and strong energy conditions
within their numerical analysis. It is not obtained by changing the sign of
the Alcubierre energy-density formula: it uses a different geometry and
stress-energy distribution.

Positive total mass alone is not enough to establish the energy conditions.
For example, the weak energy condition requires, at each point,

\[
T_{\mu\nu}u^\mu u^\nu\geq 0
\quad\text{for every timelike observer }u^\mu.
\]

Pressure and momentum flux also matter; checking just one observer's energy
density is insufficient. The paper's example uses an inner shell radius of
10 m, an outer radius of 20 m, and a shell mass of approximately
\(4.49\times10^{27}\) kg, or 2.365 Jupiter masses. These are parameters of
the numerical example, not requirements calculated for this project.

| Question | Fuchs et al. comparison | Proposed zero-volume fold |
|---|---|---|
| Motion | Constant-velocity, slower-than-light model. | Desired spacetime connection is not yet a defined trajectory or metric. |
| Source | Matter shell with a modeled stress-energy distribution. | No engine or tachyon-beam stress-energy source has been specified. |
| Volume | Non-flat spatial metric; the study does not claim a zero-volume fold. | Zero proper volume remains a separate, unestablished condition. |
| Time travel | The model does not demonstrate travel into the past. | No mechanism for past-directed travel has been established. |

The authors do not model bubble acceleration or deceleration in their
constant-velocity solution. Their numerical result is a theoretical comparison,
not an experimentally demonstrated drive or a design for the project's engines.
It does not establish that a tachyonic field generates the shell, that a beam
can control it, or that its geometry can reach zero proper volume.

## Existing code and formula matching

The Gate 07 research script
[`eh_gate07_study.py`](audits/gate07-research-2026-12-20/eh_gate07_study.py)
already implements the Alcubierre shape function above and estimates its
radial derivative by a centered finite difference. Its equatorial peak
calculation reports the **magnitude** of negative energy density, not a
positive-energy source. The code uses SI units and `v_over_c` as a
dimensionless speed; the comparison above uses \(G=c=1\). On the equatorial
plane, restoring units gives

\[
|\rho|=\frac{c^4}{32\pi G}
  \left(\frac{v_s}{c}\right)^2
  \left(\frac{df}{dr_s}\right)^2.
\]

Focused tests compare the coded profile and finite-difference derivative with
the paper's profile and its analytic derivative, and check speed-squared
scaling of the sampled peak. These are software checks, not a physical
validation of a warp drive. A separate check numerically integrates the full
angular dependence of the Eulerian energy density. The spherical angular
factor is \(8\pi/3\); an earlier version of the script used \(4\pi/3\) and
therefore understated the integrated energy magnitude by a factor of two.
This slice integral is not the ADM mass. The script does not implement the
complete Fuchs shell solution, an engine-generated bubble, a tachyon source, or a zero-volume
metric. Modeling those would require an explicitly specified source and
spacetime, consistent units and boundary conditions, and independent checks of
the field equations and energy conditions; the papers alone do not supply a
working engine design.

## Reference problem and review handoff

The following is a **research control**, not a defined physical engine or a
zero-volume solution. Set \(G=c=1\), let time have units of length, and use
the Alcubierre metric above with \(R=23\,\mathrm m\),
\(\sigma=0.24\,\mathrm m^{-1}\), \(v_s=0.1\), and \(x_s(t)=0.1t\).
The reference trajectory is prescribed at constant speed for all times; it
does not describe bubble creation, acceleration, or shutdown.

Boundary assumptions: the smooth profile approaches zero at spatial infinity,
where the metric tends to Minkowski space. It has a decaying tail, not a sharp
finite outer boundary. The constant-time spatial metric is Euclidean, so every
finite region of positive coordinate volume has positive proper volume.

The stress-energy mathematically **required** by this geometry would be
\(T_{\mu\nu}=G_{\mu\nu}/(8\pi)\), with zero cosmological constant. This is
an inverse-geometry definition, not an identified physical material or beam.
No source, equation of state, or coupling for the proposed engines or a
tachyonic field has been specified.

An independent calculation of the Eulerian energy-density projection uses the
3+1 Hamiltonian constraint. For unit lapse, flat spatial metric, and shift
\(\beta^x=-v_s f\), its extrinsic-curvature components give
\(K^2-K_{ij}K^{ij}=-v_s^2[(\partial_y f)^2+(\partial_z f)^2]/2\).
The constraint therefore reproduces the density in the Alcubierre comparison
above. At \(t=0\), \((x,y,z)=(0,23,0)\,\mathrm m\), this gives approximately
\(-1.734\times10^{38}\,\mathrm{J/m^3}\) after restoring SI units.
A finite-difference regression check evaluates this constraint separately
from the analytic radial derivative.

This negative value for a timelike Eulerian observer **violates the weak
energy condition** at that point. It is not a complete assessment of all
energy conditions or all spacetime points, nor an independent solution of
every Einstein equation. Stability remains **undetermined**: a metric alone
and a negative energy-density result do not establish the dynamics of
perturbations without a specified source model and evolution equations.

For an external general-relativity and relevant laboratory review, provide
this reference metric and test, and ask reviewers to check the tensor
conventions and units, required stress-energy and conservation, energy
conditions beyond the sampled point, stability and boundary assumptions, and
whether any proposed experiment measures a relevant quantity. **No specialist
review or laboratory validation has been obtained.**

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

The proposed **zero-volume fold** has no specific metric, stress-energy source,
dynamics, boundary conditions, or stability analysis defined here; the
Alcubierre metric above is a comparison, not a solution to that proposal. No
zero-volume region, travel-time change, energy source, or engine performance
is established for the project. A physical proposal would first need a regular
spacetime model and an account of
whether any apparent zero comes from a coordinate choice, an actual metric
degeneracy, or a zero-size region. The volume integral above is standard
geometric bookkeeping; the proposed application to folded space is
speculative.

## References

- M. Alcubierre, “The warp drive: hyper-fast travel within general relativity,”
  *Classical and Quantum Gravity* 11, L73-L77 (1994),
  [arXiv:gr-qc/0009013](https://arxiv.org/abs/gr-qc/0009013).
- J. Fuchs et al., “Constant Velocity Physical Warp Drive Solution,”
  *Classical and Quantum Gravity* 41, 095013 (2024),
  [arXiv:2405.02709](https://arxiv.org/abs/2405.02709).
- R. Ehrlich, “A Review of Searches for Evidence of Tachyons,” *Symmetry*
  14(6), 1198 (2022), [arXiv:2204.12017](https://arxiv.org/abs/2204.12017).
- CERN, [OPERA experiment reports anomaly in flight time of neutrinos from CERN to Gran Sasso](https://home.cern/opera-experiment-reports-anomaly-in-flight-time-of-neutrinos-from-cern-to-gran-sasso/);
  subsequent measurements by OPERA, ICARUS, LVD, and Borexino were consistent
  with the speed of light.
