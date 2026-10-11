# X30 plan: C-TMLE0, the derivative clever covariate (`ctmleGlmnet` / `ctmleGeneral` type 3) (rev 2)

Rev 2 adopts `X30-plan-review.md` (17 findings, 1 High) and the orchestrator decisions of
2026-10-07: the ordinary TMLE status is confirmed; `derivative_plugin` exists only through the
revert rule; `targeting="one_step"` is refused with an accurate message. Rev 1 is saved as
`_x30_plan_rev1.md`. The review disposition is at the end.

Row X30, added to the main grid by X16 (rev 2 plan, 5 Q1; X16 review finding 19), right after X16.
Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x30`, branch `agent/beta-x30`, at
`d7727727` (origin/main). **Implementation starts after X16 merges** (X15, X17 and X29 merge before
X16). X30 reuses X16's private L1 solver, default grid, `treatment_candidates=` validation, R witness
image and runner pattern, and X17's status-hook pattern (`super()._inference_status` behind a
declaration-only key).

Sources read first-hand (local, none committed):

| file | content | how read |
| --- | --- | --- |
| `_x16_ctmle_src/ctmle_glmnet.R`, `ctmle_general.R`, `functions.R`, `README.md`, `DESCRIPTION` | `ctmle` 0.1.2 at `18de559` | full text |
| `_x16_src/1706.10029.pdf` | Ju, Wyss, Franklin, Schneeweiss, Häggström, van der Laan, C-LASSO (arXiv v1; published *SMMR* 28(4):1044-1063) | rendered pages 8, 12-14, 23-24 (`_x30_pages/classo_p*.png`) |
| `_x16_src/1804.00102.pdf` | Ju, Chambaz, van der Laan, continuously indexed C-TMLE (arXiv) | rendered pages 8-12, 14-17, 20-21, 28 (`_x30_pages/jcv_p*.png`) |
| worktree `estimators/ctmle.py`, `tmle.py`, `targeting.py`, `_inference_status.py`, `fluctuation/submodel.py`, `iterative.py`, `sensitivity/omitted_variable.py`, `methods.py`, `tests/studies/evidence/registry.py`, `property_verdicts.py`, `docs/roadmap.md`, `docs/references.md` | current code and contracts | read |

PDF page numbers are preprint pages. Checklist step 7 checks each against the published version.

---

## 1. Scope, contract, definition of done

### 1.1 The algorithm (base results and exact locators)

C-TMLE0 is an ordinary TMLE whose logistic fluctuation adds, for each arm, the derivative of that
arm's clever covariate along a one-dimensional path of treatment mechanisms. The derivative is a
finite difference between the fitted mechanism `g` and a partner mechanism `g+`. Nothing is
selected collaboratively. There is no candidate sequence and no selection CV.

| item | content | locator |
| --- | --- | --- |
| definition | "the C-TMLE0 algorithm does not select the PS estimator collaboratively. Instead, it is exactly the same as the TMLE algorithm, except it updates the estimate by equation 6": `logit Q* = logit Q + e1 H_g + e2 H~_g`, `H~ = dH_{g_lambda}/dlambda` at `lambda_k`, printed as `(1-A)/(1-g)^2 d(1-g)/dlambda + A/g^2 dg/dlambda` | C-LASSO Section 4.2, second bullet, equation (6), PDF p. 8 |
| algorithm | 1: initial `Qbar_n^0`. 2: `g_{n,lambda_cv}` by external CV. 3: one targeting step with `H = (1-A)/(1-g) + A/g` and `H~ = -(1-A)/(1-g)^2 (g_{lambda+delta} - g_lambda) + A/g (g_{lambda+delta} - g_lambda)`. 4: return the TMLE | C-LASSO Appendix B, Algorithm 2, PDF pp. 23-24 |
| the goal equation | `P_n d_h D*(Qbar*, G_{n,.}) = 0` together with `P_n D* = 0`, by enriching the fluctuation of `Qbar_n^0` with a derivative direction | Ju, Chambaz and van der Laan (2018) (JCvdL), Section 4.2, PDF p. 17, first display and the sentence before (33) |
| the lasso instance (LASSO-PSEUDO-C-TMLE) | 1: the `cv.glmnet` path, `nlambda=100`, `h_n = lambda.min`. 2: "Choose arbitrarily `h+_n in argmin{|h - h_n| : h in H100, h != h_n}`", `G'+ = (G_{h+} - G_h)/(h+ - h)`. 3: fluctuate with `C(G)(1, G')` of (33) | JCvdL Section 4.2 steps 1-3, PDF p. 17; (19)-(21) on pp. 8-9 |
| R comparator | `if(ctmletype == 3)`: bound `g1W` and `g1WPrev` to `[gbound, 1-gbound]`; `H1W = A/g1`, `H0W = (1-A)/g0`; `ddg1 = g1 - g1Prev`, `ddg0 = g0 - g0Prev`, zeros replaced by `1e-10`; `ddH1W = A/g1^2 ddg1`, `ddH0W = (1-A)/g0^2 ddg0`; one `glm(Y ~ -1 + offset(QAW) + H0W + H1W + ddH0W + ddH1W, binomial)`; update `QAW`, `Q0W`, `Q1W`; `est`, plain `Dstar`, `var.psi = var(Dstar)/n * diff(ab)^2`, Wald CI, p-value | `R/ctmle_glmnet.R` lines 115-201 (bound 133-136, columns 138-148, fit 150-153, update 155-162, est 164-166, `Dstar` 169-170, `var.psi` 173-174, p-value 197); `R/ctmle_general.R` lines 168-252, the same code |
| R usage | `gcv` at `lambda.min`; `gcvPrev` by `predict.cv.glmnet(s = lambda.min * (1 + 5e-2))`, which interpolates the path (`exact = FALSE`); both bounded; then `ctmleGlmnet(ctmletype=3, g1W=gcv, g1WPrev=gcvPrev)` | `ctmle` README lines 220-235 |

**Discrepancies between the sources (the published derivation `P_n d_h D* = 0` governs).**

| # | discrepancy | resolution |
| --- | --- | --- |
| D1 | Algorithm 2 (p. 24) prints `A/g (g_{lambda+delta} - g_lambda)`, without the square. Equation (6) (p. 8) and R (line 147) use `A/g^2` | the square, because `H~ = dH/dlambda`. Mutation M2 |
| D2 | JCvdL (33) (p. 17) prints the second direction as `C(G) G' = (2A-1) G'/lG`. The stated goal is `P_n d_h D* = 0`, and `d_h C(G_h) = -G'/lG^2` (from (19), p. 8). The two combined directions differ by the row-varying factor `-(2A-1) lG`. Per arm, (33) gives `A G'/G` and `-(1-A) G'/(1-G)`, which is the M2 span | the derivative of the clever covariate, as R. Mutation M3 (the two-column printed form) |
| D3 | C-LASSO (6) uses one combined `H` and one `H~` (two coefficients). R splits each by arm (four coefficients) | the per-arm split (`2K` columns). Its span contains every combined pair (W1c) |
| D4 | partner choice: `lambda + delta` (C-LASSO), the nearest grid neighbour divided by `h+ - h` (JCvdL), an interpolated `lambda.min * 1.05` (README), any `g1WPrev` (R) | each derivative column enters only through its span, so sign and scale do not matter (W3). Only the partner mechanism matters. The internal default follows JCvdL step 2 |
| D5 | Algorithm 2 prints `H = (1-A)/(1-g) + A/g`, a sum and not the ATE covariate `A/g - (1-A)/(1-g)`. Equation (6) is `-d/dlambda` of that sum, so its two arm terms have opposite signs. JCvdL's `d_h C = -G'/lG^2` has the same sign on both arms. The combined (6) and the combined JCvdL direction therefore differ | the per-arm split contains both combined forms (D3). Mutation M12 |

### 1.2 What this row adds

| API | mechanism `g` | partner `g+` | comparator |
| --- | --- | --- | --- |
| `CTMLE(strategy="derivative")` (`lambdas=None`) | X16's L1 logistic at `lambda_cv`, chosen by `learner_folds`-fold weighted deviance CV over X16's default grid (fixed once on the analysis sample) on each training set | the nearest grid neighbour of `lambda_cv` in absolute distance (JCvdL step 2): the next smaller penalty on the log grid, and the next larger one at the last grid value (penalty 0) | C-LASSO Algorithm 2; JCvdL Section 4.2 |
| `CTMLE(strategy="derivative", lambdas=(lam, lam_plus))` | X16's L1 logistic at `lam` | the same at `lam_plus` (either larger or smaller) | `ctmleGlmnet(ctmletype=3)` with `g1W`, `g1WPrev` from `glmnet` at the two penalties |
| `CTMLE(strategy="derivative", treatment_candidates=(g_entry, partner_entry))` | entry 0: an unfitted learner, or a full-sample probability array | entry 1, the same kinds | `ctmleGeneral(ctmletype=3, g1W=, g1WPrev=)`, `ctmleGlmnet(ctmletype=3, g1W=, g1WPrev=)` |

- The fluctuation is the `mean` submodel (`K` columns `h_a`) plus `K` derivative columns
  `dh_a = h_a * r_a`, with `r_a = (g_a - g+_a)/g_a` built from the **bounded** `g` and the **bounded**
  `g+` (both at `g_bounds`). For complete data, `dh_a = 1{A=a} (g_a - g+_a)/g_a^2`, which is R's
  `ddH1W`/`ddH0W`, sign included. The counterfactual block of arm `a` gets `r_a / (g_a pi_a)`.
  Multiplying `h_a` by `r_a` is the chain rule for `d/dh [1/(g_{a,h} pi_a)]`, so the same
  construction covers in-sample missing outcomes.
- **Column normalization (review 6).** Before the solve, each `dh_a` column (observed and
  counterfactual) is divided by its root mean square over the rows with `A = a` and an observed
  outcome. W3 proves the fit does not change. `epsilon` is reported on R's scale, multiplied back.
- One `solve_submodel` call on all rows (pooled over outer folds when cross-fitted, no fold-local
  update) fits the `2K` coefficients with the iterative logistic or linear solver. The targeted fit
  becomes `targeting_outcome`. The shipped pooled continuation then runs the ordinary `K`-column
  fluctuation from it. Its gradient is already below `tol`, so `_newton_logistic` returns `epsilon`
  exactly 0 at its first check (`iterative.py:735-737`).
- **The reported curve** is `D*(Q*, g_n)` with the bounded `g` only. The derivative columns enter
  `Q*` and never the curve. R's `Dstar` (`ctmle_glmnet.R:169-170`) is the same curve, and the
  fixture compares it.
- The partner is fitted on exactly the rows `g` is fitted on, in every outer fold. A learner entry
  is fitted like the ordinary treatment learner. The partner predictions are stored with the
  nuisances (2.3), so `retarget` and the OVB bound rebuild the same fit.
- Compositions accepted: in sample and cross-fitted; `K >= 2` (the symmetric multinomial lasso of
  X16); every estimand `CTMLE` accepts; fixed weights; in-sample missing outcomes (`delta=`);
  `repeats=`; `n_bootstrap=` (learner and lasso sources); `fluctuation="linear"`; the
  `random_common_cause` refit and `variable_importance` (learner and lasso sources); `id=`; the
  OVB plug-in bound (learner and lasso sources); `retarget` and `truncation_curve` (2.3).
- Compositions refused with the shipped `CTMLE` messages: `targeting_scheme="fold"`,
  `cv_evaluation=True`, `learned_rule=`, `incremental=`, a continuous dose, an intermediate outcome,
  `att`/`atc`, cross-fitted arm-indexed missing outcomes, and a data-declared known mechanism (X15's
  `CTMLE` refusal). `strata=` follows whatever `CTMLE` does after X29 (checklist 0); an admission
  stratifies the `2K` submodel (finite partition). New refusals: 2.4 (20 rows).

### 1.3 Inference (decision: the ordinary TMLE status)

No C-TMLE0-specific theorem is published. F18's boundary does not apply: F18 is inference after a
stopping index chosen by a targeted loss, and C-TMLE0 selects nothing collaboratively (C-LASSO
p. 8). The interval rests on the ordinary TMLE result. The status is
`super()._inference_status(data)`: `influence_curve`, or `estimated_weight_plugin`,
`few_cluster_plugin` as for `TMLE`.

| item | content |
| --- | --- |
| base result (in sample) | van der Laan and Rubin (2006), Sections 1 and 3: a TMLE fluctuates along a submodel whose scores span every component of the influence curve. Section 4.2, article pp. 24-25: the expansion, remainder, Donsker and `L2` conditions (`references.md` line 19) |
| base result (cross-fitted) | Zheng and van der Laan (2011), Section 2, pp. 2-3, Theorems 1-2: a pooled TMLE with a finite-dimensional fluctuation and initial estimators restricted only by limits and rates. The pooled `2K` fluctuation over out-of-fold `Qbar_n`, `g_n`, `g+_n` is that estimator; no fold-local update occurs |
| the EIF equation | the `2K` columns contain the `K` columns `h_a` (`submodel.py:463-477`). A logistic MLE with an offset solves every column's score equation, so `P_n h_a (Y - Q*) = 0` for each arm, and the plug-in mean gives `P_n D*(Q*, g_n) = 0`. The continuation re-solves the `h_a` equations if the `2K` solve stops early |
| the expansion | `psi_n - psi_0 = (P_n - P_0) D*(Q*, g_n) + R2(Q*, g_n)`, with `R2 = sum_a P_0 (g_0a pi_0a / (g_na pi_na) - 1)(Qbar_0a - Q*_a)` (`submodel.py:85-91`). It does not depend on how `Q*` was built |
| `Q*` stays consistent (function-level argument) | `Q*` minimizes the empirical risk over a `2K`-dimensional parametric fluctuation of `Qbar_n` through `Qbar_n`, with directions bounded after `g_bounds`. Its KL risk is therefore at most that of `Qbar_n` plus `O_p(K/n)`. No Gram condition on the columns is needed. The class is Donsker in sample when `Qbar_n`, `g_n` and `g+_n` are |
| why `lambda_cv` is not an F18 selection | `lambda_cv` minimizes a cross-validated **treatment** deviance. It never reads `Y` or a targeted fit. It is a nuisance estimator of the same kind as `LogisticRegressionCV` or a Super Learner treatment learner, which the `TMLE` status already admits. The partner is a deterministic function of `lambda_cv` and the grid. The Eligibility sentence on data-adaptive selection concerns a targeted-loss selection and does not bind here |
| the reported curve | `D*(Q*, g_n)` with the bounded `g`. Under condition (ii) the influence curve is the nonparametric EIF `D*(Qbar_0, g_0)`. The g-estimation term appears only when `Qbar_n` is inconsistent, the regime the status does not claim |
| inherited conditions | (i) `P_n D*(Q*, g_n) = o_p(n^-1/2)`: solved by the `h_a` columns. (ii) `Qbar_n` and `g_n` converge in `L2(P0)` to `Qbar_0` and `g_0`, and the product of rates is `o_p(n^-1/2)`. For the internal lasso, `g_n` is consistent when `g_0` is main-terms logistic in the covariates. (iii) The Donsker condition in sample, or cross-fitting. (iv) Positivity: `g_0` lies inside `g_bounds`, and the partner is bounded by the same `g_bounds`. (v) Each arm's derivative column is neither zero nor a constant multiple of `h_a` on its fitted rows (refused, 2.4), and the `2K` solve converges (refused otherwise). (vi) iid rows or independent clusters, and fixed known weights |
| what is not claimed | the collaborative claim that the interval holds when `Qbar_n` is inconsistent. C-LASSO Section 4.2 asserts asymptotic linearity by citation. JCvdL Section 5.3 (p. 20) applies Corollary 4 to "both" collaborative TMLEs, but Corollary 4 (p. 15) covers (31)-(32) under B1-B5 and C1-C4, and the pseudo estimator uses `lambda.min` and a finite difference instead. That claim stays with F18 (step 9) |
| the sources' own warnings | C-LASSO Section 6.4, Table 3 (pp. 12-13): C-TMLE0 covers 0.920 and 0.872 with `Qbar` fitted on 10 or 20 of 40 confounders (Section 6.1, p. 10). Section 6.5.1 (p. 14): "the relatively poor CI coverage of C-TMLE0 might be due to its under-estimated standard error". JCvdL Section 5.4 (p. 28): "The rather poor performance in terms of empirical coverage of the CIs based on the LASSO-C-TMLE and LASSO-PSEUDO-C-TMLE estimators may be due to the apparent failure in estimating well their variance", with a `Qbar` that is "necessarily mis-specified" (Section 5.2, p. 19). Both sit outside condition (ii). The contract quotes them |
| record | a natural-extension verdict row (next free letter). It states that the record **restates the base result and adds no new step**: name "C-TMLE0 derivative columns"; refusal before: none (new strategy); base: the two results above; steps: none beyond the base (the per-arm indicator reduction and the `1/pi_a` chain rule are those the shipped `TMLE` already uses); objection search: the four warnings (outside condition (ii)), D1, D2 and D5 (printing defects that `P_n d_h D* = 0` resolves), and the `lambda_cv` sentence above; verdict "qualifies"; owner X30 |
| revert rule | declared before the run (3.4). It is the only route to `derivative_plugin` |

### 1.4 Parity table (`ctmle` 0.1.2 at `18de559`)

| comparator feature | cleverly after X30 | status |
| --- | --- | --- |
| `ctmleGlmnet(ctmletype=3, g1W, g1WPrev)` | `strategy="derivative", treatment_candidates=(g1W, g1WPrev)` with arrays, or `lambdas=(lam, lam_plus)` | X30 |
| `ctmleGeneral(ctmletype=3, g1W, g1WPrev)` | the same (R runs identical code) | X30 |
| README usage: `cv.glmnet` `lambda.min`, interpolated partner at `lambda.min * 1.05` | `lambdas=None`: CV over the default grid; partner = the nearest grid neighbour, a smaller penalty (JCvdL step 2). Declared differences: the partner rule, interpolation, and the package's appended penalty 0 | X30 |
| `est`, `var.psi`, `CI`, `pvalue` | `estimate`, `std_error`, `ci`, `pvalue`. `var.psi = std_error^2 * n/(n-1)`, because R's `Dstar` has mean 0 by the score equations | X30 |
| `ctmleGlmnet(ctmletype=2)` | none | F29 (unchanged) |
| binary treatment, ATE, no weights, no missing outcome, one logistic fit | `K >= 2`, every `CTMLE` estimand, fixed weights, in-sample missing outcomes, cross-fitting, clusters, the linear fluctuation | beyond R |

R quirks recorded and not reproduced (docs, study README, `collaborative-tmle.md`):

1. Rows with `ddg == 0` get `1e-10` (`ctmle_glmnet.R:143, 145`; `ctmle_general.R:196, 198`). The
   package leaves those rows at 0. Such a row has both mechanisms clipped at the same bound.
2. `fluctuation=` and `family=` are ignored: type 3 always fits the logistic fluctuation on the
   `[0, 1]`-scaled outcome (lines 111, 128, 150-153). The package honours `fluctuation="linear"`.
3. No bound after the update (lines 155-162). The package shrinks at `alpha`, a no-op on the fixture.
4. A missing outcome enters as 0 (`Ystar[is.na(Ystar)] <- 0`, line 105). The package uses `delta=`.
5. `glm` drops an aliased column when `g1W == g1WPrev`, and `est` becomes `NA`. The package refuses.
6. `var.psi` uses `var()` (`n - 1`), hence the `n/(n-1)` factor.
7. The error text "For cglmeGlmnet type 3 needs inute g1W and g1WPrev" (line 120).

### 1.5 Definition of done

- `strategy="derivative"` ships with the three sources, the 20 messages of 2.4 and the TMLE
  status. Every other strategy is bit-identical on X16's pin set.
- The R witness fixture (3.2) passes at its declared tolerances.
- The nonzero witnesses and mutation controls of 3.3 exist. Each mutation was run once, serially,
  from a hash-verified backup. It failed, and its effect size is recorded.
- The registered study `ctmle-derivative` (3.4) is declared before its run. It runs once, last, and
  is published under `reporting` with every red cell owned and the declared reading applied.
- Docs, the verdict row, `references.md`, the parity table, the prose ledger, `nox -s docs`, ruff,
  mypy and the fast suite pass. CI is green, and the PR reads MERGEABLE.
- X30 leaves `docs/roadmap.md`. F18 names the unclaimed Q-inconsistent reading. F22's row is
  narrowed to the selector and outcome-adaptive paths.

---

## 2. Design

### 2.1 Files

| file | change |
| --- | --- |
| `src/cleverly/estimators/ctmle.py` | `"derivative"` in `CTMLEStrategy`; validation (2.4); `_derivative_nuisances` (mechanism pair per training set, one solve); `_derivative_update` (the pure seam, 2.3); `CTMLEDerivativeFit`; the status hook; the cluster branch of `_resolve_estimands_for_data`; `_retarget_detailed` (2.3); the `_selector_only_overrides` sentence; the `logistic_plugin` fragment; module and class docstrings |
| `src/cleverly/estimators/_nuisance.py` | `NuisanceEstimates.treatment_partner: Propensity | None` (out of fold when cross-fitted), carried by `subset`, save and load |
| `src/cleverly/learners/_l1_logistic.py` (X16) | `cv_penalty(X, A, w, grid, folds) -> (index, risk)`: weighted binomial or multinomial deviance, warm-started per fold; `nearest_neighbour(grid, index)` |
| `src/cleverly/fluctuation/submodel.py` | `derivative_columns(submodel, ratio) -> Submodel`, with `ratio` the `(n, K)` array `r_a`: appends the normalized `dh_a` to `observed` and to each arm block; names `dh{arm}`; returns the normalization factors; `arm_columns` unchanged |
| `src/cleverly/estimators/tmle.py` | X17's `_bootstrap_inferential` hook: `derivative` returns the `TMLE` value |
| `src/cleverly/sensitivity/omitted_variable.py` | `_refuse_selected_mechanism` (lines 339-351) branches on `CTMLEDerivativeFit` and admits the lasso and learner sources; arrays meet the refit message for `benchmark` |
| `src/cleverly/variable_importance.py:172` | admit lasso and learner sources; arrays refuse with the refit message |
| `src/cleverly/methods.py` | `CollaborativeTMLEMethod` passes `strategy="derivative"`, `lambdas`, `treatment_candidates`; docstrings |
| `tests/canonical/ctmle_derivative_witness/` (new) | R witness fixture (3.2) |
| `tests/canonical/ctmle_derivative/`, `tests/studies/canonical_ctmle_derivative.py`, `tests/studies/ctmle_derivative_properties.py` (new) | the registered study (3.4) |
| `tests/unit/test_ctmle_derivative.py` (new), `tests/e2e/test_ctmle.py`, `test_capability_row_predicates.py`, `test_inference_status_registry.py`, the OVB capability rows, every strategy sweep (grep `"lasso", "learners"` after X16) | tests |

**Strategy branch sites (review 12).** Each site is classified by the question it asks. The count
is 8 in `ctmle.py` at `d7727727`, plus `tmle.py:983` and `methods.py:595`; step 0 re-counts after
X16.

| question | predicate | `derivative` takes |
| --- | --- | --- |
| does the strategy draw selection folds? (`tmle.py:983` fold policy, `methods.py:595`, `_preflight_selection_folds`, the selector path in `_nuisances`) | `is_selector_strategy` | the non-selector path, as `oat` |
| does the strategy fit the outcome-adaptive mechanism? (`_outcome_adaptive_nuisances`, `oat_design`, the OAT cluster reason) | explicit `== "oat"` | not `oat` |
| status | the hook of 2.5 | the `TMLE` status |
| messages (`ctmle_estimand=`, `_selector_only_overrides`) | per strategy | the 2.4 texts |

### 2.2 The mechanism pair

| source | in sample | cross-fitted (outer fold `v`) |
| --- | --- | --- |
| `lambdas=None` | grid from X16 `default_penalty_grid` on the analysis sample; `cv_penalty` over `learner_folds` folds drawn by `make_folds` (the same seed rule, `cluster=data.cluster`); `g`, `g+` refit on all rows | the same grid; `cv_penalty` inside fold `v`'s training rows; `g`, `g+` fitted on them, predicted on fold `v` |
| `lambdas=(lam, lam_plus)` | `penalty_path` at the two values | per training set |
| learner entries | `cross_fit_predictions` like the ordinary treatment learner | the same, on the outer folds |
| array entries | read as given; `cross_fit=False` only | refused |

The partner rule at `lambdas=None`: `argmin_{j != i} |grid[j] - grid[i]|`, ties to the larger
penalty. On the log-spaced default grid with 0 appended this is `i + 1` for `i < len - 1`, and
`len - 2` at the last value. A unit test pins both edges. `lambdas=` under `derivative` is
validated as a pair, separately from X16's strictly decreasing grid rule, because the README
partner is the larger penalty. No keyword passes a CV grid (review 10, option a).

### 2.3 The update (the exactness seam) and its reuse

```
_derivative_update(scaled, initial, g, g_plus, data, bounds, spec, weights) -> (targeted, epsilon, scores)
    base  = build_submodel(data, replace(nuisance, propensity=g), "mean", bounds=bounds, ...)
    r_a   = (bounded(g)_a - bounded(g_plus)_a) / bounded(g)_a           # per arm, per row
    rows_a = rows with A = a and an observed outcome
    if max |r_a| on rows_a <= 1e-12: raise (zero column)
    if max |r_a - mean r_a| on rows_a <= 1e-12 * max |r_a|: raise (constant factor)
    sub, scale = derivative_columns(base, r)                             # 2K columns, dh_a normalized
    fluct = solve_submodel(scaled, initial, sub, weights, observed, spec)
    if not fluct.converged: raise (2K solve; names the arm with the largest normalized derivative score)
    targeted = apply(initial, sub, fluct.epsilon)                        # weighted_form if target_weights
    epsilon  = fluct.epsilon with the dh entries divided by scale         # R's scale
    scores   = P_n dh_a (Y - Q) and P_n dh_a (Y - Q*), normalized, per arm
