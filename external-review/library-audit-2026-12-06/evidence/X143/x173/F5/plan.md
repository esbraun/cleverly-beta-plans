# X173-F5 fix plan: bound the expanding members of the reassignment propensity library

Finding: [X173-F5](../../../../external-review/library-audit-2026-12-06/findings/X173-F5.md)
(blocker, scale). Pinned commit cleverly-tmle `828bb2c7`.

## Problem

`default_library` (`_reassignment.py:131-168`) has two members that expand the `k` encoded
mechanism columns densely before a logistic fit, and `select_propensity` cross-fits each in 10
folds:

| member | columns | float64 bytes per fold | at n = 100k, k = 355 | at n = 1M, k = 355 |
| --- | --- | --- | --- | --- |
| pairwise | `k + k(k-1)/2` | `0.9 n x cols x 8` | 42.4 GiB (observed, OOM) | 424 GiB |
| spline (5 knots, cubic) | `7k` | same | 1.8 GB, plus `LogisticRegressionCV` copies | 18 GB |
| main, hgb, yours | `k` or binned | | 0.26 GB | 2.6 GB |

The registered study (six covariates, n 1,000 to 4,000) never reached either bound.

## Option A (recommended): drop an expanding member above a size bound, and say so

One helper, `_skipped_members(n, k)`, decides the skips from the row count and the encoded
mechanism width; both `ReassignmentLaw.fit` (before `select_propensity`) and
`preparation_fits` (`_reassignment.py:316-317`, today `len(self.members(0))`) call it, so
`planned_refits` counts exactly the fits that run. A default expanding member is skipped when
its dense expansion of one training fold, times a peak factor (2 for the spline member, whose
`LogisticRegressionCV` slices the expanded matrix for its own folds and expands the test fold;
1.5 for pairwise), exceeds `max(4 x design bytes, 1 GiB)`. This keeps the peak inside C6's
8-design budget.

A column-count rule (for example `n_train / 10`, or events per variable in the smaller arm) is
not part of the fix: it is not needed for the out-of-memory blocker, and it would change the
selection at moderate sizes where memory is fine with no evidence that pairwise loses there.

A skipped member is listed in `PropensitySelection` with its reason ("skipped: 63,190
interaction columns for 90,000 training rows"), and the report's selection table prints it, so
the user sees that the candidate set shrank. A user-passed `library` or `propensity=` is not
bounded (the user chose it); `planned_refits` warns only for recognized `PolynomialFeatures`
and `SplineTransformer` steps whose expansion passes the memory rule, since it cannot know the
expansion of an arbitrary pipeline.

Why A is best on the merits: the generated propensity only sets how realistic the reassignment
law is. The truth is known by construction, so the test's false-fail calibration does not depend
on which candidate wins. Every fit large enough to trip the bound is far outside the registry
scope (`covariates_per_row_max` about 0.006, n 1,000 to 4,000), so it gets no verdict and only its
L0 readings and the realism of its law change. Above the bound the pairwise member would likely
not win the log-loss selection anyway (63k weakly regularized coefficients on 90k rows), gradient
boosting already models non-linearity and interactions, and the fit's own learner stays a
candidate. The blind note and `yours_tied` may shift when the candidate set shrinks; the report
names the skip, so that is visible. No estimand, band or verdict rule changes.

Registered scope check: the arms are k = 6 at n = 1,000 and 4,000, and the scope's widest corner
is `covariates_per_row_max x n_min` covariates at `n_min` rows. At every point of the scope each
expansion is a few MB, far under 1 GiB, so every registered fit keeps all members and no rerun is
needed. The pin reads the corner from `VERDICT_EVIDENCE` rather than hardcoding it, and asserts
that the mechanism width the library expands (`mechanism_covariates`) is no larger than the
covariate width the scope counts (`data.covariates`, `_interpretation.py:394`).

## Option B: refuse `reassignment` above the bound

Refuse before any fit with the cost named. Simpler, but it refuses a test that runs well on the
remaining candidates, and a refusal is a worse answer than a smaller library that the report
names. Not recommended.

## Option C: a sparse or screened pairwise member

Interactions among the top-m main-effect columns, or a sparse interaction design. More code and a
new candidate whose behaviour the registered study never saw; it changes the library at every
size unless bounded as in A. Not recommended for the release.

## Witnesses

- Unit (new, `tests/unit/test_reassignment.py`): `_skipped_members` on the R0 shape (n = 100k,
  k = 355) skips pairwise and keeps spline, main, hgb and yours; the selection table of a small
  fit with the bound forced low (a module constant monkeypatched) names the skip and its reason.
- Unit: the registry scope corner read from `VERDICT_EVIDENCE` keeps every member (pins the
  no-rerun claim; fails if the bound moves into the scope).
- Mutation control: with the helper returning no skips, the R0-shape predicate test fails, and the
  forced-low small fit selects over the full candidate set (the test fails); it tests the
  predicate rather than fitting a large interaction design.
- Memory witnesses: harness cells `X173-R0-reassign` (n = 100k, p = 100) must complete under 3 GB
  peak, and `X173-R1-reassign` (1M x 100, design 2.84 GB) reports its measured peak against the
  3 GB R1 and 8 GB 1M-row thresholds (the main member's fold copy alone is about 2.6 GB, so a
  breach there is a separate finding, not assumed away); records in
  `external-review/library-audit-2026-12-06/evidence/X143/audit-evidence-X173.md`.
- `planned_refits`: the "70 model fits" text in UG `methods-learners.md` l. 649 and the TR
  (`validation-methods.md` l. 4069) state the bound; the planned count drops by 10 per skipped
  member, and a test checks that `planned_refits` equals the counted fits with a skip forced.

## Docs

TR `validation-methods.md` "The reassignment plasmode" (l. 4061ff): the library paragraph names
the bound and the skipped-member line. UG `methods-learners.md` l. 649: the fit count says "up
to 70". Docs-impact run before the PR.

## Studies

None (no registered arm changes). The Opus-medium implementation review confirms the scope
check above.

## Remediation note (implementation, 2026-12-09)

The plan's witness said the R0 shape (n = 100,000, k = 355, ten folds) skips pairwise and keeps
the splines. By the plan's own rule both are skipped: the budget is max(4 x 100,000 x 355 x 8,
1 GiB) = 1.136 GB, pairwise needs about 68 GB and the splines about 3.58 GB (90,000 rows x 2,485
columns x 8 bytes x 2). The splines would also breach the harness's 3 GB R0 limit. The
implemented witness is: skip pairwise and spline, keep main, hgb and yours. For the splines the
1 GiB term always decides (100.8 n k bytes against 32 n k for four designs), so they drop once
n k passes about 10.65 million; the TR states that cap. Every registered verdict scope (n <= 4,000,
at most six covariates) keeps the whole library, so no registered result moves. Boundary witnesses
on both sides of each threshold pin the peak factors (tmle PR #1121).
