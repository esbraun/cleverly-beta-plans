# X26 plan review (plug-in omitted-variable limits with a declared parametric mechanism)

Reviewer: plan reviewer, 2026-10-07. Inputs: `X26-plan.md` with its "Orchestrator decisions",
`_x26_probe.py` / `_x26_probe2.py`, `_x26_saul2020.txt`, worktree
`cleverly-tmle-beta-x26` at `d7727727` (read only). The worktree venv has scikit-learn 1.9.1
and numpy 2.5.3.

Verdict: **approve with required changes.** The stack is the right standard step. The
estimating equation, the reference-form Jacobian, the fold stack, the share term and the
representer derivatives are correct. I re-derived them, re-ran the probe (numbers reproduce to
4 digits), and ran an independent ridge and multinomial jackknife probe
(`_x26_review_probe.py`, below). Three items need a change before implementation: the clip-rule
statement (F1), the convergence gate (F2), and the jackknife witness spec (F3). The two
orchestrator questions are decided in D1 (ridge: admit) and D2 (Pipeline: admit StandardScaler
only, plus optional PolynomialFeatures).

Review probe `_x26_review_probe.py` (2 s): multinomial K=3, n=300, weights normalized to mean
one, in-sample plug-in `ate[2 vs 0]`, sklearn `newton-cg` with `tol=1e-14`. The reference-form
penalized score is zero at sklearn's coefficients, with a largest Newton step of 1e-14 SE or less
at C = inf, 1.0 and 0.05. The stacked curve equals the infinitesimal jackknife built from sklearn
refits with renormalized weights:

| C | rel. error, curve vs jackknife (5 rows) | same curve without the penalty allocation term |
| --- | --- | --- |
| inf | 1e-10 to 9e-10 | identical (term is zero) |
| 1.0 | 3e-10 to 1.6e-8 | off by 1 to 9 % (e.g. 1.301 vs 1.189) |
| 0.05 | 2e-11 to 1e-9 | off by 2 to 5 % |

The same probe ran `lbfgs` at the sklearn default `tol=1e-4`, with C = 1. Its largest Newton step
was 2.4e-4 SE at n = 1,000 and 1.7e-2 SE at n = 10,000.

---

## Findings

### F1. Clip rule: the stated target is wrong for DR, and the condition is missing (MAJOR)

Evidence. Plan 1.2 "clip rule" says the target "is nu^2 of the truncated representer, which is
the shipped DR convention". That is false. Under an active clip, write `alpha_b` for the
representer of the bounded mechanism. The DR estimator `E[2 m(alpha_b) - alpha_b^2]` then
estimates `nu_0^2 - E[(alpha_b - alpha_0)^2]`, by the Riesz identity, which `_m_alpha`'s own
docstring states. The plug-in estimates `E[alpha_b^2]`. The two targets differ on every
clipped cell, and neither equals `nu_0^2`. A floor raises `g_b` above `g_0`, so both estimators
fall below `nu_0^2`. The bound is then too narrow.

What is true:

| bounds | curve with zero derivative on moved cells | what the limits cover |
| --- | --- | --- |
| fixed (user `g_bounds=`), and no mass of `g_{gamma*}(W)` at the bound | exact curve of the functional `gamma -> E[alpha_b(g_gamma)^2]`, even when the clip is active. The derivative exists almost everywhere, and dominated convergence applies. W4 checks this | `E[alpha_b^2]`. This is `nu_0^2` only if no cell is clipped in the limit |
| `"auto"`, mean family: `5/(sqrt(n_eff) log n_eff)`, so the bound depends on n | the target drifts with n | `nu_0^2` only if the clipped mass is asymptotically inactive, at `o(n^-1/2)` in `nu^2`. The TMLE estimate needs the same condition |
| `"auto"`, ATT/ATC: fixed at 0.025 | as the fixed row | as the fixed row |

