# Gate 07 research cheat sheet

**Status: OPEN — physical source required.** Gate 07 investigates whether
the negative energy modeled for a warp-bubble wall can be physically produced.
No suitable source or working warp bubble has been demonstrated.

## Key numbers

| Comparison | Result |
|---|---|
| Project's reference peak density at `v = c` | `1.73 × 10^40 J/m³` |
| Ideal Casimir density at a `30 nm` gap | `−535 J/m³` |
| Difference in density magnitudes | About `37.51` orders of magnitude |

These are **model estimates**, not measured or extractable engine energy. The
comparison depends on the specified geometry, speed, and ideal plate assumptions.

## Calculate a reference case

From the repository root, run:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon\audits\gate07-research-2026-12-20\gate07_calculator.py --interactive
```

Enter the bubble **radius** in metres, wall scale in metres, and speed as a
fraction of light speed. Press Enter to accept the defaults: 23 m, 4.1667 m,
and 0.1c. Wall scale means `1/sigma`; the smooth profile has no sharp wall
boundary, and this scale is not its 10%-to-90% thickness. The output is the
theoretical energy density at one equatorial point at radius `R`, not power,
total energy, a stability result, or evidence of a physical source.

The calculator accepts radii and wall scales from `1e-6` to `1e9` metres,
with radius divided by wall scale between `0.01` and `1000`, and speeds from
`0` to `1` times light speed. These are numerical input limits, not claims
that a geometry is physically achievable.

To also save a plot, add `--plot wall-profile.svg` to the command above and
open the SVG in a browser. The option also works with `--radius-m`,
`--wall-scale-m`, and `--speed-fraction` instead of `--interactive`; an
existing output file at that path will be replaced.

The plot shows the theoretical energy density along an **equatorial radial
slice**, from `max(0, R - 4 * wall scale)` to `R + 4 * wall scale`. It includes
`R` exactly and is not a map of the entire bubble, total energy, or evidence
of a physical source or working drive. Its vertical range follows the sampled
values; the largest sampled magnitude is not asserted to be the exact peak.

For an overlay, repeat `--compare-speed` or `--compare-wall-scale` alongside
`--plot`, for example:

```powershell
python .\sol-lattice\sol_ai_lattice-2026-12-20\event-horizon\audits\gate07-research-2026-12-20\gate07_calculator.py --plot comparison.svg --compare-speed 0.01 --compare-speed 0.5 --compare-wall-scale 8
```

The baseline uses the normal radius, wall scale, and speed inputs. Each speed
comparison changes only speed; each wall-scale comparison changes only wall
scale. Up to five distinct comparisons share the same radius and linear axes.
The horizontal range covers the widest sampled wall range; narrow curves and
small densities can be hard to distinguish at very different scales, and
identical curves may overlap. The legend identifies the cases.

## What the research says

- **Alcubierre model:** Its bubble-wall calculation calls for negative energy
  density. The project's corrected integrated-energy estimate is a
  slice-dependent model result, not a built source or ADM mass.
- **Positive-energy model:** Fuchs et al. describe a numerical matter-shell
  model that is constant-velocity and slower than light—not a working engine.
- **Tachyon beam:** No controllable faster-than-light beam has been confirmed.
  A tachyonic field can instead describe an instability.
- **Zero reflectance** means no reflected power for a specified setup; it does
  not mean zero energy or a warp bubble.

## Next steps

1. Define the proposed geometry, physical source, and boundary conditions.
2. Independently check the equations, energy conditions, and stability.
3. Have qualified specialists review any proposed laboratory work.

The detailed [Gate 07 research](../audits/gate07-research-2026-12-20/EVENT_HORIZON_GATE07_RESEARCH_PACKAGE_2026-12-20.md)
and [spacetime comparison](../spacetime-warp-research.md) remain available.
The supplied [interacting-fields corner study](../INTERACTING_FIELDS_CORNER_2026-12-27.md)
is marked not of record and has not been independently checked here; it does
not alter the source-open status.
