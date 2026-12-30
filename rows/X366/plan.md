# X366 plan: a validation fold of weight 0

Rev 3, 2026-12-30

Base: cleverly-tmle `3447345d`. `tmle:N` is `src/cleverly/estimators/tmle.py:N` there. The scripts are in [probes/](probes/); run each from the root of a cleverly-tmle checkout. [trial.patch](probes/trial.patch) is a trial of the rule on that commit. It is evidence, not the build: it has no tests or docs. The scripts named with *review* are in [evidence-review/](evidence-review/), those of its second round in [evidence-review/repeat/](evidence-review/repeat/).

## 0. Sources read

| source | what it gives |
| --- | --- |
| [scope.md](scope.md), [row.md](row.md) | the defect and three questions |
| `docs/technical-reference/cv-tmle.md`, "Variations" and "The refusals a caller can meet"; `msm-projections.md`, "A validation fold without the feature" | the two reports, and X333's rule for a fold without a projection |
| `src/cleverly/learners/crossfit.py:536-557`, `estimators/_strata.py:758-825` | the refusals that already exist for a fold average with an empty fold |

No paper was read. The plan claims no new estimator, variance or interval.

## 1. Scope

A *weightless fold* is a validation fold whose rows all have weight 0. With random folds it occurs when few rows have positive weight: at n = 300 and the default 10 folds, in .77 of draws with 20 such rows, .33 with 30, .029 with 50 and 0 of 2,000 with 80 ([rate.py](probes/rate.py)).

**What main does with one** ([routes.py](probes/routes.py), [boot.py](probes/boot.py), [retarget.py](probes/retarget.py)):

| fit | on main |
| --- | --- |
| `cv_evaluation=True`, `targeting_scheme="fold"`, ATE or PAR | estimate, standard error and interval `nan`, status `influence_curve` |
| `cv_evaluation=True`, `NaturalCourseMean` alone, either scheme | the same `nan` |
| `cv_evaluation=True`, `targeting_scheme="fold"`, `n_bootstrap=`, and a **replicate** with such a fold | the replicate enters the draws as `nan`, and `n_failed` reads 0 |
| `retarget` with new weights, `cv_evaluation=True`, `targeting_scheme="fold"` | `nan` |
| `cv_evaluation=True`, `targeting_scheme="pooled"`, ATE or PAR | a bare `ValueError`, after every nuisance was fitted |
| `cv_evaluation=False`, `targeting_scheme="fold"`, ATE or PAR | the estimate is right; the side report `cv_targeting.fold_evaluated` is `nan` |
| ATT or ATC with either setting | `ZeroDivisionError` |
| a cross-fitted learned rule with `cv_evaluation=False`, either scheme | `ZeroDivisionError` |
| the default `CTMLE`, when a **selection** fold is weightless | `ZeroDivisionError` |

**Ships**

1. **R1. A fold average that is the estimate is refused.** With `cv_evaluation=True`, a weightless fold in any draw raises `DataError` before any learner, in a fit and in `retarget`. So does the **fit** of a cross-fitted learned rule under either report, because its record holds the value of every fold's rule. A **stacked `retarget`** of such a fit builds no record and stays allowed.
2. **R2. A fold average that is a side report is left out.** With `targeting_scheme="fold"` and `cv_evaluation=False` the estimate stays, the fold report is omitted for every target, and a warning says why. ATT and ATC then fit.
3. **R3. ATT and ATC with an arm missing from a fold are refused.** With `cv_evaluation=True` or `targeting_scheme="fold"`, a fold that has weight but gives some arm no share of it raises `DataError` before any learner. Main raises `ValueError: arm_fractions must lie in (0, 1)` after the nuisance fits, with and without weights.
4. **R4. `CTMLE` with a weightless selection fold is refused**, in any repeat, before the first learner of the first repeat.
5. **R5. A bootstrap that loses every replicate this way keeps its fit.** Replicates that R1 refuses count as failed. When no replicate is left and at least one was lost to R1, the fit returns its estimate and its own interval, no bootstrap interval, the reason, and a warning. Every other total failure still raises.
6. **R6. `retarget` checks the folds again.** With `cv_evaluation=True`, new weights meet the two checks of a fit: two clusters with weight in every fold, and every baseline stratum and arm in every fold.

**Changes for a user.** Every estimate, standard error and interval that a fit gives today stays. Three things do change:

