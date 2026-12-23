# X274 implementation review

**Verdict: merge after fixes.** No finding needs another review.

Counts: 0 blockers, 0 majors, 2 minors, 2 nits. One follow-up outside this row.

Reviewed: `5bdff51e` against `origin/main` (`6a08da3d`), plan rev 4, the PR body draft. Mutations ran on a scratch copy of `src/`
with `cleverly.__file__` checked, and the copy is deleted.

## Verified, no finding

- **Plan conformance.** A, B1, B2, B3, C, the advice text and the docs of section 7 are built. Nothing outside the plan changed.
  The point summary fixture calls the fit and needed no edit.
- **Traced fits** (result, draws and both reports compared): T04 with and without a band and a bootstrap, T03, T10.fold_evaluated
  (clusters), T38.split_mean, weights, three arms, ATT and ATC, `repeats=3`, `cv_evaluation=False`, DR-TMLE (D07.estimated_g, in sample
  and with repeats), C-TMLE, adaptive IPTW, 20 and 400 treated rows, and a failed score check (T04, 20 treated, seed 3). No copy read
  supported where the result did not. The report that `headline` names had the result's point exactly at 1 and 3 repeats.
- **Order of stamps** (read). The replicate refit and the jackknife run before `_with_leverage`, so `_carry_support` sees their labels.
  The band and the bootstrap run after it and do not change an estimate's `support`. A retarget returns estimates and no copies.
  The two-phase and case-control finalizers restamp only through `score_verdict_support`, which calls `stamped` again. These two were
  read and not fitted.
- **Study facts.** `N_FOLDS = 2`, `SUPPORTED = ("ate",)`, `STRATIFY_FOLDS = "none"`. Every property cell has an even n (500 to 8,000),
  so its folds are equal. The primary law is binary and the property laws are bounded.
- **Docs table.** The registered point rows that declare targets are the five `D10` rows, `T04`, `T53.stacked.binary`,
  `T53.stacked.bounded` and `T54.stacked`, with the functionals the table gives.
- **Shared test edits.** Both are needed. The dropped pooled assertion is replaced by its opposite, for the patched and the unpatched fit.
- **Docs impact** passes. Neither waived page needs a change. The reason for `results-assessment.md` is true. For `index.md` see finding 4.
- **Platform.** The exact comparisons are between one object and its copy, or two fits in one process. The gaps at n = 999 are 9.1e-6, 5.8e-6
  and 1.5e-5 against a bound of 1e-6, and come from the fold sizes. The T04 sparse fit passes its score check at 7 of 8 seeds tried.
- **Tests run.** New module 36 passed. Inventory, point targets, tiers and docs map 730 passed. Support rows, summary and
  `cv_targeting` modules 5,263 passed.

### Mutations

Each ran `test_fold_targeted_support.py` (F), `test_point_measured_targets.py` (P) and the T04 part of the inventory (I).

| mutation | failures | caught by |
| --- | --- | --- |
| `targets=None` | 15 | F: measured difference, mirror, restamp, table, sparse T04. I: T04 |
| a level added | 15 | the same tests |
| B1 helper disabled | 10 | F: pooled report (both schemes), learned rule, mirror, restamp, table, other report, `test_no_number_moves`. P: `test_the_reports_of_a_cross_validated_fit` |
| headline inverted | 15 | F: the B1 tests, note, failed score check, sparse T03 and T04. P: the same test |
| headline fixed to `fold_evaluated` | 2 | F: mirror, note when every label agrees |
| carry removed | 5 | F: `test_no_copy_is_supported_where_the_result_is_not`, all five rows |
| carry on the draws only | 2 | F: the same test, T03 and T04 |
| condition on the copy dropped | 1 | F: `test_the_other_report_keeps_the_reason_of_its_construction` |
| both conditions dropped | 9 | F: the B1 tests and the patched repeats. P: 1 |
| every name reads the ATE's label and record | 4 | F: sparse T01, T02, T03, T05 |
| right names, ATE's record | 1 | P: `test_a_sparse_arm_and_an_unmeasured_target_are_both_named` |
| note read from labels | 2 | F: failed score check, note when every label agrees |
| note fixed | 2 | F: mirror, note when every label agrees |
| conditions dropped from B1's reason, or evidence kept | 2 each | F: pooled report, both schemes |
| static advice | 3 | F: 2. P: 1 |
| `pooled_support` column swapped | 1 | F: table |
| **label notes always read from `fold_evaluated`** | **0** | **survives, finding 1** |

## Findings

