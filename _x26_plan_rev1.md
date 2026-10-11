# X26 plan: plug-in omitted-variable limits with a declared parametric mechanism

Row: X26 (roadmap priority 1.18, X18 part (h)). Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x26`,
branch `agent/beta-x26`, based on origin/main `d7727727`. X26 is the last beta row, so start by
merging origin/main after X34 (and every earlier row) lands. Planning probes:
`_x26_probe.py`, `_x26_probe2.py` (population curves, independent numpy, n = 2e6).
Source text read: `_x26_saul2020.pdf/.txt` (JSS open access, anonymous download).

---

## 1. Scope, contract, DoD, parity

### 1.1 What ships

`nu2_estimator="plugin"` today refuses `ci_lower`, `ci_upper`, `robustness_value_ci`, the three
`plugin_interval_*` names and `rva` (`_PLUGIN_LIMITS_REFUSAL`, `_ESTIMATOR_LIMIT_REFUSALS` in
`src/cleverly/sensitivity/omitted_variable.py`). X26 opens all of them, for every estimand the bound
already covers (`ey`, `ate`, `att`, `atc`, binary and K-arm contrasts), when the fit's **own**
treatment learner is an unpenalized scikit-learn `LogisticRegression` (binary or multinomial),
in-sample or cross-fitted, with or without fixed weights and clusters. Every other learner keeps
the refusal (F26), with a sentence that names why this fit does not qualify.

Unchanged: the doubly robust path (curves, numbers), `benchmark()`, `contour()`, every fit-wide
rule in `_FIT_WIDE_BOUND_RULES`, the inference-status-first ordering of `_limit_refusal`, the
zero-bias refusal. No registered study moves: no study uses `nu2_estimator="plugin"` (grep), and
the RM22 study (`omitted-variable-bound-se`) reads the DR path and the helper
`_conditioning_share_influence`, which stays unchanged by name and body.

### 1.2 Contract

| item | contract |
| --- | --- |
| base results | (1) Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026), arXiv 2112.13398v6: Theorem 2 (Section 3.2) bias of a linear functional; Equation (14) (Section 4) the bounds; Theorem 4 (Section 4) the curve of each bound end as the estimate's curve plus or minus strength times the curve of $S=\sqrt{\sigma^2\nu^2}$, $\psi_S=(\sigma^2\psi_{\nu^2}+\nu^2\psi_{\sigma^2})/(2S)$; Lemma 3 the $\sigma^2$ score. (2) Saul and Hudgens (2020), *J. Stat. Softw.* 92(2), doi:10.18637/jss.v092.i02: Section 2, Equation (1) (stacked estimating equation $\sum_i\psi(O_i,\theta)=0$), the definitions $A(\theta_0)=E[-\dot\psi]$, $B(\theta_0)=E[\psi\psi^\top]$, $V=A^{-1}BA^{-\top}$, and Equation (2) (empirical sandwich); Section 3.5, Equation (4) (a propensity-model nuisance stacked with the target parameter, the exact pattern used here); regularity conditions by reference to Boos and Stefanski (2013), Section 7.2 |
| step (standard) | stacked estimating equation of (i) the mechanism score and (ii) the second-moment equation $w\{\alpha(O;\gamma)^2-\nu^2\}=0$, plus the existing share equation for ATT/ATC; then the chain rule into $S$ and the delta method of Theorem 4. For cross-fitting, a fixed-$K$ stack of $K$ fold scores (one $\gamma_k$ per fold) |
| curve of the plug-in $\nu^2$ | $\psi_{\nu^2,i}= w_i(\alpha_i^2-\nu^2)+\psi^{\gamma}_i+\psi^{p}_i$; $\psi^{p}_i=-2\nu^2w_i(1\{A_i=c\}-p)/p$ for ATT/ATC (the shipped `_conditioning_share_influence`, valid because every plug-in representer is $h/p$); $\psi^{\gamma}_i = n\sum_{k:\,i\in\mathrm{train}_k} D_k\,H_k^{-1}\,s_k(O_i)$ with $s_k(O_i)=w_i\,x_i\otimes(e_{A_i}-g_k(x_i))_{-r}$, $H_k=\sum_{j\in\mathrm{train}_k} w_j\,[\mathrm{diag}(g_{k,-r})-g_{k,-r}g_{k,-r}^\top]\otimes x_jx_j^\top$, $D_k=\frac1n\sum_{j\in\mathrm{test}_k} w_j\,\partial_\theta\alpha_j^2|_{\theta_k}$. In-sample ($K=1$, train = test = all rows) this is $D J^{-1}s_i$ with $J=\frac1n\sum w H$ |
| parameterization | reference-class (drop the lowest arm $r$ of the fitted classes): $\theta_m=\beta_m-\beta_r$ from sklearn's symmetric `coef_`/`intercept_`. Binary sklearn fits are already in this form. The curve is invariant to the invertible reparameterization; the reference form removes the symmetric null direction of the unpenalized multinomial |
| clip rule | $\partial\alpha/\partial g$ is zero on every cell that `Propensity.truncate(bounds)` marks as moved (binary: both columns when $g_1$ moved; K arms: per cell). The bounded functional is Lipschitz with kinks of measure zero under a continuous covariate law. The target is $\nu^2$ of the truncated representer, which is the shipped DR convention |
| inherited conditions | a correctly specified mechanism model (otherwise the plug-in estimates $\nu^2(\gamma^*)\ne\nu_0^2$; the curve is still the curve of that functional); $E[\alpha^4]<\infty$ (the truncated representer guarantees it); an invertible $J_k$ in the identified directions; the TMLE conditions of the bounded estimate (unchanged); a solver that reached its own convergence criterion. Not checkable: correct specification. Checked: the rest (refusals below) |
| objection search | F26 records no curve for an arbitrary learner; that case stays refused. DoubleML's "non-orthogonal" describes the arbitrary-learner plug-in. No source records the parametric stack as open or defective. No new limit theorem: M-estimation (Boos and Stefanski 2013, Section 7.2) plus Theorem 4's delta method |
| learner rule | the bound reads the fit's own $\hat g$. Only the fit's own fitted model supplies the score. Exact type `sklearn.linear_model.LogisticRegression` per fold. A Super Learner whose library holds that model is refused |

### 1.3 Definition of done

1. A mechanism-parameter capture on the treatment fit, a mechanism-score module, and the stacked
   curve for binary and multinomial logistic mechanisms, in-sample and cross-fitted.
2. The four limits (`ci_lower`, `ci_upper`, `robustness_value_ci`, `rva`) and the three
   `plugin_interval_*` diagnostics open only under the learner rule; every other learner refuses
   with the exact sentence of Section 2.6.
3. Exact-law witnesses (Section 3.1) with committed mutations (Section 3.2) and floors.
4. A registered study `omitted-variable-bound-plugin-se` run once, last, with its page, grid row,
   ledger rows.
5. Docs and roadmap edits (Section 4): X26 deleted, F26 narrowed, verdict row (h) marked shipped.
6. Handoff gates: `ruff format` + `ruff check` (whole tree), mypy, fast suite
   `pytest -q -n auto --dist loadgroup`, `python -m tests.prose` + `--update` + judged ledger,
   `nox -s docs`.

### 1.4 Parity table

| comparator | what it implements | pairing with X26 |
| --- | --- | --- |
| R `sensemakr` (Cinelli and Hazlett) | OLS partial-R² bounds for a regression coefficient | none: a different estimand and estimator |
| R `dml.sensemakr` (commit `d5293ecb`, read for RM22) | debiased (Lemma 3) $\nu^2$ only, cross-fitted share | none: no plug-in $\nu^2$ limits. Not pinned in any container |
| DoubleML (`b69f86ef`) | DR $\nu^2$; plug-in fallback called non-orthogonal, no limits for it | none |
| pinned beta comparators (`ctmle`, `ctmle3`, `tmle3`, `drtmle`, `lmtp`, survival packages) | no omitted-variable bound | none |
| `geex` (Saul and Hudgens 2020's own software) | numerical-derivative stacked sandwich | not containerized (decision Q8). Replaced by an independent Python reference of Equation (2) with numerical $A$ (Section 3.3) |

Result: no comparator pairing is possible for the new curve. `equivalence.csv` stays empty and
schema-valid, as in RM22. Evidence is exact-law witnesses, an independent numerical sandwich, and
the coverage study.

---

## 2. Design

### 2.1 Which mechanisms qualify, and how the fit "declares" one

No new API argument. The declaration is the learner itself: `treatment_learner=LogisticRegression(C=numpy.inf)`.
The rule reads the **fitted per-fold models**, not the estimator template, so a saved result keeps
working (`result.estimator` may be absent).

Accepted per fold model `m` (all must hold):

| check | accept | refusal clause key |
| --- | --- | --- |
| `type(m) is LogisticRegression` (exact type; subclasses refused) | yes | `other_learner` / `super_learner` / `pipeline` / `screened` |
| unpenalized: `m.C == inf` or `getattr(m, "penalty", None) in (None, "none")` | yes | `penalized` |
| `m.solver != "liblinear"` | yes | `liblinear` |
| `m.class_weight is None` | yes | `class_weight` |
| K > 2: not one-vs-rest (`getattr(m, "multi_class", "auto")` not `"ovr"`; sklearn < 1.8 only) | yes | `one_vs_rest` |
| converged: `max(m.n_iter_) < m.max_iter` | yes | `not_converged` |
| `fit_intercept` | either value; design is `[1, X]` or `X` | none |
| `rank(H_k) == rank(design of train_k)` (eigenvalue cutoff `1e-10 * max`) | yes | `singular` (separation) |
| recomputed `softmax(X theta_k)` equals stored out-of-fold propensity (max abs diff `<= 1e-8`) | yes | `mismatch` (defensive, `# pragma: no cover` not allowed if tested; add a test that corrupts the capture) |

