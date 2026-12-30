# X366 plan: a validation fold of weight 0

Rev 1, 2026-12-30

Base: cleverly-tmle `3447345d`. `tmle:N` is `src/cleverly/estimators/tmle.py:N` there. The scripts are in [probes/](probes/); run each from the root of a cleverly-tmle checkout. [trial.patch](probes/trial.patch) is a trial of the rule on that commit. It is evidence, not the build: it has no tests or docs.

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

1. **R1. A fold average that is the estimate is refused.** With `cv_evaluation=True`, a weightless fold in any draw raises `DataError` before any learner. So does a cross-fitted learned rule under either report.
2. **R2. A fold average that is a side report is left out.** With `targeting_scheme="fold"` and `cv_evaluation=False` the estimate stays, the fold report is omitted for every target, and a warning says why. ATT and ATC then fit.
3. **R3. ATT and ATC with an arm missing from a fold are refused.** With `cv_evaluation=True` or `targeting_scheme="fold"`, a fold that has weight but none in some arm raises `DataError` before any learner. Main raises `ValueError: arm_fractions must lie in (0, 1)` after the nuisance fits, with and without weights.
4. **R4. `CTMLE` with a weightless selection fold is refused** before any learner.

**Changes for a user.** No finite number changes: every fit that is newly refused gives `nan` or an exception on main. One refusal replaces them, and one kind of fit (ATT and ATC under R2) starts to work.

**Out of scope.** A fold with little weight but not none keeps its `1/V` share. The random split still ignores the weights: dealing the rows of positive weight evenly would make the case rare, but it would change the split of every weighted fit. When only one fold has weight, a default fit fails inside the learner ("Sample weights must contain at least one non-zero number"); that is loud and stays.

## 2. Theory

The estimand, identification, influence curve and remainder are unchanged. **Linear-remainder verdict: not affected.** No reduced regression is fitted.

### 2.1 Why the average is refused

The fold-evaluated estimate is $V^{-1}\sum_v\hat\psi_v$, with $\hat\psi_v$ the weighted plug-in on the rows of fold $v$. A weightless fold has no $\hat\psi_v$: it is 0/0. The average over $V$ folds that the caller asked for does not exist. Two repairs are possible.

| repair | for | against |
| --- | --- | --- |
| average the $V^+<V$ folds that have weight | it is exactly the $V^+$-fold CV-TMLE of the rows of positive weight | the caller gets fewer folds than requested, and very uneven ones, each at $1/V^+$. For a learned rule the target itself changes, since it averages the values of the $V$ rules. The number of folds becomes random, so bootstrap replicates estimate with different fold counts |
| refuse (chosen) | the remedy is free: without the rows of weight 0, the same data give $V$ full folds. Every other fold average in the library already refuses this: the longitudinal and tuned-policy averages (`crossfit.py:536`), baseline strata (`_strata.py:758`), and clusters (`tmle:8901`) | the caller must act once |

**The remedy loses nothing.** A row of weight 0 enters no weighted mean, no score and no learner that honours `sample_weight`. [oracle.py](probes/oracle.py) fits the same labels with and without those rows. Under both targeting schemes the ATE, ATT, ATC, PAR and natural-course mean differ by at most 5e-9. The standard errors differ by at most 1e-4, because the centred variance of a pooled report counts the rows of weight 0 in its $n/(n-1)$; that convention is not this row's.

### 2.2 Why the side report is omitted, not averaged over the other folds

The estimate of a fold-targeted fit does not read the fold report (the oracle above confirms it), so refusing the fit would take away a right number. The report itself follows R1's reason: one of its terms does not exist. X333 already omits it for a working model, and `_average_over_folds` omits a target that any fold cannot evaluate. One rule then holds: *the fold report exists when every fold has an estimate*.

### 2.3 Why R3 refuses

The ATT covariate of fold $v$ divides by the arm shares of fold $v$ (`tmle:10928-10941`). An absent arm makes one of them 0, so the fold has no ATT score. `_required_arm_fractions` (`fluctuation/submodel.py:1279`) needs every share inside (0, 1), so **every** arm of the data is required, also with three or more arms. Leaving the fold at its initial fit would be a new estimator with an unsolved score. `msm-projections.md:575` says today that the fold report leaves such an ATT out; the fit in fact fails, so the sentence goes.

### 2.4 Why R4 refuses

The selection risk adds a loss, where a weightless fold adds 0, and a penalty on the pooled curve that counts rows. The curve of that fold is 0/0, and counting its rows or not gives two different penalties. The remedy is again free. The survival C-TMLE scores weighted sums only and runs ([survival_ctmle.py](probes/survival_ctmle.py)), so it is untouched.

## 2a. Four questions

1. **Can it work at all?** Yes. The cheapest check that could fail was whether the estimate of a fold-targeted fit is right on main, since otherwise R2 would keep a wrong number. It is (section 2.1). The trial patch then turned every row of the table in section 1 into the stated outcome.
2. **Which routes reach the code?**

