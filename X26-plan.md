# X26 plan (rev 2): plug-in omitted-variable limits with a declared parametric mechanism

Row: X26 (roadmap priority 1.18, X18 part (h)). Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x26`,
branch `agent/beta-x26`, based on origin/main `d7727727`. **Implementation starts only after X34
merges**; the first step is `git merge origin/main`. Rev 1 is saved as `_x26_plan_rev1.md`. The
review is `X26-plan-review.md`; its disposition is Section 6, and the orchestrator decisions are
Section 7. Probes: `_x26_probe.py` and `_x26_probe2.py` (independent numpy, n = 2e6), and the
review probe `_x26_review_probe.py`. Source read: `_x26_saul2020.txt` (JSS, open access, anonymous
download).

---

## 1. Scope, contract, DoD, parity

### 1.1 What ships

Under `nu2_estimator="plugin"` these are refused today: `ci_lower`, `ci_upper`,
`robustness_value_ci`, the three `plugin_interval_*` names and `rva` (`_PLUGIN_LIMITS_REFUSAL`,
`_ESTIMATOR_LIMIT_REFUSALS` in `src/cleverly/sensitivity/omitted_variable.py`). X26 opens all of
them when the fit's **own** treatment learner is a scikit-learn `LogisticRegression` that meets
three conditions:

- binary or multinomial;
- no penalty, or a fixed-C L2 penalty (D1);
- fitted bare, or after `StandardScaler`/`"passthrough"` steps in a `Pipeline` (D2).
  `PolynomialFeatures` steps are optional, at the implementer's choice, with witness P3.

The limits open for every estimand that the bound already covers (`ey`, `ate`, `att`, `atc`,
binary and K-arm), in-sample or cross-fitted, with or without fixed weights or clusters. Every
other learner keeps the refusal (F26), with a sentence that names why the fit does not qualify.

Unchanged:

- the doubly robust path, its curves and numbers;
- `benchmark()` and `contour()`, which have no limits;
- every fit-wide rule in `_FIT_WIDE_BOUND_RULES`;
- the inference status check, which stays first in `_limit_refusal`;
- the zero-bias refusal.

No registered study moves:

- no study uses `nu2_estimator="plugin"`;
- the RM22 study (`omitted-variable-bound-se`) reads the DR path and
  `_conditioning_share_influence`, which keeps its name, signature and body.

### 1.2 Contract

| item | contract |
| --- | --- |
| base results | (1) Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026), arXiv 2112.13398v6. Theorem 2 (Section 3.2) gives the bias of a linear functional. Equation (14) (Section 4) gives the bounds. Theorem 4 (Section 4) gives each bound end's curve as the estimate's curve plus or minus the strength times the curve of $S=\sqrt{\sigma^2\nu^2}$, where $\psi_S=(\sigma^2\psi_{\nu^2}+\nu^2\psi_{\sigma^2})/(2S)$. Lemma 3 gives the $\sigma^2$ score. (2) Saul and Hudgens (2020), *J. Stat. Softw.* 92(2), doi:10.18637/jss.v092.i02. Section 2, Equation (1), states the estimating equation. Section 2 defines $A=E[-\dot\psi]$, $B=E[\psi\psi^\top]$ and $V=A^{-1}BA^{-\top}$. Equation (2) gives the empirical sandwich. The Section 2 remark on "independent but not necessarily identically distributed" $O_i$ (via Stefanski and Boos) covers the fold stack, because a fixed partition gives fold-indexed estimating functions. Section 3.4 (GEE: "the independent units are clusters") covers clusters as units. Section 3.5, Equation (4), stacks a propensity-model nuisance with the target. Boos and Stefanski (2013), Section 7.2, gives the regularity conditions and the Taylor argument |
| step (standard) | Stack three equations: (i) the mechanism score with its penalty; (ii) the second-moment equation $w\{\alpha(O;\gamma)^2-\nu^2\}=0$; (iii) the shipped share equation for ATT/ATC. Then apply the chain rule into $S$ and the delta method of Theorem 4. Cross-fitting is a fixed-$K$ stack of $K$ fold scores. A fixed-C ridge term is a deterministic $O(1/n)$ perturbation of each row's estimating function, so it changes no first-order term (Boos and Stefanski 2013, Section 7.2). No new limit theorem (F7) |
| block structure | block-triangular. The mechanism score does not involve $\nu^2$ or $p$, and $\nu^2=F(\theta)/p^2$ |
| curve of the plug-in $\nu^2$ | $\psi_{\nu^2,i}= w_i(\alpha_i^2-\nu^2)+\psi^{\gamma}_i+\psi^{p}_i$. Share term (ATT/ATC only): $\psi^{p}_i=-2\nu^2w_i(1\{A_i=c\}-p)/p$, which is the shipped `_conditioning_share_influence`. Mechanism term: $\psi^{\gamma}_i = n\sum_k D_k\,(H_k+P/C)^{+}\,u_{k,i}$, with the row function $u_{k,i}= w_i\,x_i\otimes(e_{A_i}-g_k(x_i))_{-r}\,1\{i\in\mathrm{train}_k\} - (w_i/n)\,P\theta_k/C$. The second term is the penalty allocation under the mean-one weight convention, and it makes $\psi^{\gamma}$ the exact derivative. The row function sums to zero over the rows at the root. $H_k=\sum_{j\in\mathrm{train}_k} w_j\,[\mathrm{diag}(g_{k,-r})-g_{k,-r}g_{k,-r}^\top]\otimes x_jx_j^\top$, and $D_k=\frac1n\sum_{j\in\mathrm{test}_k} w_j\,\partial_\theta\alpha_j^2|_{\theta_k}$. With $C=\infty$, $P/C=0$. An in-sample fit is one fold, with train = test = all rows |
| parameterization | reference class: drop the lowest fitted arm $r$, and set $\theta_m=\beta_m-\beta_r$ from sklearn's symmetric `coef_`/`intercept_`. A binary fit is already in this form. Binary penalty: $P=\mathrm{diag}(0,I)$. Multinomial penalty: $P=(I_{K-1}-\mathbf 1\mathbf 1^\top/K)\otimes S$ with $S=\mathrm{diag}(0,I)$, from sklearn's symmetric penalty. Its reference score term is $(\theta_m-\bar\theta)/C$, with $\bar\theta=\frac1K\sum\theta_k$ and $\theta_r=0$. With `fit_intercept=False`, $S=I$ |
| pipeline design (D2) | $x$ is `pipeline[:-1].transform(X)` per fold, from the fold's fitted `mean_`/`scale_`, plus the intercept. The scaler is unweighted, because `fit_learner` routes `sample_weight` to the final step only (`learners/_fitting.py` line 176). Its location and scale are held fixed. Unpenalized, the curve is invariant to the affine map. Under ridge, the scale enters through an $O(1)$ penalty, so its noise is $O(n^{-3/2})$ |
| clip rule (F1) | $\partial\alpha/\partial g=0$ on every cell that `Propensity.truncate(bounds)` marks as moved: both columns of a binary row when $g_1$ moved, and per cell with K arms. With fixed bounds and no mass of $g_{\gamma^*}(W)$ on a bound, the curve is the exact curve of the **truncated plug-in functional** $\gamma\mapsto E[\alpha_b(g_\gamma)^2]$, and the limits cover $E[\alpha_b^2]$. This equals $\nu_0^2$ only when truncation is asymptotically inactive, which needs positivity with a margin above the bound. With `g_bounds="auto"` the mean-family bound $5/(\sqrt{n_{eff}}\log n_{eff})$ moves with n, so $\nu_0^2$ needs the clipped mass inactive at $o(n^{-1/2})$ in $\nu^2$. The TMLE estimate needs the same. The ATT/ATC auto bound is fixed at 0.025. Under an active clip the DR estimator targets $\nu_0^2-E[(\alpha_b-\alpha_0)^2]$, a different value. Both fall below $\nu_0^2$, so the bound reads too narrow. There is no refusal on an active clip, as on the DR path. The docs state this condition beside the positivity diagnostics, which report the truncated share |
| inherited conditions | (1) a correctly specified mechanism model: otherwise the plug-in estimates $\nu^2(\gamma^*)\neq\nu_0^2$, and the curve stays the curve of that functional; (2) truncation asymptotically inactive; (3) $E[\alpha^4]<\infty$; (4) a score root at the captured coefficients (checked, F2); (5) a well-conditioned information matrix on the design's range (checked, F6); (6) the TMLE conditions of the bounded estimate, unchanged; (7) under ridge, the $O(1/n)$ shrinkage is a finite-sample bias that the limits do not cover. The optional `penalty_bias` gate checks (7). Conditions (1) and (2) are not checkable |
| objection search | F26 records no curve for an arbitrary learner, and that case stays refused. DoubleML's word "non-orthogonal" describes the arbitrary-learner plug-in. No source records the parametric stack as open or defective |
| learner rule | the bound reads the fit's own $\hat g$, so only the fit's own fitted models supply the score. Refused: a Super Learner whose library holds the model; `LogisticRegressionCV` (data-adaptive C); `screen_treatment=True` (data-adaptive covariates) |

### 1.3 Definition of done

1. The treatment fit captures its mechanism. A mechanism-score module builds the stacked curve:
   - binary and multinomial;
   - unpenalized and fixed-C L2;
   - bare and StandardScaler pipelines;
   - in-sample and cross-fitted.
2. The four limits and the three `plugin_interval_*` diagnostics open only under the learner rule.
   Every other learner refuses with the exact text of Section 2.6.
3. Evidence: the witnesses of 3.1, the identity tests of 3.4, the mutations M0-M11 with measured
   floors (3.2), and the numerical sandwich (3.3).
4. A registered study, `omitted-variable-bound-plugin-se`, with four scenarios. It runs once, last.
   It ships with its page, a grid row and the ledger rows.
5. The docs and roadmap edits of Section 4.
6. The gates: `ruff format` and `ruff check` over the tree, mypy, the fast suite,
   `python -m tests.prose` with `--update` and a judged ledger, and `nox -s docs`.

### 1.4 Parity table

| comparator | what it implements | pairing with X26 |
| --- | --- | --- |
| R `sensemakr` | OLS partial-R² bounds for a regression coefficient | none: different estimand |
| R `dml.sensemakr` (`d5293ecb`) | the debiased (Lemma 3) $\nu^2$ only | none: no plug-in limits, and not pinned |
| DoubleML (`b69f86ef`) | the DR $\nu^2$; its plug-in fallback is called non-orthogonal and has no limits | none |
| pinned beta comparators (`ctmle`, `ctmle3`, `tmle3`, `drtmle`, `lmtp`, survival) | no omitted-variable bound | none |
| `geex` (the software of Saul and Hudgens) | a numerical-derivative stacked sandwich | not containerized (accepted). An independent Python reference of Equation (2) replaces it (3.3) |

`equivalence.csv` stays empty and schema-valid, as in RM22.

---

## 2. Design

### 2.1 What qualifies, and how a fit declares it

The fit declares its mechanism through the learner; there is no new argument. The rule reads the
**fitted fold models** through the capture, so a saved result without `estimator` still works.
The checks run in order. Fit-level checks come first, because each fold model is a clone. Then the
fold-level numeric checks run in fold order (F11).

| # | level | check | key |
| --- | --- | --- | --- |
| 1 | fit | the final model is exactly `LogisticRegression`. `LogisticRegressionCV`, a SuperLearner, the screen pipeline and other learners refuse | `cv_penalty` / `super_learner` / `screened` / `other_learner` |
| 2 | fit | each pipeline step before the last is exactly `StandardScaler` or `"passthrough"`, or `PolynomialFeatures` if admitted | `pipeline` |
| 3 | fit | a scaler with `with_mean=True` requires `fit_intercept=True` | `pipeline_intercept` |
| 4 | fit | the resolved penalty is none or L2 (see the resolution rule below) | `l1_penalty` |
| 5 | fit | `solver != "liblinear"` | `liblinear` |
| 6 | fit | `class_weight is None` | `class_weight` |
| 7 | fit | with K > 2, the fit is not one-vs-rest: `getattr(m, "multi_class", "auto") != "ovr"` (sklearn before 1.8) | `one_vs_rest` |
| 8 | fold | `m.classes_` equals the fit's arm codes (F5) | `missing_arm` |
| 9 | fold | root check (F2): $\delta_k=(H_k+P/C)^{+}(\sum_{\mathrm{train}} w s - P\theta_k/C)$. Refuse when $\max_j|\delta_{kj}|/\sqrt{[(H_k+P/C)^{+}]_{jj}}$ exceeds `ROOT_TOLERANCE`. The proposal is 0.05; measure it on the study scenarios and on `LogisticRegression(max_iter=1000)`. `n_iter_ == max_iter` selects the remedy text only | `score_not_zero` |
| 10 | fold | conditioning (F6): an exact rank loss of $H_k+P/C$ against the design's rank, or a condition number on the design's range above `CONDITION_LIMIT` (1e10) | `singular` |
| 11 | fold | the recomputed softmax of $x\theta_k$ equals the stored out-of-fold propensity, with a maximum absolute difference of 1e-8 or less | `mismatch` |
| 12 (optional, recommended) | fold | the ridge shrinkage $|D(H+P/C)^{+}P\theta/C|$ is at most `PENALTY_BIAS_FRACTION` (0.1) of SE($\nu^2$). The gate must be measured inactive on `binary_ridge` | `penalty_bias` |

Penalty resolution (D1) follows sklearn's `fit`:

| setting | resolves to |
| --- | --- |
| `C == inf` | none |
| `penalty=None` or `"none"` | none |
| `penalty="l2"` | L2 |
| `penalty="deprecated"` with `l1_ratio` 0 or `None` | L2 |
| anything else | refusal (`l1_penalty`) |

Check 9 verifies the assumed penalty per fold. An exactly collinear design passes: the eigen
pseudo-inverse on the range is exact (W8). Check 9 or check 10 catches separation.

### 2.2 Capture of the fitted mechanism

`src/cleverly/estimators/_nuisance.py`:

- `cross_fit_companion` takes an optional capture callable, the module-level
  `describe_mechanism`.
- `run_fold` calls the capture inside the worker and returns its plain record, so the record
  survives `map_parallel` with `n_jobs > 1`. Do not use a closure (F11).
- The default path stays bit-identical.

A new private module, `src/cleverly/estimators/_mechanism_fit.py`, holds a frozen `MechanismFit`:

| fields | content |
| --- | --- |
| `kind` | `"logistic"` or `"other"` |
| `learner_name`, `step_names` | names of the learner and its pipeline steps |
| logistic fields | `classes`, `coef`, `intercept`, `fit_intercept`, `C`, `penalty`, `l1_ratio`, `solver`, `class_weight`, `multi_class`, `n_iter`, `max_iter`, `is_cv` |
| scaler records, per step | `with_mean`, `with_std`, `mean_`, `scale_` |
| `PolynomialFeatures` | its parameters |

`NuisanceEstimates.treatment_fits: tuple[MechanismFit, ...] | None` holds one record per fold, in
fold order. It is `None` on a continuous treatment and with `fit_treatment=False`.

- `retilted(...)` replaces the mechanism, so it sets `treatment_fits=None` (`_nuisance.py` line 558).
- `at_level(...)` keeps the same $g$, so it keeps the fits (line 629).
- Tests cover both.

### 2.3 Mechanism-score module

The new private module is `src/cleverly/sensitivity/_mechanism_stack.py`.

`mechanism_limit_refusal(result, parameter) -> str | None` applies table 2.1. It reads
`result.repeats[0].nuisance.treatment_fits` and `result.data.covariates`.

`LogisticStack` holds one fold:

- the pipeline-transformed design plus the intercept;
- `theta` in reference form, and `P`;
- `probabilities`, `row_function` ($u_k$), `information` ($H_k+P/C$);
- `dg_dtheta` ($g_j(\delta_{jm}-g_m)x$);
- `root_step` (check 9) and `condition` (check 10).

`representer_g_derivative(...)` gives the closed forms below. Each is zero on the moved cells.

| group | representer (shipped builder) | nonzero $\partial\alpha/\partial g$ |
| --- | --- | --- |
| mean, arm a | $1\{A=a\}/g_a$ | $\partial_{g_a}=-1\{A=a\}/g_a^2$ |
| mean contrast a vs b | the difference of the two columns | the difference of the two |
| att, contrast a, reference r | $(1\{A=a\}-1\{A=r\}g_a/g_r)/p_a$ | $\partial_{g_a}=-1\{A=r\}/(g_rp_a)$; $\partial_{g_r}=1\{A=r\}g_a/(g_r^2p_a)$ |
| atc, contrast a, reference r | $(1\{A=a\}g_r/g_a-1\{A=r\})/p_r$ | $\partial_{g_r}=1\{A=a\}/(g_ap_r)$; $\partial_{g_a}=-1\{A=a\}g_r/(g_a^2p_r)$ |

A binary simplex row uses $\partial g_0=-\partial g_1$ (mutation M8 guards it).
`plugin_mechanism_term(result, repeat, parameter)` returns $\psi^\gamma$.

`benchmark()`'s short refit reads its own `data.covariates` and `treatment_fits` (F11). One
plug-in `benchmark()` test runs on a qualifying fit.

### 2.4 Wiring into `omitted_variable.py`

`_elements_for` under `method == "plugin"`:

- when the rule passes, `psi_nu2 = (nu2_element - nu2) * weights + psi_gamma + share term (ATT/ATC)`,
  and then the existing `psi_max_bias` follows;
- otherwise both curves are `None`.

State changes:

- `SensitivityElements` gains `limit_refusal: str | None`.
- `SensitivityBounds` stores `limit_refusal`, which replaces `_ESTIMATOR_LIMIT_REFUSALS`.
  `_limits_derived = limit_refusal is None and max_bias > 0`.
- `limit_refusal_reason()` is deleted, and `_robustness_item` reads `report["limit_refusal"]`
  first.

Output keys (Q6, accepted):

- `to_dict()` and `robustness_value()` carry `"nu2_estimator"` whenever the estimator is not
  `doubly_robust`, and `"limit_refusal"` exactly when a refusal applies.
- The DR zero-bias output drops `nu2_estimator` (lines 1174-1177 and 1873-1879). The affected
  tests are in step 7.
- `summary()` names the stacked logistic mechanism on a derived plug-in bound.

Docstrings to update: the module docstring (lines 45-52), `SensitivityElements`,
`sensitivity_elements`, `omitted_variable_bounds`, `robustness_value` and `SensitivityBounds`.

### 2.5 Features

| feature | treatment | evidence |
| --- | --- | --- |
| fixed weights (mean one) | $w$ enters $u_k$, $H_k$, $D_k$ and $\alpha^2$; the penalty allocation is $w_i/n$ | W1w, W5 |
| estimated weights | non-inferential status. `refuse_inference` refuses the limits first, and the diagnostics stay open | unit test |
| clusters | the row curve is unchanged; `influence_variance` sums by cluster | W1c. The coverage study does not cover clusters, as in RM22 |
| grouped or stratified folds | any `Folds` | W5 with grouped folds |
| baseline strata | marginal estimands unchanged; stratum parameters stay refused | existing tests |
| cross-fitting | the fixed-$K$ stack | W5, W6, `binary_crossfit` |
| repeats > 1, missing data, an intermediate, non-arm axes, DRTMLE, C-TMLE | refused fit-wide, unchanged | existing tests |

### 2.6 Refusal text

The full text is `f"nu2_estimator='plugin': {stem}. This fit does not qualify: {clause}."`.

Stem (F12). When `PolynomialFeatures` is admitted, the stem adds "or PolynomialFeatures":

> the plug-in nu^2 has a standard error only through the score of the fit's own treatment
> mechanism. E_n[alpha_hat^2] squares the fitted Riesz representer, so it moves at first order
> with the fitted mechanism. The limits need that mechanism to be a scikit-learn
> LogisticRegression, binary or multinomial, with no penalty or a fixed L2 penalty, fitted bare
> or after StandardScaler. For that model the stacked estimating equation of the mechanism score
> and the second moment gives the curve (Saul and Hudgens 2020). No source this package cites
> gives the curve for any other mechanism learner. The bias-adjusted bounds, rv, max_bias,
> benchmark() and contour() remain available. docs/roadmap.md F26 tracks this stop

| key | clause |
| --- | --- |
| `super_learner` | `the treatment learner is a SuperLearner. A library that contains LogisticRegression does not qualify, because the bound reads the ensemble's fitted mechanism and not one member's` |
| `screened` | `screen_treatment=True selects the covariates of the treatment model inside each fold, so the mechanism is not one fixed parametric model` |
| `cv_penalty` | `the treatment learner is LogisticRegressionCV, which selects C by cross-validation, so the penalty is data-adaptive. Pass LogisticRegression with a fixed C` |
| `other_learner` | `the treatment learner is {name}, not LogisticRegression` |
| `pipeline` | `the treatment learner is a Pipeline with the step {name} before the LogisticRegression. Only StandardScaler steps qualify. Transform the covariates before the fit, or pass the bare LogisticRegression` |
| `pipeline_intercept` | `a StandardScaler centers the covariates and the LogisticRegression sets fit_intercept=False, so the mechanism depends on the estimated column means. Set fit_intercept=True` |
| `l1_penalty` | `the LogisticRegression has an L1 or elastic-net penalty, whose score has no derivative where a coefficient is zero. Use l1_ratio=0 for an L2 penalty, or C=numpy.inf` |
| `liblinear` | `the LogisticRegression uses solver='liblinear', which penalizes the intercept. Use another solver` |
| `class_weight` | `the LogisticRegression sets class_weight={cw!r}, which changes its score. Declare observation weights with weights= instead` |
| `one_vs_rest` | `the LogisticRegression fits one-vs-rest, which is not the multinomial model` |
| `missing_arm` | `the training rows of fold {k} hold no unit of arm {a}, so the LogisticRegression of that fold is not the {K}-arm model` |
| `score_not_zero` | `the score of the LogisticRegression of fold {k} is not zero at its coefficients: the largest Newton step is {x:.3g} standard errors. Lower tol, raise max_iter, or use solver='newton-cholesky'` |
| `singular` | `the information matrix of the mechanism in fold {k} is singular (condition number {c:.3g}): the fitted probabilities reach 0 or 1, so the coefficients are not identified` |
| `mismatch` | `the stored treatment mechanism does not equal the LogisticRegression's own predictions` |
| `penalty_bias` (optional) | `the fixed L2 penalty moves nu^2 by {b:.3g}, which is more than {t} of its standard error. Raise C` |

