# X16 plan: C-TMLE candidate sequences (rev 2.1)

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

| item | declaration |
| --- | --- |
| record | name `C-TMLE candidate sequences`; slug `canonical-ctmle-sequences`; page `docs/technical-reference/method-evidence/c-tmle-candidate-sequences.md`; implementation `cleverly-ctmle-sequences`; reference `r-ctmle`; `Margins()` defaults; `publication_policy="reporting"`, declared before the run |
| reference | `ctmle` 0.1.2 at `18de559`; image from the `tests/canonical/ctmle_selector` context (unchanged Dockerfile); `Reference(mount_runner=True, build_context=..., runner_root=tests/canonical/ctmle_sequences, runner="run_ctmle_sequences.R", extra_files=("lambdas.csv", "make_r_folds.R", "r_folds.csv.gz"))`. The runner calls `glmnet.control(fdev = 0, devmax = 1)`: a declared adapter setting that runs the full path to `lambda_max * 1e-4` (finding 3, option a). It also records `min(gbw$lambda)` for every full-sample and training-fold path |
| law and truth | the selector study's binary law (`scenario_dgp("binary")`, W1-W3), with the exact ATE from `truth_for`. Own datasets through `draw_replicate` on this record. New `SEED` (20261601 unless the collision test objects) |
| primary scenarios | `binary_lasso` and `binary_learners`, estimand `ate`, n = 2,000, 800 replicates each |
| `binary_lasso` | Package: `strategy="lasso", lambdas=STUDY_LAMBDAS + (0,)`, `LogisticRegression(C=1e6)` outcome, in sample, `selection_folds=5`, `selection_inner_folds=2`, `penalty=False`, `g_bounds=(0.025, 0.975)`, unstratified (asserted). R: `ctmleGlmnet(lambdas=c(STUDY_LAMBDAS, 0), ctmletype=1, family="binomial", like_type="loglik", gbound=0.025, PEN=FALSE, V=5, folds=` the package's selection folds`)`, with the GLM `Q` of `run_ctmle.R` |
| `binary_learners` (array path; orchestrator decision) | `make_r_folds.R` writes `folds_R` for every replicate: `set.seed(s_r); by(sample(1:n, n), rep(1:5, length = n), list)`. It runs once in the declaration step, and the result is committed as `r_folds.csv.gz`. **Package:** `strategy="learners"`, `selection_split=folds_R`, `treatment_candidates=[PropensityArrays(full, cv)]` for four penalties (`LEARNER_LAMBDAS`). The package's private `L1Logistic` computes the arrays: `full` on all rows, `cv` out of fold on `folds_R`. The terminal is `LogisticRegression(C=1e6)`. **R:** `set.seed(s_r)`, then the runner asserts that its draw equals `r_folds.csv.gz`, which checks the seed trick. It then runs `build_gn_seq` with the README's `SL.glmnet_new` wrappers at the same penalties, plus `SL.glm`, on `folds_R`, then `set.seed(s_r)` and `ctmleGeneral(..., folds=folds_R)`. `cv_general` redraws exactly `folds_R`, because only `glm` runs before line 287. Both sides then share one split and arrays equal to the solver tolerance. Declared differences: the package refits the outcome inside each fold; quirk 2; the package refits its terminal under the split, while R uses `SL.glm`'s `cv` column, which matches on validation rows and differs on training rows. The runner asserts the separation of quirk 5 per replicate, on the `full` and `cv` columns (finding 6). A violation fails the run |
| grid | `lambdas.csv` is read by both sides. It holds 20 log-spaced penalties from `top` down to `top/100`, with `top = 0.8 x` the 1st percentile of `lambda_max` over 50 design draws, so every candidate is a distinct mechanism inside the region where the active set changes. `LEARNER_LAMBDAS` are grid entries 4, 8, 12 and 16. The pre-run design test computes them, and they are committed with the declaration |
| primary rows | `REPLICATE_COLUMNS`. The package's `std_error`/`ci_*` are the plug-in diagnostic (`reported_inference`). R's are paired on the same quantity, R's own plain `D*` variance (finding 5): `var.psi` of the type-1 final step for `binary_lasso`, and `varDstar_origscale[best_k]/n` (a `detailed=TRUE` output) for `binary_learners`, never `var.psi` with its first-covariate `ICg` term. The adapter also uses `varDstar_origscale[best_k]/n`. The two variances agree up to `n/(n-1)`. R `initial_estimate` is the nonzero targeting witness |
| type-1 adapter | `ctmleGlmnet` type 1 errors when `best_k` is the last penalty (quirk 7), and quirk 2 can make this common (finding 4). The runner catches that error only. It rebuilds R's own pieces with `ctmle:::stage2_glmnet` and `ctmle:::cv_glmnet` on the same `Qinit`, using the preamble of `R/ctmle_glmnet.R` copied verbatim and cited by line. It rethrows unless the rebuilt `cv.res$best_k == length(lambdas)`. It then reports `results.all$est[best_k]` with `varDstar_origscale[best_k]/n`, the package's own rule. Per replicate, the runner emits `best_k`, `n_candidates` and `adapter_used` to a side artifact, `r-selection.csv` |
| primary verdicts | framework defaults: bias equivalence (0.25 SD), plug-in coverage floor 0.90 and SE-ratio sanity 0.8-1.2 per implementation; paired mean difference 0.15 SD, RMSE ratio 1.10, coverage difference -0.025, calibration excess 0.05. Verdicts are over all replicates. One descriptive paired comparison over the non-adapter replicates of `binary_lasso` goes to `r-selection-summary.csv` and is cited through `claims.py`. It is not a verdict row (finding 4) |
| property cells | Cross-fitted, bounded twins via `bounded_twin`, `q_bounds`, unstratified, `n_folds=5`, `selection_folds=3`, inner 2, default grid replaced by a 12-penalty user grid ending at 0 (cost). The cells are listed in the next table (finding 10). Seed block 16_100-16_400 (confirm unused) |
| no rejection cells | the study has no type-I or power cell, because no test is licensed on these paths. The power-cell sizing rule is therefore not triggered. A rejection cell added in review needs a power cell whose exact-law power, from the declared contrast, efficiency SD and n, is computed in the pre-run design test and reaches the floor before the declaration commit |
| MC error | Primary: bias SE about 7.6e-4 against a margin of 0.0054; coverage 99% half-width about 0.020 against the 0.90 floor. The paired-difference SD is measured on the smoke and recorded in the declaration (finding 18). Properties: 99% bias half-width about 0.074 SD (1,200 reps) and 0.091 SD (800) against 0.25 SD |
| failure rule | Any failed or dropped replication, non-finite estimate, R error outside the adapter, or quirk-5 separation violation fails the run (framework) |
| red-cell policy (declared before the run) | `reporting`. `F18` owns the coverage, SE and `selector_necessity` red cells, and its acceptance text names this study, as it names the two selector studies. A red paired row or a red double-robustness positive cell goes to a standing-record owner, `X16-sequence-reading`. That owner reads the cell first against quirks 2, 4 and 8 and the adapter rate. Its diagnostic is declared in the declaration commit, before the run. Budgets, margins, laws and sizes never move after a verdict is seen |
| budget | Measured on the disposable smoke (10 replicates per cell, n as declared), Python and R separately (finding 18: R refits the default path for every try, so about `K^2/2 x (V + 2)` path fits per replicate). Written into the declaration. Non-control package fits: 7,600 (4 x 1,200 + 2 x 800 + 1 x 1,200); controls: 3,200 (cheap). The expected total is about 15-30 CPU-hours. If the smoke projects more than 40, the grid shrinks before the declaration commit; replicates and margins never shrink. Python and R phases never run together, and no fast suite runs beside the study |
| run | after every input settles (step 8), once, from a pushed `agent/beta-x16` HEAD (run guard) |

