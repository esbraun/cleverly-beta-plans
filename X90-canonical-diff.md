# X90: the paper, the canonical atmle, and cleverly, step by step (local read, 2026-11-09)

Brief: `X90-canonical-diff-brief.md` (Eric 2026-11-09: "make sure to review the paper and how the
canonical method is implemented and close differences"). Read-only on code; nothing was run.
**[derivation]** marks this session's own reasoning.

## Sources read

| source | version | where |
| --- | --- | --- |
| paper | arXiv:2405.07186**v2** LaTeX source (`atmle.tex`, 18 Jan 2025) **and** the journal PDF, J Causal Inference 14(1):20240025 (2026), doi:10.1515/jci-2024-0025, downloaded this session (the earlier copy in `jci\` was a 0-byte file) | `cleverly-references\X90\atmle_src\`, `X90\jci\jci-2024-0025.pdf` |
| atmle | `tq21/atmle` **main HEAD = pinned 8452808** (no commits since the pin); branch `improve/convex-combo` = 2 commits on top (3691ace, 42f2767, 2026-09-30) | `X90\repos\atmle` |
| cleverly | `esbraun/cleverly-tmle` `claude/project-thread-if3miw` at **80a92e21**: `src/cleverly/estimators/atmle.py`, `_working_basis.py`; study `tests/studies/adaptive_tmle_selective.py` | worktree `cleverly-tmle-x90read` |

**Journal vs arXiv v2.** The journal keeps v2's structure and numbering: Sections 1-10, Lemmas 1-8,
Theorems 1-3, Algorithm 1 and Appendices A-D all appear (journal PDF pages: Sec 7 p 17, Lemma 4 p 11,
Lemma 8 p 14, App A p 25, App B p 28, App C p 29). I compared the parts this diff depends on by
reading them side by side: Algorithm 1 and the Sec 7 remarks, App B's missing-outcome structure,
and App C's construction. They say the same thing in both versions (the journal text is copy-edited
only). I did not compare every paragraph of Secs 1-6 and 8-10. The v2 locators used in this repo
stand.

**atmle main vs convex-combo.** Main has not moved since the pin. The branch (a) fits both a
forced-A and an unforced-A bias model on the same nuisances and folds, and reports a
"variance-floor convex combination" of the two with a paired influence curve; (b) always keeps the
intercept and the forced A column in the working model, even when their coefficient is 0; (c)
resets `Pi_star` per working model; (d) records a `converged` flag; (e) guards zero fluctuation
directions and dense diagonal matrices. Nothing else in the algorithm changes.

## Step by step

Effect classes: **first order** changes the estimand's projection, the estimator's limit or the
variance it reports; **second order** changes remainders or finite-sample behaviour only;
**numerical** changes the arithmetic, not the statistics.

| step | paper (v2 locator) | atmle @8452808 | atmle convex-combo | cleverly @80a92e21 | differs? | effect | recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Data and fold roles, pooled form** | Alg 1 (Sec 7): nuisances, working models, targeting all on the full sample; "we applied cross-fitting when estimating the nuisance parameters" (Sec 7 remarks) | full sample for selection and targeting; folds only for nuisance learning and `cv.glmnet` (`run()`, `fit_cate`) | same | `form="pooled"`: nuisances cross-fitted on the outer split, selection and targeting on all rows (`fit_adaptive_tmle`, `_target_pooled`) | no in structure (see nuisance row) | none | keep |
| **Data and fold roles, CV form** | App C: working model selected on training fold `P_{n,v}`; initial estimator from `P_{n,v}`; TMLE update on the validation fold, per fold or **pooled** over folds; estimate = fold average; relaxed alternative: refit beta on the validation fold | **not implemented** | not implemented | `form="cv"`: selection on `T_v` with double-cross-fitted nuisances (trained without `u` and `v`); refit on `T_v`; one pooled step along the training-fold direction `I^{-1}m` on the validation folds; one pooled `Pi` fluctuation; fold-average estimate (`_target_cv`) | atmle has nothing to compare; cleverly is App C option (b) | none against the paper | keep. atmle cannot arbitrate the CV form |
| **Nuisances: what is fit** | `g(1∣W)`, `theta(W)`, `Pi(1∣W,A)`, `Q~(W,A)` on pooled data (Alg 1 lines 2-3, 8-9) | `g_bar`, `theta`, `Pi(W,A)`, `Pi_bar(W)` (for Psi_2), `Q_bar(W,A)` (`run_init_est`) | same | `g`, `theta`, `Pi(W,0)`, `Pi(W,1)` (controls-only: `Pi` on controls, `Pi(W,1)=1`), `pibar`, `Qt(W,A)`; with missing outcomes `Q(S,W,A)`, `P(Delta∣S,W,A)` (`_nuisances_on`) | controls-only handling differs (atmle fits `Pi` on all rows and bounds `Pi(W,1)` at 1−1e-3) | numerical | keep |
| **Nuisances: cross-fitting** | cross-fitted in the paper's runs (Sec 7) | **one learner: in-sample** (`fit_regression` trains on the full task and predicts on it); several learners: `Pipeline(Lrnr_cv(Stack), metalearner)`, so the stack's predictions are out of fold | same ("supplying CV folds does not itself provide outer cross-fitting of the complete estimator", branch docs) | always cross-fitted on the outer split | yes | second order (Donsker vs cross-fitting) | keep: matches the paper |
| **Nuisances: bounds** | none stated | `Pi`, `Pi(W,a)` clipped to [1e-3, 1−1e-3]; `g` and `theta` unbounded unless `*_bound` is given; denominators of the pseudo-outcomes bounded below by `5/(sqrt(n) log n)` | same | `g`, `Pi`, `pibar` clipped to the user's `g_bounds`; `P(Delta)` floored at its lower bound; no separate denominator bound | yes | numerical (second order under positivity stress) | keep; the `g_bounds` floor already bounds `|A − g|` and `|S − Pi|` away from 0 only through `g`/`Pi`, so document that the R-loss uses `Y − theta` unscaled (no pseudo-outcome division, hence no division blow-up) |
| **Pseudo-outcomes and R-loss weights** | `(Y − theta)/(A − g)`, weight `(A − g)^2`; `(Y − Q~)/(S − Pi)`, weight `(S − Pi)^2` (Alg 1 lines 4, 10) | same, with the bounded denominator in the pseudo-outcome only, unbounded weights (`fit_cate`) | same | the same loss written undivided: response `r = Y − theta`, design `m phi`, `m = A − g` (`_RLoss`); equal to the paper's loss exactly | only where atmle's denominator bound binds | numerical | keep |
| **Working-model dictionary, effect model** | relaxed **HAL** on W (Alg 1 line 5); (c)/(d): "HAL with a rich set of first-order spline basis functions" (Sec 8) | `hal9001::enumerate_basis`, `max_degree = 3`, `smoothness_orders = 1`, `num_knots = 20`; columns with support < `1/sqrt(n)` of rows dropped (`filter_hal_basis`); glmnet intercept | same | `WorkingBasis`: per covariate a standardized linear term and first-order hinges at 5 quantile knots (indicators for < 9 levels), plus pairwise products of the standardized linear terms; support screen `k_min = max(10, ceil(sqrt(n)/2))` rows per group; constant column unpenalized | **yes**: no hinge-by-hinge tensor products, 5 knots vs 20, degree 2 (linear products) vs degree 3 | **first order when the truth needs them** (the oracle-approximation condition, Thm 1; the projection estimand changes with the dictionary) | keep as the default with the reason already recorded (stability at study sizes, plan rev 2.2), but name the difference in the docs and the result, and make a HAL-equivalent transformer declarable through `basis=` (first-order splines, tensor products up to degree 3, 20 knots) so a user can reproduce atmle's working model |
| **Working-model dictionary, bias model** | relaxed HAL on (W, A) (Alg 1 line 11); Sec 7: "enforce a minimal working model ... unpenalizing certain covariates or basis functions" | HAL on (W, A) with **`force_A = TRUE`** by default: the A main-effect basis unpenalized | fits **both** forced and unforced; the primary rows follow `force_A`; adds a convex combination row with weight `min(1, max(0, (Vf − C)/(Vd + max((U − F)^2, Vd))))` | `[1, A, phi_-0(W), A phi_-0(W)]` (controls-only: `phi(W)` on controls); **only the constant unpenalized, A penalized**; `arm_hierarchy` adds A whenever another A column is selected (`_select`, `arm_hierarchy`) | **yes** | **first order**: forcing A changes the working model, the projection parameter and the efficiency bound (cleverly's comment: forced A "gives the external arms free mean shifts ... the fit's efficiency bound is the trial-only one") | keep ours as the default, since the paper permits either; record the reason in the result. Add `force_arm: bool = False` so the canonical atmle default is reachable and comparable. Do **not** port the convex combination: its interval "treats the estimated weight as fixed; it does not account for weight or HAL model-selection uncertainty" (branch docs) |
| **Arm hierarchy** | not discussed | none | none | yes (adds A when `A·f(W)` is selected) | yes | second order (removes an n^{-1/2} projection bias the centring would cause, per its docstring) | keep |
| **Lambda choice** | "Cross-validation is used to select the optimal L1-norm" (Sec 7); undersmoothing suggested as an option | `cv.glmnet` `lambda.min` on the nuisance fold ids (V by n: 20/10/5/3); optional `n_lambda > 1` rows at smaller lambdas | same; the combination uses the CV-selected pair | `lambda.min` equivalent (largest penalty attaining the minimum CV risk), glmnet's grid (100, ratio 1e-4 or 1e-2), 5 random inner folds | inner folds differ (atmle reuses nuisance folds) | numerical | keep |
| **Undersmoothing sequence** | optional (Intro, Sec 7) | `n_lambda` rows; **defect**: every lambda in the sequence starts from the `lambda.min` coefficients restricted to its own support (`beta = beta_cv[non_zero]`), so the "tmle" path starts larger models from shrunk coefficients of a smaller model | defect kept (`.atmle_working_models`) | not offered | yes | none for the default | keep (do not port `n_lambda`) |
| **Targeting the working-model coefficients** | relaxed refit (OLS on the selected columns) = MLE in the working model, which solves all beta-scores; "This eliminates the need to further target" Psi~ (Sec 7) | **default `target_method = "tmle"`**: one closed-form step from the **lasso (shrunk) coefficients** along `I^{-1}E[phi]`, solving only the target-direction score; `"relaxed"`: `glm.fit` OLS like the paper | same | relaxed refit (weighted least squares), score residual recorded (`relaxed_refit`); CV form: refit on `T_v` then one pooled step along the training direction | **atmle's default differs from the paper**; cleverly matches the paper | first order for atmle's default (a different, shrinkage-biased point estimate whose EIF score is solved only in one direction) | keep (match paper). A comparator run against atmle must pass `target_method = "relaxed"` |
| **Information matrix in the EIF and the step** | `I_A = E[g(1−g) phi phi']` (Lemma 4), `I_S = E[Pi(1−Pi) phi phi']` (Lemma 7) | model-based: `g_bar(1−g_bar)` and `Pi*(1−Pi*)` | same | empirical: `E[(A−g)^2 phi phi']`, `E[(S−Pi)^2 psi psi']` (`target_directions`) | yes | second order (equal in expectation given W) | keep: the empirical form is the Hessian of the R-loss that the refit solves, so the score identity is exact |
| **Pi targeting: clever covariate** | `C = A/g(1∣W) tau_S(W,1) − (1−A)/g(0∣W) tau_S(W,0)` (Alg 1 line 14; Lemma 8) | **two epsilons**, one per arm; `target_gwt = TRUE` (default): covariates `tau_S(W,a) I(A=a)` with weights `A/g + (1−A)/g0`; FALSE: `I(A=a)/g(a∣W) tau_S(W,a)` unweighted; quasibinomial `glm` with offset (`target_Pi`) | same | **one epsilon** along the combined `C` (`source_covariates`: `k1 = tau_S(W,1)/g`, `k0 = −tau_S(W,0)/(1−g)`), unweighted logistic, Newton with line search to `1e-13 sum w|H|` (`target_source`) | yes | second order: two epsilons solve both arm scores, whose difference is the paper's score; one epsilon solves the paper's score | keep (match paper) |
| **Pi targeting: iteration and stopping** | submodel, loss and one-step vs iterated **not stated**; beta_S is not refit after Pi (Alg 1 lines 13-15) | alternate Pi targeting and beta_S re-targeting until `abs(mean EIF) <= 1e-4 sd(EIF)/(sqrt(n) log n)` or `max_iter = 50`; in practice the 1e-4 factor makes 50 passes the usual stop | adds `converged`, warns when not | alternate Pi fluctuation and bias refit until `abs(P_n D) <= sd(D)/(sqrt(n) log n)`, at most 50 passes; ConvergenceWarning otherwise | yes (threshold 1e-4 times smaller in atmle) | numerical | keep ours (the standard TMLE rule); atmle's factor is not motivated in its code or the paper |
| **Psi~ targeting** | none needed after relaxed refit | targeted once (one step in "tmle", none in "relaxed") | same | none in pooled form; one pooled step in CV form | no (relaxed) | none | keep |
| **Estimate assembly** | `Psi = Psi~ − Psi#`, `Psi# = mean[Pi(0∣W,0) tau_S(W,0) − Pi(0∣W,1) tau_S(W,1)]` (Lemma 2, Alg 1 lines 12, 16-17) | same with `Pi*` (`inference`) | same | same (`bias_term`, `evaluate`) | no | none | keep |
| **Variance, pooled form** | `P_n (D_{Psi~} − D_{Psi#})^2 / n` (Alg 1 line 18): uncentred | `var(eic_A − eic_S)/n`: centred | same, plus the combination row's paired IC | `mean(D^2)/n`: uncentred (`_assemble`) | atmle centres | numerical (differs by `(P_n D)^2`, below the stopping threshold) | keep (match paper) |
| **Variance, CV form** | App C gives **no estimator**; the theory normalizes by the average of fold SDs `sigma_{w,n} = (1/V) sum_v sigma_{w,n,v}` | n/a | n/a | per fold `np.var(D_v)` (centred within the validation fold), `SE = sqrt(mean_v var_v / n)`; `D_v` uses the **training-fold** directions | the paper gives nothing to match | see the inference ranking below | see item 1 below |
| **Missing outcomes** | App B: target conditions on `Delta = 1` under MAR; **IPCW** factors `Delta/g^Delta` multiply both losses and the Y-components of the EIFs | **not implemented** (`Delta` and `weights` fixed at 1; `Y` NA set to 0 in `get_tau_S_eic`) | same | **AIPCW**: `Y* = Delta/g_Delta (Y − Q) + Q` replaces `Y` in both R-losses and in the residuals (`_augmented`), with `Q(S,W,A)` and `P(Delta∣S,W,A)` learned | yes | first order for efficiency and robustness (AIPCW is the efficient, doubly robust form under MAR; App B's IPCW is consistent only with `g^Delta` right) | keep ours, with the reason in the docs; it reduces to the paper's IPCW when `Q = 0` |
| **Psi_2 (trial population)** | estimand and EIF only (Sec 2.4, Lemma 1); no A-TMLE ("easily generalized") | `S/mean(S)` weights on the covariate mean and on `colMeans(phi)`; Pi component and the Pi clever covariate multiplied by `Pi_bar(W)/mean(S)`; both populations always computed | same | `population="trial"`: weight `S/p`, factor `pibar/p` on the source term and the fluctuation (`_population_weights`, `_source_step`) | no | none | keep (matches atmle; the paper derives nothing to compare) |
| **Defaults** | none stated (folds, grids, bounds) | folds by n (n ≤ 30: n; ≤ 500: 20; ≤ 1,000: 10; ≤ 10,000: 5; else 3), stratified by S (S×Y for binomial); HAL degree 3, 20 knots; `max_iter = 50`; `target_method = "tmle"`; `force_A = TRUE` | adds `weight_cap = 1` | outer `n_folds = 5` unstratified, `inner_folds = 5`, 5 knots, products on, `MAX_PASSES = 50`, `form = "cv"` | yes | numerical, except `force_A` and `target_method` (rows above) | keep; consider stratifying the outer split by S (and S×Y for binary Y), as atmle does, so every fold holds trial and external rows in proportion: second order, cheap |

## Ranked differences that change first-order behaviour or inference

1. **CV-form standard error (s6_cv SE/empirical SD 1.16 with Super Learner at n = 3,200, pooled
   0.96).** Neither source arbitrates it: atmle has no CV form, and App C gives no variance estimator.
   **[derivation]** The candidate mechanisms, in the order I would test them on the pinned pilot
   draws (diagnostics only, no new study):
   - (a) **The estimated influence curve carries nuisance noise that the estimator does not.**
     Under App C's "consistency of the TMLE" condition, `||D(P*_{n,v}) − D(P0)||` must vanish. With a
     Super Learner fitted on 3/5 of the rows (the CV form's double cross-fit for selection, `pairs` in
     `fit_adaptive_tmle`) the directions `I^{-1}m` and the refit coefficients are noisier than in the
     pooled form, and `var(D_hat) ≈ var(D0) + E||D_hat − D0||^2` over-states the variance. Check:
     the per-component breakdown already returned (`InfluenceParts`: covariate, effect_model,
     bias_model, source) for s6_cv against s6_pooled on the same draws, and the empirical SD of each
     component's contribution to the estimate.
   - (b) **Training-fold directions applied on validation rows.** `D_v` uses `I^{-1}m` computed on
     `T_v` with the selection-row nuisances, while the residuals use the evaluation nuisances
     (trained on 4/5 of the rows). Check: recompute the fold variance with the validation-fold
     directions and compare.
   - (c) **Working models that differ by fold.** Each fold's EIF is for its own working model; if
     the training-fold selections are larger than the pooled one, each `sigma^2_v` is larger. Check:
     the selected sizes by fold (already in `WorkingModel`).

   **Exact change:** none until a diagnostic names the component. If (a) or (b) holds, the fix that
   follows App C is to evaluate the fold EIF at the targeted validation fit with validation-fold
   directions (App C's `D_{M_{w,n,v}, P*_{n,v}}` is evaluated at `P*_{n,v}`, which the update
   computes on the validation sample). Report SE/SD by component in the study, and do not change
   the gate to fit the number.

2. **Bias-model arm column penalized (cleverly) vs forced (atmle default; convex-combo fits both).**
   This changes the working model, the projection parameter and the efficiency bound.
   **Exact change:** keep `force_arm=False` as the default, with the efficiency reason in the result
   docs, and add a `force_arm=True` option that leaves column 1 unpenalized in `_select` (pass
   `n_unpenalized=2` with A as the second column, mirroring atmle `fit_cate(force_A = TRUE)`,
   `penalty_factor[force_basis_idx] <- 0`). The comparator run against atmle should use the matching
   setting on both sides.

3. **atmle's default targeting is not the paper's.** `target_method = "tmle"` steps from the lasso
   coefficients; the paper (Sec 7) and cleverly refit. **Exact change in cleverly:** none. In the
   comparator script, call atmle with `target_method = "relaxed"` (and `force_A` matching item 2),
   or the comparison measures atmle's shrinkage, not the method.

4. **Working-model dictionary.** HAL degree 3 with 20 knots (paper's runs, atmle) against cleverly's
   linear, hinge and linear-product dictionary. When the true conditional effect or bias needs
   hinge-by-hinge interactions, the two estimate different projection parameters, and Theorem 1's
   oracle-approximation condition can fail for ours first. **Exact change:** document it on the
   method page and in `WorkingModel`, and ship (or test with) a declarable HAL-equivalent `basis=`
   transformer (first-order splines, tensor products to degree 3, 20 knots, support filter
   `1/sqrt(n)` of rows, as `enumerate_basis` plus `filter_hal_basis`), so that a user can request
   atmle's working model.

5. **Missing outcomes: AIPCW (cleverly) vs IPCW (paper App B; atmle none).** Ours is the efficient
   and doubly robust form. **Exact change:** none in code; the docs must say that it extends App B
   and why, and that atmle has no missing-outcome support to compare against.

6. **Nuisance cross-fitting.** atmle with a single learner predicts in sample; the paper
   cross-fits. **Exact change:** none in cleverly; the comparator must use a multi-learner sl3 stack
   (out of fold) or note the difference.

Everything else in the table is second order or numerical, and cleverly already follows the paper
there (one Pi epsilon along `C`, uncentred pooled variance, relaxed refit, the TMLE stopping rule).