Each clause gets a full-string test. `test_documentation_links.py` then expects `["F26"]`.

---

## 3. Evidence

### 3.1 Witnesses (`tests/unit/test_omitted_variable_plugin_limits.py`)

A new pure-numpy helper, `tests/discrete_law_logistic.py`, imports no package code. It provides:

- the logistic projection $\gamma(P)$, binary and multinomial, in reference form;
- an optional fixed-$\lambda$ ridge, $\arg\min E_P[\mathrm{loss}]+\|\beta\|^2_P/(2CN)$;
- complex-arithmetic Newton steps, so that complex-step Gateaux derivatives work;
- the plug-in functional $E_P[\alpha_b(g_{\gamma(P)})^2]$, with the shares and optional
  truncation.

| id | law and fit | check | tolerance |
| --- | --- | --- | --- |
| W1 | the two-arm law (`tests/discrete_law.py`), an oracle outcome, and `LR(C=inf)` linear in the numeric `W`. The model is misspecified on purpose | package `psi_nu2` equals the complex-step Gateaux derivative of the plug-in functional, row by row, for `ey1, ey0, ate, att, atc` | ATOL measured (expected 1e-8 or less); floors at least 1e4 × ATOL |
| W1w | W1 with weights (the `treatment_and_outcome` tilt) | the same check against the tilted functional | same |
| W1c | W1 in 50 clusters | the clustered lower-bound SE equals the SE from the exact curve | 1e-10 relative |
| W1r (D1) | W1 with `C=1.0` | the same check against the fixed-$\lambda$ ridge functional | same |
| W2 | the two-arm law, saturated (categorical `W`) | the plug-in `psi_nu2` equals the DR `psi_nu2`, which equals the Gateaux derivative of `law.riesz_second_moment` | same |
| W3 | the three-arm law (`tests/discrete_law_multi.py`), multinomial, linear and saturated | W1 and W2 for `ey`, `ate`, `att`, `atc`, reference `low` | same |
| W4 | the two-arm law with `g_bounds=(0.3, 0.7)`; the G = 0.25 cell clips | the same check against the truncated functional | same |
| W5 (F3) | simulated n = 200; fixed folds (4, grouped); fixed weights; **fixed** `g_bounds`; `newton-cg` or `newton-cholesky` with `tol=1e-14`, or test-owned Newton polishing | the infinitesimal jackknife. Perturb $w_i(1+\epsilon)$ with $\epsilon\approx10^{-4}$, **renormalize to mean one**, and refit each fold independently in the test. Then $n\,d\hat\nu^2/d\epsilon_i$ equals the package $\psi_{\nu^2,i}$ on 10 rows. Variants: binary, multinomial, ridge (W5-ridge, C = 1), a no-clip law and a clipped-cell law. Record the measured refit precision | rtol 1e-6 (the review measured 1e-8 to 1e-10) |
| W6 (acceptance: finite-difference Jacobian) | W5 folds | (1) the analytic $H_k+P/C$ equals the central-difference derivative of the summed row function; (2) the analytic $D_k$ equals the central difference of the fold's $\nu^2$ contribution; (3) `dg_dtheta` equals the finite differences of `predict_proba` | rtol 1e-6 |
| W7 (nonzero witness) | the W1 law | $\max_i|\psi^\gamma_i|$ exceeds a measured floor for every estimand, `ate` included | floor measured |
| W8 (F6) | the W5 data with one covariate column duplicated | the curve equals the curve of the deduplicated design | 1e-10 |
| P1 (D2) | `Pipeline(StandardScaler, LR(C=inf))` | the curve equals the bare-LR curve, row by row | measured, about 1e-8 |
| P2 (D2) | `Pipeline(StandardScaler, LR(C=1))` | the W5 jackknife | as W5 |
| P3 (optional) | `Pipeline(PolynomialFeatures(2), LR)` | the curve equals a bare LR on the expanded design | 1e-8 |