- A finite **bootstrap** interval of an ATT or ATC with `targeting_scheme="fold"` can move, because R2 rescues a replicate that main drops. In the review's example [0.310744, 2.012465] becomes [0.312417, 2.004278]; without the rescued draw the old limits return (review `change.py`). The rescued refit is a valid one, so it stays. This needs source rows of weight 0: with all weights positive a resample has none.
- R6 refuses finite results of a `retarget` with `cv_evaluation=True` and baseline strata whose new weights empty **any arm in any stratum** of a fold: 0.762029 in review `reuse.py`, and 1.028161 and 1.065877 in review `routes.py`, where only the control rows of one stratum are gone. A fit with those weights is refused today with the same reason. In 1,000 random subsets of 300 rows this happens 739 times with 50 rows left, 93 times with 100 and never with 240. It is a rule about which report exists, not a proof that the refused number is biased.
- A pooled `cv_evaluation=True` fit whose replicates all fail this way now returns, where main raises.

**Out of scope.** A fold-targeted **working model** (`msm=`, effect modification) with a weightless fold keeps its estimate and stays without an interval, as on main, under the reason `few_deciding_units_plugin`. Rev 2 gave the interval back. The second review showed that it can then be far too narrow, when the folds hold about as many rows as the update has terms: it covered 116 of 160 and 79 of 100 samples with one row per arm in each fold. That needs a rule of its own, [X397](../X397/scope.md). A fold with little weight but not none keeps its `1/V` share. The random split still ignores the weights: dealing the rows of positive weight evenly would make the case rare, but it would change the split of every weighted fit. When only one fold has weight, a default fit fails inside the learner ("Sample weights must contain at least one non-zero number"); that is loud and stays. A fold-evaluated report whose folds hold **one** positive row each prints an interval of width 0 for the natural-course mean (review `single.py`: 3.0, SE 0). Main does this today without any weight, so it has its own row, [X391](../X391/scope.md); section 2.1 keeps the advice of this row away from it.

## 2. Theory

The estimand, identification, influence curve and remainder are unchanged. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 Why the average is refused

The fold-evaluated estimate is $V^{-1}\sum_v\hat\psi_v$, with $\hat\psi_v$ the weighted plug-in on the rows of fold $v$. A weightless fold has no $\hat\psi_v$: it is 0/0. The average over $V$ folds that the caller asked for does not exist. Two repairs are possible.

| repair | for | against |
| --- | --- | --- |
| average the $V^+<V$ folds that have weight | it is exactly the $V^+$-fold CV-TMLE of the rows of positive weight | the caller gets fewer folds than requested, and very uneven ones, each at $1/V^+$. For a learned rule the target itself changes, since it averages the values of the $V$ rules. The number of folds becomes random, so bootstrap replicates estimate with different fold counts |
| refuse (chosen) | the remedy is cheap: without the rows of weight 0, the same data give $V$ folds with weight, if there are at least $V$ such rows. Every other fold average in the library already refuses this: the longitudinal and tuned-policy averages (`crossfit.py:536`), baseline strata (`_strata.py:758`), and clusters (`tmle:8901`) | the caller must act once |

**What the remedy keeps, and what it does not.** With the same labels, declared bounds and predictions, a row of weight 0 enters no weighted mean and no score. [oracle.py](probes/oracle.py) finds the same ATE, ATT, ATC, PAR and natural-course mean with and without those rows, to 5e-9, under both schemes. The standard errors differ by a known factor: the centred variance counts rows, so with $n$ rows of which $n^+$ have weight, the ratio of the variances is $\frac{n/(n-1)}{n^+/(n^+-1)}$ (0.999164 for 300 and 240, as review `oracle2.py` prints for the ATE and the natural-course mean).

Three things can still move when a user drops the rows. A new random split gives new folds, and new outcome bounds when they come from the data. A learner whose penalty is not relative to the weights sees another penalty, because weights are scaled to mean one: a ridge of 100 gives .787510 with the rows and .785212 without, and 80 gives .787510 again (review `limits.py`). A supplied plan must be built again. So the text of the refusal offers the remedy and does not call it equivalent. With fewer than $V$ positive rows no split has $V$ folds with weight, and with few more the folds hold one or two rows, so the text also asks for several rows per fold.

### 2.2 Why the side report is omitted, not averaged over the other folds

The estimate of a fold-targeted fit does not read the fold report (the oracle above confirms it), so refusing the fit would take away a right number. The report itself follows R1's reason: one of its terms does not exist. X333 already omits it for a working model, and `_average_over_folds` omits a target that any fold cannot evaluate. One rule then holds: *the fold report exists when every fold has an estimate*.

