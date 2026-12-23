# X274 Limit fold-targeted CV-TMLE support to the measured difference

Rev 1, 2026-12-23

## 0. Sources read

Code anchors are at `e47f8b36dd80` (X239, cleverly-tmle PR #1273) unless another commit is given, because this row builds on
that branch. Main was read at `ba22c730a5d6`.

| source | what it gives |
| --- | --- |
| [scope](scope.md), EFA-091 and `external-review/external-follow-up-audit/D-arm-results.md` (D-028) | the finding |
| `src/cleverly/_support_rows.py:456-464` | row T04 grants the whole P1 family (arm means and differences) |
| `tests/studies/fold_targeted_cvtmle.py` (`SUPPORTED = ("ate",)`, `N_FOLDS = 2`), `fold_targeted_cvtmle_properties.py`, `tests/canonical/zepid_cvtmle/` | the study scores the ATE only, in its primary and in every property cell, at two folds |
| `src/cleverly/_support.py:3286` `arm_targets`, `:5303` `_is_measured`, `:5319` `_qualify_point`; `_support_rows.py:142` `_arm_measured` | X239's rule: a point row declares its measured arm functionals and any other estimate reads experimental |
| `src/cleverly/estimators/base.py` `CVTargeting` and `CVTargeting.stamped`; `estimators/tmle.py` `score_verdict_support` | the one stamp of the two fold-level reports, applied again by the score restamp |

No new literature claim is made, so no paper is cited.

### Confirmation

[probe/requests.py](probe/requests.py) and [probe/reports.py](probe/reports.py) fit the audit's law (seed 78021, two folds, fold
targeting, fold evaluation, logistic learners). Run them from their folder with the library root as the argument.

1. **Arm means.** On main `ey[0]`, `ey[1]`, `ey0` and `ey1` read `supported` by T04, alone or with the ATE, with other labels,
   with the reference reversed and beside a simultaneous request. `rr` alone or beside `ate` raises the X61 refusal. A
   `ratio()` or `contrast()` after the fit already reads experimental.
2. **The other fold-level report.** `result.cv_targeting.pooled` also reads `supported` by T04. It is a different estimator. At
   n = 999 its ATE is 0.0180001 and the result's is 0.0180504. A fit that reports that same point as its result
   (`cv_evaluation=False`) reads experimental with no row. The report of a pooled-targeting fit borrows T03's label in
   the same way (0.0113774 against 0.0113278). The audit did not list this. It is the same defect (evidence for one
   estimate given to another), on this row's fits, so it is fixed here.

## 1. Scope

**Ships**

- A. T04 declares one measured target, the difference between the two arms. The ATE keeps its label. Both arm means
  read experimental, whether or not an interval is shown.
- B. In `cv_targeting`, the report that is not the result's construction reads experimental on every fit that has the
  object. The report that matches the result keeps its row's label.
- C. T04 gains a limit that states the measured conditions: one binary-outcome law with complete data for the zEpid
  comparison, bounded-outcome laws for the property cells, and two equal folds.

**Unchanged.** Every estimate, standard error, interval, status and warning. The RR and OR refusal (X61). The T03 rows, whose own
study scores both arm means (`tests/studies/fold_evaluated_cvtmle.py:36`). T03.binary's second citation is EFA-049, owned by X232.

**Not gated.** The number of folds. The key of no row reads it, and the limit in C states it. Fold count changes the nuisance
training share, not the estimand or the variance formula, so it is a stated condition like the sample size.

**Not added.** A study of the two arm means. This row corrects what the label claims. Supporting the means would be a new
claim with its own study.

Reasons shown:

- A, X239's sentence: `Row T04 measured only the difference between arms "1" and "0", not this estimate.` with the user's labels.
- B: `This is the pooled report of a fit whose result is the fold-evaluated one. The studies behind the result's label did not
  score this report.` and the mirror image when the result is pooled.

## 2. Theory

The arm means are $\psi_a = E\{E(Y \mid A=a, W)\}$ and the ATE is $\psi_1 - \psi_0$. With $D_a$ the curve of arm $a$, the
ATE's curve is $D_1 - D_0$, so its variance is $\sigma_1^2 + \sigma_0^2 - 2\sigma_{10}$. A bias or a variance error common to the
arms cancels in the difference and stays in each mean. The ATE's calibration therefore bounds neither mean's. Reversing the
arms negates the estimate and its curve and mirrors the interval, so the reversed difference is the same evidence.

The two reports differ in fold weights: the fold-evaluated one is $V^{-1}\sum_v \hat\psi_v$ with the fold second moment as its
variance, and the pooled one averages the stitched predictions over rows with the ordinary variance. The points agree for the ATE
only at equal fold mass, and the standard errors differ even there.

Nothing is estimated differently, so there is no new remainder. The linear-remainder check does not apply.

## 3. Code

1. `_support_rows.py:456-464`: add `targets=_arm_measured(differences=((1, 0),))` and the limit to T04. X239's
   `support_for`, `arm_targets` and `qualify_derived` do the rest, for headline, repeats, retargets, refits and derived estimates.
