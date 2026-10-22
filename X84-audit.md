# X84 audit: the cross-fitting fold leak outside AdaptiveIPTW and DR-TMLE (rev 2)

Status: reviewed (X84-audit-review.md: no blocker, no major; six minors fixed in rev 2). Owner: cloud m5s67b. Code read at cleverly-tmle main
cc213462 (after #390).

## 1. The pattern

`X21-red-cell-diagnosis.md` (plans branch `claude/project-thread-alognj`) found this defect in
AdaptiveIPTW, and `X83-plan.md` (branch `claude/project-thread-aatzp5`) measured it in DR-TMLE.
Under cross-fitting, fold `k`'s nuisance must be a function of the rows outside fold `k`. A
second-stage fit breaks that when it trains on the **pooled** out-of-fold arrays of an earlier
stage: row `j` outside fold `k` carries `eta^(-m)(j)`, `m = fold(j)`, and `eta^(-m)` was trained
on fold `k`. The same holds when a tilt covariate built from such a fit is carried back into
the training design. Both studies measured an `O(1/n)` bias of 0.1 to 0.4 SD at n = 2,000.

The audit question for each estimator: does any array that fold `k`'s held-out rows read come
from a fit whose **training inputs** (design or target) depend on fold `k`'s data, beyond a
finite set of pooled scalars of the CV-TMLE kind (Zheng and van der Laan 2010: fold-specific
initial fits, one pooled fluctuation parameter)?

| class | meaning | action |
| --- | --- | --- |
| L (leak) | a regression or learner trains on pooled out-of-fold arrays | fix with the fold-wise slab |
| P (pooled, harmless) | fold `k` reads fold `k`'s data only through pooled quantities that are either a fixed finite set of scalars (an `epsilon`, an MSM `beta`, a tuner, a threshold: the CV-TMLE structure) or statistics of the held-out treatment alone that enter only through a ratio times a conditionally mean-zero residual | none |
| F (fold-measurable) | every fit that fold `k` reads trains on fold `k`'s complement alone | none |

## 2. Method

1. Listed every call site of the fold-aware fitting helpers: `cross_fit_predictions`,
   `cross_fit_companion`, `fit_on_rows`, `_fit_arm_models`, `_fit_outcome_by_arm`
   (`grep -rn` over `src/`, 41 sites), every direct `.fit(` outside `learners/`, and every
   module that names folds (60 modules).
2. For each site, read what the design and the target are. A site is a first-stage fit when
   both come from the data (`W`, `A`, `Y`, the history, indicators). It is a second-stage fit
   when either comes from a fitted nuisance.
3. For each second-stage fit, read how its training rows get their inputs under `n_folds > 1`.
4. Matched each finding to the existing witness or mutation test that pins it.

## 3. Findings

### 3.1 Excluded (owned elsewhere)

| estimator | sites | owner |
| --- | --- | --- |
| `DRTMLE` reduced regressions `qr`, `gr1`, `gr2` (`reduced.py` `_pooled_column`, `_nested_column`; the alternation in `targeting.py`) | L | X83 |
| `TMLE._solve_reduction` (`tmle.py:4980`) | reached only by `DRTMLE` (the method raises for any other estimator that carries `reduced`) | X83 |
| guarded `DRTMLE` truncation curve (`sensitivity/positivity.py:1461`), retarget, refutation refits, `assessment.py` refits | refit the reduced regressions | X83 (listed in X83-plan section 4) |
| missing-outcome `DRTMLE` (`fit_missing_outcome_reduced`, five regressions, `_reduced_column(training=None)`) | pooled construction, but `drtmle.py:1238` refuses `cross_fit=True` with missing outcomes, so no cross-fitted fit reaches it | X83 (in-sample path only) |
| `AdaptiveIPTW` | not on main yet | X21 |

### 3.2 Every other estimator

| estimator | construction under `n_folds > 1` | class | witness on main |
| --- | --- | --- | --- |
| point `TMLE` (binary, continuous, multi-arm, strata, missing outcome, `intermediate=`, `outcome_by_arm`, `evaluation=`) | every nuisance is a first-stage `cross_fit_predictions`/`cross_fit_companion` fit on `W`, `A`, `Delta`, `Z`; one pooled fluctuation per target group (`fold` targeting: one per fold) | F + P | by construction (`_nuisance.py` `fit_nuisances`, `cross_fit_predictions`). `test_fold_policy_rules.py:388` and its control at `:402` pin the declared outcome scale (W4), not general nuisance locality. The composite missing-treatment route is in sample only: `composite.py:557-575` refuses `cross_fit=True` (X53, F19) |
| point `TMLE(msm=)` projection | `beta` is a finite-dimensional least-squares projection of the pooled targeted fit, alternated with the fluctuation (`targeting.py:693`) | P | by construction (`targeting.py:693`); no fold-locality test |
| `CTMLE` selector strategies (`greedy`, `ordered`, `discrete`, `lasso`, `learners`) | every candidate `g_S` is a first-stage fit of `A` on `W_S` per outer fold (`ctmle.py:3965-4005`); the search picks a stopping index and a covariate order, a discrete choice; each step fluctuates with one pooled `epsilon`. Selection CV is nested: each selection fold refits its nuisances on its training rows (`_fold_selector`, `_nested_folds`, `ctmle.py:4648-4741`) | P (discrete) | `test_ctmle.py:668`, `:705` (selection folds cross-fit without validation rows) |
| `CTMLE(strategy="derivative")` | the pair `(g, g+)` are first-stage fits; each outer fold picks its pair by inner CV on its training rows, and only the `glmnet` penalty grid is pooled (`default_penalty_grid` on all rows, `ctmle.py:3087`, `:3108-3112`); one update of `2K` pooled columns | P | `test_ctmle_derivative.py`, `test_ctmle_derivative_witness.py` |
| `CTMLE(strategy="oat")`, both designs | `_cross_fit_outcome_adaptive` (`ctmle.py:3370`): fold `v`'s `Qbar_v` is fitted on `train_v` and predicted on both sides, and `g_v(. | Qbar_v)` trains on `train_v` only. No pooled out-of-fold array enters a training design. The docstring records that the first implementation had this exact leak and was fixed | F | `test_ctmle.py:875` (validation outcomes cannot reach their own propensity, both designs); `test_outcome_adaptive_per_arm_extensions.py:985` |
| learned-rule value | each fold's rule reads `Qbar_v` from `train_v` (`interventions/learned.py`) | F | `test_learned_rule_fold_locality.py:30-53` with an all-row control |
| data-tuned caps (`population`, `fold_average`), point and longitudinal | tuners fit on `A` and the history, not on predictions; `population` reads `theta_n`, a fixed-dimension pooled tuner; the classifier route stacks `theta^(-k)` per fold | P | `test_mtp_tuned_caps.py:637`, `test_point_tuned_caps.py:520`, `test_mtp_joint_tuning.py:450` |
| `LTMLE` (end of study, survival, competing risks, repeated outcomes, policy and MTP nodes, `msm=`) | `_fit_regimen_crossfit` (`sequential.py:4281`): each fold runs the whole untargeted backward recursion on its training rows (`untargeted_fold_recursions`), so node `t - 1` of fold `k` regresses fold `k`'s own prediction at node `t`. The parent stitches and solves one pooled fluctuation per node. Díaz, Williams, Hoffman and Schenck (2023), Section 5.2. Any `n_folds > 1` dispatches there (`sequential.py:3816`) | F + P | `test_cross_fitted_longitudinal_msm.py:739` (T8) with mutation M2 at `:744`; `test_long_horizon_mutations.py:645`; `test_pooled_longitudinal_targeting.py` |
| `SDR` | training-fold recursion: fold `k` refits its own mechanism (`fit_fold_mechanisms`) and builds its training transforms from its own regressions (`sdr.py`) | F + P (see 3.3) | `test_sdr_construction.py:100` (stitched Step 2 is a different estimate), `:116` (training rows that read the out-of-fold mechanism move the estimate), `:128`, `:285` |
| `IPSI` | training-fold recursion with fold `k`'s own mechanism (`ipsi.py`) | F | `test_ipsi_construction.py:85` (longhand), `:123` (M9: stitched target is a different estimate) |
| hazard survival (`survival_model="hazard"`, per node and `hazard_pooling="pooled"`) | hazards and pooled censoring are first-stage fits; the stacked fit keeps a unit's fold at every node | F + P | `test_hazard_pooled.py:202` |
| classifier density ratio (MTP) | first-stage classifier on stacked observed and shifted rows, folds over units | F | `test_classifier_ratio_controls.py:195` (M-C1 control: folds over stacked rows leak) |
| `StructuralNestedMean` | `q_t` and every `m_{j,t}` are first-stage regressions of observed `Y` and observed products on `H_t` (`structural.py:686`); `Psi` is the target, solved from pooled residuals | F | by construction (`structural.py:682-725`); no estimator-level witness |
| `SequentialGComputation`, `SequentialIPW`, `ParametricGFormula` | in sample only | n/a | - |
| omitted-variable bound, second-order bias stack | fold `k`'s mechanism block trains on fold `k`'s training rows (`sensitivity/_second_order.py`, `_mechanism_stack.py`) | F | engine tests |
| Super Learner, L1 logistic, conditional densities | the learner is refitted inside each outer fold; its meta-learner and penalty CV read only that fold's training rows | F | - |

No estimator outside section 3.1 is in class L.

### 3.3 Pooled dependencies that remain (class P), and why they are not the leak

| dependence | where | why it is harmless at first order |
| --- | --- | --- |
| fluctuation `epsilon`, MSM `beta`, C-TMLE selected index | point and longitudinal targeting | a fixed finite set of pooled scalars: the CV-TMLE structure that the cross-fitted theorems use |
| `ratio_trim` threshold | one pooled quantile of the out-of-fold ratios (`architecture-invariants.md`, ratio trim) | one scalar per plan |
| continuous-node bin edges | quantiles of the dose over every row at risk, `n_bins = max(20, ceil(2 n^(1/3)))`, outer edges at the sample min and max (`learners/density.py:736-750`; recorded in the `sdr.py` module docstring). Not a finite set: the review's exact probe moved one fold-0 dose and moved fold 0's density at other fold-0 rows by up to 0.184 | they read the held-out **doses** only, never an outcome or a fitted array. The ratio multiplies a residual whose conditional mean given every `(A, H)` is zero, so an edge-induced ratio error enters only through its product with the outcome-regression error, a second-order term. On SDR the edges reach fold `k`'s training transforms, and so its earlier regressions, only through ratio times residual, which is still second order |
| `population` tuner `theta_n` | the cap map of a population-target tuned plan | fixed-dimension; its influence function is in the curve. A nonparametric `SupportBoundary` with this target is refused (`policy.py:1060`, `tuning.py:537`) |
| contrast case, refused: the outcome scaler under `q_bounds=None` | min and max of the observed outcomes | it reads held-out `Y`, so the mean-zero argument fails. Point TMLE (`tmle.py:2471`, `:2874`) and the longitudinal estimators (`estimator.py:6501`) refuse it under cross-fitting; `test_fold_policy_rules.py:388`/`:402` pin that |

### 3.4 One observation that is not a fold leak

The OAT construction trains `g_v` on **in-sample** predictions `Qbar_v(a, W_j)` at `train_v`'s
rows and predicts at **out-of-sample** ones on fold `v`. X83 rejected this "in-sample slab" for
DR-TMLE because, for an adaptive outcome learner, the two designs differ in distribution. It is
fold-measurable, so it is not the X84 defect. It is the construction of Benkeser, Cai and van der
Laan (2020), Appendix D. Intervals are admitted only for per-arm OAT with the two parametric
learners (`per_arm_parametric_support`, `ctmle.py:869`), from a stacked Z-estimator that includes
the generated-design term. Shared OAT, and per-arm OAT with any other learner, take the
`generated_design_plugin` status (`ctmle.py:2001-2050`), and F19 holds the generated-design term. Recorded for
the reviewer to judge whether it belongs in F19's text; no X84 change is proposed.

## 4. Conclusion and proposed plan

1. No estimator outside AdaptiveIPTW (X21) and DR-TMLE (X83) fits a nuisance or secondary
   regression on pooled cross-fitted predictions. Each fold-measurable construction already has
   a witness or mutation test on main (section 3.2).
2. So X84 changes no estimator and moves no registered study. No study runs and no runner
   thread are needed.
3. X84 closes with this audit merged into the plans repo and the TRACKER row marked done. If the
   review finds a class L site, this plan is revised with a fix and its studies.