The comparators never read a package curve. Choose the solver tolerances so that the root step
stays below 1e-10 SE, and record the measured value.

### 3.2 Mutations

The mutations go in `TestTheWitnessHasTeeth`. Each one is a monkeypatch, and all run in one
process. Make a hash-verified backup first. Measure the floors on LR fits, round them down, and
pin each one by name.

| id | mutation | must fail |
| --- | --- | --- |
| M0 | none | passes |
| M1 | drop the mechanism block | W1, W2, W3, W5, W7. Pin the floors measured on the LR fits, not the F26 oracle numbers |
| M2 | an unweighted $H_k$ | W1w, W5 |
| M3 | the fold score on the test rows | W5 |
| M4 | no zero derivative on the clipped cells | W4, the clipped variant of W5 |
| M5 | the symmetric multinomial with a plain inverse, or the wrong reference | W3 |
| M6 | drop the share term for the plug-in ATT/ATC | W1 `att`/`atc`, W2 |
| M7 | $H_k$ as the mean over the training rows times n, in place of the training sum | W5 (cross-fit) |
| M8 | $g_0$ independent of $\theta$ (binary) | W1 `ate`/`atc`/`ey0` |
| M9 | drop $P/C$ from the information matrix | W5-ridge, W1r |
| M10 | drop the $(w_i/n)P\theta/C$ allocation | W5-ridge (the review measured 1 to 9 % at n = 300) |
| M11 | build the pipeline design from the raw X | P2 |

