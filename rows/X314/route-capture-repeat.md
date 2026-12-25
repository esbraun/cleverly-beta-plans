# X314 route capture repeat

**Clean for this scope.** Reviewed the changes from 30133c8e95e5 to
f2650a19f4cb against R e8935ffeb594, D eccc61e254d and C 26a892ca2a3.
The [capture major](route-capture-review.md) and the [design blocker](route-design-review.md)
are resolved. No new defect found in the changed capture or comparison paths.

- All three trees expose the helpers used by [capture](route_capture.py).
  The multiplier module has the same blob in each tree. For these single
  draws the family checks follow TMLE._with_simultaneous in order.
  With one ordinary estimate withheld, the excluded estimate records its
  own reason and its eligible partner records too_few_members. An eligible
  target missing from an existing family records unexplained. A named
  member with nonfinite limits retains its name and support, so the
  reader flags the invalid output even when all roles agree.
- [Comparison](route_compare.py) keeps the marginal SE and CI gate
  separate from the band. A valid identity band survives pointwise
  withholding. Removing that band on one key and restoring it on another
  leaves separate losses and gains for both baselines. A node exclusion
  can leave a valid family of two or more. Unexplained absence, stray
  names, singleton families and a common missing contrast set shape_defects
  even with a complete join. Explained omissions still require review.
- Inspected the [synthetic controls](test_route_compare.py) for those
  distinctions. The identity example tests reader behavior. The pinned
  calls retain their configured scale. This static review ran no code,
  fixtures or studies and makes no availability or clearance decision.
