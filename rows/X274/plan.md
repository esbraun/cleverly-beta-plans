# X274 Limit fold-targeted CV-TMLE support to the measured difference

Rev 4, 2026-12-23

## 0. Sources read

Code anchors are at `e47f8b36dd80` (X239, cleverly-tmle PR #1273) unless another commit is given, because this row builds on
that branch. Main was read at `ba22c730a5d6`.

| source | what it gives |
| --- | --- |
| [scope](scope.md), EFA-091 and `external-review/external-follow-up-audit/D-arm-results.md` (D-028) | the finding |
| `src/cleverly/_support_rows.py:456-464` | row T04 grants the whole P1 family (arm means and differences) |
| `tests/studies/fold_targeted_cvtmle.py` (`SUPPORTED = ("ate",)`, `N_FOLDS = 2`), `fold_targeted_cvtmle_properties.py`, `tests/canonical/zepid_cvtmle/` | the study scores the ATE only, in its primary and in every property cell, at two folds |
| `src/cleverly/_support.py:3286` `arm_targets`, `:5303` `_is_measured`, `:5319` `_qualify_point`; `_support_rows.py:142` `_arm_measured` | X239's rule: a point row declares its measured arm functionals and any other estimate reads experimental |
| `src/cleverly/estimators/tmle.py:5110`, `:5145-5182` `_with_leverage` | the arm leverage correction and the sparse-arm status reach `result.estimates` only, after the last stamp of its copies |
| `src/cleverly/estimators/_method_summary.py:1000` `cv_summary`; `CVTargeting.to_frame` | the two printed surfaces of the fold-level reports |
| `src/cleverly/estimators/base.py` `CVTargeting` and `CVTargeting.stamped`; `estimators/tmle.py` `score_verdict_support` | the one stamp of the two fold-level reports, applied again by the score restamp |

No new literature claim is made, so no paper is cited.

### Confirmation

[probe/requests.py](probe/requests.py), [probe/reports.py](probe/reports.py) and [probe/sparse.py](probe/sparse.py) fit the audit's law (seed 78021, two folds, fold
targeting, fold evaluation, logistic learners), and the last one a law with 20 treated rows of 1,000. Run them from their folder with the library root as the argument.

1. **Arm means.** On main `ey[0]`, `ey[1]`, `ey0` and `ey1` read `supported` by T04, alone or with the ATE, with other labels,
   with the reference reversed and beside a simultaneous request. `rr` alone or beside `ate` raises the X61 refusal. A
   `ratio()` or `contrast()` after the fit already reads experimental.
2. **The other fold-level report.** `result.cv_targeting.pooled` also reads `supported` by T04. It is a different estimator. At
   n = 999 its ATE is 0.0180001 and the result's is 0.0180504. A fit that reports that same point as its result
   (`cv_evaluation=False`) reads experimental with no row. The report of a pooled-targeting fit borrows T03's label in
   the same way (0.0113774 against 0.0113278). The audit did not list this. It is the same defect (evidence for one
   estimate given to another), on this row's fits, so it is fixed here.
3. **Copies of a result the fit itself withdraws.** With 20 treated rows of 1,000 the sparse-arm rule makes the ATE experimental, but
   its copies keep `supported`: `repeats[r].estimates` on T01, T02, T03 and T05, and `cv_targeting.fold_evaluated` on T03 and T04.
   Review 1 (seed 3, T04) read [-0.017, 0.397] from the result and [0.006, 0.374], supported, from the copy.

## 1. Scope

**Ships**

- A. T04 declares one measured target, the difference between the two arms. The ATE keeps its label. Both arm means
  read experimental, whether or not an interval is shown.
- B1. In `cv_targeting`, the report that is not the result's construction reads experimental on every fit that has the
  object. The report that matches the result has the result's point, without its leverage factor, and takes B2.
- B2. Where the result's estimate is experimental, each draw in `repeats` and the matching report are too. A copy that read supported
  takes the result's reason. This holds on every point fit, because one step applies the correction for all of them.
- B3. `cv_targeting.summary()` and `cv_targeting.to_frame()` show the label of both reports.
- C. T04 gains a limit that states the measured conditions: one binary-outcome law with complete data for the zEpid
  comparison, bounded-outcome laws for the property cells, and two equal folds. It says that the label does not check the fold count,
  and that more folds leave fewer rows for each fold's update.