### 3.3 Independent numerical sandwich (the geex substitute)

`TestTheNumericalSandwich` checks the variance on three in-sample fits: binary, multinomial and
ridge. For each fit:

1. build the full stacked $\psi(O_i;\theta,\nu^2,p)$ in numpy, with the penalty allocation;
2. compute $\bar A_m$ by central differences, and $\bar B_m$ per Saul and Hudgens Equation (2);
3. compare against `influence_variance(psi_nu2)`, after the $n/(n-1)$ factor and centering.

The tolerance is 1e-6 relative.

The study module also rebuilds each replicate independently (RM22 `REBUILD_TOLERANCE`, 1e-8). Each
control curve is therefore the package curve minus a term that the package did not compute.

### 3.4 The ATE/ey identity and its conditions (F4)

**Derivation.** This is the package's own two-line derivation: projection geometry, not Neyman
orthogonality ($D\neq0$).

- For $\alpha=\sum_a c_a1\{A=a\}/g_a$, $\partial_\theta\alpha^2=-2\alpha^2\partial_\theta\log g_A$.
- At a correct model, $E[\partial_\theta\log g_A\mid W]$ is the score. Therefore $D=-2E[\alpha^2s]$
  and $\psi^\gamma=-2\Pi(\alpha^2\mid\mathrm{span}\,s)$.
- $h\mapsto h-2\Pi h$ is a reflection, so it keeps the variance. For comparison, IPW gives
  $h-\Pi h$.

**Conditions.** The identity needs a correct model, constant weights, iid rows and no active clip.
ATT and ATC lack the form.

**Tests.**

- (a) On the saturated W2/W3 laws, the weighted variance with and without $\psi^\gamma$ agrees to
  1e-10 for `ey`/`ate`.
- (b) On W1 and W1w, the two variances differ by more than a measured floor.

**Probe.** The table gives the population SD ratio: the curve without the mechanism term, over
the stacked curve.

| law | parameter | $\nu^2$ | bound (0.5, 0.3) | bound (0.5, 0.5) | bound (0.9, 0.9) |
| --- | --- | ---: | ---: | ---: | ---: |
| `make_linear_ate` | ate | 0.9997 | 0.9999 | 0.9998 | 0.9994 |
| `make_linear_ate` | att | 2.593 | 1.089 | 1.172 | 1.499 |
| `make_linear_ate` | atc | 2.595 | 1.089 | 1.171 | 1.498 |
| study multinomial | att[2 vs 0] | 2.238 | 1.128 | 1.234 | 1.584 |
| study multinomial | atc[1 vs 0] | 2.316 | 1.130 | 1.239 | 1.601 |

Coverage controls are therefore on ATT/ATC only. W1, W1c, W5 and W7 carry the ATE term. At the
correct model, the stacked plug-in is more efficient than DR: the binary ATT $\nu^2$ SD is 3.586,
against 3.713.

### 3.5 Registered study `omitted-variable-bound-plugin-se`

| item | declaration |
| --- | --- |
| modules | `tests/studies/omitted_variable_bound_plugin.py` and `..._properties.py`; the artifacts `tests/canonical/omitted_variable_bound_plugin/`; the page `docs/technical-reference/method-evidence/omitted-variable-bound-plugin-standard-error.md`; entries in `registry.py` and `descriptions.py`. `reference=None`, and `equivalence.csv` is empty and schema-valid |
| scenarios | `binary`: `make_linear_ate(n=1000)`, an in-sample TMLE, a `LinearRegression` outcome, `LogisticRegression(C=numpy.inf, max_iter=2000)`, estimands `ate, att, atc`. `binary_crossfit`: the same with `cross_fit=True, n_folds=5`. `binary_ridge` (D1): the same as `binary` with `LogisticRegression(max_iter=1000)`, so C = 1, the docs idiom. `multinomial`: a law in the study module. $W\sim N(0,I_3)$; logits $(0,\;0.3W_1-0.2W_2,\;-0.2W_1+0.3W_2)$; $Y=0.6\,\mathrm{step}[A]+W_1-0.5W_2+0.2W_3+N(0,1)$ with steps $(0,1,2.4)$; arms 0, 1, 2; in-sample; estimands `ate[2 vs 0]`, `att[2 vs 0]`, `atc[1 vs 0]`. The page records why `make_multi_arm` is not used: $E[1/g^3]\approx e^{14}$, and the curve SD is 709 |
| estimator and strength | `"plugin"`. `cf_y=0.5`, `cf_d=0.5`, `rho=1`. The page records that strength (0.5, 0.3) puts the ATT control at 1.089, against a band edge of 1.07 |
| primary rows | for each scenario and parameter: `nu2` (SE from `influence_variance(psi_nu2)`), `lower` and `upper` (the RM22 read-back). 4 × 3 × 3 = 36 rows |
| truths | binary: closed forms $4e^{0.07}$ and $2+2e^{0.07}$, with $\sigma^2=1$ and effect 1.5. Multinomial: 2-D Gauss-Hermite with 80 × 80 nodes for $E[1/g_a+1/g_b]$, $(p_a+E[g_a^2/g_r])/p_a^2$, $(p_r+E[g_r^2/g_a])/p_r^2$ and $p_a=E[g_a]$. The effects are 1.44, 1.44 and 0.6 |
| property family | `interval_calibration`. 36 positive cells `__correctly_specified` must hold the SE ratio in [0.93, 1.07] and coverage in [0.92, 0.98]. 24 cells `__inflated_se_control` cover att and atc × {nu2, lower, upper} × 4 scenarios, with an independent rebuild without $\psi^\gamma$. There is no ATE control (3.4) |
| replicates | 10,000 primary and 10,000 property per scenario. The coverage MC SE is 0.0022 |
| design test (F9), committed before the declaration commit | `tests/unit/test_omitted_variable_plugin_design.py`, which runs in a few seconds. (a) The quadrature truths at 60 and 80 nodes agree to 1e-10, and they agree with a 2e5-draw MC within its asserted error. (b) No law clips: P(any $g_a(W)<0.025$) < 1e-6 per law, because the auto ATE bound at n = 1000 is 0.0229 and the ATT/ATC bound is 0.025. (c) Every control's predicted SE ratio and power (99 % CI above 1.07 at R = 10,000) reach 0.9 or more. This uses 2e5-draw population curves or quadrature, and it computes `binary_ridge`. (d) For every positive cell, the predicted 99 % half-width of the SE ratio, from the curve's fourth moment at R = 10,000, is 0.035 or less. (e) If `penalty_bias` ships, it is inactive on `binary_ridge` |
| failure rule | the shared verdicts. A control fails when its CI does not rise above 1.07 |
| policy and red route (F10), declared before the run | `publication_policy="reporting"`. The red-cell owner is `X26-plugin-finite-sample`. The diagnostic runs the W5 jackknife and the numerical sandwich against the package curve on 20 replicates of the red cell. A mismatch is a defect: fix it and regenerate in this PR. If they agree, rerun the cell at n = 4000 with 5,000 replicates, and record `finite-sample, contracting` or `finite-sample, not contracting at n=4000` with a roadmap owner row. A red control reads `control underpowered`, with its ratio. No margin, budget, law or strength moves after a verdict |
| budget | First, a smoke run with 20 reps per scenario. Expect about 5.5 CPU-h, or 30 to 50 minutes of wall time on all cores. The cap is 8 wall hours. If the smoke run projects past the cap, stop and report. Do not cut replicates |
| run guard | HEAD equals the pushed `agent/beta-x26` |

