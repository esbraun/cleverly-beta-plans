# Batch F implementation review 2: the fixes in `623d122d`

**Verdict: merge after fixes.** Every fix is a local wording or test change; none needs another review.

Counts: 0 blocker, 1 major, 2 minor, 1 nit.

Read: `git diff d69d29c4..623d122d` in cleverly-tmle and the code it touches. Paths are from the
repository root.

## Verified, no finding

- **M1, the real case.** `ContinuousSurvivalTMLE([1, 2], n_folds=2, max_iter=2)` with main-terms Cox
  hazards on a simulated two-cause law at n = 400, then `diagnostics.learners(checks=("drift",))`:
  1 `ConvergenceWarning` is shown, for 49 stored records in 49 messages. With the old regex the same
  62 records count as 58 issues; now they count as 10 (1 convergence, 9 Cox jump). The jump warnings
  are m1.
- **M1, merging.** Read the package's interpolated warning messages against the new regex and the
  list collapse. The collapse only joins lists that differ in length, and lists of equal length
  already counted as one. No two different issues were found that merge because of this commit.
- **m1 of review 1.** `bin(s) 3, 7` and `bin(s) 3` are one issue; `stage 1` and `stage 2` are two.
- **m2 of review 1.** The zero-width sentence is true. Tried a missing treatment on a zero-width row
  (the row stays missing) and on another row (the zero-width row keeps its dose). A vector fit
  refuses a zero-width band. One-sided bands do not print the sentence.
- **m3 of review 1.** `texts[report.breakdown]` cannot raise `KeyError`: `breakdown` is `None` or a
  `row.gamma` of `report.rows`, and `gamma_texts` keys every one of those. `None` is handled first.
- **m5, n1 of review 1.** Both sentences are present and true.
- **Mutations**, in a copy. Each made its new test fail: the `x` alternative, the list collapse,
  `stage`, the atom clause, the zero-width clause (dropped, and always printed), the raw breakdown.
  The exception is n1.
- **Gates.** 7,872 targeted tests pass (prose, links, docs map, refit warnings, degenerate controls,
  band placebo, marginal sensitivity, jump bound). Ruff is clean. `docs_impact` passes with the PR
  body. The fast suite was not run.
- **PR body.** The docs list and the shared-test list match the diff. Both sentences added for m4 of
  review 1 match the code. The identical-values comparison with the base was not repeated. The
  "Checks" section is empty and needs its results before the pull request opens.

## Findings

### M1. Major (X191). The user guide's zero-effect sentence is false for a time-varying covariate

`docs/user-guide/refutation.md:288-290`: a control that "the covariates you adjust for fully
determine has a true effect of 0 whatever the bias". On a fit over time, those covariates include
ones measured after the first treatment, and treatment can move them.

Input: `test_a_panel_names_the_baseline_covariates_only` in
`tests/unit/test_negative_control_degenerate.py`, with control `L2 = W + 2 * A1`. The effect is 2 and
the test asserts 2. With noise added to `L2`, the estimate is +1.95 with z = +8.03 and no withheld
text, so nothing in the report corrects the guide. A reader would take the +1.95 as bias.

The other three places are right on this point: the printed reason and the table name the baseline
covariates, and the technical reference defines the adjustment set of a longitudinal fit as its
baseline.

Smallest fix: "A control that is fully determined by the covariates you adjust for, all measured
before the first treatment, has a true effect of 0 ...".

### m1. Minor (X291). A singular and a plural still split one issue

`src/cleverly/survival/engine.py:221-224` prints `1 (unit, arm) pair` and `9 (unit, arm) pairs`, and
`_issue` (`src/cleverly/validation/_learner_assessment.py:3305`) masks only the number.

Input: the M1 fit above. Two warnings are shown whose texts, "pair: 1 at arm '0' (cause '1')" and
"pairs: 9 at arm '0' (cause '1')", differ only in the count and its plural. This is not the split by
named arms that the remediation table accepts. The records stay complete.

Smallest fix: print `(unit, arm) pair(s)` in that message, and update the pin at
`tests/unit/test_continuous_survival_jump_bound.py:181`.

### m2. Minor (X191). "Both rounding error" is false when the control fit has outcome bounds

`docs/technical-reference/validation-methods.md:5236-5239`: when the control fit reproduces the
control exactly, "the estimate and its standard error are both rounding error". The paragraph after
it says that the withheld `z` "covers a nonlinear function that a flexible learner fits exactly".
Both hold only without outcome bounds. The bounded fluctuation leaves a small residual, as the
comment in `test_the_same_control_cross_fitted_keeps_its_z` says. A cross-fitted continuous control
always has bounds.

Input: the law of `tests/unit/test_negative_control_degenerate.py`, control `W1**2`, a quadratic
linear learner that fits it exactly.

| fit | estimate over the control's SD | z |
| --- | --- | --- |
| point, cross-fitted | 4.5e-5 | 0.84, printed |
| point, in sample with `q_bounds` | 4.5e-5 | 0.84, printed |
| panel, 2 folds, control `W**2` | -6.3e-5 | -0.57, printed |
| panel, in sample, control `W**2` | 6.6e-16 | withheld |

The printed z is small, but this control cannot detect bias, and the page says that such a z is
withheld. No verdict is given (`passed` is `None`), and the user guide's "estimate of 0" is right to
4 decimals. The printed reason is reached only at rounding scale, so it is true.

Smallest fix: add "on a fit with no outcome bounds" to the rounding sentence, and one sentence: "With
outcome bounds, as on every cross-fitted continuous control, the fluctuation leaves a small residual,
so the test prints a `z` near 0 that says nothing about bias."

### n1. Nit (X191). No test holds the condition that M2 of review 1 added

Removing "when the model fits it exactly" from `_degenerate_control_reason`
(`src/cleverly/validation/refute.py:5454`) fails no test in
`tests/unit/test_negative_control_degenerate.py`. Its panel test matches only "the baseline
covariates determine gives this result".

Smallest fix: extend that match to "gives this result when the model fits it exactly".

## Remediation

| finding | answer |
| --- | --- |
| M1 | Fixed. The guide limits the sentence to covariates measured before the first treatment. |
| m1 | Fixed. The warning prints `pair(s)`, and its pin moved. |
| m2 | Fixed. The no-bounds condition is stated twice, with what a bounded fit prints. |
| n1 | Fixed. Both matches hold the condition. |