### 2.3 Why R3 refuses

The ATT covariate of fold $v$ divides by the arm shares of fold $v$ (`tmle:10928-10941`). An absent arm makes one of them 0, so the fold has no ATT score. `_required_arm_fractions` (`fluctuation/submodel.py:1279`) needs every share inside (0, 1), so **every** arm of the data is required, also with three or more arms. That is the contract of the builder, not of the mathematics: the ATC divides by the share of the reference arm only. Relaxing it is not this row's work. R3 tests the same open interval as the builder, so an arm of weight 1e-300, whose share rounds to 0 beside a share of 1, is refused early too. Leaving the fold at its initial fit would be a new estimator with an unsolved score. `msm-projections.md:575` says today that the fold report leaves such an ATT out; the fit in fact fails, so the sentence goes.

### 2.4 Why R4 refuses

The selection risk adds a loss, where a weightless fold adds 0, and a penalty on the pooled curve that counts rows. The curve of that fold is 0/0, and counting its rows or not gives two different penalties. The remedy is the same. The survival C-TMLE scores weighted sums only and runs ([survival_ctmle.py](probes/survival_ctmle.py)), so it is untouched.

### 2.5 Why R5 keeps the fit

The replicates only add an interval; the estimate and its analytic interval do not read them. On main a replicate with a weightless fold is a `nan` draw, so the fit returns. Once R1 makes it a failed replicate, the rule "no replicate left, raise" would take a right number away (review `allfail.py`: 5.379306, SE .036303). It happens with few positive rows and few replicates: in 9 of 14 usable splits with 12 positive rows and 30 replicates, in none with 20 or 50. R5 asks for one such replicate, not for all: main keeps the fit as soon as one draw is `nan`.

With some draws left, the interval is read from them, as main does for every failed replicate, and the warning and `n_weightless` say how many were lost.

Replicates can also fail for another reason in the same bootstrap. In review `cause.py`, 12 of 30 have an empty fold and the other 18 a fold with one arm. The fit is still kept, and the warning and the reason count both groups. Asking for all failures to be of R1's kind would lose a fit that main keeps.

## 2a. Four questions

1. **Can it work at all?** Yes. The cheapest check that could fail was whether the estimate of a fold-targeted fit is right on main, since otherwise R2 would keep a wrong number. It is (section 2.1). The trial patch then turned every row of the table in section 1 into the stated outcome. On it, the review's scripts for both blockers and for majors 1 and 2 give the results that the review asks for.
2. **Which routes reach the code?**