```

It is a pure function of arrays, so the fixture feeds it R's own `Q`, `g1W` and `g1WPrev`.

- **Storage.** `_derivative_nuisances` stores `g+` in `NuisanceEstimates.treatment_partner`, per
  repeat, out of fold when cross-fitted.
- **`retarget` (review 11).** `CTMLE._retarget_detailed` (`ctmle.py:1194-1207`) today continues from
  `targeting_outcome`. For `derivative` it instead re-runs `_derivative_update` from
  `nuisance.outcome` and `treatment_partner` at the requested bounds, then the continuation. So
  `retarget(g_bounds=b)` and each `truncation_curve` point are C-TMLE0 at `b`. The OVB bound reads
  the stored fluctuation at the fitted bounds, which is that same fit.

### 2.4 Refusals and messages (exact text)

| trigger | type | message |
| --- | --- | --- |
| unknown strategy | `ValueError` | `strategy must be 'greedy', 'ordered', 'discrete', 'lasso', 'learners', 'derivative' or 'oat'; got {strategy!r}` |
| `lambdas=` off `lasso`/`derivative` | `ValueError` | `lambdas= only applies to strategy='lasso' or 'derivative', not {strategy!r}` (X16 text widened) |
| `treatment_candidates=` off `learners`/`derivative` | `ValueError` | `treatment_candidates= only applies to strategy='learners' or 'derivative', not {strategy!r}` (X16 text widened) |
| both on `derivative` | `ValueError` | `strategy='derivative' takes its two mechanisms from lambdas= or from treatment_candidates=, not from both` |
| bad pair | `ValueError` | `Under strategy='derivative', lambdas= is the pair (mechanism_penalty, partner_penalty): two finite, non-negative and different penalties in any order. Omit it to choose the mechanism penalty by cross-validation. Got {lambdas!r}` |
| wrong entry count | `ValueError` | `Under strategy='derivative', treatment_candidates= is the pair (mechanism, partner): exactly two entries, each an unfitted learner or a full-sample propensity array. Got {count} entries` |
| `PropensityArrays` entry | `CapabilityError` | `treatment_candidates= entry {i} is a PropensityArrays pair. strategy='derivative' has no selection split, so it reads full-sample predictions only. Pass the full array itself, as R ctmleGeneral(ctmletype=3) takes g1W and g1WPrev.` |
| array shape or values | `ValueError` | `treatment_candidates= entry {i}: the array must hold {n} finite probabilities in [0, 1] for each of the {K} arms in arm order {arms}; a vector of P(A = {arm1}) is accepted at two arms; got shape {shape}` |
| array with `cross_fit=True` | `CapabilityError` | `A propensity array entry was fitted on the analysis sample, and a cross-fitted fit needs one fit for each outer fold. Fit with cross_fit=False, or pass the learner that produced the array.` |
| array with `n_bootstrap > 0` | `CapabilityError` | `A propensity array entry holds one value for each analysis row, and a bootstrap replicate refits the mechanism on resampled rows. Use n_bootstrap=0, or pass the learner that produced the array.` |
| array with a refutation refit, `variable_importance` or OVB `benchmark` | `CapabilityError` | `The refit changes the covariates, and a propensity array entry was fitted without that change. Pass learners to refit.` |
| zero derivative column | `ValueError` | `The partner mechanism equals the mechanism after g_bounds on every row with treatment {arm} and an observed outcome, so that arm's derivative column is zero and its derivative equation is empty. Pass a partner fitted at another penalty or by another learner.` |
| collinear derivative column | `ValueError` | `The partner differs from the mechanism by a constant factor on every row with treatment {arm} and an observed outcome, so that arm's derivative column repeats its clever covariate and its derivative equation adds nothing. Pass a partner fitted at another penalty or by another learner.` |
| `2K` solve fails to converge | `ValueError` | `The derivative fluctuation of strategy='derivative' did not converge in {max_iter} iterations. The derivative score of arm {arm} is {score:.3g} on the normalized scale against a tolerance of {tol:.3g}. The fit is then not C-TMLE0. Raise max_iter, widen g_bounds, or pass a partner further from the mechanism.` |
| `targeting="one_step"` on `derivative` | `CapabilityError` | `strategy='derivative' runs R's single logistic fit of the 2K clever covariates, the mechanism's and their derivatives. targeting='one_step' walks the universal least-favorable path of one target instead, which ctmle type 3 does not define. Use targeting='iterative'.` (step 0 checks the literal of the default value against `TargetingSpec`) |
| selector settings on `derivative` | `ValueError` | through `_selector_only_overrides`: `{names} configure selector strategies and do not apply to strategy='derivative', which fits one mechanism and its partner and selects nothing` (`selection_folds`, `selection_inner_folds`, `loss`, `penalty`, `selection_split`) |
| `ctmle_estimand=` on `derivative` | `ValueError` | `ctmle_estimand= does not apply to strategy='derivative': the derivative update targets every treatment-specific mean together` |
| `oat_design=` on `derivative` | `ValueError` | X17's form: `oat_design= only applies to strategy='oat', not 'derivative'` |
| `logistic_plugin` on `derivative` | `CapabilityError` | scope sentence + `This fit used strategy='derivative', which adds derivative columns to the fluctuation. R ctmleGlmnet(ctmletype=3) reports the plain D* variance, which std_error gives up to n/(n-1).` |
| L1 non-convergence in the penalty CV | X16's error | X16's text with the layer `penalty cross-validation fold {v}` |

