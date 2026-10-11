# X30 plan: C-TMLE0, the derivative clever covariate (`ctmleGlmnet` / `ctmleGeneral` type 3) (rev 1)

Row X30, added to the main grid by X16 (rev 2 plan, 5 Q1; review finding 19), right after X16.
Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x30`, branch `agent/beta-x30`, at
`d7727727` (origin/main). **Implementation starts after X16 merges** (X15, X17 and X29 merge before
X16). X30 reuses X16's private L1 solver, default grid, `treatment_candidates=` validation, R witness
image and runner pattern, and X17's status-hook pattern (`super()._inference_status` behind a
declaration-only key).

Sources read first-hand for this plan (local, none committed):

| file | content | how read |
| --- | --- | --- |
| `_x16_ctmle_src/ctmle_glmnet.R`, `ctmle_general.R`, `functions.R`, `README.md`, `DESCRIPTION` | `ctmle` 0.1.2 at `18de559` | full text |
| `_x16_src/1706.10029.pdf` | Ju, Wyss, Franklin, Schneeweiss, Häggström, van der Laan, C-LASSO (arXiv v1; published *SMMR* 28(4):1044-1063) | rendered pages 8, 12-14, 23-24 (`_x30_pages/classo_p*.png`) |
| `_x16_src/1804.00102.pdf` | Ju, Chambaz, van der Laan, continuously indexed C-TMLE (arXiv) | rendered pages 8-12, 14-17, 20-21, 28 (`_x30_pages/jcv_p*.png`) |
| worktree `src/cleverly/estimators/ctmle.py`, `_inference_status.py`, `fluctuation/submodel.py`, `estimators/targeting.py`, `docs/roadmap.md`, `docs/references.md` | current code and contracts | read |

PDF page numbers below are preprint pages. Checklist step 7 checks each against the published
version.

---

## 1. Scope, contract, definition of done

### 1.1 The algorithm (base results and exact locators)

C-TMLE0 is an ordinary TMLE whose logistic fluctuation adds, for each arm, the derivative of that
arm's clever covariate along a one-dimensional path of treatment mechanisms. The derivative is a
finite difference between the fitted mechanism `g` and a declared partner mechanism `g+`. Nothing is
selected collaboratively, and there is no candidate sequence and no selection CV.

| item | content | locator |
| --- | --- | --- |
| definition | "the C-TMLE0 algorithm does not select the PS estimator collaboratively. Instead, it is exactly the same as the TMLE algorithm, except it updates the estimate by equation 6": `logit Q* = logit Q + e1 H_g + e2 H~_g`, `H~ = dH_{g_lambda}/dlambda` at `lambda_k`, printed as `(1-A)/(1-g)^2 d(1-g)/dlambda + A/g^2 dg/dlambda` | C-LASSO Section 4.2, second bullet, equation (6), PDF p. 8 |
| algorithm | 1: initial `Qbar_n^0`. 2: `g_{n,lambda_cv}` by external CV. 3: one targeting step with `H` and `H~ = -(1-A)/(1-g)^2 (g_{lambda+delta} - g_lambda) + A/g (g_{lambda+delta} - g_lambda)`. 4: return the TMLE | C-LASSO Appendix B, Algorithm 2, PDF pp. 23-24 |
| the goal equation | `P_n d_h D*(Qbar*, G_{n,.}) = 0` together with `P_n D* = 0`, by enriching the fluctuation of `Qbar_n^0` with a derivative direction | Ju, Chambaz and van der Laan (2018), Section 4.2, PDF p. 17, first display and the sentence before (33) |
| the lasso instance (LASSO-PSEUDO-C-TMLE) | 1: the `cv.glmnet` path, `nlambda=100`, `h_n = lambda.min`. 2: "Choose arbitrarily `h+_n in argmin{|h - h_n| : h in H100, h != h_n}`", `G'+ = (G_{h+} - G_h)/(h+ - h)`. 3: fluctuate with `C(G)(1, G')` of (33) | Ju, Chambaz and van der Laan (2018), Section 4.2 steps 1-3, PDF p. 17; (19)-(21) on pp. 8-9 |
| R comparator | `if(ctmletype == 3)`: bound `g1W` and `g1WPrev` to `[gbound, 1-gbound]`; `H1W = A/g1`, `H0W = (1-A)/g0`; `ddg1 = g1 - g1Prev`, `ddg0 = g0 - g0Prev`, zeros replaced by `1e-10`; `ddH1W = A/g1^2 ddg1`, `ddH0W = (1-A)/g0^2 ddg0`; one `glm(Y ~ -1 + offset(QAW) + H0W + H1W + ddH0W + ddH1W, binomial)`; update `QAW`, `Q0W`, `Q1W`; `est`, plain `Dstar`, `var.psi = var(Dstar)/n * diff(ab)^2`, Wald CI, p-value | `R/ctmle_glmnet.R` lines 115-201 (bound 133-136, columns 138-148, fit 150-153, update 155-162, est 164-166, `Dstar` 169-170, `var.psi` 173-174, p-value 197); `R/ctmle_general.R` lines 168-252, the same code |
| R usage | `gcv` at `lambda.min`, `gcvPrev` at `lambda.min * (1 + 5e-2)`, both bounded, then `ctmleGlmnet(ctmletype=3, g1W=gcv, g1WPrev=gcvPrev)` | `ctmle` README, "For C-TMLE3, we need two gn estimators" |

**Discrepancies between the sources (the published derivation governs; each becomes a mutation).**

| # | discrepancy | resolution |
| --- | --- | --- |
| D1 | Algorithm 2 (p. 24) prints `A/g (g_{lambda+delta} - g_lambda)`, without the square. Equation (6) (p. 8) and R (line 147) use `A/g^2` | the square, because `H~ = dH/dlambda`. Mutation M2 |
| D2 | JCvdL (33) (p. 17) prints the second direction as `C(G) G' = (2A-1) G'/lG`. The stated goal is `P_n d_h D* = 0`, and `d_h C(G_h) = -G'/lG^2` (from (19), p. 8). The two directions differ by the row-varying factor `-(2A-1) lG`, so the printed (33) does not solve the stated goal | the derivative of the clever covariate, which matches C-LASSO (6) and R. Mutation M3 |
| D3 | C-LASSO (6) uses one combined `H` and one `H~` (two coefficients). R splits each by arm (four coefficients) | the per-arm split (`2K` columns). Its span contains the combined pair, so (6)'s equation is solved too (witness W1c) |
| D4 | partner choice: `lambda + delta` (C-LASSO), the nearest grid neighbour divided by `h+ - h` (JCvdL), `lambda.min * 1.05` (README), any `g1WPrev` (R) | each derivative column enters only through its span, so sign and scale do not matter (witness W3). Only the partner mechanism matters. The internal default follows JCvdL step 2 (1.2) |