Required change. Rewrite the "clip rule" row and the inherited-conditions row. The curve is the
curve of the truncated plug-in functional. The limits cover `nu_0^2` only when truncation is
asymptotically inactive, meaning positivity with a margin above the bound. Delete "which is the
shipped DR convention". Carry the same wording to the validation-methods page and to verdict
conditions row (h) (`natural-extension-verdicts.md` line 55). Keep "no refusal on an active clip"
(Q5), since the DR path does not refuse either. The page must state the condition beside the
positivity diagnostics, which already report the truncated share. In the study design test,
assert that the declared laws clip nothing: P(any `g_a(W)` < 0.025) below 1e-6 for each law,
since the closed-form truths ignore truncation (F9).

### F2. The convergence gate `max(n_iter_) < max_iter` is not a convergence test (MAJOR)

Evidence. In sklearn 1.9, `_check_optimize_result` returns `min(result.nit, max_iter)`. It only
*warns* when `result.status != 0`. An L-BFGS line-search abnormal termination therefore reports
`n_iter_ < max_iter` with a nonzero gradient. `sag`/`saga` stop on a coefficient-change
tolerance. The plan's rule also says nothing about the root at the default `tol=1e-4`: in the
review probe, the root error grows like `sqrt(n)` (2.4e-4 SE at n = 1e3, 1.7e-2 SE at n = 1e4).
The penalty formula also changed across the supported versions (sklearn >= 1.3; 1.8 deprecated
`penalty` in favour of `l1_ratio`, with `C=inf` meaning none). Reading attributes alone cannot
prove the score the stack assumes.

Required change. Replace the `not_converged` check with a direct root check of the score the
stack uses, penalty included, at the captured coefficients, per fold:
`delta_k = (H_k + P/C)^+ (sum_train w s - P theta_k / C)`. Refuse when
`max_j |delta_kj| / sqrt((H_k + P/C)^+_jj) > ROOT_TOLERANCE`. Use a named constant; 0.05 is the
proposal. Measure it on the study scenarios and on the docs idiom `LogisticRegression(max_iter=1000)`.
The one check covers non-convergence, abnormal termination, `sag`/`saga` looseness, a
sklearn-version penalty mismatch, and binary fits that sklearn < 1.5 ran as a symmetric
multinomial. Keep `n_iter_ == max_iter` only to pick the remedy text. New clause key
`score_not_zero` (text in F12).

### F3. W5 (infinitesimal jackknife) is not reachable as specified (MAJOR)

Evidence. At n = 200 a relative weight change of `eps` moves `theta` by about `eps/n`. With L-BFGS
(`ftol = 64 eps_machine`, the default `gtol`), refit precision is about 1e-7 in `theta`, so
rtol 1e-5 fails. The review probe gets 1e-8 to 1e-10 only with `newton-cg`, `tol=1e-14` and
`eps = 1e-4`. Three package conventions also enter the derivative, and the plan does not fix them:

- `CausalData` normalizes weights to mean one (`causal_data.py` line 150), so a perturbation
  rescales every weight.
- `g_bounds="auto"` depends on the effective n, which depends on the weights.
- With a finite C, the renormalization adds a per-row term `-(w_i/n) P theta_k / C` to every
  fold's score derivative, for every row and not only training rows. Without it the curve misses
  the jackknife by 1 to 9 % at n = 300 (table above). It is O(1/n), but W5 sees it.

Required change. W5 must:

1. Fit with `solver="newton-cg"` (or `"newton-cholesky"`) and `tol=1e-14`, or polish each sklearn
   refit with test-owned numpy Newton steps on the training score. Record the measured precision.
2. Perturb `w_i (1 + eps)`, renormalize to mean one, and use `eps` near 1e-4.
3. Pass fixed `g_bounds`. Use one W5 law with no clipped cell and one with a clipped cell, so W5
   also covers the clip rule under cross-fitting.
4. Pass fixed folds.

With D1, the curve defines the row estimating function as
`w_i s_k(O_i) 1{i in train_k} - (w_i/n) P theta_k / C`. With the mean-one convention this is the
exact derivative, and it is centered. State this in 1.2.