| route | verdict |
| --- | --- |
| folds: generated, `split_plan=`, frozen refit folds | covered: one check in `_repeat_draws`, which every path that draws or receives folds passes. T1 |
| `repeats=` | covered: every draw is checked, and the message names the repeat. T1, T6 |
| planned fits, shared levels of an intermediate | covered: both call `_repeat_draws` |
| `cross_fit=False` | untouched: single folds are skipped. T7 |
| clusters | a fit is untouched for a weightless fold: `_preflight_cluster_validation_folds` refuses fewer than 2 clusters with weight first. R3 is covered. `retarget`: R6. T1, T2, T4 |
| baseline strata | a fit is untouched: `refuse_empty_stratum_folds` runs first and keeps its text. ATT, ATC and fold targeting are refused with strata. `retarget`: R6. T1, T2 |
| bootstrap | covered: a replicate with such a fold fails and is counted (`n_failed` 2 of 60 in `boot.py`, where main reports 0 and two `nan` draws). All lost: R5 ([bootstrap_lost.py](probes/bootstrap_lost.py)). A learned rule refuses `n_bootstrap`. T3 |
| jackknife, replicate weights | untouched: they refuse both fold settings, repeats and learned rules. A replicate column of weight 0 acts on fixed curves, not on a fold average |
| `retarget`, sweeps that change the weights | covered: the same check beside the cluster refusal at `tmle:9984`, without the learned-rule condition of a fit. T2 |
| natural-course mean alone (observed law) | covered under `cv_evaluation=True`; untouched under fold targeting, which has no update and no fold report there. T1 |
| working models | covered: R2 keeps X333's omission with one wording. The interval stays withheld, as on main (X397). `cv_evaluation=True` refuses them already. T5 |
| tilt, omitted-variable and missingness analyses | untouched: they divide by the weight of the folds of a fold-evaluated fit, which now cannot hold a weightless one. A result saved by an older version is loaded as saved, with the version warning |
| learned rule, stacked report | a fit is covered by R1, `retarget` stays allowed (5.812116, SE .107195, equal to the limit with weights of 1e-10; review `rule.py`). The stacked value itself exists (that fold's weight is 0), but the record holds one value per rule, and the omitted-variable bound reads each fold's scale: a trial that let the fit run stopped there with a bare `AssertionError` |
| `DRTMLE`, `AdaptiveIPTW`, EP learner, Riesz, two-phase | untouched: they refuse both settings, or read pooled sums. `DRTMLE`, `AdaptiveIPTW` and a `CTMLE` whose outer fold alone is weightless run and give finite numbers |
| `LTMLE`, `SDR` fold averages | untouched: refused by `_check_validation_mass` |

3. **Which input would break the rule?** One row of weight 1e-300 in a fold: it counts as weight, as in the strata check (sum above 0). A fold with weight only on rows without an observed outcome is not weightless; both fold settings refuse a missing outcome with an older `CapabilityError` (review `missing.py`). A fold with one row: kept, at $1/V$.
4. **What ends the row?** An estimate, standard error, interval or bootstrap interval that main reports with finite numbers and the build refuses or moves, other than the cases that section 1 names. Two controls looked for one, on main and on the trial:

| control | fits | same numbers | `nan` or an exception on main, now refused | now finite | finite on main, lost or moved |
| --- | --- | --- | --- | --- | --- |
| [null_control.py](probes/null_control.py): 60 samples, both schemes, both reports, ATE, ATT, PAR, natural-course mean | 960 | 780 | 180 | 0 | 0 |
| [null_control2.py](probes/null_control2.py): 12 samples, the same settings with ATC for PAR. In-sample fits | 48 | 48 | 0 | 0 | 0 |
| the same samples as new weights in `retarget` | 192 | 128 | 62 | 2 | 0 |
| the same samples with 12 bootstrap replicates, estimate and both intervals | 192 | 128 | 64 | 0 | 0 |

If the build finds one, the rule is narrowed to exclude it, and the plan returns for review.

## 3. Code

| place | change |
| --- | --- |
| `exceptions.py` | private `_WeightlessFoldError(DataError)`, beside `_UnidentifiedProjectionError`. Only R1 raises it |
| `tmle.py`, new function `weightless_folds(weights, folds, repeat=None, *, kind="validation fold")` beside `_fold_centring` (`tmle:13054`) | `{fold: "validation fold 1 [of repeat 0] holds no row of positive weight"}` |
| `tmle.py`, new method `_refuse_folds_without_a_value(data, estimands, folds, *, learned=False)` | R1 and R3, each over all folds of all repeats. It returns at once without cross-fitting, and when neither a fold setting nor `learned` is on. Single draws are skipped |
| `_repeat_draws` (`tmle:8722`) | calls it right after `refuse_empty_stratum_folds`, with `learned=self.learned_rule is not None` |
| `_retarget_detailed` (`tmle:9938`) | under `cv_evaluation=True`, after the cluster refusal: `_preflight_cluster_validation_folds`, then `refuse_empty_stratum_folds`, on `(nuisance.folds,)` (R6). Then the new method, without `learned` |
| `_submodel` (`tmle:10936`) | a weightless fold takes `restrict(submodel, test)`: no arm share exists there, and no weighted mean reads those rows |
| the report loop (`tmle:10327-10330`) | without a model, `left_out = weightless_folds(...)`; with one, as now |
| `_average_over_folds` (`tmle:13235`) | the ending of the warning, below |
| `ctmle.py:3255`, `CTMLE._repeat_draws` | R4 for a selector strategy: every repeat's `_selection_partition`, after the parent's checks. A declared `selection_split` is read once. The support checks of `_preflight_selection_folds` stay where they are |
| `inference/bootstrap.py`, `_run_draws` and `BootstrapResult` | R5: a marker `_Weightless`, like `_Unidentified`; a field `n_weightless`; no error when no draw is left and `n_weightless > 0`; `withheld_reason` when no draw is left; a clause in the warning, with the count of failures from other causes (`n_failed` less the two typed counts) |
| `inference/results.py:2523` | a derived bootstrap passes `n_weightless` on |
| `_validation_weights` (`tmle:11136`), `_strata.py:876` | keep their `ValueError`, as an invariant that no fit and no `retarget` reaches |

`folds_without_projection` keeps its own clause for a weightless fold, and builds it through the same helper.

**Texts.** Each names every fold concerned.

| case | text |
| --- | --- |
| R1, `cv_evaluation=True` | "cv_evaluation=True averages one estimate from every validation fold, and validation fold 1 holds no row of positive weight. Drop the rows of weight 0 before the fit, or use fewer folds (n_folds=), so that every fold keeps several rows." |
| R1, learned rule | "a cross-fitted learned rule reports the value of the rule of every fold, and …", with the same ending. It does not offer the stacked report, which needs the same |
| R3 | "cv_evaluation=True reads the arm shares of every validation fold for att, and validation fold 1 gives arm(s) [1] a share of its weight that is 0 or too small to tell from 0. Use fewer folds (n_folds=), leave out att, or use the pooled update and the stacked report (targeting_scheme="pooled", cv_evaluation=False)." The first words name the setting that applies. An unweighted fit says "holds no row in arm(s) [1]" |
| R4 | "C-TMLE scores its candidates in every selection fold, and selection fold 1 of repeat 1 holds no row of positive weight. Drop the rows of weight 0 before the fit, or use fewer selection folds (selection_folds=)." |
| R2 | "'ate' is omitted from the fold-evaluated report: validation fold 1 holds no row of positive weight, so that fold gives no usable estimate. The reported estimate reads every row and does not use the estimate of a single fold." |
| R5, warning | "30 of 30 bootstrap replicates failed and were dropped; in 30 of them the resample left a validation fold without a row of positive weight. No draw is left, so the fit reports no bootstrap interval". With other causes: "…; in 12 of them the resample left a validation fold without a row of positive weight; 18 failed for other reasons. No draw …" |
| R5, `withheld_reason` | "The bootstrap interval is withheld: none of the 30 resamples could be refitted; 30 left a validation fold without a row of positive weight.", or "… 12 left … positive weight and 18 failed for other reasons." |

R2's ending replaces "gives no reliable coefficients … does not use the coefficients of a single fold" for working models too, so that one sentence serves both causes.

## 4. Tests

New module `tests/unit/test_weightless_fold.py`, on 300 rows with fixed fold labels, linear learners and declared bounds.

| test | checks | fails when |
| --- | --- | --- |
| T1 | R1 for ATE, ATT, PAR, the natural-course mean and the fit of a learned rule, under both schemes, with a supplied plan and with `repeats=3` where only the last draw has the fold. A learner that raises when fitted proves the refusal comes first. Clusters and strata keep their own refusals | the check moves behind a learner, or reads the first draw only |
| T2 | `retarget` with new weights: R1 under both schemes; R6 for one cluster left in a fold, an empty stratum, an arm missing in every stratum of a fold, and an arm missing in one stratum only. Going back to the old weights returns the old result. A stacked learned rule returns the value that the test computes as the weighted row mean over the other folds, and agrees with weights of 1e-10 to 1e-9 | a second call is removed, or R1's learned-rule condition reaches `retarget` |
| T3 | bootstrap. Some replicates with such a fold: `n_failed` and `n_weightless` equal the count found by redrawing them, and no draw is `nan`. All replicates: estimate and interval equal the fit without a bootstrap, no draw, a reason, the warning, and `summary()` runs. All lost, some to a weightless fold and some to another cause: the fit is kept, and the warning and the reason give both counts. All replicates lost to another cause: `RuntimeError` as now. A contrast of the kept fit, before and after save and load, has the same reason and `n_weightless`. ATT and ATC with `targeting_scheme="fold"` (review `paired.py`): 28 draws and not 27, the rescued one at index 0 equals a direct fit of that resample, and the other 27 equal the fits of the resamples whose folds hold every arm | the check does not reach replicates, R5 hides another failure or needs all of them to be of one kind, the rescue is undone, or a derived result drops the count |
| T4 | R3 for ATT and ATC, weighted and unweighted, with 2 and 3 arms, where the missing arm is and is not the one the target conditions on; two bad folds, both named; an arm of weight 1e-300 | the rule asks only for the target's own arms, or tests the share against 0 alone |
| T5 | R2 for ATE, ATT, ATC, PAR and a working model, against the fit of the positive rows on the same labels: estimate to 1e-7, and variance after the factor of section 2.1 to 1e-7 relative (1e-4 for the working model, whose logistic fits stop at a tolerance; [variance.py](probes/variance.py)). `inference` is equal, except for the working model, which stays withheld as on main, the update of the weightless fold is recorded as skipped with coefficient 0, the fold report is empty, the warning has the text above, and `summary()` and `to_frame()` run. The weights of the kept rows are unequal and the outcome model is wrong, so that every other update is nonzero | the covariate of the weightless fold reaches a mean, its score is solved, a variance reads it |
| T6 | R4 with the bad split in the second repeat only, under a learner that raises; a declared `selection_split`; and a `CTMLE` whose *outer* fold alone is weightless (`selection_folds=4` beside 5 outer folds) still fits | the check stays inside a draw, or reads the wrong split |
| T7 | null control: the design of `null_control.py` with 15 of its samples. By setting and target: `cv_evaluation=True` refuses every target when a fold is weightless; ATT refuses under either fold setting when a fold with weight lacks an arm; everything else fits with finite numbers. The test counts folds itself and expects 45 refusals (review `gate.py`), each with the class and the first words of the reason, since a later failure would also be an exception. An in-sample fit of each sample succeeds | the rule refuses too much or too little |

Edits to shared tests, to list in the PR body: the wording in `test_projection_fold_rank.py:904`. No threshold, floor or exemption changes. The trial patch passes the rest of that module, the bootstrap modules, `test_cv_targeting.py`, `test_cv_targeting_report.py`, `test_ctmle.py`, `test_learned_rule_stacked.py` and the `test_fold_evaluated_*` cluster and strata refusals (893 passed on rev 2's trial; rev 3 changed the bootstrap texts and R3's text and dropped R7, and the modules that they touch were run again). That one wording test failed.

The builder also runs both null controls and the review's `rule.py`, `allfail.py`, `later.py`, `reuse.py` and `change.py` on main and on the finished branch, and records the comparison in `progress.md`.

## 5. Studies

None. No estimate, standard error, analytic interval, label or decision rule changes for a fit that reports numbers today. The one finite number that can move is the bootstrap interval of a fold-targeted ATT or ATC with rows of weight 0. No study code under `tests/studies` combines `n_bootstrap` with a fold setting; only the support table names both (`support_cases.py`, `evidence/descriptions.py`). So no registered result can move, and a study draw that the build refuses would have been `nan` or an exception in its run. The reviews could not read every replicate table, and need not: R1, R2, R4, R5 and R6 act only when some row has weight 0, or when `retarget` gets new weights, and R3 only where main raises. A search of the 146 study modules that name a fold setting, a learned rule or C-TMLE found no design that gives a row weight 0. The builder confirms this once, by drawing one sample of every weighted design among them and checking that the smallest weight is above 0, and records the list in `progress.md`. No **Recorded before** row is needed. If a gated hash covers a touched module, declare the edit result-neutral in `tests/canonical/provenance-revisions.md`. CPU budget: 0.

## 6. Plots and assessment

Unchanged. The row adds no estimator, engine, target, option, status or support key. `BootstrapResult` gains one count. A fit under R5 has no bootstrap interval, and the bootstrap plot already refuses with `withheld_reason`. A fit under R2 has the empty fold report that a working model has since X333, and T5 draws its summary and frame. Every refit, sweep and refutation passes `_repeat_draws` or `retarget`, so it meets the same refusal. No entry in `KINDS` or the plot result matrix.

## 7. Docs

| page | change |
| --- | --- |
| `cv-tmle.md`, "The refusals a caller can meet" | rows for R1 and R3; the row on `msm=` names the new wording |
| `cv-tmle.md`, the `targeting_scheme="fold"` row of "Variations" | the fold report is omitted when a fold has no weight |
| `msm-projections.md:568-580` | the ATT sentence goes; the weightless fold points to `cv-tmle.md` |
| `collaborative-tmle.md` | R4 |
| `inference.md`, the bootstrap part, and the `BootstrapResult` docstring | R5 and `n_weightless` |
| `scope-and-refusals.md` | one row for the refusals |
| `base.py:515-520`, the `CVTargeting` docstring | "no units in the conditioning arm" goes, a fold without weight joins |
| `tmle.py`, the docstrings of `cv_evaluation`, `_fold_estimates` and `_average_over_folds` | the same |

No roadmap edit: X366 has no section there.

## 8. Order of work and dependencies

1. The helper, R1, R3 and R6 with T1, T2, T4 and T7. 2. R5 with T3. 3. R2 with T5. 4. R4 with T6. 5. Docs.

No row blocks this one. X385 and X356 also edit `tmle.py`, in other functions. One build session is enough.

## 9. Open questions

None for Eric. Dropping R7 leaves what a user sees as it is today. The choice in section 2.1 takes no right number away from a user, and averaging the remaining folds could be added later without breaking a fit that runs.
