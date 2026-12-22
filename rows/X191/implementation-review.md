# Batch F implementation review: X191, X195, X262, X263, X265, X283, X291, X304

**Verdict: merge after fixes.** Both major findings have local fixes; neither needs another review.

Counts: 0 blocker, 2 major, 5 minor, 1 nit.

Read: `git diff 4b1b2f40...d69d29c4` in cleverly-tmle, against `plan.md` rev 3 and each row's
`scope.md`. Paths are under `src/cleverly/` unless they name another folder.

## Verified, no finding

- **X262.** `properties.csv` gives 10 (PJ1) and 12 (LJ1) rejections of 200, and 50 and 49
  detections of 50. The page, the generated table and the new test agree.
- **X263.** `QuadraticLogistic` in `tests/studies/refuter_calibration_band.py` is a logistic
  regression on terms of degree one and two and the policy's break indicators, as the page says.
  Another classifier resolves as licensed; four refits do not.
- **X191.** The guard, its threshold and the withheld z are unchanged. The three readings, the panel
  wording and the ratio scale match the plan. The detail and `withheld` share one text.
- **X195.** Ran the row and every offered pair on: three static regimens, a dynamic regimen beside two
  static ones, one regimen, repeated cross-fitted `tmle` and `sdr` fits, one cause and two causes,
  default horizons, restricted-mean fits and a regimen labelled `a vs b`. No offered pair failed. On
  the repeated and restricted-mean fits every same-cell pair ran, in both orders. `DEFERRED` prints
  `requires_arguments=("estimand",)`; `UNAVAILABLE` prints none. Continuous-time fits are covered by
  the tests read and run.
- **X265.** Each mechanism sentence was compared with `PointBands.draw`, `_draw_vector`,
  `PanelBands.placebo` and `MarkovKernel.draw`. Shuffle, random draw, vector, atoms, one-sided bands,
  panels, mixed panels and clustered panels are described truly. The exception is m2.
- **X283.** Both settings and the unknown record print as planned. The recorded value is
  `"baseline_and_visits"`, where the plan has `"every_node"`; nothing depends on the name.
- **X291.** Tried: a check that raises, an error filter (the exception holds the report and pickles
  with it), a call after that error, a cached second call (silent), an outer collector, a nested
  `refute()`, two workers, `record=False`, and pickling a `LearnerAssessment`. The audit's fit shows
  1 warning for 20 drift refits and 1 for 6 swap refits. The exception is M1.
- **X304.** At 1.5, 1.4999999, 1.5(1 + 5e-10), 1.5(1 + 5e-9) and 1.5000001 the table, note, repr, plot
  and scope reason agree with the licence. The exception is m3.
- **Mutation controls.** Five monkeypatched mutations each made tests fail: the away threshold (4),
  the pair refusal (3), the studied limit in `gamma_texts` (1), the issue key (4), `nearest_nodes` (1).
- **Gates.** 315 and 2,424 targeted tests pass. The second group holds the plot matrix, prose, tier,
  docs-map, provenance, documentation-API and continuous-survival refuter modules.
  `test_sweep_coverage.py` was not run: the diff adds no estimator, target, option or exemption.
  Ruff is clean. `docs_impact` passes. The survival-exact-times and plotting waivers were checked
  against the page or the code; no waiver was found false.

## Findings

### M1. Major (X291). A real convergence warning is still shown once per refit

`validation/_learner_assessment.py:3291-3300` (`_NAMING_OR_NUMBER`), with the message at
`survival/engine.py:2353-2357`.

The walk's warning prints scores as `1.53x`. The final `(?!\w)` rejects a number followed by `x`, so the
regex backtracks to `1` and leaves `#.53x`. Each refit then has its own issue.

Input: `ContinuousSurvivalTMLE([1, 2], n_folds=2, max_iter=2)` with Cox hazards at n = 400, then
`diagnostics.learners(checks=("drift",))`. The base commit shows 65 warnings and this branch shows 57.
Of the 60 stored records, 53 are this one `ConvergenceWarning`, and they count as 53 issues. The row
asks for one per issue, and the PR body and `methods-learners.md` say so.

Smallest fix: end the last alternative with `(?:x\b|(?!\w|\.\d))` in place of `(?!\w)`. That masks
`1.53x`, `12x` and `1e-05x`, and stops the backtrack into a decimal. Masking the `x` numbers leaves one
convergence issue on the fit above. Add this message to
`test_a_number_that_names_something_keeps_two_issues_apart`. A search of the format strings found no
other number printed against a letter.