### 1. Minor: no test pins which report the label notes of `cv_targeting.summary()` read

`src/cleverly/estimators/_method_summary.py:1104`. The code is right. Plan 3.4 says that the label notes come from the headline's
report, but replacing the new line with `headline = report.fold_evaluated` passes all 111 tests. On a fit with a pooled result that
would print the other report's reason as if it were the result's.

Fix: in `test_a_pooled_result_gives_the_mirror_image`, where the pooled ATE is supported and the fold-evaluated one is not, assert that
the summary's experimental note names `ey[0], ey[1]` and not `ate`.

### 2. Minor: the PR body claims more than the change does

PR body, third bullet: "No uncorrected copy stays `supported` when the result is `experimental`." This holds for point fits only. An
in-sample `LTMLE` on row G01 (n = 600, 3% treated at the first of two nodes, censoring) has `ey_regimen[always]` and the ATE
experimental with `sparse_arm_plugin`, and both supported in `repeats[0].estimates`.

Fix: write "On a point fit, no uncorrected copy ...". The code docstrings and `cv-tmle.md` already speak of point fits.

### 3. Nit: "Every cell has two equal folds" is false for one cell

`src/cleverly/_support_rows.py:692` and `fold-targeted-point-treatment-cv-tmle.md:175`. The control cell
`crossfit_overfitting/in_sample_control` has no folds. Fix: "Every cross-fitted cell has two equal folds."

### 4. Nit: "each with one option" is false for T04, and one waiver reason is loose

- `docs/technical-reference/point-treatment-tmle.md:335`: T04 needs two settings, as its table row says. Fix: "each with settings whose
  study scored the difference alone."
- PR body, waiver of `index.md`: the reason says that the page "names no support row". It names `T01.continuous`, `T07`, `T49` and others.
  The page does need no change. Fix: "the page names neither T04 nor the label of an arm mean of a fold-targeted fit".

## Follow-up outside this row

The same pattern as B2 is in the longitudinal engine and predates this change. `src/cleverly/longitudinal/estimator.py:8478` applies
`sparse_history_labels` to the report alone, so `LongitudinalRepeat.estimates` keep `supported` (the G01 fit of finding 2). From reading
only, `_replicate_refit` and `_jackknife` above it also reach the report alone. It needs its own row, because the plan covers point
fits. The adaptive IPTW, C-TMLE and DR-TMLE engines use the point path and showed no instance. `label_sparse_arms` has no caller in
the survival or Riesz modules.

## Remediation

| finding | result | change |
| --- | --- | --- |
| 1 | fixed | the mirror-image test pins the names in the summary's experimental note |
| 2 | fixed at the cause | the longitudinal draws follow the report too, so the claim now holds for both engines |
| 3 | fixed | "Every cross-fitted cell" in the row's limit and the study page |
| 4 | fixed | the sentence on the settings, and the waiver's reason |
| follow-up | fixed here | `carry_support` serves `TMLE` and `LTMLE`, because a defect is fixed in the row that finds it (guide/science.md) |

All in 65491c75.

## Repeat review

**Verdict: needs another review**, of the fix for finding R1 only. The longitudinal carry breaks the truncation replay, and three
committed tests fail on `65491c75`.

Counts: 0 blockers, 2 majors, 2 minors, 2 nits. Reviewed: `git diff 5bdff51e..65491c75` and what it touches. Runs of the earlier code
used a scratch copy with `estimator.py` from `5bdff51e`, and `cleverly.__file__` was checked. The scratch is deleted.

### R1. Major: a truncation replay reads the carried label as if it were the draw's own record

`src/cleverly/longitudinal/estimator.py:8498` (the carry) and `:14728` (`_refit_bound`). `_refit_bound` takes `draw.estimates[...].support`
as the record *before* the sparse-history label, and `_replayed_history_labels` adds the label again from the counts of the replayed
bound. The carry puts the fitted bound's sparse reason into that record. Two effects, seen on an in-sample `LTMLE` on row G01 with the
floor patched between the two counts:

- At a bound that lifts the count above the floor, the point still reads the sparse reason with the count of the fitted bound, and
  still cites F44. Before the commit the point dropped the label. This is a wrong reason, and an experimental label where no
  truncation sentence applies.
- At a bound still below the floor, the reason holds the sparse sentences twice.

`tests/unit/test_longitudinal_truncation_refit.py` fails 3 tests on this commit and passes with the earlier `estimator.py`:
`test_active_replay_exactly_matches_an_independent_top_level_fit` and
`test_a_replay_takes_the_sparse_history_label_of_its_own_bound[1]` and `[2]`. No number, status or raised label is affected. The frame
of `truncation_curve` prints no support, so the wrong reason stays on the replayed estimates. CI goes red.

