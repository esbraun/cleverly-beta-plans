Merge after fixes for this slice only. Both fixes verified. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 B1 numerical repeat

Static review against [the prior findings and response](missing-numeric-review.md)
at plans `10f298977185`. On `codex/x314-treatment`, reviewed only
`42912487a252053d059c24a7dccc8bf7ba8d65b8` and
`ac2583a16382a158d5bf6107877736746b2fd16f` since
`07e95999cd5606f14b90e4c74c7a98497f9f9780`, with their immediate dependencies.
The owner reports 28 plus 42 fixed checks passed. No runs here. The independent
hold on launches and merge remains in force.

## Verified, no finding

1. Both bounded callbacks discard trial diagnostics. The certificate resets
   its result on each check. Failed returns keep their own proposal and reason.
   The missing-step stub tries zero before returning the failed nonzero fit.
   The treatment stub qualifies a nonzero trial then returns zero. Both assert
   absent trial fields on failure. At finish the zero return is checked again
   and exposes its own 0.1 correction.
2. Entry and proposal checks use frozen strata aligned to the comparison rows.
   The finite product 1e-320 fails on its reciprocal in stratum 1. Mutating
   the caller's codes leaves the first observation failure in stratum 1 with
   two invalid rows. The tests distinguish NaN from 1.25 and check the
   reported value, population, arm and component. The validity rule is unchanged.
3. The tests strengthen diagnostic assertions. No threshold, exemption,
   solver choice or statistical claim changed in these fixes.

## Findings

None. No further remedy required for either minor.
