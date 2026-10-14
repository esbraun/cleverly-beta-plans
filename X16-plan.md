# X16 plan: C-TMLE candidate sequences (rev 2.2)

Rev 2.2 (2026-10-14) answers the pre-queue design review `reviews/x16/design-review.md` (verdict
"needs replanning"; B1, B2, S1-S5, N1-N3). It replaces sections 3.4 and 3.5: two calibrated
primary laws with a misspecified outcome GLM, an instrument and a late confounder; replay gates on
what R and the package compute identically; a new outcome-correct law with a bias witness;
both-wrong controls on the strategies under test; and a pass-probability and power table. Checklist
steps 5, 6, 7 and 8 and risks R2, R4, R6 and R7 change with it. The disposition is at the end. The
calibration scripts are disposable and outside both repositories. Their numbers are quoted in
3.4.1 and 3.4.3, and the declaration step reproduces them on the record's own pilot stream.

Rev 2.1 (2026-10-12) folds in the linear-remainder plan screen: checklist 9 gains the F18
reopening condition, and the orchestrator note at the end records the screen's verdict.

Rev 2 adopts `X16-plan-review.md` (19 findings) and the orchestrator decisions of 2026-10-06. Rev 1
is saved as `_x16_plan_rev1.md`. The review disposition and the decisions are at the end.