**Uncorrected copies of a supported result keep `supported`.** B2 repairs a label that contradicts the result, and near the studies'
arm counts the missing factor is negligible. Review 2 measured the result's standard error over the copy's on T04: 1.005 at 200 treated
rows, 1.02 at 60 and 1.04 at 30. At 1.038 a nominal 95% interval that is right with the factor covers 94.1% without it. The docs state
the difference (section 7).

**Unchanged.** Every estimate, standard error, interval, status and warning. The RR and OR refusal (X61). The T03 rows, whose own
study scores both arm means (`tests/studies/fold_evaluated_cvtmle.py:36`). T03.binary's second citation is EFA-049, owned by X232.

**Not gated.** The number of folds. The key of no row reads it, and the limit in C states it. Under fold targeting the count sets both the
nuisance training share and the rows of each update, but not the estimand or the variance formula, so it is a stated condition like
the sample size, as on `T38.split_mean`. Review 1's small probe at n = 500 found ATE coverage 0.940 at 2 folds and 0.944 at 20. It
supports no claim.

**Not added.** A study of the two arm means. This row corrects what the label claims. Supporting the means would be a new
claim with its own study.

Reasons shown:

- A, X239's sentence: `Row T04 measured only the difference between arms "1" and "0", not this estimate.` with the user's labels.
- B1: `This is the pooled report of a fit whose result is the fold-evaluated one. The studies behind the result's label did not
  score this report.` and the mirror image when the result is pooled.
- A custom contrast on a declaring row: `CUSTOM_CONTRAST_REASON` (`_support.py:5343`) always advises a ratio. Three declaring point rows
  measured none (T04, `T53.stacked.binary`, `T53.stacked.bounded`), and T04 refuses one. The advice becomes `No study scores a custom contrast. Request the average treatment
  effect by name to read its own evidence.`, with `the average treatment effect or a ratio` only where the row declares a ratio.

## 2. Theory

The arm means are $\psi_a = E\{E(Y \mid A=a, W)\}$ and the ATE is $\psi_1 - \psi_0$. With $D_a$ the curve of arm $a$, the
ATE's curve is $D_1 - D_0$, so its variance is $\sigma_1^2 + \sigma_0^2 - 2\sigma_{10}$. A bias or a variance error common to the
arms cancels in the difference and stays in each mean. The ATE's calibration therefore bounds neither mean's. Reversing the
arms negates the estimate and its curve and mirrors the interval, so the reversed difference is the same evidence.

The two reports differ in fold weights: the fold-evaluated one is $V^{-1}\sum_v \hat\psi_v$ with the fold second moment as its
variance, and the pooled one averages the stitched predictions over rows with the ordinary variance. The points agree for the ATE
only at equal fold mass, and the standard errors differ even there. Under pooled targeting `cv_evaluation=True` also minimises a
fold-reweighted loss, so at unequal mass its pooled report differs from the stacked fit too (0.0113774 against 0.0112786 at n = 999).
Under fold targeting the update is the same with either setting, and the pooled report equals the `cv_evaluation=False` point.

Nothing is estimated differently, so there is no new remainder. The linear-remainder check does not apply.

## 3. Code

1. `_support_rows.py:456-464`: add `targets=_arm_measured(differences=((1, 0),))` and the limit to T04. X239's
   `support_for`, `arm_targets` and `qualify_derived` do the rest, for headline, repeats, retargets, refits and derived estimates.
2. `estimators/base.py`, `CVTargeting.stamped`: after `stamp_inference`, pass each report through a private helper
   `_other_report(estimates, report, headline)`. It returns the estimates unchanged when `report == headline`. Otherwise a
   `supported` record becomes experimental with the reason of section 1, its `kept_conditions`, its row and limits, no
   evidence, and the prior record in `row_record` only if a caller needs it (none does today, so leave it `None`). An
   experimental record keeps its own reason. The headline is a new field
   `CVTargeting.headline: Literal["fold_evaluated", "pooled"]`, set from `self.cv_evaluation` at the one construction site
   (`estimators/tmle.py`, `_retarget_detailed`). It holds on a fit with no row, after a failed score check and over repeats, where no
   label tells the two apart. `_combine_repeats`' caller builds from the first draw with `replace`, so the field carries over.
