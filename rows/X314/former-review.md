# X314 independent review of former-rule arithmetic

No blockers, majors or minors. One documentation nit. Static inspection
only of `former_read.py` and `test_former_read.py` at plans `2076895d1636`
against plan rev 11, frozen acceptance rev 4 and the caller review.
No execution, launch or hold change.

- Compared the historical clipping test and fixed groups at library
  `a0e7ec11fe2` with proposal formation and former diagnostics at
  `68579f9b8f0`. For required rows with valid incoming probabilities,
  the reader uses the full local increment, preserves identity and
  direction, applies only explicit bounds, tests absolute increments
  strictly above log(3) on changed rows and then forms complements.
  The .01 and .1 witnesses distinguish a ratio-only hit on auto from
  clipping-only on explicit bounds. Substituting either wall or a
  partial step loses the auto hits.
- Checked whole and stratum populations, independent arm columns,
  reference tails, all six weighted cuts and tie inclusion. Exact dyadic
  cross-products test both ratio limits against frozen entries. The
  tiny-weight controls distinguish equality from either side even when
  the displayed ratios agree. The tests also cover joint hits, strict
  increment equality, empty groups, skipped and unreached decisions,
  invalid inputs and saturation with and without explicit clamping.
- Nit in `FormerPath.read`. The comment calls the signed round-trip
  guard historical. It belongs to the candidate tilt. The older tilt
  protected only zero increments. Keep the calculation as written.

This covers supplied arrays only. Capturing proposals before rejection,
excluding unused rows and trials, associating decisions with paths and
aggregating first hits remain outside this review.