### 1.2 What this row adds

| API | mechanism `g` | partner `g+` | comparator |
| --- | --- | --- | --- |
| `CTMLE(strategy="derivative")` (`lambdas=None`) | X16's L1 logistic at `lambda_cv`, chosen by `learner_folds`-fold weighted deviance CV over X16's default grid (fixed once on the analysis sample) on each training set | the nearest grid neighbour of `lambda_cv` in absolute distance (JCvdL step 2). On a log grid that is the next smaller penalty. At the last grid value it is the next larger one | C-LASSO Algorithm 2; JCvdL Section 4.2 |
| `CTMLE(strategy="derivative", lambdas=(lam, lam_plus))` | X16's L1 logistic at `lam` | the same at `lam_plus` | `ctmleGlmnet(ctmletype=3)` with `g1W`, `g1WPrev` from `glmnet` at the two penalties (README usage) |
| `CTMLE(strategy="derivative", treatment_candidates=(g_entry, partner_entry))` | entry 0: an unfitted learner, or a full-sample probability array | entry 1, the same kinds | `ctmleGeneral(ctmletype=3, g1W=, g1WPrev=)` and `ctmleGlmnet(ctmletype=3, g1W=, g1WPrev=)` |

- The fluctuation is the `mean` submodel (`K` columns `h_a`) plus `K` derivative columns
  `dh_a = h_a * (g_a - g+_a) / g_a`, built from the **bounded** `g` and the **bounded** `g+` (both at
  `g_bounds`). For complete data, `dh_a = 1{A=a} (g_a - g+_a) / g_a^2`, which is R's `ddH1W`/`ddH0W`
  exactly, sign included. The counterfactual block of arm `a` gets `(g_a - g+_a)/g_a^2` (with the same
  factors `1/(pi_a)` as `h_a`). Scaling the `h_a` column by `(g_a - g+_a)/g_a` is the chain rule
  for `d/dh [1/(g_{a,h} pi_a)]`, so the same construction covers in-sample missing outcomes.
- One `solve_submodel` call on all rows (pooled over outer folds when cross-fitted, no fold-local
  update) fits the `2K` coefficients. The targeted fit becomes `targeting_outcome`, and the shipped
  pooled continuation then runs with the ordinary `K`-column submodel from it. Its `epsilon` is about
  0, because the `h_a` scores are already solved. Estimands, the curve, contrasts, `ey_obs`, `par`,
  `paf`, the band and the median aggregation are the shipped TMLE code.
- The partner is fitted on exactly the rows `g` is fitted on, in every outer fold. A learner entry
  is fitted like the ordinary treatment learner (cross-fitted when `cross_fit=True`).
- Compositions accepted: in sample and cross-fitted; `K >= 2` (multinomial lasso, symmetric, as
  X16); every estimand `CTMLE` accepts; fixed weights; in-sample missing outcomes (`delta=`);
  `repeats=`; `n_bootstrap=` (learner and lasso sources); the `random_common_cause` refit and
  `variable_importance` (learner and lasso sources); `id=` (Q6, proposed); the OVB plug-in bound
  (Q7, proposed).
- Compositions refused, with the shipped `CTMLE` messages: `targeting_scheme="fold"`,
  `cv_evaluation=True`, `learned_rule=`, `incremental=`, a continuous dose, an intermediate outcome,
  `att`/`atc`, cross-fitted arm-indexed missing outcomes, a data-declared known mechanism (X15's
  `CTMLE` refusal). New refusals: 2.4.

### 1.3 Inference: is a C-TMLE0 result published, and does F18's boundary apply?

**Answer.** No C-TMLE0-specific theorem is published. F18's boundary does not apply, because F18 is
inference after the data-adaptive stopping-index selection, and C-TMLE0 selects nothing
collaboratively (C-LASSO p. 8). The interval rests on the ordinary TMLE result, which covers C-TMLE0
as it stands. **Proposed status: the `TMLE` status** (`influence_curve`, or whatever
`super()._inference_status` gives: `estimated_weight_plugin`, `few_cluster_plugin`).