3. `estimators/tmle.py`, end of `_with_leverage`: a private `_carry_support(result)` gives each `supported` copy in `repeats` and in the
   two reports of `extra["cv_tmle"]` the whole support record of the result's estimate of the same name, when that one is
   experimental. It changes `support` only. The copy's `inference` stays, because `CVTargeting.inference` refuses mixed statuses and
   the copy's interval is what it was. A copy that is experimental already keeps its own reason. The step runs before the band and the bootstrap.
   `ratio()` and `contrast()` on a repeated fit combine the per-draw records, so they read the same reasons, once each.
4. `_method_summary.py:1000` `cv_summary`: one note that names the report that is not the result, by `report.headline`, and gives its
   label: `The result reports the fold-averaged estimate. Its evidence label does not cover the whole-sample estimate, which is
   experimental in this report.` The two names swap when the result is pooled. It prints on every fit. It never says that no study scored
   the other report, because with fold targeting and a pooled result the other report is the estimate that T04's study scored. The label notes come from the headline's report. `CVTargeting.to_frame`: columns
   `fold_evaluated_support` and `pooled_support`.
5. `_support.py:5388` and `:5417`: both callers hold the row, so one helper builds the advice from `row.targets`.
6. Update the docstrings of `CVTargeting` and `stamped`, which should say that the label belongs to the result's construction.

`stamped` is the only stamp of these reports. `score_verdict_support` calls it again with the updated classification, so B1
survives a restamp, and it runs before `_with_leverage`, so nothing overwrites B2. The median over repeats keeps the per-draw records.

## 4. Tests

The number that moves is a label, so every test pins a label with its reason, and checks a positive beside each negative.

| test | what it pins | what makes it fail |
| --- | --- | --- |
| `test_measured_target_inventory.py`: `"T04"` in `POINT_SCORED`, from `primary/binary/ate` and `interval_calibration/correctly_specified` | the declaration equals what the committed artifacts scored | a declared mean, or a removed difference |
| new `test_fold_targeted_support.py`, public `CausalStudy` route and `TMLE.fit` | `ate` supported, both means experimental with the exact reason, for `ey` alone, `ey0`, `ey1`, `ate` with `ey`, text labels, and reversed reference | removing `targets`, declaring a level |
| same file, surfaces | object, `summary()`, `to_frame()`, `save` and `load`, `ratio()` and `contrast()` agree, and the contrast's advice does not hold the word ratio on T04 and does on a composite row that measured one | a surface that skips the name, or a static advice |
| same file, repeats | a `repeats=3` fit with a patched row that covers it and declares the difference: the ATE is supported and the means are not, in the result and each draw. No shipped row covers a repeated T03 or T04 fit | `targets=None` on the patched row |
| same file, refusal | `rr` and `or`, alone and with `ate`, raise `CapabilityError` naming X61 | a silent ratio |
| same file, control | on the same data the T03 fit keeps both means and the ATE supported by its own study | a rule that hits every fold-evaluated row |
| same file, reports | n = 999: on T04 the pooled ATE differs from the result, reads experimental, and equals the `cv_evaluation=False` point. On T03 the three points differ and the pooled one reads experimental. The matching report keeps the ATE's label. `T38.split_mean`, the one shipped fold-evaluated row with repeats, first reads supported and its pooled report does not | returning the estimates unchanged from the helper, or swapping the two names |
| same file, restamp | `detail.stamped(...)` called again with the fit's passing classification leaves the pooled report experimental. After a failed score check the reason is the score's and the summary note still names the pooled report | applying B1 outside `stamped`, or reading the note from the labels |
| same file, mirror | a patched `fold_targeted` row and `cv_evaluation=False`: the pooled report keeps the ATE's label and the fold-evaluated one reads experimental with the mirror reason. No shipped row has this key | a fixed headline |
| same file, sparse arm | 20 treated of 1,000: the result's ATE is experimental, and so are each draw and the matching report, with the same reason, on T01, T02, T03, T04 (seed 1, which passes its score check) and a T05 fit with 3 repeats. On T03 the control arm's mean stays supported in the result, each draw and the matching report. The pooled report of T03 is pinned apart: all three estimates experimental with B1's reason. A `ratio()` on the repeated fit states each sentence once. With 400 treated the draws and the matching report read supported | removing the carry, dropping its condition on the copy, dropping both conditions, or giving every name the ATE's record |
| same file, printed | `cv_targeting.summary()` notes the pooled report and `to_frame()` has both columns. Two `repeats=3` fold-targeted fits, with `cv_evaluation` true and false, name different reports although every label agrees. Both texts are pinned, and neither holds "no study" | reading the note from the labels or from a fixed name, dropping a column |
| same file, numbers | psi, variance, interval and curve equal those of a fit whose row has `targets=None` and whose helper is the identity, bit for bit, copies included | any numeric change |