Smallest fix that keeps the scope: store each draw's support records before the carry in a field of `LongitudinalRepeat`, and read them
in `_refit_bound` and in the repeated-fit branch of `_fitted_replay_matches`. A prototype of this passes that module and the new module
(84 passed). The other choice is to drop the longitudinal carry, limit the PR body to point fits, and open a row.

### R2. Major: the PR body does not pass the docs check that it ticks

`pr-body.md`, sections "Docs" and "Checks". The commit now touches `longitudinal/estimator.py`, so `tests.docs_impact` with this body
fails: `longitudinal-estimators.md`, `longitudinal-plans.md` and `longitudinal.md` in `docs/user-guide/` are neither updated nor waived.
Fix: read the three pages, then update or waive each one.

### R3. Minor: other statements of the PR body are stale

- "36 passed" for the new module is now 37.
- "modules pass locally" leaves out the longitudinal modules, where three tests fail (R1). Run
  `test_longitudinal_truncation_refit.py` and name it.
- The "Evidence" paragraph rests the claim that no number moves on `test_no_number_moves`, which fits only point treatments. The
  longitudinal test compares the point estimate and the status of a draw. Say so.

### R4. Nit: text that is now false

- `estimator.py:14728` ("The draw's records are the fit's before the sparse-history label"). The fix of R1 makes it true again.
- `estimator.py:2155`, the class docstring of `LongitudinalRepeat`: "draw `r` equals a fit with `repeats=1` at `random_state=seed`". The
  label now follows the report, which reads the smallest history count over all draws. Fix: "in every number and status", and say that
  `support` follows the report. The `estimates` entry ("its own status") and `_draw_estimates` stay true. `StructuralRepeat` is not
  touched by the carry.

### R5. Nit: the levels inside a contrast are not carried

`src/cleverly/inference/influence.py:1132`. With a sparse history, `components` of the regimen difference still read `supported`, in the
draw and in the result's own estimate. This predates the row, and no derived estimate that was tried reads a label from them. Fix: one
clause in the `carry_support` docstring that `components` are left as they are, or a follow-up.

### R6. Minor: finding 1 is not resolved, because its mutation still passes

`tests/unit/test_fold_targeted_support.py:304`. With `headline = report.fold_evaluated` in `_method_summary.py:1104`, all 37 tests still
pass. The other report also marks `ey[0], ey[1]` experimental for the same reason, so the asserted text is in both summaries. The wrong
report adds "cleverly marks ate experimental", which nothing refuses. Fix: also assert `"cleverly marks ate" not in text`. With that
line the test fails under the mutation and passes on the commit.

### Checks

1. **Remediation.** Findings 3 and 4: resolved, no finding. Finding 1: not resolved, see R6. Finding 2 and the follow-up: the draws follow the report, but the change causes R1.
2. **`carry_support` on point fits.** No finding. The body is the earlier inline helper with the report passed as an argument, and the
   three call sites pass the same mappings. The `None` guard on `RepeatFit.estimates` is kept.
3. **The longitudinal use.** Order: after the score verdict, the replicate variances, the jackknife, the sparse label and the target
   check, so it reads the final label, and before the bands. It takes `support` whole, `row_record` included, and acts only from
   supported to experimental, so it cannot raise a label. No finding for:
   - `repeats=3` for LTMLE and SDR: the median and `with_precedent_status` run before the carry.
   - the cluster jackknife, where the draw was already experimental and kept its own reason, and `n_bootstrap`.
   - replicate weights, linearized and refit: read, and `test_replicate_weights_longitudinal.py` passes.
   - `ratio`, `contrast`, `rmst`, bands: the same numbers, statuses, labels and reasons as before the commit on a survival fit that was
     experimental throughout, at 1 and 3 repeats. They read the draws through `as_reported`. `curve` was read, not run.
   - save and load. Refutation and the study route were read: no reader of a draw's label other than the replay was found.
   - The replay is R1. The jackknife and the refitted replicate variance refuse a replay before it reads a draw.
4. **Docstrings.** R4.
5. **The new test.** No finding. It fails when the carry is removed.
6. **PR body.** R2 and R3.