| item | content |
| --- | --- |
| base result (in sample) | van der Laan and Rubin (2006), Sections 1 and 3: a TMLE fluctuates along a submodel whose scores span every component of the influence curve. Section 4.2, article pp. 24-25: the expansion, remainder, Donsker and `L2` conditions. Already in `references.md` line 19 |
| base result (cross-fitted) | Zheng and van der Laan (2011), Section 2, pp. 2-3, Theorems 1-2: a pooled TMLE with initial estimators restricted only by limits and rates. Already in `references.md` |
| why C-TMLE0 is that TMLE | the `2K` columns contain the `K` columns `h_a`, so the scores span `D*`. The clever covariates depend on `g` and `g+` only, so one logistic MLE solves all `2K` score equations exactly. `P_n D*(Q*, g_n) = 0` then holds as for TMLE. The expansion `psi_n - psi_0 = (P_n - P_0) D*(Q*, g_n) + R2(Q*, g_n)` does not depend on how `Q*` was built |
| inherited conditions | (i) `P_n D*(Q*, g_n) = o_p(n^-1/2)`: solved by the `h_a` columns. (ii) `Q*_n` and `g_n` converge in `L2(P0)`, the product of rates is `o_p(n^-1/2)`, and the `Q*_n` limit is `Qbar_0` for the efficient curve. `Q*_n` converges when `Qbar_n` does, because the population fluctuation coefficient is 0 at `Qbar_0` for any bounded direction. For the internal lasso, `g_n` is consistent when `g_0` is main-terms logistic in the covariates. (iii) The Donsker condition in sample (a fixed-dimension parametric fluctuation of the initial fits), or cross-fitting. (iv) Positivity: `g_0` lies inside `g_bounds`, and the partner is bounded by the same `g_bounds`. (v) Each arm's derivative column is not zero (refused, 2.4). (vi) iid rows (independent clusters under Q6), and fixed known weights |
| what is not claimed | the collaborative claim that the interval holds when `Qbar_n` is inconsistent. C-LASSO Section 4.2 asserts asymptotic linearity by citation. JCvdL Section 5.3 (p. 20) applies Corollary 4 to "both" collaborative TMLEs, but Corollary 4 (p. 15) covers (31)-(32) under B1-B5 and C1-C4, and the pseudo estimator uses `lambda.min` and a finite difference instead. That claim stays with F18 (roadmap edit, step 9) |
| the sources' own warnings | C-LASSO Section 6.4 and Table 3 (pp. 12-13): C-TMLE0 covers 0.920 and 0.872 with a misspecified `Qbar`. Section 6.5.1 (p. 14): "the relatively poor CI coverage of C-TMLE0 might be due to its under-estimated standard error". JCvdL Section 5.4 (p. 28): "The rather poor performance in terms of empirical coverage of the CIs based on the LASSO-C-TMLE and LASSO-PSEUDO-C-TMLE estimators may be due to the apparent failure in estimating well their variance". In both papers `Qbar` is misspecified (C-LASSO Section 6.1, p. 10; JCvdL Section 5.2, p. 19), which is outside condition (ii). The contract quotes them and states that the status claims condition (ii) only |
| record | a natural-extension verdict row (next free letter) records this reading, although no step goes beyond the base: name "C-TMLE0 derivative columns"; refusal before: none (new strategy); base: the two results above; steps: the base result itself, with an indicator reduction per arm and the chain rule for `1/pi_a`; objection search: the four warnings above (outside condition (ii)), D1 and D2 (printing defects that the governing derivation resolves); verdict "qualifies"; owner X30 |
| revert rule (declared before the run) | see 3.4. If triggered, the post-run commit adds the `derivative_plugin` status and record (text in 2.5) and a future-investigation row |

This proposal differs from X16 rev 2, 5 Q1 ("Plug-in diagnostic only"), which did not state the
TMLE argument. **Orchestrator decision needed (Q1).** The fallback is the `derivative_plugin`
status from the start, with the same study (its interval cells then report a diagnostic).

### 1.4 Parity table (`ctmle` 0.1.2 at `18de559`)

| comparator feature | cleverly after X30 | status |
| --- | --- | --- |
| `ctmleGlmnet(ctmletype=3, g1W, g1WPrev)` | `strategy="derivative", treatment_candidates=(g1W, g1WPrev)` with arrays, or `lambdas=(lam, lam_plus)` | X30 |
| `ctmleGeneral(ctmletype=3, g1W, g1WPrev)` | the same (R runs identical code) | X30 |
| README usage: `cv.glmnet` `lambda.min`, partner at `lambda.min * 1.05` | `lambdas=None`: CV over the default grid; partner = nearest grid neighbour (JCvdL step 2). Declared difference: the partner rule | X30 |
| `est`, `var.psi`, `CI`, `pvalue` | `estimate`, `std_error`, `ci`, `pvalue`. `var.psi` equals `std_error^2` up to `n/(n-1)` | X30 |
| `ctmleGlmnet(ctmletype=2)` | none | F29 (unchanged) |
| binary treatment, ATE, no weights, no missing outcome | `K >= 2`, every `CTMLE` estimand, fixed weights, in-sample missing outcomes, cross-fitting | beyond R |

R quirks recorded and not reproduced (declared in the docs, the study README and
`collaborative-tmle.md`):

1. Rows with `ddg == 0` get `1e-10` (`ctmle_glmnet.R:143, 145`; `ctmle_general.R:196, 198`). The
   package leaves those rows at 0. Such a row has both mechanisms clipped at the same bound.
2. `fluctuation=` and `family=` are ignored: type 3 always fits the logistic fluctuation on the
   `[0, 1]`-scaled outcome (`Qinit$family` is `"binomial"`, lines 111, 128, 150-153). The package
   honours `fluctuation="linear"`.
3. No bound after the update (lines 155-162). The package shrinks at `alpha`, a no-op on the fixture.
4. A missing outcome enters as 0 (`Ystar[is.na(Ystar)] <- 0`, line 105). The package uses `delta=`.
5. `glm` drops an aliased column when `g1W == g1WPrev`, and `est` becomes `NA`. The package refuses.
6. `var.psi` uses `var()` (`n - 1`), hence the `n/(n-1)` factor.
7. The error text "For cglmeGlmnet type 3 needs inute g1W and g1WPrev" (line 120).

### 1.5 Definition of done

- `strategy="derivative"` ships with the three sources, the messages of 2.4 and the status of 1.3
  (or the fallback of Q1). Every other strategy is bit-identical on X16's pin set.
- The R witness fixture (3.2) passes at its declared tolerances.
- The nonzero witnesses and mutation controls of 3.3 exist. Each mutation was run once, serially,
  from a hash-verified backup. It failed, and its effect size is recorded.
- The registered study `ctmle-derivative` (3.4) is declared before its run. It runs once, last, and
  is published under `reporting` with every red cell owned.
- Docs, the verdict row, `references.md`, the parity table, the prose ledger, `nox -s docs`, ruff,
  mypy and the fast suite pass. CI is green, and the PR reads MERGEABLE.
- X30 leaves `docs/roadmap.md`. F18 names the unclaimed Q-inconsistent reading. F22's row is
  narrowed if Q6 is accepted.

---

## 2. Design

### 2.1 Files