| route | verdict |
| --- | --- |
| folds: generated, `split_plan=`, frozen refit folds | covered: one check in `_repeat_draws`, which every path that draws or receives folds passes. T1 |
| `repeats=` | covered: every draw is checked, and the message names the repeat. T1 |
| `cross_fit=False` | untouched: single folds are skipped. T7 |
| clusters | untouched for a weightless fold: `_preflight_cluster_validation_folds` refuses fewer than 2 clusters with weight first. R3 is covered. T1, T4 |
| baseline strata | untouched: `refuse_empty_stratum_folds` runs first and keeps its text. T1 |
| bootstrap | covered: a replicate with such a fold fails and is counted (`n_failed` 2 of 60 in `boot.py`, where main reports 0 and two `nan` draws). T3 |
| `retarget`, sweeps that change the weights | covered: the same check beside the cluster refusal at `tmle:9984`. T2 |
| natural-course mean alone (observed law) | covered under `cv_evaluation=True`; untouched under fold targeting, which has no update and no fold report there. T1 |
| working models | covered: R2 keeps X333's omission, with one wording. `cv_evaluation=True` refuses them already. T5 |
| tilt, omitted-variable and missingness analyses | untouched: they read the folds of a fold-evaluated fit, which now cannot hold a weightless fold |
| learned rule, stacked report | covered by R1. The stacked value itself exists (that fold's weight is 0), but the record holds one value per rule, and the omitted-variable bound reads each fold's scale: a trial that let the fit run stopped there with a bare `AssertionError` |
| `DRTMLE`, `AdaptiveIPTW`, EP learner, Riesz, two-phase | untouched: they refuse both settings, or read pooled sums. `DRTMLE`, `AdaptiveIPTW` and a `CTMLE` whose outer fold alone is weightless run and give finite numbers |
| `LTMLE`, `SDR` fold averages | untouched: refused by `_check_validation_mass` |

3. **Which input would break the rule?** One row of weight 1e-300 in a fold: it counts as weight, as in the strata check (sum above 0). A fold with weight only on rows without an observed outcome: it has a plug-in, so it is not weightless; its update has no row to solve, which is main's behaviour and not changed here. A fold with one row: kept, at $1/V$.
4. **What ends the row?** A fit that main reports with finite numbers and the patch refuses. [null_control.py](probes/null_control.py) looked for one: 60 seeded samples of 60 rows, a fifth or two thirds of them at weight 0, 8 folds, both schemes, both reports, and ATE, ATT, PAR and the natural-course mean. Of 960 fits, 780 gave the same finite numbers to the last bit, and the 180 refused ones were `nan` (48) or an exception (132) on main. If the build finds one, R1 or R3 is narrowed to exclude it, and the plan returns for review.

## 3. Code

| place | change |
| --- | --- |
| `tmle.py`, new function `weightless_folds(weights, folds, repeat=None)` beside `_fold_centring` (`tmle:13054`) | `{fold: "validation fold 1 [of repeat 0] holds no row of positive weight"}` |
| `tmle.py`, new method `_refuse_folds_without_a_value(data, estimands, folds)` | R1 and R3. It returns at once without cross-fitting, and when neither a fold setting nor a learned rule is on. Single draws are skipped |
| `_repeat_draws` (`tmle:8722`) | calls it right after `refuse_empty_stratum_folds` |
| `_retarget_detailed` (`tmle:9938`) | calls it after the cluster refusal, with `(nuisance.folds,)` |
| `_submodel` (`tmle:10936`) | a weightless fold takes `restrict(submodel, test)`: no arm share exists there, and no weighted mean reads those rows |
| the report loop (`tmle:10327-10330`) | without a model, `left_out = weightless_folds(...)`; with one, as now |
| `_average_over_folds` (`tmle:13235`) | the ending of the warning, below |
| `ctmle.py:3436`, `_preflight_selection_folds` | R4, before the support checks |
| `_validation_weights` (`tmle:11136`), `_strata.py:876` | keep their `ValueError`, as an invariant no fit reaches |

`folds_without_projection` keeps its own clause for a weightless fold, and builds it through the same helper.

**Texts.** Each names every fold concerned.

| case | text |
| --- | --- |
| R1, `cv_evaluation=True` | "cv_evaluation=True averages one estimate from every validation fold, and validation fold 1 holds no row of positive weight. Drop the rows of weight 0 before the fit, or use fewer folds (n_folds=)." |
| R1, learned rule | "a cross-fitted learned rule reports the value of the rule of every fold, and …", with the same ending. It does not offer the stacked report, which needs the same |
| R3 | "cv_evaluation=True reads the arm shares of every validation fold for att, and validation fold 1 holds no row of positive weight in arm(s) [1]. Use fewer folds (n_folds=), leave out att, or use the pooled update and the stacked report (targeting_scheme="pooled", cv_evaluation=False)." The first words name the setting that applies. "of positive weight" is left out on an unweighted fit |
| R4 | "C-TMLE scores its candidates in every selection fold, and selection fold 1 holds no row of positive weight. Drop the rows of weight 0 before the fit, or use fewer selection folds (selection_folds=)." |
| R2 | "'ate' is omitted from the fold-evaluated report: validation fold 1 holds no row of positive weight, so that fold gives no usable estimate. The reported estimate reads every row and does not use the estimate of a single fold." |

R2's ending replaces "gives no reliable coefficients … does not use the coefficients of a single fold" for working models too, so that one sentence serves both causes.

## 4. Tests

New module `tests/unit/test_weightless_fold.py`, on 300 rows with fixed fold labels, linear learners and declared bounds.

| test | checks | fails when |
| --- | --- | --- |
| T1 | R1 for ATE, ATT, PAR, the natural-course mean and a learned rule, under both schemes, with a supplied plan and with `repeats=3` where only the last draw has the fold. A learner that raises when fitted proves the refusal comes first. Clusters and strata keep their own refusals | the check moves behind a learner, or reads the first draw only |
| T2 | `retarget` with weights that empty one fold refuses under both schemes | the second call is removed |
| T3 | a bootstrap in which some replicates have such a fold: `n_failed` equals the count of those replicates, found by redrawing them, and no draw is `nan` | the check does not reach replicates |
| T4 | R3 for ATT and ATC, weighted and unweighted, with 2 and 3 arms, where the missing arm is and is not the one the target conditions on | the rule asks only for the target's own arms |
| T5 | R2: for ATE, ATT, ATC, PAR and a working model, the estimate equals the fit of the positive rows on the same labels to 1e-7, the fold report is empty, the warning has the text above, and `summary()` and `to_frame()` run. The weights of the kept rows are unequal, and the outcome model is wrong, so that every update is nonzero | the covariate of the weightless fold reaches a mean, or its score is not skipped |
| T6 | R4, and a `CTMLE` whose *outer* fold alone is weightless (`selection_folds=4` beside 5 outer folds) still fits | the refusal reads the wrong split |
| T7 | null control: the design of `null_control.py` with 15 of its samples. The fit refuses exactly those where a weightless fold or an absent arm exists, found by a separate count in the test, and every other fit returns finite numbers | the rule refuses too much or too little |

Edits to shared tests, to list in the PR body: the wording in `test_projection_fold_rank.py:904`. No threshold, floor or exemption changes. The trial patch passes the rest of that module, `test_cv_targeting.py`, `test_ctmle.py`, `test_learned_rule_stacked.py` and `test_fold_evaluated_cluster_refusal.py`.

The builder also runs `null_control.py` on main and on the finished branch, and records the comparison in `progress.md`.

## 5. Studies

None. No estimate, standard error, interval, label or decision rule changes for a fit that reports numbers today, so no registered result can move: a study draw that the patch refuses would have been `nan` or an exception in its run. No **Recorded before** row is needed. If a gated hash covers a touched module, declare the edit result-neutral in `tests/canonical/provenance-revisions.md`. CPU budget: 0.

## 6. Plots and assessment

Unchanged. The row adds no estimator, engine, target, option, status or support key. A fit under R2 has the empty fold report that a working model has since X333, and T5 draws its summary and frame. Every refit, sweep and refutation passes `_repeat_draws` or `retarget`, so it meets the same refusal. No entry in `KINDS` or the plot result matrix.

## 7. Docs

| page | change |
| --- | --- |
| `cv-tmle.md`, "The refusals a caller can meet" | rows for R1 and R3; the row on `msm=` names the new wording |
| `cv-tmle.md`, the `targeting_scheme="fold"` row of "Variations" | the fold report is omitted when a fold has no weight |
| `msm-projections.md:568-580` | the ATT sentence goes; the weightless fold points to `cv-tmle.md` |
| `collaborative-tmle.md` | R4 |
| `scope-and-refusals.md` | one row for the refusals |
| `base.py:515-520`, the `CVTargeting` docstring | "no units in the conditioning arm" goes, a fold without weight joins |
| `tmle.py`, the docstrings of `cv_evaluation`, `_fold_estimates` and `_average_over_folds` | the same |

No roadmap edit: X366 has no section there.

## 8. Order of work and dependencies

1. The helper, R1 and R3 with T1 to T4 and T7. 2. R2 with T5. 3. R4 with T6. 4. Docs.

No row blocks this one. X385 and X356 also edit `tmle.py`, in other functions. One build session is enough.

## 9. Open questions

None for Eric. The choice in section 2.1 takes no number away from a user, and averaging the remaining folds could be added later without breaking a fit that runs.
