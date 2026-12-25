Merge after fixes. 0 blockers, 0 major, 0 minor, 0 nits. All four findings resolved in this scope.

## Verified, no finding

Static repeat of [step](step-review.md) and [fit and path](fit-path-review.md) against
`04b0e427194..18f5153dacd` on `codex/x314-treatment`. Reviewed only the three helpers and
corresponding test changes. No tests or studies run. This verdict covers these fixes only.

- Step B1. The fit checks stored weight bits before selecting active rows. The block
  independently refuses subnormals. For 400 weights of 2^-900 the shift is 891,
  so trial and endpoint comparisons use a mass of 400/512 with slack in the same
  units. The forced clipped root still loses more than 0.64 in unit-weight terms.
  Tests check that loss in reporting units, refusal at the least subnormal, and
  product underflow with mixed normal weights in both comparisons.
- Path B1. The interval shortcut accepts only enclosed passes. Common-denominator
  integer comparisons distinguish equality from a strict excess of 2^-63 even
  when both displayed ratios round to three. The tiny stratum checks both 13/3
  and 3/13, and rescaling before inverse weighting recovers K = 16/13. The
  treatment probability exclusion zone leaves headroom for that scaling.
- Fit B2. The returned full-layout means are checked against tol times the
  smaller of one and mean weight. The cancellation example and forced second
  call cover a finite miss, with the failing arm and stratum retained and no retry.
- Path M1. Supplying two fitted codes with only code zero observed yields 48
  records for two arms, including 16 unevaluable records for code one. Missing
  reference bounds leave the other groups active. Callers must supply the fitted
  count when codes can be absent.
- Tests add witnesses without changing shared tests, thresholds or exemptions.