| file | change |
| --- | --- |
| `src/cleverly/estimators/ctmle.py` | `"derivative"` in `CTMLEStrategy`; validation (2.4); `_derivative_nuisances` (mechanism pair per training set, the `2K` submodel, one solve); `_derivative_update` (the pure seam, 2.3); `CTMLEDerivativeFit`; the status hook; the cluster branch of `_resolve_estimands_for_data` (Q6); the `_selector_only_overrides` sentence; the `logistic_plugin` fragment; the module and class docstrings ("Three ways" text, strategy list) |
| `src/cleverly/learners/_l1_logistic.py` (X16) | `cv_penalty(X, A, w, grid, folds) -> (index, risk)`: weighted binomial or multinomial deviance, warm-started per fold; `nearest_neighbour(grid, index)` |
| `src/cleverly/fluctuation/submodel.py` | `derivative_columns(submodel, ratio) -> Submodel`, with `ratio` the `(n, K)` array `r_a` of 2.3: appends `dh_a = h_a * r_a` to `observed` and to each arm block; names `dh{arm}`; `arm_columns` unchanged |
| `src/cleverly/estimators/tmle.py` | X17's `_bootstrap_inferential` hook: `CTMLE` returns the `TMLE` value for `derivative` |
| `src/cleverly/sensitivity/omitted_variable.py:347`, `variable_importance.py:172` | admit `derivative` (Q7); wording |
| `src/cleverly/methods.py` | `CollaborativeTMLEMethod` passes `strategy="derivative"`, `lambdas`, `treatment_candidates`; docstrings |
| `tests/canonical/ctmle_derivative_witness/` (new) | R witness fixture (3.2) |
| `tests/canonical/ctmle_derivative/`, `tests/studies/canonical_ctmle_derivative.py`, `tests/studies/ctmle_derivative_properties.py` (new) | the registered study (3.4) |
| `tests/unit/test_ctmle_derivative.py` (new), `tests/e2e/test_ctmle.py`, `test_capability_row_predicates.py`, `test_inference_status_registry.py`, every strategy sweep (grep `"lasso", "learners"` after X16) | tests |

Audit every `is_selector_strategy(...)`, `== "oat"` and `!= "oat"` site (11 in `ctmle.py`, one each
in `tmle.py` and `methods.py` at `d7727727`). Today "not a selector" means `oat`. Add
`is_outcome_adaptive(strategy)` and branch on it, so `derivative` never reaches an `oat` branch.

### 2.2 The mechanism pair

| source | in sample | cross-fitted (outer fold `v`) |
| --- | --- | --- |
| `lambdas=None` | grid from X16 `default_penalty_grid` on the analysis sample; `cv_penalty` over `learner_folds` folds drawn by `make_folds` (same seed rule, `cluster=data.cluster`); `g`, `g+` refit on all rows | the same grid; `cv_penalty` inside fold `v`'s training rows; `g`, `g+` fitted on them, predicted on fold `v` |
| `lambdas=(lam, lam_plus)` | `penalty_path` at the two values | per training set |
| learner entries | `cross_fit_predictions` like the ordinary treatment learner | the same, on the outer folds |
| array entries | read as given; `cross_fit=False` only | refused |

The partner rule at `lambdas=None`: `argmin_{j != i} |grid[j] - grid[i]|`, ties to the larger
penalty. On the log-spaced default grid with 0 appended this is `i + 1` for `i < len - 1` and
`len - 2` at the last value. A unit test pins both edges.

### 2.3 The update (the exactness seam)

```
_derivative_update(scaled, initial, g, g_plus, data, bounds, spec, weights) -> (targeted, epsilon, scores)
    base = build_submodel(data, replace(nuisance, propensity=g), "mean", bounds=bounds, ...)
    r_a  = (bounded(g)_a - bounded(g_plus)_a) / bounded(g)_a        # per arm, per row
    if any arm a: max over rows of |r_a| on rows with A = a  <= 1e-12: raise (2.4)
    sub  = derivative_columns(base, r)                               # 2K columns
    fluct = solve_submodel(scaled, initial, sub, weights, observed, spec)
    targeted = apply(initial, sub, fluct.epsilon)                    # weighted_form if target_weights
    scores = P_n dh_a (Y - Q*) per arm, before and after              # the user-visible witness
```

It is a pure function of arrays, so the fixture feeds it R's own `Q`, `g1W` and `g1WPrev`.

### 2.4 Refusals and messages (exact text)

| trigger | type | message |
| --- | --- | --- |
| unknown strategy | `ValueError` | `strategy must be 'greedy', 'ordered', 'discrete', 'lasso', 'learners', 'derivative' or 'oat'; got {strategy!r}` |
| `lambdas=` off `lasso`/`derivative` | `ValueError` | `lambdas= only applies to strategy='lasso' or 'derivative', not {strategy!r}` (X16 text widened) |
| `treatment_candidates=` off `learners`/`derivative` | `ValueError` | `treatment_candidates= only applies to strategy='learners' or 'derivative', not {strategy!r}` (X16 text widened) |
| both on `derivative` | `ValueError` | `strategy='derivative' takes its two mechanisms from lambdas= or from treatment_candidates=, not from both` |
| bad pair | `ValueError` | `strategy='derivative' needs lambdas=(mechanism_penalty, partner_penalty): two finite, non-negative and different penalties; got {lambdas!r}` |
| wrong entry count | `ValueError` | `strategy='derivative' needs treatment_candidates=(mechanism, partner): exactly two entries, each an unfitted learner or a full-sample propensity array; got {count} entries` |
| `PropensityArrays` entry | `CapabilityError` | `treatment_candidates= entry {i} is a PropensityArrays pair. strategy='derivative' has no selection split, so it reads full-sample predictions only. Pass the full array itself, as R ctmleGeneral(ctmletype=3) takes g1W and g1WPrev.` |
| array shape or values | `ValueError` | `treatment_candidates= entry {i}: the array must hold {n} finite probabilities in [0, 1] for each of the {K} arms in arm order {arms}; a vector of P(A = {arm1}) is accepted at two arms; got shape {shape}` |
| array with `cross_fit=True` | `CapabilityError` | `A propensity array entry was fitted on the analysis sample, and a cross-fitted fit needs one fit for each outer fold. Fit with cross_fit=False, or pass the learner that produced the array.` |
| array with `n_bootstrap > 0` | `CapabilityError` | `A propensity array entry holds one value for each analysis row, and a bootstrap replicate refits the mechanism on resampled rows. Use n_bootstrap=0, or pass the learner that produced the array.` |
| array with a refutation refit or `variable_importance` | `CapabilityError` | `The refit changes the covariates, and a propensity array entry was fitted without that change. Pass learners to refit.` |
| zero derivative column | `ValueError` | `The partner mechanism equals the mechanism after g_bounds on every row with treatment {arm}, so that arm's derivative column is zero and its derivative equation is empty. Pass a partner fitted at another penalty or by another learner.` |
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
    if self.strategy == "derivative": return super()._inference_status(data)       # X30 (1.3)
    if is_selector_strategy(self.strategy): return "working_mechanism_plugin"
    if per_arm_design_admits(self, data): return super()._inference_status(data)   # X17
    return "generated_design_plugin"