### F4. The ATE/ey "variance unchanged" finding: correct, but it is not an orthogonality (MODERATE)

Evidence. I re-derived it. For every representer of the form `sum_a c_a 1{A=a}/g_a` (means and
unconditional contrasts), `d alpha^2/d theta = -2 alpha^2 d log g_A/d theta`. At a correctly
specified model, `E[d log g_A/d theta | W]` is the score. So `D = -2 E[alpha^2 s]` and
`psi^gamma = -2 Pi(alpha^2 | span s)`. The map `h -> h - 2 Pi(h)` is a reflection, so it keeps
the variance. This is projection geometry: for IPW (`1/g`, coefficient -1) the same algebra
gives `h - Pi(h)`, the known gain from an estimated propensity. It is not Neyman orthogonality,
because `D != 0`. The identity needs four conditions:

1. A correct mechanism model (information identity).
2. Constant weights. With fixed varying weights, `E[w^2 ...] != E[w ...]^2` breaks it.
3. iid rows. Cluster sums break it.
4. No active clip. Clipped cells drop out of `D` and stay in `E[alpha^2 s]`.

The probe ratios 0.9997 to 1.0014 agree. ATT/ATC carry `g_a/g_r` and do not have the form.

Required change. A row-wise witness suffices (W1, W1w, W1c, W5, W7). Add one exact-law test so
the page's claim has evidence besides a probe:

- (a) On the saturated W2/W3 laws (correct model), assert that the weighted variance of `psi_nu2`
  with and without `psi^gamma` agrees to 1e-10 for `ey`/`ate`.
- (b) On the misspecified W1 law and on the weighted W1w law, assert that the two variances
  differ by more than a measured floor.

Document the identity as this package's two-line derivation, with the four conditions. Do not
call it a known orthogonality. Q10 (no ATE coverage control) is then acceptable.

### F5. Multinomial fold missing an arm has no rule (MODERATE)

Evidence. `predict_probabilities` returns 0 for an arm absent from a fold's training rows
(`learners/_fitting.py`, "degenerate fold"). sklearn's `classes_` then has K-1 entries, and
`coef_` describes a (K-1)-arm model. The plan's reference form and its `d(K-1)` dimension assume
all K arms. The `mismatch` check may or may not catch it. Truncation of the zero column makes the
stored mechanism differ, but only by the floor.

Required change. Add a per-fold check: `m.classes_` equals the fit's arm codes. It runs after the
type checks, with clause `missing_arm` (F12). Add a refusal test with a fold that holds no unit of
one arm.

### F6. Separation detection by a relative eigenvalue cutoff misses complete separation (MODERATE)

Evidence. Under complete separation every `g(1-g)` goes to 0 together. All eigenvalues of `H_k`
shrink in proportion, so `rank(H_k)` at cutoff `1e-10 * max` does not drop. Under quasi-complete
separation the rank drop depends on how far L-BFGS walked.

Required change. Use two checks:

- (a) the F2 root check, which catches the divergent unpenalized fits that sklearn leaves
  unconverged;
- (b) a condition-number test on `H_k + P/C`, restricted to the range of the design, with a
  named threshold (`1e10` proposed), plus the rank comparison for exact rank loss.

Keep the eigen pseudo-inverse for exact collinearity. It is exact, because `D_k` and `s_k` lie in
the row space of the design. Add a witness: a duplicated column gives the same curve as the
deduplicated design, to 1e-10. With D1 a finite C makes `H + P/C` positive definite on the slopes,
so separation appears there only as a huge coefficient. Check (a) still applies.

### F7. Contract locators and the standard-step argument (MINOR)

Evidence. Saul and Hudgens Eq. (1) requires `psi` that "does not depend on i or m" (txt
line 70). Two parts of the stack do not have that form:

