# X333 implementation review, repeat

**Verdict: merge.** The seven findings of [the first review](implementation-review.md) are answered. 0 blockers, 0 majors, 1 minor.

Read: `e10062d3..f7f3e0af` and the updated PR body. The independent review is separate.

## Each fix

| finding | right | the new test fails without the fix |
| --- | --- | --- |
| 1. stratum rank of a contrast | yes | yes, on both scales |
| 2. three masks | yes | yes, one test for each mask |
| 3. stale stopping rule | yes: only a log-ratio contrast has that exit (`needs_projection`), and the page now says so. The waiver is gone | a page |
| 4. `coefficients()` | yes, at the three sites | yes for `base.py`, with both sites reverted together: the `msm=` case and the contrast case each fail. No for the longitudinal site, see below |
| 5. claims on coding | yes, in the page and the PR body | text |
| 6. positive-weight rows of R6 | yes | yes: the pooled mutation fails both cases, and the stratum mutation fails the stratum case |
| 7. `type(error)` at the MSM stratum check | the comment is true | not applicable: it changes no behaviour |

## Siblings of finding 1

None found. A spy on the replicate call recorded every exception that was not `_UnidentifiedProjectionError` in 17 bootstraps of 20 replicates,
each with a rare feature: `Linear` and `Indicators` contrasts, both scales, in sample and cross-fitted, two repeats, strata, three arms, a
missing outcome, an intermediate at both levels, weights, `msm=` with the identity, log and logit links, a dose, `DRTMLE` and per-arm `CTMLE`.
It recorded none, and every fit lost replicates, all counted in `n_unidentified`. `check_projection_rank` has no other point-treatment
caller without `error=`.

Not covered: `targeting_scheme="fold"`. A replicate with a singular fold still fails there as a `LinAlgError` or `DataError` that is not
counted, which is the unbuilt R1 and R4.

## The other sites with `rows[0]`

- `survival/result.py:1419`: the keys cannot differ. Every row comes from one function, and its optional keys (`cause`, the band) depend on
  the fit and not on the row.
- `longitudinal/estimator.py:15577` and `:15801`: the keys cannot differ. Each row is one literal dictionary.

## Finding

**Minor: the longitudinal half of finding 4 has no test.** `src/cleverly/longitudinal/estimator.py:4215`. The fix is right: a fitted log-link
working model with one coefficient restamped `few_deciding_units_plugin` gives a table with an empty `std_err` at both scales, and the old
expression raises `KeyError: 'std_err'`. No test in the diff covers it. Fix: add that case beside
`test_the_ratio_view_of_a_log_link_exponentiates_the_coefficients`.

## Checks run

- The new module: 49 passed. The five modules that read summaries and result frames, for the two new fixtures: 4,028 passed.
- `docs_impact` passes. The four longitudinal waivers are true: only the frame of `coefficients()` changed there.
- Ruff check on `src` and `tests/unit`, and ruff format on those and `docs`, pass. Mypy, the docs build and the other modules of the first review were not rerun.