```

`CTMLE`'s docstrings stop saying "On every strategy its estimates refuse `ci`". The pre-declared
`derivative_plugin` reason (used only by the revert rule of 3.4 or the Q1 fallback):

> "This C-TMLE0 fit, strategy='derivative', reports no confidence interval, no p-value and no
> standard error. Its registered study, ctmle-derivative, measured interval cells below their floors
> where the paired ordinary TMLE met them. The point estimate stands. The plug-in standard error of
> the ordinary curve remains as a diagnostic under plugin_std_error and plugin_interval. For an
> interval, fit TMLE. {F-id} in docs/roadmap.md reopens this."

### 2.6 Diagnostics: `CTMLEDerivativeFit` (`result.extra["ctmle"]`)

Frozen dataclass, fields under `Parameters` in `name : type` form: `strategy : str`;
`source : str` (`"lasso"`, `"learners"`, `"arrays"`); `penalties : tuple[tuple[float, float], ...]`
(one pair per training set; empty off `lasso`); `cv_risk : tuple[numpy.ndarray, ...]` (per training
set, `lambdas=None` only); `epsilon : numpy.ndarray`, `names : tuple[str, ...]` (`h0`, `h1`,
`dh0`, `dh1`, ...); `derivative_score_before`, `derivative_score_after : numpy.ndarray` (per arm,
scaled outcome); `treatment_risk : float`. `describe()`: "C-TMLE derivative fit used the lasso at
penalty 0.0123 with partner 0.0109". `summary()`. `treatment_risk_selected` returns `treatment_risk`.

---

## 3. Evidence

### 3.1 Bit-identity

X16's pin set (all shipped strategies, binary and three-arm, in sample and cross-fitted, the
weights, missing-outcome, estimand, linear-fluctuation, repeats and clustered-refusal
configurations, and the committed-replicate re-fits) re-runs after X30's edits: bit-exact locally,
`rtol=1e-12` in CI. No registered study moves.

### 3.2 R witness fixture `tests/canonical/ctmle_derivative_witness/` (exactness; not a study)

Image `cleverly-ctmle-reference:18de559` from the unchanged `tests/canonical/ctmle_selector`
Dockerfile, runner mounted. `regenerate.py`, `witness.R`, `inputs.csv`, outputs, `manifest.json`
(image id, file hashes, `glmnet` version, `glmnet.control` settings, the source of `bound`) and
`README.md`. LF bytes, hashes verified as LF.

**Inputs.** n = 1,000, p = 6 (instrument, two confounders, outcome-only, two noise). GLM `Q0W`,
`Q1W` in `[0.02, 0.98]`. A binary-outcome block and a continuous-outcome block (exercises the
`range(Y)` scaling and quirk 2). Two declared penalties `lam`, `lam_plus` inside the active-set
region. A hand-made partner array `gP_cross` that crosses `gbound` on at least 20 rows where `g1W`
does not (exercises the partner bound).

**`witness.R`.**

1. `fit <- glmnet(x, factor(A), "binomial", lambda = c(lam_plus, lam) sorted decreasing, thresh = 1e-14, maxit = 1e7)`; `g1W`, `g1WPrev` by `predict(type="response", s=)` at the exact values (no interpolation). A tighter run gives the self-gap.
2. A verbatim copy of `ctmle_glmnet.R:115-170`, cited by line, emits `epsilon` (4), `Qstar` (n x 3), `Dstar`. It asserts that `ctmleGlmnet(ctmletype=3)` gives the same `est`, `var.psi` and `CI` bit-for-bit.
3. `ctmleGeneral(ctmletype=3)` equals `ctmleGlmnet(ctmletype=3)` bit-for-bit (same code), and `fluctuation="linear"` equals `"logistic"` bit-for-bit (quirk 2).
4. Steps 2-3 again with `g1WPrev = gP_cross`.

**Assertions in `regenerate.py`.** No row has `ddg == 0` (quirk 1 cannot act). Every `Qstar` lies
strictly inside `(0.005, 0.995)` (the package shrink is a no-op). The `2K` design has a smallest
singular value above `1e-6` after column scaling. `gP_cross` is clipped on at least 20 rows.

**Comparisons.**

| R output | package test | tolerance |
| --- | --- | --- |
| R's own `Q` (logit scale), `g1W`, `g1WPrev`, `epsilon`, `Qstar`, `est`, `var.psi` | `_derivative_update` on those arrays, `alpha=0.995`, `g_bounds=(0.025, 0.975)`: `epsilon` by name (`h0,h1,dh0,dh1` = `H0W,H1W,ddH0W,ddH1W`), `Q*`, `est`, `std_error^2 * n/(n-1)` | 1e-6 (the `glm` tolerance) |
| the same with `gP_cross` | the same | 1e-6 |
| full API, `treatment_candidates=(g1W, g1WPrev)` arrays, outcome = a test learner that returns R's `Q` by row (the `KnownTreatment` pattern) | `estimate`, `std_error`, `ci`, `pvalue` | 1e-6 |
| `glmnet` at `(lam, lam_plus)` | X16 solver predictions; then full API with `lambdas=(lam, lam_plus)` and the fixed-`Q` learner | predictions: 10 x the measured self-gap (README, written before the comparison); estimate: that tolerance propagated, recorded in the README |

### 3.3 Nonzero witnesses and mutation controls

| id | witness |
| --- | --- |
| W1 | after the fit, `abs(P_n dh_a (Y - Q*)) <= 1e-8` for each arm (scaled outcome), and the same score under the ordinary `TMLE` with the same `g` and `Q` is `> 1e-3` (fixture law). (W1b) with `delta=`, the score includes `1/pi_a`. (W1c) the combined C-LASSO (6) score `P_n H~ (Y - Q*)` is solved too |
| W2 | the C-TMLE0 estimate differs from the ordinary TMLE's (same `g`, same `Q`) by `> 1e-3` on the misspecified-`Q` fixture law |
| W3 | span invariance: `g+' = g + c (g+ - g)` for `c in {-1, 0.5, 3}` leaves `Q*` and the estimate unchanged to 1e-9 |
| W4 | the counterfactual derivative block moves `Q*(a, W)` on rows with `A != a`: `max abs(eps_dh_a * dh_a^cf) > 1e-4` |
| W5 | three arms: each arm's derivative score is solved, and a shared single derivative column leaves at least one arm's score `> 1e-3` |
| W6 | partner rule: the internal `lambda_cv` equals a brute-force weighted-deviance CV computed independently; the partner index is `i + 1`, and `len - 2` at the last grid value; a cross-fitted fit chooses per outer training set |
| W7 | row identity: a spy learner shows `g` and `g+` fitted on identical row sets in every outer fold, and no validation row reaches its own fits |
| W8 | refusals: every message of 2.4 fires, including the zero derivative column on `g+ = g` |
| W9 | status: a `derivative` fit reports `ci`, `pvalue`, `std_error`, the band, contrasts and the E-value with CI; estimated weights give `estimated_weight_plugin`; a clustered fit below 10 clusters gives `few_cluster_plugin` (Q6) |