- The fold stack has fold-indexed estimating functions. The same paragraph points to Stefanski
  and Boos for "independent but not necessarily identically distributed" `O_i` (txt line 71).
  A fixed partition is that case.
- A finite-C penalty is a deterministic term of order `1/n` per row.

Clusters as units follow Section 3.4 (GEE, "the independent units are clusters", txt line 299).

Required change. In 1.2, cite:

- Section 2, the non-identically-distributed remark, for the fold stack;
- Section 3.4 for clusters as units;
- the ridge term as a vanishing `O(1/n)` perturbation of the estimating equation. It changes no
  first-order term, and Boos and Stefanski (2013), Section 7.2 (cited through Saul and Hudgens)
  gives the Taylor argument.

All three are standard steps under the eligibility rule. No new limit theorem is needed.

### F8. Mutation table gaps (MINOR)

Evidence. No committed mutation targets three blocks that can vanish or be wrong: the binary
complement chain (`d g0 = -d g1`), the penalty in the Jacobian (D1), and the pipeline transform
(D2). M1's "reference" numbers (21.3 / 45.9) were measured with the oracle learner, which has no
stack. They say nothing about M1 on a LogisticRegression fit. M7 ("n in place of n_train") is
undefined when `H_k` is a sum.

Required change. Add these mutations:

- M8: treat `g0` as independent of `theta` (binary). Must fail W1 for `ate`/`atc`/`ey0`.
- M9: drop `P/C` from the Jacobian. Must fail W5-ridge and W1r.
- M10: drop the `(w_i/n) P theta / C` allocation. Must fail W5-ridge at the measured floor.
- M11: build the pipeline design from raw `X`. Must fail P2.

Define M7 concretely, for example "`H_k` as a mean over training rows times n". Replace the M1
reference sentence with the floors measured on the LR fits.

### F9. Study design test: runtime, positivity, and positive-cell resolution (MINOR)

Evidence.

- The probe takes 45 s (2e6 draws, three laws), which is heavy for the fast tier.
- The closed-form truths assume no clipping (F1). The ATE bound is 0.0229 at n = 1,000 and the
  ATT/ATC bound is 0.025.
- The plan computes power only for the controls. The `nu2` positives of the multinomial law carry
  `alpha^4`-driven SE noise (probe SD of the curve 7.3 to 7.9), so the SE-ratio resolution of
  those cells is not the RM22 binary 0.0216.

Required change.

- (a) Use 2e5 draws with the MC error asserted, or quadrature, so the design test stays a few
  seconds. The control margin (predicted 1.17 or more, against 1.07) tolerates that.
- (b) Assert that no clip is active at each declared law (F1).
- (c) For every positive cell, compute the predicted 99 % half-width of the SE ratio from the
  curve's fourth moment at R = 10,000. Assert that each half-width is at most 0.035, so that a
  correct curve passes the [0.93, 1.07] band with high probability. Do this before the
  declaration commit (F1 lesson).

### F10. Red-cell route has no terminal state (MINOR)

Evidence. Section 3.5 policy has two outcomes: "contracting", and "else the cell names a defect,
fixed and regenerated". It does not say what happens if the n = 4,000 rerun does not contract and
no defect is found.

Required change. Declare the diagnostic now. On 20 replicates of the red cell, run the W5
jackknife and the numerical sandwich (3.3) against the package curve:

- a mismatch is a defect: fix it and regenerate in this PR (user policy);
- agreement gives the reading `finite-sample, not contracting at n=4000`. The cell keeps owner
  `X26-plugin-finite-sample` with a roadmap owner row.

Declare this before the run.

### F11. Smaller implementation points (MINOR)

- Q6 drops `nu2_estimator` from a DR zero-bias `to_dict()`/`robustness_value()`, which carries it
  today (`omitted_variable.py` lines 1174-1177, 1873-1879). The output change is accepted, but
  list the affected tests in step 7.
- With `n_jobs > 1`, `map_parallel` runs `run_fold` in workers. The capture must be a
  module-level function (`describe_mechanism`) whose output `run_fold` returns. A closure is
  wrong here.