### M2. Major (X191). The guide says that a covariate-determined control has an estimate of 0

`docs/user-guide/refutation.md:288-289`, edited here: a control that the covariates fully determine
"has an estimate of 0 whatever the bias". The *true contrast* is 0. The estimate is 0 only when the
fit reproduces the control.

Input: n = 2,000, control `W**2`, a linear outcome model, and a treatment model that omits the
square on which treatment depends. The control test reports an estimate of +1.29 with z = +4.83. A
reader of this sentence would take that as residual bias from something other than a
covariate-determined control.

Siblings with the same missing condition:

- `validation/refute.py`, `_degenerate_control_reason`: "A control that the adjustment set determines
  gives this result whatever the confounding".
- `docs/technical-reference/validation-methods.md:5232-5234`: "the estimate and its standard error are
  both rounding error" (text from before this change).
- The first row of the new table there, line 5249: "as for any control that the adjustment set
  determines".

Smallest fix: state the condition in all four. For example, "has a true effect of 0 whatever the bias,
and an estimate of 0 when the model fits it exactly", and "A control that the adjustment set
determines, fitted exactly, gives this result".

### m1. Minor (X291). Lists of identifiers split or merge issues

Same regex. A list changes the masked text with its length: `bin(s) 3, 7` and `bin(s) 3`
(`learners/pooled_hazard.py:456`), `fold(s) 1, 2` and `fold(s) 3` (`estimators/atmle.py:4708`), and
the arms named by the Cox jump warning, where the M1 fit shows 4 warnings for 7 records. The other way,
`stage` is not a naming noun, so `member 'm' at stage 1` and `at stage 2` (`riesz/targeting.py:86`)
would merge if a check refits such a fit. The records stay complete in both cases.

Fix: collapse a run `#, #` to one `#`, and add `stage` to the nouns.

### m2. Minor (X265). The one-dose sentence is not true of a zero-width row, and the atom clause has no test

`validation/_band_placebo.py:560-565`. "Each placebo dose takes its position in the band from a
shuffle", but `prepare` leaves a row with a zero-width band out of the pool, and the row keeps its
recorded dose. The clause "A dose at a declared atom moves as that value" can vanish with no test
failing.

Fix: when some recorded row lies outside the pool, add "A row whose band has zero width keeps its
dose". Test both clauses on `mechanism()` directly.

### m3. Minor (X304). The combined report prints two texts for one gamma

`assessment.py:6065` still prints the raw float. At gamma 1.5(1 + 5e-10) the item reads
"bounds at gamma=1.5 ... breakdown gamma 1.50000000075", and at 1.4999999 it reads "gamma=1.5 ...
breakdown gamma 1.4999999". The new paragraph in `validation-methods.md` says that the combined report
prints each value at six digits.

Fix: `gamma_texts(report)[report.breakdown]`, or `None` as today.

### m4. Minor (X291). The PR body omits two visible changes

`utils/parallel.py` carries the mute to workers, so `refute()` with `n_jobs=2` stops printing its
refits' warnings from the workers. The history test's time warning is no longer recorded
(`record=False`). Both are in the plan and neither is in the PR body.

Fix: one sentence for each under X291.

### m5. Minor (docs). The plan lists the learner checks and noise test in the technical reference

The plan's Docs section names both for `validation-methods.md`. The diff holds neither. The noise rows
there (4934, 5323) are already true. No line says that a check keeps `refit_warnings`.

Fix: add one sentence on `refit_warnings` under "Longitudinal learner checks" (line 4482) or where
`diagnostics.learners()` is described, or drop the item from the plan.

### n1. Nit (X191)

`docs/user-guide/refutation.md:289-291` says that the report tells whether the estimate is at no effect
or away from it. Between the two thresholds it says neither. "Says when" would cover it.

## Remediation (cleverly-tmle `623d122d`)

| finding | answer |
| --- | --- |
| M1 | Fixed. The mask takes a number printed against an `x` and cannot stop inside a decimal. The message shape is in the parametrized test. |
| M2 | Fixed in all four places: the estimate is 0 when the model fits the control exactly. |
| m1 | Fixed. A list of masked numbers counts as one, and `stage` names. The Cox jump warning still splits by the arms it names, as two arms are two issues by design. |
| m2 | Fixed. The sentence names zero-width rows, and both clauses are tested. |
| m3 | Fixed. The combined report uses the grid's text for the breakdown, tested at the last gamma. |
| m4 | Fixed in `pr-body.md`. |
| m5 | Fixed. One sentence under "Longitudinal learner checks". |
| n1 | Fixed ("says when"). |