Mutations (each once, serially, from a hash-verified backup; outcome and effect size in the progress
file):

| id | mutation | must fail |
| --- | --- | --- |
| M1 | drop the derivative columns (plain TMLE) | W1, W2, fixture |
| M2 | D1: `dh_a` without the square (`h_a (g_a - g+_a)`) | fixture, W1 |
| M3 | D2: JCvdL (33) as printed (`(2A-1) G'/lG` per arm) | fixture, W1 |
| M4 | partner not bounded | fixture (`gP_cross` block) |
| M5 | mechanism unbounded in `r_a` only | fixture |
| M6 | drop the counterfactual derivative block | W4, fixture (`Q0W`, `Q1W`) |
| M7 | swap the arm keys of the counterfactual derivative block | fixture |
| M8 | omit `1/pi_a` from the derivative column | W1b |
| M9 | fit the partner on all rows in a cross-fitted fit | W7 |
| M10 | choose `lambda_cv` by training deviance | W6 |
| M11 | route `derivative` to the `oat` branch (`not is_selector_strategy`) | W8/W9 status and refusal tests |

Also: the save/load round trip of all three sources, the `CollaborativeTMLEMethod` round trip, the
`random_common_cause` refit (lasso and learners), `variable_importance`, and a user-guide example
that runs in the fast tier with explicit learners.

### 3.4 Registered study `ctmle-derivative`