`treatment_learner` is unused under `lambdas` sources and stays the missingness fallback, as in X16.

### 2.5 Status

```
def _inference_status(self, data):
    if declares_no_selection(...): return super()._inference_status(data)          # X16
    if self.strategy == "derivative": return super()._inference_status(data)       # X30
    if is_selector_strategy(self.strategy): return "working_mechanism_plugin"
    if per_arm_design_admits(self, data): return super()._inference_status(data)   # X17
    return "generated_design_plugin"
```

`CTMLE`'s docstrings stop saying "On every strategy its estimates refuse `ci`". No
`derivative_plugin` code ships unless the revert rule of 3.4 fires. Its reason text is pre-declared
for that use only:

> "This C-TMLE0 fit, strategy='derivative', reports no confidence interval, no p-value and no
> standard error. The registered study ctmle-derivative measured interval cells {cells} below their
> bands, while the ordinary TMLE fitted in the same run on the same draws met them. The point
> estimate stands. The plug-in standard error of the ordinary curve remains as a diagnostic under
> plugin_std_error and plugin_interval. For an interval, fit TMLE. {F-id} in docs/roadmap.md
> reopens this."

### 2.6 Diagnostics: `CTMLEDerivativeFit` (`result.extra["ctmle"]`)

Frozen dataclass, fields under `Parameters` in `name : type` form:

