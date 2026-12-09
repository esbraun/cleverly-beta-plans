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

Before cross-fitting, `select_propensity` (or `ReassignmentLaw.fit`, which knows `n` and `k`)
computes each default expanding member's column count and skips the member when either:

1. its column count exceeds `n_train / 10` (ten training rows per coefficient; above that the
   member is in the overfitting regime that the out-of-fold log loss would reject anyway), or
2. its dense expansion of one training fold exceeds `max(4 x design bytes, 1 GiB)` (keeps the
   peak inside C6's 8-design budget with the scaler copy and the solver's working set).

A skipped member is listed in `PropensitySelection` with its reason ("skipped: 63,190
interaction columns for 90,000 training rows"), and the report's selection table prints it, so
the user sees that the candidate set shrank. A user-passed `library` or `propensity=` is not
bounded (the user chose it), but `planned_refits` prints the expansion size of any member whose
dense expansion passes the memory rule, as an upper-bound warning.

Why A is best on the merits: the selection's purpose is the best-fitting feasible propensity.
Above the bound the pairwise member cannot win the log-loss selection (63k weakly regularized
coefficients on 90k rows), the spline member is replaced in role by gradient boosting, which
already models non-linearity and interactions, and the fit's own learner stays a candidate. No
estimand, band or verdict rule changes.

Registered scope check: the arms are k = 6 at n = 1,000 and 4,000. Pairwise has 21 columns
against `n_train / 10` = 90 at n = 1,000, spline 42; both bytes are far under 1 GiB. Every
registered arm keeps all four members, so the committed study's selections are unchanged and no
rerun is needed. The implementation review confirms this against the arms' shapes in
`tests/canonical/learner_assessment_reassignment/run`.

## Option B: refuse `reassignment` above the bound

Refuse before any fit with the cost named. Simpler, but it refuses a test that runs well on the
remaining candidates, and a refusal is a worse answer than a smaller library that the report
names. Not recommended.

## Option C: a sparse or screened pairwise member

Interactions among the top-m main-effect columns, or a sparse interaction design. More code and a
new candidate whose behaviour the registered study never saw; it changes the library at every
size unless bounded as in A. Not recommended for the release.

## Witnesses

- Unit (new, `tests/unit/test_reassignment.py`): a law on k = 60 at n = 2,000 skips pairwise
  (1,830 columns > 180) and keeps spline; the selection table names the skip and its reason.
- Unit: the registered arm shapes (k = 6, n = 1,000 and 4,000) keep all four members (pins the
  no-rerun claim; fails if the bound moves under the arms).
- Mutation control: with the bound disabled, the k = 60 case selects over five candidates (the
  test fails), so the skip is observable.
- Memory witness: the harness cell `X173-R0-reassign` (spec in `rows/X143/x173/specs/`) completes
  under 3 GB peak at n = 100k, p = 100; record added to `rows/X143/audit-evidence-X173.md`.
- `planned_refits`: the "70 model fits" text in UG `methods-learners.md` l. 649 and the TR
  (`validation-methods.md` l. 4069) state the bound; the planned count drops by 10 per skipped
  member, and `planned_refits` equals the fits made in the k = 60 case.

## Docs

TR `validation-methods.md` "The reassignment plasmode" (l. 4061ff): the library paragraph names
the bound and the skipped-member line. UG `methods-learners.md` l. 649: the fit count says "up
to 70". Docs-impact run before the PR.

## Studies

None (no registered arm changes). The Opus-medium implementation review confirms the scope
check above.