| item | declaration |
| --- | --- |
| record | name `C-TMLE0 derivative covariate`; slug `ctmle-derivative`; page `docs/technical-reference/method-evidence/ctmle-derivative.md`; implementation `cleverly-ctmle-derivative`; reference `r-ctmle`; `Margins()` defaults; `publication_policy="reporting"`, declared before the run |
| reference | `ctmle` 0.1.2 at `18de559`, image from `tests/canonical/ctmle_selector` (unchanged Dockerfile); `Reference(mount_runner=True, runner_root=tests/canonical/ctmle_derivative, runner="run_ctmle_derivative.R", extra_files=("penalties.csv",))`. The runner sets `glmnet.control(fdev = 0, devmax = 1)` (the X16 adapter setting) and records `min(lambda)` |
| primary law and truth | a binary law with main-terms logistic `g` and a GLM-correct `Qbar` (the design test checks both: the outcome learner's limit at n = 1e5, and the logistic projection's KL gap below a declared floor). Exact ATE from `truth_for`. Own datasets through `draw_replicate`. New `SEED` (20263001 unless the collision test objects) |
| primary `binary_declared_pair` | n = 2,000, 800 reps, `ate`. Package: `lambdas=PAIR` from `penalties.csv` (the design test sets `lam` to the median `lambda_cv` over 50 design draws and `lam_plus` to its grid neighbour), `LogisticRegression(C=1e6)` outcome, in sample, `g_bounds=(0.025, 0.975)`, `alpha=0.995`. R: `glmnet(lambda = PAIR, thresh = 1e-14)` arrays, the GLM `Q` of `run_ctmle.R`, `ctmleGlmnet(ctmletype=3, gbound=0.025, family="binomial")`. Both sides fit the same estimator, so the paired rows are parity at scale |
| primary `binary_pipeline` | the same law and size. Package: `lambdas=None`, `learner_folds=10`. R: README usage, `cv.glmnet(nfolds=10, nlambda=100)`, `lambda.min`, partner at `lambda.min * 1.05`, then type 3. Declared differences: the CV folds, the partner rule (D4), the appended penalty 0, and R's grid without the package's early-stop rule. Per replicate the runner writes `lambda.min` to `r-penalties.csv`; the package side writes its own pair |
| primary verdicts | framework defaults: bias equivalence (0.25 SD), coverage floor 0.90 and SE ratio 0.8-1.2 per implementation; paired mean difference 0.15 SD, RMSE ratio 1.10, coverage difference -0.025, calibration excess 0.05. R `initial_estimate` (the GLM plug-in) is the targeting witness. A descriptive row (not a verdict) reports the mean C-TMLE0 minus TMLE difference on the same draws |
| property cells | seed block 30_100-30_500 (collision test). Cells in the next table |
| MC error | 1,200 reps: bias 99% half-width 0.074 SD against 0.25 SD; coverage at 0.95 has SE 0.0063, so the 99% Clopper-Pearson lower end sits near 0.934 against the 0.90 floor; SE-ratio relative SE 0.020 (99% about 0.053) against 0.8-1.2. Primary 800 reps: 0.091 SD and coverage SE 0.0077. The paired-difference SD of each primary scenario is measured on the smoke and written into the declaration |
| power-cell sizing | `power/alternative`: the pre-run design test computes the exact-law power `Phi(sqrt(n)|psi|/sigma_eff - 1.96) + Phi(-sqrt(n)|psi|/sigma_eff - 1.96)` from the declared contrast, the efficiency SD `sigma_eff` (EIC SD at the truth, Monte Carlo on 1e6 draws, its MC error stated) and n. It must reach **0.90** before the declaration commit; the cell's floor is 0.80. n is computed for this law, never copied |
| failure rule | any failed or dropped replicate, non-finite estimate, R error, zero-derivative refusal, or `Qstar` outside `(0.005, 0.995)` in R fails the run (framework) |
| red-cell policy (declared before the run) | `reporting`. Owner `X30-derivative-reading`, added to the owners table in the declaration commit. Its diagnostic, declared then: on the committed seeds of each red interval or rejection cell, refit the ordinary `TMLE` with the same `g` (array learner) and outcome learner, and compare coverage (paired, McNemar) and the SE ratio. Reading (a) "shared with TMLE": both red, or no paired difference at 1%; a standing record. Reading (b) "derivative-specific": C-TMLE0 red, TMLE green, paired difference significant at 1%, and no defect found; **the revert rule fires**: the post-run commit adds the `derivative_plugin` status (2.5) for every `derivative` fit, a future-investigation row that names the cells, and the doc edits. A red `double_robustness` positive cell is read by the same owner against conditions (ii) and (iv). Budgets, margins, laws and sizes never move after a verdict is seen |
| budget | measured on a disposable smoke (10 reps per cell at the declared n), Python and R separately. Expected about 4-6 CPU-hours (one penalty CV of 101 penalties x 10 folds and one fluctuation per fit; R about 0.3 s per fit). If the smoke projects more than 20 CPU-hours, the property cells use a 40-penalty user grid instead of the default grid, before the declaration commit. Replicates and margins never shrink. Python and R phases never run together, and no fast suite runs beside the study |
| run | after every input settles (step 8), once, from a pushed `agent/beta-x30` HEAD (run guard) |

Property cells:

| family / cell | role | law | configuration | n, reps |
| --- | --- | --- | --- | --- |
| `interval_calibration/in_sample` | positive | primary law | `lambdas=None`, in sample, correct GLM outcome | 2,000, 1,200 |
| `interval_calibration/cross_fitted` | positive | primary law | `cross_fit=True`, `n_folds=5` | 2,000, 1,200 |
| `interval_calibration/multi_arm` | positive | a three-arm law with main-terms multinomial `g` and a correct outcome GLM; the design test reports its truncation share at `g_bounds` (must be below 1%) | multinomial lasso | 2,000, 1,200 |
| `interval_calibration/missing_outcome` | positive | primary law with MAR `Delta`, logistic `pi` | `delta=` in sample, correct `pi` learner | 2,000, 1,200 |
| `interval_calibration/clustered` (Q6) | positive | primary law with a cluster random effect, 100 clusters of 20 | `id=`, cross-fitted | 2,000, 1,200 |
| `type_i_error/sharp_null` | positive | the primary law with ATE = 0 and `Qbar` still depending on `W` | in sample | 2,000, 1,200 |
| `power/alternative` | positive | the primary law at the declared contrast | in sample | design test, 1,200 |
| `double_robustness/treatment_correct` | positive | primary law | `DummyRegressor` outcome | 2,000, 1,200 |
| `double_robustness/outcome_correct` | positive | a law whose `g` has a `W1*W2` logit term (the design test checks the main-terms KL gap above a declared floor) | correct outcome | 2,000, 1,200 |
| `double_robustness/both_wrong` | control | the `outcome_correct` law | `DummyRegressor` outcome | 2,000, 1,200 |
| `targeting_necessity/untargeted` | control | primary law, `DummyRegressor` outcome | the initial plug-in | 2,000, 1,200 |

### 3.5 Facts the R smoke confirms before the declaration

1. `bound` comes from the `tmle` namespace and clips to `[min, max]` (record its source).
2. `ctmleGeneral` and `ctmleGlmnet` type 3 agree bit-for-bit; `fluctuation="linear"` changes nothing.
3. `g1WPrev == g1W` gives `NA` (quirk 5).
4. `glmnet` self-gap at an explicit two-value `lambda` with `thresh = 1e-14`.
5. `cv.glmnet` grid under `glmnet.control(fdev = 0, devmax = 1)` versus the package default grid (first value to 1e-10).
6. The paired-difference SD of both primary scenarios, and R's time per fit.

If a fact fails, the affected rule is revised and re-reviewed before the declaration.

---

## 4. Checklist

0. After X16 merges: `git merge origin/main` into `agent/beta-x30`.
   - Re-read X16's `_l1_logistic.py`, the default grid, `PropensityArrays`, the
     `treatment_candidates` validation and messages, `declares_no_selection`, the witness fixture and
     image; X17's status hook and `_bootstrap_inferential`; X15's known-mechanism refusal in `CTMLE`;
     X29's strata handling; whether `CTMLE` admits `targeting="one_step"` and `strata=` (follow it
     for `derivative`, with a test, or keep the refusal).
   - Confirm X30, the next F id and the next verdict letter are free; F29 is present.
   - Run a baseline fast suite. Re-run X16's pin set from unedited code.