| field | content |
| --- | --- |
| `strategy : str` | `"derivative"` |
| `source : str` | `"lasso"`, `"learners"` or `"arrays"` |
| `penalties : tuple[tuple[float, float], ...]` | one `(mechanism, partner)` pair per training set; empty off `lasso` |
| `cv_risk : tuple[numpy.ndarray, ...]` | the CV deviance over the grid per training set; `lambdas=None` only |
| `epsilon : numpy.ndarray`, `names : tuple[str, ...]` | the `2K` coefficients on R's scale; `h0`, `h1`, `dh0`, `dh1`, ... |
| `derivative_score_before`, `derivative_score_after : numpy.ndarray` | per arm, normalized scale |
| `treatment_risk : float` | `lambdas=None`: the CV deviance at `lambda_cv` (mean over training sets); otherwise the weighted in-sample deviance of `g` on its fitted predictions |

`describe()`: one pair, "C-TMLE derivative fit used the lasso at penalty 0.0123 with partner
0.0109"; several pairs, "... used the lasso at penalties 0.0101 to 0.0144 over 5 training sets";
learners and arrays name the source. `summary()`. `treatment_risk_selected` returns
`treatment_risk`.

---

## 3. Evidence

### 3.1 Bit-identity

X16's pin set (all shipped strategies, binary and three-arm, in sample and cross-fitted, the
weights, missing-outcome, estimand, linear-fluctuation, repeats and clustered-refusal
configurations, and the committed-replicate re-fits) re-runs after X30's edits: bit-exact locally,
`rtol=1e-12` in CI. The `_retarget_detailed` change leaves every other strategy on its old path,
and the pin set adds a `truncation_curve` of a `greedy` fit. No registered study moves.