Row: main-roadmap priority 1.12, details `#x16-c-tmle-candidate-sequences` (`docs/roadmap.md` at
`58bdf635`: grid row 76, section lines 425-444; future-investigations grid 95-130; F18 at
1096-1178; Red-cell owners 204-260). Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x16`,
branch `agent/beta-x16`, at `58bdf635`. **Implementation starts after X17 and X29 merge**
(checklist step 0). X17 rewrites the OAT status machinery in the same file (`ctmle.py`:
`_validate_ctmle_settings`, `_inference_status`, the module docstring), so X16 branches its edits
from the post-X17 file.

Local files in this folder (none committed):

| file | content |
| --- | --- |
| `_x16_ctmle_src/` | `ctmle` 0.1.2 sources at `18de559` (`gh api`): `ctmle_glmnet.R`, `functions_glmnet.R`, `ctmle_general.R`, `functions_general.R`, `build_gn_seq.R`, `ctmle_discrete.R`, `functions_discrete.R`, `functions.R`, `README.md`, `DESCRIPTION` |
| `_x16_src/1706.10029.txt` | Ju, Wyss, Franklin, Schneeweiss, Häggström, van der Laan, C-LASSO preprint (arXiv:1706.10029v1) |
| `_x16_src/1804.00102.txt` | Ju, Chambaz, van der Laan, continuously indexed C-TMLE (arXiv:1804.00102) |
| `_x16_src/1703.02237.txt` | Ju, Gruber et al., scalable C-TMLE preprint (arXiv:1703.02237) |
| `_x16_src/1707.05861.txt` | Ju, Schwab, van der Laan, propensity truncation preprint (arXiv:1707.05861v1) |
| `_x16_src/vdlg2010.txt` | van der Laan and Gruber (2010), PMC2898626, text |

The locators below were read first-hand in these files. PDF page numbers are preprint pages. Step 7
checks each one against the published version (finding 13).

---

## 1. Scope, contract, definition of done

### 1.1 What ships today

`CTMLE` (`src/cleverly/estimators/ctmle.py`) builds candidates from covariate sets only:

| strategy | path | construction rule (`_Selector`) |
| --- | --- | --- |
| `greedy` | forward stepwise from intercept-only to all covariates | `_forward_path`: every candidate fluctuates `base_fit`; `base_fit` moves to the current targeted fit only when no addition improves (`stepped`) |
| `ordered` | the same rule over a fixed order (`ordering=`, or `preorder="logistic"`/`"partial_correlation"`, Ju et al. 2019 Algorithms 2 and 3) | `_forward_path` with `order` |
| `discrete` | an explicit list of covariate sets | `_discrete_path`: every candidate fluctuates the initial fit once |
| `oat` | no path (X17) | n/a |

`_Selector.cross_validate` chooses the stopping index (random selection folds, nested inner folds,
pooled penalty). Every selector fit takes `working_mechanism_plugin` (F18), except a `discrete` fit
that declares one full candidate (X18 part j). The pinned `ctmle` 0.1.2 has two candidate sources
that `cleverly` lacks: a lasso penalty path (`ctmleGlmnet`) and a declared sequence of propensity
estimators (`build_gn_seq` + `ctmleGeneral`). Both use a different construction rule (1.3).

### 1.2 What this row adds

| part | API | candidates | construction | final step |
| --- | --- | --- | --- | --- |
| (a) lasso path | `CTMLE(strategy="lasso", lambdas=None)` | the L1-penalized logistic mechanism at each penalty of a strictly decreasing grid (1.2.1) | the indexed rule (1.3, 2.3) | the C-TMLE1 step (1.3) |
| (b) declared candidates | `CTMLE(strategy="learners", treatment_candidates=[...], selection_split=None)` | each declared entry in the declared order (least to most adaptive), then `treatment_learner` on all covariates as the terminal candidate. An entry is an unfitted learner, or a `PropensityArrays(full=..., cv=...)` pair (1.2.2) | the indexed rule | none (`ctmleGeneral` has none) |
| (c) declared selection split | `selection_split=` on every selector strategy | n/a. Fold labels `0..V-1`, one for each row, used in place of the random selection split | unchanged | n/a |

Both (a) and (b) are selector strategies. They join `CTMLE_SELECTOR_STRATEGIES`, take
`working_mechanism_plugin`, report point estimates, the path and the plug-in diagnostic, and refuse
`ci`, `pvalue`, `std_error`, contrasts, bands, E-values, `variable_importance` and
`tipping_gamma(use_ci=True)` exactly as the shipped selectors do. One declared fit selects nothing
and takes the TMLE status (1.2.3). The compositions that the shipped selectors accept are accepted:

- in sample and cross-fitted;
- `K >= 2` arms and every `ctmle_estimand`;
- fixed weights and in-sample missing outcomes;
- `delta=` in sample;
- `repeats=`, and `n_bootstrap=` as a diagnostic;
- the `random_common_cause` refit.

Array candidates and `selection_split=` narrow this list (1.2.2). The compositions that the shipped
selectors refuse stay refused with the same message: `id=`, `targeting_scheme="fold"`,
`cv_evaluation=True`, `learned_rule=`, a continuous dose, `att`/`atc`, cross-fitted arm-indexed
missing outcomes, and stratified selection folds.

#### 1.2.1 The lasso candidates

- **Objective (binary).** The `glmnet` binomial objective,
  `(1/sum w) sum_i w_i loss(a_i, b0 + x~_i b) + lambda ||b||_1`. Here `x~` is the covariates
  standardized with the weighted mean and the weighted population SD (denominator `sum w`). The
  intercept is not penalized, and the weights are normalized to mean 1. Standardization is
  recomputed on each training set, as `glmnet` recomputes it. The grid stays fixed.
- **Objective (`K > 2`).** The `glmnet` multinomial objective with
  `type.multinomial="ungrouped"`. It uses the symmetric parameterization: `K` coefficient vectors,
  the L1 penalty on all of them, and per-variable recentring, which leaves predictions unchanged.
  Only predictions are compared, never coefficients. At penalty 0 the symmetric form is not
  identified. The penalty-0 candidate is the reference-coded unpenalized multinomial MLE, which is
  identified and has the same predictions. A reference-coded `K - 1` lasso is a different estimator
  and is not used.
- **Default grid (`lambdas=None`).** This is `glmnet`'s default rule, without early stopping.
  - `lambda_max = max_j |sum_i w_i x~_ij (a_i - abar_w)| / sum_i w_i`. At `K` arms it is the
    maximum over `j` and arm `k` of the same expression with `1{A=k} - pbar_k`.
  - 100 log-spaced values run down to `lambda_max * ratio`, with `ratio = 1e-4` when `n >= p` and
    `1e-2` otherwise. Then penalty 0 is appended.
  - The grid reads treatment and covariates only. It is fixed once on the analysis sample before
    any split. Every layer reuses it: outer folds, selection folds and inner folds. `ctmleGlmnet`
    reuses its `lambdas` in the same way.
  - The first candidate is the intercept-only mechanism. A short circuit makes this exact: when
    every `|gradient_j| <= lambda` at the null fit, the solver returns `_intercept_propensity`'s
    proportions. The last candidate is the unpenalized main-terms logistic on every covariate.
- **User grid (`lambdas=`).** It is finite, non-negative and strictly decreasing. Penalty 0 is
  allowed only as the last value. A user grid gets no automatic append, which matches R's
  `lambdas` (finding 9). The docs give a public recipe for starting at a cross-validated penalty:
  `StandardScaler` + `LogisticRegressionCV(penalty="l1", solver="saga")`, with
  `lambda = 1/(C n)`. Do not use liblinear, which penalizes the intercept. The fast tier runs the
  recipe.
- **Separation.** If any penalty fails to converge in any layer, the fit raises an error. The
  message names the layer (outer fold, selection fold, inner fold) and the penalty, and suggests a
  grid that ends above 0 (2.4).
- **Solver contract (finding 1).** Use coordinate descent with a Newton polish on the active set,
  warm-started along the grid. The KKT residual must be `<= 1e-10` on the stated objective at every
  penalty. L1 logistic is not acceptable as the contract solver when it is L-BFGS-B on the split
  form.

#### 1.2.2 Declared candidates and the declared split

- **Learner entries.** An unfitted learner, or any value that `resolve_learner` accepts other than
  `None`. The package fits it on all covariates (a `Pipeline` may select columns), on exactly the
  rows a covariate-set candidate uses:
  - the outer folds, when the fit is cross-fitted;
  - in each selection fold, inner out-of-fold fits for the training rows, and one full-training
    fit for the validation rows.
- **Array entries (orchestrator decision; R parity).** A public frozen dataclass
  `PropensityArrays(full, cv)`, exported from `cleverly.estimators`. Its semantics are those of
  `ctmleGeneral`'s `gn_candidates` and `gn_candidates_cv` (`R/ctmle_general.R`; `R/build_gn_seq.R`
  lines 80-86).
  - Shape: each array holds `n` rows of probabilities over the arms, in arm order. At two arms, a
    vector of `P(A = 1)` is accepted.
  - The full-sample path uses `full`.
  - Inside selection fold `v`, both the training rows and the validation rows use `cv`, as R does
    (`functions_general.R` lines 40-50, 180-190).
  - Requirements: `selection_split=` (the split `cv` was fitted under), `cross_fit=False`,
    `repeats=1`, `n_bootstrap=0`, and no refutation refit. A lone array, without its `cv` pair, is
    refused (2.4).
  - Documented honesty limit: each training-row prediction in `cv` came from a fit that used the
    validation fold's `(A, W)`, never its `Y`, as in R. This is a declared exception to the selector
    invariant "a selection-validation observation contributes to no nuisance fit used to score it".
    The package cannot check that `cv` respects `selection_split`, so the docs require it.
- **`selection_split=`.** It is valid on every selector strategy. It replaces the random selection
  split, and it is recorded in `CTMLESelection.folds` with an origin that marks it as declared.
  - It refuses `repeats > 1`, because repeats redraw the split.
  - It refuses `n_bootstrap > 0`, because a resample changes the rows.
  - It refuses a non-default `selection_folds=`.
  - It refuses `strategy="oat"`.
  - The shipped preflight checks it like a random split.
  - Default `None` keeps every fit bit-identical.

#### 1.2.3 Selection state and the one admitted fit

- **New `CTMLESelection` fields.** These are documented under `Parameters` in the `name : type`
  form (finding 15).
  - `labels: tuple[str, ...]`, for example `"lambda=0.0123"`, `"lambda=0"`,
    `"LogisticRegression[2]"` or `"arrays[1]"`.
  - `final: int | None`: the final-step candidate, or `None` when no final step ran.
  - `path[k]` holds the covariates with a nonzero coefficient in at least one fit that produced
    candidate `k` on the analysis sample (lasso). For learners and arrays it holds every covariate.
- **`selected` and `final` (finding 15).** `selected` is the cross-validated index. The reported
  mechanism index is `reported = final if final is not None else selected`. These read `reported`:
  `selected_covariates`, `dropped`, `treatment_features`, `treatment_risk_selected`, the
  "selected g" footer of `summary()` and `nuisance.treatment_covariates`. `to_frame()` gets two
  boolean columns, `selected` and `final`. `describe()` reads "C-TMLE lasso selected candidate 7 of
  21 for ate; the final step used candidate 9" when there is a final step.
- **Monotonicity diagnostic (finding 17).** `summary()` reports whether `treatment_risk`
  decreases along the declared order. `ctmleGeneral` requires this order. The fit does not refuse
  when it fails.
- **Admitted fit (finding 17, generous rule).** A `learners` fit with an empty declared list has
  the path `[treatment_learner on all covariates]`. It selects nothing, and it is the X18 (j) fit.
  The declaration key `declares_full_adjustment_only` widens to `declares_no_selection(strategy,
  candidates, treatment_candidates, covariate_names)`, which reads the declaration only. The fit
  takes the TMLE status. The OVB guard (`sensitivity/omitted_variable.py:347`) uses the new key. A
  single declared entry, learner or arrays, still gives two candidates, so the fit selects and keeps
  the plug-in status.

### 1.3 Contract: base results and exact locators

| item | content | locator |
| --- | --- | --- |
| general template | candidates `g_n,delta` over an index set, ordered by empirical fit `d(delta) = P_n L1(g_n,delta)`; the most adaptive end is consistent for `g0`; a TMLE per candidate; cross-validation selects the index | van der Laan and Gruber (2010), Section 2.4, "A template for collaborative targeted MLEs" and its last paragraph, "Cross-validation to select number of iterations k" (PMC2898626) |
| ordering requirement | "empirical losses of `Qbar_n,k` and `g_n,k` are decreasing in k", and the last candidate is consistent | Ju, Gruber et al. (2019), Section 4.1, Algorithm 1, step 2 (preprint PDF pp. 5-6). `ctmleGeneral` docs; `build_gn_seq` docs |
| indexed construction rule | from the current initial `Q^k`, fluctuate with every remaining candidate and take the smallest criterion. Store every skipped candidate between the previous accepted index and this one as a fluctuation of `Q^k`. The accepted candidate's targeted fit becomes the next initial. Drop every candidate up to and including it | C-LASSO Appendix A, Algorithm 1, steps 5-12 (PDF p. 23). `R/functions_general.R`: argmin line 81, jump line 124, stop line 129. `R/functions_glmnet.R`: argmin line 184, jump line 253, stop line 256 |
| construction criterion and stop | `ctmle` scores each try by loss + `var(D*) * n_train / n` (`functions_glmnet.R:172`). It stops when the best try does not improve the best score so far, and the remaining candidates then fluctuate the last initial. The package uses its selection `risk` (loss, plus `tr(Cov D*) + n mean(D*)^2` with `penalty=True`). Both variances use `n - 1` (`functions.R:46`; `ddof=1`). On the full sample the penalties agree up to `n mean(D*)^2`, which is about 0 because the two-column fluctuation solves both arm equations. Inside CV folds R carries the factor `n_train/n` and the package does not (declared difference). With `penalty=False` no try can exceed the current initial's loss, so the stop never binds, which is Algorithm 1 as printed | `R/functions_general.R` lines 60-75, 96-129 |
| C-TMLE1 final step (lasso only) | after the CV picks `lambda_ctmle`, fluctuate the selected candidate's **targeted** fit with each `g_lambda`, `lambda < lambda_ctmle`. Report the one with the smallest **unpenalized** empirical loss, under `penalty=True` too. With no smaller penalty, report the selected candidate. The paper fluctuates the selected candidate's **initial** fit (Algorithm 1 steps 14-15). R and the package fluctuate its targeted fit (finding 12) | C-LASSO Section 4.2 (PDF pp. 7-8), Appendix A Algorithm 1 steps 13-16 (p. 23); `R/ctmle_glmnet.R` lines 265 (`Qstar_best`), 270, 283-325 (`finalTMLE`, offset line 291), 364. The package uses the estimator's own loss. R uses the binomial `-logLik(glm)`, which rounds a fractional outcome (declared difference for continuous outcomes) |
| lasso candidate | `beta_lambda = argmin (1/n) sum L(A_i, logit(beta W_i)) + lambda ||beta||_1` | C-LASSO Section 4.2 display (PDF p. 7); Ju, Chambaz and van der Laan (2018), Section 4.1 steps 1-2 (PDF p. 16); the `glmnet` objective of 1.2.1 |
| declared candidates | a SuperLearner library ordered by complexity, with the CV column from fold fits and the full column from the whole data | `R/build_gn_seq.R`; `R/ctmle_general.R`; `ctmle` README "Advanced topic: the general template of C-TMLE". Ju, Schwab and van der Laan (2019), Section 3.3.2, Algorithm 2 (PDF pp. 10-11), uses the same template over truncation levels |
| answer to the roadmap's fold question | a learner is fitted on exactly the rows a covariate-set candidate uses. An array pair is the `ctmleGeneral` input under a declared split. It carries the documented `(A, W)` exception of 1.2.2 | `collaborative-tmle.md` "Selection folds are separate from nuisance cross-fitting" |
| why no interval (F18 kept; finding 13) | Ju, Chambaz and van der Laan (2018), Theorem 1 (PDF p. 6) and Corollary 4 (Section 3.6, p. 15), give the influence function `D*(Q1, G0) + Delta(P1)` for their LASSO-C-TMLE, under B1-B5 and C1-C4. Lemma 2 (p. 6) gives `Delta(P1) = 0` when the outcome regression is consistent and the product rate holds. The paper gives no estimator of `Delta(P1)` otherwise. Section 5.3 (p. 20) estimates the variance with the empirical variance of `D*` and anticipates, without showing it, that this is conservative. Section 5.4 (p. 21) reports that those intervals "fail to provide the wished coverage except when sample size n is large". The package's construction lies outside Corollary 4's conditions: a discrete grid and not a continuum index (C1 needs a twice-differentiable path), the package stop rule and index rule and not B1-B5, and the final step. C-LASSO Section 4.2 asserts asymptotic linearity by citation, with no theorem. No source covers declared candidates. Both parts keep `working_mechanism_plugin`, and the brief forbids a new data-adaptive-selection proof | F18 row "Ju et al. (2018)" (checklist 9) |

Multi-arm, weights, cross-fitting and missing outcomes: the template (Section 2.4) is stated for any
index set of candidate mechanisms. The shipped joint multi-arm selector, weighted loss, nested folds
and response-mechanism handling are reused unchanged. Only point estimates and diagnostics are
reported, so no limit theorem is needed, and no natural-extension verdict row is added. The
multinomial lasso has no comparator. R `glmnet` pins its solver (3.2).

### 1.4 Parity table

`ctmle` 0.1.2 at `18de559`, and archived `ctmle3` 0.1.0 at `a4ea77b`:

| comparator feature | cleverly after X16 | status |
| --- | --- | --- |
| `ctmleDiscrete(preOrder=FALSE)` greedy | `strategy="greedy"` | shipped |
| `ctmleDiscrete(preOrder=TRUE, order=)` | `strategy="ordered", ordering=` | shipped |
| logistic and partial-correlation pre-orders (paper Algorithms 2 and 3; `ctmle` needs `order=`) | `preorder=` | shipped, beyond `ctmle` |
| explicit covariate-set candidates | `strategy="discrete", candidates=` | shipped. The module docstring's "the analogue of `ctmleDiscrete` / `ctmleGlmnet`" is corrected |
| `ctmleGlmnet(ctmletype=1, lambdas=)` | `strategy="lasso", lambdas=` (default grid, final step) | X16 (a) |
| `build_gn_seq(SL.library, folds)` + `ctmleGeneral(ctmletype=1, gn_candidates, gn_candidates_cv, folds)` | `strategy="learners"` with learners, or with `PropensityArrays` and `selection_split=` | X16 (b), (c) |
| user `folds=` in `ctmleDiscrete`/`ctmleGlmnet` | `selection_split=` | X16 (c) |
| `ctmleGlmnet`/`ctmleGeneral(ctmletype=3)`: C-TMLE0 / LASSO-PSEUDO-C-TMLE | none | out of X16. The published algorithm uses standard steps, so it gets new beta row **X30** right after X16 (5, Q1) |
| `ctmleGlmnet(ctmletype=2)` | none | out of X16. No published algorithm, so it goes to future investigation **F29** (5, Q1) |
| `Wg=` (separate propensity covariates) | none | X22 part (h) (Q2, accepted) |
| `patience=` | none | X22 (g), open |
| `stopFactor=` | the stop rule | not needed: it binds only when the best try is worse than the best score, where the stop rule already ends construction |
| `like_type`, `PEN`, `gbound`, `fluctuation`, `V` | `loss`, `penalty` (published penalty, not R's), `g_bounds`, `fluctuation`, `selection_folds` | shipped, declared differences |
| `best_k`, `candidates`, `cv.res`, `detailed=TRUE` | `result.extra["ctmle"]`: `path`, `labels`, `cv_risk`, `selected`, `final` | X16 extends |
| `var.psi`, `CI`, `pvalue` | `plugin_std_error`, `plugin_interval` (F18). `ctmleGlmnet` type 1 `var.psi` is the plain `var(D*)/n` of the final step (`ctmle_glmnet.R:316, 366`). It equals `plugin_std_error^2` up to `n/(n-1)`. `ctmleGeneral` `var.psi` carries the first-covariate `ICg` term. `logistic_plugin` stays for covariate-set paths | shipped; refusals for (a) and (b) |
| `ctmle3` `LF_oat` | `strategy="oat"` | shipped (X17). Not a candidate sequence. `ctmle3` ships no other sequence |

These `ctmle` quirks are recorded and not reproduced. They are declared in the docs, the study
README and `collaborative-tmle.md`:

1. `cv_general` discards supplied `folds` and redraws them (`functions_general.R:287`).
2. Inside each CV fold, `evaluate_candidates_glmnet` and `evaluate_candidates_general` refit
   `epsilon` on **all rows** and update `Q` on all rows before they score the validation rows
   (`functions_glmnet.R:32, 86-97, 71-73`; `functions_general.R:184, 213-218, 193-196`).
   `ctmleDiscrete` reuses the training `epsilon` (`functions_discrete.R:186`). R's CV risk is
   therefore close to the in-sample loss, and it favours late indices (finding 4).
3. `evaluate_candidates_glmnet` refits `glmnet` on every row inside the CV (`functions_glmnet.R:24`).
4. `predict.glmnet(s=)` interpolates between path points and clamps `s` below the path minimum to
   that minimum. The default path stops early (`fdev`, `devmax`). In R's construction and CV,
   penalty 0 is therefore the path minimum. Penalty 0 is exact only in the type-1 final step
   (`ctmle_glmnet.R:277`) (finding 3).
5. `evaluate_candidates_general` matches the next accepted column by squared distance `< 1e-5`
   (line 209), not by index. The `glmnet` path matches by exact penalty equality (line 84).
6. `calc_varIC(ICg=TRUE)` in both general paths passes only the first column of `Wg`
   (`functions_general.R:198`; `functions_glmnet.R:75`).
7. `ctmleGlmnet` type 1 has no branch for a selected last penalty: `lambdas_remain` is empty
   (line 270).
8. Inside CV folds the construction penalty carries `n_train/n` (`functions_glmnet.R:172`).

### 1.5 Definition of done

- (a), (b) and (c) ship with the API, messages and status above. Every shipped strategy is
  bit-identical on the step-0 pin set (2.2).
- The R witness fixture (3.2) passes at its declared tolerances.
- The nonzero witnesses and mutation controls of 3.3 exist. Each mutation was run once, it failed,
  and its effect size is recorded.
- The R smoke run has confirmed the `glmnet` facts of 3.5 before the declaration.
- The registered study (3.4) is declared before its run. It runs once, last, and is published under
  `reporting` with every red cell owned.
- Docs, roadmap, the prose ledger, `nox -s docs`, ruff, mypy and the fast suite pass (step 9).
- X16 leaves the roadmap. F18 names the new strategies. X30 and F29 are added.

---

## 2. Design

### 2.1 Files

| file | change |
| --- | --- |
| `src/cleverly/learners/_l1_logistic.py` (new, private) | `L1Logistic(penalty=...)`, a weighted sklearn-compatible classifier (binomial; symmetric multinomial); `penalty_path(X, A, w, lambdas)`, warm-started; `default_penalty_grid(X, A, w)`; `kkt_residual(...)`. Coordinate descent with a Newton polish (1.2.1). No new dependency |
| `src/cleverly/estimators/ctmle.py` | strategies, `PropensityArrays`, `selection_split`, validation, the `_Selector` generalization (2.2), the indexed construction (2.3), the final step, the status set, `declares_no_selection`, `CTMLESelection` fields and semantics, refusal fragments, docstrings ("Three ways" becomes five) |
| `src/cleverly/estimators/__init__.py` | export `PropensityArrays` |
| `src/cleverly/_inference_status.py` | `working_mechanism_plugin` reason (2.4) |
| `src/cleverly/methods.py` | `CollaborativeTMLEMethod.lambdas`, `.treatment_candidates`, `.selection_split`, stored the way `ModelSpec` stores learners; the docstrings at lines 763-793; `estimator_kwargs` |
| `src/cleverly/variable_importance.py:172`, `sensitivity/omitted_variable.py:347` | strategy wording; the new key |
| `tests/canonical/ctmle_sequence_witness/` (new) | R witness fixture (3.2) |
| `tests/canonical/ctmle_sequences/`, `tests/studies/canonical_ctmle_sequences.py`, `tests/studies/ctmle_sequence_properties.py` (new) | the registered study (3.4) |
| `tests/studies/ctmle_sequence_replay.py` (new), `tests/canonical/ctmle_sequence_witness/harness.py`, `tests/canonical/ctmle_sequences/power_probe.py` (new), `tests/studies/evidence/registry.py`, `comparison.py`, `red_cells.py`, `claims.py` | rev 2.2: the replay gates, the pilot probe, and the descriptive paired role (3.4.2, 3.4.3) |
| `tests/unit/test_ctmle_candidate_sequences.py` (new), `tests/e2e/test_ctmle.py`, `tests/unit/test_ctmle.py`, `tests/unit/test_selector_path_inference_reach.py`, `tests/unit/test_capability_row_predicates.py`, and every strategy sweep (grep `"greedy", "ordered"`) | tests |

### 2.2 `_Selector` generalization and the pin set

- A candidate is identified by a key, not by a covariate tuple: `("cov", names)` for the shipped
  paths, `("lasso", k)`, `("learner", k)` and `("arrays", k)`. `propensity()` caches on
  `(tag, key)`.
- `_fit_propensity_with` gets one branch per kind. Learners and lasso reuse the three existing fold
  branches. Arrays read `full` on the full-sample tag and `cv` on every selection-fold tag.
- One warm-started `penalty_path` runs per training set (outer fold, inner fold, full-training
  set), cached per tag.
- `build_path` dispatches `lasso` and `learners` to `_indexed_path`.
- `_selection_partition` returns the declared split when one is given.
- **Pin set (step 0, from unedited code; finding 14).**
  - Configurations: greedy, ordered, discrete, the admitted discrete fit and both `oat` designs;
    binary and three-arm; in sample and cross-fitted. Also: fixed weights, in-sample missing
    outcomes, `ctmle_estimand` in {`ey`, `rr`}, `penalty=False`, `fluctuation="linear"`,
    `repeats=2`, and one clustered refusal path.
  - Values pinned: the estimate, `cv_risk`, `selected`, `n_steps`, `train_risk`, `train_loss`,
    `penalty`, `treatment_risk`, `path`, the selection-fold assignment, a hash of
    `nuisance.propensity`, and `plugin_std_error`.
  - Re-fit three committed replicates each from `ctmle_selector` and `multi_arm_ctmle_selector`.
    Compare them to the committed rows with `float_precision="round_trip"`.
  - Bit-exact locally, `rtol=1e-12` in CI.

### 2.3 Indexed construction (a pure function: the exactness seam)

`_indexed_path(initial, propensities: Sequence[Propensity], rows, criterion) -> list[_Candidate]`
can be called on arrays without learners. The fixture test feeds it R's own arrays.

```
current_initial = initial; best_score = inf; start = 0
while start < K:
    tries = [fluctuate(current_initial, g_j) for j in start..K-1]   # criterion on `rows`
    j* = first argmin (NaN -> inf)
    if score(j*) > best_score: break                                  # stop rule
    best_score = score(j*)
    record candidates start..j* as fluctuations of current_initial      # skipped + accepted
    current_initial = targeted fit of j*;  start = j* + 1