1. Run the R smoke of 3.5. Build the fixture (3.2) with Docker. Commit LF bytes; verify hashes as LF.
2. Code: `derivative_columns`, `_derivative_update`, `cv_penalty`, the partner rule,
   `_derivative_nuisances`, validation and messages (2.4), the status hook (2.5),
   `CTMLEDerivativeFit`, the `is_outcome_adaptive` audit, the cluster branch (Q6), OVB and VI (Q7),
   `logistic_plugin`, `methods.py`. The pin set must reproduce bit-for-bit.
3. Tests: fixture tests, W1-W9, refusal, status and round-trip tests, strategy sweeps. Run M1-M11
   serially from a hash-verified backup and record each result.
4. Study modules, R runner, design test (law checks, the declared pair, power sizing, MC errors),
   registry entry, `descriptions.py` keys; empty generated blocks on the new page. Disposable smoke
   outside the artifact directory; confirm 3.5; measure budgets and paired SDs.
5. Declaration commit: penalties, cells, sizes, seeds, budget, policy, the
   `X30-derivative-reading` owner and diagnostic, the revert rule, the 3.5 outputs. Push
   `agent/beta-x30`.
6. Docs (STE): `collaborative-tmle.md` (a "C-TMLE0" section with the 1.1 and 1.3 tables, D1-D4, the
   quirks, the parity table rows); `scope-and-refusals.md` (2.4 rows; the CTMLE `ci` row now names
   `derivative` as inferential); `inference.md` (status row); `references.md` (C-LASSO: Section 4.2
   equation (6) and Appendix B Algorithm 2; JCvdL: Section 4.2 and (33) with D2; van der Laan and
   Rubin (2006) and Zheng and van der Laan (2011) as C-TMLE0's base); `natural-extension-verdicts.md`
   (the row of 1.3); `user-guide/methods-learners.md` (a working example); `technical-reference/index.md`;
   `method-benchmarking.md` survey; docstrings in numpydoc form.
7. Check every locator against the published versions: C-LASSO *SMMR* 28(4); JCvdL if a published
   version exists (otherwise keep arXiv:1804.00102 and say so).
8. Run the study once: `python -m tests.canonical.ctmle_derivative.regenerate`. Fill the evidence
   page (`python -m tests.studies.evidence.document`) with measured values through `claims.py`;
   update `evidence.md` and `validation-grid.md`; regenerate the red-cell ledger and the owners
   table; apply the declared reading and, if it fires, the revert rule.
9. Roadmap: delete the X30 grid row and section; F18 adds "C-TMLE0 (`strategy="derivative"`) ships
   with the TMLE status under a consistent outcome regression; the collaborative reading of JCvdL
   Section 5.3 for an inconsistent one stays here"; F22's row reads "the C-TMLE selector and
   outcome-adaptive paths refuse `id=`" (Q6); fix every `#x30-...` cross-reference. Then
   `ruff format .`, `ruff check .`, mypy, `pytest -q -n auto --dist loadgroup`,
   `python -m tests.prose` (review, `--update`, judge `tests/prose-report.md`), `nox -s docs`.
10. `git merge origin/main`, rerun the fast suite, open the PR, confirm MERGEABLE.

---

## 5. Risks and open questions (proposed decisions)

| id | question or risk | proposed decision |
| --- | --- | --- |
| Q1 | status: TMLE status (1.3) against X16 Q1's "plug-in diagnostic only" | **TMLE status** (generous rule; C-TMLE0 is a TMLE in van der Laan and Rubin's sense; nothing selected). Fallback: `derivative_plugin` from the start. Orchestrator decides before implementation |
| Q2 | strategy name | `"derivative"` (what the update adds). Alternatives `"ctmle0"`, `"pseudo"`. The docs give all three source names |
| Q3 | reuse `lambdas=` / `treatment_candidates=` with a two-entry meaning, or new keywords (`partner=`) | reuse: same entry kinds and validation; the docs state the per-strategy meaning |
| Q4 | internal `lambda_cv` (`lambdas=None`) | include: it is Algorithm 2 step 2 and JCvdL step 1, and X16 supplies the grid and solver. Folds from `learner_folds` |
| Q5 | partner rule | JCvdL step 2 (nearest grid neighbour), not README's `* 1.05`; D4 and W3 show only the partner's direction matters |
| Q6 | `id=` | admit (a cluster as the unit; whole-cluster CV and outer folds; TMLE's clustered status rules); one clustered cell. The shipped refusal's reason (selection folds) does not apply to this strategy |
| Q7 | OVB bound and `variable_importance` | admit for lasso and learner sources (the mechanism uses every covariate and nothing is selected); refuse for arrays with the refit message |
| Q8 | `targeting="one_step"`, `strata=` | follow whatever `CTMLE` admits after X29 (step 0); a `strata=` admission stratifies the `2K` submodel (finite partition) |
| R1 | near-collinear derivative columns (a nearly flat path) make the logistic MLE unstable | refuse an exactly zero column; otherwise the shipped solver's convergence error; the fixture asserts a singular-value floor |
| R2 | `binary_pipeline` paired rows may be red from the declared differences | `X30-derivative-reading` reads them against D4 and the fold draws; `binary_declared_pair` carries the exact parity |
| R3 | the default-grid CV makes property cells slow | the smoke measures it; the 40-penalty fallback is declared before the run |
| R4 | X16 lands with different names or messages | step 0 re-reads X16 and adjusts 2.4 before code |
| R5 | a published JCvdL version changes the (33) numbering or text | step 7; D2 is stated by content, not only by number |

## Orchestrator decisions (2026-10-07)
- Status: propose the ordinary TMLE status (the fluctuation still solves the efficient score with g fitted, and cross-validating g's penalty is an ordinary data-adaptive g estimator, not a selection over targeted fits). The reviewer must check this carefully. If the extra derivative covariates or the partner choice break the standard TMLE argument, use the pre-drafted `derivative_plugin` fallback. The revert rule stays declared either way.
- Q3 (reuse lambdas=/treatment_candidates=), Q6 (admit id=), Q7 (OVB bound / variable_importance): accepted unless the reviewer finds a defect.