### 3.2 R witness fixture `tests/canonical/ctmle_derivative_witness/` (exactness; not a study)

Image `cleverly-ctmle-reference:18de559` from the unchanged `tests/canonical/ctmle_selector`
Dockerfile, runner mounted. `regenerate.py`, `witness.R`, `inputs.csv`, outputs, `manifest.json`
(image id, file hashes, `glmnet` version, `glmnet.control` settings, the source of `bound`) and
`README.md`. LF bytes, hashes verified as LF.

**Inputs.** n = 1,000, p = 6 (instrument, two confounders, outcome-only, two noise). GLM `Q0W`,
`Q1W` in `[0.02, 0.98]`. A binary-outcome block and a continuous-outcome block (the `range(Y)`
scaling and quirk 2). Two declared penalties `lam`, `lam_plus` inside the active-set region. Three
array blocks:

| block | content | serves |
| --- | --- | --- |
| A | `g1W`, `g1WPrev` from `glmnet` at `(lam, lam_plus)` | parity, solver |
| B | `g1W` from block A, partner `gP_cross` that crosses `gbound` on 20 or more rows where `g1W` does not | M4 |
| C | a hand-made mechanism `gM_cross` clipped on 20 or more rows, at both bounds, with a partner that differs from it after the bound on every such row | M5 |

**`witness.R`.**

1. `fit <- glmnet(x, factor(A), "binomial", lambda = sort(c(lam, lam_plus), decreasing = TRUE), thresh = 1e-14, maxit = 1e7)`; `g1W`, `g1WPrev` by `predict(type="response", s=)` at the exact values. A tighter run gives the solver self-gap.
2. A verbatim copy of `ctmle_glmnet.R:115-170`, cited by line, emits `epsilon` (4), `Qstar` (n x 3), `Dstar`. It asserts that `ctmleGlmnet(ctmletype=3)` gives the same `est`, `var.psi` and `CI` bit-for-bit.
3. A second pass of the copy with `glm.control(epsilon = 1e-14, maxit = 100)`. The README records the verbatim-against-tight gap of `epsilon`, `Qstar` and `est` before any package comparison runs.
4. `ctmleGeneral(ctmletype=3)` equals `ctmleGlmnet(ctmletype=3)` bit-for-bit, and `fluctuation="linear"` equals `"logistic"` bit-for-bit (quirk 2).
5. Steps 2-4 for blocks B and C.

**Assertions in `regenerate.py`.** No row has `ddg == 0` (quirk 1 cannot act). Every `Qstar` lies
strictly inside `(0.005, 0.995)` (the package shrink is a no-op). The normalized `2K` design has a
smallest singular value above `1e-6`. The block B and C crossing counts hold, at both bounds where
declared.

**Comparisons.**

| R output | package test | tolerance |
| --- | --- | --- |
| R's own `Q` (logit scale), `g1W`, `g1WPrev`, tight-pass `epsilon`, `Qstar`, `Dstar`, `est`, `var.psi` (blocks A-C) | `_derivative_update` on those arrays, `alpha=0.995`, `g_bounds=(0.025, 0.975)`: `epsilon` by name (`h0,h1,dh0,dh1` = `H0W,H1W,ddH0W,ddH1W`), `Q*`, the curve against `Dstar`, `est`, `std_error^2 * n/(n-1)` against `var.psi` | `Q*`, curve, `est`, `var.psi`: 1e-6 absolute; `epsilon`: 1e-6 relative |
| full API, `treatment_candidates=(g1W, g1WPrev)` arrays, outcome = a test learner that returns R's `Q` by row (the `KnownTreatment` pattern) | `estimate`, `std_error`, `ci`, `pvalue` | 1e-6 |
| `glmnet` at `(lam, lam_plus)` | X16 solver predictions; then full API with `lambdas=(lam, lam_plus)` and the fixed-`Q` learner | predictions: 10 x the measured self-gap, written into the README before the comparison; estimate: that tolerance propagated, recorded in the README |

### 3.3 Nonzero witnesses and mutation controls

All score thresholds are on the normalized scale of 1.2.