---

## 4. Ordered checklist

1. After X34 merges: `git merge origin/main` and use the worktree `.venv`. Grep again for
   `X26|x26-plug|F26|_PLUGIN_LIMITS_REFUSAL|limit_refusal_reason|nu2_estimator`.
2. Baseline: run the fast suite. Pin the RM22 module hashes and the DR curve.
3. Add the capture (2.2) with its tests:
   - the default path is bit-identical;
   - it works with `n_jobs > 1`;
   - `retilted` clears it, and `at_level` keeps it.
4. Write `tests/discrete_law_logistic.py`, W1-W8, P1-P3 and the 3.4(a)/(b) tests first. They fail
   on main.
5. Build `_mechanism_stack.py`, the wiring and the refusals. Measure ATOL, `ROOT_TOLERANCE` and
   `CONDITION_LIMIT`. Measure `ROOT_TOLERANCE` on the study scenarios and on
   `LogisticRegression(max_iter=1000)`.
6. Make a hash-verified backup. Run mutations M0-M11 and pin their floors.
7. Tests:
   - Each refusal clause gets a full-string test. The cases are:
     - a SuperLearner with an LR in its library, and the default learner;
     - `screen_treatment=True`;
     - an L1 penalty (`saga`, `l1_ratio=1`, `C=1`), and `LogisticRegressionCV`;
     - a non-scaler pipeline, and a scaler with `fit_intercept=False`;
     - liblinear, and `class_weight="balanced"`;
     - `max_iter=1`;
     - a separated fold, and a fold missing an arm;
     - a corrupted capture.
   - Old-sklearn shapes through hand-built `MechanismFit` records: `penalty="none"`,
     `penalty=None`, `multi_class="ovr"`, `l1_ratio=None`.
   - Update these tests:
     - `test_omitted_variable_refusals.py`: oracle fits now give `other_learner`, and the DR
       zero-bias output loses `nu2_estimator`;
     - `test_documentation_links.py`: expects `["F26"]`;
     - `test_sensitivity_multi_arm.py`;
     - `tutorial_semantics/cross_fitting.py` and `point_treatment_tmle.py`;
     - the assessment robustness-row tests, and the `to_dict`/`robustness_value` key tests.
   - Add one plug-in `benchmark()` test.
8. Add the numerical sandwich (3.3).
9. Write the study modules and commit the design test. Then make the declaration commit, with the
   policy and the red route in the page draft.
10. Docs:
    - `validation-methods.md`, section "Standard error of the omitted-variable bound":
      - the plug-in curve row;
      - a two-column table (qualifying mechanism, other learner);
      - the learner-rule table;
      - the F1 clip and conditions text;
      - the 3.4 identity with its four conditions;
      - the witnesses and the study link;
      - Saul and Hudgens with locators;
      - the "`nu2_estimator=` accepts" sentence.
    - `inference.md` lines 137-140 and `scope-and-refusals.md` line 85: use the D1/D2 wording.
    - `natural-extension-verdicts.md`: mark row (h) as shipped, link the validation-methods
      anchor, and put the F1 conditions on line 55.
    - The new evidence page, `method-evidence/index.md`, the `validation-grid.md` row, the
      regenerated `red-cells.md`, `evidence.md` and `technical-reference/index.md`.
    - `user-guide/results-assessment.md`: add one working example with
      `LogisticRegression(max_iter=1000)`.
    - Leave the `reviews/notebook-review/refusal-inventory.md` record as it is.
11. Roadmap:
    - delete row 1.18 and the X26 section;
    - narrow F26 and line 112 to the admitted set from D1/D2, without an X26 link;
    - add an owner row only if a red cell occurs.
12. Gates: ruff, mypy, the fast suite, prose (`--update`, then judge the findings), and
    `nox -s docs`.
13. Push the branch. Run the study once, last, and verify the artifacts as LF. Then do the page
    numbers and the ledger, and run the suite and the docs again.
14. Write the PR body in the plans directory.

---

## 5. Risks and open questions (rev 2)

| # | question | decision |
| --- | --- | --- |
| Q1 | fixed-C ridge | admitted (D1) |
| Q2 | pipelines | StandardScaler/passthrough only (D2). `PolynomialFeatures` is optional with P3. Screening stays refused |
| Q3 | `fit_intercept=False` | accepted, except after a centering scaler |
| Q4 | cross-fitting | in scope |
| Q5 | clip | zero derivative and no refusal; the target is stated per F1 |
| Q6 | output keys | accepted; the tests are listed in step 7 |
| Q7 | collinearity and separation | the pseudo-inverse (W8); the root check and the condition number (F6) |
| Q8 | geex | not built; the numerical sandwich instead |
| Q9 | the sklearn version range | the 2.1 penalty resolution, the per-fold root check, and tests with old-shape records |
| Q10 | ATE controls are blind | accepted, with the 3.4 tests |
| Q11 | a mild multinomial law | yes, with the reason on the page |
| Q12 | the `penalty_bias` gate | ship it if it is inactive on `binary_ridge`. Otherwise document the bias |
| R1 | the solver tolerance limits ATOL | use tight solvers. Floors stay at least 1e4 × ATOL. Pin with rtol only where it is portable to CI |
| R2 | the RM22 study moves | pin its hashes and the DR curve (steps 2 and 13) |

---

## 6. Review disposition (`X26-plan-review.md`)

| item | disposition |
| --- | --- |
| F1 | adopted: the 1.2 clip and conditions rows, 3.5 design (b), and docs step 10 |
| F2 | adopted: check 9 (`score_not_zero`); `n_iter_` selects the remedy text only |
| F3 | adopted: the W5 specification, the 1.2 row function with its penalty allocation, W5-ridge and M10 |
| F4 | adopted: 3.4 rewritten, with tests (a) and (b) |
| F5 | adopted: check 8 (`missing_arm`). Confirmed: the "degenerate fold" in `learners/_fitting.py` |
| F6 | adopted: the root check plus the condition number, and W8 |
| F7 | adopted in 1.2 |
| F8 | adopted: M7 is defined, M8-M11 are added, and the M1 floors come from the LR fits |
| F9 | adopted: design test (a) to (e) |
| F10 | adopted: the jackknife and sandwich diagnostic, then the n = 4000 reading |
| F11 | adopted: the module-level capture; `retilted` and `at_level` (confirmed at `_nuisance.py` lines 558 and 629); the benchmark refit; the check order; old-shape records; the refusal inventory left as it is |
| F12 | adopted: 2.6 |
| D1 | adopted: the `binary_ridge` scenario, with 9 more positives and 6 more controls, about 1 more CPU-h |
| D2 | adopted: StandardScaler only. Confirmed: the scaler is unweighted, because `fit_learner` routes `sample_weight` to the final step (`_fitting.py` line 176). `PolynomialFeatures` stays optional |
| rejected | none |