Property cells (finding 10):

| family / cell | role | law | learners | n, reps |
| --- | --- | --- | --- | --- |
| `double_robustness/lasso_outcome_correct` | positive | a bounded twin whose outcome regression the declared outcome learner specifies correctly, and whose propensity is not main-terms logistic in the covariates (for example `nonlinear_dgp`'s `nonlinear_logit` propensity, or `linear_dgp` with a `W1*W2` logit term). The design test checks both: the outcome learner's limit at n = 1e5, and the main-terms logistic projection's KL gap above a declared floor. So the whole lasso path is misspecified | correct outcome learner | 700, 1,200 |
| `double_robustness/lasso_treatment_correct` | positive | linear law (main-terms logistic `g`) | `DummyRegressor` outcome | 2,000, 1,200 |
| `double_robustness/learners_outcome_correct` | positive | the `lasso_outcome_correct` law | correct outcome; misspecified declared learners (column-selecting pipelines on W1, then W1+W2) and a misspecified terminal (main-terms logistic) | 700, 1,200 |
| `double_robustness/learners_treatment_correct` | positive | linear law | `DummyRegressor` outcome; declared learners as above; terminal main-terms logistic (correct) | 2,000, 1,200 |
| `double_robustness/both_wrong` | control | the `lasso_outcome_correct` law | `discrete` `((),)`, `DummyRegressor` | 700, 1,200 |
| `selector_necessity/lasso_collaborative`, `selector_necessity/learners_collaborative` | positive | instrument law | `DummyRegressor` | 1,500, 800 |
| `selector_necessity/empty_control` | control | the same seed block | `discrete` `((),)` | 1,500, 800 |
| `multi_arm/lasso_treatment_correct` | positive | `multi_arm_common.law()`, the robustness law. The design test reports its truncation share at `g_bounds` | `DummyRegressor`, multinomial lasso | 2,000, 1,200 |
| `multi_arm/empty_control` | control | the same law | `discrete` `((),)` | 2,000, 1,200 |

The necessity family uses the binary selector constant RMSE ratio `<= 0.50` for each collaborative
cell against the control. The multi-arm family has no RMSE clause. Its control must be
discriminated. The multi-arm selector's 0.80 constant does not apply, because there is no multi-arm
necessity cell.

### 3.5 `glmnet` facts the R smoke must confirm before the declaration

The reviewer recalled these facts from the `glmnet` sources, and no R was run. The R smoke prints
each one, and the declaration commit quotes the output.

1. Accuracy at `thresh=1e-14` against a tighter run (the measured self-gap of 3.2).
2. `predict(s=)` clamps below the path minimum, so `s=0` returns the minimum's coefficients.
3. The default path stops early under the default `glmnet.control`, and with
   `glmnet.control(fdev = 0, devmax = 1)` it reaches 100 values. Record `min(lambda)` on the study
   law, full sample and training folds.
4. `glmnet(x, A)$lambda[1]` equals the `lambda_max` formula (the `fix.lam` first value) to 1e-10.
5. Multinomial `ungrouped` predictions match the symmetric objective, and recentring leaves
   predictions unchanged.
6. `ctmleGlmnet` type 1 errors when `best_k` is the last penalty. Record the error text, for the
   adapter's catch.
7. No RNG call runs between `set.seed(s_r)` and `functions_general.R:287`. Check with `trace`.
8. The adapter rate per scenario, and the paired-difference SD.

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
   empty.
   - Run the disposable smoke outside the artifact directory.
   - Confirm the facts of 3.5.
   - Measure the Python and R budgets, the adapter rate and the paired-difference SD.
6. Make the declaration commit: the grid, `r_folds.csv.gz`, the cells, sizes, seeds and budget, the
   policy, the owners, the `X16-sequence-reading` diagnostic, and the 3.5 outputs. Push
   `agent/beta-x16`.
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
   - The docstrings, in numpydoc form. `CollaborativeTMLEMethod` is on the example spine.
8. Run the study once: `python -m tests.canonical.ctmle_sequences.regenerate`. Then:
   - fill the evidence page's generated blocks (`python -m tests.studies.evidence.document`), with
     measured values through `claims.py`, including the adapter count;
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
| R2 | R's CV leak (quirk 2) makes the type-1 adapter common | adapter rate measured on the smoke; verdicts over all replicates plus a descriptive non-adapter comparison; `X16-sequence-reading` declared before the run |
| R3 | merge conflicts with X17 in `ctmle.py` and `_inference_status.py` | start after X17 and X29 merge; pins first |
| R4 | the `selector_necessity` cells may be red, as in both selector studies (standardized bias 0.217 there, margin 0.25) | F18 ownership declared before the run |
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