| id | witness |
| --- | --- |
| W1 | after the fit, the normalized `abs(P_n dh_a (Y - Q*)) <= 1e-8` for each arm, and the same score under the ordinary `TMLE` with the same `g` and `Q` is `> 1e-2` (fixture law). (W1b) with `delta=`, the column includes `1/pi_a`. (W1c) the combined ATE pair `{A/g - (1-A)/(1-g), G'/lG^2}` is solved too. (W1d) under fixed weights the weighted scores are solved. (W1e) under `fluctuation="linear"` the scores are solved |
| W2 | the C-TMLE0 estimate differs from the ordinary TMLE's (same `g`, same `Q`) by `> 1e-3` on the misspecified-`Q` fixture law |
| W3 | span invariance at the seam: scaling the normalized `dh_a` column by `c in {-1, 0.5, 3}` (each arm separately and together) leaves `Q*` and the estimate unchanged to 1e-9 |
| W4 | the counterfactual derivative block moves `Q*(a, W)` on rows with `A != a`: `max abs(eps_dh_a * dh_a^cf) > 1e-4` |
| W5 | three arms: each arm's derivative score is solved, and a shared single derivative column leaves at least one arm's score `> 1e-2` |
| W6 | partner rule: the internal `lambda_cv` equals a brute-force weighted-deviance CV computed independently; the partner index is `i + 1`, and `len - 2` at the last grid value; a cross-fitted fit chooses per outer training set |
| W7 | row identity: a spy learner shows `g` and `g+` fitted on identical row sets in every outer fold. No validation row reaches its fold's mechanism fit, except through the shared grid, which reads `A` and `W` and never `Y` (X16's statement) |
| W8 | refusals: every message of 2.4 fires, including `g+ = g` (zero column), `g+ = c g` from two constant learners in a trial (collinear column), a forced non-convergence (`max_iter=1`), and `targeting="one_step"` |
| W9 | status: a `derivative` fit reports `ci`, `pvalue`, `std_error`, the band, contrasts and the E-value with CI; estimated weights give `estimated_weight_plugin`; a clustered fit below 10 clusters gives `few_cluster_plugin` |
| W10 | `retarget(g_bounds=b)` equals a fresh fit at `b` to 1e-10, and differs from the continuation-only result by `> 1e-6`; the partner survives save and load |
| W11 | the OVB bound admits lasso and learner sources (capability-row test), and arrays meet the refit message for `benchmark` |

Mutations (each once, serially, from a hash-verified backup; outcome and effect size in the progress
file):

| id | mutation | must fail |
| --- | --- | --- |
| M1 | drop the derivative columns (plain TMLE) | W1, W2, fixture |
| M2 | D1: `dh_a` without the square (`h_a (g_a - g+_a)`) | fixture, W1 |
| M3 | D2: JCvdL (33) as printed, in its two-column form `{C(G), C(G) G'}` | W1 (per-arm scores), fixture |
| M4 | partner not bounded | fixture block B |
| M5 | mechanism unbounded in `r_a` only | fixture block C |
| M6 | drop the counterfactual derivative block | W4, fixture (`Q0W`, `Q1W`) |
| M7 | swap the arm keys of the counterfactual derivative block | fixture |
| M8 | omit `1/pi_a` from the derivative column | W1b |
| M9 | fit the partner on all rows in a cross-fitted fit | W7 |
| M10 | choose `lambda_cv` by training deviance | W6 |
| M11 | route `derivative` to the `oat` branch | W8/W9 status and refusal tests |
| M12 | D5: C-LASSO (6) as printed, two columns `{H_sum, H~}` | W1 per arm |
| M13 | `retarget` keeps the continuation only | W10 |

Also: the save/load round trip of all three sources, the `CollaborativeTMLEMethod` round trip, the
`random_common_cause` refit (lasso and learners), `variable_importance`, and a user-guide example
that runs in the fast tier with explicit learners.

### 3.4 Registered study `ctmle-derivative`