2. `estimators/base.py`, `CVTargeting.stamped`: after `stamp_inference`, pass each report through a private helper
   `_other_report(estimates, report, headline)`. It returns the estimates unchanged when `report == headline`. Otherwise a
   `supported` record becomes experimental with the reason of section 1, its `kept_conditions`, its row and limits, no
   evidence, and the prior record in `row_record` only if a caller needs it (none does today, so leave it `None`). An
   experimental record keeps its own reason. The headline comes from
   `classification.key.splitting`: fold-evaluated when it holds `fold_evaluated` or `fold_targeted_evaluated`, else pooled. Match these
   two names exactly, not by suffix. With no classification nothing changes, since the record is already experimental.
3. Update the docstrings of `CVTargeting` and `stamped`, which should say that the label belongs to the result's construction.

`stamped` is the only stamp of these reports. `score_verdict_support` calls it again with the updated classification, so the rule
survives a restamp. The median over repeats keeps the per-draw records.

## 4. Tests

The number that moves is a label, so every test pins a label with its reason, and checks a positive beside each negative.

| test | what it pins | what makes it fail |
| --- | --- | --- |
| `test_measured_target_inventory.py`: `"T04"` in `POINT_SCORED`, from `primary/binary/ate` and `interval_calibration/correctly_specified` | the declaration equals what the committed artifacts scored | a declared mean, or a removed difference |
| new `test_fold_targeted_support.py`, public `CausalStudy` route and `TMLE.fit` | `ate` supported, both means experimental with the exact reason, for `ey` alone, `ey0`, `ey1`, `ate` with `ey`, text labels, and reversed reference | removing `targets`, declaring a level |
| same file, surfaces | object, `summary()`, `to_frame()`, `save` and `load`, a `repeats=3` fit, and a `ratio()` and `contrast()` agree | a surface that skips the name |
| same file, refusal | `rr` and `or`, alone and with `ate`, raise `CapabilityError` naming X61 | a silent ratio |
| same file, control | on the same data the T03 fit keeps both means and the ATE supported by its own study | a rule that hits every fold-evaluated row |
| same file, reports | n = 999, unequal folds: the pooled ATE differs from the result, reads experimental, and equals the `cv_evaluation=False` result's point, on T03 and T04; the matching report keeps the ATE's label | returning the estimates unchanged from the helper, or swapping the two names |
| same file, score restamp | after a failed score check both reports keep the score reason, and the pooled report never returns to supported | applying the rule outside `stamped` |
| same file, numbers | psi, variance, interval and curve equal those of a fit whose row has `targets=None` and whose helper is the identity, bit for bit | any numeric change |

Deliberate mutations, run once in the implementation review and kept as patched tests where cheap: `targets=None`; a level
added; the helper disabled; the headline inverted.

**Shared test edits.** `test_point_measured_targets.py::TestOtherReports::test_the_reports_of_a_cross_validated_fit` (added by X239)
expects the pooled report to read supported. It must expect `set()` for `pooled` and keep its assertions on the result and the
fold-evaluated report. `POINT_SCORED` gains T04, which `test_every_curve_row_declares_its_targets_and_the_others_are_pinned`
requires. The new test module joins its tier in `tests/tiers.py` if it imports study code.

A prototype of sections 3.1 and 3.2 passed `test_support_rows.py` (686), the inventory, fold-targeted study and report modules
(296) and `test_cv_targeting.py` (64). In `test_point_measured_targets.py` 67 passed and only the test above failed.

## 5. Studies

None run and none rerun: zero CPU-hours. The change moves labels and no number that a study reads, so every committed verdict
stands, and no **Recorded before** row is needed. `few_cluster_fold_variance.py:542` reads the variance of the pooled report and
not its label.

## 6. Plots and assessment

No new result class, method, engine, option, target family, estimand, support-key value or `KINDS` entry. Plots, refutation,
validation and sensitivity operations read the same numbers. Where one shows a support label it shows the estimate's own record, which
the surface test covers for the summary and the frame. A plot of the arm means of a T04 fit will mark them experimental, which is
the intended change.

## 7. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/method-evidence/fold-targeted-point-treatment-cv-tmle.md`, Limitations | the row supports the ATE only, arm means read experimental, and two folds were measured |
| `docs/technical-reference/cv-tmle.md`, evidence table and the `cv_targeting` paragraph | the same, and which fold-level report carries the label |
| `docs/technical-reference/point-treatment-tmle.md:320`, "Which composite estimates a study scored" | T04 joins the table, and the sentence that limits the table to in-sample fits is corrected |
| `docs/user-guide/reading-output.md:341` | one sentence: a cross-fitted fit with `targeting_scheme="fold"` and `cv_evaluation=True` has evidence for the difference only |

Then `python -m tests.docs_impact --worktree --body-file <draft body>` and `nox -s docs`. X274 has no entry in `docs/roadmap.md`.

## 8. Order and dependencies

1. X239 (#1273) must merge first: it adds the declaration this row uses. Until then the branch starts from its head. If #1273
   changes in review, keep its interface and re-read the anchors.
2. X219 (#1265), X238 (#1269), X240 (#1275) and X221 (#1274) edit the same two support files in other places. X273 (`audit/x273`) adds a separate
   restriction for C10 and also changes how raw reports are labelled. Its rule covers C10 only, and B covers `CVTargeting`, which
   C-TMLE does not build under fold evaluation (it refuses `cv_evaluation=True`). Merge in whichever order they land.
3. Commits: A and C with tests, B with tests, docs. Then the implementation review, the docs review and the PR.

## 9. Open questions

None that block. For the reviewer: B reaches every fold-evaluated row, not only T04. The recommended answer is to keep it, because
one function stamps every such report and a T04-only branch would leave the same false label on T03.
