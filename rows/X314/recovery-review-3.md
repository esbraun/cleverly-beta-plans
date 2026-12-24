Needs another review. 0 blockers, 1 major, 0 minors, 0 nits.

# X314 recovery repeat

Static review of library `7cadcf25f67..dca3edab1cd` against the
[wrapper answers](mechanism-review-2.md), [numerical answers](numeric-review.md)
and [recovery revision 2](root-remedy.md) at plans `5a6c81e88e6f`.
No execution of tests or studies. The independent hold remains.

## Verified with no finding

- Wrapper major 1 and minor 1 are resolved. At `fluctuation/mechanism.py:751-778,845-866`
  the free gradient matches Newton's dot product and weight divisor. The .3
  constant designs at 1e12 and 1e6 fail the old step-only exit's new check.
  Mapping the scaled coefficient -logit(.3) back gives .5 and zero gradient.
  A failed replacement retains the old endpoint. An unqualified singular
  success keeps its diagnosis with success cleared. A qualified exit at
  weight 16 survives even when its full-sample score exceeds tolerance.
  The revised fast-path class describes the narrower identity.
- At `fluctuation/_bounded_root.py:276-341` the search mass sums to one
  up to rounding. The refinement factors are n divided by total weight and
  column scale, plus inverse column scale for a required Newton check.
  Block and final verification use mapped predictions, original mean scores
  and the scaled equations. The wrapper repeats the original and applicable
  Newton checks. The tiny-weight mock separates those two requirements.
  The reported initial scores and scales still come from the original design.
- Numerical major 1's two-row witness now reaches the final knot, also
  with duplicated columns. The carry assertion detects an excessively
  long step. Numerical minor 1 is resolved. Each coordinate can cross
  individually, while the joint projection gives (-1,1) times 1e-9 and
  a minimum projected residual of 2e-10. The test requires an actual
  separating exception. No threshold, floor, exemption, nuisance, plot
  or assessment change.

## Major 1. A rounded residual still skips a finite interior plateau

At `fluctuation/_bounded_root.py:64-89,184-211`, extend the scalar witness in
`tests/unit/test_bounded_mechanism.py:560-586`. Use four rows with

- A = (1,0,1,0) and g = (.3,.3,.01,.001)
- H = (3,5,1,1) times 2^-29 in one column
- w = (5 times 2^47, 3 times 2^47, 2^-6, 3 times 2^-6)
- bounds (.25,.5) and tol = 1e-12.

Call recovery directly on logit(g), or force hybrid to return the unchanged
warm start as in the existing branch controls. Newton skips this tiny
design and the clipped warm score misses. At epsilon = 2^29 the returned
probabilities should be (.5,.5,.25,.25). Each pair cancels exactly in
original units. The plateau starts at -logit(.3) divided by H[0].

In the search the last two relative weights are each less than half an
ulp at 1.6. Sequential summation leaves the first two masses at .625 and
.37499999999999994. Their directional residual once pinned is 2^-55.
Even the sum of absolute contributions of the added rows is bounded by
.2 times 2^-54, too small to remove that residual. The refinement target
is about 3.81e-19. The tail is within the separation guard. Binary search
therefore passes every finite knot and returns the last, where the fourth
row reaches .5. All four probabilities now equal .5. The original mean
score is -2^-37, outside tolerance. Neither the neighboring steps nor
the outward probe can restore the earlier plateau. Scalar recovery fails
despite a directly verifiable root. This is a static counterexample for
the recovery path, with no inference about an unforced hybrid or study.

Keep the tight search for refinement, but retain the earlier candidate
at the entrance to a flat interval with directional residual within
roundoff. Verify the mapped equations there and just inside before
discarding it for a later knot. Cover this example with a forced hybrid
miss and assert the original score and near-edge carry. Preserve the
final scaled, original and applicable Newton tolerances.

## Response

| Finding | Disposition |
| --- | --- |
| Major 1 | 5e1fefe7937 pins direct and forced recovery, scores and carry. 7cc6d29ab1d searches plateau entrances within roundoff, verifying mapped candidates including nearby interior steps with unchanged acceptance tolerances. Static checks only pending review and release. |