---

## 7. Orchestrator decisions (2026-10-07, carried from rev 1)

- Ridge with a fixed declared C (not CV-selected) is still an M-estimator with a stacked score (the penalty enters the score and the Jacobian). Admit it unless the reviewer shows the plug-in Riesz representer target changes in a way that breaks the bound's interpretation. Penalties selected by CV stay refused.
- Pipeline: admit a Pipeline whose steps are deterministic transforms or fixed-parameter estimators with their own estimating equations (e.g. StandardScaler + LogisticRegression) only if cheap to stack. Otherwise keep it refused with an exact message. The reviewer decides.
- nu2_estimator / limit_refusal keys: accepted. No geex container (independent numerical sandwich): accepted.

## Orchestrator note (2026-10-08): linear-remainder check

Before implementation, check every interval this plan ships against the linear-remainder pattern
in AGENT-BRIEF.md ("Check every interval against the linear-remainder pattern") and
LINEAR-REMAINDER-AUDIT.md. Record the result in the progress file. If an interval is exposed, stop
and report before implementing it.

---

## 8. Rev 3 delta: rebase on main 74781afd (2026-10-15, cloud session c3ei6p)

Rev 2 was written against `d7727727` (2026-10-07). Main has since merged X15 (known mechanism),
RM42a (reason codes), RM43 (hard-stop review), RM39b2 (property-module contract), X31 and others.
Rev 2 is saved as `_x26_plan_rev2.md`. Sections 1 to 7 stand except where this section overrides
them. Branch: `claude/project-thread-c3ei6p` in cleverly-tmle (not `agent/beta-x26`); the run guard
reads that branch. The line "Implementation starts only after X34 merges" is void: X34 folded into
X21, and TRACKER gated X26 on X31, which merged as #335.

### 8.1 Known mechanism (RM43 F26 (b), now in the X26 roadmap row)

RM43 moved "the plug-in limits with a declared known mechanism" into X26
(`hard-stop-review.md` F26 (b); roadmap X26 acceptance: "a known-mechanism witness"). Conditions
row: "a declared known mechanism, with no truncation of it".

| item | decision |
| --- | --- |
| predicate | `repeat.nuisance.treatment_mechanism == "known"` (a `KnownPropensity`). The fit already refuses any `g_bounds` that moves a known value (`moved_known_values_refusal`, X15), so the clip is never active. The stack asserts that the `Truncation` of the bounds moves no cell, and refuses with clause `known_truncated` if it ever does (defence in depth; unreachable through the public API) |
| curve | $\psi^\gamma = 0$. $\psi_{\nu^2} = w(\alpha(g_0)^2-\nu^2) + \psi^p$ (ATT/ATC share term). Linearity plus the delta method for the share |
| learner rule | not read: the fit has no fitted mechanism. Checks 1 to 12 of 2.1 run only on an estimated mechanism |
| witness W9 | two-arm and three-arm finite laws with the law's own $g_0$ declared via `treatment_probabilities=`: the package curve equals the Gateaux derivative of $P\mapsto E_P[\alpha(g_0)^2]/p(P)^2$ (with $g_0$ held fixed) row by row, for `ey`, `ate`, `att`, `atc` |
| mutation M12 | add the logistic $\psi^\gamma$ to a known-mechanism fit (treat it as estimated): must fail W9 |
| study | new scenario `binary_known`: `make_linear_ate(n=1000)` with its true propensity declared known, in-sample TMLE, `LinearRegression` outcome; estimands `ate, att, atc`; 9 positive cells; no `inflated_se_control` (there is no $\psi^\gamma$ to drop). The design test computes its positives' half-widths like the others |

### 8.2 Refusal contract under RM42a

Every mechanism refusal raises `CapabilityError(..., reason=RefusalReason.INFERENCE_GAP,
roadmap="F26", alternative=<text>)`, as the `plugin` branch of `_limit_refusal` does today. The
`alternative` is "Fit the bound with nu2_estimator='doubly_robust', which has derived limits for
any mechanism learner." for the learner keys (1 to 7), and the clause's own remedy for the fold
keys (8 to 12). The message keeps the 2.6 stem and clause. `SensitivityBounds` stores
`limit_refusal: str | None`; the `_limit_refusal` order (inference status first, then the
mechanism reason, then zero bias) is unchanged. The stem's citation of the bound's lemma follows
the module's current wording (the RM43 note on arXiv v5 Lemma 2 versus v6 Lemma 3 is not
re-litigated here).

### 8.3 RM39b2 property contract and pass probability

The study follows the current study contract: `draw_and_fit` returns `replication.PhaseResult`;
the property module declares `FAILURE_BOUND = 0.01`, `PROPERTY_RULES` and `PROPERTY_WITNESS` and
runs through `replication.fit_properties`; each clause gets its `clause-bindings.csv` row; every
`passed` column is read by the property module. Model the modules on
`tests/studies/omitted_variable_bound*.py` as they are on main.

Replicates: 3.5 sizes R = 10,000 per scenario. The design test adds (f): the family-wise pass
probability of all positive cells under perfect calibration, by the arm-pooled predictive rule,
is at least 0.95; if it is not at R = 10,000, R becomes the smallest multiple of 400 that reaches
0.95, computed before the declaration commit. With `binary_known` there are 5 scenarios, 45
positive cells and 24 controls.

### 8.4 Experimental standard (RM42b, in flight)

X26 adds no refusal for a composition that is well posed but outside the study (multinomial
cross-fit, weights, clusters, pipelines, grouped folds). Those open with the witnesses as
evidence. If RM42b has merged when X26 is ready, those configurations take its experimental
label through RM42b's API; if not, RM42b's repo-wide conversion labels them. State of RM42b asked
of the coordinator 2026-10-15.

### 8.5 X22 (h) composition

`treatment_adjustment` is not on main (X22 open). The stack builds its design from
`result.data.covariates`, which is what `fit_nuisances` trains the treatment learner on today. A
learner-rule check reads the design the treatment model was trained on; if X26 merges first, the
X22 thread adds the restriction sentence its plan G13 names and points the design at the
treatment covariates. If X22 merges first, X26 adds check 0: when the fit's treatment covariates
differ from its adjustment set, the limits read the restricted model and the summary says so
(X22 plan I-2.6.4 wording), with the design built from those covariates.

### 8.6 Environment facts

scikit-learn 1.9.1, numpy 2.5.4 in the cloud venv. CI installs the latest scikit-learn; the floor
is `>=1.3`. The penalty-resolution table of 2.1 covers 1.8+ (`penalty` deprecated, `l1_ratio`).

### 8.7 Order of work (replaces section 4 step 1)

1. Plan rev 3 review (Opus medium) of this section only.
2. Steps 2 to 8 of section 4, with W9 and M12 added.
3. Study modules, design test, pre-queue design review (Opus medium), declaration commit.
4. Implementation review (Opus medium), remediation.
5. The study runs in the cloud (Python only), once, last; post-run review; PR; CI.

### 8.8 Rev 3.1: disposition of `X26-plan-review-rev3.md` (all adopted)