- `NuisanceEstimates.retilted(...)` replaces the mechanism, so it must set
  `treatment_fits=None`. `at_level(...)` keeps the same `g`, so it keeps them. The `mismatch`
  check is the backstop. Test both.
- `benchmark()` calls `sensitivity_elements` on the short refit (`omitted_variable.py`
  line 1767). The stack must read the short result's own `data.covariates` and `treatment_fits`.
  State this, and add one plug-in benchmark test on a qualifying fit.
- Fit-level checks (type, penalty, solver, class_weight, multi_class) are equal across folds,
  because each fold model is a clone. Order: all fit-level checks first, then the fold-level
  numeric checks (`missing_arm`, `score_not_zero`, `singular`, `mismatch`) in fold order.
- Test the gating for old-sklearn attribute shapes with hand-built `MechanismFit` records:
  `penalty="none"`, `penalty=None`, `multi_class="ovr"`, `l1_ratio=None`. CI installs only the
  latest sklearn (`ci.yml`), and the floor is `>=1.3`.
- `reviews/notebook-review/refusal-inventory.md` mentions the plug-in refusal. It is a review
  record, not reader-facing documentation. Leave it.

### F12. Refusal texts (11 to 14 clauses after D1/D2) (MINOR, required for consistency)

The stem must not say "unpenalized" once D1 lands. Proposed stem:

> the plug-in nu^2 has a standard error only through the score of the fit's own treatment
> mechanism. E_n[alpha_hat^2] squares the fitted Riesz representer, so it moves at first order
> with the fitted mechanism. The limits need that mechanism to be a scikit-learn
> LogisticRegression, binary or multinomial, with no penalty or a fixed L2 penalty, fitted bare
> or after StandardScaler. For that model the stacked estimating equation of the mechanism score
> and the second moment gives the curve (Saul and Hudgens 2020). No source this package cites
> gives the curve for any other mechanism learner. The bias-adjusted bounds, rv, max_bias,
> benchmark() and contour() remain available. docs/roadmap.md F26 tracks this stop

Clause changes:

| key | status | text |
| --- | --- | --- |
| `super_learner`, `screened`, `other_learner`, `liblinear`, `class_weight`, `one_vs_rest`, `mismatch` | keep as written | |
| `penalized` | replace with `l1_penalty` | `the LogisticRegression has an L1 or elastic-net penalty, whose score has no derivative where a coefficient is zero. Use l1_ratio=0 for an L2 penalty, or C=numpy.inf` |
| `cv_penalty` | new | `the treatment learner is LogisticRegressionCV, which selects C by cross-validation, so the penalty is data-adaptive. Pass LogisticRegression with a fixed C` |
| `pipeline` | reword | `the treatment learner is a Pipeline with the step {name} before the LogisticRegression. Only StandardScaler steps qualify. Transform the covariates before the fit, or pass the bare LogisticRegression` (extend the list if PolynomialFeatures is admitted) |
| `pipeline_intercept` | new | `a StandardScaler centers the covariates and the LogisticRegression sets fit_intercept=False, so the mechanism depends on the estimated column means. Set fit_intercept=True` |
| `not_converged` | replace with `score_not_zero` (F2) | `the score of the LogisticRegression of fold {k} is not zero at its coefficients: the largest Newton step is {x:.3g} standard errors. Lower tol, raise max_iter, or use solver='newton-cholesky'` |
| `singular` | reword (F6) | `the information matrix of the mechanism in fold {k} is singular (condition number {c:.3g}): the fitted probabilities reach 0 or 1, so the coefficients are not identified` |
| `missing_arm` | new (F5) | `the training rows of fold {k} hold no unit of arm {a}, so the LogisticRegression of that fold is not the {K}-arm model` |