Collinear designs (e.g. a redundant column) pass: the curve uses the eigen-pseudo-inverse of
$H_k$ on its range, which is exact because $D_k$ and $s_k$ lie in the same row space. Separation
makes $H_k$ lose rank relative to the design and is refused.

Mechanisms: binary logistic and multinomial logistic (softmax), K >= 3, reference arm = lowest
fitted class. No other parametric family in X26 (probit, ridge, GAM: Q1/Q2).

### 2.2 Capture of the fitted mechanism (code)

- `src/cleverly/estimators/_nuisance.py`: `cross_fit_companion` gains an optional
  `capture: Callable[[Learner], Any] | None = None`. When set, each fold's fitted model is passed to
  it, and the results come back in fold order as a 4th element (or on a new keyword-only return
  via a small dataclass; keep the 3-tuple callers unchanged by adding a sibling
  `cross_fit_companion_captured`, implementer's choice, bit-identical default path).
- New frozen dataclass `MechanismFit` (new private module
  `src/cleverly/estimators/_mechanism_fit.py`): `kind` (`"logistic"` or `"other"`),
  `learner_name` (type name, or `"Pipeline[CorrelationScreener, ...]"`), and for `"logistic"`:
  `classes`, `coef`, `intercept`, `fit_intercept`, `C`, `penalty`, `solver`, `class_weight`,
  `multi_class`, `n_iter`, `max_iter`. A pure function `describe_mechanism(model) -> MechanismFit`.
- `NuisanceEstimates` gets `treatment_fits: tuple[MechanismFit, ...] | None` (one per fold, fold
  order; `None` on continuous treatments and `fit_treatment=False`). Treatment role only; the
  missingness/intermediate fits are untouched. Pickles change shape (no compat work, per CLAUDE.md).
- The captured arrays are K x p floats per fold: negligible memory.

### 2.3 Mechanism-score module (code)

New private module `src/cleverly/sensitivity/_mechanism_stack.py`:

- `mechanism_limit_refusal(result) -> str | None`: the learner rule of 2.1 over
  `result.repeats[0].nuisance.treatment_fits`; returns the clause (Section 2.6) or `None`.
- `LogisticStack` (per fold): design `X` (from `result.data.covariates`, intercept per
  `fit_intercept`), `theta` (reference form), `probabilities(rows)`, `score(rows)` (n_rows x d(K-1)),
  `hessian(train)` ($H_k$), `jacobian_g(rows)` ($\partial g_j/\partial\theta = g_j(\delta_{jm}-g_m)x$,
  shape n x K x d(K-1)).
- `representer_g_derivative(parameter, g_bounded, treatment, shares, reference, moved_mask)`: closed
  forms of $\partial\alpha/\partial g_j$ (n x K) for the three builders, zero on moved cells:

  | group | representer (shipped builder) | nonzero $\partial\alpha/\partial g$ |
  | --- | --- | --- |
  | mean, arm a | $1\{A=a\}/g_a$ | $\partial_{g_a}=-1\{A=a\}/g_a^2$ |
  | mean contrast a vs b | difference of the two columns | difference of the two |
  | att, contrast a, reference r | $(1\{A=a\}-1\{A=r\}g_a/g_r)/p_a$ | $\partial_{g_a}=-1\{A=r\}/(g_rp_a)$; $\partial_{g_r}=1\{A=r\}g_a/(g_r^2p_a)$ |
  | atc, contrast a, reference r | $(1\{A=a\}g_r/g_a-1\{A=r\})/p_r$ | $\partial_{g_r}=1\{A=a\}/(g_ap_r)$; $\partial_{g_a}=-1\{A=a\}g_r/(g_a^2p_r)$ |

  Binary simplex: the builders read $g_0=1-g_1$ (truncated through $g_1$), so the chain uses
  $\partial g_0/\partial\theta=-\partial g_1/\partial\theta$. Missingness/intermediate factors are
  1 here (those fits are refused fit-wide).
- `plugin_mechanism_term(result, repeat, parameter, representer) -> FloatArray`: $\psi^\gamma$ of 1.2,
  per fold, with the eigen-pseudo-inverse solve.

### 2.4 Wiring into `omitted_variable.py`

- `_elements_for`, `method == "plugin"`: compute `reason = mechanism_limit_refusal(result)`. If
  `None`: `psi_nu2 = (nu2_element - nu2) * weights + plugin_mechanism_term(...) + share term (ATT/ATC)`,
  then the existing `psi_max_bias` formula. Else `psi_nu2 = psi_max_bias = None`.
- `SensitivityElements` gains `limit_refusal: str | None` (the full reason, or `None`;
  zero-bias keeps its own text). `SensitivityBounds` gains a stored `limit_refusal: str | None`
  replacing `_ESTIMATOR_LIMIT_REFUSALS`; `_limits_derived` = `limit_refusal is None and max_bias > 0`.
  `limit_refusal_reason(nu2_estimator)` is deleted; its two callers read the stored reason.
- Output shapes (decision Q6): `to_dict()` and `robustness_value()` carry `"nu2_estimator"` whenever
  the estimator is not `doubly_robust` (so a plug-in limit always names its estimator), and carry
  `"limit_refusal"` exactly when the limits are refused (estimator or zero bias). `_robustness_item`
  in `assessment.py` reads `limit_refusal` first, then the `rva` key under `spread_name`; the
  `nu2_estimator` branch that called `limit_refusal_reason` goes. `summary()` prints
  `nu2 estimator: plugin (stacked logistic mechanism)` on a derived plug-in bound.
- Docstrings: module docstring (lines 45-52), `SensitivityElements.psi_nu2/psi_max_bias`,
  `sensitivity_elements` (`nu2_estimator`), `omitted_variable_bounds` Returns, `robustness_value`,
  `SensitivityBounds` (`ci_lower`, `nu2_estimator`, new `limit_refusal`). Numpydoc rules apply.

### 2.5 Weights, clusters, strata, cross-fitting, repeats, status

| feature | treatment in the stack | evidence |
| --- | --- | --- |
| fixed weights (mean one) | $w$ in $s_k$, $H_k$, $D_k$ and the $\alpha^2$ term; sklearn received `weights[rows]` as `sample_weight`, and scale does not move the unpenalized root | exact weighted witness (W1w); infinitesimal-jackknife witness with weights (W5) |
| estimated weights | estimate status is non-inferential; `refuse_inference` refuses the four limits first, `plugin_interval_*` diagnostics open | unit test |
| clusters (`id=`) | row curve unchanged; `influence_variance` sums by cluster (cluster as unit) | exact clustered SE witness (W1c); not in the coverage study (same stance as RM22) |
| grouped / stratified folds | any `Folds`; train/test from `repeat.folds` | W5 on grouped folds |
| baseline strata (`strata=`) | marginal estimands unchanged; stratum parameters stay refused by `stratum_refusal` | existing refusal tests |
| cross-fitting | fixed-$K$ stack of 1.2 | W5, W6, study scenario `binary_crossfit` |
| `repeats > 1` | refused fit-wide (unchanged) | existing |
| missing outcome / missing treatment / intermediate / non-arm axes / DRTMLE / C-TMLE | refused fit-wide before the plug-in path (unchanged) | existing |
| `cv_evaluation` fold-evaluated fits | inherit the shipped bound-SE formula unchanged | none new |

### 2.6 Refusals (exact text)

`_PLUGIN_LIMITS_REFUSAL` becomes the stem, and the clause is appended:
`f"{stem}. This fit does not qualify: {clause}"`, read through
`f"nu2_estimator='plugin': {that}."` exactly as today.

Stem:

> the plug-in nu^2 has a standard error only through the score of the fit's own treatment
> mechanism, so its limits need that mechanism to be an unpenalized scikit-learn
> LogisticRegression, binary or multinomial. E_n[alpha_hat^2] squares the fitted Riesz
> representer, so it moves at first order with the fitted mechanism. For that model the stacked
> estimating equation of the mechanism score and the second moment gives the curve (Saul and
> Hudgens 2020). No source this package cites gives the curve for any other mechanism learner. The
> bias-adjusted bounds, rv, max_bias, benchmark() and contour() remain available.
> docs/roadmap.md F26 tracks this stop

Clauses:

| key | clause |
| --- | --- |
| `super_learner` | `the treatment learner is a SuperLearner. A library that contains LogisticRegression does not qualify, because the bound reads the ensemble's fitted mechanism and not one member's` |
| `screened` | `screen_treatment=True selects the covariates of the treatment model inside each fold, so the mechanism is not one fixed parametric model` |
| `pipeline` | `the treatment learner is a Pipeline. Pass the bare LogisticRegression` |
| `other_learner` | `the treatment learner is {name}, not LogisticRegression` |
| `penalized` | `the LogisticRegression is penalized (C={C!r}). Pass C=numpy.inf for the unpenalized model` |
| `liblinear` | `the LogisticRegression uses solver='liblinear', which penalizes the intercept. Use another solver` |
| `class_weight` | `the LogisticRegression sets class_weight={cw!r}, which changes its score. Declare observation weights with weights= instead` |
| `one_vs_rest` | `the LogisticRegression fits one-vs-rest, which is not the multinomial model` |
| `not_converged` | `the LogisticRegression of fold {k} stopped at max_iter={m} before its score reached zero. Raise max_iter` |
| `singular` | `the Jacobian of the mechanism score in fold {k} is singular: the fitted probabilities reach 0 or 1, so the coefficients are not identified` |
| `mismatch` | `the stored treatment mechanism does not equal the LogisticRegression's own predictions` |

`tests/unit/test_documentation_links.py` then expects `cited == ["F26"]` (X26 leaves the roadmap).
Order: the first failing fold, first failing check in table 2.1 order.

---

## 3. Evidence

### 3.1 Exact-law witnesses (new `tests/unit/test_omitted_variable_plugin_limits.py`)

New pure-numpy helper `tests/discrete_law_logistic.py` (imports no package code): the logistic
projection functional $\gamma(P)$ on a finite law (binary and multinomial, reference form, Newton
in complex arithmetic so complex-step Gateaux derivatives work), and the plug-in functional
$P\mapsto E_P[\alpha(g_{\gamma(P)})^2]$ with shares and optional truncation. Add it to the module list
of any study that imports it (none planned).

| id | law and fit | check | tolerance |
| --- | --- | --- | --- |
| W1 | `tests/discrete_law.py` two-arm law, outcome oracle, `LogisticRegression(C=inf)` linear in numeric `W` (misspecified on purpose: the identity holds for the projection functional) | package `psi_nu2` == complex-step Gateaux derivative of the plug-in functional, row by row, for `ey1, ey0, ate, att, atc` | `ATOL` measured, expected <= 1e-8 (solver tol); floors >= 1e4 x ATOL |
| W1w | same, weighted (`treatment_and_outcome` tilt) | same against the tilted functional | same |
| W1c | same, 50 clusters | lower-bound clustered SE == SE from the exact curve | 1e-10 rel |
| W2 | two-arm law, saturated logistic (W as categorical) | plug-in `psi_nu2` == DR `psi_nu2` == Gateaux of `law.riesz_second_moment` (nonparametric identity at a saturated model) | same |
| W3 | `tests/discrete_law_multi.py` three-arm law, multinomial linear in `W` and saturated | W1 and W2 for `ey[*]`, `ate[*]`, `att[*]`, `atc[*]` (reference `low`, code 1) | same |
| W4 | two-arm law with `g_bounds=(0.3, 0.7)` (cell G=0.25 clipped) | package curve == Gateaux of the truncated functional | same |
| W5 | simulated n=200, 4 grouped folds, weights | infinitesimal jackknife: $n\,d\hat\nu^2/d\epsilon_i$ (central differences of sklearn refits with $w_i(1+\epsilon)$, recomputed independently in the test) == package $\psi_{\nu^2,i}$ for 10 rows, binary and multinomial | rtol 1e-5 |
| W6 (acceptance: finite-difference Jacobian) | any fold of W5 | analytic $H_k$ vs central-difference derivative of the summed training score at $\theta_k$; analytic $D_k$ vs central difference of the fold's $\nu^2$ contribution; analytic $\partial g/\partial\theta$ vs finite differences of `predict_proba` | rtol 1e-6 |
| W7 (nonzero witness) | W1 law | max over rows of $|\psi^\gamma_i|$ above a measured floor for every estimand, including `ate` (whose variance the term does not move at a correct model, see 3.4) | floor measured |

Comparator for W1-W4 never reads package curves; the fits are in-sample with tight solver
tolerances (`tol` and `max_iter` chosen so the mean score < 1e-10; record the measured value).

### 3.2 Mutation controls (committed, `TestTheWitnessHasTeeth`, monkeypatch, one process)

| id | mutation | must fail |
| --- | --- | --- |
| M0 | none | passes |
| M1 | drop the mechanism block ($\psi^\gamma=0$) | W1, W2, W3, W5, W7. Reference: F26 measured 21.3 (ATE) and 45.9 (ATC) on the oracle law |
| M2 | unweighted $H_k$ | W1w, W5 |
| M3 | fold score on test rows instead of train rows | W5 |
| M4 | derivative not zeroed on truncated cells | W4 |
| M5 | symmetric multinomial with plain inverse, or wrong reference arm | W3 (raise or deviate) |
| M6 | share term dropped for the plug-in ATT/ATC | W1 att/atc, W2 |
| M7 | $n$ in place of $n^{\mathrm{train}}_k$ scaling | W5 |

Floors: measure each minimum deviation during implementation, round down, and pin with names
(RM22 pattern in `test_omitted_variable_standard_error.py`). Per the brief, back up the worktree
(hash-verified) before any manual mutation proof, and never run two mutation processes at once.

### 3.3 Independent numerical sandwich (parity substitute for geex)

`tests/unit/test_omitted_variable_plugin_limits.py::TestTheNumericalSandwich`: on one simulated
in-sample binary fit and one multinomial fit, build the full stacked $\psi(O_i;\theta,\nu^2,p)$ in
numpy, compute $\bar A_m$ by central differences and $\bar B_m$ as in Saul and Hudgens Equation
(2), and compare the $\nu^2$ variance with `influence_variance(psi_nu2)` after the known
`n/(n-1)` factor and centering. Tolerance 1e-6 rel. The study module reuses the same independent
rebuild per replicate (RM22 `REBUILD_TOLERANCE` pattern, 1e-8) so each control curve is the
package curve minus a term computed outside the package.

### 3.4 Why controls sit on ATT/ATC only (probe finding)

For a mean or an unconditional contrast at a correctly specified mechanism,
$D=-2E[\alpha^2 s]$ exactly (derivation: $\partial_g E[\alpha_g^2]=-2(1/g^2-1/(1-g)^2)\dot g$ and
$E[\alpha^2 s\mid W]=(1/g^2-1/(1-g)^2)\dot g$ per arm). So $\psi^\gamma=-2\Pi(\alpha^2\mid s)$ and
$\mathrm{Var}(\alpha^2-\nu^2+\psi^\gamma)=\mathrm{Var}(\alpha^2)$: dropping the term moves every row and
no iid variance. The probe confirms ratios 0.9997 (binary ATE) and 0.999-1.001 (multinomial `ey`,
`ate`). The term is not decorative: it moves the cluster sums and every row (W1c, W7) and every
misspecified law. ATT/ATC carry $p$ and the odds ratio, and there the term matters:

Probe (population SD ratio, curve without the mechanism term / stacked curve; bound ends at the
lower end; upper end within 0.001):

| law | parameter | $\nu^2$ cell | bound, strength (0.5, 0.3) | bound, (0.5, 0.5) | bound, (0.9, 0.9) |
| --- | --- | ---: | ---: | ---: | ---: |
| `make_linear_ate` | att | 2.593 | 1.089 | 1.172 | 1.499 |
| `make_linear_ate` | atc | 2.595 | 1.089 | 1.171 | 1.498 |
| study multinomial law | att[2 vs 0] | 2.238 | 1.128 | 1.234 | 1.584 |
| study multinomial law | atc[1 vs 0] | 2.316 | 1.130 | 1.239 | 1.601 |

The plug-in is the more efficient estimator at the correct model: binary ATT $\nu^2$ SD 3.586
(stacked plug-in) vs 3.713 (DR). Strength (0.5, 0.3) of RM22 leaves the bound control at 1.089,
too close to the 1.07 band edge; the study therefore declares (0.5, 0.5).

### 3.5 Registered study `omitted-variable-bound-plugin-se`

| item | declaration |
| --- | --- |
| modules | `tests/studies/omitted_variable_bound_plugin.py`, `tests/studies/omitted_variable_bound_plugin_properties.py`; artifacts `tests/canonical/omitted_variable_bound_plugin/`; page `docs/technical-reference/method-evidence/omitted-variable-bound-plugin-standard-error.md`; registry entry in `tests/studies/evidence/registry.py` + `descriptions.py`; `reference=None`, empty schema-valid `equivalence.csv` |
| scenarios | `binary`: `make_linear_ate(n=1000)`, in-sample TMLE, `LinearRegression` outcome, `LogisticRegression(C=numpy.inf, max_iter=2000)` treatment, estimands `ate, att, atc`. `binary_crossfit`: same, `cross_fit=True, n_folds=5`. `multinomial`: law written in the study module, $W\sim N(0,I_3)$, logits $(0,\;0.3W_1-0.2W_2,\;-0.2W_1+0.3W_2)$, $Y=0.6\,\mathrm{step}[A]+W_1-0.5W_2+0.2W_3+N(0,1)$, step $(0,1,2.4)$, arms coded 0,1,2, in-sample, estimands `ate[2 vs 0]`, `att[2 vs 0]`, `atc[1 vs 0]` (reference 0). Outcome GLM correctly specified (K-1 indicator design) |
| `nu2_estimator` | `"plugin"`; strength `cf_y=0.5, cf_d=0.5, rho=1` (multiplier $1/\sqrt2$) |
| primary rows | per scenario and parameter: `nu2` (estimate $\hat\nu^2$, SE from `influence_variance(psi_nu2)`), `lower`, `upper` (RM22 read-back: `(lower - ci_lower)/z_0.95`). 3 x 3 x 3 = 27 rows |
| truths | binary closed form (RM22): $\nu^2_{att}=\nu^2_{atc}=4e^{0.07}$, $\nu^2_{ate}=2+2e^{0.07}$, $\sigma^2=1$, effect 1.5. Multinomial: $\nu^2$ for `ate[a vs b]` $=E[1/g_a+1/g_b]$; `att[a vs r]` $=(p_a+E[g_a^2/g_r])/p_a^2$; `atc[a vs r]` $=(p_r+E[g_r^2/g_a])/p_r^2$; $p_a=E[g_a]$. Logits depend on $(W_1,W_2)$ only, so each is a 2-D Gauss-Hermite integral (80 x 80); the design test checks 60 vs 80 nodes agree to 1e-10 and a 1e7-draw Monte Carlo within 4 MC SE. Effects 1.44, 1.44, 0.6; $\sigma^2=1$ |
| replicates / MC error | 10,000 primary + 10,000 property per scenario. Coverage MC SE 0.0022; SE-ratio 99% resolution about 0.02 (RM22 measured 0.0216 on the binary bound) |
| property family | `interval_calibration`: 27 positives `<scenario>_<param>_<quantity>__correctly_specified` (SE ratio in [0.93, 1.07], coverage in [0.92, 0.98], shared `Margins()`); 18 `__inflated_se_control` cells: att/atc x {nu2, lower, upper} x 3 scenarios, reading the curve without $\psi^\gamma$ (independent rebuild, 3.3). No control on ate (3.4) |
| power sizing (pre-run design test) | `tests/unit/test_omitted_variable_plugin_design.py` recomputes the population ratios of 3.4 at the declared laws (2e6-draw numpy, seeded) for the declared cells and the resolution from the SE-ratio bootstrap rule at R = 10,000, and asserts each control's predicted power that its 99% CI lies above 1.07 is >= 0.9. Predicted: bound cells 1.17-1.24 (>= 5 SD clear), $\nu^2$ cells 2.2-2.6. Commit this test before the declaration commit |
| failure rule | shared verdicts; positives fail outside the band; a control fails when its CI does not rise above 1.07 |
| policy | `publication_policy="reporting"`, declared before the run. A red positive cell gets owner `X26-plugin-finite-sample` in Red-cell owners, read by a declared diagnostic: rerun that cell at n = 4000, 5,000 replicates; reading `finite-sample, contracting` if the deviation shrinks, else the cell names a defect, which is fixed and the study regenerated in this PR. A red control gets the same owner with reading `control underpowered` and its measured ratio. Never move a margin, budget, law or strength after a verdict |
| budget | smoke first (20 reps per scenario); expected about 0.15 s (binary), 0.4 s (crossfit), 0.25 s (multinomial) per fit, about 4.5 CPU-h total, 20-40 min wall on all cores. Cap 8 wall-hours: if the smoke projects above, stop and report; do not cut replicates |
| run guard | declared runs need HEAD == pushed upstream `agent/beta-x26`; push the branch (standing permission) |

---

## 4. Ordered checklist

1. `git merge origin/main` after X34 and every earlier row land; rerun the grep for
   `X26|x26-plug|F26|_PLUGIN_LIMITS_REFUSAL|limit_refusal_reason`; use the worktree `.venv`.
2. Baseline: fast suite green; record the RM22 study module hashes (no change expected).
3. Capture (2.2) with tests: default path bit-identical (`cross_fit_companion` callers unchanged),
   capture present for `LogisticRegression`, `"other"` for SuperLearner/Pipeline.
4. `tests/discrete_law_logistic.py` + witnesses W1-W7 written first (they fail on main).
5. `_mechanism_stack.py` (2.3), wiring (2.4), refusals (2.6). Make W1-W7 pass; measure ATOL.
6. Mutations M0-M7; measure and pin floors (hash-verified backup first).
7. Refusal tests: each clause, full-string match; SuperLearner whose library holds
   `LogisticRegression(C=inf)`; default learner; `screen_treatment=True`; `C=1.0`; liblinear;
   `class_weight="balanced"`; `max_iter=1`; a separated fold; corrupted capture (`mismatch`).
   Update `test_omitted_variable_refusals.py` (plug-in tests on oracle fits now expect the
   `other_learner` clause), `test_documentation_links.py` (`["F26"]`),
   `test_sensitivity_multi_arm.py`, `tutorial_semantics/*`, assessment robustness-row tests,
   `to_dict`/`robustness_value` key tests (Q6).
8. Numerical sandwich test (3.3).
9. Study modules, design test (3.5 power sizing) committed; declaration commit with the policy and
   the `X26-plugin-finite-sample` route written into the study page draft.
10. Docs (prose rules, one change per touched paragraph):
    - `docs/technical-reference/validation-methods.md` "Standard error of the omitted-variable
      bound": add the plug-in row to the curve table; replace the "under the plug-in" table with a
      two-column table (declared logistic / any other learner); a learner-rule table (2.1); the
      3.4 identity; witnesses and study links; source table gains Saul and Hudgens (2020) with
      locators. Also the paragraph at "`nu2_estimator=` accepts ..." (plug-in limits sentence).
    - `docs/technical-reference/inference.md` lines 137-140: narrow to "unless the treatment
      learner is an unpenalized LogisticRegression".
    - `docs/technical-reference/scope-and-refusals.md` line 85: narrow the row.
    - `docs/technical-reference/natural-extension-verdicts.md` row (h): verdict `shipped`, link to
      the validation-methods anchor; conditions row 55: state the chosen clip rule.
    - New method-evidence page, `method-evidence/index.md`, `validation-grid.md` row,
      `red-cells.md` (regenerated by `python -m tests.studies.evidence.red_cells`),
      `docs/technical-reference/evidence.md` and `technical-reference/index.md` where they list the
      omitted-variable instruments.
    - `docs/user-guide/results-assessment.md` sensitivity section: one working example of
      plug-in limits with `treatment_learner=LogisticRegression(C=np.inf)` (no refusal showcase).
11. Roadmap: delete the 1.18 row and the X26 section; F26 section: replace the "moved to X26"
    paragraph with "shipped for an unpenalized LogisticRegression; see validation-methods anchor";
    keep "every other learner, a Super Learner that contains that model included"; Future
    investigations row: narrow "current boundary" to name the shipped learner rule without the X26
    link. Add the red-cell owner row only if a red cell exists after the run.
12. Gates: ruff format/check over the tree, mypy, fast suite, `python -m tests.prose`, review
    findings, `--update`, judge `tests/prose-report.md`, `nox -s docs`.
13. Push `agent/beta-x26`; run the study once, last
    (`python -m tests.canonical.omitted_variable_bound_plugin.regenerate`), LF artifacts verified;
    fill the page numbers; ledger; rerun fast suite + docs.
14. PR body in the plans dir (not the repo).

---

## 5. Risks and open questions (proposed decisions)

| # | question | proposed decision |
| --- | --- | --- |
| Q1 | accept a fixed-C ridge `LogisticRegression` (the sklearn default C=1.0)? | refuse in X26 with the `penalized` clause. The verdict names unpenalized; the symmetric multinomial ridge leaves an unpenalized intercept null direction and a penalty scaled by the passed weights. A later row can add it with its own witness |
| Q2 | accept `Pipeline(StandardScaler, LogisticRegression(C=inf))`? | refuse with the `pipeline` clause, which tells the user the bare model gives the same probabilities |
| Q3 | `fit_intercept=False` | accept (design without the constant) |
| Q4 | cross-fitting in scope? | yes: the default fit is cross-fitted, the fold stack is fixed-dimension, and the curve is first-order equal to the in-sample one. Study scenario `binary_crossfit` |
| Q5 | clip rule | derivative zero on truncated cells (witness W4, mutation M4); no refusal on an active clip |
| Q6 | output keys | `nu2_estimator` whenever not doubly robust; `limit_refusal` exactly when refused. Delete `limit_refusal_reason` |
| Q7 | collinear vs separated designs | eigen-pseudo-inverse on the range for collinearity; refuse when `rank(H_k) < rank(design)` (separation) |
| Q8 | build a `geex` container for a paired comparator? | no: no pinned comparator implements plug-in limits and a container is heavy. Independent numerical sandwich (3.3) instead. Fallback if the plan review insists: a pinned R `geex` runner on 200 seeds, deterministic SE parity at 1e-6 |
| Q9 | sklearn version spread (>=1.3; `penalty` deprecated in 1.8, `multi_class` removed) | read attributes with `getattr` defaults; unpenalized iff `C == inf` or `penalty in (None, "none")`; study and tests use `C=numpy.inf` (already used by `tests/studies/canonical_drtmle.py`) |
| Q10 | ATE/ey controls are blind (3.4) | no iid coverage control for them; the row witnesses W1/W7 and the clustered W1c carry the term. Document the identity on the validation-methods page |
| Q11 | multinomial heavy tails (the `make_multi_arm` law has $E[1/g^3]\approx e^{14}$, probe SD of the ey $\nu^2$ curve 709) | the study defines a milder law (3.5); probe SD 7.3. Do not reuse `make_multi_arm` |
| Q12 | correct specification is not checkable | state it as the inherited condition beside the DR path's consistency condition; no diagnostic in X26 |
| R1 | solver tolerance limits the exact-law ATOL | use tight `tol`, measure, keep mutation floors >= 1e4 x ATOL; pin with rtol=1e-12 only where CI-portable (brief's Linux ULP trap) |
| R2 | RM22 study accidentally moved | assert in step 2/13 that its module hashes and DR curves are unchanged; `_conditioning_share_influence` signature frozen |

## Orchestrator decisions (2026-10-07)
- Ridge with a fixed declared C (not CV-selected) is still an M-estimator with a stacked score (the penalty enters the score and the Jacobian). Admit it unless the reviewer shows the plug-in Riesz representer target changes in a way that breaks the bound's interpretation. Penalties selected by CV stay refused.
- Pipeline: admit a Pipeline whose steps are deterministic transforms or fixed-parameter estimators with their own estimating equations (e.g. StandardScaler + LogisticRegression) only if cheap to stack. Otherwise keep it refused with an exact message. The reviewer decides.
- nu2_estimator / limit_refusal keys: accepted. No geex container (independent numerical sandwich): accepted.