| item | disposition |
| --- | --- |
| R1 | adopted: the study follows the R1 table (template `omitted_variable_bound*.py`; shared calibration rule, no `PROPERTY_RULES`; `FAILURE_BOUND`, `PROPERTY_WITNESS = SAMPLE_WITNESS`, `StudyRecord(failure_bound=...)`; clause bindings generated by `property_differential --bindings` then `--write` after the property rows are committed) |
| R2 | adopted: steps 10 and 11 use the R2 list (roadmap 133, 245, 1328, 1378, 1876-1884; hard-stop-review 70 and 174; verdict row (h); validation-methods 919; `test_documentation_links.py`) |
| R3 | adopted: check 0 `treatment_design` (INFERENCE_GAP, no roadmap) when `nuisance.treatment_covariates != data.covariate_names` |
| R4 | adopted: order fit-wide rules, known branch, learner rule; W9 functional as written in R4 (b); weighted W9; M6 extended to W9; M12 as defined; summary names the known mechanism; `known_truncated` is INVALID_DECLARATION |
| R5 | adopted: `binary_known` reads `linear_dgp().propensity` through `treatment_probabilities=`; design test (g); the optional shrunken-SE controls are added (6 cells, no extra fits) |
| R6 | adopted: roadmap F26 on learner keys only; remedies move into `alternative`; the stored record carries `roadmap` and `reason` |
| R7 | adopted: (f) uses `calibration_pass_probability` at ratio 1 and coverage 0.95; R is the smallest multiple of 400 reaching 0.95 (minimal, as the precedent); budget recomputed before declaration |
| R8 | adopted: floor 1.8; check 7 and the old-shape tests dropped; `penalty` read with `getattr` |
| R9 | adopted as listed |
| R10 | noted: the early commit 4dda1d98 is amended by R3, R6 and R8 before the next step. Linear-remainder result (not exposed) goes in `X26-progress.md` |

## 9. Rev 4: second-order bias correction of the plug-in $\nu^2$ (2026-10-16, cloud session c3ei6p)

### 9.1 Decision and evidence

The pre-queue design review found that the cross-fitted plug-in $\nu^2$ under-covers.
`tests/diagnostics/x26_crossfit_bias/` (cleverly-tmle f6d51972) measures it on the binary law
(cross-fitted, five folds, `LogisticRegression(C=numpy.inf)`, 2,000 draws at n = 1000, 1,000 at
n = 4000):

| n | fitting | ATE $\nu^2$ coverage | bias / SD | ATT $\nu^2$ bias / SD | ATE lower-bound bias / SD |
| --- | --- | --- | --- | --- | --- |
| 1000 | cross-fitted | 0.8845 | +1.44 | +1.00 | -0.32 |
| 1000 | in sample | 0.969 | +0.43 | +0.38 | 0.00 |
| 4000 | cross-fitted | 0.914 | +0.84 | +0.57 | -0.14 |
| 4000 | in sample | 0.955 | +0.24 | +0.22 | +0.01 |

The SE ratio is 1.01 to 1.08 everywhere, so the curve is right and the bias is the defect. The
bias is $O(1/n)$ against an SE of $O(n^{-1/2})$, but $\alpha^2 \sim g^{-2}$ makes its constant
large. Eric chose (card, 2026-10-16 00:41 UTC) to bias-correct the plug-in rather than refuse
cross-fitted fits (rev 3.2 shipped the `cross_fit` refusal, roadmap F26) or label them.

### 9.2 The estimator

Write fold $k$'s test mean $T_k(\theta) = n^{-1}\sum_{i\in\mathrm{test}_k} w_i\,\alpha_i(\theta)^2$,
so $\hat\nu^2 = \sum_k T_k(\hat\theta_k)$, and $\theta^*_k$ for the population root of the
unpenalized fold score. A second-order expansion of $T_k(\hat\theta_k)$ about $\theta^*_k$
gives $E[\hat\nu^2] - \nu^2(\theta^*) = B + o(1/n)$, with

$$
B = \sum_k \Big[ D_k^\top \beta_k + \tfrac12 \operatorname{tr}(G_k V_k) + c_k \Big],
$$

| symbol | meaning | estimate |
| --- | --- | --- |
| $D_k$ | $\nabla_\theta T_k$ | the shipped $D_k$ |
| $G_k$ | $\nabla^2_\theta T_k$ | closed form, 9.3 |
| $V_k$ | $\operatorname{Var}\hat\theta_k$ | sandwich $J_k^{+} M_k J_k^{+}$, $M_k = \sum_{\mathrm{train}} w_i^2 s_i s_i^\top$ (cluster sums under `id=`) |
| $\beta_k$ | $E\hat\theta_k - \theta^*_k$ | the M-estimator second-order bias (9.4) plus the ridge shift $-J_k^{+}P\theta_k/C$ |
| $c_k$ | $E[(\nabla T_k - E\nabla T_k)^\top(\hat\theta_k - \theta^*_k)]$ | zero when test and train are disjoint; in sample, $n^{-1}\sum_i w_i \nabla(\alpha_i^2)^\top J^{+} w_i s_i$ (one fold, test = train) |

The corrected estimate is $\hat\nu^2_{bc} = \hat\nu^2 - \hat B$. $\hat B$ is $O_p(1/n)$ and its
estimation error $O_p(n^{-3/2})$, so the curve of $\hat\nu^2_{bc}$ is the shipped curve: the
limits use it unchanged. `max_bias`, the bounds, `rv` and `rva` read $\hat\nu^2_{bc}$.

Scope: every fit the stack admits, in sample and cross-fitted, binary and multinomial, with no
penalty or a fixed L2 penalty. The known mechanism has $B = 0$. A learner the stack does not
admit keeps the raw $E_n[\hat\alpha^2]$ and its F26 refusal. `to_dict()` and the summary report
$\hat B$ (`nu2_correction`) beside the corrected value, so a reader sees both.

Consequences:
- The `cross_fit` refusal goes (`OUT_OF_FOLD_REFUSED`, the F26 kept-claim row for an out-of-fold
  logistic model). The in-sample estimate changes too; the running in-sample study is superseded
  and reruns.
- The ridge shift enters $\beta_k$, so the `penalty_bias` gate is no longer needed for coverage.
  Q-R4a below asks whether to drop it or keep it as a guard on a large correction.
- A guard: refuse (`correction_unstable`, INFERENCE_GAP, no roadmap) when $|\hat B|$ exceeds a
  declared fraction of SE($\nu^2$), for example 1.0. Past that the $o(1/n)$ remainder is not
  negligible. Q-R4b asks for the fraction and whether the guard is wanted.

### 9.3 Closed forms

With $g$ the softmax in reference form and $b_m = \partial\alpha/\partial g_m$ (shipped,
zero on clipped cells), $e_{ml} = \partial^2\alpha/\partial g_m\partial g_l$ (new, zero on clipped
cells), $\nabla g_m = x\,g_m(e_m - g)_{-r}$ and $\nabla^2 g_m$ from the softmax:

$\nabla^2(\alpha^2) = 2\nabla\alpha\nabla\alpha^\top + 2\alpha\nabla^2\alpha$,
$\nabla\alpha = \sum_m b_m\nabla g_m$,
$\nabla^2\alpha = \sum_m b_m\nabla^2 g_m + \sum_{m,l} e_{ml}\nabla g_m\nabla g_l^\top$.

For the ATE $\alpha = 1\{A=a\}/g_a - 1\{A=b\}/g_b$: $e_{aa} = 2\cdot1\{A=a\}/g_a^3$. The ATT and ATC
add the share; `representer_g_derivative` grows a second-derivative output.

### 9.4 The M-estimator bias

Rilstone, Srivastava and Ullah (1996, *Journal of Econometrics* 75, 369-395, the second-order
bias of a nonlinear M-estimator) give $\beta = Q\{E[\nabla s_i\,Q s_i] - \tfrac12 H[QSQ]\}/n$
with $Q = -(E\nabla s)^{-1}$, $S = E[s s^\top]$, $H$ the third-derivative array. For a canonical
logistic score, $\nabla s_i$ depends on $x_i$ only, and under a correct model the first term is
zero and the second reduces to Cox and Snell (1968) / Firth (1993, Biometrika 80, eq. (4.1)):
$\beta = -\tfrac12 J^{-1} a$, $a_t = \operatorname{tr}(J^{-1}\partial J/\partial\theta_t)$.
The plan uses the general (sandwich) form, which holds with sampling weights and under
misspecification of the working model for its own $\theta^*$. Locators to verify by the
research session before implementation: RSU 1996 Proposition 3.2 (or the numbered result that
states the bias), Firth 1993 Section 4, and a source for the second-order bias of a smooth
function of a cross-fitted M-estimator, or the derivation written out here as package theory.

### 9.5 Evidence

