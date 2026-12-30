# X380 independent review of the finished change

Reviewed: cleverly-tmle PR 1371 at `e9ba3475` against `fcae02df`, then with main (`2e70534f`, X366) merged in.
**0 blockers, 0 majors, 3 minors.** The minors are fixed in `d707a733`. That commit changes documentation and the
recorded-before ledger only, no code.

## Findings

| No. | Severity | Finding | State |
| --- | --- | --- | --- |
| 1 | minor | The new text split the "Recorded before" note of `few-cluster-point-estimands.md` in two, so its first paragraph lost the link to the ledger. `test_recorded_before.py` failed in the static tier on CI | fixed |
| 2 | minor | The new item in the phase list of `blip-projections.md` had no closing semicolon | fixed |
| 3 | minor | The two extended ledger rows attached X380 to X337's clause ("including coefficient standard errors under X380"), which reads as if X337 moved them | fixed, each change has its own clause |

## Checks

- **The rule.** `_guard_fraction` and `_guard_curve` follow section 2 of the [plan](plan.md): the corrected curve after
  centring and replicate match, both reported covariances, the working variances of the unit totals with the form
  weights, one weight per call, and the original record at weight one.
- **Against another implementation.** The review's own guard, written for the plan review, and the build agree on 180
  saved draws of four designs (120 with an active guard, 60 without): same shown intervals and labels, largest relative
  difference 4.4e-16.
- **The two edited test files.** The oracles that now call `_linear_correct` multiply matrices, so they hold for the
  linear stage only. This is T1 of the plan. No tolerance moved. The final curve has its own tests in
  `test_projection_guard.py`.
- **Mutations.** Five made for this review, each caught: working variances without the form weights, a stale
  `design.variance`, the first-order curve without its √K, its covariance without centring, and its covariance over rows
  in place of clusters. An unchanged copy passes.
- **Memory.** `guard_workspace` lies at or above the traced peak in seven settings (n from 500 to 200,000, p from 4 to
  100, rows and clusters), by a factor of 1.0 to 2.0. The golden point predictions are unchanged. Four blip previews (n
  from 600 to 20,000) equal those of main, so no such fit is newly refused. The blip count is outside the plan's cited
  file, but `BlipProjection` has its own preflight, so the change is needed.
- **Tests run here.** 304 tests of the guard, the correction and the two memory guards, the blip studies' part of
  `test_method_evidence.py`, and the static tier (12,213) pass. The rest of the evidence tests, the full suite and the
  documentation build are left to CI.

## Owed elsewhere

[X310](../X310/scope.md) has not merged. Its `BlipProjection` cells will predate this change, so its library PR owes a
row in `recorded-before.md` and a note on its evidence page.