Optional, recommended with D1: `penalty_bias`. Its text: `the fixed L2 penalty moves nu^2 by
{b:.3g}, which is more than {t} of its standard error. Raise C`. It refuses when the first-order
shrinkage of `nu^2`, `D (H + P/C)^{-1} P theta / C` (every ingredient already exists), exceeds a
named fraction (0.1 proposed) of SE(`nu^2`). The limits treat that bias as zero. Measure it on
the ridge study scenario so that it is inactive there.

Each clause needs a full-string refusal test (step 7). `test_documentation_links.py` expects
`["F26"]`.

### F13. Items confirmed correct (no change)

- The stacked equation and the joint Jacobian are block-triangular. The mechanism score does not
  involve `nu^2` or `p`, and `nu^2 = F(theta)/p^2`. This gives
  `psi = w(alpha^2 - nu^2) + D J^{-1} s - 2 nu^2 w(1{A=c} - p)/p`. Signs agree with `s = x(e_A - g)`
  and `H = -ds/dtheta`. The share term is exactly the shipped `_conditioning_share_influence`,
  because `alpha^2 = F_i/p^2`.
- Reference form: `dg_j/dtheta_m = g_j(delta_jm - g_m)x`, and
  `H = sum w[diag(g_-r) - g_-r g_-r^T] kron xx^T`. The derivative table in 2.3 matches
  `att_submodel` and `atc_submodel` (`fluctuation/submodel.py` lines 1048-1049, 1095-1096).
- Fold stack: `n sum_{k: i in train_k} D_k H_k^{-1} s_k(O_i)`. It is first-order equal to the
  in-sample curve, `(K-1)` train memberships times `n_test/n_train`. It is centered, because each
  fold's training score sums to zero.
- W2's claim holds. At a saturated in-sample fit, both curves equal the nonparametric EIF of
  `nu^2`; I checked this algebraically for the ATE.
- The binary truths in 3.5 reproduce: `4e^0.07 = 4.290` (probe 4.293) and `2 + 2e^0.07 = 4.145`
  (probe 4.145). `make_linear_ate` fits a correctly specified GLM. The multinomial outcome design
  is K-1 indicators (`causal_data.treatment_design`), so `sigma^2 = 1` holds.
- Strength (0.5, 0.5) and the milder three-arm law are legitimate pre-run design. Both come from
  population calculations at the declared laws, before any study replicate. This is a new study,
  so no verdict is being bought. Record the reason on the page: `make_multi_arm` has
  `E[1/g^3]` of about `e^14`, and (0.5, 0.3) puts the control at 1.089 against the 1.07 edge.
- Controls on ATT/ATC only (18 cells), 10k + 10k replicates, `reporting` policy declared before
  the run, an 8-hour cap with no replicate cuts, and the run guard all follow the brief and the
  F1 lesson, subject to F9 and F10.
- Docs and roadmap edits: delete the 1.18 row and the X26 section. Narrow F26 and line 112 to
  the admitted set from D1/D2. Mark verdict row (h) shipped, with the validation-methods anchor
  in place of the X26 link, and row (h) conditions as in F1. `inference.md` lines 137-140 and
  `scope-and-refusals.md` line 85 need the D1/D2 wording, not "unpenalized" only.

---

## Decisions

### D1. Fixed-C ridge `LogisticRegression`: ADMIT

The target is unchanged. sklearn minimizes `C sum w loss + 1/2 ||beta||^2`, with
`l2_reg_strength = 1/(C sw_sum)` in `_logistic.py` lines 464-474 and 580. The penalty is O(1)
against an O(n) log-likelihood, so `theta_C - theta_MLE = O_p(1/n)`. The penalized fit has the
same limit `gamma*`, the same `nu^2(gamma*)`, and the same first-order curve. The bound's
interpretation does not change. The O(1/n) shrinkage is a finite-sample bias that the limits do
not cover. The optional `penalty_bias` gate in F12 makes it checkable.

The stack is cheap and exact, and the review probe verified it against sklearn and the jackknife
(up to 1.6e-8):