| item | check |
| --- | --- |
| W10 | each closed form ($G_k$, $e_{ml}$, $\nabla^2 g$, $\partial J/\partial\theta$) against central differences, binary and three-arm, weighted, clipped cells |
| W11 | $\beta$ of the saturated binary logistic model against its exact Cox–Snell value per cell |
| W12 | $\hat B$ against a seeded Monte Carlo of $E[\hat\nu^2]-\nu^2$ on a small law (a fast-suite test at a size where the remainder is visible), in sample and cross-fitted |
| M13 to M16 | drop $\beta$, drop $\frac12\operatorname{tr}(GV)$, drop $c$ in sample, use model-based $V$ under weights: each fails W12 or the study |
| diagnostic | `x26_crossfit_bias` re-reads with the correction: corrected bias / SD at n = 1000 and 4000 |
| study | the in-sample cells rerun on the corrected estimator; add `binary_logistic_crossfit` (and `multinomial_logistic_crossfit` if the design test sizes it) back, with $\nu^2$ and bound cells; pilot on a disjoint stream first; design test sizes R |

### 9.6 Order

1. Opus-medium review of this section; research session verifies 9.4 locators.
2. Implement 9.2 to 9.4 with W10 to W12 and M13 to M16; drop or keep the gates per the review.
3. Re-read the diagnostic with the correction. If the corrected cross-fitted bias at n = 1000 is
   not below 0.25 SD, stop and report before the study.
4. Study rescope, pilot, pre-queue review, declaration, run, then docs, PR.

### 9.7 Open questions

| id | question | default |
| --- | --- | --- |
| Q-R4a | keep `penalty_bias` once the shift is corrected | drop it; the correction covers it |
| Q-R4b | a guard on $|\hat B|$ / SE | refuse above 1.0 SE |
| Q-R4c | correct in sample too | yes: one estimator, and the in-sample bias is 0.43 SD at n = 1000 |
| Q-R4d | name: keep `nu2_estimator="plugin"` for the corrected value | yes, and report `nu2_correction` |

### 9.8 Sources (research session, 2026-10-16 00:55; answers in cleverly-references\X26\answers.md)

| claim | source and locator | read |
| --- | --- | --- |
| M-estimator O(1/n) bias $\frac1n Q\{E[V_1 d_1] - \frac12 H_2 E[d_1\otimes d_1]\}$ | Rilstone, Srivastava and Ullah (1996), J. Econometrics 75(2), Proposition 3.2 (appendix eq. A.17, p. 390); corrigendum Rilstone and Ullah (2005) | secondary only (Chen and Giles EWP0906 Lemma 1 eq. 7); cross-checked against Newey and Smith (2004) Theorem 4.1 with m = p |
| Cox–Snell bias, canonical family | Firth (1993), Biometrika 80, Section 2 p. 29, Section 3.1 p. 30, eqs. (3.1)-(3.2) p. 32 | read |
| multinomial logit bias reduction | Kosmidis and Firth (2011), Biometrika 98, eq. (5), Theorem 1 | per research session |
| expansion of a smooth function of an M-estimator | Newey and Smith (2004), Econometrica 72(1), eq. (3.1) p. 225, eq. (4.1)-(4.2) pp. 227-228, Theorem 4.1 | read |
| held-out fold: no covariance term; in sample: $+\frac1n E[\nabla f^\top\psi]$ | derivation (package theory), checked against AIC (p/n) and TIC; nearest analogue Efron (2004) JASA eq. (2.8) | derivation |

Conditions (RSU): iid rows; derivatives of the score to order 2 with finite second moments;
invertible expected Jacobian near $\theta^*$; Lipschitz top derivative. Clusters replace rows by
clusters.

### 9.9 Rev 4.1: disposition of `X26-plan-review-rev4.md` (all adopted)

Probe scripts: `_x26/probe.py`, `_x26/varprobe.py`, `_x26/exact.py` (git add -f).

| item | disposition |
| --- | --- |
| B1 | adopted: the RSU term is $+\frac12 h[QSQ]$ with $h = E\nabla^2 s$; mutation M17 flips it |
| B2 | adopted: the variance estimate is bias-corrected at the same order. One engine (S1) gives the second-order bias of $E_n f(Z;\hat\eta)$ for a smooth $f$ of the stacked M-estimator $\hat\eta$; it runs on $f = \alpha^2$ (the point) and on $f = \psi^2$ (the variance, mechanism and share terms included). Probe: SE ratios 1.02 and 1.00 after both corrections |
| B3 | adopted through S1: the share $p$ and the weight mean are stacked parameters, so their terms come from the engine. The known mechanism gets $B \ne 0$ for ATT and ATC |
| B4 | adopted: refuse `truncation_active` (INFERENCE_GAP, no roadmap) when any row is clipped or within 3 standard errors of its fitted logit from a bound |
| B5 | adopted: drop the $|\hat B|$/SE guard; refuse `correction_unstable` when $\hat B^2/\hat\nu^2 > 0.25\,\mathrm{SE}(\nu^2)$; the constant is fixed before the pilot and not retuned |
| S1 | adopted: the engine is the RSU / Newey–Smith bias of $E_n f(Z;\hat\eta)$ with $\hat\eta$ the stacked root ($\theta_k$, $p$, weight mean, $\nu^2$), cluster sums, held-out and in-sample forms (9.8). Derivatives in $\eta$ are closed form where 9.3 gives them and central differences otherwise, each witnessed |
| S2 | adopted: the weight mean is stacked, so the ratio term enters |
| S3 | adopted: within-cluster cross-products in sample |
| S4 | adopted: W12 becomes the exact-law enumeration of `_x26/exact.py`, extended to weight heterogeneity, ATT share, known-mechanism ATT, three arms, ridge and a cell at a bound (which must refuse); mutations M13-M20 (drop $\beta$, drop $\frac12\mathrm{tr}$, drop $c$, model-based $V$, flip B1 sign, $n$ vs $n_{train}$, drop share, derivatives on clipped cells) |
| S5 | adopted: report sd($\hat B$)/SE as measured (0.14-0.27 at n = 1000); refuse `corrected_nonpositive` when $\hat\nu^2_{bc} \le 0$ or the corrected variance $\le 0$ |
| S6 | adopted: the stop rule is two-sided, every estimand, both n, with the SE ratio |
| S7 | adopted: the multinomial cross-fitted cell is in the study |
| S8 | adopted: conventions are re-derived here, not copied |
| nits | adopted; `OUT_OF_FOLD_REFUSED`, the `cross_fit` refusal, `penalty_bias` and the diagnostic's context manager go |
| Q-R4a-d | drop `penalty_bias`; guard as B5; correct in sample too; keep `plugin`, always report `nu2_correction` (0.0 known ATE, None for an unadmitted learner) and the variance correction; the summary says "second-order corrected" |

Study (rev 4.1): cells binary, ridge, multinomial, each in sample and cross-fitted; binary_known;
`binary_unbalanced` (intercept -1.5, treated share about 0.19, no clipping). Primary n = 1000;
n = 4000 at reduced R for the cross-fitted and unbalanced cells. Pilot on a disjoint stream,
about 400 replicates per cell, gates: |corrected bias| <= 0.25 SD in every $\nu^2$ cell, the
predicted SE ratio inside the band, the guard firing rate below the failure bound. If a gate
fails, stop and report: restore the rev 3.2 `cross_fit` refusal, or label cross-fitted fits.

### 9.10 Rev 4.2: the corrected diagnostic and Eric's decision (2026-10-16 04:22 UTC)

The 9.6 stop rule fired on the $\nu^2$ SE ratio (cleverly-tmle 6c38d71f,
`tests/diagnostics/x26_crossfit_bias/`): corrected $\nu^2$ bias is at most 0.072 SD in every cell,
but its SE ratio at n = 1000 is 0.73-0.75 cross-fitted and 0.90-0.92 in sample (0.95-0.98 at
n = 4000). The corrected bound limits cover 0.947-0.959 with SE ratios 0.986-1.019 in every cell.
No accessor publishes a $\nu^2$ interval. Refusals at n = 1000 cross-fitted, of 2,000 draws x 3
parameters: `corrected_nonpositive` 22, `correction_unstable` 7, `truncation_active` 2.

Eric chose (card) "Ship, bounds judged": keep the correction; the study's claim cells are the
bound limits (lower and upper, with their controls); the $\nu^2$ rows are published as measured
diagnostics with the n = 1000 shortfall stated. Study failure accounting must be per parameter,
so a refusal of one parameter does not void the others' cells.