record candidates start..K-1 as fluctuations of current_initial          # after a stop
n_steps[k] = 1 + number of accepted indices before k
```

Candidate `k` is always position `k`, so every selection fold's path has length `K`, and the CV
picks a penalty index or a candidate index (as in `cv_glmnet`/`cv_general`). The lasso final step
runs on the analysis sample after selection only, never inside the CV. It sets `final`. The reported
`nuisance.propensity` is then `g_final`, `targeting_outcome` is the final fluctuation, and the
shipped pooled continuation runs from it, with `epsilon` about 0. The construction makes at most
`K(K+1)/2` fluctuations per layer. A fast test counts them on a small grid, and the PR records one
measured timing of the default grid at n = 2,000, p = 10 (finding 16).

### 2.4 Refusals and messages (exact text)

| trigger | type | message |
| --- | --- | --- |
| unknown strategy | `ValueError` | `strategy must be 'greedy', 'ordered', 'discrete', 'lasso', 'learners' or 'oat'; got {strategy!r}` |
| `lambdas=` off `lasso` | `ValueError` | `lambdas= only applies to strategy='lasso', not {strategy!r}` |
| `treatment_candidates=` off `learners` | `ValueError` | `treatment_candidates= only applies to strategy='learners', not {strategy!r}` |
| bad grid | `ValueError` | `lambdas must be a non-empty sequence of finite, non-negative penalties in strictly decreasing order, with 0 allowed only as the last value; got {list!r}` |
| non-convergence | `ConvergenceError` (or `CapabilityError` if no such class exists) | `the L1-penalized propensity at penalty {lam} did not converge in {layer}. The unpenalized end of the path has no maximum when the training rows separate the arms. Pass lambdas= that ends above 0.` |
| a lone array, Series or DataFrame entry | `CapabilityError` | `treatment_candidates= entry {i} is a single propensity array. Pass the ctmleGeneral pair instead: PropensityArrays(full=..., cv=...), with the full-sample predictions and the out-of-fold predictions, and pass the split those out-of-fold predictions used as selection_split=. A single array fitted on every row would score a mechanism that saw the validation rows.` |
| arrays without a split | `CapabilityError` | `PropensityArrays candidates need selection_split=, the fold labels their cv= predictions were fitted under. selection_folds= draws a new split, which those predictions do not respect.` |
| arrays with `cross_fit=True` | `CapabilityError` | `PropensityArrays candidates are fitted on the analysis sample, and a cross-fitted fit needs one fit for each outer fold. Fit with cross_fit=False, or pass the learner that produced the arrays.` |
| arrays with a refutation refit | `CapabilityError` | `the refit adds a covariate, and the PropensityArrays candidates were fitted without it. Pass learners to refit.` |
| array shape | `ValueError` | `PropensityArrays entry {i}: full and cv must each hold {n} rows of probabilities over the {K} arms in arm order {arms}; a vector of P(A = {arm1}) is accepted at two arms; got shapes {s1} and {s2}` |
| `selection_split` with `repeats > 1` | `CapabilityError` | `selection_split= fixes the selection folds, and repeats= redraws them for each repeat. Use repeats=1 with a declared split.` |
| `selection_split` with `n_bootstrap > 0` | `CapabilityError` | `selection_split= labels the analysis rows, and a bootstrap resample changes the rows. Use n_bootstrap=0 with a declared split.` |
| `selection_split` with a non-default `selection_folds` | `ValueError` | `selection_split= replaces selection_folds=; pass one of them` |
| `selection_split` on `oat` | `ValueError` | through `_selector_only_overrides`: `selection_split= configure selector strategies and do not apply to strategy='oat', ...` (the existing sentence) |
| bad split | `ValueError` | `selection_split must hold one fold label for each of the {n} rows, with labels 0 to V-1 and V >= 2; got {summary}` |
| `logistic_plugin` on `lasso` | `CapabilityError` | scope sentence + `This fit used strategy='lasso', which fits an L1-penalized logistic path rather than one logistic model on a covariate set. R ctmleGlmnet type 1 reports the plain D* variance, which plugin_std_error gives up to n/(n-1).` |
| `logistic_plugin` on `learners` | `CapabilityError` | scope sentence + `This fit used strategy='learners', which fits declared candidates rather than one logistic model on a covariate set.` |
| `ci`, `pvalue`, `std_error` | `CapabilityError` | the `working_mechanism_plugin` reason. It now begins `The greedy, ordered, discrete, lasso and learners collaborative paths report no confidence interval, no p-value and no standard error. The reported curve is the ordinary efficient influence curve at the candidate the search stopped at, or at the final-step candidate, ...`. The last sentence adds `A learners fit that declares no candidate does the same.` |

Under `lasso`, `treatment_learner` stays the missingness fallback, and the docs say the lasso
candidates do not use it. The docs also note that a scikit-learn `FrozenEstimator` passes as a
learner and is not refit, because `clone` returns it unchanged. This is generic to every learner
argument (finding 17).

---

## 3. Evidence

### 3.1 Bit-identity

The step-0 pin set (2.2) covers it. No registered result can move, so no existing study is
regenerated.

### 3.2 R witness fixture (exactness pairing; not a registered study)

The fixture follows the `ctmle_logistic_plugin` pattern, in `tests/canonical/ctmle_sequence_witness/`:
`regenerate.py`, `witness.R`, `inputs.csv`, the outputs, `manifest.json` (image id, file hashes,
`glmnet` and `SuperLearner` versions, the `glmnet.control` settings) and `README.md`. It uses the
image `cleverly-ctmle-reference:18de559`, built from the unchanged
`tests/canonical/ctmle_selector/Dockerfile`, with the runner mounted. `witness.R` calls
`glmnet.control(fdev = 0, devmax = 1)`, the same adapter setting as the study (3.4).

**Inputs.**

- One sample with n = 1,000 and p = 6: an instrument, two confounders, one outcome-only covariate
  and two noise columns.
- The GLM `Q0W`, `Q1W`, chosen to lie in `[0.02, 0.98]`.
- A five-fold assignment, a three-arm treatment column, and weights.
- A coarse grid of 20 to 25 penalties (finding 6).

The package side uses `alpha=0.995`, which matches R's bound (finding 7).

**Assertions in `regenerate.py`.** It selects the seed by a declared search. It then asserts:

- every R candidate `Q*` and every updated `Q` lies strictly inside `(0.005, 0.995)`, so both
  sides' clips are no-ops;
- each accepted column lies at squared distance `>= 1e-4` from every earlier column in its block;
- best-versus-second-best score `> 100 x` the score tolerance at every accepted step;
- witnesses W1-W3 (3.3).

**Comparisons.**

| R call | output | package test | tolerance |
| --- | --- | --- | --- |
| `glmnet(x, A, "binomial", lambda=grid, thresh=1e-14, maxit=1e7)` and a tighter run with a higher `maxit` (self-gap) | `g_tight.csv`, measured self-gap | (a) the package solver meets KKT `<= 1e-10` on its own fit. (b) The package KKT function on `glmnet`'s coefficients is about 1e-7 (objective identity). (c) Predictions agree | (c): 10 x the measured self-gap, written into the README before the comparison runs (about 1e-6) |
| `glmnet(x, A)$lambda[1]` | default `lambda_max` | `default_penalty_grid()[0]` | 1e-10 |
| the same as row 1 with `weights=w`, and with `family="multinomial"` on `A3` | `g_weighted.csv`, `g_multinomial.csv` | as row 1. Multinomial: predictions only; KKT on the symmetric objective | as row 1 |
| R's own internal arrays, from the identical calls: the default path with `predict(s=grid)` on the full sample (`functions_glmnet.R:22-25`), and the explicit-`lambda` fit of the final step (`ctmle_glmnet.R:277-281`) at R's `best_k` | `g_internal.csv`, `g_final_cols.csv` | inputs to the next two rows (finding 2) | n/a |
| `ctmleGeneral(..., gn_candidates = G, gn_candidates_cv = G, ctmletype=1, family="binomial", like_type="loglik", gbound=0.025, PEN=FALSE, detailed=TRUE)` with `G = cbind(g_internal, g_glm_full)` | accepted indices (matched by column), `results.all$est`, `results.all$likelihood` | `_indexed_path` on the same `G`, `penalty=True`, `loss="loglik"` | accepted indices exact; estimates and losses 1e-6 (the `glm` tolerance) |
| `ctmleGlmnet(..., lambdas=grid, ctmletype=1, folds=fixture folds, PEN=FALSE, detailed=TRUE)` | `best_k`, final `est`, `results.all$est`, accepted penalties | `_indexed_path` on `g_internal`, then the final step on `g_final_cols` at R's `best_k` | accepted penalties exact; estimates 1e-6 |

**Discrimination.** The README records the prediction change of each solver mutation:

- intercept penalized;
- no standardization;
- sample SD instead of population SD (about 1e-5);
- weights not normalized;
- a wrong `lambda_max` scale.

Each change must exceed the row-1 tolerance (finding 1). The package's own CV is not compared to R,
because R does not refit the outcome or the candidates inside each fold, and because of quirk 2.

### 3.3 Witnesses and mutation controls (unit and e2e)

Nonzero witnesses (each fails if its component is removed):

| id | witness |
| --- | --- |
| W1 | the fixture path accepts at least two candidates and skips at least one (a jump wider than one index) |
| W2 | the stop rule binds on the fixture (penalized), and at least one candidate is recorded after the stop |
| W3 | the final estimate differs from the selected candidate's by more than 1e-4, and `final` is neither the first nor the last remaining index, so the argmin binds (finding 12) |
| W4 | path ends. The first default-grid candidate equals the intercept-only mechanism bit-for-bit (short circuit). Under the default grid, the last lasso candidate equals an independent unpenalized logistic fit on every covariate to 1e-8. The independent fit is a Newton solve at gradient `< 1e-12`, not scikit-learn lbfgs at its default tol. The last learners candidate equals `treatment_learner`'s own fit bit-for-bit. Binary and three-arm |
| W5 | forced selection, for both strategies (e2e, the `TestSelectionIsForcedWhenTheOutcomeModelCannotHelp` pattern): constant outcome learner, instrument law, three seeds at n = 1,500, small user grids. The reported mechanism includes the confounder and is never intercept-only. A do-nothing selector's MAE is at least 5 x larger |
| W6 | KKT `<= 1e-10` at every penalty, active and inactive coordinates, weighted, multinomial (symmetric objective) |
| W7 | row-identity spy learners: under `learners` and `lasso`, no selection-validation row reaches a fit that scores it, and no training row reaches the model that predicts it |
| W8 | order matters: swapping two declared learners changes the path on a law where they differ |
| W9 | arrays: a `learners` fit with `PropensityArrays` built by hand from OOF fits on `selection_split` reproduces the R `ctmleGeneral` fixture's accepted indices. Its selection folds equal the declared split. Each refusal of 2.4 fires |
| W10 | the admitted empty-list fit equals `TMLE` to 1e-12 on the `TestEquivalenceWithPlainTmle` configurations |

Mutation controls: each runs once, serially, from a hash-verified backup. The progress file records
each outcome and effect size.

| mutation | fails |
| --- | --- |
| reverse the candidate order in `_indexed_path` | W1, fixture |
| accept every candidate | W1 |
| never update the initial | W1 |
| drop the stop rule | W2 |
| drop the final step | W3, fixture |
| fluctuate the selected candidate's **initial** fit in the final step (finding 12) | fixture |
| penalized loss in the final step | W3 or fixture, with the effect recorded |
| drop the terminal (learners) or the short circuit (lasso) | W4 |
| penalize the intercept, skip standardization, sample SD, unnormalized weights | the solver comparison |
| fit candidates on all rows inside the CV | W7 |
| use `full` instead of `cv` for array candidates inside the CV | W9 |
| remove `lasso`/`learners` from `CTMLE_SELECTOR_STRATEGIES` | the status test, which must then see `generated_design_plugin` |

Status and refusal tests cover every message in 2.4, `plugin_std_error`, the five derived refusals,
the `logistic_plugin` refusals, the save/load round trip of all three entry types, the
`CollaborativeTMLEMethod` round trip, the `random_common_cause` refit (learners include the added
covariate), and the public `lambda_CV` recipe.

### 3.4 Registered study `canonical-ctmle-sequences`

Rev 2.2 replaces the primary law, the R comparison and the outcome-correct law (design review B1,
B2; the disposition is at the end). The study has two gate kinds. **Truth gates** read each
implementation against the known ATE. **Replay gates** compare per-replicate quantities that both
sides compute from identical inputs (3.4.2). The selected-estimate pairing with R is descriptive.

| item | declaration |
| --- | --- |
| record | name `C-TMLE candidate sequences`; slug `canonical-ctmle-sequences`; page `docs/technical-reference/method-evidence/c-tmle-candidate-sequences.md`; implementation `cleverly-ctmle-sequences`; reference `r-ctmle`; `Margins()` defaults; `publication_policy="reporting"`, declared before the run. New field `StudyRecord.paired_role="descriptive"` (3.4.2) |
| reference | `ctmle` 0.1.2 at `18de559`; image from the `tests/canonical/ctmle_selector` context (unchanged Dockerfile); `Reference(mount_runner=True, build_context=..., runner_root=tests/canonical/ctmle_sequences, runner="run_ctmle_sequences.R", extra_files=("lambdas.csv", "make_r_folds.R", "r_folds.csv.gz"))`. The runner calls `glmnet.control(fdev = 0, devmax = 1)`: a declared adapter setting that runs the full path to `lambda_max * 1e-4` (finding 3, option a). It records `min(gbw$lambda)` for every full-sample and training-fold path |
| laws and truth | two laws of one binary family, one per scenario (3.4.1). Each is a `DGP` (`family="binomial"`) in `canonical_ctmle_sequences.py`, `x16_lasso_law()` and `x16_learners_law()`, with the exact ATE from `DGP.truth()`. Own datasets through `draw_replicate` on this record. `SEED` 20261601 is kept (no run used it), so `r_folds.csv.gz`, which reads only the seeds and `n`, stays valid |
| primary scenarios | `binary_lasso` on `x16_lasso_law`, `binary_learners` on `x16_learners_law`, estimand `ate`, n = 2,000, 800 replicates each. Covariates `W1` to `W4` |
| outcome regression (both sides) | the main-terms GLM `Y ~ A + W1 + W2 + W3 + W4`. Package: `LogisticRegression(C=1e6)`. R: `glm(..., family = binomial())`. It omits the `A W3` term of both laws, so it is misspecified (3.4.1) |
| `binary_lasso` | Package: `strategy="lasso", lambdas=STUDY_LAMBDAS["binary_lasso"] + (0,)`, in sample, `selection_folds=5`, `selection_inner_folds=2`, `penalty=False`, `g_bounds=(0.025, 0.975)`, unstratified (asserted). R: `ctmleGlmnet(lambdas=c(STUDY_LAMBDAS, 0), ctmletype=1, family="binomial", like_type="loglik", gbound=0.025, PEN=FALSE, V=5, folds=` the package's selection folds`, detailed=TRUE)` |
| `binary_learners` (array path; orchestrator decision) | `make_r_folds.R` and `r_folds.csv.gz` are unchanged. **Package:** `strategy="learners"`, `selection_split=folds_R`, `treatment_candidates=[PropensityArrays(full, cv)]` at the four `LEARNER_LAMBDAS`, which are entries **2, 4, 16 and 19** of the `binary_learners` grid (N2; 3.4.1). `L1Logistic` computes the arrays: `full` on all rows, `cv` out of fold on `folds_R`. The terminal is `LogisticRegression(C=1e6)`. **R:** as rev 2.1: the seed check against `r_folds.csv.gz`, `build_gn_seq` with the README's `SL.glmnet_new` wrappers at the same penalties plus `SL.glm`, then `set.seed(s_r)` and `ctmleGeneral(..., folds=folds_R)`. Declared differences as rev 2.1. The runner asserts the quirk-5 separation per replicate |
| grid | `lambdas.csv` gains a `scenario` column: 20 penalties for each scenario, by the rev 2.1 rule on that scenario's law (`top = 0.8 x` the 1st percentile of `lambda_max` over 50 design draws, log-spaced to `top/100`). `penalty_design` takes the law. The design test recomputes both grids |
| primary rows | `REPLICATE_COLUMNS`, as rev 2.1. The package's `std_error`/`ci_*` are the plug-in diagnostic. R's are R's own plain `D*` variance: `var.psi` of the type-1 final step for `binary_lasso`, and `varDstar_origscale[best_k]/n` for `binary_learners`. R `initial_estimate` is the nonzero targeting witness: in the probe the GLM plug-in lies 0.78 and 4.42 C-TMLE standard deviations from the truth (`binary_lasso`, `binary_learners`; 3.4.1) |
| type-1 adapter (S1) | The runner catches a `ctmleGlmnet` error only when **both** hold: the condition message contains the quirk-7 text `length of 'dimnames' [1] not equal to array extent` (confirmed by fact 6 of 3.5 before the declaration), and the rebuilt `cv.res$best_k == length(lambdas)`. Otherwise it rethrows, and the failure is a comparator failure under bound 0. `rebuild_type1` also runs on **every** replicate where `ctmleGlmnet` completes. The runner then asserts `rebuilt$cv.res$best_k == fit$best_k` and `identical(rebuilt$candidates$results.all$est, fit$candidates$results.all$est)`, and stops on a mismatch. The witness fixture applies the same cross-check on each search seed where `ctmleGlmnet` completed (`manifest.json` `search`), and `test_ctmle_sequence_witness.py` asserts the recorded agreement |
| truth verdicts | framework defaults per implementation: bias equivalence (0.25 SD, 99% interval), plug-in coverage floor 0.90, SE-ratio sanity 0.8-1.2. Only the package's bias rows are gates with a pass claim (3.4.3). The coverage and SE-ratio rows and the R truth rows are published without a pass claim |
| replay verdicts | 3.4.2. Gates, one per scenario |
| paired rows | the framework's paired comparison of the selected estimates (mean difference 0.15 SD, RMSE ratio 1.10, coverage difference, calibration) is published with `paired_role="descriptive"`: it carries no `passed` column, and the red-cell ledger reads none of its rows. The descriptive non-adapter comparison in `r-selection-summary.csv` stays |
| side artefacts (S2) | `r-selection.csv`, one row per R fit: `scenario`, `replicate`, `best_k`, `n_candidates`, `adapter_used`, `adapter_error_matched`, `rebuild_best_k`, `rebuild_agrees`, `path_min_lambda`, `path_min_lambda_fold_1..5`, and the package's `package_selected`, `package_final`, `package_accepted` (`;`-joined, 1-based) beside R's `r_accepted`. `r-selection-summary.csv`: the counts by scenario, the adapter rate, and the descriptive non-adapter pairing. `replay.csv` and `replay-summary.csv` (3.4.2). `property-selection.csv`: `property`, `cell`, `replicate`, `selected`, `final`, `n_candidates` for every lasso and learners property fit (S5) |
| zero compared (S2) | `selection_summary` already returns `compared_replicates = 0` with NaN statistics. The `claims.py` citation renders that case as "no replicate compared" and prints no interval. The page labels the interval "conditional on `ctmleGlmnet` completing without the adapter". The adapter rate is published and not gated |
| expected adapter rate (S2) | **close to every `binary_lasso` replicate.** On the rev 2.1 law R chose the last penalty on 10/10 probe replicates (one-sided 95% Clopper-Pearson lower bound 0.74), because quirk 2 drives R's cross-validated loss toward the end. The expected count of compared replicates is about 0 of 800, with a 95% upper bound of about 207. The rev 2.1 figure of one third read the package's cross-validated `selected` index, which is not R's quantity. The smoke measures the rate on the new law, and the declaration records it. The grid is not changed for it: it ends at 0, and penalties below `5.8e-4` add near-duplicate candidates |
| property cells | Cross-fitted, `n_folds=5`, `selection_folds=3`, inner 2, unstratified, a 12-penalty user grid ending at 0, `q_bounds` on every two-arm cell. The cells are in the table below. Seed block 16_100-16_400 |
| no rejection cells | as rev 2.1 |
| MC error | Primary bias: half-width `2.576/sqrt(800) = 0.091` SD, so a cell passes when the estimated `|b| <= 0.159` SD. Property bias at 1,200 replicates: half-width 0.074 SD, pass when `|b| <= 0.176` SD, discriminated when `|b| >= 0.324` SD. 3.4.3 gives every pass probability and power |
| failure rule | Any failed or dropped replication, non-finite estimate, R error outside the adapter, quirk-5 separation violation, rebuild disagreement, or coefficient-reconstruction mismatch (3.4.2) fails the run (framework). Per-replicate structural invariants of every package fit also fail the run: `len(path) == 21` (lasso) or `5` (learners), `labels` equal to the declared grid or entries, `selected == argmin(cv_risk)` (first minimum), and `final is None` exactly when `selected` is the last index (lasso) |
| red-cell policy (declared before the run) | `reporting`. `F18` owns every coverage and SE-ratio red cell, of the truth rows and the property cells, and every `selector_necessity` red cell (S3). A red package bias row, a red replay gate, or a red double-robustness positive bias cell goes to `X16-sequence-reading`, which reads it first against quirks 2, 4 and 8, the flags of 3.4.2 and `r-selection.csv`. Budgets, margins, laws and sizes never move after a verdict is seen |
| budget | measured on the disposable smoke (10 replicates per cell), Python and R separately. Rev 2.1 counted one `ctmleGlmnet` per lasso replicate, but the expected adapter rate is close to 1, so the rebuild already doubled most R lasso fits. Rev 2.2 adds one `stage2_glmnet` and one final step per lasso replicate (the package start), the coefficient output, the Python replay (about `K(K+1)/2 + K(K-1)/2 = 441` fluctuations per lasso replicate), one property cell (1,200 cheap fits), and the declaration-step power probe (3.4.1, 2,400 in-sample fits). Expected total about 1.3 x rev 2.1, that is 20-40 CPU-hours. If the smoke projects more than 50, the grids shrink to 15 penalties by the same rule before the declaration commit; replicates and margins never shrink. Python and R phases never run together, and no fast suite runs beside the study |
| run | after every input settles (step 8), once, from a pushed `agent/beta-x16` HEAD (run guard) |

#### 3.4.1 The laws, and their calibration

Both primary laws draw `W1, ..., W4` independent `N(0, 1)`, a binary `A` and a binary `Y`. `W1` is
an instrument: it enters `g` and not `Qbar`. `W3` is a confounder and an effect modifier. The main-terms
GLM omits the `A W3` term, so the outcome regression is misspecified and every candidate's TMLE
limit depends on how much of `W3` the mechanism carries.

| law | `g(W)` | `Qbar(a, W)` | ATE |
| --- | --- | --- | --- |
| `x16_lasso_law` | `expit(-1.0 + 1.8 W1 + 0.8 W2 + 0.5 W3)` | `expit(-0.5 + 0.4 a + 0.8 W2 - 0.5 W3 + 2.0 a W3 + 0.5 W4)` | 0.08373 |
| `x16_learners_law` | `expit(-1.2 + 1.2 W1 + 0.8 W2 + 1.0 W3)` | `expit(-0.5 + 0.4 a + 0.8 W2 - 1.5 W3 + 3.5 a W3 + 0.5 W4)` | 0.06623 |

The ATE values are Monte Carlo means over 4,000,000 draws. The module reads `DGP.truth()`.

**Calibration (2026-10-14, package at `67155f2`, disposable scripts outside the repository).**
Population quantities use one draw of 200,000 rows. "SD" is the standard deviation at n = 2,000.

| quantity | `x16_lasso_law` | `x16_learners_law` |
| --- | --- | --- |
| share of `g` outside `[0.025, 0.975]`; 1% and 99% quantiles of `g` | 0.106; 0.0032, 0.976 | 0.083; 0.0051, 0.947 |
| first grid index (0-based) with a nonzero coefficient, min / median / max over 20 design draws | `W1` 0/0/0, `W2` 2/3/3, `W3` 4/5/6, `W4` 10/16/20 | `W1`, `W3` 0; `W2` 0/1/1; `W4` 9/13/20 |
| GLM plug-in limit bias | 0.89 SD | 4.45 SD |
| single-fluctuation TMLE limit of each candidate | 0.95 to 1.25 SD on indices 0-5, 0.06 at index 14, -0.02 at the end (spread 1.27 SD) | declared entries 2, 4, 16, 19: 3.35, 1.99, -0.01, -0.03 SD; terminal -0.04 SD (spread 3.39 SD) |
| plain TMLE with the main-terms `g` (truncation bias) | -0.02 SD | -0.04 SD |

Positivity is stressed but the estimand is identified: `g` lies in `(0, 1)` on the whole support,
and the bounds bind on 8 to 11 percent of units. The `0.025` bounds are the R default.

**Monte Carlo probe.** 1,200 replicates per law at n = 2,000, through the study's own estimator
settings. Each mutation was computed on the same fits from the captured analysis-sample selector:
"no final step" reports the selected candidate; "stuck at index 0" sets `selected = 0` and runs
the final step from there; "no targeting" reports the GLM plug-in; "no sequence" reports plain TMLE
with `treatment_learner`, the terminal. Bias is in each estimator's own empirical SD. Brackets give
the Monte Carlo SE of the correct estimator's bias.

| quantity | `binary_lasso` | `binary_learners` |
| --- | --- | --- |
| package C-TMLE: bias; SD | -0.011 (0.029); 0.0371 | -0.028 (0.029); 0.0334 |
| `selected` | the last index in 574 of 1,200; index 0 in 140 | entry 2: 0; entry 4: 1; entry 16: 61; entry 19: 254; terminal: 884 |
| final step | the last index in 578 of the 626 fits that ran it | none |
| plug-in diagnostic: SE ratio; coverage | 0.881; 0.899 | 0.980; 0.941 |
| mutant "no final step" | +0.266 | n/a |
| mutant "stuck at index 0" | +0.059 (the final step from index 0 ends at the last index in 1,015 of 1,200) | +4.05 |
| mutant "no targeting" | +1.07 | +5.26 |
| mutant "no sequence" | -0.007; difference SD 0.093 | -0.030; difference SD 0.043 |

Two structural facts follow, and the plan states them rather than hiding them:

- **"No sequence" cannot move a truth gate on any law where the correct estimator passes its own.**
  The C-TMLE1 final step returns to the unpenalized end on most fits, and the CV selects the
  terminal on most `learners` fits. Plain TMLE with the terminal is then the same estimator in
  distribution. A law where the two means differ by 0.19 SD would make one of them biased, and the
  correct C-TMLE would fail its gate. The replay gates and the structural invariants catch it
  (3.4.3).
- **"Stuck at index 0" on `lasso` is repaired by the final step** (+0.059 SD). It is the same code
  line as on `learners` (`selected = int(np.argmin(cv_risk))` in the selector fit), where it moves
  the estimate by 4.05 SD. The `binary_learners` bias gate and the structural invariant catch it.

**Why two laws.** One law cannot serve both strategies. A weak `W3` signal (`x16_lasso_law`) makes
the CV stop early on many fits, so the final step matters (+0.27 SD), and the final step keeps the
lasso estimate unbiased. On that law a `learners` fit without a final step keeps the early
candidates' bias: candidates at 1.0 SD are chosen too often. A strong signal with a gap in the
declared candidates (`x16_learners_law`, entries 2 and 4 at 3.35 and 1.99 SD, entries 16 and 19
near 0) lets the CV reject the biased candidates (1 of 1,200 fits chose one). On such a strong signal
the lasso CV already selects the end: on a strong-signal probe law (120 fits) "no final step"
moved the estimate by 0.06 SD only.

**Pre-run design tests** (`tests/unit/test_ctmle_sequences_design.py`, the `BIAS_FACTOR` style,
deterministic, seeds declared):

- `x16_lasso_law` at `N = 200,000`: the single-fluctuation limits of the 21 grid candidates spread
  at least 1.0 SD at n = 2,000, and the GLM plug-in bias is at least 0.75 SD. `W3` enters at index
  3 or later on at least 18 of 20 design draws.
- `x16_learners_law` at `N = 200,000`: the limits at entries 2 and 4 are at least 3.0 and 1.5 SD;
  the limits at entries 16 and 19 and at the terminal lie within 0.1 SD of 0.
- Both laws: the share of `g` outside `[0.025, 0.975]` lies in `[0.05, 0.15]`.
- A committed probe, `tests/canonical/ctmle_sequences/power_probe.py`, reruns the Monte Carlo probe
  above on this record's `pilot` stream (`stream_seed(STUDY, "pilot", ...)`, disjoint from every
  replicate) and writes `power-probe.csv` in the declaration step. A fast test reads that file,
  recomputes the table of 3.4.3, and asserts that each gate's pass probability is at least 0.99 and
  each power at least 0.8. If the pilot misses a floor, the law is revised and re-reviewed before
  the declaration. It is never revised after a run.

#### 3.4.2 The replay gates (B1 fix b)

Quirk 2 still drives R's CV to the end, so the selected estimates are not comparable. The replay
compares what both sides compute identically: the full-sample construction and the final step, on
R's own propensity columns and R's own initial `Q`.

**What R emits.** New `REFERENCE_COLUMNS` after the rev 2.1 columns. A vector is one string, its
values printed with `sprintf("%.17g")` and joined by `;`. `extra_artifacts` expands them into
`replay.csv` and drops them from the replicate rows.

| column | scenario | content |
| --- | --- | --- |
| `adapter_error_matched` | lasso | 1 when the caught message held the quirk-7 text |
| `rebuild_best_k`, `rebuild_agrees` | lasso | the S1 cross-check |
| `q_coef` | both | `coef(glm)`: intercept, `A`, `W1..W4` |
| `g_coef` | both | lasso: `coef(gbw, s = lambdas)` of the full-sample default path that the construction reads (`functions_glmnet.R:132-135`), 21 x 5 values, candidate-major. Learners: `coef(fit$object)` of the four `SL.glmnet_new` full fits, then `coef` of the `SL.glm` full fit, 5 x 5 values |
| `r_accepted` | both | the accepted candidates, 1-based. Lasso: the grid positions of `candidates$candidates$lambdas`, by exact equality. Learners: matched by column, as the fixture does |
| `cand_est`, `cand_loss` | both | `candidates$results.all$est` and `$likelihood`, one per candidate |
| `final_r_start`, `final_r_coef`, `final_r_loss`, `final_r_index`, `final_r_est` | lasso | R's own type-1 final step from `best_k`: the start, `coef(glmnet_remain)` (one row per remaining penalty), `tmle_loss`, `ind_final` as a 1-based grid index, and `res[[1]]`. NA when `best_k` is the last index |
| `final_pkg_start`, `final_pkg_coef`, `final_pkg_loss`, `final_pkg_index`, `final_pkg_est` | lasso | the same from the package's own `selected` index. The sample frame sent to R gains a `package_selected` column, as it carries `selection_fold`. R runs `ctmle:::stage2_glmnet(..., best_k = package_selected)` and the `finalTMLE` block of `ctmle_glmnet.R:248-327`, copied verbatim and cited by line. NA when the package selected the last index |

The runner asserts per replicate that `plogis(cbind(1, W) %*% coef)` reproduces the arrays R used
to `1e-12`: `predict(gbw, s = lambdas)`, `gn_candidates`, `gn_remain` and the `glm` fitted values.
A mismatch fails the run. The replay therefore feeds the package R's arrays, as the witness
fixture does, without writing 21 columns of 2,000 rows per replicate.

**What the package computes.** A new module, `tests/studies/ctmle_sequence_replay.py`, built on
`tests/canonical/ctmle_sequence_witness/harness.py`:

- `harness.FixedLogit(coef)` (new): a scikit-learn estimator whose `fit` stores nothing and whose
  predictions are `expit(coef . [1, x])`. It serves as the outcome learner with `q_coef`, and as the
  `binary_learners` terminal with the `SL.glm` coefficients.
- `harness.selector(frame, outcome_learner=..., treatment_candidates=..., treatment_learner=...)`
  (generalized from the fixture's `selector`): the analysis-sample `_Selector` of a fit with
  `penalty=True`, `loss="loglik"`, `alpha=0.995`, `g_bounds=(0.025, 0.975)`, which matches R's
  always-penalized construction criterion (1.3; the fixture's convention).
- `binary_lasso`: `harness.indexed_path(chooser, columns)` on the 21 reconstructed columns gives
  `Path.accepted`, `Path.estimates` and `Path.likelihoods(y)`. `harness.final_candidate(chooser, path,
  columns, final_columns, start)` runs the final step from each emitted start. A spy on
  `_fluctuate`, as in `indexed_path`, records the option losses.
- `binary_learners`: the public fit, `CTMLE(strategy="learners", treatment_candidates=[PropensityArrays(full=g_k, cv=g_k) for the four R columns], treatment_learner=FixedLogit(SL.glm coefficients), outcome_learner=FixedLogit(q_coef), ...)`, captured with `harness._captured`. It runs `indexed_propensities`, the terminal append and `_indexed_path` as the study fit does. Accepted indices come from `CTMLESelection.n_steps`, losses from `train_loss`, and estimates from the captured path.
- `harness.smallest_margin(path)` and `harness.interior(path)` give the two flags below.

**Flags.** A replicate is flagged, and left out of the exact comparison, when either holds:

| flag | rule | why |
| --- | --- | --- |
| `near_tie` | a deciding score gap below `MARGIN = 100 x 1e-8` of the round's best score, on the package path | R's `glm` tolerance can flip a decision there (the fixture's screen) |
| `clip` | any targeted `Q` outside `(0.005, 0.995)`, on either side | R bounds only accepted updates, so a clip that binds is a declared seam (finding 7) |

**Gate (per scenario).** On every unflagged replicate: accepted indices identical; every
candidate estimate and loss within the fixture tolerance (`GLM_TOLERANCE = 1e-6`, applied as
`test_ctmle_sequence_witness.py` applies it); for each emitted final-step start, the final index
identical and the final estimate and every option loss within `1e-6`. The gate also needs at least
400 unflagged replicates per scenario and, for `binary_lasso`, at least 100 final-step comparisons.
The probe expects about 626 package starts below the last index per 1,200 fits, so about 417 of
800. `replay-summary.csv` records the counts, the flag counts and the largest gap of each kind. A
fast test recomputes the verdict from `replay.csv`.

The witness fixture measured its largest estimate gap at 1.3e-8 against 1e-6, and its final-step
gap at 4.3e-9. The smoke must show every unflagged gap below 1e-7 and record the flag rate; if
either fails, the plan is revised and re-reviewed before the declaration.

#### 3.4.3 Pass probability and power

Pass probabilities use the probe's bias `b` (own SD) and the normal approximation to the bias
interval: `P(pass) = Phi((t - b)/s) - Phi((-t - b)/s)`, with `s = 1/sqrt(R)` and `t = 0.25 - 2.576 s`.
Power is `1 - P(pass)` for a mutant. Each probe bias carries a Monte Carlo SE of 0.029 (1,200
replicates) or 0.050 (400); the column "at the 95% bound" moves `b` by 1.96 SE toward failure.

| gate | role | input | P(pass) when correct | at the 95% bound |
| --- | --- | --- | --- | --- |
| `binary_lasso` package bias | gate | -0.011 | 0.99998 | 0.995 |
| `binary_learners` package bias | gate | -0.028 | 0.99989 | 0.982 |
| replay, each scenario | gate | deterministic; fixture gap 1.3e-8 against 1e-6 | about 1 | n/a |
| structural invariants | failure rule | definitional | 1 | n/a |
| `double_robustness/lasso_outcome_correct` | gate | -0.042 (1,200 probe fits) | 0.99999 | 0.996 |
| `double_robustness/learners_outcome_correct` | gate | -0.043 (1,200) | 0.99999 | 0.996 |
| `double_robustness/lasso_treatment_correct`, `learners_treatment_correct` | gate | TMLE stand-in -0.075 (design review) | 0.99976 each | 0.991 |
| `double_robustness/both_wrong_lasso`, `both_wrong_learners` (discriminated) | control gate | 4.48, 4.27 (400 probe fits each) | 1.0000 | 1.0000 |
| `selector_necessity/empty_control` (discriminated) | control gate | precedent 5.81 | 1.0000 | 1.0000 |
| `selector_necessity` RMSE ratio, bootstrap 99% upper bound `<= 0.50` (S3, N3) | gate | precedent 0.241, bound about 0.26 | about 1 | about 1 |
| `multi_arm/lasso_treatment_correct` | gate | stand-in: `multi_arm_tmle3` `double_robustness/treatment_correct`, 0.005 at n = 2,000 (the lasso cell reported the unpenalized end on 12 of 12 smoke seeds) | 1.0000 | 1.0000 |
| `multi_arm/empty_control` (discriminated) | control gate | stand-in: `multi_arm_tmle3` `both_wrong`, 1.95 SD at n = 1,000, about 2.76 at 2,000 | 1.0000 | 1.0000 |
| **family of gates** | | product | **0.9993** | 0.95 |

The design-time pilot (3.4.1) replaces each probe input with the pilot's own estimate and must
reproduce a family value of at least 0.99 at the point estimates.

Rows published without a pass claim: every coverage and SE-ratio row (F18; probe on
`binary_lasso`: coverage 0.899, SE ratio 0.881, so a red coverage row is expected there), the R
truth rows, the descriptive paired rows, the adapter rate, and both `selector_necessity` positive
cells. `selector_necessity/learners_collaborative` is a declared expected red: the binary selector
precedent bias is 0.217 SD, so it passes with probability 0.05. `lasso_collaborative` has no
precedent. Its final step ends at the unpenalized, correctly specified mechanism on most fits, so
its bias can fall inside the margin. Either outcome is published, and F18 owns a red.

| mutation (code edit) | gate that catches it | effect | power at the declared size |
| --- | --- | --- | --- |
| no targeting (`_fluctuate` returns its initial fit) | package bias, both scenarios; replay estimates | +1.07 and +5.26 SD | 1.0000 |
| no final step (`final_step` returns `None`) | `binary_lasso` package bias; replay final step | +0.266 SD; any start below the last index | 0.9988 (0.92 at the 95% bound); replay about 1 |
| stuck at index 0 (`selected = 0`) | `binary_learners` package bias; structural invariant `selected == argmin(cv_risk)` | +4.05 SD (lasso +0.059, repaired by the final step) | 1.0000 |
| no sequence (`indexed_propensities` returns only the terminal) | replay path length and estimates (`binary_learners`); structural invariant `len(path)` (both) | path of 1 against 5 or 21 | about 1 (deterministic) |
| selector ignores the outcome learner and ends at main terms (B2) | `double_robustness/*_outcome_correct` bias | 3.70 SD (witness below) | 1.0000 |

Property cells (finding 10; B2, S3, S5):

| family / cell | role | law | learners | n, reps |
| --- | --- | --- | --- | --- |
| `double_robustness/lasso_outcome_correct` | positive | `outcome_correct_dgp()` (B2, below) | the correct outcome learner: a pipeline that appends `f = tanh(W1) tanh(W2)` and fits `QuasiBinomialGLM` | 700, 1,200 |
| `double_robustness/lasso_treatment_correct` | positive | linear law (main-terms logistic `g`) | `DummyRegressor` outcome | 2,000, 1,200 |
| `double_robustness/learners_outcome_correct` | positive | `outcome_correct_dgp()` | the correct outcome learner; declared learners on `W2`, then `W1`; terminal main-terms logistic (all misspecified) | 700, 1,200 |
| `double_robustness/learners_treatment_correct` | positive | linear law | `DummyRegressor` outcome; declared learners as above; terminal main-terms logistic (correct) | 2,000, 1,200 |
| `double_robustness/both_wrong_lasso` | control | `outcome_correct_dgp()` | `strategy="lasso"`, `DummyRegressor` outcome | 700, 1,200 |
| `double_robustness/both_wrong_learners` | control | `outcome_correct_dgp()` | `strategy="learners"` with the declared learners, `DummyRegressor` outcome | 700, 1,200 |
| `selector_necessity/lasso_collaborative`, `selector_necessity/learners_collaborative` | positive | instrument law | `DummyRegressor` | 1,500, 800 |
| `selector_necessity/empty_control` | control | the same seed block | `discrete` `((),)` | 1,500, 800 |
| `multi_arm/lasso_treatment_correct` | positive | `multi_arm_common.law()`. The design test reports its truncation share at `g_bounds` | `DummyRegressor`, multinomial lasso | 2,000, 1,200 |
| `multi_arm/empty_control` | control | the same law | `discrete` `((),)` | 2,000, 1,200 |

**B2, the outcome-correct law.** `outcome_correct_dgp()` keeps the bounded linear law's outcome
terms and the linear law's propensity coefficients, bounds `g` to `[0.05, 0.95]` as
`nonlinear_dgp` does, and adds one bounded interaction, `f = tanh(W1) tanh(W2)`, to both:

- `g(W) = 0.05 + 0.90 expit(0.3 W1 - 0.2 W2 + 0.1 W3 + 2.0 f)`, in `[0.069, 0.904]` on the sample;
- `Qbar(a, W) = expit(-0.15 + 0.45 a + 0.30 (W1 + 0.5 W2 - 0.8 W3 + 0.4 W4) + 0.8 f)`;
- `Y ~ Beta(20 m, 20 (1 - m))`, the concentration of the bounded null law. The mean lies in
  `(0.088, 0.955)` on 200,000 sampled rows, so the smallest beta shape is 0.89. ATE 0.10521.

`QuasiBinomialGLM` on `(A, W1..W4, f)` specifies `Qbar` exactly. No candidate on either path reads
`f`, so every candidate mechanism is misspecified. Calibration (n = 700 SDs, 400,000 rows):

| quantity | value |
| --- | --- |
| TMLE, constant `Q`, main-terms logistic `g` (the lasso end; the review's failure mode) | 3.70 SD |
| the same with intercept-only `g`; with `g` on `W1` | 4.09 SD; 2.90 SD |
| TMLE, true `Q`, main-terms `g` | -0.046 SD |
| control law, the same witness with the `2.0 f` term removed from `g` | 0.009 SD |
| package cells (1,200 fits): `lasso_outcome_correct`; `learners_outcome_correct` | -0.042; -0.043 (MC SE 0.029). Lasso `selected = 0` in 928, final step at the end in 660 and at index 1 in 272 |
| package cells (400 fits): `both_wrong_lasso`; `both_wrong_learners` | 4.48; 4.27 |

The KL test and `MINIMUM_PROJECTION_KL` are removed. Their replacement, in the `BIAS_FACTOR` style:
`test_the_main_terms_projection_is_biased_without_the_outcome_learner` fits TMLE with
`DummyRegressor` and main-terms `LogisticRegression` at `N = 200,000` and asserts a standardized
bias of at least 1.0 SD at n = 700. Its mutation control fits the same witness on the law without
the `f` term in `g` and asserts less than 0.25 SD. The outcome-learner limit test stays, on the new
pipeline. The both-wrong cells replace the rev 2.1 `discrete ((),)` control, so each control fits
the strategy under test.

The necessity family uses the binary selector constant RMSE ratio `<= 0.50` for each
collaborative cell against the control. Rev 2.2 gates its **paired bootstrap 99% upper bound**
(10,000 resamples of the replicate index, `Margins.bootstrap_replicates`, this record's resampling
stream), not the point ratio (S3, N3). The control row's `rmse_ratio` is NaN, not the definitional
1.0. The multi-arm family has no RMSE clause, and its control must be discriminated.

**Multi-arm claim (S5).** `multi_arm/lasso_treatment_correct` reported the unpenalized end on 12 of
12 smoke seeds (implementation review, NIT 15). The cell therefore shows that the multinomial lasso
path reaches and reports its correctly specified end, and that the estimate is then unbiased. It
does not test interior selection at three arms. The page says so, and `property-selection.csv`
publishes the `selected` and `final` distribution of every lasso and learners property cell.

### 3.5 `glmnet` and `ctmle` facts the R smoke must confirm before the declaration

The reviewer recalled these facts from the sources, and no R was run. The R smoke prints each one,
and the declaration commit quotes the output.

1. Accuracy at `thresh=1e-14` against a tighter run (the measured self-gap of 3.2).
2. `predict(s=)` clamps below the path minimum, so `s=0` returns the minimum's coefficients.
3. The default path stops early under the default `glmnet.control`, and with
   `glmnet.control(fdev = 0, devmax = 1)` it reaches 100 values. Record `min(lambda)` on both
   laws, full sample and training folds.
4. `glmnet(x, A)$lambda[1]` equals the `lambda_max` formula (the `fix.lam` first value) to 1e-10.
5. Multinomial `ungrouped` predictions match the symmetric objective, and recentring leaves
   predictions unchanged.
6. `ctmleGlmnet` type 1 errors when `best_k` is the last penalty. Record the exact error text. The
   adapter matches `length of 'dimnames' [1] not equal to array extent`; if the text differs, the
   declaration uses the recorded text and the change is re-reviewed.
7. No RNG call runs between `set.seed(s_r)` and `functions_general.R:287`. Check with `trace`.
8. The adapter rate per scenario, the paired-difference SD, and the replay flag rates.
9. `coef(gbw, s = lambdas)` reproduces `predict(gbw, s = lambdas)` to 1e-12 under the clamp and the
   interpolation; `coef(fit$object)` reproduces each `SL.glmnet_new` and `SL.glm` column.
10. `rebuild_type1` agrees exactly with `ctmleGlmnet` on every smoke replicate that completes, and
    on the witness seeds that completed.

If a fact fails, the plan's affected rule is revised and re-reviewed before the declaration.

---

## 4. Checklist

0. After X17 and X29 merge, `git merge origin/main` into `agent/beta-x16`.
   - Re-read `ctmle.py`: `_inference_status`, `_validate_ctmle_settings`,
     `_selector_only_overrides`, `oat_design`.
   - Re-check that X30 and F29 are unused.
   - Run a baseline fast suite.
   - Write the pin set of 2.2 from the unedited code.
1. Write `_l1_logistic.py` (coordinate descent + Newton polish) with the W6 tests. Build the witness
   fixture (3.2) with Docker. Commit the LF bytes and verify the hashes as LF.
2. Generalize `_Selector`; the pins must reproduce bit-for-bit.
3. Implement, in `ctmle.py` unless noted:
   - `_indexed_path`, the final step, `lasso` and `learners`;
   - `PropensityArrays` and `selection_split`;
   - the default grid, the validation and the messages of 2.4;
   - the `CTMLESelection` fields and the `selected`/`final` semantics;
   - `declares_no_selection`, the status set and the reason text;
   - the `logistic_plugin` fragments;
   - `CollaborativeTMLEMethod` (`methods.py`).
4. Write the fixture tests, W1-W10, the status, refusal and round-trip tests, and the updated
   strategy sweeps. Run the mutation list serially from a hash-verified backup, and record each
   result.
5. Write the study modules, the R runner, `make_r_folds.R`, the `lambdas.csv` design test, the
   registry entry and the `descriptions.py` keys, and leave the generated blocks of the new page
   empty. Rev 2.2 rework of the modules at `67155f2`:
   - `canonical_ctmle_sequences.py`: `x16_lasso_law()`, `x16_learners_law()`, per-scenario grids
     (`lambdas.csv` with a `scenario` column), `LEARNER_ENTRIES = (2, 4, 16, 19)`, covariates
     `W1..W4`, the `package_selected` sample column, the structural invariants, the new
     `REFERENCE_COLUMNS`, `replay.csv`, `replay-summary.csv`, the wider `r-selection.csv`, and
     `paired_role="descriptive"`.
   - `tests/studies/evidence/`: the `StudyRecord.paired_role` field, read by `comparison.py` and
     `red_cells.py`, with a unit test that a descriptive paired row has no `passed` column and no
     ledger row. The `claims.py` citation of `r-selection-summary.csv` with 0 compared replicates.
   - `tests/studies/ctmle_sequence_replay.py` and the `harness.py` generalization (`FixedLogit`,
     `selector(...)` keywords, the option-loss spy) of 3.4.2, with a fast test that recomputes the
     replay verdict from `replay.csv`.
   - `run_ctmle_sequences.R`: the S1 adapter rule and cross-check, the coefficient columns, the
     reconstruction assertion, and the final step from `package_selected` (3.4.2).
   - `witness.R` and `regenerate.py`: the rebuild cross-check on each search seed where
     `ctmleGlmnet` completed, recorded in `manifest.json`, and asserted in
     `test_ctmle_sequence_witness.py`.
   - `ctmle_sequence_properties.py`: `outcome_correct_dgp()` (B2), the correct-outcome pipeline,
     `both_wrong_lasso` and `both_wrong_learners`, the bootstrap RMSE bound, NaN for the control's
     `rmse_ratio`, and `property-selection.csv`.
   - `test_ctmle_sequences_design.py`: the law tests of 3.4.1, the B2 bias witness and its control
     in place of the KL tests, and the `power-probe.csv` test.
   - Fix N1 in the README and on the page: the package's "selected" index is the CV-selected index.
   Then:
   - Run `power_probe.py` on the pilot stream. Stop and re-review if a floor of 3.4.3 fails.
   - Run the disposable smoke outside the artifact directory.
   - Confirm the facts of 3.5.
   - Measure the Python and R budgets, the adapter rate, the replay flag rates and gaps, and the
     paired-difference SD.
6. Make the declaration commit: both grids, `r_folds.csv.gz`, `power-probe.csv`, the laws, cells,
   sizes, seeds and budget, the policy, the owners, the `X16-sequence-reading` diagnostic, the
   declared expected reds of 3.4.3, and the 3.5 outputs. Push `agent/beta-x16`.
7. Update the docs (all STE). Check every locator against the published versions: C-LASSO
   *SMMR* 28(4), Ju-Gruber *SMMR* 28(2), Ju-Schwab-van der Laan *SMMR* 28(6). Keep the arXiv
   locators only where no published version exists, which may be true of 1804.00102.
   - `collaborative-tmle.md`: the algorithm table (indexed rule); Variations rows; the 1.3 contract
     table; the quirk list; the array honesty limit; the F18 paragraph; the evidence row.
   - `scope-and-refusals.md`: the CTMLE `ci` row names five strategies; new rows for the 2.4
     refusals.
   - `inference.md`: the status row.
   - `references.md`: the 1.3 locators, with the finding-13 wording.
   - `user-guide/methods-learners.md`, including the public `lambda_CV` recipe.
   - `technical-reference/index.md`.
   - `method-benchmarking.md`: the ctmle entry points in its survey.
   - `method-evidence/c-tmle-candidate-sequences.md` (S4, S5): the "What was compared" table for
     two laws and four covariates; the replay gates; the descriptive paired rows. Limitations gains
     three rows. (1) "A green coverage or SE-ratio row says nothing about F18. Where the outcome
     model is correct, Ju et al. (2018) Lemma 2 gives `Delta(P1) = 0`, so coverage holds
     conditionally on the outcome fit and its limit, which F18's reopening condition excludes.
     Where the outcome model is wrong, one law's coverage bounds no remainder term." (2) "The
     multi-arm lasso cell tests the unpenalized end of the path, which it reported on every smoke
     seed. It does not test interior selection at three arms." (3) "On these laws the lasso final
     step returns to the unpenalized end on most fits, so the lasso estimate and plain TMLE are
     close in distribution. The replay gates, not the truth gates, show that the sequence is
     built as R builds it."
   - The docstrings, in numpydoc form. `CollaborativeTMLEMethod` is on the example spine.
8. Run the study once: `python -m tests.canonical.ctmle_sequences.regenerate`. Then:
   - fill the evidence page's generated blocks (`python -m tests.studies.evidence.document`), with
     measured values through `claims.py`, including the adapter count, the replay counts and the
     `property-selection.csv` distributions;
   - update `evidence.md` and add the `validation-grid.md` row;
   - regenerate the red-cell ledger (`python -m tests.studies.evidence.red_cells`) and update the
     owners table.
9. Edit the roadmap:
   - Delete the X16 grid row and section.
   - F18 text and the future-investigations row name the five paths.
   - F18 sources row "Ju et al. (2018)": add "Corollary 4 gives the LASSO-C-TMLE expansion, whose
     extra term Lemma 2 makes zero under a consistent outcome regression and product rate. The
     paper gives no estimator of it otherwise. The shipped lasso path lies outside its conditions."
   - F18 acceptance names this study's `selector_necessity` cells.
   - F18 reopening condition (linear-remainder plan screen, `PLAN-SCREEN-LINEAR-REMAINDER.md`
     section X16; `LINEAR-REMAINDER-AUDIT.md`, C-TMLE selector row). Add this sentence to F18:
     "A result that reopens a selector path, including `lasso` and `learners`, must bound the
     adaptive-mechanism term, or Ju et al. (2018)'s `Delta(P1)`, without conditioning on the pair
     `(Q̄_n, Q̄_0)`, or must show that the term is a product. A term that is linear in
     `g_n − g_0` when `Q̄` is wrong does not qualify." 
   - Add **X30** (main grid, right after X16) and **F29** (future investigations), as in 5 Q1.
   - Add X22 (h) (Q2).
   - Fix every cross-reference to `#x16-...`.

   Then run `ruff format .`, `ruff check .`, mypy and `pytest -q -n auto --dist loadgroup`. Run
   `python -m tests.prose`, review each finding, run `--update`, and judge `tests/prose-report.md`.
   Run `nox -s docs`.
10. `git merge origin/main`, rerun the fast suite, open the PR, and confirm `gh pr view --json
    mergeable` is `MERGEABLE`.

---

## 5. Risks and open questions

### Q1. `ctmletype` 2 and 3 (orchestrator decision)

Neither type ships in X16. Each type is classified honestly:

**X30, "C-TMLE0: one fluctuation with a derivative clever covariate" (type 3).** A beta row
right after X16.

- Published algorithm: C-LASSO Appendix B, Algorithm 2 (PDF pp. 23-24), and Ju, Chambaz and van
  der Laan (2018) Section 4.2, LASSO-PSEUDO-C-TMLE (pp. 16-17).
- Every step is standard: a TMLE whose submodel adds the derivative columns
  `1{A=a} (g_a - g_a+) / g_a^2`. The derivative is a finite difference between two declared
  mechanisms.
- Comparator: `ctmleGlmnet`/`ctmleGeneral(ctmletype=3)`, with `g1W` and `g1WPrev`
  (`ctmle_glmnet.R:115-201`, `ctmle_general.R:168-252`).
- Plug-in diagnostic only. No candidate sequence and no CV.
- Work: a `2K`-column submodel through `build_submodel`/`apply` for every estimand, arm count,
  weight and missing-outcome composition, and an input contract for `g1WPrev`.
- The X16 witness image and runner pattern carry over.

**F29, "the `ctmleGlmnet` type-2 path" (type 2).** A future-investigation row. Missing published
result: an algorithm that defines the type-2 sequence and its fluctuation.

- The roxygen reads "See more details in !!!" (`ctmle_glmnet.R:11-12`). C-LASSO describes only
  C-TMLE1 and C-TMLE0.
- The R code is internally inconsistent: the finite difference uses `lambdas_remaining[j-1]` or
  `+0.005` in construction (`functions_glmnet.R:151-155`), and `lambdas[i-1]` in evaluation
  (lines 36-40). The shift is an absolute 0.005 in penalty units.
- `ctmleGeneral` type 2 errors, because `eps_try` is undefined (`functions_general.R:34-36`).
- Current boundary: `strategy="lasso"` runs the C-TMLE1 construction only. No keyword selects a
  type-2 path.

### Remaining questions and risks

| id | question or risk | decision |
| --- | --- | --- |
| Q2 | `Wg=` | X22 part (h) (accepted) |
| Q3 | public L1 learner | private (accepted). The `lambda_CV` recipe uses public scikit-learn |
| Q4 | default grid start | `lambda_max` (accepted) |
| Q5 | paired construction: `penalty=False` against `PEN=FALSE` with R's always-on construction penalty | the selector study's declared convention. The fixture checks the penalized construction exactly |
| Q6 | SL-C-TMLE (Ju et al. 2019, Algorithm 4) | out. It is not a comparator feature, and no shipped refusal covers it. No row |
| R1 | runtime: `O(K^2)` fluctuations per layer | warm-started paths, cache per tag, the fluctuation-count test, small grids in tests and cells, the smoke-measured budget |
| R2 | R's CV leak (quirk 2) makes the type-1 adapter close to universal, so the selected estimates are not comparable | rev 2.2: the selected-estimate pairing is descriptive; the replay gates compare the construction and the final step on identical inputs (3.4.2); the adapter rate is published and not gated; `X16-sequence-reading` declared before the run |
| R3 | merge conflicts with X17 in `ctmle.py` and `_inference_status.py` | start after X17 and X29 merge; pins first |
| R4 | the `selector_necessity` positive cells may be red, as in both selector studies (standardized bias 0.217 there, margin 0.25) | rev 2.2: `learners_collaborative` is a declared expected red (pass probability 0.05); `lasso_collaborative` has no pass claim; F18 owns both, because a point bias of this size is the selection term `Delta(P1)` that F18's acceptance asks a result to account for. The RMSE leg is gated on its bootstrap upper bound |
| R6 | the replay flags (`near_tie`, `clip`) leave too few unflagged replicates, or a seam appears in unflagged ones | the smoke records the flag rates and the largest gaps; the gate needs 400 unflagged replicates per scenario; a smoke gap above 1e-7 stops the declaration for re-review |
| R7 | the calibrated laws were tuned on disposable seeds | the pilot stream reruns the probe in the declaration step, and a fast test asserts every floor of 3.4.3 from `power-probe.csv` before the run. No law moves after the run |
| R5 | a reviewer-recalled `glmnet` fact is wrong | 3.5 confirms each fact before the declaration, and any change is re-reviewed |

---

## Review disposition (X16-plan-review.md, 19 findings)

| # | sev | disposition | where |
| --- | --- | --- | --- |
| 1 | High | adopted. Coordinate descent with a Newton polish; KKT `<= 1e-10`; objective identity on `glmnet`'s coefficients; prediction tolerance from the measured self-gap; mutation discrimination including the sample-SD mutation | 1.2.1, 3.2, 3.3 |
| 2 | High | adopted. The fixture feeds R's own internal arrays; accepted penalties are exact and estimates agree to 1e-6; the measured-gap tolerance is dropped from the construction rows | 3.2 |
| 3 | High | adopted, option (a): `glmnet.control(fdev = 0, devmax = 1)` in the runner and the fixture, path minima recorded, the clamp declared | 1.4 quirk 4, 3.2, 3.4, 3.5 |
| 4 | High | adopted. Quirk 2 is declared; the runner emits `best_k`, `n_candidates` and `adapter_used`; the smoke measures the adapter rate; verdicts over all replicates plus one descriptive non-adapter comparison; reading order pre-declared for `X16-sequence-reading` | 1.4, 3.4, 3.5 |
| 5 | Medium | adopted in substance. The adapter uses `varDstar_origscale/n`, and it rethrows unless `best_k` is last. For `binary_learners`, R's inference columns pair R's own `detailed=TRUE` `varDstar` instead of `var.psi`, so the first-covariate `ICg` quirk never enters a verdict. That is a third option, consistent with the finding's intent. "Up to `n/(n-1)`" is added | 1.4, 2.4, 3.4 |
| 6 | Medium | adopted: a coarse fixture grid; separation and argmin-margin assertions; per-replicate separation assertions in the study; the rationale restated | 1.4 quirk 5, 3.2, 3.4 |
| 7 | Medium | adopted: package `alpha=0.995`, interior assertions, GLM `Q` in `[0.02, 0.98]`, no seam | 3.2 |
| 8 | Medium | adopted: symmetric multinomial, `lambda_max` over `j` and `k`, predictions only, KKT on the symmetric objective, reference-coded penalty-0 terminal | 1.2.1, 3.3 W6 |
| 9 | Medium | adopted: non-negative user grid, 0 only last, no append for a user grid, the default grid appends 0, a non-convergence error naming the layer, a tight independent fit in W4 | 1.2.1, 2.4, 3.3 |
| 10 | Medium | adopted: a misspecified-propensity law for the outcome-correct cells, misspecified learners named, the multi-arm law named with its truncation share, RMSE constants stated, the fit count corrected to 7,600 | 3.4 |
| 11 | Medium | orchestrator decision: **accept** the `(full, cv)` pair with an explicit split (preferred option). `binary_learners` now pairs on one split and near-identical arrays | 1.2.2, 2.4, 3.4, W9 |
| 12 | Medium | adopted: the paper/R difference recorded, a mutation added, the unpenalized final-step loss stated, W3 restated | 1.3, 3.3 |
| 13 | Medium | adopted: Lemma 2 wording, the outside-Corollary-4 sentence, published-locator verification in step 7 | 1.3, 4 (7, 9) |
| 14 | Medium | adopted: a wider pin set, more pinned fields, a committed-replicate re-fit | 2.2 |
| 15 | Low | adopted: `selected`/`final` semantics everywhere, the reason text, the file table, `Parameters` docs | 1.2.3, 2.1, 2.4 |
| 16 | Low | adopted: grid wording, per-training-set standardization, the short circuit, the fluctuation-count test and recorded timing, the public recipe in the fast tier | 1.2.1, 2.3, 3.3 |
| 17 | Low | adopted: the empty list is admitted as TMLE (generous rule, X18 j); the monotonicity diagnostic; the `FrozenEstimator` note | 1.2.3, 2.4, W10 |
| 18 | Low | adopted: the `n_train/n` difference, the measured paired SD, a separate R budget, the seed collision check | 1.4 quirk 8, 3.4 |
| 19 | — | orchestrator decision: types 2 and 3 stay out. Type 3 gets X30, right after X16 (published algorithm, standard steps). Type 2 goes to F29 in future investigations (no published algorithm) | 5 Q1 |

No finding was rejected. Code confirmed the two code claims checked here:
`shrink_probabilities` refuses `alpha >= 1` (`utils/bounds.py:71`), and the multi-arm selector
constant is 0.80 (`multi_arm_ctmle_selector_properties.py:36`).

## Orchestrator decisions (2026-10-06)

- Array refusal: **accept** `ctmleGeneral`'s `(full, cv)` array pair with an explicit selection
  split (generous rule; matches R).
- Q1: types 2 and 3 stay out of X16. A type with a published algorithm and only standard steps
  gets one new beta row right after X16 (type 3: X30). A type with no published algorithm goes to
  the future-investigations grid, with its missing result stated (type 2: F29).
- The R smoke must confirm the `glmnet` facts before the declaration (3.5).
- Q2-Q4 accepted as proposed.
- Implementation starts after X17 and X29 merge.

## Orchestrator note (2026-10-08): linear-remainder check

Before implementation, check every interval this plan ships against the linear-remainder pattern
in AGENT-BRIEF.md ("Check every interval against the linear-remainder pattern") and
LINEAR-REMAINDER-AUDIT.md. Record the result in the progress file. If an interval is exposed, stop
and report before implementing it.

**Result (2026-10-12, from `PLAN-SCREEN-LINEAR-REMAINDER.md` section X16).** No interval this plan
ships is exposed. The admitted empty-`learners` fit is the ordinary TMLE, with the product
remainder `R2`. The `lasso` and `learners` curves are withheld (`working_mechanism_plugin`), and
the screen rates them "unclear", like the audit's selector row. No detecting cell is needed,
because no interval ships on those paths. The only action is the F18 reopening sentence in
checklist 9.

## Design review disposition (rev 2.2)

`reviews/x16/design-review.md`, at `67155f2`. Every finding is adopted. Numbers are from the
calibration of 3.4.1 unless the row says otherwise.

| finding | resolution | where |
| --- | --- | --- |
| B1 (a) | Two primary laws with the misspecified main-terms GLM (it omits `A W3`), the instrument `W1` and the confounder `W3`, which enters the lasso path at index 4 to 6 on `x16_lasso_law`. Positivity: 8 to 11 percent of `g` outside the bounds; `g` stays in `(0, 1)`. Per-candidate limits spread 1.27 SD (`x16_lasso_law`) and 3.39 SD (`x16_learners_law`), asserted by design tests. Probe (1,200 fits per law): correct bias -0.011 and -0.028 SD; "no final step" +0.266 SD (power 0.9988), "stuck at index 0" +4.05 SD on `learners` (power 1), "no targeting" +1.07 and +5.26 SD (power 1). "No sequence" cannot move a truth gate when the correct estimator passes its own (3.4.1), so the replay and the structural invariants carry it (power about 1). A committed pilot probe reproduces the table before the run | 3.4, 3.4.1, 3.4.3 |
| B1 (b) | Replay gates per replicate: accepted indices exact; candidate estimates and losses, the final step from R's `best_k` and from the package's `selected`, at the fixture's `1e-6`; construction criterion matched to R's always-penalized one. R emits `q_coef`, `g_coef`, `r_accepted`, `cand_est`, `cand_loss` and the `final_r_*`/`final_pkg_*` blocks; the package side is `ctmle_sequence_replay.py` over `harness.selector`, `indexed_path`, `final_candidate`, `FixedLogit`, `smallest_margin` and `interior`. The selected-estimate pairing is descriptive (`paired_role="descriptive"`) | 3.4, 3.4.2 |
| B2 | New `outcome_correct_dgp()` with `f = tanh(W1) tanh(W2)` in both nuisances: constant `Q` with main-terms `g` leaves 3.70 SD at n = 700 (floor 1.0). The KL test becomes a bias witness with a no-`f` control (0.009 SD). Both-wrong controls are `both_wrong_lasso` and `both_wrong_learners` with `DummyRegressor` (4.48 and 4.27 SD, discriminated with power 1). Outcome-correct cells: -0.042 and -0.043 SD (pass 0.99999) | 3.4.3 |
| S1 | The adapter needs the quirk-7 error text and the rebuilt last index. `rebuild_type1` runs on every completed replicate and on the completed witness seeds, and must agree exactly | 3.4, 3.5 facts 6 and 10, checklist 5 |
| S2 | Expected adapter rate restated: close to every `binary_lasso` replicate (probe 10/10; about 0 of 800 compared, 95% upper bound about 207). `r-selection.csv` carries the package's `selected`, `final` and accepted indices beside R's `best_k`. `claims.py` renders 0 compared replicates; the interval is labelled conditional; the rate is published and not gated | 3.4 |
| S3 | `learners_collaborative` is a declared expected red at the precedent 0.217 SD (pass probability 0.05); `lasso_collaborative` has no pass claim. The RMSE leg gates its paired bootstrap 99% upper bound (precedent 0.241). F18 keeps both, with the reason stated in R4 | 3.4.3, R4 |
| S4 | Limitations text on the evidence page: green coverage and SE rows say nothing about F18 | checklist 7 |
| S5 | `property-selection.csv` publishes `selected` and `final`; the multi-arm claim is limited to the unpenalized end | 3.4.3, checklist 7 |
| N1 | "selects the penalty 0" becomes "CV-selected" in the README and on the page | checklist 5 |
| N2 | `LEARNER_ENTRIES = (2, 4, 16, 19)` on the `x16_learners_law` grid: limits 3.35, 1.99, -0.01, -0.03 SD | 3.4, 3.4.1 |
| N3 | The RMSE clause gets a Monte Carlo bound; the control's `rmse_ratio` is NaN | 3.4.3 |

Two points stay open, and the plan states them rather than claiming more:

- The family pass probability is 0.9993 at the probe's point estimates and about 0.95 if every
  input sits at its 95% Monte Carlo bound. The pilot (3.4.1) re-estimates it on the record's own
  stream before the declaration.
- The multi-arm and treatment-correct inputs are stand-ins (a TMLE at the lasso end), not probes
  of the cells themselves. The smoke reports each cell's bias before the declaration.