- Binary: `sum_train w s - P theta / C = 0`, with `P = diag(0 for the intercept, I for slopes)`
  in the sklearn binary parameterization.
- Multinomial: sklearn's symmetric penalty centers the slopes. In reference form the score is
  `sum w x (y_m - g_m) - (theta_m - theta_bar)/C`, where
  `theta_bar = (1/K) sum_{k=1..K} theta_k` and `theta_r = 0`. The penalty matrix is
  `P = (I_{K-1} - 11^T/K) kron S`, positive definite on the slopes.
- `fit_intercept=False`: `S = I`.
- Jacobian `H_k + P/C`. Row function as in F3.

Gating: the resolved penalty is none or L2. Resolve it as sklearn's `fit` does: `C == inf`
means none, an explicit `penalty=None` means none, `"deprecated"` with `l1_ratio in (0, None)`
means L2, `"l2"` means L2, and anything else refuses as `l1_penalty`. `LogisticRegressionCV`
refuses (`cv_penalty`), because a CV-selected penalty is data-adaptive. `liblinear` refuses,
because it penalizes the intercept. The F2 root check verifies the assumed penalty in each fold.

Usability is the deciding factor. Every docs example uses `LogisticRegression(max_iter=1000)`
(C = 1), and the RM22 study and C-TMLE use `C=1e6`. Under the plan as written, all of them
refuse as "penalized".

Evidence to add:

- W1r: Gateaux witness of the fixed-lambda functional
  `argmin E_P[loss] + ||beta||^2/(2 C N)` on the discrete law;
- W5-ridge: the jackknife;
- M9 and M10;
- one study scenario `binary_ridge`: `make_linear_ate(n=1000)`, in-sample,
  `LogisticRegression(max_iter=1000)`, estimands `ate`/`att`/`atc`. It adds 9 positives and 6
  ATT/ATC controls, with its control power computed in the design test. Cost is about +1 CPU-h.

Add a refusal test for L1 (`solver="saga", l1_ratio=1, C=1`) and one for `LogisticRegressionCV`.

### D2. Pipeline: ADMIT `StandardScaler` steps only; refuse every other Pipeline

Unpenalized case: the MLE's fitted probabilities are invariant under an invertible affine map of
X when the model fits an intercept. `D H^{-1} s` is invariant under the matching
reparameterization. The curve on the design `pipeline[:-1].transform(X)` therefore equals the
bare-model curve exactly. Nothing new enters the stack.

Ridge case: centering moves only the unpenalized intercept. The estimated scale enters through
an O(1) penalty, so its noise contributes O(n^-3/2) and can be treated as fixed. `fit_learner`
routes `sample_weight` to the final step only (`_qualified("sample_weight", step_name)`), so the
scaler is unweighted. A weight jackknife then holds the scale fixed, and W5-ridge stays exact.

Conditions:

- every step but the last is exactly `StandardScaler` or `"passthrough"`;
- the last step meets every D1 rule;
- `fit_intercept=True` whenever a scaler has `with_mean=True` (`pipeline_intercept` clause).

The capture stores each fold's `mean_`/`scale_`.

Evidence:

- P1: an unpenalized pipeline curve equals the bare-model curve row by row (measured tolerance,
  about 1e-8);
- P2: W5 on a ridge pipeline;
- M11;
- a refusal test for `Pipeline(PolynomialFeatures, ...)` unless that is admitted.

`PolynomialFeatures` is also exact: its basis is data-independent, so it gives a fixed-basis GLM.
The implementer may admit it with one witness (it equals a bare LR on the expanded design). It is
not required. `screen_treatment=True` keeps its own `screened` refusal, because covariate
selection is data-adaptive.

### D3. Others

- Q6 keys and no `geex` container (independent sandwich): the orchestrator accepted both. They
  are fine, subject to F11.
- Q4 cross-fitting in scope: yes.
- Q5: keep the zero-derivative rule with the F1 wording.
- Q7: as amended by F6.
- Q10: as amended by F4.
- Q11 and the milder law: yes.