| item | declaration |
| --- | --- |
| record | name `C-TMLE0 derivative covariate`; slug `ctmle-derivative`; page `docs/technical-reference/method-evidence/ctmle-derivative.md`; implementation `cleverly-ctmle-derivative`; reference `r-ctmle`; `Margins()` defaults; `publication_policy="reporting"`, declared before the run |
| reference | `ctmle` 0.1.2 at `18de559`, image from `tests/canonical/ctmle_selector` (unchanged Dockerfile); `Reference(mount_runner=True, runner_root=tests/canonical/ctmle_derivative, runner="run_ctmle_derivative.R", extra_files=("penalties.csv",))`. The runner sets `glmnet.control(fdev = 0, devmax = 1)` (the X16 adapter setting) and records `min(lambda)` |
| primary law and truth | a binary law with main-terms logistic `g` and a GLM-correct `Qbar` (the design test checks both at n = 1e5: the outcome learner's limit, and the logistic projection's KL gap below a declared floor). Exact ATE from `truth_for`. Own datasets through `draw_replicate`. New `SEED` (20263001 unless the collision test objects) |
| primary `binary_declared_pair` | n = 2,000, 800 reps, `ate`. Package: `lambdas=PAIR` from `penalties.csv` (the design test sets `lam` to the median `lambda_cv` over 50 design draws and `lam_plus` to its grid neighbour), `LogisticRegression(C=1e6)` outcome, in sample, `g_bounds=(0.025, 0.975)`, `alpha=0.995`. R: `glmnet(lambda = PAIR, thresh = 1e-14)` arrays, the GLM `Q` of `run_ctmle.R`, `ctmleGlmnet(ctmletype=3, gbound=0.025, family="binomial")`. Both sides fit the same estimator, so the paired rows are parity at scale |
| primary `binary_pipeline` | the same law and size. Package: `lambdas=None`, `learner_folds=10`. R: README usage, `cv.glmnet(nfolds=10, nlambda=100)`, `lambda.min`, the partner by `predict.cv.glmnet(s = lambda.min * 1.05)`, then type 3. Declared differences: the CV folds; the partner (R: interpolated, larger penalty; package: grid neighbour, smaller penalty, D4); the package appends penalty 0 to its grid and R does not. Per replicate the runner writes `lambda.min` to `r-penalties.csv`, and the package writes its pair |
| primary verdicts | framework defaults: bias equivalence (0.25 SD), `coverage_floor` 0.90 and `se_ratio_sanity` 0.8-1.2 per implementation; paired mean difference 0.15 SD, RMSE ratio 1.10, coverage difference -0.025, calibration excess 0.05. R `initial_estimate` (the GLM plug-in) is the targeting witness |
| in-run paired TMLE (review 3) | every `interval_calibration`, `type_i_error`, `power` and primary package fit also computes the ordinary `TMLE` from the same `Qbar_n`, `g` and `g_bounds`, with only the derivative columns removed (one `K`-column fluctuation through the seam). Its estimate, SE and coverage are published as descriptive columns. A descriptive row reports the mean C-TMLE0 minus TMLE difference |
| property cells | seed block 30_100-30_600 (collision test). Cells in the next table |
| MC error per verdict rule (review 2) | primary (800): bias 99% half-width 0.091 SD against 0.25 SD; coverage SE 0.0077 against `coverage_floor` 0.90; SE ratio against `se_ratio_sanity` 0.8-1.2. `interval_calibration` (2,400): SE-ratio 99% half-width `2.576/sqrt(2 x 2400) = 0.037`, so the tolerable true ratio is about `[0.967, 1.033]` against `calibration_se_ratio` (0.93, 1.07); coverage SE at 0.95 is 0.0044, 99% Clopper-Pearson half-width about 0.0115, so the tolerable true coverage is about `[0.932, 0.968]` against `calibration_coverage` (0.92, 0.98). The design test computes both windows exactly at the declared count and writes them into the declaration. DR cells (1,200): bias 99% half-width 0.074 SD against 0.25 SD, and `UNION_MODEL_SE_BAND`. `type_i_error` (2,400): the rejection rate's 99% upper end against `alpha + type_i_margin` (0.10), and the coverage floor. The paired SD of each primary scenario is measured on the smoke |
| power-cell sizing | `power/alternative`: the pre-run design test computes the exact-law power `Phi(sqrt(n)|psi|/sigma_eff - 1.96) + Phi(-sqrt(n)|psi|/sigma_eff - 1.96)` from the declared contrast, the efficiency SD `sigma_eff` (EIC SD at the truth, Monte Carlo on 1e6 draws, its MC error stated) and n. It must reach **0.90** before the declaration commit; the floor is `MINIMUM_POWER = 0.80`. n is computed for this law, never copied |
| necessity (review 4) | `targeting_necessity`: `ate__targeted` (C-TMLE0, `DummyRegressor` outcome) against `ate__untargeted` (its initial plug-in) on the same draws. The displacement threshold is declared in the declaration commit from the design test's exact untargeted bias |
| failure rule | any failed or dropped replicate, non-finite estimate, R error, refusal of 2.4 (zero or collinear column, non-convergence), or R `Qstar` outside `(0.005, 0.995)` fails the run (framework) |
| red-cell policy (declared before the run) | `reporting`. Owner `X30-derivative-reading`, added to the owners table in the declaration commit. Its diagnostic reads committed columns only: for each red interval, type-I or power cell, the in-run paired TMLE columns of the same cell; McNemar on coverage at 1%; a paired replicate bootstrap of the SE-ratio difference (10,000 draws, the framework's `bootstrap_replicates`) at 1%. Readings: (a) **defect found**: fix it and regenerate in this PR (user policy); no revert, no deferral. (b) **shared with TMLE**: TMLE also red, or no paired difference at 1%; a standing record. (c) **derivative-specific**: C-TMLE0 red, TMLE green, a paired difference at 1%, no defect found; the **revert rule fires**: the post-run commit adds `derivative_plugin` with the 2.5 text for every `derivative` fit, a future-investigation row naming the cells, and the doc edits. A red `double_robustness` positive cell outside condition (ii) is a standing record with no status change. Budgets, margins, laws and sizes never move after a verdict is seen |
| budget | recomputed for the rev 2 sizes: about 22,800 property fits (5 calibration cells and `type_i_error` at 2,400; power, the ladder, DR and necessity at 1,200), plus 1,600 primary package fits and 1,600 R fits. Estimate (measured on the smoke before the declaration): an in-sample fit with internal CV about 0.8 s at n = 2,000 (1.2 s multinomial, 3.2 s at n = 8,000, 0.3 s at n = 500), a cross-fitted fit about 4 s, R about 0.3 s. In-sample property cells about 5.4 h, the cross-fitted and clustered cells about 5.3 h, the primary about 0.5 h: **about 11 CPU-hours, planning range 10-25**. The in-run paired TMLE adds under 5%. No grid fallback exists (review 10, option a): the budget follows the smoke. If the smoke projects more than 40 CPU-hours, the implementer reports to the orchestrator before the declaration; replicates and margins never shrink. Python and R phases never run together, and no fast suite runs beside the study |
| run | after every input settles (step 8), once, from a pushed `agent/beta-x30` HEAD (run guard) |

Property cells:

| family / cell | role | law | configuration | n, reps |
| --- | --- | --- | --- | --- |
| `interval_calibration/in_sample` | positive | primary law | `lambdas=None`, in sample, correct GLM outcome | 2,000, 2,400 |
| `interval_calibration/cross_fitted` | positive | primary law | `cross_fit=True`, `n_folds=5` | 2,000, 2,400 |
| `interval_calibration/multi_arm` | positive | a three-arm law with main-terms multinomial `g` and a correct outcome GLM; the design test reports its truncation share at `g_bounds` (below 1%) | multinomial lasso | 2,000, 2,400 |
| `interval_calibration/missing_outcome` | positive | primary law with MAR `Delta`, logistic `pi` | `delta=` in sample, correct `pi` learner | 2,000, 2,400 |
| `interval_calibration/clustered` | positive | primary law, 100 clusters of 20. Within-cluster dependence through a Gaussian copula: `Y = 1{U < Qbar(A, W)}`, `U` uniform and correlated within a cluster, so the marginal `E[Y | A, W]` stays the declared logistic `Qbar`. Any cluster effect on `A` keeps `P(A = 1 | W)` main-terms logistic. The design test checks both marginals at n = 1e5 (review 5) | `id=`, cross-fitted | 2,000, 2,400 |
| `type_i_error/sharp_null` | positive | the primary law with ATE = 0 and `Qbar` still depending on `W` | in sample | 2,000, 2,400 |
| `power/alternative` | positive | the primary law at the declared contrast | in sample | design test, 1,200 |
| `root_n_and_efficiency/n_500`, `n_2000`, `n_8000` | positive | primary law | in sample | 500 / 2,000 / 8,000, 1,200 each |
| `root_n_rate` (`empirical_sd`, `reported_se`) | positive | the three ladder cells | as the C-TMLE siblings (`canonical_ctmle_selector.py:53-64`) | derived |
| `double_robustness/treatment_correct` | positive | primary law | `DummyRegressor` outcome | 2,000, 1,200 |
| `double_robustness/outcome_correct` | positive | a law whose `g` has a `W1*W2` logit term (the design test checks the main-terms KL gap above a declared floor) | correct outcome | 2,000, 1,200 |
| `double_robustness/both_wrong` | control | the `outcome_correct` law | `DummyRegressor` outcome | 2,000, 1,200 |
| `targeting_necessity/ate__targeted`, `ate__untargeted` | positive, control | primary law, `DummyRegressor` outcome | C-TMLE0 and its initial plug-in, one fit | 2,000, 1,200 |

### 3.5 Facts the R smoke confirms before the declaration

1. `bound` comes from the `tmle` namespace and clips to `[min, max]` (record its source).
2. `ctmleGeneral` and `ctmleGlmnet` type 3 agree bit-for-bit; `fluctuation="linear"` changes nothing.
3. `g1WPrev == g1W` gives `NA` (quirk 5).
4. The `glmnet` self-gap at an explicit two-value `lambda` with `thresh = 1e-14`, and the `glm`
   verbatim-against-tight gap.
5. The `cv.glmnet` grid under `glmnet.control(fdev = 0, devmax = 1)` against the package default
   grid (first value to 1e-10).
6. The paired-difference SD of both primary scenarios, R's time per fit, and the measured Python
   time per cell (the budget).

If a fact fails, the affected rule is revised and re-reviewed before the declaration.

---

## 4. Checklist

0. After X16 merges: `git merge origin/main` into `agent/beta-x30`.
   - Re-read X16's `_l1_logistic.py`, the default grid, `PropensityArrays`, the
     `treatment_candidates` validation and messages, `declares_no_selection`, the witness fixture and
     image; X17's status hook and `_bootstrap_inferential`; X15's known-mechanism refusal in `CTMLE`;
     X29's strata handling; `TargetingSpec`'s literal for the iterative solver (the one-step message).
   - Re-count the strategy branch sites and fill the 2.1 site table.
   - Confirm X30, the next F id and the next verdict letter are free; F29 is present.
   - Run a baseline fast suite. Re-run X16's pin set from unedited code.
1. Run the R smoke of 3.5. Build the fixture (3.2) with Docker. Commit LF bytes; verify hashes as LF.
2. Code: `derivative_columns` (normalized), `_derivative_update`, `cv_penalty`, the partner rule,
   `treatment_partner` storage, `_derivative_nuisances`, `_retarget_detailed`, validation and
   messages (2.4), the status hook (2.5), `CTMLEDerivativeFit`, the site table, the cluster branch,
   OVB and VI, `logistic_plugin`, `methods.py`. The pin set must reproduce bit-for-bit.
3. Tests: fixture tests, W1-W11, refusal, status and round-trip tests, strategy sweeps. Run M1-M13
   serially from a hash-verified backup and record each result.
4. Study modules (with the in-run paired TMLE), R runner, design test (law checks including the
   copula marginals, the declared pair, power sizing, the calibration windows, the necessity
   threshold, MC errors), registry entry, `descriptions.py` keys; empty generated blocks on the new
   page. Disposable smoke outside the artifact directory; confirm 3.5; measure budgets and paired SDs.
5. Declaration commit: penalties, cells, sizes, seeds, windows, thresholds, budget, policy, the
   `X30-derivative-reading` owner and diagnostic, the revert rule, the 3.5 outputs. Push
   `agent/beta-x30`.
6. Docs (STE): `collaborative-tmle.md` (a "C-TMLE0" section with the 1.1 and 1.3 tables, D1-D5, the
   quirks, the parity rows, the `retarget` behaviour); `scope-and-refusals.md` (2.4 rows; the CTMLE
   `ci` row names `derivative` as inferential); `inference.md` (status row); `references.md`
   (C-LASSO Section 4.2 equation (6) and Appendix B Algorithm 2; JCvdL Section 4.2 and (33) with
   D2; van der Laan and Rubin (2006) and Zheng and van der Laan (2011) as C-TMLE0's base);
   `natural-extension-verdicts.md` (the row of 1.3); `user-guide/methods-learners.md` (a working
   example); `technical-reference/index.md`; the `method-benchmarking.md` survey; the
   `truncation_curve` docstring; numpydoc docstrings.
7. Check every locator against the published versions: C-LASSO *SMMR* 28(4); JCvdL if a published
   version exists (otherwise keep arXiv:1804.00102 and say so).
8. Run the study once: `python -m tests.canonical.ctmle_derivative.regenerate`. Fill the evidence
   page (`python -m tests.studies.evidence.document`) with measured values through `claims.py`;
   update `evidence.md` and `validation-grid.md`; regenerate the red-cell ledger and the owners
   table; apply the declared reading and, if it fires, the revert rule.
9. Roadmap: delete the X30 grid row and section; F18 adds "C-TMLE0 (`strategy="derivative"`) ships
   with the TMLE status under a consistent outcome regression; the collaborative reading of JCvdL
   Section 5.3 for an inconsistent one stays here"; F22's row reads "the C-TMLE selector and
   outcome-adaptive paths refuse `id=`"; fix every `#x30-...` cross-reference. Then
   `ruff format .`, `ruff check .`, mypy, `pytest -q -n auto --dist loadgroup`,
   `python -m tests.prose` (review, `--update`, judge `tests/prose-report.md`), `nox -s docs`.
10. `git merge origin/main`, rerun the fast suite, open the PR (its body records that the
    full-candidate `discrete` OVB refusal now has an available route, left to a separate row),
    confirm MERGEABLE.

---

## 5. Risks and open questions

| id | question or risk | decision |
| --- | --- | --- |
| Q1 | status | **ordinary TMLE status** (orchestrator, 2026-10-07; review 1). `derivative_plugin` only through the revert rule |
| Q2 | strategy name | `"derivative"`. The docs give the three source names (C-TMLE0, LASSO-PSEUDO-C-TMLE, type 3) |
| Q3 | reuse `lambdas=` / `treatment_candidates=` as pairs | accepted; the pair is validated separately from X16's grid rule; no CV-grid route |
| Q4 | internal `lambda_cv` (`lambdas=None`) | included; folds from `learner_folds` |
| Q5 | partner rule | JCvdL step 2 (nearest grid neighbour) |
| Q6 | `id=` | admitted; the clustered cell follows review 5 |
| Q7 | OVB bound and `variable_importance` | admitted for lasso and learner sources (review 14); arrays refuse with the refit message |
| Q8 | `targeting="one_step"` | **refused** with the 2.4 message (orchestrator; review 15). `strata=` follows `CTMLE` after X29 |
| R1 | near-collinear derivative columns | column normalization; zero and constant-factor refusals; a non-convergence error (no warning); the fixture's singular-value floor |
| R2 | `binary_pipeline` paired rows red from the declared differences | `X30-derivative-reading` reads them against D4 and the fold draws; `binary_declared_pair` carries the exact parity |
| R3 | the default-grid CV makes cells slow | the smoke measures it; above 40 CPU-hours the implementer reports before the declaration |
| R4 | X16 lands with different names or messages | step 0 re-reads X16 and adjusts 2.4 before code |
| R5 | a published JCvdL version changes the (33) numbering or text | step 7; D2 is stated by content, not only by number |

---

## Review disposition (`X30-plan-review.md`, 17 findings)

| # | sev | disposition | where |
| --- | --- | --- | --- |
| 1 | Medium / decision | adopted: function-level consistency argument, the `lambda_cv` row, the curve statement with R's `Dstar` as witness, the non-convergence refusal (2.4, W8); TMLE status confirmed | 1.2, 1.3, 2.3, 2.4, 3.3 |
| 2 | High | adopted: MC error per verdict rule; every `interval_calibration` cell and `type_i_error` at 2,400; windows computed in the design test; budget recomputed | 3.4 |
| 3 | Medium | adopted: the in-run paired TMLE in every interval, type-I, power and primary fit; McNemar and paired bootstrap at 1% on committed columns | 3.4 |
| 4 | Medium | adopted: `ate__targeted` / `ate__untargeted` with a declared threshold; the `root_n_and_efficiency` ladder and `root_n_rate` | 3.4 |
| 5 | Medium | adopted: Gaussian-copula clustered law with logistic marginals checked at n = 1e5 | 3.4 |
| 6 | Medium | adopted: column normalization, normalized W1 thresholds, `epsilon` at 1e-6 relative, the tight `glm` pass, outcome-observed rows in the zero-column refusal, the collinear-column refusal | 1.2, 2.3, 2.4, 3.2, 3.3 |
| 7 | Medium | adopted: D5; M3 redefined as the two-column (33); M12 added; W1c names the ATE pair | 1.1, 3.3 |
| 8 | Medium | adopted: fixture block C with a clipped mechanism at both bounds | 3.2 |
| 9 | Low | adopted: W3 at the seam on the normalized column | 3.3 |
| 10 | Medium | adopted, option (a): no grid fallback; the pair is validated separately | 2.2, 3.4 |
| 11 | Medium | adopted: `treatment_partner` stored, `_retarget_detailed` re-runs the update, W10, M13, save/load | 2.1, 2.3, 3.3 |
| 12 | Low | adopted: the site table; the count corrected to 8 + 2 (verified at `d7727727`: `tmle.py:983`, `methods.py:595`) | 2.1 |
| 13 | Low | adopted: interpolated larger partner and the appended 0 as declared differences; wording fixed | 1.1, 1.4, 3.4 |
| 14 | Low | adopted: `_refuse_selected_mechanism` branch, W11, PR-body note | 2.1, 3.3, 4 |
| 15 | Low | adopted: `one_step` refused (orchestrator decision) with the 2.4 message and W8 | 2.4, 5 |
| 16 | Low | adopted: defect route (fix and regenerate), DR standing record, the revert-only reason text, W1d and W1e, `treatment_risk` per source, multi-pair `describe()`, W7 wording | 2.5, 2.6, 3.3, 3.4 |
| 17 | — | no change (verification only) | — |

No finding was rejected. Code checked for this revision: `_retarget_detailed` swaps
`targeting_outcome` in for `outcome` (`ctmle.py:1194-1207`); the fold-policy sites read
`strategy != "oat"` (`tmle.py:983`, `methods.py:595`); `Margins` holds
`calibration_se_ratio = (0.93, 1.07)`, `calibration_coverage = (0.92, 0.98)`,
`type_i_margin = 0.05` and `bootstrap_replicates = 10_000` (`registry.py:37-62`).

## Orchestrator note (2026-10-08): linear-remainder check

Before implementation, check every interval this plan ships against the linear-remainder pattern
in AGENT-BRIEF.md ("Check every interval against the linear-remainder pattern") and
LINEAR-REMAINDER-AUDIT.md. Record the result in the progress file. If an interval is exposed, stop
and report before implementing it.
