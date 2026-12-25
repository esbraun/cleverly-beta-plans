Needs another review. 0 blockers, 1 major, 0 minors, 0 nits.

# X314 recovery repeat 4

Static review of library `dca3edab1cd..7cc6d29ab1d` against
[review 3 and response](recovery-review-3.md) and [recovery rev 2](root-remedy.md)
at plans `dad441cd3400`. No tests, studies or probes executed. Hold unchanged.

## Verified with no finding

- Review 3 major 1's four-row witness is addressed. The running maximum of
  interval ends exposes the gap after both heavy rows pin. Its residual is
  inside the roundoff band. The entrance and inward probes precede the last
  knot. Every accepted probe passes the mapped block checks, then full
  verification, including the Newton check when applicable.
- The direct and forced-hybrid regressions pin the actual failing branch,
  nonzero final-knot error, entrance, fitted probabilities, original score
  and normalized score. The interior carry distinguishes a distant root.
  No shared exemption, threshold, floor, nuisance or assessment changes.

## Major 1. Rounding can reverse the search direction at zero

At `src/cleverly/fluctuation/_bounded_root.py:53-58,141-145,234-241`,
the new probes search only in the direction selected by the rounded
normalized score. Use the same scalar design, bounds and tolerance as
review 3, with these data.

- A = (0, 1, 1, 0), g = (.9, .9, .01, .001).
- H = (3, 5, 1, 1) times 2^-29.
- w = (5 times 2^47, 3 times 2^47, 2^-6, 2^-6).
- Bounds (.25, .5), tol = 1e-12.

At zero, the clipped probabilities are (.5, .5, .25, .25). The heavy
pair cancels exactly in original units. The remaining mean is +2^-38,
above tolerance. The normalized masses of the heavy pair are .625 and
.37499999999999994, giving a directional contribution of -2^-55.
The two light rows together add about .1 times 2^-56. Even accurate
summation therefore selects a negative step.

In that direction the first heavy row leaves the ceiling first. The
original score can only increase, and both light rows stay pinned at
the floor. No negative probe solves it. The scalar branch returns a
miss. Yet epsilon = 7 times 2^29 gives all four probabilities .5,
exact original cancellation in both pairs and normalized error within
tolerance. The nearest edge is -logit(.001) times 2^29. This applies
to direct recovery or a forced unchanged hybrid after the tiny-design
shortcut, without predicting an unforced hybrid result or study impact.

When the initial projection is within roundoff and the current mapped
fit fails, check plateau entrances in both directions, including on
a zero step. Retain the existing acceptance checks. Pin this example
with a forced hybrid miss and a carry that distinguishes the nearest
edge. No sibling directional search in the fluctuation package.

## Response

| Finding | Disposition |
| --- | --- |
| Major 1 | Adopted on `codex/x314-solver` @ 613d6582743 including fbbf4b6434c. Inspect both orientations in the roundoff band even at zero, merge by distance and retain the mapped verification. Direct and forced controls cover both signs, reversed and zero projections and carries. Static checks only. |