Tests run on the commit: the new module 37 passed, `test_truncation_label.py` passed, `test_longitudinal_truncation_refit.py` 3 failed,
replicate weights 59, cluster status 81, arm leverage compositions 30, few-cluster reference 87, measured targets 141, and 59 selected
tests of `test_longitudinal_repeats.py` passed. The other longitudinal modules were not run to the end, so more replay tests could fail.

### Remediation of the repeat review

| finding | result | change |
| --- | --- | --- |
| R1 | fixed | `LongitudinalRepeat.replaced_support` keeps the draw's own records, and `_refit_bound` and `_fitted_replay_matches` read them |
| R2 | fixed | `longitudinal-estimators.md` updated, the other two pages waived; docs_impact passes |
| R3 | fixed | the PR body's counts and claims |
| R4 | fixed | the `LongitudinalRepeat` docstring |
| R5 | fixed | one sentence in the `carry_support` docstring |
| R6 | fixed | the test also refuses a note that marks the ATE |

All in 0cc27152.

## Repeat review 2

**Verdict: merge after fixes.** Counts: 0 blockers, 1 major, 1 minor, 0 nits. Reviewed: `git diff 65491c75..0cc27152`.

### S1. Major: `tests.docs_impact` still fails with this PR body

`pr-body.md`, "Docs" and the ticked box in "Checks". The fix of R1 adds the public name `replaced_support`
(`src/cleverly/longitudinal/estimator.py:2220`), which no page mentions, so the command reports it `MISSING` and ends in `FAIL`. The
remediation table says that it passes. Smallest fix: add this line to the body. With it the command passes.

`Docs-waiver: replaced_support: internal record that only the truncation replay reads, and no page describes it`

### S2. Minor: a stored restricted mean of a repeated fit is still replayed from the carried record

`src/cleverly/longitudinal/estimator.py:10894`. `_with_restricted` runs after the carry and builds each draw's restricted means from
`repeat.estimates`, whose risks now hold the report's sparse-history record. `replaced_support` has no entry for these names, so
`_own_estimates` returns the carried reason. Seen on a three-node survival LTMLE (row G44.law_s, `n_folds=2`, `repeats=2`,
`restricted_horizons=(3,)`), fitted under a raised floor and replayed under the normal one: every `rmst_regimen` and `rmtl_regimen`
estimate keeps the sparse sentences and counts of the fit. With `estimator.py` from `5bdff51e` they read only "Row G44.law_s licenses no
restricted mean", as a fit without the label does. The label is `experimental` both ways, no number moves, and the frame of
`truncation_curve` prints no support, so only the reason is wrong.

Smallest fix: in that `replace(repeat, ...)`, also set `replaced_support` to `{**repeat.replaced_support, **{name: e.support for name, e
in _restricted_estimates(stored, _own_estimates(repeat)).items()}}`. A prototype gave the right reasons. Add the case to the
truncation-refit tests.

### Checks

1. **Replay records.** The risks, means and contrasts are right at `repeats=1` and `repeats=2`, also after `dumps` and `loads`. Restricted
   means at `repeats=2` are S2. At `repeats=1` they keep the fit's sparse reason too, but `5bdff51e` does the same: a follow-up, not this row.
   The proof that the replay equals the fit passes in every case.
2. **Other readers.** Read, no finding apart from S2: bands, target checks, `as_reported` and the bootstrap in `longitudinal/`, and the
   `repeats` readers in `sensitivity/`, `validation/` and `plotting/`. The bands read the support of the report. The other readers use fits,
   folds, mechanisms or numbers of a draw, not its label.
3. **R1** is fixed except for S2. **R2** is not resolved, see S1. **R3, R4 and R5** are resolved. **R6** is resolved: with `headline = report.fold_evaluated`,
   `test_a_pooled_result_gives_the_mirror_image` fails.
4. **Waivers.** The four waivers in the body are true. The one for `replaced_support` is missing.
5. **PR body.** False until fixed: the ticked `tests.docs_impact` box (S1), and "A replay starts from the draw's own records" for the
   restricted means of a repeated fit (S2). The counts 37 and 639 are right.

Tests run: the new module and `test_longitudinal_truncation_refit.py` 84 passed, `test_measured_target_inventory.py` 639 passed, 20 selected
tests of `test_restricted_mean_estimand.py` passed. Ruff passes. The full suite and the site build were not run.

### Remediation of repeat review 2

S1: the waiver line is in the PR body, and docs_impact passes. S2: fixed in 7fe29b58 for one draw and for several, so the follow-up at `repeats=1` is closed too.
`test_a_replayed_restricted_mean_drops_the_sparse_reason_of_the_fit` fails at both repeat counts without the fix.