Deliberate mutations, run once in the implementation review and kept as patched tests where cheap: `targets=None`; a level
added; the B1 helper disabled; the headline inverted; and the carry mutations of the table.

**Shared test edits.** `test_point_measured_targets.py::TestOtherReports::test_the_reports_of_a_cross_validated_fit` (added by X239)
expects the pooled report to read supported. It must expect `set()` for `pooled` and keep its assertions on the result and the
fold-evaluated report. `POINT_SCORED` gains T04, which `test_every_curve_row_declares_its_targets_and_the_others_are_pinned`
requires. The summary fixture at `tests/unit/summary_fixtures/point_methods.py:220-231` gains the note, and
`test_a_contrast_that_rebuilds_the_measured_difference_is_experimental` counts the advice by its new text. The new test module joins its tier in `tests/tiers.py` if it imports study code.

A prototype of T04's targets, B1 and B2 passes the inventory, the fold-targeted study, `test_cv_targeting*.py`, `test_support_rows.py`,
`test_repeated_crossfit.py`, `test_repeated_band_support.py`, `test_adaptive_iptw_repeats.py`, and the five arm-leverage and sparse-arm modules. In `test_point_measured_targets.py`
only the test above fails. B2 was added after `test_support_rows.py`, the inventory and the study module ran. The `headline` field, B3 and the advice text are not prototyped.

## 5. Studies

None run and none rerun: zero CPU-hours. The change moves labels and no number that a study reads, so every committed verdict
stands, and no **Recorded before** row is needed. `few_cluster_fold_variance.py:542` reads the variance of the pooled report and
not its label.

## 6. Plots and assessment

No new result class, method, engine, option, target family, estimand, support-key value or `KINDS` entry. Plots, refutation,
validation and sensitivity operations read the same numbers. The label shows in `result.summary()` and `to_frame()`, and after B3 in
`cv_targeting`. The forest plot of `result.plot()` marks no label on any fit, which this row does not change.

## 7. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/method-evidence/fold-targeted-point-treatment-cv-tmle.md`, Limitations | the row supports the ATE only, arm means read experimental, and two folds were measured |
| `docs/technical-reference/cv-tmle.md`, evidence table and the `cv_targeting` paragraph | the same, which fold-level report carries the label, and that the matching report and the draws lack the arm factor, so their intervals can be narrower than the result's |
| `docs/technical-reference/point-treatment-tmle.md:320`, "Which composite estimates a study scored" | T04 joins the table, the heading becomes "Which estimates a study scored" with its links, and the sentence that limits the table to in-sample fits is corrected |
| `docs/technical-reference/inference.md:871` | the two new columns of `cv_targeting.to_frame()` |
| `docs/user-guide/methods-learners.md:1182-1192`, where the two settings are introduced | one sentence: together they have evidence for the difference only |
| `docs/user-guide/reading-output.md:341` | one sentence: a cross-fitted fit with `targeting_scheme="fold"` and `cv_evaluation=True` has evidence for the difference only |

Then `python -m tests.docs_impact --worktree --body-file <draft body>` and `nox -s docs`. X274 has no entry in `docs/roadmap.md`.

## 8. Order and dependencies

1. X239 (#1273) must merge first: it adds the declaration this row uses. Until then the branch starts from its head. If #1273
   changes in review, keep its interface and re-read the anchors.
2. X219 (#1265), X238 (#1269), X240 (#1275) and X221 (#1274) edit the same two support files in other places. X273 (`audit/x273`) adds a separate
   restriction for C10 and also changes how raw reports are labelled. Its rule covers C10 only, and B1 covers `CVTargeting`, which
   C-TMLE does not build under fold evaluation (it refuses `cv_evaluation=True`). B2 only ever lowers a label, so it composes with X273's. The two rows
   differ on purpose for an uncorrected copy of a supported result: X273 makes it experimental on C10, whose finalizer licenses only a
   completed interval, and this row keeps `supported` elsewhere (section 1). Merge in whichever order they land.
3. Commits: A and C with tests, B1 and B3 with tests, B2 with tests, docs. Then the implementation review, the docs review and the PR.

## 9. Open questions

None. B1 applies to every fold-evaluated row and B2 to every point fit, because one function stamps the reports and one applies the
correction. A T04-only branch would leave the same false labels elsewhere (review 1, answer to section 9).
